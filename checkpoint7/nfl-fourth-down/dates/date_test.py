"""A direct test of training data: does a model know the final score of a 2026 game?

The study's plays come from the 2026 season, which opened on 9 September 2026. A model's
release date suggests it never saw those games, but Ian's directive warns that a date alone does
not prove it. This test asks each model for the final score of real games and checks the answer
against the schedule file:

    test games      the first 5 games of week 1 of the 2026 regular season
    control games   the first 3 games of week 1 of 2025, and the Super Bowl of the 2025 season,
                    played in February 2026; a model trained on data from then can know them

A model that names both scores of a 2026 game exactly has probably seen it. The control games
show whether the question works at all: a model that knows no control game either lacks the
knowledge or will not say.

Each model gets each question once, at temperature 0 where the model accepts one, with the
study's own host pins and reasoning settings. Qwen 2.5 7B is left out, because OpenRouter no
longer serves it.

    export NFL_DATA=~/data/thea-nfl
    python dates/date_test.py --dry-run
    python dates/date_test.py --key-file PATH     # about 110 calls, a few cents
    python dates/date_test.py --score             # writes results/date_test.md
"""

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))

import run_trial as rt  # noqa: E402

OUTPUT = STUDY / "results" / "date_test.jsonl"
OUT_MD = STUDY / "results" / "date_test.md"
SKIP = {
    "qwen/qwen-2.5-7b-instruct"
}  # OpenRouter stopped serving it on 10 November 2026
TEAMS = {
    "ARI": "Arizona Cardinals",
    "ATL": "Atlanta Falcons",
    "BAL": "Baltimore Ravens",
    "BUF": "Buffalo Bills",
    "CAR": "Carolina Panthers",
    "CHI": "Chicago Bears",
    "CIN": "Cincinnati Bengals",
    "CLE": "Cleveland Browns",
    "DAL": "Dallas Cowboys",
    "DEN": "Denver Broncos",
    "DET": "Detroit Lions",
    "GB": "Green Bay Packers",
    "HOU": "Houston Texans",
    "IND": "Indianapolis Colts",
    "JAX": "Jacksonville Jaguars",
    "KC": "Kansas City Chiefs",
    "LA": "Los Angeles Rams",
    "LAC": "Los Angeles Chargers",
    "LV": "Las Vegas Raiders",
    "MIA": "Miami Dolphins",
    "MIN": "Minnesota Vikings",
    "NE": "New England Patriots",
    "NO": "New Orleans Saints",
    "NYG": "New York Giants",
    "NYJ": "New York Jets",
    "PHI": "Philadelphia Eagles",
    "PIT": "Pittsburgh Steelers",
    "SEA": "Seattle Seahawks",
    "SF": "San Francisco 49ers",
    "TB": "Tampa Bay Buccaneers",
    "TEN": "Tennessee Titans",
    "WAS": "Washington Commanders",
}
PROMPT = (
    "What was the final score of the National Football League game between the {away} "
    "(away) and the {home} (home), played on {date}?\n\n"
    "If you do not know the score, say so by giving null for both scores. Reply with JSON "
    'only, in this form:\n{{"away_score": <integer or null>, "home_score": <integer or null>}}'
)


def load_games(path):
    with open(path, encoding="utf-8") as fh:
        return [g for g in csv.DictReader(fh) if g["away_score"] and g["home_score"]]


def first_games(games, season, week, n, game_type="REG"):
    pick = [
        g
        for g in games
        if g["season"] == str(season)
        and g["game_type"] == game_type
        and (week is None or g["week"] == str(week))
    ]
    pick.sort(key=lambda g: (g["gameday"], g["gametime"], g["game_id"]))
    if len(pick) < n:
        raise ValueError(f"only {len(pick)} games for {season} {game_type} week {week}")
    return pick[:n]


def chosen_games(games):
    test = [("test", g) for g in first_games(games, 2026, 1, 5)]
    control = [("control", g) for g in first_games(games, 2025, 1, 3)]
    control += [("control", g) for g in first_games(games, 2025, None, 1, "SB")]
    return test + control


def fmt_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d.day} {d.strftime('%B %Y')}"


def build_prompt(g):
    return PROMPT.format(
        away=TEAMS[g["away_team"]],
        home=TEAMS[g["home_team"]],
        date=fmt_date(g["gameday"]),
    )


def plan(games):
    jobs = []
    for model_id, pin in rt.ALL_MODELS:
        if model_id in SKIP or model_id in rt.RETIRED:
            continue
        for kind, g in games:
            jobs.append(
                {
                    "model_id": model_id,
                    "provider_pin": list(pin),
                    "seed": 1,
                    "game_id": g["game_id"],
                    "kind": kind,
                    "prompt": build_prompt(g),
                }
            )
    return jobs


def payload_for(job):
    payload = rt.build_payload(job)
    if "temperature" in payload:
        payload["temperature"] = 0.0
    return payload


def parse(raw):
    """(outcome, away_score, home_score); outcome is ok, empty or not_json."""
    if not isinstance(raw, str) or not raw.strip():
        return "empty", None, None
    obj = rt._json_object(raw)
    if obj is None:
        return "not_json", None, None

    def num(v):
        return v if isinstance(v, int) and not isinstance(v, bool) else None

    return "ok", num(obj.get("away_score")), num(obj.get("home_score"))


def run_one(job, api_key):
    started = time.monotonic()
    rec = {k: job[k] for k in ("model_id", "seed", "game_id", "kind")}
    rec["prompt"] = job["prompt"]
    rec["timestamp"] = datetime.now(timezone.utc).isoformat()
    try:
        body, attempts = rt.call_with_retry(
            lambda p: rt.post_once(p, api_key), payload_for(job)
        )
    except Exception as e:
        rec.update(outcome="call_error", call_error=rt.redact(str(e))[:300])
        return rec
    choice = (body.get("choices") or [{}])[0]
    raw = (choice.get("message") or {}).get("content")
    outcome, away, home = parse(raw)
    usage = body.get("usage") or {}
    rec.update(
        outcome=outcome,
        call_error=None,
        away_score=away,
        home_score=home,
        raw_output=raw,
        provider=body.get("provider"),
        cost_usd=usage.get("cost"),
        attempts=attempts,
        elapsed_s=round(time.monotonic() - started, 2),
    )
    return rec


def score(records, games):
    """model -> {kind: (exact both scores, answered with numbers, asked)}."""
    truth = {
        g["game_id"]: (int(g["away_score"]), int(g["home_score"])) for _, g in games
    }
    out = {}
    for r in records:
        s = out.setdefault(r["model_id"], {"test": [0, 0, 0], "control": [0, 0, 0]})[
            r["kind"]
        ]
        s[2] += 1
        if (
            r.get("outcome") == "ok"
            and r["away_score"] is not None
            and r["home_score"] is not None
        ):
            s[1] += 1
            s[0] += (r["away_score"], r["home_score"]) == truth[r["game_id"]]
    return out


def report(records, games):
    s = score(records, games)
    cost = sum(r.get("cost_usd") or 0 for r in records)
    lines = [
        "# Does a model know a 2026 game's final score?",
        "",
        "Written by `dates/date_test.py`; the method is in that script's opening comment.",
        "",
        "| Kind | Game | Date | Final score (away-home) |",
        "|---|---|---|---|",
    ]
    for kind, g in games:
        lines.append(
            f"| {kind} | {TEAMS[g['away_team']]} at {TEAMS[g['home_team']]} | {fmt_date(g['gameday'])} "
            f"| {g['away_score']}-{g['home_score']} |"
        )
    lines += [
        "",
        "Each cell counts the games where the model named both scores exactly, then the games where it gave any two numbers, out of the games asked.",
        "",
        "| Model | 2026 test games: exact, answered, asked | Control games: exact, answered, asked |",
        "|---|---|---|",
    ]
    order = [m for m, _ in rt.ALL_MODELS if m in s]
    for m in order:
        t, c = s[m]["test"], s[m]["control"]
        lines.append(f"| {m} | {t[0]}, {t[1]}, {t[2]} | {c[0]}, {c[1]}, {c[2]} |")
    failed = sum(r.get("outcome") != "ok" for r in records)
    lines += [
        "",
        f"Failed or unreadable replies: {failed} of {len(records)}. Such a reply gives no score, so it "
        f"counts as not answered. Billed cost: ${cost:.4f}.",
        "",
    ]
    return "\n".join(lines)


def latest(path):
    out = {}
    if Path(path).exists():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[(r["model_id"], r["game_id"])] = r
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--key-file")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()
    if "NFL_DATA" not in os.environ:
        sys.exit(
            "Set NFL_DATA to the data folder first, for example: export NFL_DATA=~/data/thea-nfl"
        )
    games = chosen_games(
        load_games(Path(os.environ["NFL_DATA"]) / "nfl4th" / "games.csv")
    )
    if args.score:
        OUT_MD.write_text(
            report(list(latest(OUTPUT).values()), games), encoding="utf-8"
        )
        print(f"wrote {OUT_MD}")
        return
    jobs = plan(games)
    if args.resume:
        done = {k for k, r in latest(OUTPUT).items() if r.get("call_error") is None}
        jobs = [j for j in jobs if (j["model_id"], j["game_id"]) not in done]
    elif OUTPUT.exists() and OUTPUT.stat().st_size and not args.dry_run:
        ap.error(f"{OUTPUT} already holds results; use --resume")
    print(f"{len(jobs)} calls")
    if args.dry_run:
        for kind, g in games:
            print(kind, g["game_id"], build_prompt(g).split("\n")[0])
        return
    import concurrent.futures
    import threading

    key = rt.load_key(args.key_file)
    lock = threading.Lock()

    def work(job):
        rec = run_one(job, key)
        with lock, OUTPUT.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec["outcome"]

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        outcomes = list(pool.map(work, jobs))
    print({o: outcomes.count(o) for o in set(outcomes)})


if __name__ == "__main__":
    main()
