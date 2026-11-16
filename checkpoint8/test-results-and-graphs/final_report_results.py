"""Export final-report-scope decision calls without changing checkpoint7 sources."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "checkpoint7" / "nfl-fourth-down"
sys.path.insert(0, str(STUDY))
import run_trial as rt


def flatten(value, prefix):
    """Expose nested object fields as CSV columns; keep lists as JSON cells."""
    result = {}
    if isinstance(value, dict) and value:
        for key, item in value.items():
            result.update(flatten(item, f"{prefix}.{key}"))
    else:
        result[prefix] = value
    return result


def cell(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return value


def build():
    results = STUDY / "results"
    with (results / "all_replies.csv").open(newline="", encoding="utf-8") as handle:
        source = list(csv.DictReader(handle))
    keys = {}
    for name in ("cases_200", "cases_between"):
        data = json.loads((STUDY / name / "key.json").read_text())
        keys.update({case["case_id"]: case for case in data["cases"]})
    records = {}
    exported = []
    excluded = Counter()
    raw_fields = set()
    for scored in source:
        filename = scored["run_file"]
        if "colab_nimble/" in filename or "colab_tev1/" in filename:
            excluded["Nimble/Tev1 and paired base models"] += 1
            continue
        if "pilot" in filename:
            excluded["Pilots"] += 1
            continue
        if scored["plays"] == "50 study plays":
            excluded["Standalone prototype / reason-first experiment"] += 1
            continue
        if filename not in records:
            records[filename] = rt.latest_records(results / filename)
        identity = (scored["model_id"], scored["case_id"], scored["condition"], int(scored["seed"]))
        raw = records[filename][identity]
        assert str(raw["timestamp"]) == scored["timestamp"], identity
        reference = keys[scored["case_id"]]
        actions = reference["win_probability"]
        decision = raw.get("recommended_action")
        valid_decision = isinstance(decision, str) and decision in actions
        failed = bool(raw.get("call_error")) or raw.get("outcome") != "ok" or not valid_decision
        row = dict(scored)
        # Original raw fields retain their original names and values, even when empty.
        row.update(raw)
        raw_fields.update(raw)
        row.update({
            "call_failed": failed,
            "decision_valid": valid_decision,
            "failure_reason": (
                "call_error" if raw.get("call_error") else
                raw.get("outcome") if raw.get("outcome") != "ok" else
                "invalid_or_missing_decision" if not valid_decision else ""
            ),
            "model_retired": raw["model_id"] in rt.RETIRED,
            "source_file": str((results / filename).relative_to(HERE.parent)),
        })
        # Keep original nested cells AND expose their individual fields.
        for key, value in raw.items():
            if isinstance(value, dict):
                row.update(flatten(value, key))
        row.update(flatten(reference, "reference"))
        if filename.startswith("colab_gemma4/"):
            metadata_file = results / "colab_gemma4/run_info_awq-4bit_full.json"
            row["run_metadata_source"] = str(metadata_file.relative_to(HERE.parent))
            row.update(flatten(json.loads(metadata_file.read_text()), "run_metadata"))
        exported.append(row)
    assert len(exported) == len(source) - sum(excluded.values())
    assert len({(r["source_file"], r["model_id"], r["case_id"], r["condition"], r["seed"]) for r in exported}) == len(exported)
    fields = list(source[0])
    fields += sorted(set().union(*(r.keys() for r in exported)) - set(fields))
    assert raw_fields <= set(fields)
    output = HERE / "final_report_results.csv"
    with output.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: cell(v) for k, v in row.items()} for row in exported)
    with output.open(newline="", encoding="utf-8-sig") as handle:
        restored = list(csv.DictReader(handle))
    assert len(restored) == len(exported)
    assert sum(r["call_failed"] == "True" for r in restored) == sum(r["call_failed"] for r in exported)
    # Verify multiline replies and every original raw field survive CSV round-tripping.
    for row, saved in zip(exported, restored):
        for key in raw_fields:
            assert saved[key] == str(cell(row.get(key))), (row["source_file"], key)
    print(json.dumps({
        "output": str(output), "rows": len(exported), "columns": len(fields),
        "failed": sum(r["call_failed"] for r in exported),
        "systems": dict(Counter(r["system"] for r in exported)),
        "source_files": len({r["source_file"] for r in exported}),
        "excluded": dict(excluded), "bytes": output.stat().st_size,
    }, indent=2))


if __name__ == "__main__":
    build()
