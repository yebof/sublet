#!/bin/bash
# Independent checks of the single-LLM family (Supplement S-B.4): b1_bayes_info (Theorem 2(c), design name O1-A: an
# exact Bayes-optimal algorithm under three observation readings), b1x_cross (b1's solver against ../pomdp.py),
# b2_rr_exhaustive (Theorem 3(a), O1-B: RR-renew against every schedule of small settings), b3_marking_exact
# (Theorem 3, O1-D: randomized marking, exact expectation) and b5_formulas (the closed-form corollaries of O1-A and
# O1-C). Each script writes out/<name>.txt; a rerun reproduces them except b1's wall-time column. Workers: env NPROC
# (default 4); about 13 min on 4 workers.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p out
for s in b1_bayes_info b1x_cross b2_rr_exhaustive b3_marking_exact b5_formulas; do
  echo "== $s"; OMP_NUM_THREADS=1 $PY $s.py > /dev/null
done
