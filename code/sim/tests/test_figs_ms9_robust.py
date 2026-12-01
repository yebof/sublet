"""Tests of Fig. 4, figs/fig8_robust.py (figure name fig8robust; registry block MS9): Sublet's robustness,
(a) the cost under each lender, (b) calibration held out, (c) the stronger baselines.

Quick. The inputs are the repository's versioned files (the extracts code/sim/out/figs/sf_stress_ms7.json, sf_oos.json
and sf_bl_ms7.json, and the analyses code/sim/out/e7r/analysis.json and e7o/analysis.json); the fixture extract
tests/fixtures_figs_ms9/fig8robust.json is what the script writes on them (tests/fixtures_figs_ms9/
fig8robust_refresh.py). Every file is written under pytest's tmp_path.

- Registration: W2 x 2.00 in, main text, the set passing check_policies with no (marker, fill) twice; RUN_INPUTS the two
  analyses, in an MS9 run folder; the print sheet orders fig8robust after fig8loss.
- --from-extract on the fixture saves at the registered size with finalize() passing (texts at TICK_PT or LABEL_PT),
  writes the extract it read, and a second redraw gives the same PDF bytes.
- build() on the repository gives the fixture's data, records exactly the five inputs as sources (result files), and
  meta: not reduced, not a stand-in, each input's sha256; the versioned extract is the fixture.
- Value oracles, recomputed from the analyses independently of the extracts the script reads: (a) from e7r's
  tags.<tag>.r0.<mode>.median (Sublet, MPC-T, the least and largest of H1's set and which is the cheapest), Sublet's
  band from its min and max; (b) the cost rows from e7o's criteria.oos.H1.L-tr.margins (delta), the W0 rows from e7o's
  per_cell (the least W0 of H1's set minus Sublet's), the counts and the open dots from those values; (c) each weekly
  value from e7r's tags.<tag>.per_week minus Sublet's in the same week, the medians and ranges from those.
- The checks: a stale extract (a number off its analysis) raises StyleError; a missing input exits 2 and names the
  file; a reduced extract or a stand-in input tree never writes into paper/figures/ or code/sim/out/figs/.
- Text sizes and print checks, layout: every text at 7 pt or the caption size (letters, titles and axis labels at the
  caption size); in the PDF as printed (PyMuPDF), every span between 4.9 and 7.97 pt and inside the page, the names
  and titles present; the panels' axes on one top and one bottom line; every marker inside its axes ((a)'s MPC diamond
  on a sub-row stays above the x spine); (a)'s key (two parts, the second under
  its header) inside (a), right of the all-fallback line and clear of every bar and marker; (a)'s group headers in the
  names' column, one row above each group's first row, the trace group unheaded; (a)'s "All-fallback" right of its
  line, clear of the key and of every bar and marker; (a)'s MPC an outlined diamond on Sublet's row under its dot, no
  line joining Sublet's medians, the primary baselines' range a thin bar (thinner than Sublet's band); (b)'s dots clear
  of each other within a row, open ones edged in vermilion, the dark grey median ticks within the swarm's extent plus
  1 pt, a header per group; (b)'s and (c)'s zero lines in Sublet's blue, each panel's named "Sublet"; (c)'s
  transplants ordered by their base's W0 margin, W0's sub-axes the wider, its arrows only where the medians lie apart,
  its counts only where fewer than all weeks, "not run" where a policy has no weeks, the sub-rows' key (glyph and name)
  on the W0 axis clear of the marks.
- figs/rebuild.py: fig8robust listed as a main entry from its script, with RUN_INPUTS as its run inputs: pending in a
  tree without them, ordinary in the repository.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import statistics
from pathlib import Path

import numpy as np
import pytest

from figs import print_sheet, style
from figs import rebuild as rb
from figs.inputs import Inputs
from sublet.experiments.ms5b_common import H1_SET

NAME = "fig8robust"
FIX = Path(__file__).resolve().parent / "fixtures_figs_ms9"
REPO = style.REPO
OUT = REPO / "code" / "sim" / "out"
STALE = ("tests/fixtures_figs_ms9/fig8robust.json is stale (the script's data changed): refresh it with "
         "`python tests/fixtures_figs_ms9/fig8robust_refresh.py` from code/sim")
E7R, E7O = "code/sim/out/e7r/analysis.json", "code/sim/out/e7o/analysis.json"
EXTRACTS = ("code/sim/out/figs/sf_stress_ms7.json", "code/sim/out/figs/sf_oos.json", "code/sim/out/figs/sf_bl_ms7.json")

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs import fig8_robust
    return fig8_robust


def fixture_payload():
    return json.loads((FIX / f"{NAME}.json").read_text())


def jl(p: Path):
    return json.loads(Path(p).read_text())


@pytest.fixture(scope="module")
def e7r():
    return jl(REPO / E7R)


@pytest.fixture(scope="module")
def e7o():
    return jl(REPO / E7O)


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def stand_in_tree(tmp_path: Path) -> Path:
    """A copy of the five inputs under tmp_path, in the repository's layout."""
    root = tmp_path / "tree"
    for rel in module().INPUTS:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / rel, root / rel)
    return root


def close(a, b, tol=1e-12):
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    mod = module()
    spec = style.FIGURES[NAME]
    assert (spec.width, spec.height_in, spec.main) == ("W2", 2.00, True)
    keys = style.FIGURE_POLICIES[NAME]
    assert keys == mod.KEYS == ("sublet_v2", "bl1", "bl1_bo", "bl5_cur", "bl2", "bl3_0", "bl4", "mpc", "mpc_oracle",
                                "a9p")
    style.check_policies(keys)
    pairs = [(style.POLICIES[k].marker, style.POLICIES[k].fill) for k in keys]
    assert len(pairs) == len(set(pairs))
    assert mod.RUN_INPUTS == (E7R, E7O) and mod.INPUTS == EXTRACTS + (E7R, E7O)
    assert all(p.startswith(rb.MS9_RUN_DIRS) for p in mod.RUN_INPUTS)
    main = print_sheet.main_figures()
    assert main.index(NAME) == main.index("fig8loss") + 1


# ---------------------------------------------------------------------------------------------------------------
# The script on the fixture and on the repository
def test_from_extract_saves_and_is_byte_stable(figs_env):
    mod = module()
    rep = mod.main(["--from-extract", str(FIX / f"{NAME}.json")])
    spec = style.figure_spec(NAME)
    assert abs(rep["width_bp"] - spec.width_in * 72) <= 0.5 and abs(rep["height_bp"] - spec.height_in * 72) <= 0.5
    assert rep["pages"] == 1 and rep["outside_page"] == []
    assert set(rep["text_pt"]) == {style.TICK_PT, style.LABEL_PT}
    assert not any("dejavu" in f.lower() for f in rep["fonts"])
    assert jl(figs_env / "out" / f"{NAME}.json") == fixture_payload()
    first = Path(rep["pdf"]).read_bytes()
    rep2 = mod.main(["--from-extract", str(figs_env / "out" / f"{NAME}.json")])
    assert Path(rep2["pdf"]).read_bytes() == first


def test_build_on_the_repository_matches_the_fixture(figs_env):
    mod = module()
    inp = Inputs()
    data = json.loads(json.dumps(mod.build(inp), allow_nan=False))
    assert data == fixture_payload()["data"], STALE
    assert inp.sources == list(mod.INPUTS) == fixture_payload()["sources"]
    assert all(style.check_source(s) == s for s in inp.sources) and not any("/runs/" in s for s in inp.sources)
    assert data["meta"]["reduced"] is False and data["meta"]["stand_in"] is False
    assert data["meta"]["inputs_sha256"] == {n: hashlib.sha256((REPO / n).read_bytes()).hexdigest()
                                             for n in mod.INPUTS}
    assert jl(OUT / "figs" / f"{NAME}.json") == fixture_payload()


# ---------------------------------------------------------------------------------------------------------------
# Value oracles (from the analyses, independent of the extracts)
def test_value_oracles_a(e7r):
    a = fixture_payload()["data"]["a"]
    assert len(a["modes"]) == 13 and sorted(a["modes"]) == sorted(e7r["meta"]["stress_modes"]
                                                                   + e7r["meta"]["new_modes"] + ["L-tr", "L-hon"])
    assert a["bold"] == [m for m in a["modes"] if m in e7r["meta"]["stress_modes"]] and len(a["bold"]) == 5
    assert a["primary_set"] == list(H1_SET)
    T = e7r["tags"]
    for i, m in enumerate(a["modes"]):
        for f in ("median", "min", "max"):
            assert close(a["sublet"][f][i], T["Sublet"]["r0"][m][f]), (m, f)
        assert close(a["mpc"][i], T["MPC-T"]["r0"][m]["median"]), m
        meds = {t: T[t]["r0"][m]["median"] for t in H1_SET}
        assert close(a["primary"]["lo"][i], min(meds.values())) and close(a["primary"]["hi"][i], max(meds.values()))
        assert meds[a["cheapest"]["tag"][i]] == min(meds.values())
        assert a["cheapest"]["key"][i] == {"BL1": "bl1", "BL1-BO": "bl1_bo", "BL4": "bl4", "BL2": "bl2",
                                           "BL3-0": "bl3_0", "BL5-cur": "bl5_cur", "BL5": "bl5_lag"}[
            a["cheapest"]["tag"][i]]
    # what the text says: Sublet below every primary baseline under each lender and never above the bill; no baseline
    # the cheapest under every lender; tuned MPC below Sublet under shocks, safe-site and eager
    assert all(s < lo for s, lo in zip(a["sublet"]["median"], a["primary"]["lo"]))
    assert max(a["sublet"]["max"]) < 1.0
    assert len(set(a["cheapest"]["tag"])) > 1
    below = [m for m, s, x in zip(a["modes"], a["sublet"]["median"], a["mpc"]) if x < s]
    assert {"L-co", "L-ss", "L-eg"} <= set(below)
    # the cheapest primary baseline's markers are in the figure's set, or drawn as BL1-BO's
    assert set(a["cheapest"]["key"]) <= set(style.FIGURE_POLICIES[NAME])


def test_value_oracles_b(e7o):
    b = fixture_payload()["data"]["b"]
    assert b["n_cells"] == 16 and [r["name"] for r in b["rows"]] == ["fwd_r0", "rev_r0", "fwd_W0", "rev_W0"]
    for r in b["rows"]:
        f = e7o["folds"][r["fold"]]
        cells = [str(c) for c in f["cells"]]
        assert cells == b["cells"]
        if r["metric"] == "r0":
            want = [f["criteria"]["oos"]["H1"]["L-tr"]["margins"][c]["delta"] for c in cells]
        else:
            pc = f["per_cell"]["oos"]
            want = [min(pc[t][c]["W0"] for t in H1_SET) - pc["Sublet"][c]["W0"] for c in cells]
        assert all(close(v, w, 1e-9) for v, w in zip(r["values"], want)), r["name"]
        assert r["wins"] == sum(1 for w in want if w > 0) and r["n"] == 16
        assert close(r["median"], statistics.median(want), 1e-9)
        assert r["negative"] == [c for c, w in zip(cells, want) if w <= 0]
    assert [r["wins"] for r in b["rows"]] == [16, 15, 15, 15]


def test_value_oracles_c(e7r):
    c = fixture_payload()["data"]["c"]
    weeks = [str(w) for w in e7r["weeks"]]
    assert c["weeks"] == weeks
    T = e7r["tags"]
    tags = [(r["base"]["tag"], r["base"]) for r in c["rows"]] + \
        [(r["variant"]["tag"], r["variant"]) for r in c["rows"] if r["kind"] == "transplant"]
    # the transplants by their base's median W0 margin, largest first (e7r: BL1 .790, BL2 .761, BL3-0 .746,
    # BL5-cur .388, BL4 .282), then the single rows
    assert [r["base"]["tag"] for r in c["rows"]] == ["BL1", "BL2", "BL3-0", "BL5-cur", "BL4", "MPC-T", "MPC-oracle",
                                                     "A9-P"]
    assert [r["variant"]["tag"] for r in c["rows"] if r["kind"] == "transplant"] == \
        ["BL1-c2", "BL2-c2", "BL3-0-c2", "BL5-cur-c2", "BL4-c2"]
    w0 = [statistics.median(T[r["base"]["tag"]]["per_week"][w]["W0"] - T["Sublet"]["per_week"][w]["W0"]
                            for w in weeks) for r in c["rows"] if r["kind"] == "transplant"]
    assert w0 == sorted(w0, reverse=True)
    for tag, ent in tags:
        for metric in ("r0_tr", "W0"):
            pw = T[tag].get("per_week") or {}
            vals = [(pw.get(w) or {}).get(metric) for w in weeks]
            if all(v is None for v in vals):
                assert ent[metric] is None, (tag, metric)
                continue
            want = [v - T["Sublet"]["per_week"][w][metric] for v, w in zip(vals, weeks)]
            st = ent[metric]
            assert all(close(x, y, 1e-9) for x, y in zip(st["weeks"], want)), (tag, metric)
            assert close(st["median"], statistics.median(want), 1e-9)
            assert close(st["min"], min(want), 1e-9) and close(st["max"], max(want), 1e-9)
    by = {r["base"]["tag"]: r for r in c["rows"]}
    assert by["MPC-oracle"]["base"]["W0"] is None and by["MPC-oracle"]["base"]["r0_tr"] is not None
    # every transplant, setting and MPC costs more than Sublet in every week under the trace lender (the oracle
    # reference aside)
    for r in c["rows"]:
        for ent in [r["base"]] + ([r["variant"]] if r["kind"] == "transplant" else []):
            if ent["tag"] != "MPC-oracle":
                assert ent["r0_tr"]["min"] > 0, ent["tag"]


# ---------------------------------------------------------------------------------------------------------------
# The checks
def test_stale_extract_is_refused(tmp_path, monkeypatch):
    mod = module()
    root = stand_in_tree(tmp_path)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    for rel, edit, match in (
            (EXTRACTS[0], lambda d: d["tables"]["e7r_modes"]["rows"][0]["r0"]["L-eg"].update(median=0.1), "stale"),
            (EXTRACTS[1], lambda d: d["a"]["fwd_r0"].__setitem__(3, 0.5), "stale"),
            (EXTRACTS[2], lambda d: d["rows"][0]["members"][0]["W0"].update(median=0.2), "stale")):
        f = root / rel
        good = f.read_text()
        p = json.loads(good)
        edit(p["data"])
        f.write_text(json.dumps(p))
        with pytest.raises(style.StyleError, match=match):
            mod.build(Inputs())
        f.write_text(good)
    mod.build(Inputs())


def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    for rel in (E7O, EXTRACTS[2]):
        root = stand_in_tree(tmp_path / rel.replace("/", "_"))
        (root / rel).unlink()
        monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
        monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
        monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
        with pytest.raises(SystemExit) as e:
            module().main([])
        assert e.value.code == 2 and rel in capsys.readouterr().err
        assert not (tmp_path / "pdf").exists()


def test_reduced_or_stand_in_is_never_written_into_paper(tmp_path, monkeypatch):
    root = stand_in_tree(tmp_path)
    pdfs = REPO / "paper" / "figures"
    before = sorted(p.name for p in pdfs.iterdir())
    had = {p: (style.DEFAULT_OUT_DIR / p).read_bytes() for p in (f"{NAME}.json", f"{NAME}.png")
           if (style.DEFAULT_OUT_DIR / p).is_file()}
    pdf_had = (pdfs / f"{NAME}.pdf").read_bytes() if (pdfs / f"{NAME}.pdf").is_file() else None
    # a stand-in tree: refused unless both output folders are elsewhere
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    for pdf_env, out_env in ((None, tmp_path / "out"), (tmp_path / "pdf", None)):
        for k, v in ((style.ENV_PDF_DIR, pdf_env), (style.ENV_OUT_DIR, out_env)):
            if v is None:
                monkeypatch.delenv(k, raising=False)
            else:
                monkeypatch.setenv(k, str(v))
        with pytest.raises(SystemExit, match="input root other than the repository"):
            module().main([])
    # a reduced extract
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    p = fixture_payload()
    p["data"]["meta"]["reduced"] = True
    (tmp_path / "red.json").write_text(json.dumps(p))
    with pytest.raises(SystemExit, match="reduced"):
        module().main(["--from-extract", str(tmp_path / "red.json")])
    assert sorted(p.name for p in pdfs.iterdir()) == before
    assert {p: (style.DEFAULT_OUT_DIR / p).read_bytes() for p in had} == had
    assert ((pdfs / f"{NAME}.pdf").read_bytes() if (pdfs / f"{NAME}.pdf").is_file() else None) == pdf_had
    assert not (tmp_path / "pdf").exists() and not (tmp_path / "out").exists()
    # with both folders elsewhere the stand-in tree draws, and says so
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    rep = module().main([])
    assert Path(rep["pdf"]).is_file() and jl(tmp_path / "out" / f"{NAME}.json")["data"]["meta"]["stand_in"] is True


# ---------------------------------------------------------------------------------------------------------------
# texts and layout
def _draw():
    return module().draw(fixture_payload()["data"])


def _boxes_pt(fig, artists):
    r = fig.canvas.get_renderer()
    k = 72.0 / fig.dpi
    out = []
    for a in artists:
        bb = a.get_window_extent(r)
        out.append((bb.x0 * k, bb.y0 * k, bb.x1 * k, bb.y1 * k))
    return out


def test_texts_and_panels():
    fig = _draw()
    fig.canvas.draw()
    lab = fixture_payload()["data"]["labels"]
    pan = fig._sublet_panels
    ax_a, ax_b, (ax_c0, ax_c1) = pan["a"], pan["b"], pan["c"]
    axes = [ax_a, ax_b, ax_c0, ax_c1]
    tops = {round(style.axes_rect_in(ax)[1] + style.axes_rect_in(ax)[3], 4) for ax in axes}
    bottoms = {round(style.axes_rect_in(ax)[1], 4) for ax in axes}
    assert len(tops) == 1 and len(bottoms) == 1
    letters = [t for t in fig.texts if getattr(t, "_sublet_role", "") == "panel_letter"]
    titles = [t for t in fig.texts if getattr(t, "_sublet_role", "") == "title"]
    assert [t.get_text() for t in letters] == ["(a)", "(b)", "(c)"]
    assert [t.get_text() for t in titles] == [lab["titles"][k] for k in "abc"]
    for t in letters + titles + [ax.xaxis.label for ax in axes]:
        assert t.get_fontsize() == pytest.approx(style.LABEL_PT)
    sizes = {round(s, 3) for s, _ in style.text_sizes(fig)}
    assert sizes == {round(style.TICK_PT, 3), round(style.LABEL_PT, 3)}
    # each letter's title on its baseline, the titles in the slots of their panels (no title over the next panel)
    for t, nxt in zip(titles, [ax_b, ax_c0, None]):
        x1 = _boxes_pt(fig, [t])[0][2]
        if nxt is not None:
            assert x1 < nxt._sublet_slot_left_in * 72.0
    assert style.text_overlaps(fig) == [] and style.texts_outside_page(fig) == []
    # (a): the row names, bold where W0's lenders
    a = fixture_payload()["data"]["a"]
    names = [t for t in ax_a.get_yticklabels() if t.get_text()]
    assert [t.get_text() for t in names] == [a["names"][m] for m in a["modes"]]
    assert [t.get_fontweight() == "bold" for t in names] == [m in a["bold"] for m in a["modes"]]
    # (c): the row names left of the first sub-axes only
    assert not any(t.get_visible() and t.get_text() for t in ax_c1.get_yticklabels())


def test_a_key_is_clear_of_the_data():
    fig = _draw()
    fig.canvas.draw()
    ax = fig._sublet_panels["a"]
    lab = fixture_payload()["data"]["labels"]
    leg1, leg2 = ax._sublet_keys
    assert [t.get_text() for t in leg1.get_texts()] == [style.policy("sublet_v2").label, lab["primary"], lab["mpc"]]
    assert leg2.get_title().get_text() == lab["cheapest"] and len(leg2.get_texts()) == 3
    assert ax.get_legend() is leg2 and leg1 in ax.artists
    boxes = _boxes_pt(fig, [leg1, leg2])
    assert boxes[1][3] < boxes[0][1]                                    # the second part below the first
    assert abs(boxes[0][0] - boxes[1][0]) < 0.5                         # one left edge
    lx0, ly0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    lx1, ly1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    (ax0, ay0, ax1, ay1), = _boxes_pt(fig, [ax])
    assert ax0 <= lx0 and lx1 <= ax1 + 0.5 and ay0 <= ly0 and ly1 <= ay1
    x_fb = ax.transData.transform((1.0, 0.0))[0] * 72.0 / fig.dpi
    assert lx0 > x_fb
    r = fig.canvas.get_renderer()
    assert ax.patches
    bars = [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "primary"]
    assert len(bars) == 13
    for m in list(ax.patches) + bars:
        bb = m.get_window_extent(r)
        x0, y0, x1, y1 = (v * 72.0 / fig.dpi for v in (bb.x0, bb.y0, bb.x1, bb.y1))
        assert x1 <= lx0 or x0 >= lx1 or y1 <= ly0 or y0 >= ly1, "the key covers a bar"
    for ln in ax.lines:
        if ln.get_marker() in (None, "None", ""):
            continue
        for xy in ln.get_xydata():
            px, py = (v * 72.0 / fig.dpi for v in ax.transData.transform(xy))
            assert not (lx0 - 1 < px < lx1 + 1 and ly0 - 1 < py < ly1 + 1), "the key covers a marker"


def test_b_dots_are_apart_and_open_where_negative():
    mod = module()
    fig = _draw()
    ax = fig._sublet_panels["b"]
    b = fixture_payload()["data"]["b"]
    dots = [ln for ln in ax.lines if ln.get_marker() == "o"]
    assert len(dots) == sum(len(r["values"]) for r in b["rows"])
    pts = np.array([ax.transData.transform(ln.get_xydata()[0]) for ln in dots]) * 72.0 / fig.dpi
    d = np.hypot(*(pts[:, None, :] - pts[None, :, :]).transpose(2, 0, 1))
    np.fill_diagonal(d, np.inf)
    assert d.min() >= mod.B_DOT_PT + mod.B_DOT_EDGE_PT - 1e-6
    open_ = [ln for ln in dots if ln.get_markerfacecolor() == "white"]
    assert len(open_) == sum(len(r["negative"]) for r in b["rows"]) == 3
    assert all(ln.get_markeredgecolor() == mod.B_LOSS_EDGE for ln in open_)
    counts = [t.get_text() for t in ax.texts if "/" in t.get_text()]
    assert counts == [f"{r['wins']}/{r['n']}" for r in b["rows"]]
    lab = fixture_payload()["data"]["labels"]
    assert [t.get_text() for t in ax.texts if t.get_text() in lab["b_groups"]] == lab["b_groups"]
    # each median tick spans its row's swarm and 1 pt more, no further
    fig.canvas.draw()
    k = 72.0 / fig.dpi
    ticks = [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "median"]
    assert len(ticks) == 4 and all(tk.get_color() == mod.B_MEDIAN_COLOR for tk in ticks)
    for tk in ticks:
        (x, y0), (_, y1) = tk.get_xydata()
        py = sorted(ax.transData.transform([(x, y0), (x, y1)])[:, 1] * k)
        near = [ax.transData.transform(ln.get_xydata()[0])[1] * k for ln in dots
                if py[0] - 6 < ax.transData.transform(ln.get_xydata()[0])[1] * k < py[1] + 6]
        r = 0.5 * (mod.B_DOT_PT + mod.B_DOT_EDGE_PT) + mod.B_MEDIAN_OVER_PT
        assert py[1] - py[0] <= max(near) - min(near) + 2 * r + 1e-6


def _sublet_blue_lines(ax):
    col = style.policy("sublet_v2").color
    return [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "reference" and ln.get_color() == col
            and list(ln.get_xdata()) == [0.0, 0.0]]


def test_zero_lines_are_sublet():
    fig = _draw()
    pan = fig._sublet_panels
    for ax in [pan["b"]] + list(pan["c"]):
        (ln,) = _sublet_blue_lines(ax)
        assert ln.get_linewidth() == pytest.approx(module().ZERO_PT)
    for ax in (pan["b"], pan["c"][0]):
        assert [t.get_text() for t in ax.texts].count("Sublet") == 1
    assert "Sublet" not in [t.get_text() for t in pan["c"][1].texts]


def _marker_boxes_pt(fig, ln):
    """Each marker's box of a Line2D in pt: its center as drawn and half its size and edge."""
    k = 72.0 / fig.dpi
    h = 0.5 * (ln.get_markersize() + ln.get_markeredgewidth())
    return [(x * k - h, y * k - h, x * k + h, y * k + h) for x, y in ln.get_transform().transform(ln.get_xydata())]


def test_every_marker_inside_its_axes():
    fig = _draw()
    fig.canvas.draw()
    pan = fig._sublet_panels
    n = 0
    for ax in [pan["a"], pan["b"]] + list(pan["c"]):
        (ax0, ay0, ax1, ay1), = _boxes_pt(fig, [ax])
        for ln in ax.lines:
            if ln.get_marker() in (None, "None", "") or ln.get_linestyle() not in ("None", "none"):
                continue
            for x0, y0, x1, y1 in _marker_boxes_pt(fig, ln):
                n += 1
                assert ax0 - 1e-6 <= x0 and x1 <= ax1 + 1e-6 and ay0 - 1e-6 <= y0 and y1 <= ay1 + 1e-6, \
                    (ln.get_marker(), (x0, y0, x1, y1), (ax0, ay0, ax1, ay1))
    assert n > 13 * 3 + 64


def test_a_mpc_on_sublets_row_headers_and_fallback_label():
    mod = module()
    fig = _draw()
    fig.canvas.draw()
    ax = fig._sublet_panels["a"]
    a = fixture_payload()["data"]["a"]
    lab = fixture_payload()["data"]["labels"]
    sub = style.policy("sublet_v2")
    ys = mod.row_positions([len(g["modes"]) for g in a["groups"]], mod.A_GROUP_GAP)
    (mpc,) = [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "mpc"]
    assert np.allclose(mpc.get_xdata(), a["mpc"]) and np.allclose(mpc.get_ydata(), ys)
    assert mpc.get_marker() == style.policy("mpc").marker and mpc.get_markerfacecolor() == "white"
    assert mpc.get_markeredgecolor() == mod.MPC_EDGE
    dots = [ln for ln in ax.lines if getattr(ln, "_sublet_policy", "") == "sublet_v2" and ln.get_marker() == sub.marker]
    assert len(dots) == 1 and np.allclose(dots[0].get_ydata(), ys) and mpc.get_zorder() < dots[0].get_zorder()
    assert mpc.get_markersize() < dots[0].get_markersize()
    # no line joins Sublet's medians; the primary range thinner than Sublet's band
    assert not [ln for ln in ax.lines if getattr(ln, "_sublet_policy", "") == "sublet_v2"
                and ln.get_linestyle() not in ("None", "none")]
    bars = [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "primary"]
    band_pt = mod.BAND_H * mod._pt_per_row(ax)
    assert all(b.get_linewidth() == mod.PRIMARY_PT < band_pt for b in bars)
    assert all(b.get_color() == style.REFERENCE_GREY and b.get_solid_capstyle() == "butt" for b in bars)
    # the group headers: one row above each group's first row, after the first group (unheaded)
    heads = ax._sublet_headers
    assert "".join(t.get_text() for t in heads if t.get_fontstyle() == "normal").startswith("i.i.d.,")
    assert [t.get_text() for t in heads if t.get_fontstyle() == "italic"] == ["p"]
    starts = np.cumsum([0] + [len(g["modes"]) for g in a["groups"]])[1:-1]
    head_y = sorted({round(t.xy[1], 9) for t in heads})
    assert head_y == [round(ys[k] - 1.0, 9) for k in starts]
    assert [t.get_text() for t in heads if t.get_fontstyle() == "normal"][1:] == ["correlated", "worst case"]
    names = [t for t in ax.get_yticklabels() if t.get_text()]
    hx = min(_boxes_pt(fig, heads), key=lambda b: b[0])[0]
    assert abs(hx - min(b[0] for b in _boxes_pt(fig, names))) < 0.5
    # "All-fallback": right of its line, inside the axes, clear of the key and of every bar and marker
    (fb,) = [t for t in ax.texts if t.get_text() == lab["fallback"]]
    (bx0, by0, bx1, by1), (ax0, ay0, ax1, ay1) = _boxes_pt(fig, [fb, ax])
    x1 = ax.transData.transform((1.0, 0.0))[0] * 72.0 / fig.dpi
    assert x1 < bx0 < x1 + mod.FALLBACK_PAD_PT + 0.5 and bx1 <= ax1 and ay0 <= by0 and by1 <= ay1
    marks = [b for ln in ax.lines if ln.get_marker() not in (None, "None", "")
             and ln.get_linestyle() in ("None", "none") for b in _marker_boxes_pt(fig, ln)]
    for x0, y0, xx1, y1 in marks + _boxes_pt(fig, bars + list(ax.patches) + ax._sublet_keys):
        assert xx1 <= bx0 or x0 >= bx1 or y1 <= by0 or y0 >= by1, "All-fallback covers a mark"


def test_c_arrows_where_apart():
    mod = module()
    fig = _draw()
    c = fixture_payload()["data"]["c"]
    for ax, metric in zip(fig._sublet_panels["c"], c["metrics"]):
        arrows = [t for t in ax.texts if getattr(t, "arrow_patch", None) is not None]
        x0, y0, w, h = style.axes_rect_in(ax)
        lo, hi = ax.get_xlim()
        per_pt = (hi - lo) / (w * 72.0)
        want = sum(1 for r in c["rows"] if r["kind"] == "transplant"
                   and abs(r["variant"][metric]["median"] - r["base"][metric]["median"]) / per_pt >= mod.ARROW_MIN_PT)
        assert len(arrows) == want
    # W0: every transplant lowers its base's margin, and the arrows say so
    assert all(r["variant"]["W0"]["median"] < r["base"]["W0"]["median"] for r in c["rows"] if r["kind"] == "transplant")
    # the counts where fewer than all weeks (MPC's W0, the oracle reference's trace cost), "not run" where no weeks
    lab = fixture_payload()["data"]["labels"]
    for ax, metric in zip(fig._sublet_panels["c"], c["metrics"]):
        stats = [e[metric] for r in c["rows"]
                 for e in [r["base"]] + ([r["variant"]] if r["kind"] == "transplant" else [])]
        want = [f"{s['wins']}/{s['n']}" for s in stats if s is not None and s["wins"] < s["n"]]
        assert [t.get_text() for t in ax.texts if "/" in t.get_text()] == want
        nr = [t for t in ax.texts if t.get_text() == lab["not_run"]]
        assert len(nr) == sum(1 for r in c["rows"] if r["base"][metric] is None)
        assert all(t.get_fontstyle() == "italic" for t in nr)
    assert [t.get_text() for t in fig._sublet_panels["c"][1].texts if "/" in t.get_text()] == ["6/16"]
    assert [t.get_text() for t in fig._sublet_panels["c"][0].texts if "/" in t.get_text()] == ["15/16"]
    # the sub-rows' key on the W0 axis only, right of the last transplant's marks, a glyph per line
    assert not [t for t in fig._sublet_panels["c"][0].texts if getattr(t, "_sublet_role", "") == "sub_row_name"]
    ax = fig._sublet_panels["c"][1]
    names = [t for t in ax.texts if getattr(t, "_sublet_role", "") == "sub_row_name"]
    glyphs = [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "sub_row_glyph"]
    assert [t.get_text() for t in names] == [lab["as_built"], lab["kbar"]] and len(glyphs) == 2
    assert glyphs[0].get_markerfacecolor() == "white" and glyphs[1].get_markersize() < glyphs[0].get_markersize()
    last = [r for r in c["rows"] if r["kind"] == "transplant"][-1]
    right = max(e["W0"]["max"] for e in (last["base"], last["variant"]))
    assert all(g.get_xdata()[0] > right for g in glyphs)
    # W0's sub-axes the wider
    w = [style.axes_rect_in(a)[2] for a in fig._sublet_panels["c"]]
    assert w[1] / sum(w) == pytest.approx(1.0 - module().C_SPLIT, abs=1e-6)


def test_print_check_in_the_pdf(figs_env):
    fitz = pytest.importorskip("fitz")
    rep = module().main(["--from-extract", str(FIX / f"{NAME}.json")])
    page = fitz.open(rep["pdf"])[0]
    spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", []) for s in ln["spans"]
             if s["text"].strip()]
    sizes = [s["size"] for s in spans]
    assert min(sizes) >= style.SCRIPT_MIN_PT - 0.05 and max(sizes) <= style.CAPTION_PT + 0.01
    text = page.get_text()
    for word in ("Cost under each lender", "Calibration held out", "Stronger baselines", "safe-site", "all-fallback",
                 "All-fallback", "Primary baselines", "MPC, tuned", "Cheapest primary:", "RetroRenting-style",
                 "Protected-only", "16/16", "6/16", "not run", "as built", "Cheapest primary −", "0 (honoring)",
                 "i.i.d.,", "correlated", "worst case"):
        assert word in text, word
    w, h = page.rect.width, page.rect.height
    for s in spans:
        x0, y0, x1, y1 = s["bbox"]
        assert x0 >= -0.5 and y0 >= -0.5 and x1 <= w + 0.5 and y1 <= h + 0.5, s["text"]


# ---------------------------------------------------------------------------------------------------------------
# The rebuild entry
@pytest.fixture
def registry_without_test_figures(monkeypatch):
    for k in [k for k in style.FIGURES if k.startswith("test_")]:
        monkeypatch.delitem(style.FIGURES, k)


def test_rebuild_entry_is_pending_without_its_run_inputs(registry_without_test_figures, tmp_path):
    ents = rb.entries()
    e = {x.name: x for x in ents}[NAME]
    assert (e.kind, e.script, e.module) == ("main", "code/sim/figs/fig8_robust.py", "figs.fig8_robust")
    assert e.outputs == (f"paper/figures/{NAME}.pdf", f"code/sim/out/figs/{NAME}.json", f"code/sim/out/figs/{NAME}.png")
    assert e.run_inputs == module().RUN_INPUTS == rb.MS9_RUN_INPUTS[NAME] and rb.pending_inputs(e) == e.run_inputs
    root = tmp_path / "root"
    root.mkdir()
    assert rb.is_pending(root, e) and rb.coverage(root, [e])["pending"] == [NAME]
    assert not rb.is_pending(REPO, e) and rb.coverage(REPO, [e])["missing"] == []
