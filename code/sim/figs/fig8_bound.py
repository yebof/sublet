"""Fig. 5 (figure name fig8bound): each run's final cost against Theorem 11's bound, the all-fallback bill plus Sublet's
allowance B(T), for Sublet, the guard around greedy renting, the four naive spend caps at B(t) and the two inner
policies without a guard.

Claims: none of its own. Every number is read from the registered analysis of the MS8 budget-cap runs (X6,
code/sim/out/e7b/analysis.json, e7b_analysis.py; its sha256 in design/ms8/registration.md): each run's final excess
final_rel = (ALG(T) - C_FB(T) - B(T)) / C_FB(T), as the analysis computes it, and counts of runs. No interval, no
p-value.

Scope (SCOPE; reading R1's, readings.R1 of the analysis): the runs of part week under the eleven lenders of W0+ (every
lender but the trace lender L-tr and the honoring lender L-hon; 11 lenders x 16 weeks) and every run of part sens at
the point fee16 (rho = 16; 14 runs), 190 runs per policy. build() checks the scope against the analysis and stops
(StyleError) where it differs: every policy has readings.R1.by_tag.CR-cap-B.runs_in_scope runs; for each cap at B(t)
the runs with final_rel > 0 are its above_with_runtime; the four caps' runs above sum to readings.R1.n_runs; and no run
of Sublet or of the guard around greedy renting ends above the bound (their largest final_rel at most 0).

Figure (W1 x 1.85 in), one strip per policy, in three groups (ROWS): guarded (Sublet, greedy renting with the guard),
naive caps at B(t) (critical-ratio renting with the cap B(t), with the slot-count and with the latched cap, indented
as variants of that cap, and greedy renting with the cap B(t)), and no guard (critical-ratio renting and greedy
renting). Each group opens with its name in italic grey on a line of its own, followed by a thin rule to the right
edge; the rows carry the policy's name (Sublet's in bold), with no marker column (every run is a dot, so a marker
beside the name would encode nothing). Every run is a small dot (DOT_PT), jittered in its row by a seeded
uniform offset (JITTER_SEED, +-JITTER of the row pitch), in three colors for three meanings: Sublet's runs in its
registry blue (SUBLET_ALPHA), every other policy's runs at or below the bound in neutral grey (OTHER_COLOR,
OTHER_ALPHA), and every run above the bound in vermilion (ABOVE_COLOR); a thin black bar marks each row's median. The
bound is a grey theory line ("exact", BOUND_PT) at 0, labeled "All-fallback + B(T)" above the axes (Fig. 3's term)
and drawn under the runs. A row's runs at the bound (-AT_TOL < final_rel <= 0, within 0.1% of the bill below it: the
allowance spent) are marked by one short vertical tick touching the line from the left (AT_PT; Sublet's blue in its
row, INK_COLOR in the others), so that the guarded policies' runs that end at the bound show. The region right of the
bound is shaded in vermilion at alpha 0.07 over the axes' full height, with faint grid lines at the decades over it
(X_GRID), and named "above the bound" on the guarded rows, where no run ends right of 0. At the right, one count
column: the runs above the bound (header "above"; vermilion where not 0). The x axis' bottom spine is broken just left
of 0 (a gap with two slanted strokes), where the scale changes; its labeled tick at 0.01 marks where it turns
logarithmic, and minor ticks mark the logarithmic part.

The x scale (`bound_scale`): linear to the left of the bound (-0.6 to 0, X_NEG_UNITS of the axis' units, where the rows
differ only by family) and, to the right, linear up to LIN_THRESH and logarithmic beyond (X_LIN_UNITS, then one unit per
decade, to X_LIM's 20, so that greedy renting's largest run, 12.9, keeps a margin); the linear part from 0 to 0.01 holds
most of the greedy cap's runs above the bound and all of the slot-count cap's. The ticks are -0.5, 0, 0.01, 0.1, 1 and
10 (-0.25 would collide with -0.5). The group names head their groups in place of a label column of their own, and the
policies' names are shortened within their group. Only Sublet's runs keep their color (policy colors would make
critical-ratio renting without a guard look like Sublet), and its name is bold. The count column gives the runs above
under the header "above" (the 190 runs per policy are in the caption); the runs at the bound are the ticks at the line,
their counts in the extract (rows[*].at).

Inputs (RUN_INPUTS; figs.inputs, so SUBLET_FIGS_IN_ROOT redirects them): code/sim/out/e7b/analysis.json, an MS8 run
output (figs/rebuild.py's MS9 block). A missing input stops the script with exit code 2 and the file named; data from a
reduced (smoke) run is never written into paper/ or code/sim/out/figs/ (ms7_e7r_lib.guard_reduced). The extract
code/sim/out/figs/fig8bound.json carries every plotted number, the scope, the readings it was checked against and a
caption draft (labels.caption). Run from code/sim: python -m figs.fig8_bound [--from-extract [JSON]] (figs.common.cli).
"""
from __future__ import annotations

import json
import statistics
import sys
from typing import Any, Mapping, Sequence

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, NullFormatter
from matplotlib.transforms import Affine2D, blended_transform_factory

from figs import style
from figs.common import MissingKey, align_baselines, cli, need, text_width_in
from figs.inputs import Inputs
from figs.supp import ms5b_e7_lib as L
from figs.supp import ms7_e7r_lib as E

NAME = "fig8bound"
E7B = "code/sim/out/e7b"
ANALYSIS = f"{E7B}/analysis.json"
RUN_INPUTS = (ANALYSIS,)
INPUTS = RUN_INPUTS
KEYS = style.FIGURE_POLICIES[NAME]
KEY_OF_TAG: dict[str, str] = {**L.KEY_OF_TAG, **style.MS8_KEY_OF_TAG}      # sf_cap's map

# rows, top to bottom: (group, its header in the figure, ((tag, name in the figure, indented), ...)); the header in
# plain italic (a mathtext B(t) has a box 3 pt deeper, which would reach the next row's name)
ROWS = (("guarded", "guarded", (("Sublet", "Sublet", False), ("BL1-GP", "Greedy + guard", False))),
        ("caps", "naive caps at B(t)", (("CR-cap-B", "Critical-ratio", False), ("CR-cap-B-slot", "slot count", True),
                                         ("CR-cap-B-latch", "latched", True), ("GR-cap-B", "Greedy", False))),
        ("none", "no guard", (("A9", "Critical-ratio", False), ("BL1", "Greedy", False))))
TAGS = tuple(t for _, _, rows in ROWS for t, _, _ in rows)
CAPS = ("CR-cap-B", "CR-cap-B-slot", "CR-cap-B-latch", "GR-cap-B")       # the caps at X = B(t), reading R1's
GUARDED = ("Sublet", "BL1-GP")
# reading R1's scope: part week under every lender but these two, and part sens at this point under every lender
SCOPE = {"week_modes_excluded": ("L-tr", "L-hon"), "sens_point": "fee16"}
SENS_RHO = 16                   # rho at the point fee16 (the caption draft; the manuscript's \val{ev7.sens.fee.rho})

# the x axis (bound_scale): -X_NEG..0 linear over X_NEG_UNITS, 0..LIN_THRESH linear over X_LIN_UNITS, then log10
X_NEG = 0.6
X_NEG_UNITS = 1.2
LIN_THRESH = 0.01
X_LIN_UNITS = 1.0
X_LIM = (-0.6, 20.0)
X_TICKS = (-0.5, 0.0, 0.01, 0.1, 1.0, 10.0)
X_GRID = (0.01, 0.1, 1.0, 10.0)  # faint vertical grid lines at the decades
AT_TOL = 1e-3                   # a run "at" the bound: -AT_TOL < final_rel <= 0 (within 0.1% of the bill below it)

# drawing
HEAD_ABOVE = 1.1                # a group's header lies this far below the previous group's last row (row units)
HEAD_BELOW = 0.9                # and this far above its group's first row
ROW_PAD_TOP = 0.6               # the y axis above the first header (row units)
ROW_PAD = 0.55                  # the y axis below the last row (row units)
JITTER = 0.28                   # the runs of a row spread over +-JITTER (row units)
JITTER_SEED = 20261125
DOT_PT = 2.0                    # marker size of a run (pt)
SUBLET_ALPHA = 0.75             # Sublet's runs, in its registry color
OTHER_COLOR = "#8C8C8C"         # every other policy's runs at or below the bound
OTHER_ALPHA = 0.35
INK_COLOR = "#595959"           # the other rows' runs at the bound (contrast 7:1 on white)
ABOVE_COLOR = "#D55E00"         # a run above the bound, and the region right of it
ABOVE_ALPHA = 0.9
SHADE_ALPHA = 0.07
REGION_X = 0.5                  # the center of the region's name (x), on the guarded rows (no run there ends above)
AT_PT = 1.4                     # the mark of a row's runs at the bound, touching the bound from the left (width, pt)
BOUND_PT = 0.8                  # the bound, drawn under the runs
MEDIAN_HALF = 0.34              # half the height of a median bar (row units)
MEDIAN_PT = 0.8
GRID_PT = 0.4
RULE_PT = 0.5
GROUP_COLOR = "#595959"         # the group headers (contrast 7:1 on white)
ZERO_COLOR = "#595959"          # a count of 0
INDENT_PT = 6.0                 # a variant's name is indented this far
LEFT_PAD_PT = 2.0               # the names and headers start here (an italic g reaches 1 pt left of its origin)
RULE_GAP_PT = 3.0               # between a header and its rule
NAME_GAP_PT = 4.0               # between the widest name and the axes
COUNT_GAP_PT = 6.0              # between the axes and the count column
BREAK_AT_PT = 3.5               # the break of the x axis' spine lies this far left of 0 (pt)
BREAK_GAP_PT = 1.6              # the spine's gap at the break (pt)
BREAK_SLANT_PT = (0.9, 2.0)     # half the run and half the rise of each of the break's two strokes (pt)
TOP_IN = 0.15                   # above the axes: the bound's label and the count column's header
LABELS = {"x": r"(Final cost $-$ bound) / all-fallback", "bound": r"All-fallback + $B(T)$", "count": "above",
          "region": "above the bound"}


class MissingInput(SystemExit):
    """A required input file is missing (exit code 2, the file named)."""


def key(tag: str) -> str:
    if tag not in KEY_OF_TAG:
        raise MissingKey(f"{ANALYSIS}: tag {tag!r} has no registry key (style.MS8_KEY_OF_TAG, ms5b_e7_lib.KEY_OF_TAG)")
    return KEY_OF_TAG[tag]


if tuple(key(t) for t in TAGS) != tuple(KEYS):
    raise style.StyleError(f"{NAME}: the rows {TAGS} are not the registered set {KEYS} in its order")


# ---------------------------------------------------------------------------------------------------------------
# build
def read(inp: Inputs, name: str) -> Any:
    p = inp.path(name)
    if not p.is_file():
        raise MissingInput(f"[{NAME}] required input {name} is missing under {inp.root} (an MS8 run output, "
                           "design/ms8/registration.md; copied in after the runs)")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def in_scope(r: Mapping) -> bool:
    """Whether a run record is in reading R1's scope (SCOPE)."""
    if r["part"] == "week":
        return r["mode"] not in SCOPE["week_modes_excluded"]
    return r["part"] == "sens" and r["point"] == SCOPE["sens_point"]


def rows_of(an: Mapping) -> list[dict]:
    runs = [r for r in an["runs"] if in_scope(r)]
    out = []
    for group, _, rows in ROWS:
        for tag, text, indent in rows:
            rs = [r for r in runs if r["tag"] == tag]
            vals = [r.get("final_rel") for r in rs]
            if any(v is None for v in vals):
                raise MissingKey(f"{ANALYSIS}: a run of {tag} in R1's scope has no final_rel")
            vals = [float(v) for v in vals]
            out.append({"tag": tag, "key": key(tag), "group": group, "text": text, "indent": indent,
                        "label": style.POLICIES[key(tag)].label, "values": vals,
                        "modes": [r["mode"] for r in rs], "parts": [r["part"] for r in rs],
                        "n": len(vals), "above": sum(1 for v in vals if v > 0.0),
                        "at": sum(1 for v in vals if -AT_TOL < v <= 0.0),
                        "median": statistics.median(vals) if vals else None,
                        "min": min(vals) if vals else None, "max": max(vals) if vals else None})
    return out


def check_r1(rows: Sequence[Mapping], r1: Mapping) -> None:
    """The checks of the scope against reading R1 (StyleError naming the first that fails)."""
    by = {r["tag"]: r for r in rows}
    bt = need(r1, "by_tag", what=f"{ANALYSIS} readings.R1")
    n = int(need(bt, "CR-cap-B", "runs_in_scope", what=f"{ANALYSIS} readings.R1.by_tag"))
    bad = [f"{t} {by[t]['n']}" for t in TAGS if by[t]["n"] != n]
    if bad:
        raise style.StyleError(f"{ANALYSIS}: R1's scope has {n} runs per policy, the figure's {bad}")
    for t in CAPS:
        b = need(bt, t, what=f"{ANALYSIS} readings.R1.by_tag")
        if int(b["runs_in_scope"]) != n or by[t]["above"] != int(b["above_with_runtime"]):
            raise style.StyleError(f"{ANALYSIS}: {t} has {by[t]['above']} runs above the bound in the figure's scope, "
                                   f"R1 {b['above_with_runtime']} of {b['runs_in_scope']}")
    if sum(by[t]["above"] for t in CAPS) != int(need(r1, "n_runs", what=f"{ANALYSIS} readings.R1")):
        raise style.StyleError(f"{ANALYSIS}: the caps' runs above sum to {sum(by[t]['above'] for t in CAPS)}, R1's "
                               f"n_runs is {r1['n_runs']}")
    for t in GUARDED:
        if by[t]["max"] is None or by[t]["max"] > 0.0:
            raise style.StyleError(f"{ANALYSIS}: a run of {t} ends above the bound (largest final_rel {by[t]['max']})")


def meta_of(an: Mapping) -> dict:
    m = an.get("meta") or {}
    red = m.get("reduced")
    by = dict(red) if isinstance(red, Mapping) else {"analysis": bool(red)}
    rg = m.get("registration") or {}
    return {"reduced_by_part": {k: bool(v) for k, v in by.items()}, "reduced": any(bool(v) for v in by.values()),
            "analysis_sha256": m.get("analysis_sha256"), "registration_matches": rg.get("matches"),
            "git_revision": m.get("git_revision")}


def build(inp: Inputs) -> dict:
    an = read(inp, ANALYSIS)
    if not isinstance(an.get("runs"), list):
        raise MissingKey(f"{ANALYSIS}: no runs")
    r1 = need(an, "readings", "R1", what=ANALYSIS)
    rows = rows_of(an)
    check_r1(rows, r1)
    weeks = sorted({str(r["week"]) for r in an["runs"] if r["part"] == "week" and in_scope(r)}, key=int)
    modes = sorted({r["mode"] for r in an["runs"] if r["part"] == "week" and in_scope(r)}, key=E.mode_rank)
    sens_modes = sorted({r["mode"] for r in an["runs"] if r["part"] == "sens" and in_scope(r)}, key=E.mode_rank)
    out = {"keys": list(KEYS), "tags": list(TAGS),
           "groups": [{"group": g, "text": text, "tags": [t for t, _, _ in rs]} for g, text, rs in ROWS],
           "rows": rows,
           "scope": {"week_modes_excluded": list(SCOPE["week_modes_excluded"]), "week_modes": modes,
                     "weeks": weeks, "sens_point": SCOPE["sens_point"], "sens_modes": sens_modes,
                     "runs_per_policy": rows[0]["n"]},
           "readings": {"n_runs": int(r1["n_runs"]), "sublet_runs": r1.get("sublet_runs"),
                        "sublet_violations": len(r1.get("sublet_violations") or []),
                        "by_tag": {t: {k: v for k, v in dict(r1["by_tag"][t]).items()} for t in CAPS}},
           "x": {"neg": X_NEG, "neg_units": X_NEG_UNITS, "lin_thresh": LIN_THRESH, "lin_units": X_LIN_UNITS,
                 "lim": list(X_LIM), "ticks": list(X_TICKS), "grid": list(X_GRID)},
           "at_tol": AT_TOL,
           "labels": dict(LABELS), "meta": meta_of(an)}
    out["labels"]["caption"] = caption(out)
    return out


def caption(d: Mapping) -> str:
    """A caption draft with every count read from the data (the manuscript's caption takes them from the value
    registry)."""
    n = d["scope"]["runs_per_policy"]
    return (r"Each run's final cost minus Theorem~\ref{thm:additive}'s bound, the all-fallback bill plus Sublet's "
            r"allowance $B(T)$, over the bill (axis compressed left of 0, logarithmic right of "
            + f"{d['x']['lin_thresh']:g}" + r"; shaded: above the bound), on the " + f"{n}" + r" runs per policy "
            r"under the stress and further lenders on the " + f"{len(d['scope']['weeks'])}" + r" confirmation weeks "
            r"and at " + f"$\\rho={SENS_RHO}$" + r". Blue: Sublet; vermilion: above the bound; bar: median; ticks at "
            r"the line: runs that end at the bound; right: runs above. A naive cap stops its inner policy while its "
            r"cost so far exceeds the bill so far plus $B(t)$; indented: variants of the cap at $B(t)$.")


# ---------------------------------------------------------------------------------------------------------------
# drawing
def bound_scale(x: Mapping):
    """(forward, inverse) of the x axis: linear from -neg to 0 over neg_units, linear from 0 to lin_thresh over
    lin_units, then one unit per decade."""
    neg, nu, lt, lu = (float(x[k]) for k in ("neg", "neg_units", "lin_thresh", "lin_units"))

    def fwd(v):
        v = np.asarray(v, dtype=float)
        with np.errstate(divide="ignore", invalid="ignore"):
            pos = np.where(v <= lt, v * lu / lt, lu + np.log10(np.maximum(v, lt) / lt))
        return np.where(v < 0.0, v * nu / neg, pos)

    def inv(u):
        u = np.asarray(u, dtype=float)
        with np.errstate(over="ignore"):
            pos = np.where(u <= lu, u * lt / lu, lt * np.power(10.0, np.minimum(u, 400.0) - lu))
        return np.where(u < 0.0, u * neg / nu, pos)

    return fwd, inv


def row_positions(d: Mapping) -> tuple[dict[str, float], dict[str, float]]:
    """(y of each row, y of each group's header): rows top to bottom, y growing downward; each group's header
    HEAD_BELOW above its first row and HEAD_ABOVE below the previous group's last row."""
    ys, heads, y = {}, {}, 0.0
    for i, g in enumerate(d["groups"]):
        if i:
            y += HEAD_ABOVE
        heads[g["group"]] = y
        y += HEAD_BELOW
        for j, t in enumerate(g["tags"]):
            ys[t] = y
            if j < len(g["tags"]) - 1:
                y += 1.0
    return ys, heads


def jitter(n: int, i: int) -> np.ndarray:
    """The vertical offsets of a row's n runs (row i): seeded, so that a redraw is identical."""
    return np.random.default_rng([JITTER_SEED, i]).uniform(-JITTER, JITTER, n)


def label_column(fig, d: Mapping) -> dict:
    """The x (in) of the label column's parts and of the axes, measured at TICK_PT. The group headers start where
    the names do and may reach over the axes (their lines carry no run)."""
    nw = max(text_width_in(fig, r["text"]) + (INDENT_PT / 72.0 if r["indent"] else 0.0) for r in d["rows"])
    x_name = LEFT_PAD_PT / 72.0
    left = x_name + nw + NAME_GAP_PT / 72.0
    cw = max([text_width_in(fig, d["labels"]["count"])] + [text_width_in(fig, str(r["above"])) for r in d["rows"]])
    x_above = float(fig.get_size_inches()[0]) - style.MARGIN_RIGHT          # right-aligned
    right = style.MARGIN_RIGHT + cw + COUNT_GAP_PT / 72.0
    heads = {g["group"]: x_name + text_width_in(fig, g["text"]) * 1.04 for g in d["groups"]}     # italic: wider
    return {"x_name": x_name, "left": left, "right": right, "x_above": x_above,
            "head_end": heads}


def shade_on_white(color: str, alpha: float) -> str:
    """The color that `color` at `alpha` gives on white (the shaded region's, behind its name)."""
    from matplotlib.colors import to_hex, to_rgb
    return to_hex([1.0 - alpha + alpha * c for c in to_rgb(color)])


def draw(data: Mapping) -> Any:
    fig = style.new_figure(NAME)
    W, H = (float(v) for v in fig.get_size_inches())
    lab = data["labels"]
    col = label_column(fig, data)
    (ax,) = style.panel_row(fig, (1.0,), left=[col["left"]], right=col["right"], top=TOP_IN)
    xs = data["x"]
    fwd, _ = bound_scale(xs)
    ax.set_xscale("function", functions=bound_scale(xs))
    vals = [v for r in data["rows"] for v in r["values"]]
    lo = min([xs["lim"][0]] + [1.1 * v for v in vals])
    hi = max([xs["lim"][1]] + [1.2 * v for v in vals])
    ax.set_xlim(lo, hi)
    ys, heads = row_positions(data)
    y_top, y_bot = min(heads.values()) - ROW_PAD_TOP, max(ys.values()) + ROW_PAD
    ax.set_ylim(y_bot, y_top)                                   # the first row on top
    # x in inches, y in data; through fig.transFigure (style.ink_outside_sides moves only what is placed that way)
    lab_tr = blended_transform_factory(Affine2D().scale(1.0 / W, 1.0) + fig.transFigure, ax.transData)
    pos = ax.get_position()
    u_lo, u_hi = float(fwd(lo)), float(fwd(hi))

    def x_in(v: float) -> float:
        """x (in, on the page) of the data value v."""
        return (pos.x0 + pos.width * (float(fwd(v)) - u_lo) / (u_hi - u_lo)) * W

    # the region above the bound, over the axes' full height, and the decades' grid lines over it
    if data["rows"][0]["key"] != "sublet_v2":
        raise style.StyleError(f"{NAME}: Sublet's row is not the first")
    sh = style.shade_region(ax, (0.0, hi), (y_bot, y_top), color=ABOVE_COLOR, alpha=SHADE_ALPHA)
    sh._sublet_role = "above_region"
    for g in xs.get("grid", X_GRID):
        if lo < g < hi:
            gl = ax.axvline(g, color=style.GRID_GREY, linewidth=GRID_PT, zorder=0.8, label="_nolegend_")
            gl._sublet_role = "grid"

    # the group headers, each followed by a rule to the right edge (the first group's: under the axes' top)
    for g in data["groups"]:
        y = heads[g["group"]]
        t = ax.text(col["x_name"], y, g["text"], transform=lab_tr, ha="left", va="center_baseline",
                    fontsize=style.TICK_PT, fontstyle="italic", color=GROUP_COLOR)
        t._sublet_role = "group"
        x0 = col["head_end"][g["group"]] + RULE_GAP_PT / 72.0
        rule = Line2D([x0, W - style.MARGIN_RIGHT], [y, y], transform=lab_tr, color=style.GRID_GREY,
                      linewidth=RULE_PT, zorder=0.6, clip_on=False, label="_nolegend_")
        fig.add_artist(rule)
        rule._sublet_role = "separator"

    # the bound, under the runs
    line, txt = style.theory_line(ax, [0.0, 0.0], [y_bot, y_top], "exact", lab["bound"], label_xy=(0.0, y_top),
                                  dy=2.0, linewidth=BOUND_PT)
    txt.set_horizontalalignment("center")
    txt.set_annotation_clip(False)

    # the shaded region's name, on the guarded rows, right of the bound (no guarded run ends above it)
    g0 = data["groups"][0]
    if g0["group"] != "guarded" or any(v > 0.0 for r in data["rows"] if r["tag"] in g0["tags"] for v in r["values"]):
        raise style.StyleError(f"{NAME}: a guarded run ends above the bound, where the region's name sits")
    y_reg = 0.5 * (ys[g0["tags"][0]] + ys[g0["tags"][-1]])
    reg = ax.text(REGION_X, y_reg, lab["region"], ha="center", va="center_baseline", fontsize=style.TICK_PT,
                  fontstyle="italic", color=style.readable_on_white(ABOVE_COLOR), zorder=style.Z_SUBLET + 0.3,
                  bbox=dict(boxstyle="square,pad=0.15", facecolor=shade_on_white(ABOVE_COLOR, SHADE_ALPHA),
                            edgecolor="none"))
    reg._sublet_role = "region_label"

    # the runs, the runs at the bound and the medians
    at_shift = Affine2D().translate(-(BOUND_PT + AT_PT) / 2.0 * fig.dpi / 72.0, 0.0)
    for i, r in enumerate(data["rows"]):
        k, y = r["key"], ys[r["tag"]]
        p = style.policy(k)
        v = np.asarray(r["values"], dtype=float)
        off = y + jitter(len(v), i)
        up = v > 0.0
        color, a = (p.color, SUBLET_ALPHA) if k == "sublet_v2" else (OTHER_COLOR, OTHER_ALPHA)
        z = p.zorder
        for mask, c, alpha, role in ((~up, color, a, "runs"), (up, ABOVE_COLOR, ABOVE_ALPHA, "runs_above")):
            if mask.any():
                dots = ax.plot(v[mask], off[mask], linestyle="none", marker="o", markersize=DOT_PT,
                               markeredgewidth=0, markerfacecolor=c, alpha=alpha, zorder=z,
                               label="_nolegend_")[0]
                dots._sublet_policy = k
                dots._sublet_role = role
        if r["at"]:
            # one mark for the row's runs at the bound, touching the line from the left
            m = ax.plot([0.0, 0.0], [y - JITTER, y + JITTER], color=p.color if k == "sublet_v2" else INK_COLOR,
                        linewidth=AT_PT, solid_capstyle="butt", zorder=style.Z_SUBLET + 0.15,
                        transform=ax.transData + at_shift, label="_nolegend_")[0]
            m._sublet_policy = k
            m._sublet_role = "at_bound"
        if r["median"] is not None:
            med = ax.plot([r["median"]] * 2, [y - MEDIAN_HALF, y + MEDIAN_HALF], color="black", linewidth=MEDIAN_PT,
                          solid_capstyle="butt", zorder=style.Z_SUBLET + 0.2, label="_nolegend_")[0]
            med._sublet_role = "median"

    # the label column and the count column
    for r in data["rows"]:
        y = ys[r["tag"]]
        x = col["x_name"] + (INDENT_PT / 72.0 if r["indent"] else 0.0)
        # Sublet's emphasis is its name, in bold (and its runs in its color)
        sub = r["key"] == "sublet_v2"
        t = ax.text(x, y, r["text"], transform=lab_tr, ha="left", va="center_baseline", fontsize=style.TICK_PT,
                    color="black", fontweight="bold" if sub else "normal")
        t._sublet_role = "name"
        c = ax.text(col["x_above"], y, str(r["above"]), transform=lab_tr, ha="right", va="center_baseline",
                    fontsize=style.TICK_PT, color=style.readable_on_white(ABOVE_COLOR) if r["above"] else ZERO_COLOR)
        c._sublet_role = "count"
    h = ax.annotate(lab["count"], xy=(col["x_above"], y_top), xycoords=lab_tr, xytext=(0.0, 2.0),
                    textcoords="offset points", ha="right", va="bottom", fontsize=style.TICK_PT, color=ZERO_COLOR,
                    annotation_clip=False)
    h._sublet_role = "count_header"
    align_baselines([txt, h])

    # axes
    # 0.01, where the axis turns logarithmic, is a labeled major tick, so that the change of scale shows
    ax.xaxis.set_major_locator(FixedLocator([t for t in xs["ticks"] if lo <= t <= hi]))
    ax.xaxis.set_major_formatter(style.PLAIN)
    # minor ticks on the logarithmic part only (2-9 times each power of ten from lin_thresh on), so that it reads as
    # logarithmic beside the linear part left of it
    lt = float(xs["lin_thresh"])
    minor = [m * lt * 10.0 ** k for k in range(0, 8) for m in range(1, 10) if (m, k) != (1, 0)]
    ax.xaxis.set_minor_locator(FixedLocator([v for v in minor if lt < v <= hi and v not in xs["ticks"]]))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    # the bottom spine, broken just left of 0: the axis is compressed left of the bound
    sp = ax.spines["bottom"]
    sp.set_visible(False)
    sp_tr = blended_transform_factory(Affine2D().scale(1.0 / W, 1.0) + fig.transFigure, ax.transAxes)
    xb = x_in(0.0) - BREAK_AT_PT / 72.0
    gap, (run, rise) = BREAK_GAP_PT / 72.0 / 2.0, (v / 72.0 for v in BREAK_SLANT_PT)
    rise_ax = rise / (pos.height * H)
    lw, ec = sp.get_linewidth(), sp.get_edgecolor()
    pieces = [([x_in(lo), xb - gap], [0.0, 0.0], "spine"), ([xb + gap, x_in(hi)], [0.0, 0.0], "spine")]
    pieces += [([x - run, x + run], [-rise_ax, rise_ax], "axis_break") for x in (xb - gap, xb + gap)]
    for px, py, role in pieces:
        ln = Line2D(px, py, transform=sp_tr, color=ec, linewidth=lw, solid_capstyle="butt", clip_on=False,
                    zorder=2.5, label="_nolegend_")
        ax.add_artist(ln)
        ln._sublet_role = role
    ax.set_xlabel(lab["x"])
    align_baselines([ax.xaxis.label])
    fig._sublet_axes = [ax]
    fig._sublet_rows = ys
    fig._sublet_heads = heads
    return fig


def main(argv: Sequence[str] | None = None) -> dict:
    def build_checked(inp: Inputs) -> dict:
        data = build(inp)
        E.guard_reduced(data, NAME)
        return data

    def draw_checked(data: Mapping) -> Any:
        E.guard_reduced(data, NAME)
        return draw(data)

    try:
        return cli(NAME, build_checked, draw_checked, argv, doc=__doc__)
    except MissingInput as err:
        print(err.code, file=sys.stderr)
        raise SystemExit(2) from None


if __name__ == "__main__":
    main(sys.argv[1:])
