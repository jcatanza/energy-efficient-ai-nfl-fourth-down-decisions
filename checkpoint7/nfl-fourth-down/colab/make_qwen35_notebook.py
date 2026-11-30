"""
make_qwen35_notebook.py

Builds nfl_qwen35_reasoning_colab.ipynb: a Colab notebook that runs Qwen3.5-9B, with its
reasoning on, in the two heuristic-rules trials, "B plus the heuristic rules" (B+H) and "C plus
the heuristic rules" (C+H). It sends 4,512 calls: all 300 plays in every order, both trials,
seeds 1 to 3. Nine models have answered these trials; the plan of 17 November 2026 left this one
out for time. Joseph Catanzarite approved the run on 22 November 2026 and moved it from
OpenRouter to Colab, which is faster and adds CodeCarbon's energy figures (study log entry 63).

The notebook reuses the Qwen 2.5 7B notebook's steps (make_qwen_notebook.py): fetching the
repository, installing vLLM and CodeCarbon, the run with its card monitor, the summary, and step 8,
which records the cost, saves to Drive and ends the runtime. It changes these things:

1. The model. Qwen/Qwen3.5-9B at a pinned revision, in 16-bit, the precision of its OpenRouter
   hosts (the bf16 pins in run_trial.py). vLLM's qwen3 reasoning parser puts the thinking in its
   own field, and the preflight stops the notebook if no reply carries thinking text.
2. The window. 20,480 tokens: the longest heuristic-rules prompt, 472 tokens, plus the runner's
   16,000-token limit for a reasoning model.
3. The wait. The runner gets --timeout 3600. OpenRouter keeps a connection open while a model
   thinks: 429 of the 4,968 calls of this model's every-order run of systems B to D took over
   300 seconds there, the longest 1,377. A vLLM server sends nothing until a reply is complete, so the runner's usual
   300-second wait would cut off every long reply on Colab.
4. Failed calls. Step 6 makes a second pass that resends only the calls whose latest record is
   a call error, and step 8 counts a call as done only when its latest record is a reply.
5. The names. Results go to MyDrive/thea_runs/nfl_qwen35_reasoning/, in files that end with
   _qwen35_reasoning_colab.jsonl, so they never mix with Qwen 2.5 7B's files.

With --plays extra (30 November 2026, study log entry 79) it builds a second notebook,
nfl_qwen35_extra_colab.ipynb: the same steps for the 149 extra plays of cases_extra/ in
Conditions D and E (heuristics_b and heuristics_c), 2,382 calls on an A100. Its files are named
apart from the first run's.

It is a generated file: edit this script and run it again. Never edit the notebook.

    uvx --with nbformat python make_qwen35_notebook.py --commit <full commit hash>
    uvx --with nbformat python make_qwen35_notebook.py --plays extra --commit <full commit hash>

The commit is the one Colab checks out. It must hold run_trial.py with --timeout, the case files
with the heuristic-rules prompts, and colab/gpu_monitor.py.
"""

import argparse
import re
from pathlib import Path

import make_qwen_notebook as mq
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "nfl_qwen35_reasoning_colab.ipynb"

VLLM_VERSION = mq.VLLM_VERSION  # 0.31.0 registers Qwen3_5ForConditionalGeneration and "qwen3"
MODEL_HF = "Qwen/Qwen3.5-9B"  # the published weights, 19.31 GB in 16-bit
MODEL_REVISION = "c202236235762e1c871ad0ccb60c8ee5ba337b9a"  # read on 22 November 2026
MODEL_ID = "qwen/qwen3.5-9b"  # the runner's name for it, with its reasoning on
MAX_MODEL_LEN = 20480
REQUEST_TIMEOUT_S = 3600
WORKERS = 64  # calls at once; vLLM queues any that do not fit in the card's memory
OUT_SUBDIR = "nfl_qwen35_reasoning"
NAME_SUFFIX = "_qwen35_reasoning_colab.jsonl"
CARD_GB_NEEDED = 39  # an A100 has 40 GB; the weights take about 19

# The heuristics run set of make_qwen_notebook.py, part by part, in its order (a test checks):
# (cases file, two-action plays only?, part name, calls expected).
PARTS = (
    ("cases_200/cases.json", False, "200_usual", 1200),
    ("cases_between/cases.json", False, "between_usual", 600),
    ("position/cases_reordered.json", True, "200_reversed", 588),
    ("position/cases_rotation2.json", False, "200_rotation2", 612),
    ("position/cases_rotation3.json", False, "200_rotation3", 612),
    ("cases_between/cases_reordered.json", False, "between_reordered", 300),
    ("cases_between/cases_rotation2.json", False, "between_rotation2", 300),
    ("cases_between/cases_rotation3.json", False, "between_rotation3", 300),
)
JOBS = [(c, two, f"trial_heuristics_{part}{NAME_SUFFIX}", n) for c, two, part, n in PARTS]

# The 149 extra plays, Conditions D and E, in every order: the same four fields as PARTS.
EXTRA_OUTPUT = HERE / "nfl_qwen35_extra_colab.ipynb"
EXTRA_PARTS = (
    ("cases_extra/cases.json", False, "usual", 894),
    ("cases_extra/cases_reordered.json", False, "reversed", 300),
    ("cases_extra/cases_rotation2.json", False, "rotation2", 594),
    ("cases_extra/cases_rotation3.json", False, "rotation3", 594),
)
EXTRA_JOBS = [(c, two, f"trial_extra_de_{part}{NAME_SUFFIX}", n) for c, two, part, n in EXTRA_PARTS]

EXTRA_INTRO = """\
# Qwen3.5-9B, reasoning on, on the 149 extra plays, Conditions D and E, on Colab

**What it does.** It loads the published 16-bit weights (`Qwen/Qwen3.5-9B`) into vLLM with
thinking on, then runs the study's own runner, `run_trial.py`, against that server at temperature
0.7, with seeds 1 to 3 and at most 16,000 tokens a reply. It sends 2,382 calls: the 149 extra
plays in every order, in Condition D (`heuristics_b`) and Condition E (`heuristics_c`), as this
model answered the 300 earlier plays. Its Conditions A to C run through OpenRouter.

**What you need.**
1. An A100 runtime: Runtime > Change runtime type > A100.
2. The repository. Upload the bundle file to `MyDrive/thea_runs` (`REPO_SOURCE = bundle`), or add
   a Colab secret `GITHUB_TOKEN` (`REPO_SOURCE = github`).

**How long.** About half an hour to set up, then about an hour of calls. This is an estimate from
the first run's mean of about 80 seconds a reply, with 64 calls at once.

**Where the results go.** `MyDrive/thea_runs/nfl_qwen35_extra/`: four files that start with
`trial_extra_de_`, `server_qwen35_reasoning.json`, the session file, the card monitor's file and,
with `USE_CODECARBON` on, CodeCarbon's files; the last three kinds are named with `extra_de`. If the runtime stops, run
steps 1 to 4, then step 6 again: the run skips every call that already has a reply.

**The cost.** Before Run all: connect the runtime, open Colab's resources panel, and type your
compute-unit balance and the units per hour into step 1. Step 8 records the cost, saves to Drive
and ends the runtime.

Run the steps in order. This notebook is generated by `make_qwen35_notebook.py --plays extra`;
do not edit it.
"""

INTRO = """\
# Qwen3.5-9B, reasoning on, in the heuristic-rules trials, on Colab

**Why.** Nine models have answered the two heuristic-rules trials, "B plus the heuristic rules"
(B+H) and "C plus the heuristic rules" (C+H). Each adds System H's six heuristic rules to the
prompt of system B or system C. Qwen3.5-9B with its reasoning on is the tenth model: the plan of
17 November 2026 left it out for time. On Colab the run is faster, and CodeCarbon measures its
energy.

**What it does.** It loads the published 16-bit weights (`Qwen/Qwen3.5-9B`, the precision its
OpenRouter hosts served) into vLLM, an open-source server that answers in the same format as
OpenRouter, with thinking on. Then it runs the study's own runner, `run_trial.py`, against that
server at temperature 0.7, with seeds 1 to 3 and at most 16,000 tokens a reply, as on
OpenRouter. It sends 4,512 calls: all 300 plays in every order, in both trials, three runs each.

**What you need.**
1. An A100 runtime: Runtime > Change runtime type > A100. The weights take about 19 GB of its
   40 GB, and the replies' thinking needs the rest.
2. The repository. Upload the bundle file to `MyDrive/thea_runs` (`REPO_SOURCE = bundle`), or add
   a Colab secret `GITHUB_TOKEN` (`REPO_SOURCE = github`).

**How long.** About half an hour to install vLLM, download the weights and start the server.
Then the calls. On OpenRouter this model wrote 4,348 tokens a reply on average in system G and
5,224 in its every-order run of B to D, so this run writes about 20 to 24 million tokens. At an estimated 2,000
to 3,000 tokens a second for 64 calls at once, that takes about 2 to 3.5 hours. The speed is an
estimate, not a measurement: step 6 prints a line every 50 calls, so the real pace shows within
the first half hour. Keep the browser tab open while it runs.

**The wait for each reply.** The runner gives up on a reply after `REQUEST_TIMEOUT_S` seconds
without a byte from the server, then sends the call again. OpenRouter keeps the connection
alive while a model thinks, so its usual limit of 300 seconds never cut a reply off there: 429
of the 4,968 calls of this model's every-order run of B to D took longer, the longest 1,377
seconds. vLLM sends
nothing until a reply is complete, so this notebook waits up to 3,600 seconds.

**Where the results go.** `MyDrive/thea_runs/nfl_qwen35_reasoning/`: one file per part of the
run (eight), `monitor_qwen35_reasoning_heuristics_every_order.csv` (the card's power and memory
once a second), and `server_qwen35_reasoning.json` (the card, the vLLM version, the weights'
revision and the server's settings). With `USE_CODECARBON` on, CodeCarbon adds its energy in
kilowatt-hours, `codecarbon_qwen35_reasoning_heuristics_every_order.csv`, and its startup lines,
`.log`. Step 8 adds `session_qwen35_reasoning_heuristics_every_order.json`. If the runtime
stops, run steps 1 to 4, then step 6 again: the run skips every call that already has a reply.

**The cost.** Colab bills a runtime until it disconnects, even when nothing runs, and no code
can read the balance or the rate. So before Run all: connect the runtime, open Colab's resources
panel, and type your compute-unit balance (`BALANCE_BEFORE`) and the units per hour it shows
(`UNITS_PER_HOUR`) into step 1. Step 8, the last, writes the session file: the runtime's start
and end, its hours, and its units and cost at that rate. Then it saves every file to Drive and
ends the runtime, so no idle time is billed.

Run the steps in order. This notebook is generated by `make_qwen35_notebook.py`; do not edit it.
"""

SETTINGS_HEAD = """\
#@title 1. Settings
REPO_COMMIT = "%(commit)s"  #@param {type:"string"}
REPO_SOURCE = "bundle"  #@param ["bundle", "github"]
BUNDLE_FILE = "thea_%(short)s.bundle"  #@param {type:"string"}
DRIVE_FOLDER = "thea_runs"  #@param {type:"string"}
VLLM_VERSION = "%(vllm)s"  #@param {type:"string"}
WORKERS = %(workers)d  #@param {type:"integer"}
TEXT_ONLY = True  #@param {type:"boolean"}
MODEL_HF = "%(model_hf)s"
MODEL_REVISION = "%(revision)s"
MODEL_ID = "%(model_id)s"
MAX_MODEL_LEN = %(max_len)d  # the longest prompt, 472 tokens, plus the runner's 16,000-token limit
REQUEST_TIMEOUT_S = %(timeout)d  # each attempt's wait for the server; see the opening text
CARD_GB_NEEDED = %(card_gb)d
DRIVE_ROOT = "/content/drive/MyDrive"
WORK_DIR = "/content"
SERVER_PORT = 8000
SERVER_URL = f"http://localhost:{SERVER_PORT}/v1/chat/completions"
RUN_SET = "heuristic rules, every order, reasoning on"
# Each part: (cases file, two-action plays only?, output file, calls expected). The parts of the
# Qwen 2.5 7B notebook's heuristics run set and of the OpenRouter drivers, in the same order.
JOBS = %(jobs)s
CONDITIONS = ["--conditions", "heuristics_b", "heuristics_c"]
MONITOR_NAME = "monitor_qwen35_reasoning_heuristics_every_order.csv"
"""

# The Qwen 2.5 7B notebook's settings from here on: CodeCarbon, the cost fields and the clocks.
SETTINGS_TAIL_START = "# CodeCarbon (optional): an offline energy tracker beside the card monitor."

SERVER = """\
#@title 4. Download the weights and start the model server (about 19 GB the first time)
import json, subprocess, time, requests
from importlib.metadata import version
from huggingface_hub import snapshot_download

gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                     capture_output=True, text=True).stdout.strip()
print("GPU:", gpu or "none found; choose a GPU runtime first")
try:
    card_gb = float(gpu.split(",")[1].split()[0]) / 1024
except (IndexError, ValueError):
    card_gb = 0
if card_gb and card_gb < CARD_GB_NEEDED:
    print(f"WARNING: this card has {card_gb:.0f} GB. The weights take about 19 GB, and long replies "
          "need room beside them. If the server stops or runs out of memory, choose an A100.")
WEIGHTS_DIR = snapshot_download(MODEL_HF, revision=MODEL_REVISION)
print("Weights:", MODEL_HF, "revision", MODEL_REVISION)
LOG = f"{WORK_DIR}/vllm_server_qwen35.log"


def server_up():
    try:
        return requests.get(f"http://localhost:{SERVER_PORT}/v1/models", timeout=5).ok
    except requests.ConnectionError:
        return False


# --generation-config vllm: only what the runner sends (temperature 0.7, a seed, at most 16,000
# tokens) shapes the reply. This download has no sampling defaults, so the setting changes
# nothing here; it keeps the rule of the study's other Colab notebooks.
# --reasoning-parser qwen3: the thinking goes into its own field, not into the answer.
# --language-model-only (TEXT_ONLY): no image or video input, so no memory is set aside for it.
cmd = ["vllm", "serve", WEIGHTS_DIR, "--served-model-name", MODEL_ID, "--dtype", "bfloat16",
       "--max-model-len", str(MAX_MODEL_LEN), "--port", str(SERVER_PORT),
       "--generation-config", "vllm", "--seed", "0", "--reasoning-parser", "qwen3"]
if TEXT_ONLY:
    cmd.append("--language-model-only")
started = time.time()
if server_up():
    print("A server from an earlier run of this step is already up; using it.")
else:
    log_file = open(LOG, "w")  # stays open while the server writes to it
    server = subprocess.Popen(cmd, stdout=log_file, stderr=subprocess.STDOUT)
    while not server_up():
        if server.poll() is not None:
            log_file.close()
            print(open(LOG).read()[-3000:])
            raise RuntimeError("The server stopped; the end of its log is above.")
        if time.time() - started > 40 * 60:
            raise RuntimeError(f"The server did not start in 40 minutes; read {LOG}.")
        time.sleep(10)
print(f"Server ready after {time.time() - started:.0f} s.")
# vLLM states how many replies of the full window fit in the card's memory at once.
with open(LOG) as fh:
    for line in fh:
        if "Maximum concurrency" in line:
            print(line.strip()[-200:])
# The runtime's facts, for the Colab rule: card, server and version, weights and precision.
info = {"gpu": gpu, "vllm": version("vllm"), "weights": MODEL_HF, "revision": MODEL_REVISION,
        "precision": "bfloat16, no quantization", "max_model_len": MAX_MODEL_LEN,
        "reasoning_parser": "qwen3", "language_model_only": TEXT_ONLY, "workers": WORKERS,
        "request_timeout_s": REQUEST_TIMEOUT_S, "repo_commit": REPO_COMMIT, "server_command": cmd[1:]}
with open(f"{OUT_DIR}/server_qwen35_reasoning.json", "w") as fh:
    json.dump(info, fh, indent=2)
"""

PREFLIGHT = """\
#@title 5. Preflight: three calls with thinking on, written to a separate file
import json, os, subprocess, sys

pre = f"{OUT_DIR}/preflight.jsonl"
if os.path.exists(pre):
    os.remove(pre)
cmd = [sys.executable, "run_trial.py", "--models", MODEL_ID, "--cases", "cases_200/cases.json",
       "--server", SERVER_URL, "--output", pre, "--limit", "3", "--workers", "3",
       "--timeout", str(REQUEST_TIMEOUT_S), *CONDITIONS]
print(subprocess.run(cmd, cwd=NFL_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True).stdout[-1500:])
recs = [json.loads(line) for line in open(pre)] if os.path.exists(pre) else []
for r in recs:
    print(r["case_id"], r["condition"], r["seed"], r["outcome"], r.get("recommended_action"), r.get("call_error"))
    print("    answer:  ", (r.get("raw_output") or "")[:200].replace("\\n", " "))
    print("    thinking:", len(r.get("reasoning_text") or ""), "characters;", r.get("output_tokens"),
          "tokens in all;", r.get("elapsed_s"), "s")
assert len(recs) == 3, "The preflight wrote no records; read the runner's output above."
assert all(r["outcome"] != "call_error" for r in recs), "A call failed; read the errors above."
assert any(r.get("reasoning_text") for r in recs), (
    "No reply carried thinking text, so thinking is off or the parser did not split it. Read the server log.")
assert not any("</think>" in (r.get("raw_output") or "") for r in recs), (
    "An answer holds a </think> tag, so the parser did not split the thinking. Read the server log.")
print("Preflight passed. Run step 6.")
"""

HELP = """\
## If something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| `No file at .../thea_....bundle` | The bundle is not in the Drive folder | Upload it to `MyDrive/thea_runs`, or switch to `github` |
| `WARNING: this card has ... GB` | The card is smaller than an A100 | Choose an A100 runtime |
| `CUDA out of memory` in the server log | The card is too small | Choose an A100 runtime |
| A server error naming `language-model-only` | This vLLM lacks that setting | Set `TEXT_ONLY` to False in step 1 and run steps 1 and 4 again |
| `The server stopped` | vLLM failed to start | Read the end of the log; send it to Joseph |
| `No reply carried thinking text` or `holds a </think> tag` | Thinking is off or not split from the answer | Send Joseph the end of the server log |
| Many `ReadTimeout` call errors in step 6 | Replies take longer than `REQUEST_TIMEOUT_S` | Lower `WORKERS` in step 1, then run steps 1 to 4, step 6 and step 8 again |
| Step 6 stops part way | The runtime ended | Run steps 1 to 4, then step 6 again; it skips every call that has a reply |
| `CodeCarbon did not install` or `did not start` | CodeCarbon failed; the run itself is fine | Nothing; send Joseph the message |
| Step 8 says not every part is complete | A call has no reply | Run steps 1 to 4, then step 6 again, then step 8 (step 2 connects Drive again) |
| The session file says `not typed` | Step 1's balance or rate was left at 0 | Type both before the next Run all; the hours are still recorded |

When step 8 says every part is complete, the results are the eight files step 7 lists, plus the
`monitor_*.csv` file, `server_qwen35_reasoning.json`, the `session_*.json` file that step 8
writes and, with CodeCarbon on, the `codecarbon_*.csv` and `codecarbon_*.log` files, all in
`MyDrive/thea_runs/nfl_qwen35_reasoning/`.
"""


def patched(cell, changes, label):
    """cell with each (old, new) change made. Each old text must occur exactly once, so a change to
    the Qwen 2.5 7B notebook's steps stops the build instead of passing unnoticed."""
    for old, new in changes:
        if cell.count(old) != 1:
            raise SystemExit(f"the Qwen notebook's {label} step changed; update make_qwen35_notebook.py")
        cell = cell.replace(old, new)
    return cell


def settings_cell(values):
    if mq.SETTINGS.count(SETTINGS_TAIL_START) != 1:
        raise SystemExit("the Qwen notebook's settings step changed; update make_qwen35_notebook.py")
    tail = mq.SETTINGS[mq.SETTINGS.index(SETTINGS_TAIL_START):]
    return (SETTINGS_HEAD + tail) % values


def fetch_cell():
    old = 'OUT_DIR = f"{DRIVE_ROOT}/{DRIVE_FOLDER}/nfl_qwen"'
    return patched(mq.FETCH, [(old, old.replace("nfl_qwen", OUT_SUBDIR))], "fetch")


def run_cell():
    return patched(mq.RUN, [
        ("#@title 6. The full run of the run set chosen in step 1 (resumes if stopped)",
         "#@title 6. The full run: 4,512 calls, then a pass that resends any failed call (resumes if stopped)"),
        ('"--workers", str(WORKERS), *CONDITIONS]',
         '"--workers", str(WORKERS),\n               "--timeout", str(REQUEST_TIMEOUT_S), *CONDITIONS]'),
        # The second pass sends only the calls whose latest record is a call error (--resume).
        ("    for cases_file, two_only, name, expected in JOBS:\n",
         "    # Two passes: the second resends only the calls whose latest record is a call error.\n"
         "    for cases_file, two_only, name, expected in JOBS + JOBS:\n"),
        ('print(f"== {name}: {expected} calls expected")',
         'print(f"== {name}: {expected} calls in all; the runner says how many it sends now")'),
    ], "run")


def end_cell():
    """Step 8, counting a call as done only when its latest record is a reply, not a call error."""
    return patched(mq.END, [
        ("    calls, unreadable = set(), 0\n",
         "    latest, unreadable = {}, 0  # for each call: is its latest record a reply?\n"),
        ('            calls.add((r["case_id"], r["condition"], r["seed"]))\n',
         '            latest[(r["case_id"], r["condition"], r["seed"])] = r.get("call_error") is None\n'),
        ('    if len(calls) < expected or unreadable:\n'
         '        incomplete.append(f"{name}: {len(calls)} of {expected}")\n',
         '    calls = sum(latest.values())\n'
         '    if calls < expected or unreadable:\n'
         '        incomplete.append(f"{name}: {calls} of {expected} calls have a reply")\n'),
    ], "end")


def jobs_literal(jobs=None):
    return "[\n" + "".join(f"    {job!r},\n" for job in (jobs or JOBS)) + "]"


def for_the_extra_plays(cells):
    """The first run's cells changed for the 149 extra plays: their parts, names and folder."""
    intro, settings, fetch, install, server, preflight, run, summary, end, help_ = cells
    settings = patched(settings, [
        (jobs_literal(), jobs_literal(EXTRA_JOBS)),
        ('RUN_SET = "heuristic rules, every order, reasoning on"',
         'RUN_SET = "extra plays, Conditions D and E, reasoning on"'),
        ('MONITOR_NAME = "monitor_qwen35_reasoning_heuristics_every_order.csv"',
         'MONITOR_NAME = "monitor_qwen35_reasoning_extra_de.csv"'),
    ], "settings")
    old = f'OUT_DIR = f"{{DRIVE_ROOT}}/{{DRIVE_FOLDER}}/{OUT_SUBDIR}"'
    fetch = patched(fetch, [(old, old.replace(OUT_SUBDIR, "nfl_qwen35_extra"))], "fetch")
    run = patched(run, [("4,512 calls", "2,382 calls")], "run")
    help_ = patched(help_, [
        ("the results are the eight files step 7 lists", "the results are the four files step 7 lists"),
        (f"`MyDrive/thea_runs/{OUT_SUBDIR}/`", "`MyDrive/thea_runs/nfl_qwen35_extra/`"),
    ], "help")
    return [EXTRA_INTRO, settings, fetch, install, server, preflight, run, summary, end, help_]


def build(commit, plays="heuristics"):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit("--commit must be a full 40-character commit hash")
    values = {
        "commit": commit,
        "short": commit[:7],
        "vllm": VLLM_VERSION,
        "workers": WORKERS,
        "model_hf": MODEL_HF,
        "revision": MODEL_REVISION,
        "model_id": MODEL_ID,
        "max_len": MAX_MODEL_LEN,
        "timeout": REQUEST_TIMEOUT_S,
        "card_gb": CARD_GB_NEEDED,
        "jobs": jobs_literal(),
        "codecarbon": mq.CODECARBON_VERSION,
    }
    cells = [
        INTRO,
        settings_cell(values),
        fetch_cell(),
        mq.INSTALL + mq.INSTALL_CODECARBON,
        SERVER,
        PREFLIGHT,
        run_cell(),
        mq.SUMMARY,
        end_cell(),
        HELP,
    ]
    if plays == "extra":
        cells = for_the_extra_plays(cells)
    nb = new_notebook()
    nb.cells = [new_markdown_cell(cells[0]), *map(new_code_cell, cells[1:-1]), new_markdown_cell(cells[-1])]
    for i, cell in enumerate(nb.cells):
        cell.id = f"cell-{i:02d}"  # fixed IDs, so the same commit always builds the same file
    nb.metadata = {
        "accelerator": "GPU",
        "colab": {"gpuType": "A100", "provenance": []},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
    }
    return nb


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[3])
    ap.add_argument("--commit", required=True, help="the full commit hash Colab checks out")
    ap.add_argument("--plays", choices=("heuristics", "extra"), default="heuristics",
                    help="the first run's 300 plays, or the 149 extra plays")
    ap.add_argument("--output")
    args = ap.parse_args()
    output = args.output or str(EXTRA_OUTPUT if args.plays == "extra" else OUTPUT)
    nbformat.write(build(args.commit, args.plays), output)
    print("wrote", output)


if __name__ == "__main__":
    main()
