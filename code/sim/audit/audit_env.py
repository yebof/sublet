"""Environment of the audit scripts of the guard in the full model (code/sim/audit/, Supplement S-D.12.6; outputs in
code/sim/out/audit_fm/, written by run_all.sh).

The scripts X1-X8: x1_load_same_list.py (X1, a Load on a lease bought in the same list), x3_obs_mutation.py (X3, an
inner policy that writes to its observation), x2_random_search.py (X2, forced aborts on the rich instances),
x4_natural_aborts.py (X4), x7_reclaim_ms.py and x7b_reclaim_day.py (X7, X7b: violations 'reclaim'),
x8_reserve_tight.py (X8, the reserve is attained), identity.py (reruns of a sample of the guard study's A8 runs equal
their run files) and run_all.sh (each step in its own 3G scope, one worker). The scripts are run from this folder
(run_all.sh does so).

Puts code/sim, code/sim/tests, code/theory_checks/c3, c3/o1 and code/analysis on sys.path, as conftest.py does, sets
OMP_NUM_THREADS=1 if unset and imports tests/test_guard.py as TG for its instance builders (_rich_instance, _ms,
_full, _q_slot, _N) and its random inner policies (_RandomInner). The scripts check the guard from the engine's
ledger, lease records and instance only, plus the a-hat(t), R(t) and budgets that the guard logs; they do not use
the oracles of test_guard.py."""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
os.environ.setdefault("OMP_NUM_THREADS", "1")
SIM = Path(__file__).resolve().parents[1]
REPO = SIM.parents[1]
C3 = REPO / "code" / "theory_checks" / "c3"
OUT = SIM / "out" / "audit_fm"
for _d in (REPO / "code" / "analysis", C3 / "o1", C3, SIM / "tests", SIM):
    while str(_d) in sys.path:
        sys.path.remove(str(_d))
    sys.path.insert(0, str(_d))

import numpy as np  # noqa: E402

import test_guard as TG  # noqa: E402,F401  (helpers: _rich_instance, _RandomInner, _ms, _full, _q_slot, _N)
from sublet.algos import guard as _guard  # noqa: E402
