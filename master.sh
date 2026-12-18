#!/usr/bin/env bash
# Runs all downloaders. Outputs go to $OUTPUT_DIR (default: data/YYYYMMDD).
# Each step runs independently; the script exits non-zero if any step failed.
set -u

ROOT="$(cd "$(dirname "$0")" && pwd)"
SCRIPTS="$ROOT/scripts"
OUTPUT_DIR="${OUTPUT_DIR:-$ROOT/data/$(date +%Y%m%d)}"
export SCREENER_AUTH_FILE="${SCREENER_AUTH_FILE:-$ROOT/screener_auth.json}"
PY="${PYTHON:-python3}"

mkdir -p "$OUTPUT_DIR"
cd "$OUTPUT_DIR" || exit 1
echo "Output dir: $OUTPUT_DIR"

# STEPS: "all" or comma list of: bulk,screener,global,one,nse
STEPS="${STEPS:-all}"
want() { [ "$STEPS" = "all" ] || [[ ",${STEPS// /}," == *",$1,"* ]]; }

failed=()
run() {
  echo "::group::$*"
  if ! "$PY" "$SCRIPTS/$@"; then
    echo "::error::Step failed: $*"
    failed+=("$1")
  fi
  echo "::endgroup::"
}

want bulk     && run nse-all-reports-bulk-block-short.py
want screener && run screener_one-in-all.py
want global   && run global.py
want one      && run one.py --all
want nse      && run nse.py --all

if [ ${#failed[@]} -gt 0 ]; then
  echo "Failed steps: ${failed[*]}"
  exit 1
fi
echo "All steps succeeded"
