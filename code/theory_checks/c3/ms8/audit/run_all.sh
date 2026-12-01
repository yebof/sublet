#!/usr/bin/env bash
# Independent checks of Supplement S-B.8 (Propositions S13-S15), written without the code of ../. Each step runs alone
# in its own memory-capped scope; outputs and logs in out/. A step exits nonzero on a violation, and this script then
# stops. Measured on a 12-thread server: audit_k2_game.py about 6 min, audit_additive.py about 3 min with 4 workers.
# Both take --reduced for a smoke run (a few seconds).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
PY="systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 env OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 ${PYTHON:-python3}"
echo "== audit_k2_game"; $PY audit_k2_game.py > out/audit_k2_game.log 2>&1
echo "== audit_additive"; $PY audit_additive.py --workers "${AUDIT_WORKERS:-4}" > out/audit_additive.log 2>&1
grep -H "violations" out/audit_k2_game.txt out/audit_additive.txt
