"""sf_s1_v2_c: the compact redraw of sf_s1_v2, Sublet's one-parameter sensitivity on the confirmation weeks (W2 x 2.1
in, the base 2.5 in; figs/style.py's Supplement compaction block).

Input: only the frozen figure's versioned extract code/sim/out/figs/sf_s1_v2.json (figs/supp/sf_s1_v2.py, BASE), read
through figs.inputs.Inputs. Every plotted number (each row's bar ends lo and hi, its settings' medians and their filled
or open state, the end texts, the default's saving) is copied from its `data` into this extract, with the base
extract's sha256 (meta.inputs_sha256) and the base's own provenance (meta.base); nothing is recomputed from runs and
no number is typed here. build() checks the copied values against one another as the base defines them (each bar from
the lowest to the highest median over its settings and the default, the default the same in every row, the panels
sorted by span, the counts of filled and drawn points equal to the base's labels.values) and stops (MissingKey) on a
departure. The frozen script, its extract, PDF and tables are unchanged; the tables stay with it.

Figure: the base's three tornado panels with the same rows, order, bars, markers, end labels, default line, one x scale
with per-panel windows, titles and x label (module docstring of sf_s1_v2). Departures, all in the vertical layout:
  - the row pitch is set per panel: (a), 9 rows, spreads them over the full data height (SPREAD); (b) and (c) share
    the pitch of (b)'s 11 rows, so that (c)'s three free rows still hold the legend (the base used (b)'s pitch in all
    three panels, which left (a)'s last two row slots empty);
  - every bar is BAR_H times the smallest pitch thick, the same number of pt in every panel, so that bars compare
    across panels as before;
  - the legend sits centered in (c)'s free rows, LEGEND_PAD_PT clear of the x axis and of (c)'s last bar; a legend
    that does not fit there is a StyleError (the base's fallback, a legend row, would leave (b) a pitch too small for
    its mathtext row labels at 7 pt).
The horizontal layout (the common scale, the windows, the ticks, the end labels that fit) is recomputed for this figure
by the base's rule and functions (the width is the base's, so it equals the base's layout) and stored in the extract, so
that --from-extract redraws exactly.

Reduced input (SUBLET_FIGS_IN_ROOT other than the repository, or a reduced base extract: meta.reduced) is never written
into paper/ or code/sim/out/figs/ (ms7_a_lib.guard_reduced). A missing input exits 2 with the file named.
labels.caption is a caption draft (shorter than the base's; the base's Gamma, reused-runs and not-run sentences go to
the text). The PDF keeps the base's empty margins (ink from y = 6.372 bp; 1.656 bp free at the top, measured with
ghostscript's bbox device on both files), so the base's include trim (0 5.3pt 0 0.6pt) stays valid for this file.
Run from code/sim: python -m figs.supp.sf_s1_v2_c [--from-extract [JSON]].
"""
from __future__ import annotations

import hashlib
import sys
from typing import Any, Mapping, Sequence

from matplotlib.colors import to_rgba
from matplotlib.ticker import FixedLocator
from matplotlib.transforms import ScaledTranslation

from figs import style
from figs.common import MissingKey, align_baselines, need, panel_title, thin_tick_labels
from figs.inputs import Inputs, in_root
from figs.supp import ms7_a_lib as A
from figs.supp import sf_s1_v2 as base
from figs.supp.ms4_lib import center_xlabel

NAME = "sf_s1_v2_c"
BASE = "sf_s1_v2"
EXTRACT = f"code/sim/out/figs/{BASE}.json"
INPUTS = (EXTRACT,)
RUN_INPUTS: tuple[str, ...] = ()            # a versioned input only: an ordinary rebuild entry
KEYS = style.SUPP_POLICIES_COMPACT[NAME]
KEY = base.KEY
PANELS = base.PANELS
style.register_supplementary(NAME, *style.COMPACT_SIZES[NAME])
BAR_H, BAR_ALPHA, BAR_EDGE_PT = base.BAR_H, base.BAR_ALPHA, base.BAR_EDGE_PT
END_GAP_PT = base.END_GAP_PT
TIE = base.TIE
SPREAD = ("a",)                    # panels whose rows fill their own data height; the others share the largest count
LEGEND_PAD_PT = base.LEGEND_PAD_PT
LEGEND_FREE_ROWS = base.LEGEND_FREE_ROWS
ROW_FIELDS = ("id", "order", "panel", "label", "lo", "hi", "span", "zero_span", "lo_text", "hi_text", "no_run")
POINT_FIELDS = ("name", "label", "end_text", "median", "weeks_hold", "n_weeks", "holds")
VALUE_FIELDS = ("weeks", "n_weeks", "default_saving_pct", "n_points", "n_hold", "n_open", "n_rows")
LABEL_FIELDS = ("x", "titles", "holds", "fails", "no_change", "no_run", "default_key")
CAPTION = (
    "Sensitivity of {sublet} on {weeks}, one assumption at a time: the median saving over the all-fallback cost "
    "(overflow accounting, trace lender; each setting against its own all-fallback cost). A bar spans the medians of the row's settings (markers) and of the default (grey line, "
    "{default:.1f}\\%), labeled with the settings at its ends; rows sorted by span; one $x$ scale. Filled: {sublet} "
    "costs less than both {bo} and {rr} in every week ({n_hold} of {n_points}). L-rf refuses purchases on unavailable "
    "layers; L-vr turns buffer violations into reclaims without notice.")


# ---------------------------------------------------------------------------------------------------------------
# data
def _sha(inp: Inputs, name: str) -> str:
    return hashlib.sha256(inp.path(name).read_bytes()).hexdigest()


def _copy_row(r: Mapping) -> dict:
    out = {k: r[k] for k in ROW_FIELDS}
    out["points"] = [{k: p[k] for k in POINT_FIELDS} for p in r["points"]]
    out["default"] = {"label": r["default"]["label"], "median": r["default"]["median"]}
    return out


def check(d: Mapping, values: Mapping) -> None:
    """The copied data as the base defines them (MissingKey on a departure): every row in exactly one panel, the panels
    sorted by span (the largest first, ties in the register's order), each bar from the lowest to the highest median
    over its settings and the default, the default the same in every row, and the drawn and filled counts equal to the
    base's labels.values."""
    rows, dflt = d["rows"], d["default_saving_pct"]
    listed = [i for p in PANELS for i in d["panels"][p]]
    if sorted(listed) != sorted(rows) or len(set(listed)) != len(listed):
        raise MissingKey(f"{EXTRACT}: the panels do not list every row once")
    for p in PANELS:
        if any(rows[i]["panel"] != p for i in d["panels"][p]):
            raise MissingKey(f"{EXTRACT}: a row of panel ({p}) names another panel")
        if d["panels"][p] != base.panel_order([rows[i] for i in d["panels"][p]])[p]:
            raise MissingKey(f"{EXTRACT}: panel ({p}) is not sorted by span")
    for i, r in rows.items():
        if r["default"]["median"] is None or abs(r["default"]["median"] - dflt) > TIE:
            raise MissingKey(f"{EXTRACT}: rows.{i}.default.median is not the default's saving")
        meds = [q["median"] for q in r["points"] if q["median"] is not None] + [dflt]
        if r["lo"] is not None and (abs(r["lo"] - min(meds)) > TIE or abs(r["hi"] - max(meds)) > TIE):
            raise MissingKey(f"{EXTRACT}: rows.{i}'s bar is not the range of its medians and the default")
    pts = [q for r in rows.values() for q in r["points"] if q["median"] is not None]
    got = {"n_points": len(pts), "n_hold": sum(1 for q in pts if q["holds"]),
           "n_open": sum(1 for q in pts if not q["holds"]), "n_rows": len(rows), "default_saving_pct": dflt}
    bad = {k: (v, values.get(k)) for k, v in got.items() if v != values.get(k)}
    if bad:
        raise MissingKey(f"{EXTRACT}: labels.values departs from the rows: {bad}")


def build(inp: Inputs) -> dict:
    ext = A.read_json(inp, EXTRACT, RUN_INPUTS, NAME)
    if ext.get("figure") != BASE:
        raise MissingKey(f"{EXTRACT}: figure {ext.get('figure')!r}, not {BASE!r}")
    bd = need(ext, "data", what=EXTRACT)
    bmeta = need(bd, "meta", what=EXTRACT)
    blab = need(bd, "labels", what=EXTRACT)
    bvals = need(blab, "values", what=f"{EXTRACT} labels")
    data = {"rows": {i: _copy_row(r) for i, r in need(bd, "rows", what=EXTRACT).items()},
            "panels": {p: list(need(bd, "panels", p, what=EXTRACT)) for p in PANELS},
            "default_saving_pct": need(bd, "default_saving_pct", what=EXTRACT),
            "default_holds": dict(need(bd, "default_holds", what=EXTRACT)),
            "weeks": list(need(bd, "weeks", what=EXTRACT)),
            "labels": {k: need(blab, k, what=f"{EXTRACT} labels") for k in LABEL_FIELDS},
            "meta": {"reduced": bool(in_root() != style.REPO.resolve() or bmeta.get("reduced")),
                     "inputs_sha256": {EXTRACT: _sha(inp, EXTRACT)},
                     "base": {"figure": BASE, "sources": list(ext.get("sources") or []),
                              "git_revision": bmeta.get("git_revision"),
                              "inputs_sha256": bmeta.get("inputs_sha256")}}}
    check(data, bvals)
    data["labels"]["values"] = {k: bvals[k] for k in VALUE_FIELDS}
    data["layout"] = layout(data)
    data["labels"]["caption"] = caption(data)
    return data


def caption(d: Mapping) -> str:
    v = d["labels"]["values"]
    return CAPTION.format(sublet=style.POLICIES[KEY].label, bo=style.POLICIES["bl1_bo"].label,
                          rr=style.POLICIES["bl5_cur"].label, weeks="weeks " + str(v["weeks"]),
                          default=d["default_saving_pct"], n_hold=v["n_hold"], n_points=v["n_points"])


# ---------------------------------------------------------------------------------------------------------------
# layout
def scale_layout(data: Mapping) -> dict:
    """sf_s1_v2.scale_layout's rule on this figure: the reserves, the common scale (bisection), each panel's window and
    ticks, and the rows whose end labels are drawn (the costliest row gives its labels up while the data would keep less
    than DATA_MIN_SHARE of the axes' width). Copied, not called: the base's function draws on the base's figure."""
    fig = style.new_figure(NAME)
    res = base.reserves(fig, data)
    W = float(fig.get_size_inches()[0])
    avail = (W - style.MARGIN_RIGHT - sum(res)) * style.BP_PER_IN
    order = [i for p in PANELS for i in data["panels"][p]]
    labeled = [i for i in order if (data["rows"][i]["lo_text"] or data["rows"][i]["hi_text"])
               and data["rows"][i]["lo"] is not None and data["rows"][i]["hi"] is not None]
    cons = base.constraints(fig, data, set(labeled))
    min_w = base.title_min_widths(fig, data, res)
    total_span = sum(c["span"] for c in cons.values())
    s_min = base.DATA_MIN_SHARE * avail / total_span if total_span > 0 else 0.0
    s = base.scale_of(cons, avail, min_w)
    while (s is None or s < s_min) and labeled:
        best = None
        for i in labeled:
            s2 = base.scale_of(base.constraints(fig, data, set(labeled) - {i}), avail, min_w)
            key = (s2 or 0.0, -float(data["rows"][i]["span"] or 0.0), order.index(i))
            if best is None or key > best[0]:
                best = (key, i)
        labeled.remove(best[1])
        cons = base.constraints(fig, data, set(labeled))
        s = base.scale_of(cons, avail, min_w)
    if s is None:
        raise style.StyleError(f"[{NAME}] the panels' data do not fit the figure's width at any scale")
    win = base.windows_pt(cons, s, min_w)
    total = sum(b - a for a, b, _ in win.values())
    widths, wins, sides, ticks, steps = [], {}, {}, {}, {}
    step = base.tick_step(s)
    for p in PANELS:
        a, b, side = win[p]
        extra = (avail - total) * (b - a) / total
        a, b = a - 0.5 * extra, b + 0.5 * extra
        widths.append(round(b - a, 6))
        wins[p] = [a / s, b / s]
        sides[p] = side
        for st in [step] + [t for t in reversed(base.TICK_STEPS) if t < step]:
            steps[p] = st
            ticks[p] = base.ticks_in(a / s, b / s, st, cons[p]["data"])
            if len(ticks[p]) < 2:
                ticks[p] = base.ticks_in(a / s, b / s, st, None)
            if len(ticks[p]) >= 2:
                break
    side = {i: (sides[p] if data["rows"][i]["zero_span"] else "both")
            for p in PANELS for i in data["panels"][p] if i in labeled}
    moved = [i for i in order if i not in labeled and (data["rows"][i]["lo_text"] or data["rows"][i]["hi_text"])
             and data["rows"][i]["lo"] is not None]
    return {"reserves_in": [round(v, 6) for v in res], "title_min_pt": {p: round(v, 4) for p, v in min_w.items()},
            "widths_pt": widths, "scale_pt_per_pp": s, "windows": wins, "tick_step": steps, "ticks": ticks,
            "end_labels": {i: i in labeled for i in order}, "side": side, "moved": moved, "all_fit": not moved,
            "data_share": round(s * total_span / avail, 4) if avail > 0 else None}


def rows_layout(data: Mapping, lay: Mapping) -> dict:
    """The vertical layout: per panel its row slots (SPREAD panels their own row count, the others the largest count
    among them), its pitch (pt), its bar thickness in row units (BAR_H times the smallest pitch, the same pt in every
    panel), and the legend in the free rows of the non-spread panel with the most of them (StyleError if it does not
    fit there)."""
    fig = style.new_figure(NAME)
    axes = base.geometry(fig, lay, False)
    h_pt = style.axes_rect_in(axes[0])[3] * style.BP_PER_IN
    n = {p: len(data["panels"][p]) for p in PANELS}
    shared = max((n[p] for p in PANELS if p not in SPREAD), default=0)
    slots = {p: (n[p] if p in SPREAD else shared) for p in PANELS}
    if min(slots.values()) < 1:
        raise MissingKey(f"{EXTRACT}: a panel without rows")
    pitch = {p: h_pt / slots[p] for p in PANELS}
    bar_pt = BAR_H * min(pitch.values())
    bar = {p: bar_pt / pitch[p] for p in PANELS}
    w_in, h_in = base._legend_size_in(fig, data["labels"], data["default_saving_pct"])
    cand = [p for p in PANELS if p not in SPREAD]
    p = max(cand, key=lambda q: (slots[q] - n[q], PANELS.index(q)))
    free = slots[p] - n[p]
    ax = axes[PANELS.index(p)]
    x0, _, w, _ = style.axes_rect_in(ax)
    room_pt = (free + 0.5 - 0.5 * bar[p]) * pitch[p] - 2.0 * LEGEND_PAD_PT
    slot_w = x0 + w - ax._sublet_slot_left_in
    if free < LEGEND_FREE_ROWS or w_in > slot_w or h_in * style.BP_PER_IN > room_pt:
        raise style.StyleError(f"[{NAME}] the legend ({w_in:.3f} x {h_in:.3f} in) does not fit the {free} free rows "
                               f"of panel ({p}) ({slot_w:.3f} in x {room_pt:.2f} pt)")
    return {"slots": slots, "pitch_pt": {q: round(v, 4) for q, v in pitch.items()}, "bar_pt": round(bar_pt, 4),
            "bar_h": bar, "legend": {"mode": "panel", "panel": p, "free_rows": int(free),
                                     "width_in": round(float(w_in), 4), "height_in": round(float(h_in), 4),
                                     "room_pt": round(float(room_pt), 4)}}


def layout(data: Mapping) -> dict:
    if not any(r["lo"] is not None for r in data["rows"].values()) and data["default_saving_pct"] is None:
        raise MissingKey(f"{EXTRACT}: no saving of Sublet at any setting")
    lay = scale_layout(data)
    lay.update(rows_layout(data, lay))
    lay["rule"] = ("sf_s1_v2's C62 rule across; rows: (a) spread over the panel's height, (b) and (c) at (b)'s pitch, "
                   f"bars {BAR_H:g} of the smallest pitch in every panel; the legend in (c)'s free rows, "
                   f"{LEGEND_PAD_PT:g} pt clear")
    return lay


# ---------------------------------------------------------------------------------------------------------------
# drawing
def draw_row(ax, y: float, r: Mapping, labels: bool, side: str, bar_h: float) -> list:
    """sf_s1_v2.draw_row with the bar's thickness `bar_h` (row units) of its panel."""
    p = style.policy(KEY)
    if r["lo"] is not None and r["hi"] is not None:
        bar = ax.barh(y, r["hi"] - r["lo"], left=r["lo"], height=bar_h, color=to_rgba(p.color, BAR_ALPHA),
                      edgecolor=p.color, linewidth=BAR_EDGE_PT, zorder=style.Z_DATA)
        for pa in bar.patches:
            pa._sublet_row = r["id"]
    for state, face in ((True, None), (False, "white")):
        xs = [q["median"] for q in r["points"] if q["median"] is not None and q["holds"] is state]
        if xs:
            kw = {"markerfacecolor": face} if face else {}
            ln = style.scatter_policy(ax, KEY, xs, [y] * len(xs), **kw)
            ln._sublet_row = r["id"]
            ln._sublet_holds = state
    if not labels:
        return []
    ends = (("lo", r["lo_text"], "right", -1.0), ("hi", r["hi_text"], "left", 1.0))
    if side == "left":
        ends = (("lo", r["hi_text"], "right", -1.0),)
    out = []
    for end, text, ha, sign in ends:
        if text and r[end] is not None:
            off = ScaledTranslation(sign * END_GAP_PT / style.BP_PER_IN, 0.0, ax.figure.dpi_scale_trans)
            t = ax.text(r[end], y, text, transform=ax.transData + off, ha=ha, va="center_baseline",
                        fontsize=style.TICK_PT, color="black", zorder=style.Z_THEORY_LABEL)
            t._sublet_role = f"end_label:{end}"
            t._sublet_row = r["id"]
            out.append(t)
    return out


def draw(data: Mapping) -> Any:
    lab = data["labels"]
    lay = data["layout"]
    leg = lay["legend"]
    fig = style.new_figure(NAME)
    axes = base.geometry(fig, lay, False)
    texts = []
    for ax, p in zip(axes, PANELS):
        ids = data["panels"][p]
        n = int(lay["slots"][p])
        if data["default_saving_pct"] is not None and ids:
            ref = ax.vlines(data["default_saving_pct"], -0.5, len(ids) - 0.5, color=style.REFERENCE_GREY,
                            linewidth=style.REFERENCE_PT, zorder=style.Z_REFERENCE)
            ref._sublet_role = "reference"
        for i, rid in enumerate(ids):
            texts += draw_row(ax, float(i), data["rows"][rid], bool(lay["end_labels"].get(rid)),
                              (lay.get("side") or {}).get(rid, "both"), float(lay["bar_h"][p]))
        ax.set_ylim(n - 0.5, -0.5)
        ax.set_yticks([])
        texts += base.row_labels(ax, ids, data["rows"])
        if ids:
            ax.spines["left"].set_bounds(len(ids) - 0.5, -0.5)
        ax.set_xlim(*lay["windows"][p])
        ax.xaxis.set_major_locator(FixedLocator(lay["ticks"][p]))
        ax.xaxis.set_major_formatter(style.PLAIN)
        thin_tick_labels(ax)
    style.end_label_inside(axes[-1])
    center_xlabel(axes, lab["x"])
    letters = style.panel_letters(axes)
    for ax, letter, p in zip(axes, letters, PANELS):
        panel_title(ax, letter, lab["titles"][p], fontsize=style.LABEL_PT)
    align_baselines(texts)
    h, t = zip(*base.legend_pairs(lab, data["default_saving_pct"]))
    p = leg["panel"]
    ax = axes[PANELS.index(p)]
    x0, _, w, hh = style.axes_rect_in(ax)
    n = int(lay["slots"][p])
    free = n - len(data["panels"][p])
    mid = 0.5 * (free + 0.5 - 0.5 * float(lay["bar_h"][p])) * hh / n      # centered between the x axis and last bar
    lg = ax.legend(list(h), list(t), loc="center left", frameon=False, borderaxespad=0.0, borderpad=0.0,
                   bbox_to_anchor=((ax._sublet_slot_left_in - x0) / w, mid / hh))
    lg._sublet_role = "legend"
    fig._sublet_axes = dict(zip(PANELS, axes))
    return fig


def main(argv: Sequence[str] | None = None) -> dict:
    return A.main(NAME, build, draw, argv, after=None, doc=__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
