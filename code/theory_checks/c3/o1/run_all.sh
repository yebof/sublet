#!/bin/bash
# Checks of Theorems 2(c) and 3 on the single-LLM family (Supplement S-B.4). About 5-8 min on 5 cores. Outputs in out/.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p out
for s in o1_lb o1_ub o1_rr_search o1_game; do
  echo "== $s"; $PY $s.py > out/$s.log
done
