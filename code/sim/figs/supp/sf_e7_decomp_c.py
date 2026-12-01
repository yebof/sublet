"""sf_e7_decomp_c: the compact redraw of sf_e7_decomp (figure name sf_e7_decomp_c, W2 x 1.9 in, the base W2 x 2.4 in):
the ablations of critical-ratio renting (A9, Sublet's inner policy) and the transplants of its revocation layer against
Sublet on the confirmation weeks of part main.

Every plotted number is copied from one versioned file, the frozen figure's extract code/sim/out/figs/sf_e7_decomp.json
(its `data`: the paired differences' medians and 95% week-bootstrap intervals, n, the panels, the arrows, the clipped
interval ends, the coinciding points and the weeks right of the drawn range), whose sha256 the extract records
(meta.inputs_sha256); the script runs nothing and recomputes no statistic. The frozen script figs/supp/sf_e7_decomp.py,
its extract, PDF and tables stay as they are; the tables stay with it (no TABLES here, no RUN_INPUTS).

The figure is the frozen one (its docstring) with these changes:
* Height 2.4 -> 1.9 in. The frozen helpers draw the axes' ranges, the symlog Delta W0 axis of (a) with its ticks at the
  new axes height, the points with their interval bars and clip arrow (F.ranges, F.y_ticks, F._tick_room,
  F.draw_points); none is called with the frozen NAME.
* Names (place_names, a copy of F.name_column with the compact NAME): a name sits beside its point where the place is
  free, else in the column right of the data with a grey leader, as in the frozen figure, with three changes. Every
  free place beside a point is tried (MAX_PLACES; the frozen search tries two). A name above or below right of its
  point keeps AMBIG_ABOVE_PT left of it free of other points' markers and Delta r0 bar ends (_left_free; at the lower
  height the frozen rule set "Greedy + guard" under its marker right of the end of Greedy + notice layer's bar, where
  it read as that point's name), and is NEAREST_FACTOR times nearer to its own marker than to any other point's
  (_nearest_own; else "k* contract" sat halfway between its marker and no make-before-break's). The coinciding group
  at the origin of (a) is set on COINCIDE_LINES lines ("Sublet = Critical-ratio renting" / "= no insurance";
  group_text).
* Panel (a)'s y axis top is TOP_ROOM_PT higher than the frozen rule sets it (_top_room), so that "k* contract" fits
  above right of its marker, as in the frozen figure.
* Each transplant arrow's head ends ARROW_TIP_GAP_PT outside its target's marker (arrow_shrink_pt; the frozen 3.5 pt
  ended it on Greedy + guard's or Greedy + notice layer's interval bar, which, with the names in a key, read as the
  arrow's target).
* Sublet, one-way's name is one line: the frozen second line, the count and Delta r0 range of its weeks right of the
  drawn range ("6 of 16 weeks at Delta r0 0.44-0.51"), is left out (the names are drawn from the data without
  `beyond`, names_view); the caption states those weeks, and the extract keeps `beyond` for it.
* Panel (b) (KEYED) names its five base and transplant points, the ends of its arrows, in a key at the top of its name
  column, markers only, each base followed by its transplants (draw_key): at 1.9 in their names fit neither beside the
  points (the cluster's points lie 2-6 pt apart in Delta W0) nor in the column with leaders clear of the other points'
  bars. Sublet and Sublet, one-way keep their names (one-way's at its clip arrow).
* Two passes (draw): the first with each name column as wide as its widest name (the frozen rule; a keyed panel's
  plus KEY_SPARE_IN), the second with each as wide as the names and key in it or reaching past the data's end in the
  first need; the width saved goes to the panels' data in DATA_SHARE (the frozen shares). The second pass stands unless
  a name then reaches beyond its axes.

Checks (StyleError): the base extract is sf_e7_decomp's and its keys are this figure's set; the clipped ends and the
coinciding groups that the frozen helpers compute on the copied data equal the base extract's; every name is placed
with clear leaders; the key lies inside its axes and clear of the names; the caption draft's statements (the
ablations whose Delta W0 interval lies below 0, one point right of the drawn range, one group at Sublet) hold.
Built from a stand-in input tree (SUBLET_FIGS_IN_ROOT other than the repository: meta.reduced), nothing is written
into paper/ or code/sim/out/figs/ (ms7_a_lib.guard_reduced). A missing input stops the script with exit code 2 and the
file named. Run from code/sim: python -m figs.supp.sf_e7_decomp_c [--from-extract [JSON]].
"""
from __future__ import annotations

import hashlib
import itertools
import math
import sys
from typing import Any, Mapping, Sequence

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, NullLocator

from figs import style
from figs.common import align_baselines, need, text_width_in
from figs.inputs import Inputs, in_root
from figs.supp import ms5b_e7_lib as L
from figs.supp import ms7_a_lib as A
from figs.supp import sf_e7_decomp as F

NAME = "sf_e7_decomp_c"
BASE = "sf_e7_decomp"
BASE_EXTRACT = f"code/sim/out/figs/{BASE}.json"
KEYS = style.SUPP_POLICIES_COMPACT[NAME]
style.register_supplementary(NAME, *style.COMPACT_SIZES[NAME])
REF = F.REF
DATA_SHARE = (0.42, 0.58)       # the panels' shares of the row's data width (the frozen DATA_SHARE; (b) gains the width
#                                 its one-line names free)
COPY = ("keys", "weeks", "panels", "arrows", "bootstrap", "clipped", "coincide", "beyond")
STATS = ("median", "lo", "hi", "n")


# ---------------------------------------------------------------------------------------------------------------
# the figure's data
def build(inp: Inputs) -> dict:
    payload = A.read_json(inp, BASE_EXTRACT, (), NAME)
    if payload.get("figure") != BASE:
        raise style.StyleError(f"{NAME}: {BASE_EXTRACT} is the extract of {payload.get('figure')!r}, not {BASE!r}")
    d = need(payload, "data", what=BASE_EXTRACT)
    if sorted(need(d, "keys", what=BASE_EXTRACT)) != sorted(KEYS):
        raise style.StyleError(f"{NAME}: the base extract's keys are not SUPP_POLICIES_COMPACT[{NAME!r}]")
    out: dict = {k: need(d, k, what=BASE_EXTRACT) for k in COPY}
    out["points"] = {k: {"tag": p["tag"], **{f: {s: p[f][s] for s in STATS} for f in ("dr", "dw")}}
                     for k, p in need(d, "points", what=BASE_EXTRACT).items()}
    lab = need(d, "labels", what=BASE_EXTRACT)
    out["labels"] = {"x": lab["x"], "y": lab["y"], "caption": caption(out)}
    # the frozen helpers on the copied data give the base's clipped ends and coinciding groups
    if F.clipped(out) != out["clipped"]:
        raise style.StyleError(f"{NAME}: the clipped interval ends differ from {BASE_EXTRACT}'s")
    if [g for p in out["panels"] for g in F.name_groups(out, p["keys"]) if len(g) > 1] != out["coincide"]:
        raise style.StyleError(f"{NAME}: the coinciding points differ from {BASE_EXTRACT}'s")
    out["meta"] = {"reduced": in_root() != style.REPO.resolve(),
                   "inputs_sha256": {BASE_EXTRACT: hashlib.sha256(inp.path(BASE_EXTRACT).read_bytes()).hexdigest()},
                   "base_git_revision": (d.get("meta") or {}).get("git_revision")}
    return out


CAPTION = (r"Part main (weeks {w}, policy seed 0): ablations of critical-ratio renting, Sublet's inner policy, and "
           r"transplants of its revocation layer, against Sublet. Per week, the difference from Sublet of $r_0$ under "
           r"L-tr, the trace lender ($\Delta r_0$), and of $W_0$ ($\Delta W_0$); medians over the {n} weeks with 95\% "
           r"week-bootstrap intervals. Sublet is the origin; positive is worse. (a)~$\Delta W_0$ linear within "
           r"$\pm{lt}$, logarithmic beyond. Critical-ratio planning is the planning rule alone, with the baselines' "
           r"contract choice $k^\ast$; ``$k^\ast$ contract'' replaces only the contract rule, which also drops the "
           r"commitment rule. {same} coincide with Sublet; without the commitment rule or site marking, $W_0$ is lower "
           r"(median $\Delta W_0$ {dw}, intervals below $0$) at a median $\Delta r_0$ of {dr}. (b)~Arrows run from "
           r"the base policy to its transplant; the notice layer is critical-ratio renting's (for RetroRenting, its "
           r"contract rule and make-before-break), and Greedy + guard is greedy renting inside Sublet's guard. Sublet, "
           r"one-way aborts in every run of {k} weeks ({a} of {r} runs), where $\Delta r_0$ is {r0} and $\Delta W_0$ "
           r"{w0}, right of the drawn range; in the other {m} weeks it equals Sublet, and its "
           r"interval on $\Delta r_0$ reaches {cv:.2f} (arrow). Per-week values: Table~\ref{{tab:e7v2-weeks}}.")
LOWER = ("a9_nocommit", "a9_static")     # the ablations whose Delta W0 interval lies below 0 (checked in build)


def caption(d: Mapping) -> str:
    """A caption draft with every number from the data (the manuscript's caption uses \\val names for them)."""
    pts = d["points"]
    if sorted(k for k in pts if (pts[k]["dw"]["hi"] or 0.0) < 0.0) != sorted(LOWER):
        raise style.StyleError(f"{NAME}: the points whose Delta W0 interval lies below 0 are not {LOWER}")
    if len(d.get("beyond") or []) != 1 or len(d.get("coincide") or []) != 1 or REF not in d["coincide"][0]:
        raise style.StyleError(f"{NAME}: the caption expects one point beyond the drawn range and one group at Sublet")
    b, = d["beyond"]
    c = next(x for x in d["clipped"] if x["key"] == b["key"] and x["axis"] == "dr" and x["end"] == "hi")
    same = [F.name_of(k) if k == "a9" else "its ablation without insurance" if k == "a9_noins" else F.name_of(k)
            for k in d["coincide"][0] if k != REF]
    return CAPTION.format(
        w=L.week_span(d["weeks"]), n=len(d["weeks"]), lt=format(d["panels"][0]["symlog"], "g"),
        same=" and ".join(same), dw=" and ".join(F._num_text(pts[k]["dw"]["median"], ".3f") for k in LOWER),
        dr=" and ".join(F._num_text(pts[k]["dr"]["median"], ".4f") for k in LOWER), k=len(b["weeks"]),
        a=b["aborts"]["n_aborted"], r=b["aborts"]["n_runs"], r0=F._span_text(b["dr"], "--"),
        w0=F._span_text(b["dw"], "--"), m=b["n_weeks"] - len(b["weeks"]), cv=c["value"])


# ---------------------------------------------------------------------------------------------------------------
# the figure
COINCIDE_LINES = 2              # a coinciding group's name on this many lines: the first two names on the first line
KEYED = ("b",)                  # the panels whose transplants and bases a key names (their names do not fit beside
#                                 their points at this height, nor in the column with clear leaders)
KEY_HANDLE_EM = 0.8             # the key's marker handles (em)
KEY_SPARE_IN = 0.2              # pass 1: a keyed panel's column this much wider than its widest name (the handles)
MAX_PLACES = len(F.PLACES)      # every free place beside a point is tried (the frozen search tries two)
AMBIG_ABOVE_PT = F.AMBIG_PT     # a name above or below right of its point keeps this much room left of it free of
#                                 other points' marks (a name right of another point's interval end reads as its)
NEAREST_FACTOR = 1.5            # a name above or below right of its point is this many times nearer to its own
#                                 marker than to any other point's (a name halfway between two markers reads as either's)
ARROW_TIP_GAP_PT = 0.5          # a transplant arrow's head ends this far outside its target's marker (on its own point,
#                                 not on another point's interval bar next to it; arrow_shrink_pt)
ARROW_HEAD = (0.45, 0.22)       # style.arrow's head (length, width; times the mutation scale) and line width (pt), from
ARROW_LW_PT = 0.6               # which matplotlib's set-back of the head's vertex follows (the test measures the drawn tip)
TOP_ROOM_PT = {"a": 3.0}        # the y axis top of these panels this much above the frozen rule's (_top_room): room
#                                 for "k* contract" above right of its marker, as in the frozen figure


def marker_radius_pt(key: str) -> float:
    """The radius of a point's marker with its edge (pt)."""
    return 0.5 * (style.policy(key).markersize + style.MARKER_EDGE_PT)


def arrow_shrink_pt(key: str) -> float:
    """The shrinkB of an arrow to the point `key` that ends its head's drawn tip ARROW_TIP_GAP_PT outside the marker:
    matplotlib sets the head's vertex back by half the line width over the sine of the head's half angle (its miter
    would reach the end), and the round join draws half the line width beyond the vertex."""
    length, width = ARROW_HEAD
    set_back = 0.5 * ARROW_LW_PT * math.hypot(length, width) / width
    return marker_radius_pt(key) + ARROW_TIP_GAP_PT - set_back + 0.5 * ARROW_LW_PT


def _top_room(ax, pt: float) -> None:
    """Raise the y axis top by `pt` points of the axes' drawn height (in the axis' transformed coordinates; the drawn
    data keep the panel's range)."""
    if pt <= 0.0:
        return
    height_pt = ax.get_window_extent().height * 72.0 / ax.figure.dpi
    y0, y1 = ax.get_ylim()
    tf = ax.yaxis.get_transform()
    a, b = (float(v) for v in tf.transform(np.array([y0, y1])))
    k = pt / height_pt                              # the new span is (b - a) / (1 - k): b - a keeps height_pt - pt
    ax.set_ylim(y0, float(tf.inverted().transform(np.array([a + (b - a) / (1.0 - k)]))[0]))


def _nearest_own(box, marks, own, factor: float) -> bool:
    """Whether the box is `factor` times nearer to its own point's marker than to any other point's marker (display
    distances from the marker's center to the box). Markers that lie on the own one (centers within its radius, e.g.
    Sublet, one-way's median at Sublet's origin) are not counted: no place tells them apart, and they are named
    elsewhere."""
    def dist(c):
        x0, y0, x1, y1 = box
        return math.hypot(max(x0 - c[0], 0.0, c[0] - x1), max(y0 - c[1], 0.0, c[1] - y1))
    mine = [(c, rad) for c, rad, o in marks.circles if o == own]
    if not mine:
        return True
    d_own = min(dist(c) for c, _ in mine)
    for c, rad, o in marks.circles:
        if o is None or o == own or any(math.hypot(c[0] - m[0], c[1] - m[1]) <= r for m, r in mine):
            continue
        if dist(c) < factor * d_own:
            return False
    return True


def names_view(data: Mapping) -> dict:
    """The data the names are drawn from: without `beyond`, so that no name carries the frozen second line."""
    return {**data, "beyond": []}


def group_text(group: Sequence[str]) -> str:
    """A name group's text on at most COINCIDE_LINES lines: the coinciding names after the first each on a line of
    their own after "= " (as F.group_text), the first ones joined by " = " on the first line where they are more."""
    names = [F.name_of(k) for k in group]
    head = max(1, len(names) - COINCIDE_LINES + 1)
    return "\n".join([" = ".join(names[:head])] + [F.SAME + n for n in names[head:]])


def _left_free(box, marks, own, reach: float) -> bool:
    """Whether no other point's marker or horizontal interval bar ends in the strip `reach` wide left of the box at its
    height (a name right of another point's marker or Delta r0 bar end reads as that point's)."""
    x0, y0, x1, y1 = box
    for (cx, cy), rad, o in marks.circles:
        if o is not None and o != own and x0 - reach - rad <= cx <= x0 + rad and y0 - rad <= cy <= y1 + rad:
            return False
    for a, b, hw, o in marks.segments:
        if o is None or o == own or abs(a[1] - b[1]) > 1e-6:
            continue
        end = max(a[0], b[0])
        if x0 - reach <= end <= x0 + hw and y0 - hw <= a[1] <= y1 + hw:
            return False
    return True


def place_names(ax, d: Mapping, panel: Mapping, x_end: float, r: Mapping, skip: Sequence[str] = ()) -> list[dict]:
    """The names of the panel's point groups, placed as F.name_column places them (beside a point where the place is
    inside the axes, clear of every mark and name, right or left of the point with AMBIG_PT free beyond it; else in the
    column right of the data with a grey leader; the assignment of least cost), with two changes: the names are
    group_text's, and a name above or below right of its point also keeps AMBIG_ABOVE_PT left of it free of other
    points' marks. The groups all of whose points are in `skip` (keyed_keys) get no name; their marks stay obstacles.
    Returns per named group {keys, place, box (display px), w_in}."""
    fig = ax.figure
    rend = fig.canvas.get_renderer()
    px = fig.dpi / 72.0
    to_pt = 1.0 / px
    pts = d["points"]
    groups = F.name_groups(d, panel["keys"])
    marks = F._marks(ax, d, panel, r, groups)
    bb = ax.get_window_extent(rend)
    inside = (bb.x0 + 0.5 * px, bb.y0 + 0.5 * px, bb.x1 - 0.5 * px, bb.y1 - 0.5 * px)
    tr = ax.transData.transform
    items = []
    for g in groups:
        k = g[0]
        if set(g) <= set(skip):                     # keyed, not named
            continue
        x, y = (0.0, 0.0) if k == REF else (pts[k]["dr"]["median"], pts[k]["dw"]["median"])
        t = style.direct_label(ax, k, x, y, text=group_text(g), dx=0.0, dy=0.0, ha="left", va="bottom")
        t.set_multialignment("left")
        t._sublet_role = "name"
        t._sublet_keys = tuple(g)
        tb = t.get_window_extent(rend)
        rad = max(0.5 * (style.policy(q).markersize + style.MARKER_EDGE_PT) for q in g) * px
        own = tuple(g)
        cands = []
        for place, box in F._place_boxes(tuple(tr((x, y))), rad, marks.footprint(own), tb.width, tb.height,
                                         F.NAME_GAP_PT * px).items():
            if not (box[0] >= inside[0] and box[1] >= inside[1] and box[2] <= inside[2] and box[3] <= inside[3]):
                continue
            if not F._box_free(box, marks, F.NAME_CLEAR_PT * px):
                continue
            if place in ("right", "left"):
                reach = F.AMBIG_PT * px
                wide = (box[0], box[1], box[2] + reach, box[3]) if place == "right" else \
                    (box[0] - reach, box[1], box[2], box[3])
                if not F._box_free(wide, marks, 0.0, skip=own):
                    continue
            elif not (_left_free(box, marks, own, AMBIG_ABOVE_PT * px)
                      and _nearest_own(box, marks, own, NEAREST_FACTOR)):
                continue
            cands.append((place, box))
        items.append({"keys": own, "x": x, "y": y, "text": t, "w": tb.width, "h": tb.height, "rad": rad,
                      "options": cands[:MAX_PLACES] + [(F.COLUMN, None)]})
    cut = {c["key"] for c in F.clipped(d) if c["axis"] == "dr" and c["end"] == "hi"}
    x_col = tr((x_end, 0.0))[0] + F.LABEL_GAP_PT * px
    best = None
    combos = sorted(itertools.product(*[range(len(it["options"])) for it in items]),
                    key=lambda c: (sum(F.PLACE_COST[it["options"][j][0]] for it, j in zip(items, c)), c))
    for combo in combos:
        cost = sum(F.PLACE_COST[it["options"][j][0]] for it, j in zip(items, combo))
        if best is not None and cost > best[0]:
            break
        direct = [(i, items[i]["options"][j][1]) for i, j in enumerate(combo)
                  if items[i]["options"][j][0] != F.COLUMN]
        if any(F._boxes_meet(a, b, F.NAME_SEP_PT * px) for (_, a), (_, b) in itertools.combinations(direct, 2)):
            continue
        col = [i for i, j in enumerate(combo) if items[i]["options"][j][0] == F.COLUMN]
        placed = F._column(items, col, x_col, inside, cut, marks, [b for _, b in direct], px)
        if placed is None:
            continue
        boxes, unclear = placed
        if best is None or unclear < best[2]:
            best = (cost, combo, unclear, boxes)
        if unclear == 0:
            break
    if best is None:
        raise style.StyleError(f"{NAME} ({panel['letter']}): no place for the names")
    _, combo, unclear, boxes = best
    if unclear:
        raise style.StyleError(f"{NAME} ({panel['letter']}): {unclear} leader(s) not clear of the marks")
    inv = ax.transData.inverted()
    out = []
    for i, (it, j) in enumerate(zip(items, combo)):
        place, box = it["options"][j]
        t, (x, y) = it["text"], (it["x"], it["y"])
        p = tr((x, y))
        if place == F.COLUMN:
            box = boxes[i]
        t.xyann = ((box[0] - p[0]) * to_pt, (box[1] - p[1]) * to_pt)
        t._sublet_place = place
        out.append({"keys": list(it["keys"]), "place": place, "box": [float(v) for v in box],
                    "w_in": it["w"] / fig.dpi})
        if place != F.COLUMN:
            continue
        tip = tr((x, y))[1]
        t._sublet_at_arrow = bool(set(it["keys"]) & cut) and box[1] <= tip <= box[3]
        if t._sublet_at_arrow:                       # its clip arrow points at its line: no leader beside it
            continue
        start = inv.transform((box[0] - 1.5 * px, 0.5 * (box[1] + box[3])))
        ld = ax.annotate("", xy=(x, y), xytext=tuple(start), textcoords="data",
                         arrowprops=dict(arrowstyle="-", color=F.LEADER_GREY, linewidth=F.LEADER_PT, shrinkA=0.0,
                                         shrinkB=(it["rad"] + 0.8 * px) * to_pt), zorder=style.Z_REFERENCE + 0.2)
        ld._sublet_role = "leader"
    return out


def keyed_keys(data: Mapping, panel: Mapping) -> list[str]:
    """The points of a KEYED panel that the key names: the ends of its arrows, each base followed by its transplants
    (data["arrows"] order); [] for a panel whose points are all named."""
    if panel["letter"] not in KEYED:
        return []
    out: list[str] = []
    for a, b in data["arrows"]:
        if a in panel["keys"] and b in panel["keys"]:
            out += [k for k in (a, b) if k not in out]
    return out


def draw_key(ax, keys: Sequence[str], x_end: float, names: Sequence[Mapping]):
    """The key of a KEYED panel: markers only, one entry per line, top left at the name column (LABEL_GAP_PT right
    of the x spine's end `x_end`) and the axes top; StyleError unless it lies inside the axes and keeps NAME_SEP_PT
    from the panel's names. Returns the key's box (display px)."""
    fig = ax.figure
    rend = fig.canvas.get_renderer()
    px = fig.dpi / 72.0
    bb = ax.get_window_extent(rend)
    x = ax.transData.transform((x_end, 0.0))[0] + F.LABEL_GAP_PT * px
    kws = [style.policy_kwargs(k, lines=False) for k in keys]       # in `keys`' order (base, then its transplants)
    leg = ax.legend([Line2D([], [], **kw) for kw in kws], [kw["label"] for kw in kws], loc="upper left",
                    bbox_to_anchor=((x - bb.x0) / bb.width, 1.0), bbox_transform=ax.transAxes, frameon=False,
                    borderaxespad=0.0, borderpad=0.0, handlelength=KEY_HANDLE_EM, handletextpad=0.5)
    leg._sublet_role = "key"
    kb = leg.get_window_extent(rend)
    box = (kb.x0, kb.y0, kb.x1, kb.y1)
    if box[2] > bb.x1 + 1e-6 or box[1] < bb.y0 - 1e-6:
        raise style.StyleError(f"{NAME}: the key of panel {ax._sublet_letter} reaches beyond its axes")
    if any(F._boxes_meet(box, n["box"], F.NAME_SEP_PT * px) for n in names):
        raise style.StyleError(f"{NAME}: the key of panel {ax._sublet_letter} meets a name")
    return box


def column_widths(fig, view: Mapping) -> list[float]:
    """Pass 1: each panel's name column as wide as its widest name (the frozen rule)."""
    return [max(text_width_in(fig, group_text(g)) for g in F.name_groups(view, p["keys"])) + KEY_SPARE_IN
            * bool(keyed_keys(view, p)) for p in view["panels"]]


def draw_with(data: Mapping, widths_lab: Sequence[float]) -> tuple[Any, list, list]:
    """The figure with name columns `widths_lab` (in): (fig, the placed names per panel, each panel's x spine end in
    display px)."""
    fig = style.new_figure(NAME)
    lab = data["labels"]
    view = names_view(data)
    panels = view["panels"]
    rs = F.ranges(view)
    h_pt = (fig.get_size_inches()[1] - style.MARGIN_BOTTOM - style.MARGIN_TOP) * style.BP_PER_IN
    yts = [F.y_ticks(r, h_pt) for r in rs]
    left = [style.ytick_reserve(fig, [style.PLAIN(v) for v in yt], ylabel=True) for yt in yts]
    avail = style.W2 - sum(left) - style.MARGIN_RIGHT
    col = [w + (F.LABEL_GAP_PT + F.LABEL_RIGHT_PT) / 72.0 for w in widths_lab]
    data_ws = [(avail - sum(col)) * s for s in DATA_SHARE]
    if min(data_ws) < 1.0:
        raise style.StyleError(f"{NAME}: {min(data_ws):.2f} in left for a panel's data")
    widths = [w + c for w, c in zip(data_ws, col)]
    axes = style.panel_row(fig, widths, sharey=[False] * len(panels), left=left)
    for ax, p, r, yt, c, data_w in zip(axes, panels, rs, yts, col, data_ws):
        (x0, x1), yr = r["x"], r["y"]
        frac = c / (data_w + c)
        ax.set_xlim(x0, x1 + (x1 - x0) * frac / (1.0 - frac))
        if r["symlog"]:
            ax.set_yscale("symlog", linthresh=r["symlog"], linscale=F.LINSCALE)
            ax.yaxis.set_minor_locator(NullLocator())
        ax.set_ylim(*yr)
        F._tick_room(ax, yt, h_pt)
        _top_room(ax, TOP_ROOM_PT.get(p["letter"], 0.0))
        ax.spines["bottom"].set_bounds(x0, x1)
        ax.xaxis.set_major_locator(FixedLocator(F._steps(x0, x1, F.X_STEPS)))
        ax.xaxis.set_major_formatter(style.PLAIN)
        ax.yaxis.set_major_locator(FixedLocator(yt))
        ax.yaxis.set_major_formatter(style.PLAIN)
        (hz,) = ax.plot([x0, x1], [0.0, 0.0], color=style.REFERENCE_GREY, linewidth=style.REFERENCE_PT,
                        zorder=style.Z_REFERENCE, label="_nolegend_")
        hz._sublet_role = "reference"
        (ln,) = ax.plot([0.0, 0.0], list(yr), color=style.REFERENCE_GREY, linewidth=style.REFERENCE_PT,
                        zorder=style.Z_REFERENCE, label="_nolegend_")
        ln._sublet_role = "reference"
        for a, b in view["arrows"]:
            if a in p["keys"] and b in p["keys"]:
                pa, pb = view["points"][a], view["points"][b]
                ar = style.arrow(ax, (pa["dr"]["median"], pa["dw"]["median"]),
                                 (pb["dr"]["median"], pb["dw"]["median"]), color=style.policy(a).label_color,
                                 shrinkA=3.5, shrinkB=arrow_shrink_pt(b))
                ar._sublet_role = "arrow"
                ar._sublet_ends = (a, b)
        style.scatter_policy(ax, REF, [0.0], [0.0])
        F.draw_points(ax, view, p["keys"], (x0, x1), yr)
        ax.set_xlabel(lab["x"])
        ax.xaxis.label.set_x(0.5 * (1.0 - frac))
    for ax in axes:
        ax.set_ylabel(lab["y"])
    align_baselines([ax.xaxis.label for ax in axes])
    placed, ends = [], []
    for ax, p, r in zip(axes, panels, rs):
        ax._sublet_letter = p["letter"]
        keyed = keyed_keys(view, p)
        names = place_names(ax, view, p, r["x"][1], r, skip=keyed)
        if keyed:
            kb = draw_key(ax, keyed, r["x"][1], names)
            names = names + [{"keys": keyed, "place": "key", "box": [float(v) for v in kb],
                              "w_in": (kb[2] - kb[0]) / fig.dpi}]
        placed.append(names)
        ends.append(float(ax.transData.transform((r["x"][1], 0.0))[0]))
    letters = style.panel_letters(axes)
    for ax, letter, p in zip(axes, letters, panels):
        L.caption_title(ax, letter, p["title"])
    fig._sublet_names = placed                      # per panel the placed names and the key (tests)
    fig._sublet_columns_in = list(widths_lab)
    return fig, placed, ends


def draw(data: Mapping) -> Any:
    """Two passes: the first with each name column as wide as the panel's widest name (the frozen rule); the second
    with each column as wide as the names placed in it or reaching past the data's right end in the first need, the
    width so saved given to the panels' data (DATA_SHARE). Every name is placed in both (StyleError otherwise)."""
    fig0 = style.new_figure(NAME)
    first = column_widths(fig0, names_view(data))
    fig, placed, ends = draw_with(data, first)
    px = fig.dpi
    need_in = []
    for names, end, w0 in zip(placed, ends, first):
        reach = [(n["box"][2] - end) / px - F.LABEL_GAP_PT / 72.0 for n in names]
        need_in.append(min(w0, max([0.0] + reach)))
    if need_in == first:
        return fig
    fig2, placed2, _ = draw_with(data, need_in)
    for ax, names in zip([a for a in fig2.axes if getattr(a, "_sublet_rect_in", None)], placed2):
        right = ax.get_window_extent(fig2.canvas.get_renderer()).x1
        if any(n["box"][2] > right + 1e-6 for n in names):
            return fig                              # a name reaches beyond its axes: the first pass stands
    return fig2


def main(argv: Sequence[str] | None = None) -> dict:
    return A.main(NAME, build, draw, argv, after=None, doc=__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
