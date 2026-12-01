"""sf_e11_guard_c: the compact redraw of the supplement's figure of the one-way guard in the guard study
(fig:s-sf_e11_guard; base figure sf_e11_guard, W2 x 2.5 in, here W2 x 2.0 in; figs/style.py's and figs/rebuild.py's
Supplement compaction blocks).

Every plotted number is read from one versioned file, the frozen base figure's extract
code/sim/out/figs/sf_e11_guard.json (written by figs/supp/sf_e11_guard.py from E11's summary and run files); this
script reads no run file and computes no statistic. The frozen script, its extract, its scope table e11_scope.tex and
its tests stay as they are; this script writes no table.

The panels are the base figure's:
(a) the share of each guarded policy's runs that abort per lender (a bar over the instances that ran the lender, each
    weighted by its runs, ended by the policy's marker, and a black dot per instance on the bar), the lenders named on
    the y axis, light vertical grid lines at every GRID_STEP;
(b) under the trace lender, the median over the cells of the guarded configuration's cost over its inner policy's,
    with its 95% bootstrap interval, per instance (the base's draw_b);
(c) the ECDF of ALG(T) over the run's certificate bound over each configuration's runs, with the policy's marker along
    the curve where the ratio is below 0.99 (the base's draw_c and ecdf_marks).
What changes, so that the figure is 0.5 in lower:
- No legend row over the panels (it took 0.21 in plus the top margin): the three entries (line and marker, in the
  base's order bl5_g1, a7_g1, bl1_g1, as (a) draws the bars from the top and (b) the points from the left) are a
  frameless legend in (c)'s upper left, one entry per line, where every curve has reached a ratio of 0.97 or more.
  check_legend_clear raises StyleError unless the legend's box keeps LEGEND_CLEAR_PT from every line of (c) (the
  three ECDFs as drawn, steps-post, and the reference line at a ratio of 1) and from every marker's edge.
- The panels' data widths are rebalanced (AXES_RATIOS) so that (c) holds the legend's 1.91 in beside the curves'
  rise at 1: about 1.75, 1.25 and 2.45 in for (a), (b) and (c) (the base had three equal widths).
- In (a), at the lower height (15 pt per lender), a lender's group of three bars fills BAR_GROUP 0.84 of its slot
  (the base's 0.78) so that the bars of a group stay 4.3 pt apart for the 3.5-pt markers at their ends; draw_a is the
  base's with that one constant (the frozen function reads the frozen module's BAR_GROUP).

Checks of the input (StyleError): the base extract is sf_e11_guard's; the lenders, instances and policies are the
frozen script's (MODES, INSTANCES, GUARDED); (a)'s share of every lender lies within the range of its instances'
shares (a weighted mean); (b)'s intervals hold their medians; (c)'s run counts agree (n = n_full + n_core = the
ECDF's length, the same in every configuration), its ratios are sorted with min and max at the ends, the bound held in
every run, and labels.at_bound is the share of each ECDF at 0.99 or more. labels.values records the numbers the
caption prints (the value registry's sf.e11.cert.n, .nfull, .ncore and sf.e11.at.*, which read the base extract) with
the base extract's keys; labels.caption is a caption draft.

A missing input stops the script with exit code 2 and the file named. Built from a stand-in input tree
(SUBLET_FIGS_IN_ROOT other than the repository: meta.reduced), the figure is never written into paper/ or
code/sim/out/figs/ (guard_reduced). ``--from-extract`` redraws from this figure's extract alone.
Run from code/sim: python -m figs.supp.sf_e11_guard_c [--from-extract [JSON]].
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.lines import Line2D

from figs import style
from figs.common import align_baselines, cli, finite, need
from figs.inputs import Inputs, in_root
from figs.supp import sf_e11_guard as base_mod
from figs.supp.ms7_a_lib import MissingInput, read_json

NAME = "sf_e11_guard_c"
BASE = "sf_e11_guard"
SOURCE = "code/sim/out/figs/sf_e11_guard.json"
INPUTS = (SOURCE,)
WIDTH, HEIGHT = style.COMPACT_SIZES[NAME]           # W2 x 2.0 in (the base: W2 x 2.5 in)

KEYS = base_mod.KEYS                                 # bl5_g1, a7_g1, bl1_g1 (the base's GUARDED order)
AXES_RATIOS = (0.32, 0.23, 0.45)                     # data widths of (a), (b), (c): about 1.75, 1.25 and 2.45 in
BAR_GROUP = 0.84                                     # (a): a lender's group of bars (category units; the base 0.78)
LEGEND_CLEAR_PT = 1.5                                # (c): the legend's box this far from every line and marker
AT_BOUND = base_mod.ECDF_MARK_BELOW                  # 0.99: (c)'s markers stop here; at_bound is the share above
SHARE_TOL = 1e-12

style.register_supplementary(NAME, WIDTH, HEIGHT)    # the block's size (register_supplementary accepts it again)

# the numbers the caption prints, at the base extract's keys (the value registry's entries read the base extract)
CAPTION_VALUES = {"sf.e11.cert.n": "data.c.bl5_g1.n", "sf.e11.cert.nfull": "data.c.bl5_g1.n_full",
                  "sf.e11.cert.ncore": "data.c.bl5_g1.n_core", "sf.e11.at.bl5g": "data.labels.at_bound.bl5_g1",
                  "sf.e11.at.a7g": "data.labels.at_bound.a7_g1", "sf.e11.at.bl1g": "data.labels.at_bound.bl1_g1"}


# ---------------------------------------------------------------------------------------------------------------
# Build
def _sha(inp: Inputs, name: str) -> str:
    return hashlib.sha256(inp.path(name).read_bytes()).hexdigest()


def _at(payload: Mapping, key: str) -> Any:
    node: Any = payload
    for part in key.split("."):
        node = need(node, part, what=f"{SOURCE} {key}")
    return node


def check_base(d: Mapping) -> None:
    """StyleError unless the base extract's data are consistent (module docstring)."""
    def fail(msg: str):
        raise style.StyleError(f"{NAME}: {SOURCE}: {msg}")

    if list(d["modes"]) != list(base_mod.MODES) or list(d["instances"]) != list(base_mod.INSTANCES):
        fail(f"lenders {d['modes']} or instances {d['instances']} are not the frozen script's")
    if list(d["mode_labels"]) != [base_mod.mode_label(m) for m in base_mod.MODES]:
        fail(f"lender names {d['mode_labels']}")
    for part in ("a", "b", "c"):
        if tuple(d[part]) != KEYS:
            fail(f"({part}) has the policies {list(d[part])}, not {list(KEYS)}")
    for key, s in d["a"].items():
        if list(s["modes"]) != list(base_mod.MODES) or len(s["share"]) != len(s["per_instance"]) != len(s["modes"]):
            fail(f"(a) {key}: lenders")
        for m, sh, pi in zip(s["modes"], s["share"], s["per_instance"]):
            vals = list(pi.values())
            if not set(pi) <= set(base_mod.INSTANCES) or not vals or sh is None:
                fail(f"(a) {key} {m}: no instance")
            if not (0.0 <= sh <= 1.0 and min(vals) - SHARE_TOL <= sh <= max(vals) + SHARE_TOL):
                fail(f"(a) {key} {m}: share {sh} outside its instances' range [{min(vals)}, {max(vals)}]")
    for key, s in d["b"].items():
        if list(s["instance"]) != list(base_mod.INSTANCES):
            fail(f"(b) {key}: instances {s['instance']}")
        for i, (lo, med, hi) in enumerate(zip(s["ci_lo"], s["median"], s["ci_hi"])):
            if not lo <= med <= hi:
                fail(f"(b) {key} {s['instance'][i]}: median {med} outside its interval [{lo}, {hi}]")
    counts = set()
    for key, s in d["c"].items():
        r = np.asarray(s["sorted"], dtype=float)
        if not (s["n"] == r.size == s["n_full"] + s["n_core"] == s["held"]):
            fail(f"(c) {key}: n {s['n']}, {r.size} ratios, n_full {s['n_full']} + n_core {s['n_core']}, "
                 f"held {s['held']}")
        if np.any(np.diff(r) < 0) or r[0] != s["min"] or r[-1] != s["max"]:
            fail(f"(c) {key}: ratios not sorted from min to max")
        share = float(np.mean(r >= AT_BOUND))
        if share != d["labels"]["at_bound"][key]:
            fail(f"(c) {key}: labels.at_bound {d['labels']['at_bound'][key]}, the ECDF's share at {AT_BOUND} {share}")
        counts.add((s["n"], s["n_full"], s["n_core"]))
    if len(counts) != 1:
        fail(f"(c): the configurations have different run counts {sorted(counts)}")


def build(inp: Inputs) -> dict:
    payload = read_json(inp, SOURCE, (), NAME)
    if payload.get("figure") != BASE:
        raise style.StyleError(f"{NAME}: {SOURCE} is the extract of {payload.get('figure')!r}, not {BASE!r}")
    d = need(payload, "data", what=SOURCE)
    check_base(d)
    lab = d["labels"]
    labels = {k: lab[k] for k in ("a_x", "a_y", "b_x", "b_y", "c_x", "c_y", "at_bound")}
    labels["values"] = {name: {"file": SOURCE, "key": key, "value": _at(payload, key)}
                        for name, key in CAPTION_VALUES.items()}
    labels["caption"] = caption(d)
    out = {"modes": list(d["modes"]), "mode_labels": list(d["mode_labels"]), "instances": list(d["instances"]),
           "a": {k: {f: d["a"][k][f] for f in ("tag", "modes", "share", "per_instance")} for k in KEYS},
           "b": {k: {f: d["b"][k][f] for f in ("tag", "inner", "instance", "median", "ci_lo", "ci_hi", "n")}
                 for k in KEYS},
           "c": {k: {f: d["c"][k][f] for f in ("sorted", "n", "n_full", "n_core", "max", "min", "held")}
                 for k in KEYS},
           "labels": labels,
           "meta": {"base": BASE, "base_git_revision": d.get("git_revision"),
                    "reduced": in_root() != style.REPO.resolve(), "inputs_sha256": {SOURCE: _sha(inp, SOURCE)}}}
    return out


CAPTION = (r"The one-way guard (Algorithm~1 without projection) around three inner policies at the per-LLM allowance "
           r"$\min\{{B_0,\kappa\Bon\}}$, on I1--I4 and the exact core families of the guard study. (a)~Share of runs "
           r"that abort per lender: a bar over the instances (weighted by runs) and a dot per instance; "
           r"``i.i.d.~$p$'': announcements i.i.d.\ per site and slot with probability $p$; ``correlated'': shocks "
           r"that hit all lenders at once. (b)~Trace lender: median over the cells of the guarded cost over the inner "
           r"policy's, with its interval. (c)~Distribution of $\ALG(T)$ over the certificate bound in the {n:,} runs "
           r"of each configuration: {n_full:,} full-model runs (Theorem~\ref{{thm:fullmodel}}; proven where "
           r"all-fallback follows an abort, conjectured otherwise) and {n_core:,} core runs "
           r"(Theorem~\ref{{thm:envelope}}). Markers stop at $0.99$; {at} of the runs (legend order) lie within one "
           r"percent of the bound.")


def caption(d: Mapping) -> str:
    """A caption draft with the values the manuscript prints through \\val (sf.e11.cert.n, .nfull, .ncore,
    sf.e11.at.bl5g, .a7g, .bl1g), in the legend's order."""
    c0 = d["c"][KEYS[0]]
    at = [f"{100 * d['labels']['at_bound'][k]:.0f}\\%" for k in KEYS]
    return CAPTION.format(n=c0["n"], n_full=c0["n_full"], n_core=c0["n_core"],
                          at=", ".join(at[:-1]) + " and " + at[-1])


# ---------------------------------------------------------------------------------------------------------------
# Draw
def draw_a(ax, data: Mapping, lab: Mapping) -> None:
    """The base's draw_a with this figure's BAR_GROUP (module docstring)."""
    keys = list(data["a"])
    w = BAR_GROUP / len(keys)
    for j, key in enumerate(keys):
        s = data["a"][key]
        p = style.policy(key)
        y = np.arange(len(s["modes"])) - BAR_GROUP / 2 + (j + 0.5) * w
        v = finite(s["share"])
        ax.barh(y, v, height=w * base_mod.BAR_FILL, color=p.color, edgecolor="none", zorder=2.0, label="_nolegend_")
        style.scatter_policy(ax, key, v, y)
        for i, pi in enumerate(s["per_instance"]):
            vals = list(pi.values())
            ax.plot(vals, [y[i]] * len(vals), linestyle="none", marker="o", markersize=base_mod.DOT_PT,
                    markerfacecolor="black", markeredgecolor="none", zorder=3.0)
    ax.set_yticks(range(len(data["modes"])))
    ax.set_yticklabels(data["mode_labels"])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(data["modes"]) - 0.45, -0.55)          # the first lender at the top
    pad = (0.5 * base_mod.DOT_PT + base_mod.SPINE_CLEAR_PT) / (style.axes_rect_in(ax)[2] * style.BP_PER_IN)
    ax.set_xlim(-pad * 1.06 / (1.0 - pad), 1.06)
    ax.set_xticks([0.0, 0.25, 0.5, 0.75, 1.0])
    for v in np.arange(base_mod.GRID_STEP, 1.0 + 1e-9, base_mod.GRID_STEP):
        ax.axvline(v, color=style.GRID_GREY, linewidth=style.GRID_PT, zorder=0.5)
    ax.xaxis.set_major_formatter(style.PLAIN)
    ax.set_xlabel(lab["a_x"])
    ax.set_ylabel(lab["a_y"])


def legend_c(ax, keys: Sequence[str]):
    """(c)'s legend: one entry per line (line and marker), frameless, in the upper left corner."""
    handles = [Line2D([], [], **style.policy_kwargs(k)) for k in keys]
    leg = ax.legend(handles, [style.policy(k).label for k in keys], loc="upper left", ncol=1, frameon=False)
    leg._sublet_role = "legend_c"
    return leg


def _pt(fig) -> float:
    return style.BP_PER_IN / fig.dpi


def _boxes_pt(ax) -> tuple[np.ndarray, list[str]]:
    """Every line segment and marker of `ax` as drawn, as boxes (x0, y0, x1, y1) in pt, each grown by half the line
    width or the marker's half size and edge (a segment of a steps-post line or of an axis-parallel reference line is
    its own box)."""
    k = _pt(ax.figure)
    boxes, what = [], []
    for ln in ax.lines:
        if not ln.get_visible():
            continue
        name = getattr(ln, "_sublet_policy", None) or "reference line"
        xy = ln.get_transform().transform(np.column_stack([np.asarray(ln.get_xdata(), dtype=float),
                                                           np.asarray(ln.get_ydata(), dtype=float)])) * k
        if ln.get_linestyle() not in ("None", "none", "") and len(xy) >= 2:
            if ln.get_drawstyle() == "steps-post":
                v = np.empty((2 * len(xy) - 1, 2))
                v[0::2] = xy
                v[1::2, 0], v[1::2, 1] = xy[1:, 0], xy[:-1, 1]
            elif ln.get_drawstyle() == "default":
                v = xy
            else:
                raise style.StyleError(f"{NAME}: drawstyle {ln.get_drawstyle()} in (c)")
            p, q = v[:-1], v[1:]
            if np.any((np.abs(p[:, 0] - q[:, 0]) > 1e-6) & (np.abs(p[:, 1] - q[:, 1]) > 1e-6)):
                raise style.StyleError(f"{NAME}: a sloped segment of {name} in (c) (the check takes axis-parallel "
                                       f"segments)")
            g = 0.5 * ln.get_linewidth()
            seg = np.column_stack([np.minimum(p[:, 0], q[:, 0]) - g, np.minimum(p[:, 1], q[:, 1]) - g,
                                   np.maximum(p[:, 0], q[:, 0]) + g, np.maximum(p[:, 1], q[:, 1]) + g])
            boxes.append(seg)
            what += [name] * len(seg)
        if ln.get_marker() not in (None, "None", "none", ""):
            me = ln.get_markevery()
            idx = np.arange(len(xy)) if me is None else np.asarray(me, dtype=int)
            r = 0.5 * (ln.get_markersize() + ln.get_markeredgewidth())
            m = xy[idx]
            boxes.append(np.column_stack([m[:, 0] - r, m[:, 1] - r, m[:, 0] + r, m[:, 1] + r]))
            what += [f"a marker of {name}"] * len(m)
    return (np.vstack(boxes) if boxes else np.empty((0, 4))), what


def legend_clearance(ax, leg) -> tuple[float, str]:
    """(the smallest distance in pt between the legend's box and a line or marker of `ax`, what it is)."""
    fig = ax.figure
    canvas = fig.canvas if isinstance(fig.canvas, FigureCanvasAgg) else FigureCanvasAgg(fig)
    bb = leg.get_window_extent(canvas.get_renderer())
    k = _pt(fig)
    lx0, ly0, lx1, ly1 = bb.x0 * k, bb.y0 * k, bb.x1 * k, bb.y1 * k
    boxes, what = _boxes_pt(ax)
    if not len(boxes):
        return float("inf"), "nothing"
    dx = np.maximum.reduce([boxes[:, 0] - lx1, np.zeros(len(boxes)), lx0 - boxes[:, 2]])
    dy = np.maximum.reduce([boxes[:, 1] - ly1, np.zeros(len(boxes)), ly0 - boxes[:, 3]])
    d = np.hypot(dx, dy)
    i = int(np.argmin(d))
    return float(d[i]), what[i]


def check_legend_clear(ax, leg) -> float:
    """StyleError unless (c)'s legend keeps LEGEND_CLEAR_PT from every line and marker of (c); the clearance (pt)."""
    c, what = legend_clearance(ax, leg)
    if c < LEGEND_CLEAR_PT - 1e-9:
        raise style.StyleError(f"{NAME}: (c)'s legend is {c:.2f} pt from {what} (at least {LEGEND_CLEAR_PT} pt)")
    return c


def draw(data: Mapping):
    lab = data["labels"]
    fig = style.new_figure(NAME)
    left = style.ytick_reserve(fig, data["mode_labels"], ylabel=True)      # (a) names the lenders on its y axis
    axes = style.panel_row(fig, AXES_RATIOS, left=[left, None, None])     # no legend row
    draw_a(axes[0], data, lab)
    base_mod.draw_b(axes[1], data, lab)
    base_mod.draw_c(axes[2], data, lab)
    align_baselines([ax.xaxis.label for ax in axes])
    style.panel_letters(axes)
    leg = legend_c(axes[2], list(data["c"]))
    check_legend_clear(axes[2], leg)
    return fig


# ---------------------------------------------------------------------------------------------------------------
# Command line
def _inside(p: Path, top: Path) -> bool:
    p, top = p.resolve(), top.resolve()
    return p == top or top in p.parents


def guard_reduced(data: Mapping) -> None:
    """SystemExit (nothing written) if `data` was built from a stand-in input tree (meta.reduced) and an output folder
    is in paper/ or code/sim/out/figs/ (set SUBLET_FIGS_PDF_DIR and SUBLET_FIGS_OUT_DIR to scratch folders)."""
    if not (data.get("meta") or {}).get("reduced"):
        return
    from figs.common import supp_pdf_dir
    versioned = (style.REPO / "paper", Path(style.DEFAULT_OUT_DIR))
    bad = [f"{k} folder {p}" for k, p in zip(("PDF", "extract"), style.output_dirs(supp_pdf_dir()))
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
        return cli(NAME, build_checked, draw_checked, argv, supplementary=True, doc=__doc__)
    except MissingInput as err:
        print(err.code, file=sys.stderr)
        raise SystemExit(2) from None


if __name__ == "__main__":
    main(sys.argv[1:])
