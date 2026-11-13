"""Five-case deterministic next-score EP prototype; never edits the main case CSV.

See EP_SPEC.md. Requires numpy, pandas, pyarrow, pyreadr, and xgboost 2.1.4.
Run: python3 checkpoint8/risk_assessment/action_risk/ep_prototype.py
"""

import bz2
import gzip
import hashlib
import json
import lzma
import struct
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr
import xgboost as xgb

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source_data"
CASE_IDS = ("c01", "c02", "c03", "c05", "c08")
EP_FEATURES = [
    "half_seconds_remaining", "yardline_100", "home", "retractable", "dome",
    "outdoors", "ydstogo", "era0", "era1", "era2", "era3", "era4",
    "down1", "down2", "down3", "down4", "posteam_timeouts_remaining",
    "defteam_timeouts_remaining",
]
FD_FEATURES = [
    "down", "ydstogo", "yardline_100", "era3", "era4", "outdoors",
    "retractable", "dome", "posteam_spread", "total_line", "posteam_total",
]
# This explicit whitelist excludes outcomes, reference labels, and post-play fields.
PBP_INPUTS = [
    "game_id", "play_id", "season", "home_team", "away_team", "posteam",
    "roof", "location", "half_seconds_remaining", "quarter_seconds_remaining", "qtr",
    "down", "ydstogo", "yardline_100", "score_differential",
    "posteam_timeouts_remaining", "defteam_timeouts_remaining", "spread_line",
    "total_line",
]
SCORE_VALUES = np.array([7, -7, 3, -3, 2, -2, 0], dtype=float)


def load_raw_booster(path, symbol=None):
    """Read a frozen R raw-vector model, without executing R code.

    Only supports the verified single-raw-vector RDS/RDA layouts downloaded here.
    Rejects other layouts instead of searching arbitrarily for model byte patterns.
    """
    data = path.read_bytes()
    for decode in (gzip.decompress, lzma.decompress, bz2.decompress):
        try:
            data = decode(data)
            break
        except (OSError, EOFError, lzma.LZMAError):
            pass
    if symbol:
        expected = struct.pack(">i", len(symbol)) + symbol.encode()
        offset = data.index(expected) + len(expected)
    else:
        if not data.startswith(b"X\n"):
            raise ValueError("Expected an XDR RDS raw vector")
        version = struct.unpack(">i", data[2:6])[0]
        if version != 3:
            raise ValueError("Expected R serialization version 3")
        encoding_length = struct.unpack(">i", data[14:18])[0]
        offset = 18 + encoding_length
    raw_type, length = struct.unpack(">ii", data[offset:offset + 8])
    raw = data[offset + 8:offset + 8 + length]
    if raw_type != 24 or length <= 0 or len(raw) != length:
        raise ValueError("Expected a complete R raw-vector model")
    booster = xgb.Booster(params={"nthread": 1})
    booster.load_model(bytearray(raw))
    booster.set_param({"nthread": 1})
    return booster


def model_state(row):
    s = dict(row)
    season = int(s["season"])
    s.update(
        home=int(s["posteam"] == s["home_team"]),
        retractable=int(pd.isna(s["roof"]) or s["roof"] in ("open", "closed", "retractable")),
        dome=int(s["roof"] == "dome"), outdoors=int(s["roof"] == "outdoors"),
        era0=int(season <= 2001), era1=int(2001 < season <= 2005),
        era2=int(2005 < season <= 2013), era3=int(2013 < season <= 2017),
        era4=int(season > 2017),
    )
    for down in range(1, 5):
        s[f"down{down}"] = int(s["down"] == down)
    s["posteam_spread"] = s["spread_line"] if s["home"] else -s["spread_line"]
    s["posteam_total"] = (s["total_line"] + s["posteam_spread"]) / 2
    # nflfastR get_preds() suppresses home advantage at neutral venues. Keep the
    # nominal home designation above when calculating the spread for FD inputs.
    if s.get("location") == "Neutral":
        s["home"] = 0
    return s


def matrix(states, features):
    values = np.array([[s[f] for f in features] for s in states], dtype=np.float32)
    if not np.isfinite(values).all():
        raise ValueError("Missing/nonfinite required pre-decision input")
    return xgb.DMatrix(values, nthread=1)


class EPModel:
    def __init__(self):
        self.booster = load_raw_booster(SOURCE / "ep_model.rda", "ep_model")
        if self.booster.num_features() != len(EP_FEATURES):
            raise ValueError("EP feature count changed")

    def predict(self, states):
        probs = self.booster.predict(matrix([model_state(s) for s in states], EP_FEATURES))
        if probs.shape != (len(states), 7) or not np.allclose(probs.sum(axis=1), 1, atol=2e-6):
            raise ValueError("Invalid EP class probabilities")
        return probs @ SCORE_VALUES


def post_state(state, distance, opponent, runoff):
    s = dict(state)
    s["half_seconds_remaining"] = max(0, s["half_seconds_remaining"] - runoff)
    s["yardline_100"] = distance
    s["down"] = 1
    s["ydstogo"] = min(10, distance)
    if opponent:
        s["posteam"] = state["away_team"] if state["posteam"] == state["home_team"] else state["home_team"]
        s["posteam_timeouts_remaining"], s["defteam_timeouts_remaining"] = (
            state["defteam_timeouts_remaining"], state["posteam_timeouts_remaining"]
        )
        s["score_differential"] = -state["score_differential"]
    return s


def branch_values(ep, state, branches, runoff):
    """Branches: (terminal_score_or_None, original_team_keeps_ball, distance)."""
    values = np.zeros(len(branches))
    pending, indices, signs = [], [], []
    for i, (terminal, keep, distance) in enumerate(branches):
        if terminal is not None:
            values[i] = terminal
        elif state["half_seconds_remaining"] > runoff:
            if not 1 <= distance <= 99:
                raise ValueError("Nonterminal state outside the field")
            pending.append(post_state(state, distance, not keep, runoff))
            indices.append(i)
            signs.append(1 if keep else -1)
        # No scoring before half expiration: no-score outcome has value zero.
    if pending:
        values[indices] = ep.predict(pending) * np.array(signs)
    return values


def weighted_summary(weights, values):
    weights, values = np.asarray(weights), np.asarray(values)
    if (not np.isfinite(weights).all() or not np.isfinite(values).all()
            or np.any(weights < 0) or not np.isclose(weights.sum(), 1, atol=2e-6)):
        raise ValueError("Invalid outcome distribution")
    mean = float(weights @ values)
    return {
        "ep": mean,
        "branch_value_sd": float(np.sqrt(weights @ ((values - mean) ** 2))),
        "negative_branch_mass": float(weights[values < 0].sum()),
    }


def go_result(ep, fd, state, success_prob, runoff=6):
    p = np.asarray(fd.predict(matrix([model_state(state)], FD_FEATURES))[0], dtype=float)
    if p.shape != (76,) or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=2e-6):
        raise ValueError("Expected 76 yards-gained probabilities")
    gains = np.minimum(np.arange(-10, 66), int(state["yardline_100"]))
    success = (gains >= state["ydstogo"]) | (gains >= state["yardline_100"])
    raw_success = float(p[success].sum())
    if not 0 < raw_success < 1 or not 0 <= success_prob <= 1:
        raise ValueError("Cannot reweight conversion distribution")
    # Keep the frozen System C conversion probability; use model probabilities only
    # to distribute outcomes conditionally within success/failure branches.
    p = np.where(success, p / raw_success * success_prob,
                 p / p[~success].sum() * (1 - success_prob))
    branches = []
    for gain in gains:
        remaining = state["yardline_100"] - gain
        if remaining <= 0:
            branches.append((7, True, 0))
        elif remaining >= 100:
            branches.append((-2, False, 0))
        elif gain >= state["ydstogo"]:
            branches.append((None, True, remaining))
        else:
            branches.append((None, False, 100 - remaining))
    values = branch_values(ep, state, branches, runoff)
    result = weighted_summary(p, values)
    result.update(raw_model_success_prob=raw_success,
                  ep_if_success=float(p[success] @ values[success] / success_prob) if success_prob else None,
                  ep_if_fail=float(p[~success] @ values[~success] / (1 - success_prob)) if success_prob < 1 else None)
    return result


def fg_result(ep, state, success_prob, runoff=5):
    miss_distance = min(80, max(1, 100 - state["yardline_100"] - 8))
    values = branch_values(ep, state, [(3, True, 0), (None, False, miss_distance)], runoff)
    result = weighted_summary([success_prob, 1 - success_prob], values)
    result.update(ep_if_make=3.0, ep_if_miss=float(values[1]))
    return result


def punt_result(ep, punt_table, state, runoff=8):
    table = punt_table[punt_table["yardline_100"] == state["yardline_100"]]
    if table.empty:
        raise ValueError("No punt outcome distribution at this field position")
    branches = []
    for r in table.itertuples():
        if r.yardline_after == 100:
            branches.append((-7, False, 0))
        elif r.muff == 1:
            branches.append((None, True, r.yardline_after))
        else:
            branches.append((None, False, 100 - r.yardline_after))
    return weighted_summary(table["pct"].to_numpy(), branch_values(ep, state, branches, runoff))


def calculate_cases(cases):
    """Calculate and validate features for selected cases without writing files."""
    cases = cases.copy()
    for field in ("first_down_prob", "fg_make_prob"):
        cases[field] = pd.to_numeric(cases[field], errors="raise")
    pbp = pd.read_parquet(SOURCE / "play_by_play_2026.parquet", columns=PBP_INPUTS)
    joined = cases.merge(pbp, on=["game_id", "play_id"], validate="one_to_one", suffixes=("", "_pbp"), indicator=True)
    if not (joined["_merge"] == "both").all():
        raise ValueError("Unmatched case")
    for c in ("season", "down", "ydstogo", "yardline_100", "score_differential", "half_seconds_remaining"):
        if not (joined[c] == joined[c + "_pbp"]).all():
            raise ValueError(f"Source game state differs: {c}")
    for exported, original in (("quarter", "qtr"), ("quarter_seconds", "quarter_seconds_remaining")):
        if not (joined[exported] == joined[original]).all():
            raise ValueError(f"Source clock state differs: {exported}")
    ep = EPModel()
    fd = load_raw_booster(SOURCE / "fd_model.rds")
    if fd.num_features() != len(FD_FEATURES):
        raise ValueError("Conversion feature count changed")
    punt = next(iter(pyreadr.read_r(str(SOURCE / "punt_data.rds")).values()))
    records = []
    for _, row in joined.iterrows():
        state = {c: row[c + "_pbp"] if c + "_pbp" in row else row[c] for c in PBP_INPUTS}
        rec = {"case_id": row["case_id"], "game_id": row["game_id"], "play_id": int(row["play_id"]),
               "current_ep_recomputed": float(ep.predict([state])[0])}
        actions = {"go": go_result(ep, fd, state, row["first_down_prob"]),
                   "fg": fg_result(ep, state, row["fg_make_prob"])}
        if row["punt_available"]:
            actions["punt"] = punt_result(ep, punt, state)
        for action, result in actions.items():
            for field, value in result.items():
                rec[f"{action}_{field}"] = value
        # Sensitivity to an additional five seconds for non-scoring outcomes.
        rec["go_ep_runoff11"] = go_result(ep, fd, state, row["first_down_prob"], runoff=11)["ep"]
        rec["fg_ep_runoff10"] = fg_result(ep, state, row["fg_make_prob"], runoff=10)["ep"]
        if row["punt_available"]:
            rec["punt_ep_runoff13"] = punt_result(ep, punt, state, runoff=13)["ep"]
        records.append(rec)
    result = pd.DataFrame(records)
    # Validation target only: published EP is not an input to the action calculators.
    target = pd.read_parquet(SOURCE / "play_by_play_2026.parquet", columns=["game_id", "play_id", "ep", "play_type"])
    result = result.merge(target, on=["game_id", "play_id"], validate="one_to_one").rename(columns={"ep": "current_ep_published"})
    result["current_ep_abs_error"] = abs(result["current_ep_recomputed"] - result["current_ep_published"])
    # nflfastR special-cases actual FG attempts when building published EP. That
    # action-conditioned value is not the raw model's state-only prediction.
    result["published_ep_special_case"] = result["play_type"].eq("field_goal")
    ordinary = ~result["published_ep_special_case"]
    if not ordinary.any() or result.loc[ordinary, "current_ep_abs_error"].max() > 1e-4:
        raise ValueError("EP parity check failed; do not use action predictions")
    # Broader model-port validation, independent of which cases get action EP.
    all_cases = pd.read_csv(HERE.parent / "nfl_fourth_down_cases.csv", usecols=["game_id", "play_id"])
    parity = all_cases.merge(pbp, on=["game_id", "play_id"], validate="one_to_one").merge(target, on=["game_id", "play_id"], validate="one_to_one")
    parity = parity[parity["play_type"] != "field_goal"]
    parity_error = np.abs(ep.predict(parity.to_dict("records")) - parity["ep"].to_numpy())
    if not np.isfinite(parity_error).all() or parity_error.max() > 1e-4:
        raise ValueError("Broader ordinary-state EP parity check failed")
    return result, {
        "max_ordinary_current_ep_abs_error": float(result.loc[ordinary, "current_ep_abs_error"].max()),
        "published_fg_ep_uses_observed_action_special_handling": True,
        "ordinary_state_validation_count": len(parity),
        "ordinary_state_validation_max_error": float(parity_error.max()),
    }


def main():
    main_csv = HERE.parent / "nfl_fourth_down_cases.csv"
    original_hash = hashlib.sha256(main_csv.read_bytes()).hexdigest()
    cases = pd.read_csv(main_csv).set_index("case_id").loc[list(CASE_IDS)].reset_index()
    result, validation = calculate_cases(cases)
    out = HERE / "ep_prototype_cases.csv"
    result.to_csv(out, index=False, float_format="%.9f")
    if hashlib.sha256(main_csv.read_bytes()).hexdigest() != original_hash:
        raise AssertionError("Main case CSV changed")
    sources = [main_csv, SOURCE / "play_by_play_2026.parquet", SOURCE / "ep_model.rda", SOURCE / "fd_model.rds", SOURCE / "punt_data.rds"]
    manifest = {"case_ids": CASE_IDS, "xgboost_version": xgb.__version__,
                **validation,
                "source_sha256": {str(p.relative_to(HERE.parent)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
                "output_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
                "main_csv_unchanged": True}
    out.with_suffix(".meta.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(result[["case_id", "go_ep", "fg_ep", "punt_ep", "current_ep_abs_error"]].to_string(index=False))


if __name__ == "__main__":
    main()
