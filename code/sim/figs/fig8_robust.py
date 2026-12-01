"""Fig. 4 (figure name fig8robust): robustness of Sublet on the confirmation weeks, as fractions of the all-fallback
bill, in three row panels (dot plots) that share one grammar: a row per lender, fold or policy, Sublet's blue for
Sublet, thin rules between groups of rows.

Claims: none of its own. Every number is read from versioned result files: the extracts of three supplementary figures
of the MS7 runs, code/sim/out/figs/sf_stress_ms7.json (X5, the lender table e7r_modes), sf_oos.json (X2, the held-out
margins per cell) and sf_bl_ms7.json (X4, the stronger baselines' margins), and the two registered analyses they were
built from, code/sim/out/e7r/analysis.json and code/sim/out/e7o/analysis.json (RUN_INPUTS; design/ms7/registration.md),
which give the per-week margins of (c) and against which every number taken from an extract is checked (StyleError on
a difference: a stale extract). The statistics are descriptive: medians and ranges over the weeks or cells; no p-value.

(a) Median cost (r0, overflow accounting, policy seed 0) over the weeks under each of the 13 lenders of e7r, one row
    each, in four groups: the trace lender; the i.i.d. lenders at reclaim probability p (p = 0 is the honoring lender
    L-hon); the correlated ones (peak-aligned, and regional at spread 0.5 and 1); the worst-case ones (shocks,
    safe-site, eager). Each group after the first under a grey header in the row names' column, one row above its
    first row, as (b)'s ("i.i.d., p", the rows named by p; "correlated"; "worst case"). Bold row names: the five
    lenders of W0 (e7r's meta.stress_modes). Sublet: the median (its registry dot, not joined: the rows are
    categories) and its weekly min-max as a band, the panel's only wide mark. Thin grey bar (2.5 pt, the registry's
    reference grey): from the least to the largest median of the primary baselines (H1's set, ms5b_common.H1_SET:
    greedy renting with and without back-off, per-borrower ski rental, SpotHedge-style, CoCaR-style and
    RetroRenting-style on the revealed and on the previous slot), a range of seven medians and so not drawn like
    Sublet's weekly band; at its left end the cheapest of them, marked with that baseline's registry marker (no
    baseline is the cheapest under every lender; ties named in the extract). MPC at its tuned setting (MPC-T, "MPC,
    tuned" in the key and in (c), the setting Table IV's row "MPC" reports), not a
    primary baseline: an outlined diamond on Sublet's row under Sublet's dot, seen where the two medians differ (MPC
    is below Sublet under shocks, safe-site and eager; elsewhere at most a few pt right of it or level). A dark grey
    line at 1, the all-fallback bill, labeled "All-fallback" right of the line in the rows with nothing there. The
    key sits in the panel's empty right part: Sublet, the primary baselines' bar and tuned MPC; below, under the grey
    header "Cheapest primary:", the markers of the baselines that are the cheapest under some lender.
(b) Calibration held out (X2): per cell of each fold, the cheapest primary baseline minus Sublet on the trace cost and
    on W0 (sf_oos.json data.a, checked against e7o's sublet_vs_h1). One row per fold and metric, the rows named by fold,
    the metric in grey left of its two rows' names (side_headers; a header row above each group, as (a)'s, would leave
    the swarms too little height at 2.00 in): 16 dots, filled in Sublet's blue where Sublet costs less and open with a
    vermilion edge otherwise (the one loss per row stays visible next to the blue zero line), swarmed within the row so
    that none hides another (swarm); a dark grey tick at the median, as high as the row's swarm and 1 pt more; at the
    right the count of cells where Sublet costs less, checked against the extract's caption values. The zero line,
    Sublet's level, in Sublet's blue, named "Sublet" in the gap between the groups.
(c) Stronger baselines minus Sublet in the same week (X4), on the trace cost and on W0, in two sub-axes that share the
    rows, W0's the wider (C_SPLIT): per row the weekly values as faint dots, the median as the policy's registry
    marker, the min-max as a thin bar. The five transplants, ordered by their base's median W0 margin: each base as
    built (above) and its transplant to the k-bar contract (below; the base's marker, small and filled), joined by an
    arrow in a tint of the base's color where the two medians lie at least ARROW_MIN_PT apart (closer, the markers
    touch); a key of the two sub-rows (a generic grey glyph each, "as built", "k-bar contract") right of the last
    transplant on the W0 axis. Then MPC, MPC with an oracle forecast (run under the trace lender only: "not run" on
    the W0 axis) and protected-only renting (Sublet's ablation, a reference). Right of a row's marks, the weeks where
    Sublet costs less, only where fewer than all (MPC's W0 straddles zero within its marker). The zero lines in
    Sublet's blue, the first named "Sublet" in the gap between the groups. The per-LLM spare rows of sf_bl_ms7 are
    left out (Supplement Fig. S36).

Layout choices: (a) has the lenders as rows (13 categories on an x axis would need 3.7 in of horizontal tick labels,
which would leave (c) no room); the cheapest primary baseline is marked at the grey bar's left end, with no black line
(the bar's edge is that line); Sublet's medians are not joined (a line within a group would cross MPC's marks and read
as a series); protected-only renting is not drawn in (a) (its median is 1.000 under every lender, on the all-fallback
line; it is (c)'s last row); a key inside (a) and a title beside each panel letter take the place of a legend row, so
the panels take the row's height; the plotting areas take about (0.42, 0.20, 0.38) of the row. (c)'s rows carry short
names, its W0 axis reaches the largest weekly margin (1.34) and its trace-cost axis starts below 0 for the oracle
reference's one negative week. The subscript of W0 in (b)'s header and (c)'s axis label prints at 70% of its text (4.9
and 5.58 pt), the first-level script size that style.SCRIPT_MIN_PT allows, as in Fig. 3.

Inputs are read through figs.inputs (SUBLET_FIGS_IN_ROOT redirects them); a missing input stops the build with exit code
2 and the file named. Data built from a reduced run, or from an input root other than this repository, is never written
into paper/figures/ or code/sim/out/figs/. Run from code/sim: python -m figs.fig8_robust [--from-extract [JSON]]
(figs.common.cli).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import statistics
import sys
from typing import Any, Mapping, Sequence

from matplotlib.colors import to_rgb
from matplotlib.legend_handler import HandlerTuple
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

from figs import style
from figs.common import MissingKey, align_baselines, cli, need, text_width_in
from figs.inputs import Inputs, in_root
from figs.supp import ms7_e7r_lib as R
from sublet.experiments.ms5b_common import H1_SET

NAME = "fig8robust"
STRESS = "code/sim/out/figs/sf_stress_ms7.json"
OOS = "code/sim/out/figs/sf_oos.json"
BL = "code/sim/out/figs/sf_bl_ms7.json"
E7R = "code/sim/out/e7r/analysis.json"
E7O = "code/sim/out/e7o/analysis.json"
RUN_INPUTS = (E7R, E7O)             # the MS7 run analyses (figs/rebuild.py's MS9_RUN_INPUTS)
INPUTS = (STRESS, OOS, BL) + RUN_INPUTS
KEYS = style.FIGURE_POLICIES[NAME]
SUBLET, MPC = "Sublet", "MPC-T"
TOL = 1e-12                         # an extract's number and the analysis's agree to this (relative)

# (a): the lenders in four groups, top to bottom; the i.i.d. rows named by p from the extract's grid
A_GROUPS = (("trace", ("L-tr",)),
            ("i.i.d.", ("L-hon", "L-iid-0.0005", "L-iid-0.002", "L-iid-0.0124", "L-iid-0.05", "L-iid-0.2")),
            ("correlated", ("L-pk", "L-co-reg-0.5", "L-co-reg-1")),
            ("worst case", ("L-co", "L-ss", "L-eg")))
A_NAMES = {"L-tr": "trace", "L-hon": "0 (honoring)", "L-pk": "peak-aligned", "L-co-reg-0.5": "regional 0.5",
           "L-co-reg-1": "regional 1", "L-co": "shocks", "L-ss": "safe-site", "L-eg": "eager"}   # the other i.i.d. rows by p
A_HEADERS = {"i.i.d.": "i.i.d., $p$", "correlated": "correlated", "worst case": "worst case"}   # grey, as (b)'s; trace
#                                   has none (one row, named)
# (b): the rows, top to bottom: (extract key, name, caption value of its count)
B_ROWS = (("fwd_r0", "forward", "wins_cost_fwd"), ("rev_r0", "reverse", "wins_cost_rev"),
          ("fwd_W0", "forward", "wins_w0_fwd"), ("rev_W0", "reverse", "wins_w0_rev"))
B_GROUPS = ("Cost", "$W_0$")        # (b): a header above each group of two rows (the metric; the rows name the fold)
# (c): the rows, top to bottom: the five transplants (base, variant, name), then the single rows; short names (Table
# III and the supplement carry the registry labels)
C_TRANSPLANTS = (("BL1", "BL1-c2", "Greedy renting"), ("BL2", "BL2-c2", "Ski rental"),
                 ("BL3-0", "BL3-0-c2", "SpotHedge-style"), ("BL4", "BL4-c2", "CoCaR-style"),
                 ("BL5-cur", "BL5-cur-c2", "RetroRenting-style"))
C_SINGLES = (("MPC-T", "MPC, tuned"), ("MPC-oracle", "MPC, oracle"), ("A9-P", "Protected-only"))
C_METRICS = (("r0_tr", "Δ trace cost"), ("W0", "Δ worst case $W_0$"))
TITLES = {"a": "Cost under each lender", "b": "Calibration held out", "c": "Stronger baselines − Sublet"}
LABELS = {"a_x": "Median cost / all-fallback", "b_x": "Cheapest primary − Sublet", "fallback": "All-fallback",
          "primary": "Primary baselines", "mpc": "MPC, tuned", "cheapest": "Cheapest primary:", "sublet": "Sublet",
          "not_run": "not run", "as_built": "as built", "kbar": "$\\bar{k}$ contract", "b_groups": list(B_GROUPS),
          "a_headers": dict(A_HEADERS)}

# look (inches, pt, rows)
GROUP_GAP = 0.45                    # (b), (c): rows between two groups of rows
A_GROUP_GAP = 1.0                   # (a): rows between two groups, the second's grey header one row above its first row
ROW_PAD = 0.5                       # rows beyond the first and the last row's center
BAND_H = 0.5                        # (a): Sublet's band's height, in rows (the only wide mark: the primary bar is thin)
A_XLIM = (0.45, 1.65)
A_XTICKS = (0.5, 1.0, 1.5)
A_AXES_IN = 1.80                    # (a): the axes' width (the key fits right of the all-fallback line)
B_AXES_IN = 0.86                    # (b): the axes' width
SEPARATOR = style.GRID_GREY         # the rules between groups of rows
SEPARATOR_PT = 0.5
FALLBACK_GREY = "#4D4D4D"
FALLBACK_PT = 0.75
PRIMARY_GREY = style.REFERENCE_GREY  # (a): the primary baselines' range, a thin bar (a range of seven medians, not a
PRIMARY_PT = 2.5                    #      spread over weeks: thinner than Sublet's band), butt caps
KEY_GAP_PT = 3.0                    # (a): the key starts this far right of the all-fallback line
KEY_TOP_PT = 2.0                    # (a): and this far below the axes' top
KEY_HEADER_GAP_PT = 2.5             # (a): between the key's first part and the header of the cheapest markers
SMALL_MARKER_PT = 3.0               # (a): the cheapest baseline's marker
MPC_MARKER_PT = 3.2                 # (a): MPC's mark, an outlined diamond on Sublet's row under Sublet's dot (seen
MPC_EDGE = "#4D4D4D"                #      where the two medians differ by more than half a marker)
FALLBACK_PAD_PT = 2.0               # (a): "All-fallback" this far right of its line, in the free rows below the key
GUTTER_IN = 0.14                    # between a panel's axes and the next panel's row names (or (b)'s counts)
NAME_PAD_PT = 3.0                   # row names this far left of the axes
COUNT_PAD_PT = 4.0                  # (b): the counts this far right of the axes
C_SUB_GAP_IN = 0.10                 # (c): between the two sub-axes
C_SPLIT = 0.40                      # (c): the trace-cost sub-axes' share of the two (W0 carries the transplants' story)
B_HEAD_GAP_PT = 4.0                 # (b): between a group's header (the metric) and its rows' names (the fold)
B_XLIM = (-0.06, 0.42)
B_XTICKS = (0.0, 0.2, 0.4)
B_DOT_PT = 2.6                      # (b): the cells' dots (diameter)
B_DOT_EDGE_PT = 0.5
B_SWARM_STEP = 0.12                 # (b): the swarm's vertical step, in rows
B_MEDIAN_OVER_PT = 1.0              # (b): the median tick reaches this far beyond its row's swarm
B_MEDIAN_PT = 1.0
B_MEDIAN_COLOR = "#4D4D4D"          # (b): the median tick (dark grey: the dots carry the panel)
B_LOSS_EDGE = "#D55E00"             # (b): the edge of an open dot, a cell where Sublet costs more (vermilion, as fig8bound's
#                                   runs above the bound; Sublet's blue next to the blue zero line hid it)
C_XLIMS = {"r0_tr": (-0.03, 0.5), "W0": (-0.12, 1.4)}
C_XTICKS = {"r0_tr": (0.0, 0.2, 0.4), "W0": (0.0, 0.5, 1.0)}
C_OFFSET = 0.2                      # (c): a transplant's base this many rows above its row's center, the variant below
#                                   (the pair 0.4 rows apart, closer than the next row's: the pairs read as pairs)
C_WEEK_DOT_PT = 2.0                 # (c): the weekly values (faint dots)
C_WEEK_ALPHA = 0.35
C_RANGE_PT = 0.6                    # (c): the min-max bar
GHOST_PT = 2.6                      # (c): the transplant's marker (a small filled copy of the base's)
GHOST_EDGE_PT = 0.5
ARROW_PT = 0.6
ARROW_TINT = 0.6                    # (c): the arrow in the base's color mixed with white, this share of the color
ARROW_MIN_PT = 5.0                  # (c): no arrow where the two medians lie closer (the markers touch)
ARROW_STYLE = "-|>,head_length=0.36,head_width=0.18"
ZERO_PT = 0.75                      # (b), (c): the zero line, Sublet's level, in Sublet's blue
NOTE_PAD_PT = 3.0                   # (c): "not run" and the counts this far right of their mark
SUB_KEY_PAD_PT = 8.0                # (c): the sub-rows' key, right of the last transplant's marks on the W0 axis (the
SUB_KEY_GREY = "#7F7F7F"            #      free part of the panel), glyph and name per sub-row, in grey, the two lines
SUB_KEY_DY_PT = 4.5                 #      this far above and below that row's center (the k-bar line is mathtext)
CAPTION_LINE_CHARS = 140
CAPTION_LINES = 7
STATUS = {"statistics": "descriptive (design/ms7/plan.md D4): medians and ranges over the weeks or cells"}


class MissingInput(SystemExit):
    """A required input file is missing (exit code 2, the file named)."""


# ---------------------------------------------------------------------------------------------------------------
# Inputs
def _json(inp: Inputs, name: str) -> Any:
    p = inp.path(name)
    if not p.is_file():
        what = "an MS7 run analysis (design/ms7/registration.md; copied in after the runs)" if name in RUN_INPUTS \
            else "a versioned extract (figs/supp/; rerun its script)"
        raise MissingInput(f"[{NAME}] required input {name} is missing under {inp.root} ({what})")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _sha(inp: Inputs, name: str) -> str:
    return hashlib.sha256(inp.path(name).read_bytes()).hexdigest()


def _same(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) <= TOL * max(1.0, abs(float(b)))


def _extract(inp: Inputs, name: str, figure: str) -> dict:
    payload = _json(inp, name)
    if payload.get("figure") != figure:
        raise style.StyleError(f"{name} is the extract of {payload.get('figure')!r}, not {figure!r}")
    return need(payload, "data", what=name)


def _stats(vals: Sequence[float]) -> dict:
    return {"median": float(statistics.median(vals)), "min": float(min(vals)), "max": float(max(vals)),
            "n": len(vals)}


def _p_text(p: float) -> str:
    """An i.i.d. lender's p without the leading zero (.0005, .002, .0124, .05, .2)."""
    s = f"{float(p):g}"
    return s[1:] if s.startswith("0.") else s


# ---------------------------------------------------------------------------------------------------------------
# Panels
def panel_a(stress: Mapping, e7r: Mapping) -> dict:
    """(a): the lender table e7r_modes of sf_stress_ms7.json, each number checked against e7r's tags.<tag>.r0."""
    tab = need(stress, "tables", "e7r_modes", what=STRESS)
    rows = {r["tag"]: r for r in need(tab, "rows", what=STRESS)}
    modes = [m for _, ms in A_GROUPS for m in ms]
    have = list(need(tab, "scope", "modes", what=STRESS))
    if sorted(have) != sorted(modes):
        raise style.StyleError(f"{STRESS}: e7r_modes' lenders {have} are not the figure's {modes}")
    grid = dict(zip(need(stress, "grid_modes", what=STRESS), need(stress, "grid", what=STRESS)))
    if grid.get(A_GROUPS[1][1][0]) != 0:
        raise style.StyleError(f"{STRESS}: the first i.i.d. row {A_GROUPS[1][1][0]} is not p = 0")
    missing = [t for t in (SUBLET, MPC) + tuple(H1_SET) if t not in rows]
    if missing:
        raise MissingKey(f"{STRESS}: e7r_modes has no row of {missing}")

    def num(tag: str, m: str, field: str = "median") -> float:
        v = need(rows[tag], "r0", m, what=f"{STRESS} e7r_modes.{tag}").get(field)
        ref = need(e7r, "tags", tag, "r0", m, what=E7R).get(field)
        if v is None or not _same(v, ref):
            raise style.StyleError(f"{STRESS}: e7r_modes' {field} of {tag} under {m} is {v}, {E7R}'s is {ref} "
                                   "(a stale extract: rerun figs/supp/sf_stress_ms7.py)")
        return float(v)

    names = {}
    for m in modes:
        names[m] = A_NAMES[m] if m in A_NAMES else _p_text(grid[m])
    stress_modes = list(need(e7r, "meta", "stress_modes", what=E7R))
    a: dict[str, Any] = {"groups": [{"name": g, "modes": list(ms)} for g, ms in A_GROUPS], "modes": modes,
                         "names": names, "p": {m: grid[m] for m in modes if m in grid},
                         "bold": [m for m in modes if m in stress_modes], "primary_set": list(H1_SET)}
    a["sublet"] = {f: [num(SUBLET, m, f) for m in modes] for f in ("median", "min", "max")}
    a["mpc"] = [num(MPC, m) for m in modes]
    lo, hi, cheap, dear, ties = [], [], [], [], {}
    for m in modes:
        v = {t: num(t, m) for t in H1_SET}
        lo.append(min(v.values()))
        hi.append(max(v.values()))
        at = [t for t in H1_SET if v[t] == lo[-1]]
        cheap.append(at[0])
        dear.append(max(H1_SET, key=lambda t: v[t]))
        if len(at) > 1:
            ties[m] = at
    a["primary"] = {"lo": lo, "hi": hi, "dearest": dear}
    a["cheapest"] = {"tag": cheap, "key": [R.key(t) for t in cheap], "ties": ties}
    a["n_weeks"] = int(need(rows[SUBLET], "r0", modes[0], "n", what=STRESS))
    a["source"] = "sf_stress_ms7.json data.tables.e7r_modes.rows[tag].r0[mode] (checked against e7r tags.<tag>.r0)"
    return a


def panel_b(oos: Mapping, e7o: Mapping) -> dict:
    """(b): sf_oos.json data.a's margins per cell (the cheapest primary baseline minus Sublet), checked against e7o's
    folds.<fold>.sublet_vs_h1.oos (Sublet minus the cheapest: the sign flips), with the counts of positive cells
    checked against the extract's caption values."""
    a = need(oos, "a", what=OOS)
    cells = [str(c) for c in need(a, "cells", what=OOS)]
    cap = need(oos, "labels", "caption_values", what=OOS)
    rows = []
    for name, label, cap_key in B_ROWS:
        fold, metric = name.split("_")
        vals = [None if v is None else float(v) for v in need(a, name, what=OOS)]
        ref = need(e7o, "folds", fold, "sublet_vs_h1", "oos", R.TRACE if metric == "r0" else "W0", what=E7O)
        want = [None if (ref.get(c) or {}).get("d") is None else -float(ref[c]["d"]) for c in cells]
        bad = [c for c, v, w in zip(cells, vals, want) if not _same(v, w)]
        if bad:
            raise style.StyleError(f"{OOS}: data.a.{name} differs from {E7O}'s sublet_vs_h1 in cells {bad} (a stale "
                                   "extract: rerun figs/supp/sf_oos.py)")
        got = [v for v in vals if v is not None]
        wins = sum(1 for v in got if v > 0)
        if wins != int(need(cap, cap_key, what=OOS)):
            raise style.StyleError(f"{OOS}: {wins} cells of {name} are positive, labels.caption_values.{cap_key} is "
                                   f"{cap[cap_key]}")
        rows.append({"name": name, "label": label, "fold": fold, "metric": metric, "values": vals,
                     "median": float(statistics.median(got)), "min": min(got), "max": max(got), "wins": wins,
                     "n": len(cells), "missing": [c for c, v in zip(cells, vals) if v is None],
                     "negative": [c for c, v in zip(cells, vals) if v is not None and v <= 0]})
    return {"cells": cells, "rows": rows, "n_cells": int(need(cap, "n_cells", what=OOS)),
            "source": "sf_oos.json data.a.{fwd,rev}_{r0,W0} (checked against e7o sublet_vs_h1)"}


def _member(members: Sequence[Mapping], tag: str) -> Mapping:
    for m in members:
        if m.get("tag") == tag:
            return m
    raise MissingKey(f"{BL}: no member {tag!r} in data.rows")


def _c_entry(members: Sequence[Mapping], tag: str, e7r: Mapping, weeks: Sequence[str]) -> dict:
    """One policy of (c): per metric the per-week margins of e7r (baseline minus Sublet) with their median, min and max,
    checked against sf_bl_ms7.json's member block; None where the policy has no week (MPC-oracle's W0)."""
    m = _member(members, tag)
    out: dict[str, Any] = {"tag": tag, "key": R.key(tag)}
    for metric, _ in C_METRICS:
        st = need(m, metric, what=f"{BL} {tag}")
        pw = need(e7r, "margins", tag, metric, what=E7R).get("per_week") or {}
        vals = [pw.get(w) for w in weeks]
        if not st.get("n"):
            if any(v is not None for v in vals):
                raise style.StyleError(f"{BL}: {tag}'s {metric} has no weeks, {E7R} has values")
            out[metric] = None
            continue
        if any(v is None for v in vals):
            raise MissingKey(f"{E7R}: margins.{tag}.{metric}.per_week lacks weeks "
                             f"{[w for w, v in zip(weeks, vals) if v is None]}")
        s = _stats([float(v) for v in vals])
        for f in ("median", "min", "max", "n"):
            if not _same(st.get(f), s[f]):
                raise style.StyleError(f"{BL}: {tag}'s {metric} {f} is {st.get(f)}, the weeks of {E7R} give {s[f]} "
                                       "(a stale extract: rerun figs/supp/sf_bl_ms7.py)")
        out[metric] = {**s, "weeks": [float(v) for v in vals], "wins": int(st.get("wins", 0))}
    return out


def panel_c(bl: Mapping, e7r: Mapping, weeks: Sequence[str]) -> dict:
    """(c): the transplant rows and the single rows of sf_bl_ms7.json, with the weekly values of e7r's margins; the
    transplants ordered by their base's median W0 margin, largest first (the arrows then fall in a cascade)."""
    members = [m for r in need(bl, "rows", what=BL) for m in r.get("members") or []]
    rows = [{"kind": "transplant", "name": name, "base": _c_entry(members, base, e7r, weeks),
             "variant": _c_entry(members, variant, e7r, weeks)} for base, variant, name in C_TRANSPLANTS]
    rows.sort(key=lambda r: -r["base"]["W0"]["median"])
    rows += [{"kind": "single", "name": name, "base": _c_entry(members, tag, e7r, weeks)} for tag, name in C_SINGLES]
    return {"rows": rows, "metrics": [m for m, _ in C_METRICS], "x": dict(C_METRICS), "weeks": list(weeks),
            "source": "sf_bl_ms7.json data.rows[*].members (checked against e7r margins.<tag>.<metric>.per_week)"}


def caption(d: Mapping) -> str:
    """The caption draft (every number from the inputs)."""
    a, b = d["a"], d["b"]
    hi = _p_text(max(a["p"].values()))
    spread = " and ".join(m.rsplit("-", 1)[1] for m in a["modes"] if m.startswith("L-co-reg-"))
    wins = ", ".join(f"{r['wins']}" for r in b["rows"])
    return (f"Fig. 4. Robustness on {a['n_weeks']} confirmation weeks, as fractions of the all-fallback bill. (a) "
            f"Median cost under each lender: trace; i.i.d. at p from 0 (honoring) to {hi}; peak-aligned and regional "
            f"at spread {spread}; shocks, safe-site and eager (bold: the {R.count(len(a['bold']))} lenders of W0). "
            f"Band: Sublet's weekly min-max; grey bar: the primary baselines' medians, the cheapest marked at its left "
            f"end; open diamond: tuned MPC. (b) Calibration held out, per cell ({b['n_cells']} per fold): the cheapest "
            f"primary baseline minus Sublet; tick: median; open: Sublet costs more; right: cells where Sublet costs "
            f"less ({wins}). (c) Stronger baselines and, for reference, MPC with oracle forecast and protected-only "
            f"renting, minus Sublet in the same week: median (marker), min-max (bar) and weeks (dots); small, filled: "
            f"the transplant to k-bar; fractions: weeks where Sublet costs less, shown where fewer than all; not run: "
            f"run under the trace lender only. (b, c) Blue line: Sublet.")


def build(inp: Inputs) -> dict:
    stress = _extract(inp, STRESS, "sf_stress_ms7")
    oos = _extract(inp, OOS, "sf_oos")
    bl = _extract(inp, BL, "sf_bl_ms7")
    e7r = _json(inp, E7R)
    e7o = _json(inp, E7O)
    weeks = R.check_weeks(e7r, E7R)
    for name, w in ((STRESS, stress.get("weeks")), (BL, bl.get("weeks"))):
        if [str(x) for x in (w or [])] != weeks:
            raise style.StyleError(f"{name}: weeks {w} are not {E7R}'s {weeks}")
    data: dict[str, Any] = {"a": panel_a(stress, e7r), "b": panel_b(oos, e7o), "c": panel_c(bl, e7r, weeks)}
    reduced = {"sf_stress_ms7": bool((stress.get("meta") or {}).get("reduced")),
               "sf_oos": bool((oos.get("meta") or {}).get("reduced")),
               "sf_bl_ms7": bool((bl.get("meta") or {}).get("reduced")),
               "e7r": bool((e7r.get("meta") or {}).get("reduced")),
               "e7o": any(bool((f.get("meta") or {}).get("reduced")) for f in (e7o.get("folds") or {}).values())}
    data["labels"] = {**LABELS, "titles": dict(TITLES), "status": STATUS}
    cap = caption(data)
    data["labels"].update(caption=cap, caption_chars=len(cap),
                          caption_lines_est=math.ceil(len(cap) / CAPTION_LINE_CHARS))
    if data["labels"]["caption_lines_est"] > CAPTION_LINES:
        raise style.StyleError(f"{NAME}: the caption draft has {len(cap)} characters, more than {CAPTION_LINES} lines")
    data["scope"] = {"weeks": weeks, "policy_seed": 0, "modes": data["a"]["modes"], "trace_mode": R.TRACE,
                     "W0_modes": data["a"]["bold"], "folds": ["fwd", "rev"], "cells": data["b"]["cells"]}
    data["meta"] = {"reduced": any(reduced.values()), "reduced_by_input": reduced,
                    "stand_in": in_root() != style.REPO,
                    "e7r_git_revision": (e7r.get("meta") or {}).get("git_revision"),
                    "e7o_git_revision": e7o.get("git_revision"),
                    "inputs_sha256": {n: _sha(inp, n) for n in INPUTS}, "sources": list(inp.sources)}
    return data


# ---------------------------------------------------------------------------------------------------------------
# Layout
def row_positions(sizes: Sequence[int], gap: float = GROUP_GAP) -> list[float]:
    """The y of each row (top to bottom, one row apart) in groups of `sizes` rows, `gap` rows between groups."""
    out, y = [], 0.0
    for k, n in enumerate(sizes):
        if k:
            y += gap
        for _ in range(n):
            out.append(y)
            y += 1.0
    return out


def _names_in(fig, names: Sequence[str], bold: Sequence[bool] = ()) -> float:
    bold = list(bold) + [False] * (len(names) - len(bold))
    return max(text_width_in(fig, s) * (1.08 if b else 1.0) for s, b in zip(names, bold)) + NAME_PAD_PT / 72 + 0.03


def layout(fig, data: Mapping) -> dict:
    """Widths in inches: (a) and (b) fixed, (c)'s two sub-axes share the rest (C_SPLIT to the trace cost); each panel's
    left reserve holds its row names (and, before (c)'s names, (b)'s counts)."""
    W = float(fig.get_size_inches()[0])
    a, b, c = data["a"], data["b"], data["c"]
    a_names = _names_in(fig, [a["names"][m] for m in a["modes"]] + list(data["labels"]["a_headers"].values()),
                        [m in a["bold"] for m in a["modes"]])
    b_names = (_names_in(fig, [r["label"] for r in b["rows"]]) + B_HEAD_GAP_PT / 72
               + max(text_width_in(fig, s) for s in data["labels"]["b_groups"]))   # the metric left of the fold
    counts = max(text_width_in(fig, f"{r['wins']}/{r['n']}") for r in b["rows"]) + COUNT_PAD_PT / 72
    c_names = _names_in(fig, [r["name"] for r in c["rows"]])
    left = [a_names, GUTTER_IN + b_names, counts + GUTTER_IN + c_names, C_SUB_GAP_IN]
    rest = W - sum(left) - style.MARGIN_RIGHT - A_AXES_IN - B_AXES_IN
    if rest < 1.0:
        raise style.StyleError(f"{NAME}: (c) has {rest:.2f} in for its two sub-axes")
    widths = [A_AXES_IN, B_AXES_IN, C_SPLIT * rest, (1.0 - C_SPLIT) * rest]
    return {"left_in": left, "axes_in": widths,
            "c_slot_in": sum(left[:3]) + sum(widths[:2]) - c_names}


# ---------------------------------------------------------------------------------------------------------------
# Drawing
def _tint(color: str) -> tuple:
    return tuple(1.0 - ARROW_TINT * (1.0 - v) for v in to_rgb(color))


def _marker_kw(key: str, size: float | None = None) -> dict:
    p = style.policy(key)
    return dict(marker=p.marker, markersize=p.markersize if size is None else size,
                markeredgewidth=style.MARKER_EDGE_PT, markeredgecolor=p.edgecolor or p.color,
                markerfacecolor="white" if p.fill == "open" else p.color)


def _rows_axis(ax, ys: Sequence[float], names: Sequence[str] | None) -> None:
    """A row axis: no y spine, no y ticks, the names (if any) NAME_PAD_PT left of the axes, top row on top."""
    ax.set_ylim(max(ys) + ROW_PAD, min(ys) - ROW_PAD)
    ax.spines["left"].set_visible(False)
    ax.set_yticks(list(ys))
    if names is None:
        ax.tick_params(axis="y", length=0, labelleft=False)
    else:
        ax.set_yticklabels(list(names))
        ax.tick_params(axis="y", length=0, pad=NAME_PAD_PT)


def _rules(ax, ys: Sequence[float], sizes: Sequence[int]) -> None:
    """Thin rules between the groups of rows."""
    i = 0
    for n in sizes[:-1]:
        i += n
        ax.axhline(0.5 * (ys[i - 1] + ys[i]), color=SEPARATOR, linewidth=SEPARATOR_PT, zorder=0.4)


def _bar(ax, x0: float, x1: float, y: float, h: float, **kw) -> Rectangle:
    r = Rectangle((x0, y - 0.5 * h), x1 - x0, h, linewidth=0, **kw)
    ax.add_patch(r)
    return r


def _pt_per_row(ax) -> float:
    _, _, _, h = style.axes_rect_in(ax)
    lo, hi = ax.get_ylim()
    return h * 72.0 / abs(lo - hi)


def _zero_line(ax) -> None:
    """The zero line of a margin axis, Sublet's level: a thin line in Sublet's blue."""
    style.reference_line(ax, x=0.0, color=style.policy("sublet_v2").color, linewidth=ZERO_PT)


def _zero_label(ax, y: float, text: str):
    """Sublet's name on its zero line, in the gap between two groups of rows (white behind it: the rule there)."""
    t = ax.annotate(text, xy=(0.0, y), xytext=(NOTE_PAD_PT - 1.0, 0), textcoords="offset points", ha="left",
                    va="center", fontsize=style.TICK_PT, color=style.policy("sublet_v2").text_color,
                    bbox=dict(boxstyle="square,pad=0.15", facecolor="white", edgecolor="none"), zorder=style.Z_SUBLET)
    return t


def group_headers(ax, items: Sequence[tuple[float, str]]) -> list:
    """Grey group headers in the row names' column, left-aligned at its left edge (the leftmost row name), each at its
    row y (data); their baselines aligned with the row names'."""
    fig = ax.figure
    names = [tk.label1 for tk in ax.yaxis.get_major_ticks() if tk.label1.get_text()]
    r = fig.canvas.get_renderer()
    left_pt = (min(t.get_window_extent(r).x0 for t in names) / fig.dpi - style.axes_rect_in(ax)[0]) * 72.0
    heads = []
    for y, text in items:
        m = re.fullmatch(r"(.*?)\$([A-Za-z])\$", text)    # "words $v$": the words, then v in italic (a mathtext
        parts = [(m.group(1), "normal"), (m.group(2), "italic")] if m else [(text, "normal")]   # line's box is 10 pt high)
        dx = left_pt
        for part, fstyle in parts:
            t = ax.annotate(part.rstrip(), xy=(0.0, y), xycoords=("axes fraction", "data"), xytext=(dx, 0),
                            textcoords="offset points", ha="left", va="center_baseline", fontsize=style.TICK_PT,
                            fontstyle=fstyle, color=FALLBACK_GREY, annotation_clip=False)
            t._sublet_role = "group_header"
            heads.append(t)
            dx += text_width_in(fig, part + "x") * 72.0 - text_width_in(fig, "x") * 72.0
    align_baselines(names + heads)
    return heads


def side_headers(ax, items: Sequence[tuple[float, str]]) -> list:
    """(b)'s grey group headers (the metric), left of the row names (the fold) at the column's left edge, each centered
    on its group of two rows: the rows keep the panel's height (a header row above each group crowded the swarms)."""
    fig = ax.figure
    names = [tk.label1 for tk in ax.yaxis.get_major_ticks() if tk.label1.get_text()]
    r = fig.canvas.get_renderer()
    name_left_pt = (min(t.get_window_extent(r).x0 for t in names) / fig.dpi - style.axes_rect_in(ax)[0]) * 72.0
    width_pt = max(text_width_in(fig, text) for _, text in items) * 72.0
    heads = []
    for y, text in items:
        t = ax.annotate(text, xy=(0.0, y), xycoords=("axes fraction", "data"),
                        xytext=(name_left_pt - B_HEAD_GAP_PT - width_pt, 0), textcoords="offset points", ha="left",
                        va="center", fontsize=style.TICK_PT, color=FALLBACK_GREY, annotation_clip=False)
        t._sublet_role = "group_header"
        heads.append(t)
    return heads


def draw_a(ax, a: Mapping, lab: Mapping) -> None:
    sizes = [len(g["modes"]) for g in a["groups"]]
    ys = row_positions(sizes, A_GROUP_GAP)
    _rows_axis(ax, ys, [a["names"][m] for m in a["modes"]])
    for tk, m in zip(ax.yaxis.get_major_ticks(), a["modes"]):
        if m in a["bold"]:
            tk.label1.set_fontweight("bold")
    ax.set_xlim(*A_XLIM)
    ax.set_xticks(A_XTICKS)
    ax.xaxis.set_major_formatter(style.PLAIN)
    ax.set_xlabel(lab["a_x"])
    # a rule between two groups, half way between the first group's last row and the second's header, one row above
    # the second's first row
    heads, k = [], 0
    for gi, (g, n) in enumerate(zip(a["groups"], sizes)):
        if gi:
            y_head = ys[k] - 1.0
            ax.axhline(0.5 * (ys[k - 1] + y_head), color=SEPARATOR, linewidth=SEPARATOR_PT, zorder=0.4)
            if g["name"] in lab["a_headers"]:
                heads.append((y_head, lab["a_headers"][g["name"]]))
        k += n
    ax.axvline(1.0, color=FALLBACK_GREY, linewidth=FALLBACK_PT, zorder=style.Z_REFERENCE)
    sub = style.policy("sublet_v2")
    z_band = sub.zorder - 0.3
    for i, y in enumerate(ys):
        lo = a["primary"]["lo"][i]
        bar, = ax.plot([lo, a["primary"]["hi"][i]], [y, y], color=PRIMARY_GREY, linewidth=PRIMARY_PT,
                       solid_capstyle="butt", zorder=0.6)
        bar._sublet_role = "primary"
        _bar(ax, a["sublet"]["min"][i], a["sublet"]["max"][i], y, BAND_H, facecolor=sub.color,
             alpha=style.BAND_ALPHA, zorder=z_band)
        ax.plot([lo], [y], linestyle="none", zorder=z_band + 0.1,
                **_marker_kw(a["cheapest"]["key"][i], SMALL_MARKER_PT))
    # MPC on Sublet's row, under Sublet's dot: seen where the two medians differ by more than half a marker
    mpc, = ax.plot(a["mpc"], ys, linestyle="none", zorder=sub.zorder - 0.1, **_mpc_kw())
    mpc._sublet_role = "mpc"
    style.scatter_policy(ax, "sublet_v2", a["sublet"]["median"], ys)
    align_baselines([tk.label1 for tk in ax.yaxis.get_major_ticks()[:len(ys)]])
    ax._sublet_headers = group_headers(ax, heads)


def _mpc_kw() -> dict:
    """(a)'s mark of tuned MPC, a reference on Sublet's row: the registry's diamond, outlined in dark grey and white
    inside, so that it does not compete with Sublet's dot ((c)'s MPC row, named, keeps the registry's yellow)."""
    return dict(marker=style.policy("mpc").marker, markersize=MPC_MARKER_PT, markeredgewidth=style.MARKER_EDGE_PT,
                markeredgecolor=MPC_EDGE, markerfacecolor="white")


def fallback_label(ax, a: Mapping, text: str):
    """(a)'s "All-fallback" FALLBACK_PAD_PT right of its line, centered between the key's bottom and the top of the
    rows whose primary bars cross the line (the worst-case lenders): rows with nothing right of the line. (Fig. 3 sets
    the label above the axes; here (a)'s title reaches past the line.)"""
    fig = ax.figure
    r = fig.canvas.get_renderer()
    key_bottom = min(k.get_window_extent(r).y0 for k in ax._sublet_keys)
    ys = row_positions([len(g["modes"]) for g in a["groups"]], A_GROUP_GAP)
    cross = [y for y, hi in zip(ys, a["primary"]["hi"]) if hi >= 1.0]
    top = ax.transData.transform((1.0, min(cross) - 0.5))[1] if cross else ax.get_window_extent(r).y0
    y_mid = ax.transData.inverted().transform((0.0, 0.5 * (key_bottom + top)))[1]
    t = ax.annotate(text, xy=(1.0, y_mid), xytext=(FALLBACK_PAD_PT, 0), textcoords="offset points", ha="left",
                    va="center_baseline", fontsize=style.TICK_PT, color=FALLBACK_GREY)
    t._sublet_role = "fallback_label"
    return t


def a_key(ax, a: Mapping, lab: Mapping) -> list:
    """(a)'s key, KEY_GAP_PT right of the all-fallback line at the axes' top: Sublet (median and band), the primary
    baselines' bar and tuned MPC; below it, under a grey header, the markers of the primary baselines that are the
    cheapest under some lender (registry labels)."""
    sub = style.policy("sublet_v2")
    h_sub = (Patch(facecolor=sub.color, alpha=style.BAND_ALPHA, linewidth=0),
             Line2D([], [], linestyle="none", **_marker_kw("sublet_v2")))
    first = [(h_sub, sub.label),
             (Line2D([], [], color=PRIMARY_GREY, linewidth=PRIMARY_PT, solid_capstyle="butt"), lab["primary"]),
             (Line2D([], [], linestyle="none", **_mpc_kw()), lab["mpc"])]
    second = [(Line2D([], [], linestyle="none", **_marker_kw(k, SMALL_MARKER_PT)), style.policy(k).label)
              for k in style.legend_order(a["cheapest"]["key"])]
    fig = ax.figure
    r = fig.canvas.get_renderer()
    axb = ax.get_window_extent(r)
    x = (ax.transData.transform((1.0, 0.0))[0] + KEY_GAP_PT * fig.dpi / 72 - axb.x0) / axb.width
    kw = dict(loc="upper left", frameon=False, borderaxespad=0.0, borderpad=0.0, handlelength=1.1, handleheight=0.7,
              handletextpad=0.5, labelspacing=0.28, alignment="left",
              handler_map={tuple: HandlerTuple(ndivide=1, pad=0)})
    leg1 = ax.legend([h for h, _ in first], [s for _, s in first],
                     bbox_to_anchor=(x, 1.0 - KEY_TOP_PT * fig.dpi / 72 / axb.height), **kw)
    leg1.set_zorder(5)
    ax.add_artist(leg1)
    y = (leg1.get_window_extent(r).y0 - KEY_HEADER_GAP_PT * fig.dpi / 72 - axb.y0) / axb.height
    leg2 = ax.legend([h for h, _ in second], [s for _, s in second], bbox_to_anchor=(x, y), title=lab["cheapest"],
                     title_fontsize=style.TICK_PT, **kw)
    leg2.get_title().set_color(FALLBACK_GREY)
    leg2.set_zorder(5)
    ax._sublet_keys = [leg1, leg2]
    return [leg1, leg2]


def swarm(values: Sequence[float], per_pt: float, row_pt: float, d_pt: float) -> list[float]:
    """Vertical offsets (rows) that keep dots of diameter d_pt apart within a row: each dot, in order of value, takes
    the first offset of 0, +s, -s, +2s, ... (s = B_SWARM_STEP) at which it clears every dot placed before it."""
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    placed: list[tuple[float, float]] = []
    out = [0.0] * len(values)
    cands = [0.0] + [s * k * B_SWARM_STEP for k in range(1, 6) for s in (1, -1)]
    for i in order:
        x = values[i] / per_pt
        best = cands[-1]
        for c in cands:
            if all(math.hypot(x - px, (c - py) * row_pt) >= d_pt for px, py in placed):
                best = c
                break
        placed.append((x, best))
        out[i] = best
    return out


def draw_b(ax, b: Mapping, lab: Mapping) -> list:
    rows = b["rows"]
    ys = row_positions([2, 2])
    _rows_axis(ax, ys, [r["label"] for r in rows])
    ax.set_xlim(*B_XLIM)
    ax.set_xticks(B_XTICKS)
    ax.xaxis.set_major_formatter(style.PLAIN)
    ax.set_xlabel(lab["b_x"])
    _zero_line(ax)
    _rules(ax, ys, [2, 2])
    fig = ax.figure
    x0, y0, w, h = style.axes_rect_in(ax)
    row_pt = _pt_per_row(ax)
    per_pt = (B_XLIM[1] - B_XLIM[0]) / (w * 72.0)
    col = style.policy("sublet_v2").color
    d_pt = B_DOT_PT + B_DOT_EDGE_PT
    counts = []
    for y, r in zip(ys, rows):
        vals = [v for v in r["values"] if v is not None]
        offs = swarm(vals, per_pt, row_pt, d_pt)
        for v, o in zip(vals, offs):
            ax.plot([v], [y + o], linestyle="none", marker="o", markersize=B_DOT_PT, markeredgewidth=B_DOT_EDGE_PT,
                    markeredgecolor=col if v > 0 else B_LOSS_EDGE, markerfacecolor=col if v > 0 else "white",
                    zorder=style.Z_SUBLET)
        over = (0.5 * d_pt + B_MEDIAN_OVER_PT) / row_pt      # the tick spans the row's swarm and 1 pt more
        tick, = ax.plot([r["median"]] * 2, [y + min(offs) - over, y + max(offs) + over], color=B_MEDIAN_COLOR,
                        linewidth=B_MEDIAN_PT, zorder=style.Z_SUBLET + 0.1, solid_capstyle="butt")
        tick._sublet_role = "median"
        counts.append(ax.annotate(f"{r['wins']}/{r['n']}", xy=(1.0, y), xycoords=("axes fraction", "data"),
                                  xytext=(COUNT_PAD_PT, 0), textcoords="offset points", ha="left",
                                  va="center_baseline", fontsize=style.TICK_PT))
    ax._sublet_headers = side_headers(ax, [(0.5 * (ys[2 * k] + ys[2 * k + 1]), text)
                                           for k, text in enumerate(lab["b_groups"])])
    _zero_label(ax, 0.5 * (ys[1] + ys[2]), lab["sublet"])
    return counts


def _weeks(ax, y: float, st: Mapping, color) -> None:
    ax.plot(st["weeks"], [y] * len(st["weeks"]), linestyle="none", marker="o", markersize=C_WEEK_DOT_PT,
            markeredgewidth=0, markerfacecolor=color, alpha=C_WEEK_ALPHA, zorder=style.Z_DATA - 0.3)


def _range(ax, y: float, st: Mapping, color) -> None:
    ax.plot([st["min"], st["max"]], [y, y], color=color, linewidth=C_RANGE_PT, zorder=style.Z_DATA - 0.2,
            solid_capstyle="butt")


def _note(ax, x: float, y: float, text: str, **kw):
    return ax.annotate(text, xy=(x, y), xytext=(NOTE_PAD_PT, 0), textcoords="offset points", ha="left",
                       va="center_baseline", fontsize=style.TICK_PT, color=FALLBACK_GREY, **kw)


def _count(ax, y: float, st: Mapping, marker_pt: float, per_pt: float):
    """The weeks where Sublet costs less, right of the row's marks, where fewer than all."""
    if st["wins"] >= st["n"]:
        return None
    x = max(st["max"], st["median"] + 0.5 * marker_pt * per_pt)
    return _note(ax, x, y, f"{st['wins']}/{st['n']}")


def draw_c(axes: Sequence, c: Mapping, lab: Mapping) -> None:
    rows = c["rows"]
    sizes = [sum(1 for r in rows if r["kind"] == "transplant"), sum(1 for r in rows if r["kind"] != "transplant")]
    ys = row_positions(sizes)
    for j, (ax, metric) in enumerate(zip(axes, c["metrics"])):
        _rows_axis(ax, ys, [r["name"] for r in rows] if j == 0 else None)
        ax.set_xlim(*C_XLIMS[metric])
        ax.set_xticks(C_XTICKS[metric])
        ax.xaxis.set_major_formatter(style.PLAIN)
        ax.set_xlabel(c["x"][metric])
        _zero_line(ax)
        _rules(ax, ys, sizes)
        x0, y0, w, h = style.axes_rect_in(ax)
        per_pt = (C_XLIMS[metric][1] - C_XLIMS[metric][0]) / (w * 72.0)
        for i, (y, r) in enumerate(zip(ys, rows)):
            p = style.policy(r["base"]["key"])
            dot = p.color if p.edgecolor is None else p.edgecolor      # the yellow policies' dots and bars in black
            bar = p.text_color
            st = r["base"][metric]
            if r["kind"] == "single":
                if st is None:
                    _note(ax, 0.0, y, lab["not_run"], fontstyle="italic")
                    continue
                _weeks(ax, y, st, dot)
                _range(ax, y, st, bar)
                ax.plot([st["median"]], [y], linestyle="none", zorder=style.Z_DATA + 0.2, **_marker_kw(p.key))
                _count(ax, y, st, p.markersize, per_pt)
                continue
            sv = r["variant"][metric]
            yb, yv = y - C_OFFSET, y + C_OFFSET
            for yy, s in ((yb, st), (yv, sv)):
                _weeks(ax, yy, s, dot)
                _range(ax, yy, s, bar)
            ax.plot([st["median"]], [yb], linestyle="none", zorder=style.Z_DATA + 0.2, **_marker_kw(p.key))
            ax.plot([sv["median"]], [yv], linestyle="none", zorder=style.Z_DATA + 0.2, marker=p.marker,
                    markersize=GHOST_PT, markeredgewidth=GHOST_EDGE_PT, markeredgecolor=p.edgecolor or p.color,
                    markerfacecolor=p.color)
            _count(ax, yb, st, p.markersize, per_pt)
            _count(ax, yv, sv, GHOST_PT, per_pt)
            if abs(sv["median"] - st["median"]) / per_pt >= ARROW_MIN_PT:
                arr = style.arrow(ax, (st["median"], yb), (sv["median"], yv), color=_tint(dot), linewidth=ARROW_PT,
                                  shrinkA=0.5 * p.markersize + 0.6, shrinkB=0.5 * GHOST_PT + 0.4,
                                  arrowstyle=ARROW_STYLE)
                arr.set_zorder(style.Z_DATA + 0.1)
        if j == 0:
            _zero_label(ax, 0.5 * (ys[sizes[0] - 1] + ys[sizes[0]]), lab["sublet"])
        else:
            sub_key(ax, ys[sizes[0] - 1], rows[sizes[0] - 1], lab, per_pt)
    align_baselines([tk.label1 for tk in axes[0].yaxis.get_major_ticks()[:len(ys)]])


def sub_key(ax, y: float, row: Mapping, lab: Mapping, per_pt: float) -> list:
    """(c)'s key of a transplant's two sub-rows, on the W0 axis right of the last transplant's marks (the free part of
    the panel), about that row's sub-rows: a generic grey glyph (the base, "as built": the base marker's size, open; the
    transplant: small and filled) and its name."""
    x = max(max(e["W0"]["max"], e["W0"]["median"] + 0.5 * style.MARKER_PT * per_pt)
            for e in (row["base"], row["variant"])) + SUB_KEY_PAD_PT * per_pt
    out = []
    dy_rows = SUB_KEY_DY_PT / _pt_per_row(ax)
    for dy, text, size, fill in ((-dy_rows, lab["as_built"], style.MARKER_PT, "white"),
                                 (dy_rows, lab["kbar"], GHOST_PT, SUB_KEY_GREY)):
        g, = ax.plot([x], [y + dy], linestyle="none", marker="^", markersize=size,
                     markeredgewidth=style.MARKER_EDGE_PT if fill == "white" else GHOST_EDGE_PT,
                     markeredgecolor=SUB_KEY_GREY, markerfacecolor=fill, zorder=style.Z_DATA)
        g._sublet_role = "sub_row_glyph"
        t = ax.annotate(text, xy=(x, y + dy), xytext=(0.5 * style.MARKER_PT + 2.0, 0), textcoords="offset points",
                        ha="left", va="center_baseline", fontsize=style.TICK_PT, color=FALLBACK_GREY)
        t._sublet_role = "sub_row_name"
        out.append(t)
    align_baselines(out)
    return out


def draw(data: Mapping) -> Any:
    lab = data["labels"]
    fig = style.new_figure(NAME)
    lay = layout(fig, data)
    ax_a, ax_b, ax_c0, ax_c1 = style.panel_row(fig, lay["axes_in"], left=lay["left_in"],
                                               sharey=[False, False, False, True])
    ax_c0._sublet_slot_left_in = float(lay["c_slot_in"])
    draw_a(ax_a, data["a"], lab)
    draw_b(ax_b, data["b"], lab)
    draw_c([ax_c0, ax_c1], data["c"], lab)
    a_key(ax_a, data["a"], lab)
    titles = []
    for t, k in zip(style.panel_letters([ax_a, ax_b, ax_c0]), "abc"):
        titles.append(R.title(t, lab["titles"][k]))
    fallback_label(ax_a, data["a"], lab["fallback"])
    fig._sublet_panels = {"a": ax_a, "b": ax_b, "c": [ax_c0, ax_c1]}
    return fig


def _guard_reduced(data: Mapping) -> None:
    """Data from a reduced run or from another input root is never written into paper/figures/ or code/sim/out/figs/
    (a reduced extract there would end the rebuild entry's pending state)."""
    meta = data.get("meta") or {}
    if (meta.get("reduced") or meta.get("stand_in")) and not (os.environ.get(style.ENV_PDF_DIR)
                                                              and os.environ.get(style.ENV_OUT_DIR)):
        why = "a reduced run (meta.reduced)" if meta.get("reduced") else "an input root other than the repository"
        raise SystemExit(f"[{NAME}] the inputs are from {why}: set {style.ENV_PDF_DIR} and {style.ENV_OUT_DIR} to "
                         f"scratch folders; nothing is written into paper/figures/ or code/sim/out/figs/")


def main(argv: Sequence[str] | None = None) -> dict:
    def build_checked(inp: Inputs) -> dict:
        data = build(inp)
        _guard_reduced(data)
        return data

    def draw_checked(data: Mapping) -> Any:
        _guard_reduced(data)
        return draw(data)

    try:
        return cli(NAME, build_checked, draw_checked, argv, doc=__doc__)
    except MissingInput as err:
        print(err.code, file=sys.stderr)
        raise SystemExit(2) from None


if __name__ == "__main__":
    main(sys.argv[1:])
