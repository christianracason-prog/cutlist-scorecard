#!/usr/bin/env bash
# Whole pipeline: data -> score -> flag -> briefs (Claude) -> evals. Stops on the first failure.
set -euo pipefail
cd "$(dirname "$0")/pipeline"
python3 generate_data.py "${1:-$(date +%F)}"
python3 score.py
python3 flag.py
python3 briefs.py --max "${BRIEF_COUNT:-8}"
cd ..
python3 -m pytest evals -q
for attempt in 1 2 3; do
  if python3 evals/run_evals.py; then break; fi
  if [ "$attempt" = 3 ]; then echo "Evals still failing after two rewrites."; exit 1; fi
  echo "An eval failed. Rewriting the failed briefs (attempt $attempt of 2)."
  (cd pipeline && python3 repair.py)
done
