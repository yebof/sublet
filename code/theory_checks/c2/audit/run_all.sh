#!/bin/bash
# Independent checks of the single-site results (Section V, Supplement S-C): reproduces every file in audit/out/, plus
# out/por_default.{txt,json} (Table PoR at the default prices; script ../por_default.py).  About 1 h 20 min on 4 cores.
# Run from anywhere.  Each command runs in a memory-capped scope (3 GB, no swap) so an out-of-memory kill stops only
# that command; scripts use at most 4 worker processes; commands run one at a time. The scripts import ../model.py,
# ../det_game.py, ../families.py, ../alg_check.py and ../rand_lp.py.
set -e
cd "$(dirname "$0")"
PY="systemd-run --user --scope -q -p MemoryMax=3G -p MemorySwapMax=0 ${PYTHON:-python3}"
run() { local t0=$(date +%s); echo "== $*"; $PY "$@" > /dev/null; echo "   $(( $(date +%s) - t0 )) s"; }
# proofs
run formula_check.py          # Theorem 4 / Corollary 5 / Corollary S20 algebra on random (C) instances; Corollary 5(3) proviso failures
run lb_rigorous.py            # interval-arithmetic F1/F2 lower bound: Table PoR cells and P7 (Proposition S19(c))
run alg_star_exact.py         # Lemma S16(b) vs brute-force OPT; ALG* exact at H*; ALG* fails just below H*
run necessity_lb.py           # rigorous F1/F2/F3 lower bound below H* (necessity of Theorem 4); design-rule corners
run xcheck_por_p7.py          # Table PoR and P7 with F1/F2/F3 (second interval implementation)
run t4_exact.py               # exact game at kappa-binding, L3-binding, lam = s0, alpha = 0 cases
run t4_alpha_gt_half.py       # exact game for alpha in {0.6, 0.75}
# model and solver
run model_hstar_fine.py       # exact game at H* and just below, dt = 0.05 / 0.025; design-rule corners
run model_grid_check.py       # grid error of the 26 non-tight scan rows; PoR cells at dt = 0.025; scan sample
run model_tau_semantics.py    # two readings of F2; per-lease and notice-after-commitment semantics
run model_switch_cost.py      # H* when a pre-warm switch costs bw != beta
run model_switch_cost.py --extra   # bw = ap block (appends)
run model_switch_cost_default.py   # H* with switch cost bw at the default calibration (alpha = 0.40, alpha_p = 0.83)
run ../por_default.py         # Table PoR at the default prices, switch beta and bw; mu at which up-front insurance binds
run switch_cost_crossover.py  # C2-SW formula only: simple-form, regime and cold/pre-warm breakpoints in mu
run model_reversible_ins.py   # protected -> revocable switches allowed
run model_rand_fine.py        # randomized LP at dt = 0.05 beyond the deterministic H*
# closed-form and interval re-checks (reads out/model_switch_cost.txt, so it runs last)
run recheck_c2.py             # independent closed-form and interval re-checks, parts A-J; part J uses necessity_lb.py
