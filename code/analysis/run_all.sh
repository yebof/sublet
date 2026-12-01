#!/usr/bin/env bash
# Re-runs every analysis step in order (outputs in analysis/out, figures in analysis/fig). The log, with the peak
# memory and wall time of every step (GNU time, "peak RSS" lines), is written to out/run_all.log.
# Each step runs in a memory-capped systemd scope without swap, so an out-of-memory kill stops only that step (and,
# with set -e, the run). Caps: 6 GB for the readers of the MaaS and WildChat raw traces (a2, a2b, a2c, a10, a4, a4b,
# a4c) and for a12 (simulator inputs from the Azure 2024, BurstGPT and MaaS raw traces; it reads a1's, a2's and a3's
# outputs, so it runs after them), 3 GB for every other step. a2, a3 and a12 read their raw tables one row group or
# chunk at a time to fit these caps. Measured peaks (GNU time reports the largest single process): a2 5.2 GB, a3
# 2.2 GB, a12 2.2 GB, a2b 1.6 GB, a2c 1.1 GB, a10 0.9 GB per process (4 workers), a4b 0.9 GB, a4c 0.7 GB, every other
# step under 0.3 GB.
# Order matters: a5b -> c2_audit (theory_checks/c2/audit model_switch_cost_default.py and switch_cost_crossover.py,
# which read a5b's JSON) -> a11, which reads their outputs and asserts that their prices equal a5b's; a9 -> a9b -> a11
# (buffers); a4b -> a4c (WildChat calendar weeks and the fit-part borrower model of the out-of-sample folds,
# Supplement S-F.8; it reproduces a4b's stored early model); a11 -> a14 (out-of-sample notice buffers; reads a1's and
# a2's series and a11's menu windows). c2/por_default.py (Table PoR at the default prices, about 20 min) is not run
# here: c2/audit/run_all.sh runs it, and a11 asserts that its prices equal a5b's.
# a13 runs last: it writes the Section II values that are medians or ranges over clusters, pools and lease sizes
# (it reads a1's, a2's and a9's outputs only) and exits nonzero if one differs from the value printed in the paper.
set -e -o pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
exec > >(tee out/run_all.log) 2>&1
echo "run_all.sh started $(date -Is)"
cap() {
  local mem=$1; shift
  /usr/bin/time -f "    peak RSS %M KB, %e s (cap $mem)" \
    systemd-run --user --scope -q -p MemoryMax="$mem" -p MemorySwapMax=0 "$PY" "$@"
}
BIG=" a2_lender_maas a2b_lender_maas_daily a2c_sm_coverage a12_sim_inputs a4_timezone_wildchat a4b_wildchat_weekly a4c_wildchat_weeks a10_maas_catalog "
for s in a1_lender_spotgpu a2_lender_maas a2b_lender_maas_daily a2c_sm_coverage a3_borrower_demand a12_sim_inputs a4_timezone_wildchat \
         a4b_wildchat_weekly a4c_wildchat_weeks a5_reclaim_cost_calibration a5b_exposure_thresholds c2_audit a10_maas_catalog \
         a9_notice_buffer a9b_notice_buffer_24h a11_calibration a14_oos_buffers a13_paper_extract; do
  echo "=== $s"
  if [ "$s" = c2_audit ]; then
    (cd ../theory_checks/c2/audit && for c in model_switch_cost_default switch_cost_crossover; do
       echo "    c2/audit/$c.py"; cap 3G "$c.py" > /dev/null; done)
  elif [[ "$BIG" == *" $s "* ]]; then
    cap 6G "$s.py"
  else
    cap 3G "$s.py"
  fi
done
echo "run_all.sh finished $(date -Is)"
