#!/usr/bin/env bash
# S12: regenerate data/ from the locked CGPJ and Ministry files in data/raw/ (git-ignored).
#
#   bash scripts/run.sh          tests + build + data-quality checks + analysis + headline check (offline)
#   bash scripts/run.sh fetch    download the locked files again and check their SHA-256 (PROTOCOL.md §3.3)
#   bash scripts/run.sh check    only check the headline numbers of paper.md against data/
#   bash scripts/run.sh q2 [args] out-of-sample test of PROTOCOL.md §7 on the Q2-2026 release (scripts/q2.py,
#                                then scripts/summarize.py; needs work/panel.json from a full run, and the
#                                network the first time, then reuses data/q2_2026_files.json)
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
PY=.venv/bin/python
case "${1:-all}" in
  fetch)
    "$PY" scripts/fetch.py
    ;;
  check)
    "$PY" scripts/check_headlines.py
    ;;
  q2)
    "$PY" scripts/q2.py "${@:2}"
    "$PY" scripts/summarize.py    # -> the `q2_2026` block of data/summary.json, from data/q2_2026.json
    ;;
  all)
    "$PY" -m unittest discover -s tests
    "$PY" scripts/build.py        # -> data/districts.csv, province_*.csv, cgpj_notes.csv; work/panel.json
    "$PY" scripts/dq.py           # -> data/dq_*.csv, data/dq_summary.json
    "$PY" scripts/analyse.py      # -> data/tests.csv, sensitivity.csv, summary.json, predictions_q2_2026.csv …
    "$PY" scripts/post_review.py  # -> data/review_checks.json, review_slopes.csv (post-review, exploratory)
    # -> data/q2_2026.json, after the Q2 release, where its files are in data/raw/ (not in the public package)
    if [ -f data/q2_2026_files.json ] && [ -f data/raw/series_provincias_2T2026.xlsx ]; then "$PY" scripts/q2.py; fi
    "$PY" scripts/summarize.py    # -> the `descriptive` and `q2_2026` blocks of data/summary.json (after the freeze)
    "$PY" scripts/check_headlines.py
    ;;
  *) echo "usage: scripts/run.sh [all|fetch|check|q2]" >&2; exit 2 ;;
esac
