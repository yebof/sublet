"""Fig. 6 of the paper: the measured revocation loss against Section IV's bounds (figure name fig8loss, W1 x 1.95 in).

Every plotted number is read from two versioned figure extracts and one theory-check output; the script runs no
experiment and computes no bound:
  code/sim/out/figs/fig5.json   (a)'s instances (from E1 and the C3 checks) and RR-renew under the adaptive lender of
                                Theorem 2(a) (thm:lower) with the limit rho m / (m + rho - 1) (from E10, Supplement
                                Fig. fig:loss)
  code/sim/out/figs/fig6.json   RR-renew under the safe-site lender (private information) and Marking under the
                                i.i.d.-step lender (public information), with their 95% intervals (from E10,
                                Supplement Fig. fig:public)
  code/theory_checks/c3/o1/out/o1_lb.json   the bounds at rho = 16 (table A): the limit (adaptive_T4), LB_A, LB_C,
                                and the upper bounds min(rho, 2m) (UB_I1, Theorem 3(a), thm:public) and
                                min(rho, 2 h_m + 1) (UB_I2, Theorem 3(c) with (a))
The frozen fig5_e1_e10.py and fig6_e10.py stay as they are (the supplement's Figs. fig:loss and fig:public).

Both panels plot a cost ratio on one log2 y axis (Y_FLOOR to about 22), shared, with each panel's ratio named in its
title on the panel letter's line in place of a y label (two y labels would leave (b) too narrow for its label column),
in the paper's notation (macros OPTeager/OPTsw, Exp[ALG]/Exp[OPT]). No legend row: every series is labeled in its panel
(the row described (b) only and sat over (a)); the caption names the policies.
(a) OPT_eager / OPT(sigma, omega) against rho (log2, 1 to 19): Theorem 1(b)'s (thm:reduction) tight single-site family
    at the largest T of E1 (filled circles, A_MARKER_PT, on top) and at the T of c3_benchmark (open circles,
    T60_RING_PT, behind them: where the two nearly coincide, at rho = 1.5 and 2, the open one shows as a ring around
    the filled one), the rho < 2 instance (open diamonds, SMALL_RHO_PT; drawn at rho <= SMALL_RHO_DRAWN_MAX: its
    point at rho = 1.9 lies 1.6 pt from the tight family's at rho = 2 and would hide it; the extract keeps it), the
    random core instances (light grey dots, CORE_GREY, a background family) and the one-day trace instances, each
    drawn as its bound bracket (lo to hi of the ratio, from the MILP's bounds): a thin dark grey vertical line
    (TRACE_LW) with small caps (TRACE_CAP_PT), the instances of one rho side by side, TRACE_DODGE_PT apart about
    their true rho (a bracket of zero height shows as one cap), labeled "trace, brackets"; the dashed max(2, rho) (Theorem 1(b)). Each marker kind is labeled directly next
    to its points (A_LABELS: anchor point, offset, alignment; T = 3000 above the line at the filled rho = 8 point,
    T = 60 below it at the open one); the script fails (StyleError) if a label covers a marker or if two markers of
    the foreground kinds come within MARK_CLEAR_PT of each other (check_marks_clear; a filled and an open circle of
    the tight family at the same rho are a ring by design, and the random core is a background family).
(b) E[ALG] / E[OPT] at rho = 16 against the number of sites m on the single-LLM family: the grey bounds of o1_lb.json
    at m = 2, 3, 4, 8, 16, 64, each drawn through the extracts' equal value at m = 32 as well (merged; table A lacks
    32, where a concave bound drawn straight from 16 to 64 runs up to 1.6 pt under the hexagon on it): solid, the
    limit of LB_T, which RR-renew under the adaptive lender attains (hexagons, AD_MARKER_PT); dashed, min(rho, 2m),
    labeled above its flat 16, and min(rho, 2 h_m + 1), which equals 2 h_m + 1 at every m drawn (checked) and is
    labeled so; the lower bounds LB_A (from m = 4) and LB_C dotted (LOWER_GREY, LOWER_PT, LOWER_DASHES, as Fig. 7's
    LB_react, darker so that the dots read on an orange line) above the policy lines, drawn through their values at
    the measured m only, as the policy lines are (their m = 3 lies between two measured points; drawn, LB_C bulges
    off Marking's line there and LB_A crosses LB_C). The limit, 2 h_m + 1, LB_A and LB_C are labeled in a column right
    of m = 64 (common.right_theory_lines). RR-renew under the safe-site lender (solid) and Marking under the i.i.d.-step
    lender (dashed) with their intervals; the region where RR-renew costs more than Marking shaded in Marking's colour
    (SHADE_ALPHA; its edges and crossing computed in log-log coordinates, as the lines are drawn), so that it reads as
    no bound. The three series are labeled along their lines in their colour (B_LABELS: "adaptive" above the limit,
    "private" above RR-renew, "public" under Marking; rotated to the line as drawn, centered where the label keeps
    farthest from every marker and every other line: place_along_line).

Checks (StyleError on a failure; the inputs agree with one another): RR-renew's ratio under the adaptive lender equals
fig5.json's limit at every m (as Supplement Fig. fig:loss draws them); the limit, LB_A, LB_C and 2 h_m + 1 of the
extracts (E10's driver) equal o1_lb.json's (the theory check) at every common m to REL_TOL; 2 h_m + 1 < rho at every m
drawn; rho is 16 in all three files; and the m = 64 points drawn are the values the paper prints (ev.l.rr.m64,
ev.l.lba.m64 and ev.l.mark.m64: fig6.json data.rr_renew.ratio[5], data.LB_A.value[4], data.marking.ratio[5];
M64_VALUES), recorded with their keys in labels.values. As drawn: every 95% interval of (b) lies within its marker
(check_intervals: the caption says they are smaller than the marks); every rotated label of (b) clears every marker by
LABEL_CLEAR_PT and every other line by LINE_CLEAR_PT (check_rotated_clear); the markers of (a) clear one another
(check_marks_clear).

RUN_INPUTS is empty: every input is versioned, so figs/rebuild.py runs fig8loss as an ordinary entry. A missing input
stops the script with exit code 2 and the file named. Built from a stand-in input tree (SUBLET_FIGS_IN_ROOT other
than the repository: meta.reduced), the figure is never written into paper/ or code/sim/out/figs/ (guard_reduced).
Run from code/sim: python -m figs.fig8_loss [--from-extract [JSON]].
"""
from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from matplotlib.lines import Line2D

from figs import style
from figs.common import (MissingKey, cli, finite, m_axis, need, panel_title, ratio_log2_axis, right_theory_lines)
from figs.inputs import Inputs, in_root
from figs.supp.ms7_a_lib import MissingInput, read_json

NAME = "fig8loss"
FIG5 = "code/sim/out/figs/fig5.json"
FIG6 = "code/sim/out/figs/fig6.json"
O1LB = "code/theory_checks/c3/o1/out/o1_lb.json"
INPUTS = (FIG5, FIG6, O1LB)
RUN_INPUTS: tuple[str, ...] = ()            # versioned inputs only: an ordinary rebuild entry

KEYS = ("rr_renew_ad", "rr_renew", "marking")
ENVS = {"rr_renew": ("information", "private"), "marking": ("information", "public")}
RHO = 16                                    # (b): rho of the single-LLM family in the main text
M_THEORY = (2, 3, 4, 8, 16, 64)             # (b): the m of o1_lb.json's table A drawn
M_TICKS = (2, 4, 8, 16, 32, 64)             # (b): the m of the measured series
RHO_XLIM = (1.0, 19.0)                      # (a): rho from 1 past the trace brackets at 16 (no data beyond)
RHO_TICKS = (1, 2, 4, 8, 16)                # (a): 1.5 is left out (it would sit 8 pt from 2 at this width)
REL_TOL = 1e-9                              # the extracts' bounds against o1_lb.json's
AXES_RATIOS = (0.40, 0.60)                  # axes widths of (a) and (b): (b), the denser, with its label column
B_GAP_IN = 0.22                             # (b)'s left reserve: its letter, clear of (a)'s right end (y shared)
Y_FLOOR = 2.0 ** -0.18                      # the shared y axis starts here (0.88): the marks at a ratio of 1 clear
#                                             the x spine by about 2.5 pt (ratio_log2_axis's 0.92 left about 1 pt)
A_MARKER_PT = 3.0                           # (a): the tight family at the largest T (filled, on top)
T60_RING_PT = 3.6                           # (a): the tight family at T = 60 (open, behind: a ring where they meet)
SMALL_RHO_PT = 2.2                          # (a): the rho < 2 instance (open diamonds)
SMALL_RHO_DRAWN_MAX = 1.75                  # (a): its points drawn up to this rho (1.9's sits 1.6 pt from rho = 2's)
CORE_GREY = "#A6A6A6"                       # (a): the random core, a background family (lighter than the brackets)
CORE_PT = 2.0
AD_MARKER_PT = style.MARKER_PT - 1.0        # (b): RR-renew under the adaptive lender, on the limit by construction
TRACE_GREY = "#595959"                      # (a): the trace instances' brackets, darker than the random core's dots
TRACE_LW = 0.7                              # (a): a bracket's line and caps (pt)
TRACE_CAP_PT = 1.4                          # (a): a bracket's cap width (pt)
TRACE_DODGE_PT = 2.1                        # (a): the instances of one rho this far apart (pt), centered on rho
MARK_CLEAR_PT = 0.3                         # (a): two markers of different foreground kinds keep this far apart
LOWER_GREY = "#4D4D4D"                      # (b): LB_A and LB_C dotted, above the policy lines (Fig. 7's LB_react is
LOWER_PT = 1.0                              # a dotted grey line too; darker here, so that the dots read on orange)
LOWER_DASHES = (1.0, 1.6)
SHADE_ALPHA = 0.10                          # (b): the wedge where public information costs less, in Marking's colour
LABEL_CLEAR_PT = 0.75                       # a direct label keeps this far from the edge of every marker
LINE_CLEAR_PT = 1.0                         # a rotated label of (b) keeps this far from every other line
UB_HEADROOM_OCT = 0.45                      # (b): the y axis reaches this far (octaves) above min(rho, 2m)'s flat 16,
#                                             room for its label above the line (shared: (a) gets the same headroom)
# (b): each series' label along its line: (key, text, m range of its center, side, gap from the line in pt)
B_LABELS = (("adaptive_T4", "adaptive", (14.0, 26.0), "above", 2.6),
            ("rr_renew", "private", (6.0, 14.0), "above", 3.0),
            ("marking", "public", (12.0, 40.0), "below", 3.0))
# the value registry's entries of the m = 64 points (paper/values/evaluation.json; Section VII cites them)
M64_VALUES = {"ev.l.rr.m64": (FIG6, "data.rr_renew.ratio[5]"), "ev.l.lba.m64": (FIG6, "data.LB_A.value[4]"),
              "ev.l.mark.m64": (FIG6, "data.marking.ratio[5]")}
# (a): each direct label at (anchor kind, index of its point; offset in pt; ha; va); placed after the limits are final
A_LABELS = {
    "tight_T3000": (("tight_T3000", 3), (-3.5, 2.5), "right", "bottom"),     # upper left of (8, 7.9), above the line
    "tight_T60": (("tight_T60", 3), (4.5, 0.0), "left", "center"),           # right of (8, 5.9), below the line
    "small_rho": (("small_rho", None), (0.0, 4.0), "center", "bottom"),      # above the diamonds, under max(2, rho)
    "random_core": (("random_core", None), (0.0, 2.5), "center", "bottom"),  # above the grey dots
    "trace": (("trace", None), (2.0, 3.0), "center", "bottom"),              # above the brackets at rho = 8, 16
}
A_BOUND_AT = 11.0                           # (a): max(2, rho)'s label ends above its line at this rho
FOREGROUND = ("tight_T3000", "tight_T60", "small_rho", "trace")    # (a): the kinds check_marks_clear keeps apart


# ---------------------------------------------------------------------------------------------------------------
# Build
def _close(a, b) -> bool:
    return a is not None and b is not None and abs(float(a) - float(b)) <= REL_TOL * max(1.0, abs(float(b)))


def _agree(what: str, ms_a, va, ms_b, vb, *, exact: bool = False) -> None:
    """StyleError unless the series (ms_a, va) and (ms_b, vb) agree at every common m (exactly, or to REL_TOL)."""
    a = {float(m): v for m, v in zip(ms_a, va)}
    b = {float(m): v for m, v in zip(ms_b, vb)}
    common = sorted(set(a) & set(b))
    if not common:
        raise style.StyleError(f"{NAME}: {what}: no common m")
    bad = [m for m in common if not (a[m] == b[m] if exact else _close(a[m], b[m]))]
    if bad:
        raise style.StyleError(f"{NAME}: {what} differ at m = {bad} (the inputs disagree; refresh the extracts)")


def _registry_value(payload: Mapping, key: str) -> float:
    """The value at a registry key of the form 'data.<field>.<field>[i]' in an extract payload."""
    head, idx = key[:-1].split("[")
    node: Any = payload
    for part in head.split("."):
        node = need(node, part, what=key)
    return float(node[int(idx)])


def _sha(inp: Inputs, name: str) -> str:
    return hashlib.sha256(inp.path(name).read_bytes()).hexdigest()


def theory_rows(o1: Mapping) -> dict:
    """o1_lb.json's table A at rho = RHO and the m of M_THEORY: per bound {m, value}; LB_A from m = 3 (at m = 2 it is
    1, with no k: Theorem 2(c) needs m >= 3)."""
    rows = {}
    for r in need(o1, "A", what=O1LB):
        if r.get("rho") == RHO and str(r.get("m")).isdigit() and int(r["m"]) in M_THEORY:
            rows[int(r["m"])] = r
    if sorted(rows) != list(M_THEORY):
        raise MissingKey(f"{O1LB}: table A lacks rho = {RHO} at m = {sorted(set(M_THEORY) - set(rows))}")
    out = {}
    for field in ("adaptive_T4", "LB_A", "LB_C", "UB_I1", "UB_I2"):
        ms = [m for m in M_THEORY if not (field == "LB_A" and m < 3)]
        out[field] = {"m": ms, "value": [float(rows[m][field]) for m in ms]}
    return out


def merged(theory: Mapping, extract: Mapping) -> dict:
    """A bound as drawn: o1_lb.json's values at its m and the extract's (E10's driver, equal at every common m: the
    checks in build) at the m that table A lacks (32), so that the line passes through the bound at every measured
    m (drawn straight between table A's 16 and 64, a concave bound runs up to 1.6 pt under its value at 32)."""
    pts = {float(m): float(v) for m, v in zip(extract["m"], extract["value"])}
    pts.update({float(m): float(v) for m, v in zip(theory["m"], theory["value"])})
    ms = sorted(pts)
    return {"m": ms, "value": [pts[m] for m in ms]}


def build(inp: Inputs) -> dict:
    f5 = read_json(inp, FIG5, RUN_INPUTS, NAME)
    f6 = read_json(inp, FIG6, RUN_INPUTS, NAME)
    o1 = read_json(inp, O1LB, RUN_INPUTS, NAME)
    for payload, name, fig in ((f5, FIG5, "fig5"), (f6, FIG6, "fig6")):
        if payload.get("figure") != fig:
            raise style.StyleError(f"{NAME}: {name} is the extract of {payload.get('figure')!r}, not {fig!r}")
    a5, c5, d6 = need(f5, "data", "a", what=FIG5), need(f5, "data", "c", what=FIG5), need(f6, "data", what=FIG6)
    if not (c5.get("rho") == d6.get("rho") == RHO):
        raise style.StyleError(f"{NAME}: rho is {c5.get('rho')} in {FIG5} and {d6.get('rho')} in {FIG6}, not {RHO}")
    th = theory_rows(o1)

    # checks: the inputs agree with one another
    rr_ad = need(c5, "rr_renew", what=FIG5)
    _agree("RR-renew under the adaptive lender and the limit (fig5.json)", rr_ad["m"], rr_ad["ratio"],
           c5["limit"]["m"], c5["limit"]["value"], exact=True)
    _agree("the limit (fig5.json, o1_lb.json)", c5["limit"]["m"], c5["limit"]["value"], th["adaptive_T4"]["m"],
           th["adaptive_T4"]["value"])
    _agree("LB_A (fig6.json, o1_lb.json)", d6["LB_A"]["m"], d6["LB_A"]["value"], th["LB_A"]["m"], th["LB_A"]["value"])
    _agree("LB_C (fig6.json, o1_lb.json)", d6["LB_C_max"]["m"], d6["LB_C_max"]["value"], th["LB_C"]["m"],
           th["LB_C"]["value"])
    _agree("2 h_m + 1 (fig6.json, o1_lb.json)", d6["O1D"]["m"], d6["O1D"]["value"], th["UB_I2"]["m"],
           th["UB_I2"]["value"])

    if max(d6["O1D"]["value"] + th["UB_I2"]["value"]) >= RHO:
        raise style.StyleError(f"{NAME}: 2 h_m + 1 reaches rho = {RHO} at an m drawn: min(rho, 2 h_m + 1) is no longer "
                               f"2 h_m + 1 there, as its label says")

    # (a)
    tb = need(a5, "trace_brackets", what=FIG5)
    a = {"tight_T3000": {k: a5["tight_T3000"][k] for k in ("rho", "ratio", "T")},
         "tight_T60": {k: a5["tight_T60"][k] for k in ("rho", "ratio", "T")},
         "small_rho": {k: a5["small_rho"][k] for k in ("rho", "ratio", "D")},
         "random_core": {"rho": a5["random_core"]["rho"], "ratio": a5["random_core"]["eager_over_omega"]},
         "trace": {"rho": tb["rho_instance"], "ratio": tb["point"], "lo": tb["lo"], "hi": tb["hi"], "c": tb["c"]},
         "bound": {"rho": a5["bound"]["rho"], "value": a5["bound"]["max2rho"]}}

    # (b)
    def series(d: Mapping, ci: bool) -> dict:
        out = {"m": d["m"], "ratio": d["ratio"]}
        if ci:
            out.update(ci_lo=d["ci_lo"], ci_hi=d["ci_hi"])
        return out

    b = {"rho": RHO, "rr_renew_ad": series(rr_ad, False), "rr_renew": series(d6["rr_renew"], True),
         "marking": series(d6["marking"], True), "theory": th,
         "lines": {"adaptive_T4": merged(th["adaptive_T4"], c5["limit"]), "UB_I1": th["UB_I1"],
                   "UB_I2": merged(th["UB_I2"], d6["O1D"]), "LB_A": merged(th["LB_A"], d6["LB_A"]),
                   "LB_C": merged(th["LB_C"], d6["LB_C_max"])}}

    # the m = 64 points drawn are the value registry's entries
    values = {}
    drawn = {"ev.l.rr.m64": b["rr_renew"], "ev.l.lba.m64": {"m": th["LB_A"]["m"], "ratio": th["LB_A"]["value"]},
             "ev.l.mark.m64": b["marking"]}
    for name, (file, key) in M64_VALUES.items():
        v = _registry_value(f6, key)
        at64 = dict(zip((float(m) for m in drawn[name]["m"]), drawn[name]["ratio"]))[64.0]
        if not _close(at64, v):
            raise style.StyleError(f"{NAME}: the point drawn at m = 64 for {name} is {at64}, the registry's {key} {v}")
        values[name] = {"file": file, "key": key, "value": v}
    values["ev.l.t3000"] = {"file": FIG5, "key": "data.a.tight_T3000.T", "value": a["tight_T3000"]["T"]}
    values["ev.l.t60"] = {"file": FIG5, "key": "data.a.tight_T60.T", "value": a["tight_T60"]["T"]}
    values["ev9.loss.rho"] = {"file": FIG6, "key": "data.rho", "value": d6["rho"]}

    t3k, t60 = (f"{a[k]['T']:g}" for k in ("tight_T3000", "tight_T60"))
    labels = {
        "a_title": r"$\mathrm{OPT}_{\mathrm{eager}}/\mathrm{OPT}(\sigma,\omega)$", "a_x": r"$\rho$",
        # \mathrm{\mathbb{E}}: an upright double-struck E (STIX), as the paper's \Exp prints it
        "b_title": r"$\mathrm{\mathbb{E}}[\mathrm{ALG}]/\mathrm{\mathbb{E}}[\mathrm{OPT}]$, " + f"$\\rho={RHO}$",
        "b_x": r"Sites $m$",
        "a_direct": {"tight_T3000": f"$T={t3k}$", "tight_T60": f"$T={t60}$", "small_rho": r"$\rho<2$",
                     "random_core": "random\ncore", "trace": "trace,\nbrackets"},
        "a_bound": r"$\max(2,\rho)$",
        "b_theory": {"UB_I1": r"$\min(\rho,2m)$", "adaptive_T4": "limit", "UB_I2": r"$2h_m+1$",
                     "LB_A": r"LB$_A$", "LB_C": r"LB$_C$"},
        "b_direct": {k: text for k, text, *_ in B_LABELS},
        "values": values,
        "caption": caption(t3k, t60),
    }
    meta = {"reduced": in_root() != style.REPO.resolve(), "inputs_sha256": {n: _sha(inp, n) for n in INPUTS}}
    return {"a": a, "b": b, "labels": labels, "meta": meta}


def caption(t3k: str, t60: str) -> str:
    """A caption draft (the manuscript's caption uses \\val names and \\ref; these are their values)."""
    return (r"Measured revocation loss against Section IV's bounds (dashed: upper, dotted: lower, grey solid: limit). "
            rf"(a) OPT_eager/OPT(sigma, omega) on Theorem 1(b)'s tight instance over {t3k} (filled) and {t60} slots "
            r"(open), an instance with rho < 2 (diamonds), random core instances (dots) and one-day trace instances "
            rf"(their bound brackets). (b) E[ALG]/E[OPT] at rho = {RHO} on the single-LLM family: RR-renew under Theorem 2(a)'s "
            r"adaptive lender (hexagons, on the limit) and, under the oblivious lower-bound lenders, RR-renew with "
            r"private (solid) and Marking with public reclaim information (dashed); orange shading: where public "
            r"information costs less. 95% intervals are smaller than the marks.")


# ---------------------------------------------------------------------------------------------------------------
# Draw
def a_marks() -> dict:
    """Line2D keywords of (a)'s marker kinds: the tight family black (the bound's instances; at the largest T filled,
    A_MARKER_PT, on top; at T = 60 open, T60_RING_PT, behind, so that where the two nearly coincide the open one shows
    as a ring around the filled one), the rho < 2 instance black open diamonds, the trace instances' brackets dark
    grey (a vertical line with caps; trace_brackets draws them) and the random core light grey dots behind everything
    (no line)."""
    black = dict(linestyle="none", markeredgewidth=style.MARKER_EDGE_PT, markeredgecolor="black")
    return {"tight_T3000": dict(black, marker="o", markerfacecolor="black", markersize=A_MARKER_PT,
                                zorder=style.Z_DATA + 0.2),
            "tight_T60": dict(black, marker="o", markerfacecolor="white", markersize=T60_RING_PT,
                              zorder=style.Z_DATA + 0.1),
            "small_rho": dict(black, marker="D", markerfacecolor="white", markersize=SMALL_RHO_PT,
                              zorder=style.Z_DATA),
            "random_core": dict(linestyle="none", marker="o", markersize=CORE_PT, markeredgewidth=0, color=CORE_GREY,
                                zorder=style.Z_DATA - 0.2),
            "trace": dict(linestyle="-", color=TRACE_GREY, linewidth=TRACE_LW, solid_capstyle="butt", marker="_",
                          markersize=TRACE_CAP_PT, markeredgewidth=TRACE_LW, markeredgecolor=TRACE_GREY,
                          zorder=style.Z_DATA - 0.1)}


def drawn_points(a: Mapping, kind: str) -> tuple[np.ndarray, np.ndarray]:
    """The (rho, ratio) of a kind of (a) as drawn: the rho < 2 instance up to SMALL_RHO_DRAWN_MAX, every other kind
    in full."""
    xs, ys = finite(a[kind]["rho"]), finite(a[kind]["ratio"])
    if kind == "small_rho":
        sel = xs <= SMALL_RHO_DRAWN_MAX
        xs, ys = xs[sel], ys[sel]
    return xs, ys


def check_within_marks(ax, what: str, x, y, lo, hi, radius_pt: float) -> None:
    """StyleError unless every interval [lo, hi] around y reaches at most radius_pt (pt) from y as drawn: the caption
    says the 95% intervals and bound brackets are smaller than the marks, so none is drawn as a bar."""
    to_pt = 72.0 / ax.figure.dpi
    x, y, lo, hi = (np.asarray(v, dtype=float) for v in (x, y, lo, hi))
    ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(lo) & np.isfinite(hi)
    if not ok.any():
        return
    py = ax.transData.transform(np.column_stack([x[ok], y[ok]]))[:, 1] * to_pt
    plo = ax.transData.transform(np.column_stack([x[ok], lo[ok]]))[:, 1] * to_pt
    phi = ax.transData.transform(np.column_stack([x[ok], hi[ok]]))[:, 1] * to_pt
    reach = float(np.max(np.maximum(py - plo, phi - py)))
    if reach > radius_pt + 1e-6:
        raise style.StyleError(f"{NAME}: {what}: an interval reaches {reach:.2f} pt from its point, beyond the "
                               f"marker's {radius_pt:.2f} pt; the caption's 'smaller than the marks' no longer holds")


def draw_a(ax, a: Mapping, lab: Mapping) -> None:
    mk = a_marks()
    style.log2_axis(ax, "x", ticks=list(RHO_TICKS))
    ax.set_xlim(*RHO_XLIM)
    for k in ("random_core", "trace", "small_rho", "tight_T60", "tight_T3000"):
        if k == "trace":
            trace_brackets(ax, a["trace"], mk[k])
            continue
        x, y = drawn_points(a, k)
        (ln,) = ax.plot(x, y, label="_nolegend_", **mk[k])
        ln._sublet_marks = k
    b = a["bound"]
    style.theory_line(ax, b["rho"], b["value"], "upper", lab["a_bound"], label_xy=(A_BOUND_AT, A_BOUND_AT), dx=0.0,
                      dy=2.0)
    ax.set_xlim(*RHO_XLIM)
    ax.set_xlabel(lab["a_x"])


def dodged_rho(ax, tr: Mapping) -> np.ndarray:
    """The x of each trace instance's bracket: its rho, moved sideways by TRACE_DODGE_PT per instance about it (the
    instances of one rho, in the order of c, centered on rho; log2 axis, so the shift is a factor)."""
    rho = finite(tr["rho"])
    c = np.asarray(tr["c"], dtype=float)
    lo_x, hi_x = ax.get_xlim()
    pt_per_oct = style.axes_rect_in(ax)[2] * 72.0 / math.log2(hi_x / lo_x)
    out = rho.copy()
    for r in np.unique(np.round(rho, 9)):
        sel = np.isclose(rho, r, rtol=1e-9)
        k = np.argsort(np.argsort(c[sel])) - 0.5 * (sel.sum() - 1)
        out[sel] = rho[sel] * 2.0 ** (k * TRACE_DODGE_PT / pt_per_oct)
    return out


def trace_brackets(ax, tr: Mapping, kw: Mapping) -> list:
    """(a)'s one-day trace instances as their bound brackets: per instance a thin vertical line from lo to hi with a
    cap at each end, at dodged_rho (a bracket of zero height shows as one cap)."""
    out = []
    for x, lo, hi in zip(dodged_rho(ax, tr), finite(tr["lo"]), finite(tr["hi"])):
        (ln,) = ax.plot([x, x], [lo, hi], label="_nolegend_", **kw)
        ln._sublet_marks = "trace"
        out.append(ln)
    return out


def _anchor(a: Mapping, kind: str, idx) -> tuple[float, float]:
    """The data point a label of (a) is anchored to: point `idx` of `kind`, or (idx None) the geometric center in x
    and the top in y of the kind's points as drawn (the rho < 2 diamonds, the random core) or of its points at
    rho >= 8 (the trace instances, labeled over their brackets at rho = 8 and 16)."""
    xs, ys = drawn_points(a, kind)
    if idx is not None:
        return float(xs[idx]), float(ys[idx])
    if kind == "trace":
        sel = xs >= 8.0
        xs, ys = xs[sel], finite(a[kind]["hi"])[sel]
    return float(math.exp(0.5 * (math.log(xs.min()) + math.log(xs.max())))), float(ys.max())


def a_labels(ax, a: Mapping, lab: Mapping) -> list:
    out = []
    for k, ((kind, idx), (dx, dy), ha, va) in A_LABELS.items():
        color = {"random_core": style.THEORY_LABEL_GREY, "trace": TRACE_GREY}.get(k, "black")
        t = ax.annotate(lab["a_direct"][k], xy=_anchor(a, kind, idx), xytext=(dx, dy), textcoords="offset points",
                        ha=ha, va=va, fontsize=style.TICK_PT, zorder=style.Z_THEORY_LABEL, color=color)
        t._sublet_role = "direct_label"
        out.append(t)
    return out


_RADIUS = {"D": 0.5 * math.sqrt(2.0)}       # a marker's half extent over its size (Matplotlib's 'D' is a rotated
#                                             unit square: its corners reach size / sqrt 2); 0.5 for the others


def marker_points_pt(ax) -> list[tuple[float, float, float, str, int]]:
    """(x, y, radius, kind, index) in display pt of every marker drawn in `ax` (lines with markers; kind: the
    line's _sublet_marks, its policy or role)."""
    to_pt = 72.0 / ax.figure.dpi
    out = []
    for ln in ax.lines:
        if ln.get_marker() in (None, "None", "none", "") or not ln.get_visible():
            continue
        rad = _RADIUS.get(ln.get_marker(), 0.5) * ln.get_markersize() + 0.5 * ln.get_markeredgewidth()
        kind = (getattr(ln, "_sublet_marks", None) or getattr(ln, "_sublet_policy", None)
                or getattr(ln, "_sublet_role", "") or "a line")
        xy = np.asarray(ln.get_xydata(), dtype=float)
        xy = xy[np.isfinite(xy).all(axis=1)]
        for i, (px, py) in enumerate(ax.transData.transform(xy) * to_pt):
            out.append((float(px), float(py), rad, kind, i))
    return out


def marker_boxes_pt(ax) -> list[tuple[float, float, float]]:
    """(x, y, radius) in display pt of every marker drawn in `ax`."""
    return [(px, py, rad) for px, py, rad, _, _ in marker_points_pt(ax)]


def check_labels_clear(ax, texts: Sequence) -> None:
    """StyleError if a direct label's box comes within LABEL_CLEAR_PT of a marker's edge."""
    r = ax.figure.canvas.get_renderer()
    to_pt = 72.0 / ax.figure.dpi
    marks = marker_boxes_pt(ax)
    bad = []
    for t in texts:
        bb = t.get_window_extent(r)
        x0, y0, x1, y1 = (v * to_pt for v in (bb.x0, bb.y0, bb.x1, bb.y1))
        for px, py, rad in marks:
            dx = max(x0 - px, 0.0, px - x1)
            dy = max(y0 - py, 0.0, py - y1)
            if math.hypot(dx, dy) < rad + LABEL_CLEAR_PT:
                bad.append(f"{t.get_text()!r} at ({px:.1f}, {py:.1f}) pt")
                break
    if bad:
        raise style.StyleError(f"{NAME}: direct labels cover markers: {bad}")


def check_marks_clear(ax) -> None:
    """StyleError if two markers of (a) of the FOREGROUND kinds come within MARK_CLEAR_PT of each other (edge to
    edge, as circles of their half extent). Allowed by design: a filled and an open circle of the tight family at the
    same rho (a ring), and the two caps of one trace bracket; the caps of two brackets, flat, are checked as boxes.
    The random core is a background family (light grey, behind) and is not checked."""
    pts = [p for p in marker_points_pt(ax) if p[3] in FOREGROUND]
    bad = []
    for i, (x1, y1, r1, k1, j1) in enumerate(pts):
        for x2, y2, r2, k2, j2 in pts[i + 1:]:
            if {k1, k2} == {"tight_T3000", "tight_T60"} and j1 == j2:
                continue
            if k1 == k2 == "trace":
                # one bracket's two caps are one mark; two brackets' caps (flat, TRACE_CAP_PT wide and TRACE_LW high)
                # touch only where they overlap within MARK_CLEAR_PT in both x and y
                if abs(x1 - x2) > 1e-6 and abs(x1 - x2) < TRACE_CAP_PT + MARK_CLEAR_PT \
                        and abs(y1 - y2) < TRACE_LW + MARK_CLEAR_PT:
                    bad.append(f"trace caps [{j1}] and [{j2}] at ({x1:.1f}, {y1:.1f}) pt")
                continue
            gap = math.hypot(x1 - x2, y1 - y2) - r1 - r2
            if gap < MARK_CLEAR_PT:
                bad.append(f"{k1}[{j1}] and {k2}[{j2}] ({gap:.2f} pt)")
    if bad:
        raise style.StyleError(f"{NAME}: markers of (a) touch: {bad}")


def _loglog_dense(ms, vs, n: int = 64) -> tuple[np.ndarray, np.ndarray]:
    """A polyline (ms, vs) resampled at n points per segment in log-log coordinates, as a log-log axes draws it."""
    lm, lv = np.log(np.asarray(ms, dtype=float)), np.log(np.asarray(vs, dtype=float))
    xs = np.concatenate([np.linspace(lm[i], lm[i + 1], n, endpoint=False) for i in range(len(lm) - 1)] + [lm[-1:]])
    return xs, np.interp(xs, lm, lv)


def shade_public(ax, b: Mapping) -> None:
    """Shade where RR-renew (private) costs more than Marking (public), between their lines as drawn (log-log), from
    their crossing on, in Marking's colour at SHADE_ALPHA (no grey: the bounds are grey)."""
    pv, pb = b["rr_renew"], b["marking"]
    if [float(m) for m in pv["m"]] != [float(m) for m in pb["m"]]:
        raise style.StyleError(f"{NAME}: RR-renew and Marking are not at the same m")
    xs, up = _loglog_dense(pv["m"], pv["ratio"])
    _, lo = _loglog_dense(pb["m"], pb["ratio"])
    ax.fill_between(np.exp(xs), np.exp(lo), np.exp(up), where=up >= lo, interpolate=True,
                    color=style.POLICIES["marking"].color, alpha=SHADE_ALPHA, linewidth=0, zorder=0.6,
                    label="_nolegend_")


def lower_line(ax, x, y) -> Line2D:
    """A lower bound as a dotted line (LOWER_GREY, LOWER_PT, LOWER_DASHES) above the policy lines, so that a policy
    that sits on its bound shows the dots on its line."""
    (ln,) = ax.plot(x, y, color=LOWER_GREY, linewidth=LOWER_PT, linestyle=(0.0, LOWER_DASHES), dash_capstyle="butt",
                    zorder=style.Z_DATA + 0.25, label="_nolegend_")
    ln._sublet_role = "theory:lower"
    return ln


def draw_b(ax, b: Mapping, lab: Mapping) -> list:
    th = b["lines"]
    shade_public(ax, b)
    for k in ("rr_renew", "marking"):
        s = b[k]
        x, y, lo, hi = (finite(s[f]) for f in ("m", "ratio", "ci_lo", "ci_hi"))
        style.plot_policy(ax, k, x, y, env=ENVS[k])
        ok = np.isfinite(lo) & np.isfinite(hi) & (hi > lo)
        style.errorbars(ax, k, x[ok], y[ok], lo[ok], hi[ok])
    s = b["rr_renew_ad"]
    style.scatter_policy(ax, "rr_renew_ad", s["m"], s["ratio"], markersize=AD_MARKER_PT, zorder=style.Z_DATA + 0.3)
    measured = {float(m) for m in b["rr_renew"]["m"]}
    for f in ("LB_A", "LB_C"):                  # at the measured m only, as the policy lines are drawn
        ms, vs = zip(*[(m, v) for m, v in zip(th[f]["m"], th[f]["value"]) if float(m) in measured])
        lower_line(ax, ms, vs)
    for k in ("rr_renew", "marking"):           # the markers again above the dotted bounds (each open one masks them)
        mk = style.scatter_policy(ax, k, b[k]["m"], b[k]["ratio"], zorder=style.Z_DATA + 0.27)
        mk._sublet_role = "markers_over_bounds"
    # min(rho, 2m): labeled above its flat 16, right-aligned at m = 64
    ub1 = th["UB_I1"]
    style.theory_line(ax, ub1["m"], ub1["value"], "upper", lab["b_theory"]["UB_I1"], where="inside", dy=1.2)
    # the label column: the limit, 2 h_m + 1 and the two lower bounds (their dotted lines drawn above; invisible
    # lines here carry the labels)
    specs = [dict(x=th["adaptive_T4"]["m"], y=th["adaptive_T4"]["value"], kind="limit",
                  label=lab["b_theory"]["adaptive_T4"]),
             dict(x=th["UB_I2"]["m"], y=th["UB_I2"]["value"], kind="upper", label=lab["b_theory"]["UB_I2"]),
             dict(x=th["LB_A"]["m"], y=th["LB_A"]["value"], kind="lower", label=lab["b_theory"]["LB_A"],
                  linestyle="none"),
             dict(x=th["LB_C"]["m"], y=th["LB_C"]["value"], kind="lower", label=lab["b_theory"]["LB_C"],
                  linestyle="none")]
    m_axis(ax, list(M_TICKS), [sp["label"] for sp in specs])        # with the x label, centered under the spine
    ax.xaxis.label.set_text(lab["b_x"])
    return specs


def _place_along(ax, txt, lm, lv, m0: float, side: str, gap_pt: float) -> None:
    """Put the label `txt` centered at m0 along the line (log m, log value) = (lm, lv), gap_pt above or below it
    (side) and rotated to its chord over the octave around m0, as drawn."""
    pts = [(m, math.exp(float(np.interp(math.log(m), lm, lv)))) for m in (m0 / 2 ** 0.5, m0 * 2 ** 0.5)]
    (x0, y0), (x1, y1) = ax.transData.transform(pts)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    off = gap_pt if side == "above" else -gap_pt
    txt.xy = (m0, math.exp(float(np.interp(math.log(m0), lm, lv))))
    txt.set_position((-off * math.sin(math.radians(ang)), off * math.cos(math.radians(ang))))
    txt.set_rotation(ang)
    txt.set_verticalalignment("bottom" if side == "above" else "top")


def place_along_line(ax, b: Mapping, key: str, text: str, m_range: tuple[float, float], side: str, gap_pt: float):
    """The label of series `key` of (b) along its line as drawn (log-log), gap_pt above or below it, rotated to its
    slope, in its colour (the limit's, for the hexagons on it): centered at the m of m_range (on a grid of 1/16
    octave) where it keeps farthest from every marker (beyond LABEL_CLEAR_PT) and every other line (beyond
    LINE_CLEAR_PT; rotated_clearance)."""
    s = b["lines"]["adaptive_T4"] if key == "adaptive_T4" else {"m": b[key]["m"], "value": b[key]["ratio"]}
    color_key = "rr_renew_ad" if key == "adaptive_T4" else key
    txt = ax.annotate(text, xy=(s["m"][0], s["value"][0]), xytext=(0.0, 0.0), textcoords="offset points",
                      ha="center", va="bottom", fontsize=style.TICK_PT, zorder=style.Z_THEORY_LABEL,
                      color=style.readable_on_white(style.POLICIES[color_key].color), rotation_mode="anchor")
    txt._sublet_role = f"direct_label:{key}"
    txt._sublet_own = key
    lm, lv = np.log(np.asarray(s["m"], dtype=float)), np.log(np.asarray(s["value"], dtype=float))
    lo, hi = (math.log2(v) for v in m_range)
    best = None
    for k in range(int(round(16 * (hi - lo))) + 1):
        m0 = 2.0 ** (lo + k / 16.0)
        _place_along(ax, txt, lm, lv, m0, side, gap_pt)
        c = rotated_clearance(ax, txt)[0]
        if best is None or c > best[0] + 1e-9:
            best = (c, m0)
    _place_along(ax, txt, lm, lv, best[1], side, gap_pt)
    return txt


def _own_line(ln, own: str) -> bool:
    """Whether the line `ln` is the one the label of series `own` sits on (the limit for the hexagons)."""
    if own == "adaptive_T4":
        return getattr(ln, "_sublet_role", "") == "theory:limit"
    return getattr(ln, "_sublet_policy", None) == own


def rotated_clearance(ax, txt) -> tuple[float, str]:
    """The least margin (pt) of the rotated label `txt` (its unrotated box about its anchor, in its own frame) over
    its required clearance from a marker's edge (LABEL_CLEAR_PT) or a line of the panel other than its own
    (LINE_CLEAR_PT), and what that is; negative where a clearance is not kept."""
    r = ax.figure.canvas.get_renderer()
    to_pt = 72.0 / ax.figure.dpi
    own = getattr(txt, "_sublet_own", "")
    rot = txt.get_rotation()
    txt.set_rotation(0.0)
    bb = txt.get_window_extent(r)
    txt.set_rotation(rot)
    anchor = np.asarray(ax.transData.transform(txt.xy)) * to_pt + np.asarray(txt.get_position(), dtype=float)
    w, h = bb.width * to_pt, bb.height * to_pt               # the box [-w/2, w/2] x [y0, y0 + h] about the anchor
    y0 = {"bottom": 0.0, "top": -h, "center": -0.5 * h}[txt.get_verticalalignment()]
    cs, sn = math.cos(-math.radians(rot)), math.sin(-math.radians(rot))

    def dist(p):
        d = np.asarray(p, dtype=float) - anchor
        q = np.column_stack([cs * d[:, 0] - sn * d[:, 1], sn * d[:, 0] + cs * d[:, 1]])
        dx = np.maximum.reduce([-w / 2 - q[:, 0], np.zeros(len(q)), q[:, 0] - w / 2])
        dy = np.maximum.reduce([y0 - q[:, 1], np.zeros(len(q)), q[:, 1] - y0 - h])
        return np.hypot(dx, dy)

    out = (math.inf, "nothing")
    marks = marker_boxes_pt(ax)
    if marks:
        c = dist([(px, py) for px, py, _ in marks]) - np.array([rad for _, _, rad in marks]) - LABEL_CLEAR_PT
        out = min(out, (float(c.min()), f"a marker at {marks[int(np.argmin(c))][:2]} pt"))
    for ln in ax.lines:
        if (not ln.get_visible() or ln.get_linestyle() in ("None", "none", "") or len(ln.get_xdata()) < 2
                or _own_line(ln, own)):
            continue
        xs, lv = _loglog_dense(ln.get_xdata(), ln.get_ydata())
        c = dist(np.asarray(ax.transData.transform(np.column_stack([np.exp(xs), np.exp(lv)]))) * to_pt)
        c = float(c.min()) - 0.5 * ln.get_linewidth() - LINE_CLEAR_PT
        out = min(out, (c, getattr(ln, "_sublet_role", None) or getattr(ln, "_sublet_policy", "a line")))
    return out


def check_rotated_clear(ax, txt) -> None:
    """StyleError if the rotated label `txt` comes within LABEL_CLEAR_PT of a marker's edge or within LINE_CLEAR_PT of
    another line."""
    c, what = rotated_clearance(ax, txt)
    if c < 0.0:
        raise style.StyleError(f"{NAME}: the label {txt.get_text()!r} is {-c:.2f} pt too close to {what}")


def check_intervals(ax_a, ax_b, a: Mapping, b: Mapping) -> None:
    """The caption's claim: every 95% interval of (b) is smaller than its marker ((a)'s trace brackets are drawn)."""
    for k in ("rr_renew", "marking"):
        s = b[k]
        p = style.POLICIES[k]
        check_within_marks(ax_b, k, finite(s["m"]), finite(s["ratio"]), finite(s["ci_lo"]), finite(s["ci_hi"]),
                           0.5 * (p.markersize + style.MARKER_EDGE_PT))


def draw(data: Mapping) -> Any:
    lab = data["labels"]
    fig = style.new_figure(NAME)
    left_a = style.ytick_reserve(fig, ["16"])
    ax_a, ax_b = style.panel_row(fig, AXES_RATIOS, sharey=[False, True], left=[left_a, B_GAP_IN])
    a, b = data["a"], data["b"]
    lo = min(float(np.nanmin(finite(a[k]["ratio"]))) for k in ("random_core", "trace", "tight_T60"))
    # shared by (b), set first (the labels' slopes read the final scales); its top clears min(rho, 2m)'s 16 by
    # UB_HEADROOM_OCT and ratio_log2_axis's margin, which max(2, rho) reaches at rho = RHO_XLIM[1]; its floor at Y_FLOOR
    hi = max(b["theory"]["UB_I1"]["value"]) * 2 ** UB_HEADROOM_OCT
    ratio_log2_axis(ax_a, min(lo, 1.0), hi)
    ax_a.set_ylim(Y_FLOOR, ax_a.get_ylim()[1])
    draw_a(ax_a, a, lab)
    specs = draw_b(ax_b, b, lab)
    right_theory_lines(ax_b, specs, measured=True, clear_ends=True)
    for ax in (ax_a, ax_b):
        style.ygrid(ax)
    b_texts = [place_along_line(ax_b, b, key, lab["b_direct"][key], rng, side, gap)
               for key, _, rng, side, gap in B_LABELS]          # after the label column is final: slopes as drawn
    texts = a_labels(ax_a, a, lab)
    check_labels_clear(ax_a, texts + [t for t in ax_a.texts if getattr(t, "_sublet_role", "").startswith("theory")])
    check_marks_clear(ax_a)
    check_labels_clear(ax_b, [t for t in ax_b.texts if getattr(t, "_sublet_role", "").startswith("theory_label")])
    for t in b_texts:
        check_rotated_clear(ax_b, t)
    check_intervals(ax_a, ax_b, a, b)
    letters = style.panel_letters([ax_a, ax_b])
    for letter, ax, key in zip(letters, (ax_a, ax_b), ("a_title", "b_title")):
        panel_title(ax, letter, lab[key], fontsize=style.LABEL_PT)
    return fig


# ---------------------------------------------------------------------------------------------------------------
# Command line
def _inside(p: Path, top: Path) -> bool:
    p, top = p.resolve(), top.resolve()
    return p == top or top in p.parents


def guard_reduced(data: Mapping) -> None:
    """SystemExit (nothing written) if `data` was built from a stand-in input tree (meta.reduced) and an output folder
    is paper/ or code/sim/out/figs/ (set SUBLET_FIGS_PDF_DIR and SUBLET_FIGS_OUT_DIR to scratch folders)."""
    if not (data.get("meta") or {}).get("reduced"):
        return
    versioned = (style.REPO / "paper", Path(style.DEFAULT_OUT_DIR))
    bad = [f"{k} folder {p}" for k, p in zip(("PDF", "extract"), style.output_dirs())
           if any(_inside(Path(p), v) for v in versioned)]
    if bad:
        raise SystemExit(f"[{NAME}] the inputs are from a stand-in tree (meta.reduced): nothing is written into "
                         f"{', '.join(bad)}; set {style.ENV_PDF_DIR} and {style.ENV_OUT_DIR} to scratch folders")


def main(argv: Sequence[str] | None = None) -> dict:
    def build_checked(inp: Inputs) -> dict:
        data = build(inp)
        guard_reduced(data)
        return data

    def draw_checked(data: Mapping) -> Any:
        guard_reduced(data)
        return draw(data)

    try:
        return cli(NAME, build_checked, draw_checked, argv, doc=__doc__)
    except MissingInput as err:
        print(err.code, file=sys.stderr)
        raise SystemExit(2) from None


if __name__ == "__main__":
    main(sys.argv[1:])
