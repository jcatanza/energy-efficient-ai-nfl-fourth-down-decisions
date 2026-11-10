"""Build a one-file web page for hand-labeling the 50 reasons in judge/labels_sheet.csv.

The page shows one reason at a time in a large text box, with a button for each offered action
and one for "unclear". A list down the side links to every reason and marks the ones done.
Labels are kept in the browser while you work. "Download labels" saves a CSV with the same
columns as labels_sheet.csv and the your_label column filled in, which score_judge.py reads.

The page needs no internet connection and loads nothing from outside the file.

    python judge/make_label_page.py --out PATH.html
    python judge/make_label_page.py --sheet judge/labels_sheet_2.csv --out PATH.html
"""

import argparse
import csv
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHEET = HERE / "labels_sheet.csv"

ACTION_TEXT = {
    "try_for_first_down": "Try for a first down",
    "field_goal": "Attempt a field goal",
    "punt": "Punt",
    "unclear": "Unclear",
}
# Button names: the actions and "unclear" for the reason sheets, right and wrong for the facts sheet.
NAMES = {
    **ACTION_TEXT,
    "right": "The program is right",
    "wrong": "The program is wrong",
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Argues for choice: hand labels</title>
<style>
  :root { --bg:#fafaf8; --panel:#ffffff; --ink:#1d1d1b; --muted:#6b6b66; --line:#dcdcd6;
          --accent:#2457a6; --done:#2e7d4f; --pick:#e8f0fb; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#1b1c1e; --panel:#24262a; --ink:#ececea; --muted:#a3a39d; --line:#3a3c41;
            --accent:#7aa7ec; --done:#6cc48f; --pick:#2a3a55; }
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink);
         font:16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
  .wrap { display:flex; min-height:100vh; }
  nav { width:190px; flex:none; border-right:1px solid var(--line); padding:12px; overflow-y:auto;
        max-height:100vh; position:sticky; top:0; }
  nav a { display:block; padding:3px 8px; border-radius:6px; color:var(--ink); text-decoration:none;
          font-variant-numeric:tabular-nums; }
  nav a.cur { background:var(--pick); }
  nav a .mark { color:var(--done); float:right; }
  main { flex:1; padding:20px 28px; max-width:860px; }
  h1 { font-size:20px; margin:0 0 4px; }
  .help { color:var(--muted); margin:0 0 16px; }
  .count { color:var(--muted); margin-bottom:8px; }
  .reason { background:var(--panel); border:1px solid var(--line); border-radius:10px;
            padding:20px 22px; font-size:19px; line-height:1.6; white-space:pre-wrap; min-height:140px; }
  .offered { color:var(--muted); margin:14px 0 8px; }
  .play { margin:0 0 10px; font-weight:600; }
  .findings { margin:12px 0 0; padding:12px 16px; border-left:4px solid var(--accent);
              background:var(--panel); white-space:pre-wrap; }
  .play:empty, .findings:empty { display:none; }
  .choices { display:flex; flex-wrap:wrap; gap:10px; }
  .choices button { font:inherit; padding:10px 16px; border-radius:8px; border:1px solid var(--line);
                    background:var(--panel); color:var(--ink); cursor:pointer; }
  .choices button.on { background:var(--accent); color:#fff; border-color:var(--accent); }
  .choices kbd { font-size:12px; opacity:.7; margin-left:6px; }
  .move { display:flex; gap:10px; margin-top:22px; align-items:center; flex-wrap:wrap; }
  .move button { font:inherit; padding:8px 14px; border-radius:8px; border:1px solid var(--line);
                 background:var(--panel); color:var(--ink); cursor:pointer; }
  .move .dl { background:var(--done); color:#fff; border-color:var(--done); margin-left:auto; }
  @media (max-width:700px) { .wrap { flex-direction:column; } nav { width:auto; max-height:none;
    position:static; border-right:0; border-bottom:1px solid var(--line); display:flex;
    flex-wrap:wrap; gap:2px; } main { padding:16px; } }
</style>
</head>
<body>
<div class="wrap">
  <nav id="nav"></nav>
  <main>
    <h1>__HEADING__</h1>
    <p class="help">__HELP__</p>
    <div class="count" id="count"></div>
    <div class="play" id="play"></div>
    <div class="reason" id="reason"></div>
    <div class="findings" id="findings"></div>
    <div class="offered" id="offered"></div>
    <div class="choices" id="choices"></div>
    <div class="move">
      <button id="prev">&larr; Previous</button>
      <button id="next">Next &rarr;</button>
      <button id="nextopen">Next unlabeled</button>
      <button class="dl" id="dl">Download labels</button>
    </div>
  </main>
</div>
<script>
const ROWS = __ROWS__;
const NAMES = __NAMES__;
const STORE = __STORE__;
let labels = {};
try { labels = JSON.parse(localStorage.getItem(STORE) || "{}"); } catch (e) { labels = {}; }
ROWS.forEach(r => { if (r.your_label && !labels[r.label_id]) labels[r.label_id] = r.your_label; });
let cur = 0;
const h = location.hash.slice(1);
if (h) { const i = ROWS.findIndex(r => r.label_id === h); if (i >= 0) cur = i; }

function save() { try { localStorage.setItem(STORE, JSON.stringify(labels)); } catch (e) {} }
function optionsOf(r) {
  return r.options ? r.options.split(" / ") : [...r.offered_actions.split(" / "), "unclear"];
}

function drawNav() {
  const nav = document.getElementById("nav");
  nav.innerHTML = "";
  ROWS.forEach((r, i) => {
    const a = document.createElement("a");
    a.href = "#" + r.label_id;
    a.className = i === cur ? "cur" : "";
    a.textContent = r.label_id;
    if (labels[r.label_id]) { const m = document.createElement("span"); m.className = "mark";
      m.textContent = "✓"; a.appendChild(m); }
    a.onclick = ev => { ev.preventDefault(); go(i); };
    nav.appendChild(a);
  });
}

function draw() {
  const r = ROWS[cur];
  const done = ROWS.filter(x => labels[x.label_id]).length;
  document.getElementById("count").textContent =
    r.label_id + " of " + ROWS.length + "  ·  " + done + " labeled";
  document.getElementById("play").textContent = r.play ? "The play: " + r.play : "";
  document.getElementById("reason").textContent = r.reason;
  document.getElementById("findings").textContent =
    r.findings ? "What the program found:\n" + r.findings : "";
  document.getElementById("offered").textContent = r.offered_actions
    ? "Offered actions: " + r.offered_actions.split(" / ").map(a => NAMES[a]).join(", ")
    : "";
  const box = document.getElementById("choices");
  box.innerHTML = "";
  optionsOf(r).forEach((opt, k) => {
    const b = document.createElement("button");
    b.className = labels[r.label_id] === opt ? "on" : "";
    b.innerHTML = NAMES[opt] + "<kbd>" + (k + 1) + "</kbd>";
    b.onclick = () => pick(opt);
    box.appendChild(b);
  });
  drawNav();
  history.replaceState(null, "", "#" + r.label_id);
}

function go(i) { cur = Math.max(0, Math.min(ROWS.length - 1, i)); draw(); }
function pick(opt) { labels[ROWS[cur].label_id] = opt; save(); draw(); }

function csvCell(s) { s = String(s); return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; }
function download() {
  const head = Object.keys(ROWS[0]);
  const lines = [head.join(",")].concat(ROWS.map(r =>
    head.map(k => k === "your_label" ? (labels[r.label_id] || "") : r[k]).map(csvCell).join(",")));
  // The byte-order mark tells Excel the file is UTF-8, so a save there keeps the reasons intact.
  const blob = new Blob(["\ufeff" + lines.join("\r\n") + "\r\n"], {type: "text/csv"});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = __FILE__;
  document.body.appendChild(a); a.click(); a.remove();
}

document.getElementById("prev").onclick = () => go(cur - 1);
document.getElementById("next").onclick = () => go(cur + 1);
document.getElementById("nextopen").onclick = () => {
  for (let k = 1; k <= ROWS.length; k++) { const i = (cur + k) % ROWS.length;
    if (!labels[ROWS[i].label_id]) return go(i); }
};
document.getElementById("dl").onclick = download;
document.addEventListener("keydown", ev => {
  if (ev.key === "ArrowRight") go(cur + 1);
  else if (ev.key === "ArrowLeft") go(cur - 1);
  else { const n = parseInt(ev.key, 10), opts = optionsOf(ROWS[cur]);
         if (n >= 1 && n <= opts.length) pick(opts[n - 1]); }
});
draw();
</script>
</body>
</html>
"""


def read_rows(path=SHEET):
    """The sheet's rows. A row offers either actions (offered_actions, plus "unclear") or its own
    options (options); every key must have a button name in NAMES."""
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if rows and "your_label" not in rows[0]:
        raise ValueError(
            "the sheet has no your_label column, so the page could not save labels"
        )
    for r in rows:
        keys = (r.get("options") or r.get("offered_actions") or "").split(" / ")
        for a in keys:
            if a not in NAMES:
                raise ValueError(f"{r['label_id']}: unknown option {a!r}")
    return rows


def _script_json(value):
    """JSON safe to place inside a <script> element."""
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def store_key(sheet_path):
    """The browser-storage name for a sheet's labels, so two sheets never share their labels."""
    stem = Path(sheet_path).stem
    return (
        "thea-argues-for-choice-labels-v1"
        if stem == "labels_sheet"
        else f"thea-argues-for-choice-{stem}"
    )


def download_name(sheet_path):
    """The name of the file "Download labels" saves, so two sheets never share a file name."""
    stem = Path(sheet_path).stem
    suffix = "" if stem == "labels_sheet" else stem.removeprefix("labels_sheet")
    return f"nfl_argues_for_choice_labels{suffix}_filled.csv"


HEADING = "Which action does this reason argue for?"
HELP = (
    "Label each reason by the action it concludes for, even when its numbers are wrong or favor "
    'another action. Choose "Unclear" when it argues for no action, or equally for two. Keys 1 to '
    "4 pick a label; the arrow keys move between reasons. Your labels are kept in this browser; "
    'press "Download labels" when you finish.'
)


def build_page(
    rows,
    store="thea-argues-for-choice-labels-v1",
    file_name="nfl_argues_for_choice_labels_filled.csv",
    heading=HEADING,
    help_text=HELP,
):
    return (
        PAGE.replace("__HEADING__", html.escape(heading))
        .replace("__HELP__", html.escape(help_text))
        .replace("__ROWS__", _script_json(rows))
        .replace("__NAMES__", _script_json(NAMES))
        .replace("__STORE__", _script_json(store))
        .replace("__FILE__", _script_json(file_name))
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sheet", default=str(SHEET))
    ap.add_argument("--out", required=True, help="the HTML file to write")
    args = ap.parse_args()
    out = Path(args.out)
    if out.exists():
        raise SystemExit(
            f"{out} exists; pick another name so a page in use is not replaced"
        )
    page = build_page(
        read_rows(args.sheet), store_key(args.sheet), download_name(args.sheet)
    )
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
