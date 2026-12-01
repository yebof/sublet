#!/bin/bash
# Runs the C3 audit checks. Outputs in out/. Run under a memory cap if desired (each needs < 0.2 GB).
# a1-a4: independent checks of the factor max(2, rho) of Theorem 1(b) for rho < 2, the LP of Section IV, the
# hypotheses of Propositions S4-S6 and the doubling combination of Proposition S22 and Corollary S32 (a few seconds).
# a5: independent re-implementation of the guard on the multi-site core (Lemma 6 to Proposition 10, Proposition S22,
# Lemma S23); a5 writes one file per part (out/a5_guard_independent_<part>.txt). About 3.5 min on one worker, of which
# a5 part A takes about 3 min (env GUARD_WORKERS, default 1).
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p out
for s in a1_lemma2_tight_small_rho a2_P_equiv_and_termination a3_prop_hypotheses a4_combiner_stress; do
  echo "== $s"; OMP_NUM_THREADS=1 $PY $s.py | tee out/$s.txt
done
for part in A A1 C F H; do
  echo "== a5_guard_independent $part"; OMP_NUM_THREADS=1 $PY a5_guard_independent.py $part
done
