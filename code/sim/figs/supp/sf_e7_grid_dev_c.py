"""sf_e7_grid_dev_c: the compact redraw of sf_e7_grid_dev (part grid of the confirmation, development-exposed), in less
page area (figs/style.py's and figs/rebuild.py's Supplement compaction blocks).

Input: only the base figure's versioned extract code/sim/out/figs/sf_e7_grid_dev.json (BASE; its `data`), read through
figs.inputs.Inputs; the plotted numbers are copied from it unchanged, nothing is recomputed from runs, and the compact
extract records the base extract's sha256 (meta.inputs_sha256). The frozen script figs/supp/sf_e7_grid_dev.py, its
extract, PDF and tables stay as they are: its helpers draw_points, category_axis, y_ticks and _title_blocker are
imported (they draw on the axes given), none of its functions that use its NAME is called.

Layout (W2 x 1.9 in, against the base's 2.4 in), two panels and a legend column, no legend row:
(a) the end-to-end week under the trace lender against the alignment, as the base's (a): per series the median over
    the policy seeds with their range as bars (a range narrower than a marker is hidden by it), on its own y axis
    fitted to its data (the level 1 drawn only where it is in range);
(b) the guard study's held-out cells against the instance, the base's (b) and (c) in one panel: per series the marker
    at the median cost under the trace lender and a thin line in the series' color from it to W0, the largest median
    over the stress lenders, ended by a short horizontal cap at W0 (where the two are equal the cap sits on the marker);
    criterion S's threshold 1 + y_S dashed and labeled on the free space nearest to it, the level 1 solid grey;
legend: a column right of (b), the seven keys one per line in style.legend_order (top to bottom is the order in which
    the series sit left to right in each group of both panels) at the axes top, and a two-entry key of (b)'s encoding
    (a grey marker, a grey line with its cap) at the axes bottom.
Both panels dodge the series by the base's DODGE in the base's slot order. The panel titles are at the caption size
(ms5b_e7_lib.caption_title).

Stand-in inputs (SUBLET_FIGS_IN_ROOT other than the repository): meta.reduced, and nothing is written into paper/ or
code/sim/out/figs/ (guard_reduced, as figs/fig8_loss.py). Run from code/sim:
python -m figs.supp.sf_e7_grid_dev_c [--from-extract [JSON]] (figs.common.cli).
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import matplotlib
import numpy as np
from matplotlib.legend_handler import HandlerBase
from matplotlib.lines import Line2D

from figs import style
from figs.common import MissingKey, cli, finite, need, place_label, points_pt
from figs.inputs import Inputs, in_root
from figs.supp import sf_e7_grid_dev as base
from figs.supp.ms4_lib import drop_idle_halos
from figs.supp.ms5b_e7_lib import caption_title
from figs.supp.ms7_a_lib import MissingInput, read_json

NAME = "sf_e7_grid_dev_c"
BASE = "sf_e7_grid_dev"
BASE_EXTRACT = f"code/sim/out/figs/{BASE}.json"
KEYS = style.SUPP_POLICIES_COMPACT[NAME]          # the base's seven keys
style.register_supplementary(NAME, *style.COMPACT_SIZES[NAME])
A_SLOTS, Q_SLOTS = base.A_SLOTS, base.Q_SLOTS     # left to right in the legend's order (the base's)
A_FIELDS = ("tag", "median", "lo", "hi", "n")
Q_FIELDS = ("tag", "source", "r0_tr", "W0", "W0_mode", "S", "T_e11")
REL_TOL = 1e-12
B_RESERVE_LABELS = ("0.6", "1.1")                  # (b)'s y tick labels set its left reserve (no y label: (a)'s holds)
DATA_RATIOS = (1.8, 2.7)                           # data widths of (a) and (b), in proportion
LEGEND_GAP_IN = 0.08                               # between (b)'s right spine and the legend column
Y_PAD = 0.06                                       # each y axis reaches this share of its data range past the data
SPAN_PT = 0.6                                      # (b): the line from the trace median to W0 (style.UNCERTAINTY_PT)
CAP_PT = 0.9                                       # (b): the cap's line width ...
CAP_HALF_PT = 2.2                                  # ... and half length (pt): 4.4 pt, about a marker's width
KEY_GREY = "#595959"                               # the encoding key's marker and line (no policy's color)
KEY_MARKER = "o"
LEGEND_HANDLE = base.LEGEND_HANDLE                 # 0.8 em: markers without line segments, as the base
LABELS = {"y": "Cost / all-fallback", "a_x": "Alignment, trace lender", "b_x": "Instance",
          "titles": {"a": "End-to-end week", "b": "Guard study's held-out cells"},
          "threshold": r"S: $W_0\leq{v:g}$", "key_trace": "Trace lender (median)", "key_w0": r"Worst case $W_0$",
          "dev": "development-exposed"}


# ---------------------------------------------------------------------------------------------------------------
# build
def _close(a: float, b: float) -> bool:
    return abs(float(a) - float(b)) <= REL_TOL * max(1.0, abs(float(b)))


def copy_a(a: Mapping) -> dict:
    """(a)'s alignments and series (the base's slots) with the largest range over the seeds, checked against it."""
    als = [str(c) for c in need(a, "alignments", what=BASE_EXTRACT)]
    series = need(a, "series", what=BASE_EXTRACT)
    out = {"alignments": als, "series": {}}
    for key in A_SLOTS:
        s = need(series, key, what=f"{BASE_EXTRACT} a.series")
        ser = {f: s.get(f) if f == "tag" else list(need(s, f, what=f"{BASE_EXTRACT} a.series.{key}"))
               for f in A_FIELDS}
        if any(len(ser[f]) != len(als) for f in A_FIELDS[1:]):
            raise MissingKey(f"{BASE_EXTRACT}: a.series.{key} has not one value per alignment")
        out["series"][key] = ser
    rngs = [h - lo for s in out["series"].values() for lo, h in zip(s["lo"], s["hi"]) if lo is not None and h is not None]
    mr = a.get("max_range")
    if rngs and (mr is None or not _close(max(rngs), mr)):
        raise style.StyleError(f"{NAME}: the base's a.max_range {mr} is not the largest range drawn {max(rngs)}")
    out["max_range"] = mr
    return out


def copy_q(q: Mapping) -> dict:
    """(b)'s instances, y_S and series (the base's slots); each S checked against W0 and y_S (base.criterion_s)."""
    insts = [str(i) for i in need(q, "instances", what=BASE_EXTRACT)]
    y_s = float(need(q, "y_S", what=BASE_EXTRACT))
    series = need(q, "series", what=BASE_EXTRACT)
    out = {"instances": insts, "y_S": y_s, "series": {}}
    for key in Q_SLOTS:
        s = need(series, key, what=f"{BASE_EXTRACT} q44.series")
        ser = {f: s.get(f) for f in Q_FIELDS if f in s}
        for f in ("r0_tr", "W0"):
            if len(need(s, f, what=f"{BASE_EXTRACT} q44.series.{key}")) != len(insts):
                raise MissingKey(f"{BASE_EXTRACT}: q44.series.{key}.{f} has not one value per instance")
        if ser.get("S") != base.criterion_s(ser["W0"], y_s):
            raise style.StyleError(f"{NAME}: the base's criterion S of {key} ({ser.get('S')}) disagrees with its W0")
        out["series"][key] = ser
    return out


def caption(d: Mapping) -> str:
    """The caption's draft (the supplement's caption in the paper's words): (a)'s seed ranges with the largest, (b)'s
    marker and line to a cap, the two y axes, and the series that fail criterion S (named, so that a series with no
    cell in (b), Greedy renting, is not read as holding it)."""
    a, q = d["a"], d["q44"]
    fails = [style.POLICIES[k].label for k, v in q["series"].items() if v["S"] is False]
    one_seed = [style.POLICIES[k].label for k, v in a["series"].items() if all(n == 1 for n in v["n"])]
    return (f"Part grid, development-exposed. (a) The end-to-end week at {len(a['alignments'])} alignments, trace "
            f"lender: median over the policy seeds (seed 0 only: {'; '.join(one_seed)}) with their range, at most "
            f"{a['max_range']:.3f} and hidden where narrower than a marker. (b) The guard study's held-out cells of "
            f"{len(q['instances'])} instances: marker, the median cost under the trace lender; line to a cap, W0. "
            f"Separate y axes, both cost over all-fallback. Series left to right in the legend's order. Criterion S, "
            f"W0 <= {1 + q['y_S']:g} on every instance (dashed), fails only for {' and '.join(fails)}; criterion T "
            f"is not computable.")


def build(inp: Inputs) -> dict:
    payload = read_json(inp, BASE_EXTRACT, (), NAME)
    if payload.get("figure") != BASE:
        raise MissingKey(f"{BASE_EXTRACT}: the extract of {payload.get('figure')!r}, not of {BASE!r}")
    bd = need(payload, "data", what=BASE_EXTRACT)
    d = {"a": copy_a(need(bd, "a", what=BASE_EXTRACT)), "q44": copy_q(need(bd, "q44", what=BASE_EXTRACT)),
         "labels": dict(LABELS)}
    d["labels"]["caption"] = caption(d)
    bm = bd.get("meta") or {}
    d["meta"] = {"reduced": in_root() != style.REPO.resolve() or bool(bm.get("reduced")),
                 "base": BASE, "inputs_sha256": {BASE_EXTRACT: hashlib.sha256(inp.path(BASE_EXTRACT).read_bytes())
                                                 .hexdigest()},
                 "base_sources": list(payload.get("sources") or []), "base_git_revision": bm.get("git_revision")}
    return d


# ---------------------------------------------------------------------------------------------------------------
# figure
class CapHandler(HandlerBase):
    """The encoding key's second handle: a vertical line in KEY_GREY ended by a horizontal cap at its top, as (b)
    draws the way from the trace median to W0."""

    def create_artists(self, legend, orig_handle, xdescent, ydescent, width, height, fontsize, trans):
        xc = 0.5 * width - xdescent
        y0, y1 = -ydescent - 0.15 * height, -ydescent + 1.15 * height
        half = CAP_HALF_PT                          # the handle box is in pt
        span = Line2D([xc, xc], [y0, y1], color=KEY_GREY, linewidth=SPAN_PT, solid_capstyle="butt")
        cap = Line2D([xc - half, xc + half], [y1, y1], color=KEY_GREY, linewidth=CAP_PT, solid_capstyle="butt")
        for a in (span, cap):
            a.set_transform(trans)
        return [span, cap]


def axis_range(vals: Sequence[float], extra: Sequence[float] = ()) -> tuple[float, float]:
    lo, hi = min(list(vals) + list(extra)), max(list(vals) + list(extra))
    pad = Y_PAD * (hi - lo)
    return lo - pad, hi + pad


def set_y(ax, lo: float, hi: float) -> None:
    ax.set_ylim(lo, hi)
    ax.set_yticks(base.y_ticks(lo, hi))
    ax.yaxis.set_major_formatter(style.PLAIN)


def w0_spans(ax, q: Mapping) -> list:
    """(b): per series and instance a thin line from the trace median to W0 and the cap at W0 (pt half length
    CAP_HALF_PT, converted with the x scale, which raising the y top leaves as it is); returns the caps' Line2D."""
    n = len(Q_SLOTS)
    to_px = ax.figure.dpi / 72.0
    caps = []
    for key in reversed(Q_SLOTS):
        s, p = q["series"][key], style.POLICIES[key]
        y0, y1 = finite(s["r0_tr"]), finite(s["W0"])
        x = np.arange(len(y0), dtype=float) + base.DODGE * (Q_SLOTS.index(key) - (n - 1) / 2)
        for xi, a, b in zip(x, y0, y1):
            if not (np.isfinite(a) and np.isfinite(b)):
                continue
            if b != a:
                ax.plot([xi, xi], [a, b], color=p.text_color, linewidth=SPAN_PT, solid_capstyle="butt",
                        zorder=p.zorder - 0.02, label="_nolegend_")
            cx, cy = ax.transData.transform((xi, b))
            half = CAP_HALF_PT * to_px
            inv = ax.transData.inverted()
            (xa, _), (xb, _) = inv.transform((cx - half, cy)), inv.transform((cx + half, cy))
            (cap,) = ax.plot([xa, xb], [b, b], color=p.text_color, linewidth=CAP_PT, solid_capstyle="butt",
                             zorder=p.zorder + 0.01, label="_nolegend_")
            cap._sublet_cap = (key, float(b))
            caps.append(cap)
    return caps


def threshold_label(ax, text: str, thr: float, n: int):
    """Criterion S's label on (b)'s free space nearest to its line and nearer to it than to the level 1 (the base's
    rule); the y top raised by the base's LABEL_RAISE at a time where it fits nowhere."""
    xs = np.linspace(-0.5, n - 0.5, 50)
    for _ in range(base.MAX_RAISE + 1):
        blocker = base._title_blocker(ax)
        t = place_label(ax, text, points_pt(ax, xs, np.full_like(xs, thr)), others=points_pt(ax, xs, np.ones_like(xs)),
                        color=style.THEORY_LABEL_GREY)
        blocker.remove()
        if t is not None:
            return t
        y0, y1 = ax.get_ylim()
        ax.set_ylim(y0, y1 + base.LABEL_RAISE * (y1 - y0))
    raise style.StyleError(f"{NAME} (b): the label of criterion S's threshold fits nowhere")


def legend_column(fig, ax_b, lab: Mapping) -> list:
    """The seven keys (markers only, legend order) top-aligned with (b)'s axes and the two-entry encoding key
    bottom-aligned with them, LEGEND_GAP_IN right of (b); StyleError if the column passes the right margin or the two
    parts meet."""
    W, H = (float(v) for v in fig.get_size_inches())
    x0, y0, w, h = style.axes_rect_in(ax_b)
    xl = (x0 + w + LEGEND_GAP_IN) / W
    pairs = style.policy_handles(KEYS, lines=False)
    with matplotlib.rc_context({"legend.handlelength": LEGEND_HANDLE}):
        top = fig.legend([p[0] for p in pairs], [p[1] for p in pairs], loc="upper left", bbox_to_anchor=(xl, (y0 + h) / H),
                         bbox_transform=fig.transFigure, ncol=1, frameon=False, borderaxespad=0.0, borderpad=0.0)
        marker = Line2D([], [], linestyle="none", marker=KEY_MARKER, markersize=style.MARKER_PT,
                        markerfacecolor=KEY_GREY, markeredgecolor=KEY_GREY, markeredgewidth=style.MARKER_EDGE_PT)
        cap = Line2D([], [], color=KEY_GREY)
        bottom = fig.legend([marker, cap], [lab["key_trace"], lab["key_w0"]], loc="lower left",
                            bbox_to_anchor=(xl, y0 / H), bbox_transform=fig.transFigure, ncol=1, frameon=False,
                            borderaxespad=0.0, borderpad=0.0, handler_map={cap: CapHandler()})
    top._sublet_role = bottom._sublet_role = "legend_column"
    r = fig.canvas.get_renderer()
    bt, bb = top.get_window_extent(r), bottom.get_window_extent(r)
    right = max(bt.x1, bb.x1) / fig.dpi
    if right > W - style.MARGIN_RIGHT + 1e-6:
        raise style.StyleError(f"{NAME}: the legend column ends at {right:.3f} in, past {W - style.MARGIN_RIGHT:.3f} in")
    if bb.y1 > bt.y0 - 2.0 * fig.dpi / 72.0:
        raise style.StyleError(f"{NAME}: the legend's two parts are less than 2 pt apart")
    return [top, bottom]


def layout(fig):
    """(ax_a, ax_b): (a) with LEFT_LABEL (y label), (b) with its tick labels' reserve, and the legend column's width
    (its widest entry, measured) right of (b)."""
    left_b = style.ytick_reserve(fig, B_RESERVE_LABELS)
    r = fig.canvas.get_renderer()
    from matplotlib.font_manager import FontProperties
    prop = FontProperties(size=style.TICK_PT)
    labels = [style.POLICIES[k].label for k in KEYS]
    text_in = max(r.get_text_width_height_descent(t, prop, ismath=False)[0] for t in labels) / fig.dpi
    em = style.TICK_PT / style.BP_PER_IN
    col = LEGEND_GAP_IN + (LEGEND_HANDLE + matplotlib.rcParams["legend.handletextpad"]) * em + text_in
    return style.panel_row(fig, DATA_RATIOS, sharey=(False, False), left=[None, left_b],
                           right=style.MARGIN_RIGHT + col + 0.01)


def draw(data: Mapping) -> Any:
    lab = data["labels"]
    fig = style.new_figure(NAME)
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    FigureCanvasAgg(fig)
    ax_a, ax_b = layout(fig)
    a, q = data["a"], data["q44"]
    # (a): its own y axis over its data; the level 1 only where in range
    vals = base.draw_points(ax_a, A_SLOTS, a["series"], "median", "lo", "hi")
    set_y(ax_a, *axis_range(vals))
    if ax_a.get_ylim()[0] <= 1.0 <= ax_a.get_ylim()[1]:
        style.reference_line(ax_a, y=1.0)
    ax_a.set_ylabel(lab["y"])
    base.category_axis(ax_a, [str(c) for c in a["alignments"]], lab["a_x"])
    # (b): markers at the trace median, lines and caps to W0, criterion S's threshold
    thr = 1.0 + float(q["y_S"])
    vals = base.draw_points(ax_b, Q_SLOTS, q["series"], "r0_tr")
    vals += [v for s in q["series"].values() for v in finite(s["W0"]) if np.isfinite(v)]
    set_y(ax_b, *axis_range(vals, (1.0, thr)))
    base.category_axis(ax_b, q["instances"], lab["b_x"])
    style.reference_line(ax_b, y=1.0)
    style.reference_line(ax_b, y=thr, linestyle=base.THRESHOLD_DASH)
    w0_spans(ax_b, q)
    t = threshold_label(ax_b, lab["threshold"].format(v=thr), thr, len(q["instances"]))
    drop_idle_halos(ax_b, [t])
    letters = style.panel_letters([ax_a, ax_b])
    for ax, letter, p in zip((ax_a, ax_b), letters, ("a", "b")):
        caption_title(ax, letter, lab["titles"][p])
    legend_column(fig, ax_b, lab)
    return fig


def _inside(p: Path, top: Path) -> bool:
    p, top = p.resolve(), top.resolve()
    return p == top or top in p.parents


def guard_reduced(data: Mapping) -> None:
    """SystemExit (nothing written) if `data` was built from a stand-in input tree (meta.reduced) and an output folder
    is under paper/ or code/sim/out/figs/ (set SUBLET_FIGS_PDF_DIR and SUBLET_FIGS_OUT_DIR to scratch folders)."""
    if not (data.get("meta") or {}).get("reduced"):
        return
    from figs.common import supp_pdf_dir
    versioned = (style.REPO / "paper", Path(style.DEFAULT_OUT_DIR))
    dirs = (supp_pdf_dir(), style.output_dirs()[1])
    bad = [f"{k} folder {p}" for k, p in zip(("PDF", "extract"), dirs) if any(_inside(Path(p), v) for v in versioned)]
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
