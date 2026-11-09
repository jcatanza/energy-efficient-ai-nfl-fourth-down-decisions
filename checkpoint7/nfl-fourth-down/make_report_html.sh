#!/usr/bin/env bash
# Turn a THEA validation report (Markdown) into one self-contained HTML file.
# The stylesheet is embedded, so the file opens correctly after a download from Teams.
# Usage: make_report_html.sh REPORT.md OUTPUT.html [--wide]
# --wide drops the page width limit and shrinks table text, for tables with many columns.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[ "$#" -eq 2 ] || { [ "$#" -eq 3 ] && [ "$3" = "--wide" ]; } || { echo "usage: $0 REPORT.md OUTPUT.html [--wide]" >&2; exit 2; }
wide=()
[ "${3:-}" = "--wide" ] && wide=(--css "$here/report_wide.css")
title="$(awk '/^# /{sub(/^# /, ""); print; exit}' "$1")"
[ -n "$title" ] || { echo "no top-level heading in $1" >&2; exit 1; }
pandoc "$1" -f gfm -t html5 --standalone --embed-resources \
  --css "$here/report_html.css" ${wide[@]+"${wide[@]}"} \
  --metadata "pagetitle=$title" --metadata lang=en \
  -o "$2"
