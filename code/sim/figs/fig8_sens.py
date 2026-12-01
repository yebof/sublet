"""Fig. 8 (figure name fig8sens): Sublet's one-parameter sensitivity on the confirmation weeks, the ten assumptions of
widest range as a one-column tornado.

Claims: none of its own. Every number is read from versioned result files: the registered analysis of X3's S1 v2,
code/sim/out/s1v2/analysis.json (RUN_INPUTS; sublet/experiments/ms7_sens_analysis.py, frozen by its sha256: each
setting's median saving of Sublet over its all-fallback cost and the weeks in which Sublet costs less than both Greedy,
back-off and RetroRenting-style, each row's lo, hi and span), and the supplementary figure's extract code/sim/out/figs/
sf_s1_v2.json (the rows' labels and the settings at each bar's end as Supplement Fig. S-sf_s1_v2 prints them). The
extract must be the one made from this analysis (its meta.inputs_sha256 records the analysis's sha256; StyleError
otherwise: a stale extract), and every number the two share must agree (StyleError naming the row or setting). A
non-reduced analysis must be the registered one on full runs (ms7_x3_lib.check_registered). The statistics are
descriptive (medians over the weeks; the weeks are rotations of one series); no p-value.

Figure (W1 x 1.95 in, one panel). Rows: the N_ROWS rows of largest span (the sweep's 28 rows; ties in the register's
order), the widest at the top, each labeled with its name (black) and its default setting in parentheses (grey;
sf_s1_v2's rows.<row>.default.label, DEFAULT_TEXTS where this figure's wording departs). Per row a bar from the lowest
to the highest median saving over the row's settings and the default (the analysis's rows.<row>.lo and .hi) in
Sublet's blue at BAR_ALPHA flattened on white (opaque, so that the reference lines pass behind it), without an edge;
a grey tick (TICK_H, a little taller than the bar) at the default point's median saving; and each setting a Sublet marker at its median
saving (the settings at the bar's ends, which the end labels name, at the registry's size; the interior settings
smaller, INTERIOR_PT, so that the rows with many settings, the load rate and the lease and transfer prices, read as
two labeled ends and their interior) in one of three states by the weeks in which Sublet's cost is below both baselines' (vs_pair.weeks_hold of
n_weeks): filled in every week, half-filled (left half) in some, open in none. Each marker sits on a white halo
HALO_PT wide, drawn marker by marker (the filled ones first, then the half-filled, then the open), so that touching
markers stay apart and no state hides under a neighbor; the interior markers are drawn
first, the end markers on top. The non-default settings at the bar's ends are labeled in
Sublet's blue, END_GAP_PT outside the bar (sf_s1_v2's lo_text and hi_text); an end at the default has no label (the
row label gives the default), except a low end label that outside its bar would need the window to start left of
WINDOW_LO: it sits inside the bar, END_GAP_PT right of its marker ("WAN 1 Gb/s", "rho = 16"), where the opaque bar
hides the zero line. The row labels sit in a column left of the data, which has no y spine. A dashed grey line at the
default point's median saving, labeled "Default <v>%", and the all-fallback level at 0 (#4D4D4D), labeled
"All-fallback", both behind the bars and labeled above the axes. The three marker states are keyed under the title
"Cheaper than both baselines in:" (two lines, grey; the entries dark grey) KEY_PAD_PT right of the zero line, where the
bottom rows are empty between 0 and about 29 %, each entry and the title's last line midway between two rows' centers
(so that no entry reads as a row's value). x "Median saving over
all-fallback (%)", ticks every TICK_STEP (the two negative settings, -10.9 and -8.4 %, read against -10). Wording
that departs from the supplement's (ROW_LABELS, END_TEXTS, DEFAULT_TEXTS; the extract keeps both): "Lease price
alpha", "Protected price alpha_p", "Load rate" (each scenario is a load bandwidth), "Smoothing" with "5 min", "60 min"
and the default "15 min". The script asserts that the open settings are
exactly the four at which Sublet loses every week (OPEN_REQUIRED: alpha = 0.6, alpha_p = 0.6, rho = 16 and cold
loads over a 1-Gb/s WAN), the open ends of the caption.

Layout (layout(), stored in the extract, so a redraw is exact): the left reserve is the widest row label with its
default at TICK_PT, OUTER_IN and ROW_PAD_PT; the x window is the narrowest that holds, at the largest common scale (pt
per percentage point) that fits the axes' width (a bisection), every end label outside its bar EDGE_CLEAR_PT inside
the axes, every marker DATA_CLEAR_PT inside and the two reference labels; the low end labels go inside their bars as
above (one at a time, the one reaching furthest left first, rescaled after each, until none more must; an inside
label must end INSIDE_CLEAR_PT before the bar's next marker, StyleError otherwise). As specified, the x axis ran from
-15 to 70 %; the window is about -13 to 76 % (the high end label "0.2" needs the right end; departure, recorded in the
extract's layout.rule). draw() refuses a key that comes within KEY_CLEAR_PT of a text, a marker, a bar or the zero
line.

Run files: none. The extract code/sim/out/figs/fig8sens.json carries every plotted number, the values the text may
quote (labels.values) and a caption draft (labels.caption, every number read from the inputs). Inputs are read through
figs.inputs (SUBLET_FIGS_IN_ROOT redirects them to another tree); a missing input stops the build with exit code 2
and the file named (figs/rebuild.py lists the figure as pending while its run input is missing). Data from a reduced
(smoke) run is never written into paper/ or code/sim/out/ (it stops unless SUBLET_FIGS_PDF_DIR and SUBLET_FIGS_OUT_DIR
both point elsewhere). Run from code/sim: python -m figs.fig8_sens [--from-extract [JSON]] (figs.common.cli).
"""
from __future__ import annotations

import math
import sys
from typing import Any, Mapping, Sequence

from matplotlib.colors import to_rgba
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from matplotlib.ticker import FixedLocator
from matplotlib.transforms import ScaledTranslation, blended_transform_factory

from figs import style
from figs.common import MissingKey, align_baselines, cli, need, text_width_in
from figs.inputs import Inputs
from figs.supp import ms7_x3_lib as X

NAME = "fig8sens"
ANALYSIS = "code/sim/out/s1v2/analysis.json"
EXTRACT = "code/sim/out/figs/sf_s1_v2.json"
RUN_INPUTS = (ANALYSIS,)              # the MS7 run output this figure needs (figs/rebuild.py's MS9_RUN_INPUTS)
INPUTS = (EXTRACT,) + RUN_INPUTS
KEYS = style.FIGURE_POLICIES[NAME]
KEY = "sublet_v2"
SUPP = "sf_s1_v2"                     # the supplementary figure whose rows and end labels this one draws
N_ROWS = 10                           # the rows of widest span (twelve at 2.25 in crowded the interior settings; the
#                                       ten keep every row with a setting at which Sublet loses every week)
DEFAULT = "default"
OPEN_REQUIRED = ("alpha06", "alphap06", "fee16", "scen_cold_wan_1gbps")   # Sublet loses every week (the open ends):
#                                       exactly the drawn settings with weeks_hold = 0
STATES = ("every", "some", "none")    # a setting's weeks below both baselines: all, one to n_weeks - 1, none
TIE = 1e-9                            # two numbers of the analysis and the extract agree within this
BAR_H = 0.56                          # a bar's height in rows
TICK_H = BAR_H + 0.18                 # the default's tick on each bar, this tall in rows: it shows above and below a
#                                       marker at the default (alpha_p = 1.0)
BAR_ALPHA = style.BAND_ALPHA          # the bars in Sublet's blue at this alpha flattened on white (opaque), no edge
INTERIOR_PT = 2.6                     # an interior setting's marker (pt; the ends' at style.SUBLET_MARKER_PT)
INTERIOR_EDGE_PT = 0.5                # ... and its edge
HALO_PT = 0.45                        # each marker on a white halo this much wider than its edge on every side
END_GAP_PT = 4.5                      # an end label this far outside its bar's end (sf_s1: 2.2 pt clear of a 4-pt
#                                       marker's edge)
EDGE_CLEAR_PT = 2.0                   # ... and at least this far inside the axes' sides
DATA_CLEAR_PT = 4.0                   # every marker's center at least this far inside the axes' sides
WINDOW_LO = -15.0                     # a low end label that outside its bar would need the window to start left of
#                                       this (%) sits inside its bar, END_GAP_PT right of its marker
INSIDE_CLEAR_PT = 2.0                 # an inside label ends at least this far left of the next marker's edge
ROW_PAD_PT = 4.0                      # a row label ends this far left of the axes (no y spine)
SYMBOL_GAP_PT = 1.9                   # a split row label's words end this far left of its symbol's box, as the PDF
#                                       printed the mixed label (pdftotext's word boxes 1.9 pt apart)
DEFAULT_GAP_PT = SYMBOL_GAP_PT        # ... and its name this far left of its default "(<setting>)"
OUTER_IN = 0.04                       # the widest row label starts this far right of the page's left edge
TOP_IN = 0.115                        # above the axes: the reference labels (no panel letter: one panel); MARGIN_TOP
#                                       less 0.005 in, so that the rows' pitch clears the mathtext row labels' boxes
Y_PAD = 0.0                           # the y range this many rows beyond the first and last rows' half pitch
TICK_STEP = 10.0                      # x ticks at the multiples of this inside the window
REF_LABEL_PT = 1.5                    # the reference labels' baseline this far above the axes' top
FALLBACK_COLOR = "#4D4D4D"            # the all-fallback level
FALLBACK_PT = 0.75
DEFAULT_COLOR = style.THEORY_GREY     # the default point's median saving, dashed, and its tick on each bar
DEFAULT_PT = 0.75
DEFAULT_DASH = (4.0, 2.7)             # its dash pattern, in line widths (3 pt on, 2 pt off)
DEFAULT_TEXT_COLOR = style.THEORY_LABEL_GREY   # a row's default setting in its label
END_COLOR = style.readable_on_white(style.policy("sublet_v2").color)   # the end labels, as Fig. 3(c)'s annotations
KEY_COLOR = "#555555"                 # the key's entries; its title in DEFAULT_TEXT_COLOR
KEY_PAD_PT = 3.0                      # the key's left end this far right of the zero line
KEY_TEXTPAD_PT = 2.4                  # an entry's text this far right of its marker's right end
KEY_TITLE_PITCH = 0.8                 # the title's lines this many rows apart (its last midway between two rows)
KEY_CLEAR_PT = 1.0                    # every piece of the key this far from every other text, marker and bar
SCALE_ITER = 80
LABELS = {
    "x": "Median saving over all-fallback (%)",
    "every": "every week",
    "some": "some weeks",
    "none": "no week",
    "key_title": ["Cheaper than", "both in:"],   # two lines, short: longer ones reach the rows' end labels (the
    #                                            caption names both baselines)
    "default": "Default {v:.1f}%",
    "fallback": "All-fallback",
}
# This figure's wording where it departs from Supplement Fig. S-sf_s1_v2's (the extract keeps both): a word for the two
# Greek rows, the load scenarios as what they set (a load bandwidth: s1.SCENARIOS; "Load scenario" with its default
# would widen the label column by 14 pt), and the smoothing window's unit on its settings and its default (as the
# slow-loop row has them). The catalog's high end keeps the supplement's "L 235B": "235B on 4 GPUs" set the window's
# right end and, with the defaults in the labels, left no room for the key.
ROW_LABELS = {"alpha": "Lease price $\\alpha$", "alpha_p": "Protected price $\\alpha_p$", "smoothing": "Smoothing",
              "load_scenario": "Load rate"}
END_TEXTS = {"smooth5": "5 min", "smooth60": "60 min"}
DEFAULT_TEXTS = {"smoothing": "15 min"}
CAPTION = (
    "Sublet's median saving over all-fallback on {n_weeks} confirmation weeks as one assumption varies, for the "
    "{n_rows_word} of widest range. Bars: the range over the settings; circles: the settings (small: interior ones), filled, "
    "half-filled or open when Sublet costs less than both greedy renting with back-off and RetroRenting-style in every, some or no "
    "week; grey tick and dashed line: the default, its setting in parentheses.")
NUMBER_WORDS = {12: "twelve", 10: "ten", 8: "eight"}


class MissingInput(SystemExit):
    """A required input file is missing (exit code 2, the file named)."""


# ---------------------------------------------------------------------------------------------------------------
# data
def _load(inp: Inputs, name: str) -> Any:
    try:
        return X.load(inp, name, script=NAME, run_inputs=RUN_INPUTS)
    except X.MissingInput as err:
        raise MissingInput(err.code) from None


def _agree(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) <= TIE * (1.0 + abs(float(a)))


def _saving(ana: Mapping, point: str):
    return need(ana, "points", point, "by_tag", "Sublet", "median_saving_pct", what=ANALYSIS)


def rows_of(ana: Mapping, sup: Mapping) -> list[dict]:
    """The N_ROWS rows of largest span (the analysis's rows.<row>.span; ties in sf_s1_v2's register order), widest
    first: id, label, the default setting's text, lo, hi, span, the end texts (none at the default), and per setting its median saving, weeks_hold, n_weeks and whether
    it holds in every week; each number checked against sf_s1_v2's extract."""
    srows = need(sup, "rows", what=EXTRACT)
    arows = need(ana, "rows", what=ANALYSIS)
    missing = sorted(set(srows) ^ set(arows))
    if missing:
        raise style.StyleError(f"[{NAME}] {EXTRACT} and {ANALYSIS} have different rows: {missing}")
    order = sorted(srows, key=lambda r: (-float(arows[r].get("span") or 0.0), int(srows[r].get("order", 0))))
    out = []
    for rid in order[:N_ROWS]:
        a, s = arows[rid], srows[rid]
        for f in ("lo", "hi", "span"):
            if not _agree(a.get(f), s.get(f)):
                raise style.StyleError(f"[{NAME}] row {rid}: {f} {a.get(f)} in {ANALYSIS}, {s.get(f)} in {EXTRACT} "
                                       f"(a stale {SUPP}.json)")
        spts = {p["name"]: p for p in s.get("points") or []}
        if list(spts) != list(need(a, "points", what=f"{ANALYSIS} rows.{rid}")):
            raise style.StyleError(f"[{NAME}] row {rid}: the settings differ between {ANALYSIS} and {EXTRACT}")
        points = []
        for n in a["points"]:
            vp = need(ana, "points", n, "vs_pair", what=ANALYSIS)
            nw, wh = int(vp.get("n_weeks") or 0), int(vp.get("weeks_hold") or 0)
            p = {"name": n, "setting": END_TEXTS.get(n, spts[n].get("end_text")), "median": _saving(ana, n),
                 "weeks_hold": wh, "n_weeks": nw, "holds": bool(nw > 0 and wh == nw),
                 "state": "every" if nw > 0 and wh == nw else ("none" if wh == 0 else "some")}
            if not _agree(p["median"], spts[n].get("median")) or p["holds"] != bool(spts[n].get("holds")):
                raise style.StyleError(f"[{NAME}] setting {n}: median or holds differ between {ANALYSIS} and "
                                       f"{EXTRACT} (a stale {SUPP}.json)")
            points.append(p)
        if a.get("lo") is None or a.get("hi") is None:
            raise MissingKey(f"{ANALYSIS}: rows.{rid} has no lo or hi")
        label = need(s, "label", what=f"{EXTRACT} rows.{rid}")
        dlabel = need(s, "default", "label", what=f"{EXTRACT} rows.{rid}")
        if not _agree(need(s, "default", "median", what=f"{EXTRACT} rows.{rid}"), _saving(ana, DEFAULT)):
            raise style.StyleError(f"[{NAME}] row {rid}: the default's saving differs between {ANALYSIS} and "
                                   f"{EXTRACT} (a stale {SUPP}.json)")
        lo_p, hi_p = a.get("lo_point"), a.get("hi_point")

        def end_text(pt, text):                  # an end at the default has no label: the row label gives it
            return None if pt == DEFAULT or not text else END_TEXTS.get(pt, text)

        out.append({"id": rid, "label": ROW_LABELS.get(rid, label), "label_supp": label,
                    "default_text": DEFAULT_TEXTS.get(rid, dlabel), "default_text_supp": dlabel,
                    "lo": float(a["lo"]), "hi": float(a["hi"]), "span": float(a["span"]),
                    "lo_text": end_text(lo_p, s.get("lo_text")), "hi_text": end_text(hi_p, s.get("hi_text")),
                    "lo_text_supp": s.get("lo_text"), "hi_text_supp": s.get("hi_text"), "lo_point": lo_p,
                    "hi_point": hi_p, "points": points})
    return out


def build(inp: Inputs) -> dict:
    ext = _load(inp, EXTRACT)
    ana = _load(inp, ANALYSIS)
    if ext.get("figure") != SUPP:
        raise style.StyleError(f"[{NAME}] {EXTRACT} is the extract of {ext.get('figure')!r}, not {SUPP!r}")
    sup = need(ext, "data", what=EXTRACT)
    prov = X.provenance(ana, ANALYSIS)
    X.check_registered(prov, NAME)
    sha = X.sha256_of(inp, ANALYSIS)
    rec = (need(sup, "meta", what=EXTRACT).get("inputs_sha256") or {}).get(ANALYSIS)
    if rec != sha:
        raise style.StyleError(f"[{NAME}] {EXTRACT} was not made from this {ANALYSIS} (sha256 {sha[:12]} against the "
                               f"extract's record {str(rec)[:12]}): rerun figs/supp/sf_s1_v2.py (a stale extract)")
    weeks = [str(w) for w in need(ana, "weeks", what=ANALYSIS)]
    dflt = _saving(ana, DEFAULT)
    if not _agree(dflt, sup.get("default_saving_pct")):
        raise style.StyleError(f"[{NAME}] the default point's saving differs between {ANALYSIS} and {EXTRACT}")
    rows = rows_of(ana, sup)
    opened = [p["name"] for r in rows for p in r["points"] if p["state"] == "none"]
    if sorted(opened) != sorted(OPEN_REQUIRED):
        raise style.StyleError(f"[{NAME}] the open settings (Sublet below both baselines in no week) are {opened}, "
                               f"not the four at which the text says Sublet loses every week {list(OPEN_REQUIRED)}")
    every = [r for r in need(ana, "rows", what=ANALYSIS).values() if r.get("span") is not None]
    rest = sorted((float(r["span"]) for r in every), reverse=True)[N_ROWS:]
    data = {"rows": rows, "default_saving_pct": dflt, "weeks": weeks,
            "meta": {"reduced": bool(prov["reduced"] or (sup.get("meta") or {}).get("reduced")),
                     "git_revision": prov["git_revision"], "analysis": prov,
                     "inputs_sha256": {EXTRACT: X.sha256_of(inp, EXTRACT), ANALYSIS: sha},
                     "rows_in_analysis": len(every)},
            "labels": dict(LABELS)}
    data["labels"]["values"] = values(data, rest)
    data["layout"] = layout(data)
    data["labels"]["caption"] = caption(data)
    return data


def values(d: Mapping, rest: Sequence[float]) -> dict:
    """The counts and values that the caption and Section VII may quote (candidate \\val entries)."""
    pts = [(r, p) for r in d["rows"] for p in r["points"]]
    marks = {st: [{"row": r["id"], "point": p["name"], "setting": p["setting"], "median_saving_pct": p["median"],
                   "weeks_hold": p["weeks_hold"], "n_weeks": p["n_weeks"]} for r, p in pts if p["state"] == st]
             for st in ("some", "none")}
    return {"n_rows": len(d["rows"]), "n_rows_all": d["meta"]["rows_in_analysis"], "n_weeks": len(d["weeks"]),
            "weeks": X.week_list(d["weeks"]), "default_saving_pct": d["default_saving_pct"],
            "n_points": len(pts), "n_hold": sum(1 for _, p in pts if p["state"] == "every"),
            "n_some": len(marks["some"]), "some": marks["some"], "n_none": len(marks["none"]), "none": marks["none"],
            "lose_every_week": [o["point"] for o in marks["none"]],
            "spans": {r["id"]: r["span"] for r in d["rows"]},
            "defaults": {r["id"]: r["default_text"] for r in d["rows"]},
            "min_span_drawn": min(r["span"] for r in d["rows"]),
            "max_span_left_out": max(rest) if rest else None,
            "saving_lo": min(r["lo"] for r in d["rows"]), "saving_hi": max(r["hi"] for r in d["rows"])}


def caption(d: Mapping) -> str:
    v = d["labels"]["values"]
    return CAPTION.format(n_weeks=v["n_weeks"], n_rows_word=NUMBER_WORDS.get(v["n_rows"], str(v["n_rows"])),
                          default=float(d["default_saving_pct"]))


# ---------------------------------------------------------------------------------------------------------------
# layout and drawing
def _w_pt(fig, text: str) -> float:
    return text_width_in(fig, text) * style.BP_PER_IN


def marker_kwargs(state: str, interior: bool = False) -> dict:
    """Sublet's marker for a setting: filled (Sublet below both baselines in every week), half-filled, left half in
    Sublet's blue (in some weeks), open (in no week); an interior setting's smaller (INTERIOR_PT)."""
    kw = style.policy_kwargs(KEY, lines=False, label=False)
    if interior:
        kw.update(markersize=INTERIOR_PT, markeredgewidth=INTERIOR_EDGE_PT)
    if state == "some":
        kw.update(fillstyle="left", markerfacecoloralt="white")
    elif state == "none":
        kw.update(markerfacecolor="white")
    return kw


def halo_kwargs(interior: bool = False) -> dict:
    """The white disc under a marker: HALO_PT beyond its edge on every side, no edge of its own."""
    kw = marker_kwargs("every", interior)
    size = float(kw["markersize"]) + float(kw["markeredgewidth"]) + 2.0 * HALO_PT
    kw.update(markersize=size, markerfacecolor="white", markeredgecolor="white", markeredgewidth=0.0)
    return kw


def constraints(fig, data: Mapping, inside: Sequence[str] = ()) -> dict:
    """What the x window must hold at a scale s (pt per percentage point), as (value, pt) pairs: 'L' a left end at or
    below value * s - pt, 'R' a right end at or above value * s + pt. A low end label inside its bar (`inside`) asks
    nothing of the window."""
    L, R = [], []
    for r in data["rows"]:
        if r["lo_text"] and r["id"] not in inside:
            L.append((r["lo"], _w_pt(fig, r["lo_text"]) + END_GAP_PT + EDGE_CLEAR_PT))
        if r["hi_text"]:
            R.append((r["hi"], _w_pt(fig, r["hi_text"]) + END_GAP_PT + EDGE_CLEAR_PT))
        for v in [r["lo"], r["hi"]] + [p["median"] for p in r["points"]]:
            L.append((v, DATA_CLEAR_PT))
            R.append((v, DATA_CLEAR_PT))
    dflt = float(data["default_saving_pct"])
    for v, text in ((dflt, data["labels"]["default"].format(v=dflt)), (0.0, data["labels"]["fallback"])):
        L.append((v, 0.5 * _w_pt(fig, text)))
        R.append((v, 0.5 * _w_pt(fig, text)))
    return {"L": L, "R": R}


def _window_pt(c: Mapping, s: float) -> tuple[float, float]:
    return min(v * s - d for v, d in c["L"]), max(v * s + d for v, d in c["R"])


def _scale(c: Mapping, avail: float) -> float:
    """The largest scale (pt per percentage point) whose window fits `avail` pt (a bisection)."""
    lo, hi = 1e-3, 1e3
    if _window_pt(c, lo)[1] - _window_pt(c, lo)[0] > avail:
        raise style.StyleError(f"[{NAME}] the end labels do not fit the axes' width at any scale")
    for _ in range(SCALE_ITER):
        m = math.sqrt(lo * hi)
        a, b = _window_pt(c, m)
        lo, hi = (m, hi) if b - a <= avail else (lo, m)
    return lo


def _next_ink(r: Mapping) -> float:
    """The value (%) of the row's next marker right of its low end (its high end if it has none)."""
    right = [p["median"] for p in r["points"] if p["median"] > r["lo"] + 1e-9]
    return min(right) if right else r["hi"]


def layout(data: Mapping) -> dict:
    """The left reserve, the low end labels set inside their bars, the common scale (the largest whose window fits the
    axes' width), the x window and ticks, the y limits and the key's lines. A low end label goes inside its bar when,
    outside it, it would need the window to start left of WINDOW_LO at the scale reached so far (repeated until no
    further label needs to; the one reaching furthest left first, one at a time); an inside label must end
    INSIDE_CLEAR_PT before the next marker."""
    fig = style.new_figure(NAME)
    W, H = (float(v) for v in fig.get_size_inches())
    res_in = OUTER_IN + max(row_label_width_in(fig, r) for r in data["rows"]) + ROW_PAD_PT / style.BP_PER_IN
    avail = (W - style.MARGIN_RIGHT - res_in) * style.BP_PER_IN
    inside: list[str] = []
    for _ in range(len(data["rows"]) + 1):
        s = _scale(constraints(fig, data, inside), avail)
        reach = {r["id"]: r["lo"] - (_w_pt(fig, r["lo_text"]) + END_GAP_PT + EDGE_CLEAR_PT) / s
                 for r in data["rows"] if r["lo_text"] and r["id"] not in inside}
        more = [k for k, v in reach.items() if v < WINDOW_LO]
        if not more:
            break
        inside.append(min(more, key=reach.get))      # the one reaching furthest left, then rescale
    for r in data["rows"]:
        if r["id"] in inside:
            room = (_next_ink(r) - r["lo"]) * s - style.SUBLET_MARKER_PT / 2.0 - INSIDE_CLEAR_PT - END_GAP_PT
            if _w_pt(fig, r["lo_text"]) > room:
                raise style.StyleError(f"[{NAME}] row {r['id']}: the low end label {r['lo_text']!r} fits neither "
                                       f"outside the bar within {WINDOW_LO:g} % nor inside it before the next marker")
    a, b = _window_pt(constraints(fig, data, inside), s)
    extra = avail - (b - a)
    a, b = a - 0.5 * extra, b + 0.5 * extra
    win = [a / s, b / s]
    ticks = [k * TICK_STEP for k in range(math.ceil(win[0] / TICK_STEP), math.floor(win[1] / TICK_STEP) + 1)]
    n = len(data["rows"])
    ntitle = len(data["labels"]["key_title"])
    return {"reserve_in": round(res_in, 6), "top_in": TOP_IN, "scale_pt_per_pp": s, "window": win, "ticks": ticks,
            "ylim": [n - 1 + Y_PAD + 0.5, -Y_PAD - 0.5], "inside": inside,
            "key": {"x_pt": KEY_PAD_PT,
                    "y_title": [n - 1.5 - len(STATES) - k * KEY_TITLE_PITCH for k in range(ntitle)][::-1],
                    "y_entries": [n - 1.5 - len(STATES) + 1 + k for k in range(len(STATES))]},
            "rule": (f"one panel; the x window the narrowest that holds every end label {END_GAP_PT:g} pt outside its "
                     f"bar and {EDGE_CLEAR_PT:g} pt inside the axes, every marker {DATA_CLEAR_PT:g} pt inside and the "
                     f"reference labels, at the largest scale that fits the axes' width; a low end label that "
                     f"outside its bar would need the window to start left of {WINDOW_LO:g} % sits inside the bar, "
                     f"{END_GAP_PT:g} pt right of its marker; no label at an end at the default (the row label "
                     f"gives the default); the key {KEY_PAD_PT:g} pt right of the zero line, its lines between "
                     f"the bottom rows' centers (as specified -15 to 70 %, which the end labels do not fit on the right)")}


def draw_row(ax, y: float, r: Mapping, inside: bool) -> list:
    """One row: the opaque bar, the default's tick on it, the markers on their halos (the interior settings first,
    small, then the ends; each the filled first, then the half-filled, then the open, within a state from left to
    right) and the end labels."""
    p = style.policy(KEY)
    face = tuple(BAR_ALPHA * c + (1.0 - BAR_ALPHA) for c in to_rgba(p.color)[:3])     # flattened on white
    bar = ax.barh(y, r["hi"] - r["lo"], left=r["lo"], height=BAR_H, color=face, edgecolor="none", linewidth=0.0,
                  zorder=style.Z_DATA)
    for pa in bar.patches:
        pa._sublet_row = r["id"]
    dflt = float(ax._sublet_default)
    tick = ax.vlines([dflt], [y - 0.5 * TICK_H], [y + 0.5 * TICK_H], color=DEFAULT_COLOR, linewidth=DEFAULT_PT,
                     zorder=style.Z_DATA + 0.1)
    tick._sublet_role = "default_tick"
    tick._sublet_row = r["id"]
    ends = {r["lo_point"], r["hi_point"]}
    for interior in (True, False):                     # the interior settings first, the ends on top
        for state in STATES:
            for q in sorted((q for q in r["points"] if q["state"] == state and (q["name"] not in ends) == interior),
                            key=lambda q: q["median"]):
                (halo,) = ax.plot([q["median"]], [y], **halo_kwargs(interior))
                halo._sublet_role = "halo"
                (ln,) = ax.plot([q["median"]], [y], **marker_kwargs(state, interior))
                ln._sublet_policy = KEY
                ln._sublet_row = r["id"]
                ln._sublet_state = state
                ln._sublet_point = q["name"]
                ln._sublet_interior = interior
    out = []
    for end, text, ha, sign in (("lo", r["lo_text"], "right", -1.0), ("hi", r["hi_text"], "left", 1.0)):
        if text:
            role = f"end_label:{end}"
            if end == "lo" and inside:                 # inside the bar, right of its marker
                ha, sign, role = "left", 1.0, "end_label:lo_inside"
            off = ScaledTranslation(sign * END_GAP_PT / style.BP_PER_IN, 0.0, ax.figure.dpi_scale_trans)
            t = ax.text(r[end], y, text, transform=ax.transData + off, ha=ha, va="center_baseline",
                        fontsize=style.TICK_PT, color=END_COLOR, zorder=style.Z_THEORY_LABEL)
            t._sublet_role = role
            t._sublet_row = r["id"]
            out.append(t)
    return out


def reference_lines(ax, lay: Mapping, dflt: float) -> tuple:
    """The all-fallback level at 0 and the default's dashed line, each in one piece over the axes' height behind the
    opaque bars (which hide them where an inside end label crosses the zero line)."""
    top, bottom = lay["ylim"][1], lay["ylim"][0]
    zero = ax.vlines([0.0], [top], [bottom], color=FALLBACK_COLOR, linewidth=FALLBACK_PT, zorder=style.Z_REFERENCE)
    zero._sublet_role = "reference:fallback"
    (dl,) = ax.plot([dflt, dflt], [bottom, top], color=DEFAULT_COLOR, linewidth=DEFAULT_PT,
                    linestyle=(0, DEFAULT_DASH), zorder=style.Z_THEORY, label="_nolegend_")
    dl._sublet_role = "reference:default"
    return zero, dl


def label_parts(label: str) -> tuple[str, str]:
    """A row label's words and its trailing symbol ("Protected price", "$\\alpha_p$"), set as two texts: matplotlib
    gives a label that mixes words and mathtext a layout box 0.7 pt taller than the symbol's alone, which the rows'
    pitch does not clear (finalize's overlap check); a label without a trailing symbol is all words."""
    if label.endswith("$") and label.count("$") == 2 and not label.startswith("$"):
        i = label.index("$")
        return label[:i].rstrip(), label[i:]
    return label, ""


def symbol_offset_in(fig, label: str) -> float:
    """How far left of the symbol's right end the words of a split label end: the symbol's width as the PDF sets it
    (matplotlib's vector mathtext at 72 dpi, its width rounded up to whole pt) and SYMBOL_GAP_PT."""
    words, sym = label_parts(label)
    if not sym:
        return 0.0
    w_pt = MathTextParser("path").parse(sym, 72, FontProperties(size=style.TICK_PT))[0]
    return (w_pt + SYMBOL_GAP_PT) / style.BP_PER_IN


def label_width_in(fig, label: str) -> float:
    return text_width_in(fig, label_parts(label)[0]) + symbol_offset_in(fig, label)


def default_part(r: Mapping) -> str:
    return f"({r['default_text']})"


def default_offset_in(fig, r: Mapping) -> float:
    """How far left of the default's right end the row's name ends: the default's width and DEFAULT_GAP_PT."""
    return text_width_in(fig, default_part(r)) + DEFAULT_GAP_PT / style.BP_PER_IN


def row_label_width_in(fig, r: Mapping) -> float:
    return label_width_in(fig, r["label"]) + default_offset_in(fig, r)


def row_labels(ax, rows: Sequence[Mapping]) -> list:
    """Per row its name in black (words and symbol as two texts, label_parts) and its default in grey right of it,
    all right-aligned ROW_PAD_PT left of the axes."""
    fig = ax.figure
    out = []
    for i, r in enumerate(rows):
        words, sym = label_parts(r["label"])
        pad = ROW_PAD_PT / style.BP_PER_IN
        dpad = pad + default_offset_in(fig, r)
        for text, off, role, color in ((default_part(r), pad, "row_label_default", DEFAULT_TEXT_COLOR),
                                       (sym, dpad, "row_label_symbol", "black"),
                                       (words, dpad + symbol_offset_in(fig, r["label"]), "row_label", "black")):
            if not text:
                continue
            tr = blended_transform_factory(ax.transAxes, ax.transData) + ScaledTranslation(
                -off, 0.0, fig.dpi_scale_trans)
            t = ax.text(0.0, float(i), text, transform=tr, ha="right", va="center_baseline",
                        fontsize=style.TICK_PT, color=color)
            t._sublet_role = role
            t._sublet_row = r["id"]
            out.append(t)
    return out


def ref_label(ax, x: float, text: str, color: str):
    tr = blended_transform_factory(ax.transData, ax.transAxes) + ScaledTranslation(
        0.0, REF_LABEL_PT / style.BP_PER_IN, ax.figure.dpi_scale_trans)
    t = ax.text(x, 1.0, text, transform=tr, ha="center", va="baseline", fontsize=style.TICK_PT,
                color=style.readable_on_white(color), clip_on=False)
    t._sublet_role = "reference_label"
    return t


def draw_key(ax, lab: Mapping, k: Mapping) -> list:
    """The three marker states keyed under a grey two-line title, KEY_PAD_PT right of the zero line, every line midway
    between two rows' centers (layout's key.y_title and key.y_entries), so that no entry reads as a row's value."""
    fig = ax.figure
    x0 = ScaledTranslation(k["x_pt"] / style.BP_PER_IN, 0.0, fig.dpi_scale_trans)
    out = []
    for y, text in zip(k["y_title"], lab["key_title"]):
        t = ax.text(0.0, y, text, transform=ax.transData + x0, ha="left", va="center_baseline",
                    fontsize=style.TICK_PT, color=DEFAULT_TEXT_COLOR)
        t._sublet_role = "key_title"
        out.append(t)
    half = 0.5 * (style.SUBLET_MARKER_PT + style.MARKER_EDGE_PT)
    xm = ScaledTranslation((k["x_pt"] + half) / style.BP_PER_IN, 0.0, fig.dpi_scale_trans)
    xt = ScaledTranslation((k["x_pt"] + 2.0 * half + KEY_TEXTPAD_PT) / style.BP_PER_IN, 0.0, fig.dpi_scale_trans)
    for y, st in zip(k["y_entries"], STATES):
        (h,) = ax.plot([0.0], [y], transform=ax.transData + xm, **marker_kwargs(st))
        h._sublet_role = "key_handle"
        h._sublet_key_state = st
        out.append(h)
        t = ax.text(0.0, y, lab[st], transform=ax.transData + xt, ha="left", va="center_baseline",
                    fontsize=style.TICK_PT, color=KEY_COLOR)
        t._sublet_role = "key_entry"
        out.append(t)
    return out


def _check_key(ax, key: Sequence) -> None:
    """No piece of the key comes within KEY_CLEAR_PT of a text, a marker or a bar of the axes, or of the zero line."""
    fig = ax.figure
    r = fig.canvas.get_renderer()
    pad = KEY_CLEAR_PT * fig.dpi / style.BP_PER_IN
    own = {id(a) for a in key}
    boxes = []
    for a in key:
        bb = a.get_window_extent(r)
        boxes.append((bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad))
    hits = []

    def hit(x0, y0, x1, y1, what):
        if any(x0 < b[2] and b[0] < x1 and y0 < b[3] and b[1] < y1 for b in boxes):
            hits.append(what)

    for t in ax.texts:
        if id(t) not in own and t.get_visible() and t.get_text():
            bb = t.get_window_extent(r)
            hit(bb.x0, bb.y0, bb.x1, bb.y1, t.get_text())
    half = 0.5 * (style.SUBLET_MARKER_PT + style.MARKER_EDGE_PT + 2.0 * HALO_PT) * fig.dpi / style.BP_PER_IN
    for ln in ax.lines:
        if getattr(ln, "_sublet_state", None):
            for x, y in ax.transData.transform(list(zip(ln.get_xdata(), ln.get_ydata()))):
                hit(x - half, y - half, x + half, y + half, f"marker of {ln._sublet_row}")
    for pa in ax.patches:
        if hasattr(pa, "_sublet_row"):
            bb = pa.get_window_extent(r)
            hit(bb.x0, bb.y0, bb.x1, bb.y1, f"bar of {pa._sublet_row}")
    x0 = ax.transData.transform((0.0, 0.0))[0]
    hit(x0 - 0.5, ax.bbox.y0, x0 + 0.5, ax.bbox.y1, "the zero line")
    if hits:
        raise style.StyleError(f"[{NAME}] the key covers {hits}")


def draw(data: Mapping) -> Any:
    lab, lay = data["labels"], data["layout"]
    fig = style.new_figure(NAME)
    (ax,) = style.panel_row(fig, (1.0,), left=[lay["reserve_in"]], top=lay["top_in"])
    rows = data["rows"]
    ax.set_xlim(*lay["window"])
    ax.set_ylim(*lay["ylim"])
    dflt = float(data["default_saving_pct"])
    ax._sublet_default = dflt
    reference_lines(ax, lay, dflt)
    texts = []
    for i, r in enumerate(rows):
        texts += draw_row(ax, float(i), r, r["id"] in lay["inside"])
    texts += row_labels(ax, rows)
    ref_label(ax, 0.0, lab["fallback"], FALLBACK_COLOR)
    ref_label(ax, dflt, lab["default"].format(v=dflt), DEFAULT_COLOR)
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])
    ax.xaxis.set_major_locator(FixedLocator(lay["ticks"]))
    ax.xaxis.set_major_formatter(style.PLAIN)
    ax.set_xlabel(lab["x"])
    align_baselines(texts)
    key = draw_key(ax, lab, lay["key"])
    align_baselines([t for t in key if hasattr(t, "get_text")])
    _check_key(ax, key)
    fig._sublet_axes = {"a": ax}
    return fig


# ---------------------------------------------------------------------------------------------------------------
# the reduced guard and the command line
def _guard_reduced(data: Mapping) -> None:
    """Data from a reduced (smoke) run is never written into paper/ or code/sim/out/ (a reduced extract there would end
    the rebuild entry's pending state): the PDF's and the extract's folders must then both lie outside them."""
    if not (data.get("meta") or {}).get("reduced"):
        return
    pdf_dir, out_dir = style.output_dirs()
    bad = {k: str(v) for k, v in (("pdf", pdf_dir), ("extract", out_dir)) if X._inside(v, X.VERSIONED)}
    if bad:
        raise SystemExit(f"[{NAME}] the inputs are from a reduced run (meta.reduced): nothing is written into paper/ "
                         f"or code/sim/out/ (folders {bad}); set {style.ENV_PDF_DIR} and {style.ENV_OUT_DIR} to "
                         f"scratch folders")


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
