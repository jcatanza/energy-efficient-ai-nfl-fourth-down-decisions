"""
make_qwen_notebook.py

Builds nfl_qwen_colab.ipynb: a Colab notebook that runs Qwen 2.5 7B Instruct on the football
plays, because OpenRouter stopped serving that model on 10 November 2026. The notebook starts a
vLLM server for the model on the Colab graphics processor and runs the unchanged run_trial.py
against it with --server. Its first run set sends all 1,800 calls of the 200 test plays (200
plays x 3 systems x 3 runs), so every Qwen 2.5 7B reply in the report comes from one server, and
the calls OpenRouter did answer can be compared with the Colab ones.

Since 15 November 2026 step 1 also offers a second run set, "every order and between plays": the
100 between plays in the usual order, and the extra orders that the every-order test needs on both
play sets (two-action plays reversed, three-action plays in rotations 2 and 3), 4,968 calls in all.
Since 17 November 2026 step 1 offers a third run set, "system G, every order": the model in system G
(condition "risk", study log entries 45 and 46) on all 300 plays in every order, 2,256 calls. It
needs a commit that holds G's prompts, 606fb60 or later. Since 19 November 2026 step 1 offers a
fourth run set, "heuristics trials, every order": the model in "B plus the heuristics" and "C plus
the heuristics" (conditions heuristics_b and heuristics_c, study log entry 54) on the same plays and
orders as system G, 4,512 calls. It needs a commit that holds the heuristics prompts, 6ed9c4a or
later. Since 25 November 2026 step 1 offers a fifth run set, the default, "system G without labels,
every order": system G's prompt without its two risk labels (condition risk_no_labels) on the same
plays and orders, 2,256 calls. It needs a commit that holds those prompts, 71deb5c or later. Since
30 November 2026 step 1 offers two run sets for the 149 extra plays of cases_extra/ (study log
entries 78 and 79): Conditions A to C (none, components, risk_no_labels), 3,573 calls on an L4
card, the default, and Conditions D and E (heuristics_b, heuristics_c), 2,382 calls on an A100,
each on the card its Conditions ran on before. They need a commit that holds cases_extra/,
279ffce or later, and the preflight stops on another card. A card
monitor (gpu_monitor.py) samples power and memory during the run, for energy per call.

Since 17 November 2026 the run also starts CodeCarbon's offline tracker beside the card monitor,
as the team note on CodeCarbon proposed (USE_CODECARBON in step 1; version pinned). It is
optional: if it fails to install or start, the run goes on without it. The notebook saves only
its energy and power columns to Drive, so none of its location columns reaches the results.

Since 19 November 2026 a last step, 8, saves every file to Drive and then ends the runtime, once
every part of the run set has a record for each call. Colab bills a runtime until it disconnects,
and the heuristics run's session billed about 95 minutes for under 6 minutes of work (study log
entries 59 and 60). If a part is incomplete, the step saves the files and leaves the runtime on.
Before it saves, it writes session_<run set>.json: the runtime's start (its first process's start
time) and end, its hours, and its units and cost at the hourly rate typed into step 1, with the
balance typed there. No code can read Colab's balance or rate, so both are typed before Run all.

The notebook is a generated file: edit this script and run it again. Never edit the notebook.

    uvx --with nbformat python make_qwen_notebook.py --commit <full commit hash>

The commit is the one Colab checks out; it must hold this script's runner and the 200 cases.
"""

import argparse
import re
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "nfl_qwen_colab.ipynb"

VLLM_VERSION = "0.31.0"  # the version the oil-well queue ran on Colab
MODEL_HF = "Qwen/Qwen2.5-7B-Instruct"  # the published weights
MODEL_ID = "qwen/qwen-2.5-7b-instruct"  # the name the runner and the results use
CODECARBON_VERSION = "3.3.2"  # its tracker and columns checked on 17 Nov 2026

INTRO = """\
# Qwen 2.5 7B on the football plays, on Colab

**Why.** OpenRouter stopped serving Qwen 2.5 7B Instruct during the 200-play run of
10 November 2026, so 541 of its calls got no reply. This notebook runs the model on a Colab
graphics processor instead.

**What it does.** It loads the published weights (`Qwen/Qwen2.5-7B-Instruct`) into vLLM, an
open-source server that answers in the same format as OpenRouter. Then it runs the study's own
runner, `run_trial.py`, against that server, at temperature 0.7 with seeds 1 to 3, exactly as on
OpenRouter. Step 1 chooses one of the seven run sets below. The third, fourth and fifth (system G,
the heuristics trials and G without its labels) cover the 300 earlier plays: the 200 test plays
and the 100 between plays. The sixth and seventh cover the 149 extra plays.

**What you need.**
1. A GPU runtime: Runtime > Change runtime type. The extra plays' Conditions A to C need an L4,
   and their Conditions D and E need an A100; step 5 stops on another card. The earlier run sets
   take either. The weights need about 16 GB of graphics memory.
2. The repository. Either upload the bundle file to the Drive folder in step 1
   (`REPO_SOURCE = bundle`), or add a Colab secret `GITHUB_TOKEN` (`REPO_SOURCE = github`).

**How long.** About 20 to 40 minutes, most of it the vLLM install and the model download.

**Seven run sets (step 1, `RUN_SET`).**
- `200 plays, usual order`: 1,800 calls, the 200 test plays in systems B, C and D, 3 runs each.
- `every order and between plays` (added 15 November 2026): 4,968 calls. The 100 between plays
  in the usual order (900), and the extra orders of the every-order test: two-action plays with
  the actions reversed, three-action plays in rotations 2 and 3, on the 100 between plays (1,350)
  and the 200 test plays (2,718).
- `system G, every order` (added 17 November 2026): 2,256 calls in system G alone, with each
  action's expected points and two risk labels added to system C's prompt. All 300 plays in the
  usual order (900), and the same extra orders as above (1,356). The last every-order run took
  about 20 minutes for 4,968 calls on an L4, so this one should take about 10.
- `heuristics trials, every order` (added 19 November 2026): 4,512 calls in two systems, "B plus
  the heuristics" and "C plus the heuristics". Each adds System H's six heuristics to the prompt
  of system B or system C. The same plays and orders as system G, twice as many calls. The
  every-order run took about 20 minutes for 4,968 calls on an L4, so this one should take about 20.
- `system G without labels, every order` (added 25 November 2026): 2,256 calls in
  system G with the two risk labels left out, so the prompt adds only each action's expected
  points to system C's. The same plays and orders as system G; it should take about 10 minutes.
- `extra plays, Conditions A to C` (added 30 November 2026, the default; L4): 3,573 calls, the 149
  extra plays in every order. Condition A is the prompt of system B, B that of system C, and C that
  of system G without its labels. By the earlier pace it should take about 15 minutes.
- `extra plays, Conditions D and E` (added 30 November 2026; A100): 2,382 calls on the same plays
  and orders, with the heuristic rules added to the prompts of Conditions A and B. By the earlier
  pace it should take about 5 minutes.

**Where the results go.** `MyDrive/thea_runs/nfl_qwen/`, one file per part of the run set, plus
`monitor_<run set>.csv`, the card's power and memory once a second. With `USE_CODECARBON` on,
CodeCarbon adds `codecarbon_<run set>.csv`, its energy in kilowatt-hours, and
`codecarbon_<run set>.log`, its startup lines, which say how it measured the processor. If the
runtime stops, run the steps again: the run skips every call that already has a record.

**The cost.** Colab bills a runtime until it disconnects, even when nothing runs, and no code
can read the balance or the rate. So before Run all: connect the runtime, open Colab's resources
panel, and type your compute-unit balance (`BALANCE_BEFORE`) and the units per hour it shows
(`UNITS_PER_HOUR`) into step 1. Step 8, the last, writes `session_<run set>.json`: the runtime's
start and end, its hours, and its units and cost at that rate. Then it saves every file to Drive
and ends the runtime, so no idle time is billed.

Run the steps in order. This notebook is generated by `make_qwen_notebook.py`; do not edit it.
"""

SETTINGS = """\
#@title 1. Settings
REPO_COMMIT = "%(commit)s"  #@param {type:"string"}
REPO_SOURCE = "bundle"  #@param ["bundle", "github"]
BUNDLE_FILE = "thea_%(short)s.bundle"  #@param {type:"string"}
DRIVE_FOLDER = "thea_runs"  #@param {type:"string"}
VLLM_VERSION = "%(vllm)s"  #@param {type:"string"}
WORKERS = 16  #@param {type:"integer"}
MODEL_HF = "%(model_hf)s"
MODEL_ID = "%(model_id)s"
MAX_MODEL_LEN = 4096  # a prompt of a few hundred tokens plus the 1,500-token reply limit
DRIVE_ROOT = "/content/drive/MyDrive"
WORK_DIR = "/content"
SERVER_PORT = 8000
SERVER_URL = f"http://localhost:{SERVER_PORT}/v1/chat/completions"
RUN_SET = "extra plays, Conditions A to C"  #@param ["200 plays, usual order", "every order and between plays", "system G, every order", "heuristics trials, every order", "system G without labels, every order", "extra plays, Conditions A to C", "extra plays, Conditions D and E"]
# Each part: (cases file, two-action plays only?, output file, calls expected)
RUN_SETS = {
    "200 plays, usual order": [
        ("cases_200/cases.json", False, "trial_200_qwen_colab.jsonl", 1800),
    ],
    "every order and between plays": [
        ("cases_between/cases.json", False, "trial_between_usual_qwen_colab.jsonl", 900),
        ("cases_between/cases_reordered.json", False, "trial_between_reordered_qwen_colab.jsonl", 450),
        ("cases_between/cases_rotation2.json", False, "trial_between_rotation2_qwen_colab.jsonl", 450),
        ("cases_between/cases_rotation3.json", False, "trial_between_rotation3_qwen_colab.jsonl", 450),
        ("position/cases_reordered.json", True, "trial_200_reversed_qwen_colab.jsonl", 882),
        ("position/cases_rotation2.json", False, "trial_200_rotation2_qwen_colab.jsonl", 918),
        ("position/cases_rotation3.json", False, "trial_200_rotation3_qwen_colab.jsonl", 918),
    ],
    "system G, every order": [
        ("cases_200/cases.json", False, "trial_g_200_usual_qwen_colab.jsonl", 600),
        ("cases_between/cases.json", False, "trial_g_between_usual_qwen_colab.jsonl", 300),
        ("position/cases_reordered.json", True, "trial_g_200_reversed_qwen_colab.jsonl", 294),
        ("position/cases_rotation2.json", False, "trial_g_200_rotation2_qwen_colab.jsonl", 306),
        ("position/cases_rotation3.json", False, "trial_g_200_rotation3_qwen_colab.jsonl", 306),
        ("cases_between/cases_reordered.json", False, "trial_g_between_reordered_qwen_colab.jsonl", 150),
        ("cases_between/cases_rotation2.json", False, "trial_g_between_rotation2_qwen_colab.jsonl", 150),
        ("cases_between/cases_rotation3.json", False, "trial_g_between_rotation3_qwen_colab.jsonl", 150),
    ],
    # The OpenRouter drivers' parts and names (rules_page/run_heuristics_trials.sh), two systems each.
    "heuristics trials, every order": [
        ("cases_200/cases.json", False, "trial_heuristics_200_usual_qwen_colab.jsonl", 1200),
        ("cases_between/cases.json", False, "trial_heuristics_between_usual_qwen_colab.jsonl", 600),
        ("position/cases_reordered.json", True, "trial_heuristics_200_reversed_qwen_colab.jsonl", 588),
        ("position/cases_rotation2.json", False, "trial_heuristics_200_rotation2_qwen_colab.jsonl", 612),
        ("position/cases_rotation3.json", False, "trial_heuristics_200_rotation3_qwen_colab.jsonl", 612),
        ("cases_between/cases_reordered.json", False, "trial_heuristics_between_reordered_qwen_colab.jsonl", 300),
        ("cases_between/cases_rotation2.json", False, "trial_heuristics_between_rotation2_qwen_colab.jsonl", 300),
        ("cases_between/cases_rotation3.json", False, "trial_heuristics_between_rotation3_qwen_colab.jsonl", 300),
    ],
    # G without its two risk labels (25 November 2026): the same parts as system G.
    "system G without labels, every order": [
        ("cases_200/cases.json", False, "trial_g_no_labels_200_usual_qwen_colab.jsonl", 600),
        ("cases_between/cases.json", False, "trial_g_no_labels_between_usual_qwen_colab.jsonl", 300),
        ("position/cases_reordered.json", True, "trial_g_no_labels_200_reversed_qwen_colab.jsonl", 294),
        ("position/cases_rotation2.json", False, "trial_g_no_labels_200_rotation2_qwen_colab.jsonl", 306),
        ("position/cases_rotation3.json", False, "trial_g_no_labels_200_rotation3_qwen_colab.jsonl", 306),
        ("cases_between/cases_reordered.json", False, "trial_g_no_labels_between_reordered_qwen_colab.jsonl", 150),
        ("cases_between/cases_rotation2.json", False, "trial_g_no_labels_between_rotation2_qwen_colab.jsonl", 150),
        ("cases_between/cases_rotation3.json", False, "trial_g_no_labels_between_rotation3_qwen_colab.jsonl", 150),
    ],
    # The 149 extra plays (30 November 2026), Conditions A to C: run on an L4.
    "extra plays, Conditions A to C": [
        ("cases_extra/cases.json", False, "trial_extra_abc_usual_qwen_colab.jsonl", 1341),
        ("cases_extra/cases_reordered.json", False, "trial_extra_abc_reversed_qwen_colab.jsonl", 450),
        ("cases_extra/cases_rotation2.json", False, "trial_extra_abc_rotation2_qwen_colab.jsonl", 891),
        ("cases_extra/cases_rotation3.json", False, "trial_extra_abc_rotation3_qwen_colab.jsonl", 891),
    ],
    # The same plays, Conditions D and E: run on an A100.
    "extra plays, Conditions D and E": [
        ("cases_extra/cases.json", False, "trial_extra_de_usual_qwen_colab.jsonl", 894),
        ("cases_extra/cases_reordered.json", False, "trial_extra_de_reversed_qwen_colab.jsonl", 300),
        ("cases_extra/cases_rotation2.json", False, "trial_extra_de_rotation2_qwen_colab.jsonl", 594),
        ("cases_extra/cases_rotation3.json", False, "trial_extra_de_rotation3_qwen_colab.jsonl", 594),
    ],
}
JOBS = RUN_SETS[RUN_SET]
# The runner sends systems B, C and D unless told otherwise; system G, the heuristics trials and G
# without its labels must be named.
CONDITIONS = {"system G, every order": ["--conditions", "risk"],
              "heuristics trials, every order": ["--conditions", "heuristics_b", "heuristics_c"],
              "system G without labels, every order": ["--conditions", "risk_no_labels"],
              "extra plays, Conditions A to C": ["--conditions", "none", "components", "risk_no_labels"],
              "extra plays, Conditions D and E": ["--conditions", "heuristics_b", "heuristics_c"]}.get(RUN_SET, [])
# The card each of the extra run sets must run on, as its Conditions did before.
CARD_NEEDED = {"extra plays, Conditions A to C": "L4",
               "extra plays, Conditions D and E": "A100"}.get(RUN_SET)
MONITOR_NAME = "monitor_" + {"200 plays, usual order": "200_usual", "every order and between plays": "every_order",
                             "system G, every order": "g_every_order",
                             "heuristics trials, every order": "heuristics_every_order",
                             "system G without labels, every order": "g_no_labels_every_order",
                             "extra plays, Conditions A to C": "extra_abc",
                             "extra plays, Conditions D and E": "extra_de"}[RUN_SET] + ".csv"
# CodeCarbon (optional): an offline energy tracker beside the card monitor. Only these columns
# are saved to Drive; its location columns (country, region, longitude, latitude) never are.
USE_CODECARBON = True  #@param {type:"boolean"}
CODECARBON_VERSION = "%(codecarbon)s"
CODECARBON_NAME = MONITOR_NAME.replace("monitor_", "codecarbon_").replace(".csv", "")
CODECARBON_KEEP = ["timestamp", "duration", "energy_consumed", "gpu_energy", "cpu_energy",
                   "ram_energy", "gpu_power", "cpu_power", "ram_power", "gpu_model", "cpu_model",
                   "tracking_mode", "codecarbon_version"]
# The cost of this runtime. Colab shows the balance and the hourly rate only in its resources
# panel, and no code can read them. So connect the runtime, open the panel, type both numbers
# here, then choose Run all. Step 8 times the runtime from its start to the moment it ends it,
# so the units it records leave out any idle time. A 0 means "not typed".
BALANCE_BEFORE = 0.0  #@param {type:"number"}
UNITS_PER_HOUR = 0.0  #@param {type:"number"}
UNIT_PRICE_USD = 0.10  # Colab sells compute units at $10 for 100
SESSION_NAME = MONITOR_NAME.replace("monitor_", "session_").replace(".csv", ".json")

def runtime_start():
    \"\"\"When the runtime's first process started, in seconds since 1970: when Colab assigned
    this runtime. None if the system does not say.\"\"\"
    import os, time
    try:
        with open("/proc/1/stat") as fh:
            # Field 22, the start in clock ticks after boot; the fields after ")" begin at 3.
            ticks = int(fh.read().rsplit(")", 1)[1].split()[19])
        with open("/proc/uptime") as fh:
            booted = time.time() - float(fh.read().split()[0])
        return booted + ticks / os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, IndexError):
        return None

# A second clock: the first time step 1 ran on this runtime. If Colab hands out a runtime whose
# first process started earlier, the gap between the two clocks shows it in the session file.
FIRST_STEP_1_FILE = f"{WORK_DIR}/first_step_1_time"
try:
    import os, time
    if not os.path.exists(FIRST_STEP_1_FILE):
        with open(FIRST_STEP_1_FILE, "w") as fh:
            fh.write(str(time.time()))
except OSError:
    pass
"""

FETCH = """\
#@title 2. Connect Drive and fetch the repository
import base64, os, subprocess

from google.colab import drive

drive.mount("/content/drive")
OUT_DIR = f"{DRIVE_ROOT}/{DRIVE_FOLDER}/nfl_qwen"
os.makedirs(OUT_DIR, exist_ok=True)

secret = None  # text to hide if git ever prints it
git_env = dict(os.environ)
if REPO_SOURCE == "bundle":
    # A bundle is one file that holds the repository with its history, so every commit hash stays the same.
    clone_source = f"{DRIVE_ROOT}/{DRIVE_FOLDER}/{BUNDLE_FILE}"
    if not os.path.exists(clone_source):
        raise RuntimeError(f"No file at {clone_source}. Upload the bundle to that Drive folder, or change BUNDLE_FILE in step 1.")
else:
    # The GitHub route needs a classic personal access token with the repo scope.
    from google.colab import userdata
    try:
        github_token = userdata.get("GITHUB_TOKEN")
    except Exception:
        raise RuntimeError("Add a Colab secret named GITHUB_TOKEN (a classic token with the repo scope) and switch "
                           "Notebook access on. Then run this cell again, or use REPO_SOURCE = bundle.")
    # The token travels in the environment of the git process only. It is never printed or written to .git/config.
    secret = base64.b64encode(f"x-access-token:{github_token}".encode()).decode()
    git_env.update({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraHeader",
                    "GIT_CONFIG_VALUE_0": f"Authorization: Basic {secret}"})
    clone_source = "https://github.com/Geo-Lu-Zhu/thea.git"

def git(*args, cwd=None):
    done = subprocess.run(["git", *args], cwd=cwd, env=git_env, capture_output=True, text=True)
    if done.returncode:
        message = done.stderr.strip()[-400:]
        raise RuntimeError(f"git {args[0]} failed: {message.replace(secret, '***') if secret else message}")
    return done.stdout

REPO_DIR = f"{WORK_DIR}/thea"
if not os.path.isdir(f"{REPO_DIR}/.git"):
    git("clone", clone_source, REPO_DIR)
git("fetch", "origin", cwd=REPO_DIR)
git("checkout", "--detach", REPO_COMMIT, cwd=REPO_DIR)
dirty = git("status", "--porcelain", "--untracked-files=no", cwd=REPO_DIR).strip()
if dirty:
    raise RuntimeError("The clone has uncommitted changes, so records would be marked dirty:\\n" + dirty)
NFL_DIR = f"{REPO_DIR}/checkpoint7/nfl-fourth-down"
print("Repository at commit", git("rev-parse", "HEAD", cwd=REPO_DIR).strip(), "| results go to", OUT_DIR)
"""

INSTALL = """\
#@title 3. Install vLLM (several minutes)
import subprocess, sys

done = subprocess.run([sys.executable, "-m", "pip", "install", "-q", f"vllm=={VLLM_VERSION}", "requests"],
                      capture_output=True, text=True)
print(done.stdout[-1500:])
if done.returncode:
    print(done.stderr[-3000:])
    raise RuntimeError("pip install failed; the last lines of its error are above.")
from importlib.metadata import version
print("vLLM", version("vllm"), "installed. If a later step says CUDA or torch does not match, "
      "use Runtime > Restart session and run steps 1 to 3 again.")
"""

# Only this notebook adds CodeCarbon to step 3. make_gemma4_notebook.py reuses INSTALL as it is,
# and its settings define no USE_CODECARBON.
INSTALL_CODECARBON = """\
if USE_CODECARBON:
    # A separate install, so a CodeCarbon failure cannot stop the run.
    cc = subprocess.run([sys.executable, "-m", "pip", "install", "-q", f"codecarbon=={CODECARBON_VERSION}"],
                        capture_output=True, text=True)
    if cc.returncode:
        USE_CODECARBON = False
        print(cc.stderr[-1500:])
        print("CodeCarbon did not install; the run goes on without it.")
    else:
        print("CodeCarbon", version("codecarbon"), "installed.")
"""

SERVER = """\
#@title 4. Start the model server (downloads about 15 GB the first time)
import subprocess, time, requests

gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
                     capture_output=True, text=True).stdout.strip()
print("GPU:", gpu or "none found; choose a GPU runtime first")
LOG = f"{WORK_DIR}/vllm_server.log"


def server_up():
    try:
        return requests.get(f"http://localhost:{SERVER_PORT}/v1/models", timeout=5).ok
    except requests.ConnectionError:
        return False


started = time.time()
if server_up():
    print("A server from an earlier run of this step is already up; using it.")
else:
    # --generation-config vllm: use vLLM's own sampling defaults, so only what the runner sends
    # (temperature 0.7, a seed, at most 1,500 tokens) shapes the reply, not the defaults in the
    # model's download (which would add top_p 0.8 and a repetition penalty).
    log_file = open(LOG, "w")  # stays open while the server writes to it
    server = subprocess.Popen(
        ["vllm", "serve", MODEL_HF, "--served-model-name", MODEL_ID, "--dtype", "bfloat16",
         "--max-model-len", str(MAX_MODEL_LEN), "--port", str(SERVER_PORT),
         "--generation-config", "vllm", "--seed", "0"],
        stdout=log_file, stderr=subprocess.STDOUT)
    while not server_up():
        if server.poll() is not None:
            log_file.close()
            print(open(LOG).read()[-3000:])
            raise RuntimeError("The server stopped; the end of its log is above.")
        if time.time() - started > 20 * 60:
            raise RuntimeError(f"The server did not start in 20 minutes; read {LOG}.")
        time.sleep(10)
print(f"Server ready after {time.time() - started:.0f} s.")
"""

PREFLIGHT = """\
#@title 5. Preflight: three calls, written to a separate file
import json, subprocess, sys

if CARD_NEEDED:
    card = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                          capture_output=True, text=True).stdout.strip()
    assert CARD_NEEDED in card, (f"This run set needs the {CARD_NEEDED} card, as its Conditions ran before; "
                                 f"this runtime has {card or 'no card'}. Change the runtime type, then run steps 1 to 5.")
pre = f"{OUT_DIR}/preflight.jsonl"
if os.path.exists(pre):
    os.remove(pre)
cmd = [sys.executable, "run_trial.py", "--models", MODEL_ID, "--cases", "cases_200/cases.json",
       "--server", SERVER_URL, "--output", pre, "--limit", "3", "--workers", "3", *CONDITIONS]
print(subprocess.run(cmd, cwd=NFL_DIR, capture_output=True, text=True).stdout[-1500:])
for line in open(pre):
    r = json.loads(line)
    print(r["case_id"], r["condition"], r["seed"], r["outcome"], r["recommended_action"], r.get("call_error"))
    print("   ", (r.get("raw_output") or "")[:300].replace("\\n", " "))
assert all(json.loads(l)["outcome"] != "call_error" for l in open(pre)), "A call failed; read the errors above."
print("Preflight passed. Run step 6.")
"""

RUN = """\
#@title 6. The full run of the run set chosen in step 1 (resumes if stopped)
import json, os, subprocess, sys, time

def two_action_ids(path):
    data = json.load(open(f"{NFL_DIR}/{path}"))
    cases = data if isinstance(data, list) else data["cases"]
    return [c["case_id"] for c in cases if len(c["actions"]) == 2]

# The card monitor samples power and memory once a second. The first 60 seconds, before any
# call, give the idle power, so the energy of the calls can be measured above it.
monitor_csv = f"{OUT_DIR}/{MONITOR_NAME}"
stop_file = f"{WORK_DIR}/stop_monitor"
if os.path.exists(stop_file):
    os.remove(stop_file)
if os.path.exists(monitor_csv):
    # A rerun starts a fresh file, so its first 60 seconds are again a clean idle window.
    os.replace(monitor_csv, monitor_csv.replace(".csv", f"_before_{int(time.time())}.csv"))
monitor = subprocess.Popen([sys.executable, f"{NFL_DIR}/colab/gpu_monitor.py", monitor_csv, stop_file])

# CodeCarbon (optional) runs beside the card monitor. It reads the same card counter through
# NVIDIA's driver; it measures the processor only where the machine exposes its energy counters
# and otherwise estimates it, and it always estimates the memory. Its startup lines, saved to the
# .log file, say which. Offline mode makes no network lookup; the country only sets its carbon
# figure, which the study does not use. Its total includes the idle minute, so compare it with the
# monitor's total energy, not with the energy above idle.
tracker = None
cc_log = None
cc_full = f"{WORK_DIR}/{CODECARBON_NAME}_full.csv"
cc_csv = f"{OUT_DIR}/{CODECARBON_NAME}.csv"
cc_log_path = f"{OUT_DIR}/{CODECARBON_NAME}.log"
if USE_CODECARBON:
    try:
        import logging
        from codecarbon import OfflineEmissionsTracker
        # A rerun keeps the earlier files under a new name, as the card monitor does.
        for path in (cc_full, cc_csv, cc_log_path):
            if os.path.exists(path):
                root, ext = os.path.splitext(path)
                os.replace(path, f"{root}_before_{int(time.time())}{ext}")
        # One log file per run: drop a handler left by an earlier run of this step.
        cc_logger = logging.getLogger("codecarbon")
        for handler in list(cc_logger.handlers):
            if isinstance(handler, logging.FileHandler):
                cc_logger.removeHandler(handler)
                handler.close()
        cc_log = logging.FileHandler(cc_log_path, mode="w")
        cc_logger.addHandler(cc_log)
        tracker = OfflineEmissionsTracker(
            country_iso_code="USA", tracking_mode="machine", measure_power_secs=1,
            output_dir=WORK_DIR, output_file=os.path.basename(cc_full),
            project_name=CODECARBON_NAME, log_level="warning")
        tracker.start()
        print("CodeCarbon started.")
    except Exception as err:
        tracker = None
        print("CodeCarbon did not start; the run goes on without it:", err)

try:
    print("Card monitor started; measuring idle power for 60 seconds.")
    time.sleep(60)
    # Two passes: the second resends only the calls whose latest record is a call error.
    for cases_file, two_only, name, expected in JOBS + JOBS:
        out = f"{OUT_DIR}/{name}"
        cmd = [sys.executable, "run_trial.py", "--models", MODEL_ID, "--cases", cases_file,
               "--server", SERVER_URL, "--output", out, "--resume", "--workers", str(WORKERS), *CONDITIONS]
        if two_only:
            cmd += ["--case-ids", *two_action_ids(cases_file)]
        print(f"== {name}: {expected} calls in all; the runner says how many it sends now")
        proc = subprocess.Popen(cmd, cwd=NFL_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            print(line, end="")
        if proc.wait():
            raise RuntimeError(f"run_trial.py stopped with an error on {name}; read its output above.")
finally:
    # Stop the monitor, so it closes its file: Colab's Drive link uploads a file only once it is closed.
    open(stop_file, "w").close()
    monitor.wait(timeout=30)
    print("The card monitor has stopped; its file is", monitor_csv)
    if tracker is not None:
        try:
            import csv
            tracker.stop()
            with open(cc_full) as src, open(cc_csv, "w", newline="") as dst:
                out = csv.DictWriter(dst, fieldnames=CODECARBON_KEEP)
                out.writeheader()
                for row in csv.DictReader(src):
                    out.writerow({k: row.get(k, "") for k in CODECARBON_KEEP})
            print("CodeCarbon has stopped; its energy columns, in kWh, are in", cc_csv)
        except Exception as err:
            print("CodeCarbon did not finish; the run's results are not affected:", err)
    if cc_log is not None:
        # Close the log, so Colab's Drive link uploads it.
        logging.getLogger("codecarbon").removeHandler(cc_log)
        cc_log.close()
print("Results in", OUT_DIR)
"""

# Step 6 starts with this repair in the notebooks for the Qwen runs still to come (30 November
# 2026). It goes before the card monitor starts. The first Qwen3.5-9B run's notebook keeps the
# step it ran with.
REPAIR_BEFORE = "# The card monitor samples power and memory once a second."
REPAIR = """\
# A runtime that ends mid-write can leave half a record in a results file, and the runner cannot
# read such a file. Remove that line, so the runner sends its call again; keep a copy of the file.
def readable(line):
    try:
        json.loads(line)
        return True
    except ValueError:  # cut off, possibly inside a character
        return False

for _, _, name, _ in JOBS:
    path = f"{OUT_DIR}/{name}"
    if not os.path.exists(path):
        continue
    with open(path, "rb") as fh:
        text = fh.read()
    lines = [line for line in text.split(b"\\n") if line.strip()]
    good = [line for line in lines if readable(line)]
    if len(good) == len(lines) and (not text or text.endswith(b"\\n")):
        continue
    kept = f"{path}.before_repair_{int(time.time())}.bak"
    with open(kept, "wb") as fh:
        fh.write(text)
    with open(path + ".tmp", "wb") as fh:
        fh.write(b"".join(line + b"\\n" for line in good))
    os.replace(path + ".tmp", path)
    print(f"Repaired {name}: removed {len(lines) - len(good)} unreadable line(s); the old file is {kept}")

"""

SUMMARY = """\
#@title 7. Summary (run it at any time after step 1)
import json, os
from collections import Counter

for cases_file, two_only, name, expected in JOBS:
    path = f"{OUT_DIR}/{name}"
    if not os.path.exists(path):
        print(f"{name}: no file yet")
        continue
    last = {}
    for line in open(path):
        r = json.loads(line)
        last[(r["case_id"], r["condition"], r["seed"])] = r
    secs = [r["elapsed_s"] for r in last.values() if r.get("elapsed_s")]
    mean = f"{sum(secs) / len(secs):.1f} s a call" if secs else "no times"
    print(f"{name}: {len(last)} of {expected} calls have a record; {dict(Counter(r['outcome'] for r in last.values()))}; {mean}")
"""

END = """\
#@title 8. Record the cost, save to Drive and end the runtime (the last step)
# Colab bills a runtime until it disconnects, even when nothing runs. On 19 November 2026 the
# heuristics run's work took under 6 minutes, but its session billed 10.65 compute units, about
# 95 minutes of an A100 (study log entry 59). With Run all, this step runs as soon as step 7 is
# done. It writes the session file (the runtime's start and end, its hours, and its units and
# cost at the rate typed in step 1), saves every file to Drive, and then ends the runtime.
import json, os, subprocess, time
from datetime import datetime, timezone
from google.colab import drive, runtime

# An earlier run of this step unmounted Drive; mount it again before reading or writing there.
if not os.path.isdir(OUT_DIR):
    drive.mount("/content/drive")

incomplete = []
for cases_file, two_only, name, expected in JOBS:
    path = f"{OUT_DIR}/{name}"
    latest, unreadable = {}, 0  # for each call: is its latest record a reply?
    if os.path.exists(path):
        for line in open(path):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except ValueError:  # a line cut off when a runtime ended mid-write
                unreadable += 1
                continue
            latest[(r["case_id"], r["condition"], r["seed"])] = r.get("call_error") is None
    calls = sum(latest.values())
    if calls < expected or unreadable:
        incomplete.append(f"{name}: {calls} of {expected} calls have a reply")

def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")

def gpu_name():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return out or "not recorded"
    except (OSError, subprocess.SubprocessError):
        return "not recorded"

# The session file covers this runtime only: a run that resumed on a new runtime keeps the
# earlier file under a new name, as the card monitor does.
start, end = runtime_start(), time.time()
try:
    with open(FIRST_STEP_1_FILE) as fh:
        first_step_1 = float(fh.read())
except (OSError, ValueError):
    first_step_1 = None
hours = None if start is None else (end - start) / 3600
units = None if hours is None or not UNITS_PER_HOUR else UNITS_PER_HOUR * hours
session = {
    "run_set": RUN_SET,
    "gpu": gpu_name(),
    "runtime_start_utc": "not recorded" if start is None else utc(start),
    "first_step_1_utc": "not recorded" if first_step_1 is None else utc(first_step_1),
    "minutes_from_runtime_start_to_step_1": ("not recorded" if None in (start, first_step_1)
                                             else round((first_step_1 - start) / 60, 1)),
    "runtime_end_utc": utc(end),
    "hours": "not recorded" if hours is None else round(hours, 4),
    "units_per_hour_typed": UNITS_PER_HOUR or "not typed",
    "units": "not recorded" if units is None else round(units, 3),
    "cost_usd": "not recorded" if units is None else round(units * UNIT_PRICE_USD, 3),
    "unit_price_usd": UNIT_PRICE_USD,
    "balance_before_typed": BALANCE_BEFORE or "not typed",
    "balance_after_expected": (round(BALANCE_BEFORE - units, 2)
                               if BALANCE_BEFORE and units is not None else "not recorded"),
    "every_part_complete": not incomplete,
}
session_path = f"{OUT_DIR}/{SESSION_NAME}"
if os.path.exists(session_path):
    os.replace(session_path, session_path.replace(".json", f"_before_{int(end)}.json"))
with open(session_path, "w") as fh:
    json.dump(session, fh, indent=2)
for key, value in session.items():
    print(f"{key}: {value}")

# Write every file still waiting to reach Drive. If this fails, the runtime stays on.
drive.flush_and_unmount()
print("Every file is saved to Drive, in", OUT_DIR)
if incomplete:
    print("Not every part is complete, so the runtime stays on:", "; ".join(incomplete))
    print("Run steps 1 to 4, then step 6 again; or end it with Runtime > Disconnect and delete runtime.")
else:
    print("Every part is complete. Ending the runtime now, so the billing stops.")
    runtime.unassign()
"""

HELP = """\
## If something goes wrong

| What you see | What it means | What to do |
|---|---|---|
| `No file at .../thea_....bundle` | The bundle is not in the Drive folder | Upload it to `MyDrive/thea_runs`, or switch to `github` |
| `CUDA out of memory` in the server log | The GPU is too small | Choose an L4 or A100 runtime |
| `The server stopped` | vLLM failed to start | Read the end of the log; send it to Joseph |
| Step 6 stops part way | The runtime ended | Run steps 1 to 4, then step 6 again; it skips finished calls and repairs a half-written line |
| `CodeCarbon did not install` or `did not start` | CodeCarbon failed; the run itself is fine | Nothing; send Joseph the message |
| Step 8 says not every part is complete | A call has no reply, or step 6 stopped before the end | Run steps 1 to 4, then step 6 again, then step 8 |
| The session file says `not typed` | Step 1's balance or rate was left at 0 | Type both before the next Run all; the hours are still recorded |

When step 7 shows every part complete, the results are the files it lists, plus the
`monitor_*.csv` file, the `session_*.json` file that step 8 writes and, with CodeCarbon on, the
`codecarbon_*.csv` and `codecarbon_*.log` files, all in `MyDrive/thea_runs/nfl_qwen/`.
"""


def with_repair(run):
    """The run step with the repair placed before the card monitor starts."""
    if run.count(REPAIR_BEFORE) != 1:
        raise SystemExit("the run step changed; update REPAIR_BEFORE")
    return run.replace(REPAIR_BEFORE, REPAIR + REPAIR_BEFORE)


def build(commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise SystemExit("--commit must be a full 40-character commit hash")
    values = {
        "commit": commit,
        "short": commit[:7],
        "vllm": VLLM_VERSION,
        "model_hf": MODEL_HF,
        "model_id": MODEL_ID,
        "codecarbon": CODECARBON_VERSION,
    }
    nb = new_notebook()
    nb.cells = [
        new_markdown_cell(INTRO),
        new_code_cell(SETTINGS % values),
        new_code_cell(FETCH),
        new_code_cell(INSTALL + INSTALL_CODECARBON),
        new_code_cell(SERVER),
        new_code_cell(PREFLIGHT),
        new_code_cell(with_repair(RUN)),
        new_code_cell(SUMMARY),
        new_code_cell(END),
        new_markdown_cell(HELP),
    ]
    nb.metadata = {
        "accelerator": "GPU",
        "colab": {"gpuType": "L4", "provenance": []},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
    }
    return nb


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[3])
    ap.add_argument(
        "--commit", required=True, help="the full commit hash Colab checks out"
    )
    ap.add_argument("--output", default=str(OUTPUT))
    args = ap.parse_args()
    nbformat.write(build(args.commit), args.output)
    print("wrote", args.output)


if __name__ == "__main__":
    main()
