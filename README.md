# Sublet: Online LLM Replica Placement over Revocable GPU Leases

Code, tests and results for the paper "Sublet: Online LLM Replica Placement over Revocable GPU Leases".

LLM inference providers can lend idle GPUs under lease contracts $(\tau, H, \text{price})$: a guaranteed period $\tau$, after which the lender may reclaim the GPU with notice $H$. A platform that acts for many borrowers decides online which contracts to buy, where to keep warm replicas of open-weight LLMs, how much redundancy to hold, how to route requests and how to react to reclaim notices. Sublet is an online algorithm for this problem with worst-case guarantees against adversarial lenders. This repository holds the trace-driven simulator, the numerical checks of the theory, the trace analysis that calibrates the simulator, and the summary outputs of the experiments that the paper and its supplementary material report.

## Layout

| Path | Contents |
|---|---|
| `code/sim/` | The simulator, Python package `sublet`: engine, lender model, ledger and metrics (`sublet/`), the online algorithms including Sublet's guard (`sublet/algos/`), baselines (`sublet/baselines/`), offline bounds (`sublet/opt/`), the request-level replay (`sublet/replay/`), trace loaders, the experiment drivers and their frozen analysis scripts (`sublet/experiments/`), figure and table scripts (`figs/`), an independent audit of the guard (`audit/`), configs, memory benchmarks and the pytest suite (`tests/`). |
| `code/sim/out/` | Summary outputs of the experiments: per-experiment `summary.json`, the frozen analyses `analysis.json` and `analysis.md`, manifests, tables (`tables.md`), copy checks (`ms3_copy_*.json`), the claims records that some of the paper's numbers read (`ms3_claims.json`, `ms4_claims.json`, `ms5b_claims.json`), the audit's outputs (`audit_fm/`) and the figure extracts (`figs/`). |
| `code/theory_checks/` | Numerical checks of the competitive-ratio results: brute-force games, linear programs and exact-arithmetic checks, with outputs in `out/`; `c3/`, its subfolders and `c2/audit/` each have a `run_all.sh`, and the scripts of `c2/` run one at a time. |
| `code/analysis/` | Trace analysis (steps `a1` to `a14`) that derives the simulator's inputs and calibration (lender slack, demand profiles, notice buffers, load times, prices), with derived outputs in `out/`. `run_all.sh` runs every step. |
| `code/data/` | `download_datasets.sh` (with its helper `chunked_get.sh`), which fetches the public traces. |
| `design/` | The registrations of the confirmation and of the further runs (see below). |
| `paper_data/` | The data files of the paper's supplementary material and their captions (see below). |

## Requirements

- Python 3.12 with numpy 2.4, scipy 1.17, pandas 3.0, pyarrow 24, matplotlib 3.10, pytest 9 and PyMuPDF 1.27 (`requirements.txt`).
- A CPU machine; no GPU is needed. The experiments ran on one 12-thread server with 31 GB of memory; each job was capped at 3 GB (`systemd-run --user --scope -p MemoryMax=3G ...`).
- About 54 GB of disk for the raw traces.

## Data

The raw traces are not redistributed here; several have no redistribution license. `code/data/download_datasets.sh` fetches them into `/mnt/data/datasets` (the path is set in `code/analysis/common.py`). The traces and the papers that released them:

- Alibaba cluster-trace-v2026-maas (Zheng et al., "Model-as-a-Service in the Wild: Characterizing Production LLM Inference Clusters at Scale," ACM SIGOPS ATC 2026).
- Alibaba cluster-trace-v2026-spot-gpu (Duan et al., "GFS: A Preemption-aware Scheduling Framework for GPU Clusters with Predictive Spot Instance Management," ASPLOS 2026).
- Azure LLM inference traces 2023 (Patel et al., "Splitwise," ISCA 2024) and 2024 (Stojkovic et al., "DynamoLLM," HPCA 2025).
- BurstGPT (Wang et al., KDD 2025).
- Mooncake FAST'25 traces (Qin et al., FAST 2025).
- WildChat-4.8M (Zhao et al., "WildChat," ICLR 2024).

The derived inputs that the simulator reads are included in `code/analysis/out/`, so the simulator, the experiments and the quick suite run without the raw traces. Tests that read the raw traces carry the marker `needs_raw`.

## Running

The simulator's shell scripts call `$HOME/venv/bin/python` (the experiment run scripts and the fixtures' `refresh_inputs.sh` read `MS3_PY` in its place). Create that environment with `python3.12 -m venv ~/venv && ~/venv/bin/pip install -r requirements.txt`. The runners of `code/analysis/`, `code/theory_checks/` and `code/sim/audit/` call `python3` unless `PY` is set (`PYTHON` for those of `c2/audit/`, `c3/ms7/`, `c3/ms8/` and `c3/ms8/audit/`, which wrap it in a memory-capped scope). The run scripts start each job with `systemd-run --user --scope`, so they need a Linux host with a systemd user session.

The simulator runs from `code/sim`:

```bash
cd code/sim
# quick suite (about 1.7 h on one core)
python -m pytest -q -m "not needs_raw and not needs_ms2_checks and not needs_ms3_out and not needs_ms4_out and not needs_ms5_out and not needs_ms5b_out"
# trace analysis (needs the raw traces)
bash ../analysis/run_all.sh
# theory checks; without the variable, check_g5p.py also needs the raw traces
G5P_SKIP_E3=1 bash ../theory_checks/c3/run_all.sh
```

Each experiment has a driver `sublet/experiments/<exp>.py` and a run script `run_<exp>.sh`; most drivers take `--reduced` for a short smoke run. The run scripts launch every job in its own memory-capped scope and write `code/sim/out/<exp>/`. The per-run files (`runs/`), the job records and the logs are not included in this repository. The figure and table scripts in `code/sim/figs/` redraw each figure and table of the paper from its JSON extract in `code/sim/out/figs/` (`--from-extract`) and write their output under `paper/` (figures to `paper/figures/`, tables to `paper/floats/`, the supplement's to `paper/supplement/`), creating the folders.

| Main text | Script |
|---|---|
| Fig. 1 | `figs/fig1_v3.py` |
| Fig. 2 | `figs/fig2_e1a.py` |
| Fig. 3 | `figs/fig4_v3.py` |
| Fig. 4 | `figs/fig8_robust.py` |
| Fig. 5 | `figs/fig8_bound.py` |
| Fig. 6 | `figs/fig8_loss.py` |
| Fig. 7 | `figs/fig7_e2_e6.py` |
| Fig. 8 | `figs/fig8_sens.py` |
| Table IV | `figs/table3_v3.py` |

Some tests and the frozen rebuild compare against the manuscript sources, which are not part of this repository; `code/sim/conftest.py` skips those tests here and lists them, with the reason, in `code/sim/tests/public_release_skips.json`.

## Data of the supplementary material

`paper_data/` holds the data files that the paper's supplementary material names by file name: its tables of per-week, per-cell, per-policy and per-run values, which the supplement does not print, as CSV files converted from its LaTeX tables, and the per-run data files of the experiments. A converted file has one header line and one line per data row of its table, with the numbers as printed (a dash: no value). Its first columns identify the row: the row's label; where the table had sections, the section (a column such as `Fold`, `Point` or `Reference`); and where the table gave two rows for one label, such as a median and its range, a column `Statistic` or `Row` that names each. A cell that the table printed on two lines is two columns, such as `L-tr median` and `L-tr min–max`. `CAPTIONS.md` gives each converted table's caption, adapted to the file's columns, and lists the columns of every per-run data file with their meaning and unit. Formats within a cell: `median (min–max)` is a median with the minimum and maximum in parentheses, and a range `[a, b]` or `a–b` is a minimum and a maximum; counts in parentheses after a value, as in `0.014 (4/0/12)`, are the sign counts that the caption names (W/T/L: won, tied and lost; or below, at and above zero); a cell that lists several items separates them by `; `. In `baseline_study_runs.csv`, `e7v2_rc_runs.csv`, `lag_v2_runs.csv`, `oos_runs.csv` and `s1v2_runs.csv` the policy labels (and in `s1v2_runs.csv` the assumptions and settings) are LaTeX source; in every per-run data file the column `tag` is the policy's plain identifier in the code. Their values come from the summary outputs in `code/sim/out/` and the figure extracts in `code/sim/out/figs/`.

| Section of the supplement | Files |
|---|---|
| S-F.2, One Site | `e6a_cells.csv` (every cell of the protection heatmaps), `e6a_cells_summary.csv` (the cells above, at and below 1 per lender group, protected load time and stranding ratio) |
| S-F.3, The Guard | `e11_scope.csv` (the scope runs of the guard study), `e11_headroom.csv` (the headroom and cost over the lower bound per instance and lender) |
| S-F.4, The Confirmation in Full | `e7v2_weeks.csv` (every policy's r0 and W0 in every confirmation week), `e7v2_pareto.csv` (per-week Pareto front), `e7v2_seeds.csv` (policy seeds 1 and 2), `e7v2_table3_intervals.csv` (the medians behind the end-to-end table of the main text, with intervals), `e7v2_rc.csv` and `e7v2_rc_runs.csv` (revocation cost per policy and lender, and per run), `e7v2_crossings.csv` (first crossing of the all-fallback bill per week), `e7v2_boundary.csv`, `e7v2_lag.csv` and `e7v2_e5.csv` (boundary conditions, demand one slot late, redundancy menus), `fam_v2_instances.csv` (lower-bound family instances), `e7v2_grid.csv` and `e7v2_guard_study.csv` (development-exposed continuity runs) |
| S-F.5, Demand One Slot Late | `lag_v2_policies.csv`, `lag_v2_modes.csv`, `lag_v2_margins.csv`, `lag_v2_runs.csv` |
| S-F.6, Held-Out Calibration | `oos_margins.csv`, `oos_policies.csv`, `oos_sources.csv`, `oos_runs.csv` |
| S-F.7, Sensitivity of Sublet | `s1v2_points.csv`, `s1v2_w0.csv`, `s1v2_runs.csv` |
| S-F.8, Redundancy with Spares | `e5v2_costs.csv`, `e5v2_margins.csv`, `e5v2_runs.csv` |
| S-F.9, Request-Level Replay | `e8v2_tiers.csv`, `e8v2_mooncake.csv`, `e8v2_cells.csv` |
| S-F.10, Scaling | `e9v2_overhead.csv`, `e9v2_split.csv`, `e9v2_runs.csv` |
| S-F.11 and S-F.12, Stronger Baselines and Stress Regimes | `e7r_tags.csv`, `e7r_margins.csv`, `e7r_grid.csv`, `e7r_modes.csv`, `e7r_stress.csv`, `baseline_study_runs.csv` |
| S-F.13, Request-Level Replay with a Queue | `e8q_costs.csv`, `e8q_decomp.csv`, `e8q_cells.csv`, `e8q_latency.csv`, `e8q_latency_table.csv` |
| S-F.14, Spend Caps | `cap_checks.csv` (the per-part checks and readings), `cap_costs.csv`, `cap_margins.csv`, `cap_binds.csv`, `cap_modes.csv`, `cap_mode_margins.csv`, `cap_sens.csv`, `cap_runs.csv` |

## Registered analyses

The confirmation experiment and the further runs were registered before they ran. Each registration fixes the hypotheses or readings, the cells and the SHA-256 of the analysis script:

- `design/sublet_v2_prereg.md`: the confirmation (hypotheses H1–H6 and H2b), analysis `code/sim/sublet/experiments/ms5b_analysis.py`;
- `design/ms7/registration.md`: the further runs X1–X5;
- `design/ms8/registration.md`: the runs X6 and X7.

The registration labels map to the code and to the supplement as follows (drivers and analyses under `code/sim/sublet/experiments/`, outputs under `code/sim/out/`):

| Registration label | Driver and analysis | Outputs | Supplement |
|---|---|---|---|
| Confirmation | `e7h.py`, `ms5b_analysis.py` | `sublet_v2/` | S-E.9 (pre-registration), S-F.4 |
| X1 | `e7c.py`, `e7c_analysis.py` | `e7c/` | S-F.5, Demand One Slot Late |
| X2 | `e7o.py`, `e7o_analysis.py` | `e7o/` | S-F.6, Held-Out Calibration |
| X3 | `s1v2.py`, `e5v2.py`, `e8v2.py`, `e9v2.py`, `ms7_sens_analysis.py` | `s1v2/`, `e5v2/`, `e8v2/`, `e9v2/` | S-F.7 to S-F.10 |
| X4, X5 | `e7r.py`, `e7r_select.py`, `e7r_analysis.py` | `e7r/` | S-F.11, Stronger Baselines; S-F.12, Stress Regimes |
| X6 | `e7b.py`, `e7b_analysis.py` | `e7b/` | S-F.14, Spend Caps |
| X7 | `e8q.py`, `e8q_analysis.py` | `e8q/` | S-F.13, Request-Level Replay with a Queue |

These are public copies; every registered rule, parameter, cell and hash is unchanged. The `git_revision` and commit hashes recorded in the results refer to the authors' development repository, where the registrations were merged before the runs. A full run of a registered part starts only if its registration is at HEAD, the working tree is clean and the analysis script, on disk and at HEAD, has the registered SHA-256 (`--check-start` prints the gate's outcome). A clean clone of this repository meets these conditions, so the registered parts can be rerun here, in the order of their registration; a part that reads an earlier part's outputs (part `lag` of `e7c.py` after part `gate`, parts `confirm` and `eval` of `e7r.py` after part `tune` and its selection) needs that part rerun at the same commit first, and the records then carry this repository's revision. Only the pilot steps of `e7h.py`, whose gate needs the pilot's anchor commit in the history, do not run here. Every `--reduced` run works as usual. The frozen analysis scripts are byte-identical to the registered versions; their comments cite the authors' design notes, which are not part of this repository.

## Notes on the released results

- Local paths in the released files were replaced: run directories by `/work/...`, the Python environment by `/opt/venv`, the host name by `host`. The files changed are listed in `PUBLIC_RELEASE.md`; for those files the SHA-256 values recorded elsewhere in the results no longer match.
- The outputs of the pilot on development weeks are not included; the pre-registration (`design/sublet_v2_prereg.md`, §2) records its determinations.
- The audit step `identity` of `code/sim/audit/run_all.sh` compares its reruns with the guard study's run files, which are not included; its recorded output is `code/sim/out/audit_fm/identity.json`.

## License

MIT; see `LICENSE`. The traces keep their own licenses and terms of use.
