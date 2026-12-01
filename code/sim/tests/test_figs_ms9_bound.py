"""Tests of Fig. 5, figs/fig8_bound.py (figure name fig8bound; registry block MS9), with its
registration in figs/style.py's MS9 block and its rebuild entry in figs/rebuild.py's MS9 block.

Quick. The input is the repository's versioned code/sim/out/e7b/analysis.json (the registered analysis of the MS8
budget-cap runs, X6); the fixture extract tests/fixtures_figs_ms9/fig8bound.json is what the script writes on it
(tests/fixtures_figs_ms9/fig8bound_refresh.py). Every file is written under pytest's tmp_path; stand-in trees (a copy
of the analysis with one change) exist only in tmp_path.

- Registration: W1 x 1.85 in, main text, the set of style.FIGURE_POLICIES in the script's row order, check_policies,
  no (marker, fill) twice; RUN_INPUTS the analysis.
- --from-extract on the fixture saves at the registered size with finalize() passing (every text at TICK_PT or
  LABEL_PT, none larger than the caption; no overlap, no ink outside the page), writes the extract it read, and a
  second redraw gives the same PDF bytes.
- build() on the repository gives the fixture's data, records only result files (the analysis) as sources.
- Value oracles, recomputed from the analysis's run records and reading R1 independently of the script: R1's scope
  (part week under every lender but L-tr and L-hon, part sens at fee16) gives 190 runs per policy, R1's runs_in_scope;
  the runs with final_rel > 0 are each cap's above_with_runtime and sum to R1's n_runs; above zero: Sublet 0, Greedy +
  guard 0, critical-ratio renting 14 and greedy renting 63 without a guard; the runs at the bound (within 0.1% of the
  bill below it): Sublet 14, Greedy + guard 66, the slot-count cap 6, every other policy 0; each row's values, median
  and maximum.
- The drawing: one row name and count of runs above per policy in the set's order, the counts those of the data, no
  marker column (every run is a dot); Sublet's name in bold, the names left of the axes;
  the group headers, each above its group's first row; Sublet's runs in its color, every other run at or below the
  bound in grey, every run above the bound in vermilion right of the bound and no other run there; the bound drawn
  under the runs; one tick at the bound for each row with runs at it (Sublet, Greedy + guard, the slot-count cap), in
  Sublet's blue or grey; the shaded region over the axes' full height, grid lines at the decades, and the region's
  name on the guarded rows right of the bound; the median bars at the medians; the x axis linear left of the bound
  (its spine broken there) and logarithmic from 0.01 (bound_scale), with a tick at 0.01.
- The checks: a scope that differs from R1 (a cap's count, a guarded run above the bound) is refused (StyleError); a
  missing input exits 2 naming the file; data from a reduced run is never written into paper/figures/ or
  code/sim/out/figs/.
- figs/rebuild.py: fig8bound listed as a main entry from its script, with its RUN_INPUTS as run inputs; pending in a
  root without them, an ordinary entry once they are there.
"""
from __future__ import annotations

import json
import shutil
import statistics
from pathlib import Path

import numpy as np
import pytest

from figs import style
from figs import rebuild as rb
from figs.inputs import Inputs

NAME = "fig8bound"
FIX = Path(__file__).resolve().parent / "fixtures_figs_ms9"
REPO = style.REPO
ANALYSIS = "code/sim/out/e7b/analysis.json"
STALE = ("tests/fixtures_figs_ms9/fig8bound.json is stale (the script's data changed): refresh it with "
         "`python tests/fixtures_figs_ms9/fig8bound_refresh.py` from code/sim")
TAG_KEY = {"Sublet": "sublet_v2", "BL1-GP": "bl1_gp", "CR-cap-B": "cap_cr_b", "CR-cap-B-slot": "cap_cr_slot",
           "CR-cap-B-latch": "cap_cr_latch", "GR-cap-B": "cap_gr_b", "A9": "a9", "BL1": "bl1"}
CAPS = ("CR-cap-B", "CR-cap-B-slot", "CR-cap-B-latch", "GR-cap-B")
# the runs above the bound per policy in R1's scope
ABOVE = {"Sublet": 0, "BL1-GP": 0, "CR-cap-B": 14, "CR-cap-B-slot": 8, "CR-cap-B-latch": 0, "GR-cap-B": 66, "A9": 14,
         "BL1": 63}
# runs at the bound: -1e-3 < final_rel <= 0 (the ticks at the line)
AT = {"Sublet": 14, "BL1-GP": 66, "CR-cap-B": 0, "CR-cap-B-slot": 6, "CR-cap-B-latch": 0, "GR-cap-B": 0, "A9": 0,
      "BL1": 0}

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs import fig8_bound
    return fig8_bound


def fixture_payload():
    return json.loads((FIX / f"{NAME}.json").read_text())


def analysis():
    return json.loads((REPO / ANALYSIS).read_text())


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def stand_in(tmp_path: Path, an: dict) -> Path:
    root = tmp_path / "tree"
    p = root / ANALYSIS
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(an))
    return root


def in_scope(r) -> bool:
    return (r["part"] == "week" and r["mode"] not in ("L-tr", "L-hon")) or (r["part"] == "sens"
                                                                            and r["point"] == "fee16")


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    mod = module()
    spec = style.FIGURES[NAME]
    assert (spec.width, spec.height_in, spec.main) == ("W1", 1.85, True)
    keys = style.FIGURE_POLICIES[NAME]
    assert tuple(mod.KEYS) == keys == tuple(TAG_KEY.values())
    assert tuple(mod.key(t) for t in mod.TAGS) == keys
    style.check_policies(keys)
    mf = [(style.POLICIES[k].marker, style.POLICIES[k].fill) for k in keys]
    assert len(set(mf)) == len(mf)
    assert mod.RUN_INPUTS == (ANALYSIS,) and mod.INPUTS == mod.RUN_INPUTS


# ---------------------------------------------------------------------------------------------------------------
# Saving and building
def test_from_extract_saves_and_is_byte_stable(figs_env):
    mod = module()
    rep = mod.main(["--from-extract", str(FIX / f"{NAME}.json")])
    spec = style.figure_spec(NAME)
    assert abs(rep["width_bp"] - spec.width_in * 72) <= 0.5 and abs(rep["height_bp"] - spec.height_in * 72) <= 0.5
    assert rep["pages"] == 1 and rep["outside_page"] == []
    assert rep["text_pt"] and set(rep["text_pt"]) <= {style.TICK_PT, style.LABEL_PT}
    assert max(rep["text_pt"]) <= style.CAPTION_PT + 1e-9 and rep["min_glyph_pt"] >= style.TEXT_MIN_PT - 1e-9
    assert not any("dejavu" in f.lower() for f in rep["fonts"])
    assert json.loads((figs_env / "out" / f"{NAME}.json").read_text()) == fixture_payload()
    first = Path(rep["pdf"]).read_bytes()
    rep2 = mod.main(["--from-extract", str(figs_env / "out" / f"{NAME}.json")])
    assert Path(rep2["pdf"]).read_bytes() == first


def test_build_on_the_repository_matches_the_fixture(figs_env):
    mod = module()
    inp = Inputs()
    data = json.loads(json.dumps(mod.build(inp), allow_nan=False))
    assert data == fixture_payload()["data"], STALE
    assert inp.sources == [ANALYSIS] and all(style.check_source(s) == s for s in inp.sources)
    assert fixture_payload()["sources"] == [ANALYSIS]
    assert data["meta"]["reduced"] is False and data["meta"]["registration_matches"] is True


# ---------------------------------------------------------------------------------------------------------------
# Value oracles (from the analysis, independently of the script)
def test_value_oracles():
    an = analysis()
    r1 = an["readings"]["R1"]
    d = fixture_payload()["data"]
    rows = {r["tag"]: r for r in d["rows"]}
    assert [r["tag"] for r in d["rows"]] == list(TAG_KEY) and [r["key"] for r in d["rows"]] == list(TAG_KEY.values())
    scope = [r for r in an["runs"] if in_scope(r)]
    n = r1["by_tag"]["CR-cap-B"]["runs_in_scope"]
    assert n == 190 == d["scope"]["runs_per_policy"]
    for tag in TAG_KEY:
        v = [r["final_rel"] for r in scope if r["tag"] == tag]
        assert len(v) == n == rows[tag]["n"]
        assert rows[tag]["values"] == v                                    # the analysis's order
        above = sum(1 for x in v if x > 0)
        assert above == rows[tag]["above"] == ABOVE[tag]
        assert sum(1 for x in v if -1e-3 < x <= 0) == rows[tag]["at"] == AT[tag]
        assert rows[tag]["median"] == pytest.approx(statistics.median(v), abs=0)
        assert rows[tag]["max"] == max(v) and rows[tag]["min"] == min(v)
    for tag in CAPS:
        assert rows[tag]["above"] == r1["by_tag"][tag]["above_with_runtime"]
        assert r1["by_tag"][tag]["runs_in_scope"] == n
        assert rows[tag]["max"] == pytest.approx(r1["by_tag"][tag]["final_rel_max"], rel=1e-12)
    assert sum(rows[t]["above"] for t in CAPS) == r1["n_runs"] == 88
    assert rows["Sublet"]["max"] <= 0 and rows["BL1-GP"]["max"] <= 0
    assert d["readings"]["n_runs"] == r1["n_runs"] and d["readings"]["sublet_violations"] == 0
    # the scope: eleven lenders on the sixteen confirmation weeks and the six of the point fee16
    assert len(d["scope"]["week_modes"]) == 11 and len(d["scope"]["weeks"]) == 16
    assert 16 * 11 + sum(1 for r in scope if r["part"] == "sens" and r["tag"] == "Sublet") == n
    # final_rel = (ALG - FB - B) / FB on the records
    r = next(x for x in scope if x["tag"] == "BL1")
    assert r["final_rel"] == pytest.approx((r["ALG"] - r["FB"] - r["B"]) / r["FB"], rel=1e-9)


# ---------------------------------------------------------------------------------------------------------------
# The drawing
def test_drawing(figs_env):
    mod = module()
    d = fixture_payload()["data"]
    fig = mod.draw(d)
    ax = fig._sublet_axes[0]
    ys, heads = fig._sublet_rows, fig._sublet_heads
    role = lambda r: [a for a in list(ax.texts) + list(ax.lines) + list(ax.artists)  # noqa: E731
                      if getattr(a, "_sublet_role", None) == r]
    names = sorted(role("name"), key=lambda t: t.get_position()[1])
    assert [t.get_text() for t in names] == [r["text"] for r in d["rows"]]
    # no marker column: every run is a dot, so a marker beside the name would encode nothing
    assert not role("row_marker")
    blue = style.POLICIES["sublet_v2"].color
    names_right = max(t.get_window_extent(fig.canvas.get_renderer()).x1 for t in names)
    assert names_right < ax.get_window_extent(fig.canvas.get_renderer()).x0      # the names end left of the axes
    counts = sorted(role("count"), key=lambda t: t.get_position()[1])
    assert [t.get_text() for t in counts] == [str(ABOVE[t]) for t in TAG_KEY]
    assert [t.get_text() for t in role("count_header")] == ["above"] and not role("count_at")
    assert [t.get_fontweight() for t in names] == ["bold"] + ["normal"] * (len(names) - 1)
    groups = role("group")
    assert [t.get_text() for t in groups] == ["guarded", "naive caps at B(t)", "no guard"]
    for g in d["groups"]:
        assert heads[g["group"]] < ys[g["tags"][0]]                   # each header above its group's first row
    assert len([a for a in fig.artists if getattr(a, "_sublet_role", None) == "separator"]) == 3
    above = role("runs_above")
    assert sorted(ln._sublet_policy for ln in above) == sorted(TAG_KEY[t] for t in TAG_KEY if ABOVE[t])
    for ln in above:
        assert all(x > 0 for x in ln.get_xdata()) and ln.get_markerfacecolor() == mod.ABOVE_COLOR
        assert len(ln.get_xdata()) == ABOVE[next(t for t, k in TAG_KEY.items() if k == ln._sublet_policy)]
    for ln in role("runs"):
        assert all(x <= 0 for x in ln.get_xdata())
        want = blue if ln._sublet_policy == "sublet_v2" else mod.OTHER_COLOR
        assert ln.get_markerfacecolor() == want
    bound = [ln for ln in ax.lines if getattr(ln, "_sublet_role", None) == "theory:exact"]
    assert len(bound) == 1 and list(bound[0].get_xdata()) == [0.0, 0.0]
    assert bound[0].get_zorder() < min(ln.get_zorder() for ln in role("runs") + above)
    lab = [t for t in ax.texts if getattr(t, "_sublet_role", None) == "theory_label:exact"]
    assert [t.get_text() for t in lab] == [r"All-fallback + $B(T)$"]
    # the runs at the bound: one tick per row that has them, at the bound, over the runs
    ticks = sorted(role("at_bound"), key=lambda m: m.get_ydata()[0])
    assert [m._sublet_policy for m in ticks] == [TAG_KEY[t] for t in TAG_KEY if AT[t]]
    for m in ticks:
        assert list(m.get_xdata()) == [0.0, 0.0]
        assert m.get_color() == (blue if m._sublet_policy == "sublet_v2" else mod.INK_COLOR)
        assert m.get_zorder() > max(ln.get_zorder() for ln in role("runs"))
    (sh,) = [p for p in ax.patches if getattr(p, "_sublet_role", None) == "above_region"]
    assert sh.get_x() == 0.0
    assert sorted([sh.get_y(), sh.get_y() + sh.get_height()]) == pytest.approx(sorted(ax.get_ylim()), abs=1e-12)
    grid = role("grid")
    assert sorted(g.get_xdata()[0] for g in grid) == list(mod.X_GRID)
    assert all(sh.get_zorder() < g.get_zorder() < bound[0].get_zorder() for g in grid)
    (reg,) = role("region_label")
    assert reg.get_position()[1] == pytest.approx(0.5 * (ys["Sublet"] + ys["BL1-GP"]))
    assert reg.get_position()[0] > 0
    meds = sorted(role("median"), key=lambda m: m.get_ydata()[0])
    assert [m.get_xdata()[0] for m in meds] == [r["median"] for r in d["rows"]]
    for m, r in zip(meds, d["rows"]):
        assert abs(np.mean(m.get_ydata()) - ys[r["tag"]]) < 1e-9
    assert not [p for p in ax.patches if getattr(p, "_sublet_role", None) == "sublet_band"]
    assert ys["Sublet"] == min(ys.values())
    # the x axis: linear left of the bound, linear up to 0.01, then one unit per decade; the spine broken left of 0
    fwd, inv = mod.bound_scale(d["x"])
    u = fwd(np.array([-0.6, -0.3, 0.0, 0.005, 0.01, 0.1, 1.0, 10.0]))
    assert np.allclose(u, [-1.2, -0.6, 0.0, 0.5, 1.0, 2.0, 3.0, 4.0])
    assert np.allclose(inv(u), [-0.6, -0.3, 0.0, 0.005, 0.01, 0.1, 1.0, 10.0])
    assert list(ax.get_xticks()) == [-0.5, 0.0, 0.01, 0.1, 1.0, 10.0]
    assert not ax.spines["bottom"].get_visible()
    spine, brk = role("spine"), role("axis_break")
    assert len(spine) == 2 and len(brk) == 2
    left, right = sorted(spine, key=lambda ln: ln.get_xdata()[0])
    assert left.get_xdata()[1] < min(b.get_xdata()[1] for b in brk) and right.get_xdata()[0] > max(
        b.get_xdata()[0] for b in brk)
    assert ax.xaxis.label.get_text() == "(Final cost $-$ bound) / all-fallback"
    lo, hi = ax.get_xlim()
    vals = [v for r in d["rows"] for v in r["values"]]
    assert lo <= min(vals) and hi >= max(vals) and hi >= 20.0
    texts = style.text_sizes(fig)
    assert all(style.TEXT_MIN_PT - 1e-6 <= s <= style.CAPTION_PT + 1e-6 for s, _ in texts)
    assert style.text_overlaps(fig) == []


# ---------------------------------------------------------------------------------------------------------------
# The checks
def test_scope_differing_from_r1_is_refused(tmp_path, monkeypatch):
    mod = module()
    an = analysis()
    r = next(x for x in an["runs"] if in_scope(x) and x["tag"] == "CR-cap-B-latch")
    r["final_rel"] = 0.001                                     # a latched-cap run above the bound that R1 does not count
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(stand_in(tmp_path / "a", an)))
    with pytest.raises(style.StyleError, match="CR-cap-B-latch"):
        mod.build(Inputs())
    an = analysis()
    r = next(x for x in an["runs"] if in_scope(x) and x["tag"] == "Sublet")
    r["final_rel"] = 1e-6                                      # a run of Sublet above the bound
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(stand_in(tmp_path / "b", an)))
    with pytest.raises(style.StyleError, match="Sublet"):
        mod.build(Inputs())
    an = analysis()
    an["runs"] = [x for x in an["runs"] if not (in_scope(x) and x["tag"] == "BL1" and x["week"] == "301")]
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(stand_in(tmp_path / "c", an)))
    with pytest.raises(style.StyleError, match="runs per policy"):
        mod.build(Inputs())


def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    root = tmp_path / "empty"
    root.mkdir()
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit) as e:
        module().main([])
    assert e.value.code == 2 and ANALYSIS in capsys.readouterr().err
    assert not (tmp_path / "pdf").exists() and not (tmp_path / "out").exists()


def test_reduced_input_is_not_written_into_paper(tmp_path, monkeypatch):
    an = analysis()
    an["meta"]["reduced"] = {"week": True, "sens": False}
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(stand_in(tmp_path, an)))
    before = sorted(p.name for p in (REPO / "paper" / "figures").iterdir())
    had = (style.DEFAULT_OUT_DIR / f"{NAME}.json").read_bytes()
    for pdf, out in ((None, tmp_path / "out"), (tmp_path / "pdf", None), (None, None)):
        for k, v in ((style.ENV_PDF_DIR, pdf), (style.ENV_OUT_DIR, out)):
            if v is None:
                monkeypatch.delenv(k, raising=False)
            else:
                monkeypatch.setenv(k, str(v))
        with pytest.raises(SystemExit) as e:
            module().main([])
        assert "reduced" in str(e.value.code)
    # nor from a reduced extract
    p = fixture_payload()
    p["data"]["meta"]["reduced"] = True
    (tmp_path / "x.json").write_text(json.dumps(p))
    with pytest.raises(SystemExit) as e:
        module().main(["--from-extract", str(tmp_path / "x.json")])
    assert "reduced" in str(e.value.code)
    assert sorted(p.name for p in (REPO / "paper" / "figures").iterdir()) == before
    assert (style.DEFAULT_OUT_DIR / f"{NAME}.json").read_bytes() == had
    # with both folders elsewhere the reduced stand-in saves there
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    rep = module().main([])
    assert Path(rep["pdf"]).parent == tmp_path / "pdf"


# ---------------------------------------------------------------------------------------------------------------
# Rebuild
@pytest.fixture
def registry_without_test_figures(monkeypatch):
    for k in [k for k in style.FIGURES if k.startswith("test_")]:
        monkeypatch.delitem(style.FIGURES, k)


def test_rebuild_lists_fig8bound_and_keeps_it_pending(registry_without_test_figures, tmp_path):
    ents = rb.entries()
    by = {e.name: e for e in ents}
    e = by[NAME]
    assert e.kind == "main" and (e.script, e.module) == ("code/sim/figs/fig8_bound.py", "figs.fig8_bound")
    assert rb.MS9_SCRIPTS[NAME] == e.script
    assert e.outputs == ("paper/figures/fig8bound.pdf", "code/sim/out/figs/fig8bound.json",
                         "code/sim/out/figs/fig8bound.png")
    assert e.extract == "code/sim/out/figs/fig8bound.json"
    assert rb.pending_inputs(e) == module().RUN_INPUTS == rb.MS9_RUN_INPUTS[NAME]
    root = tmp_path / "root"
    root.mkdir()
    assert rb.is_pending(root, e)
    assert rb.coverage(root, [e])["pending"] == [NAME]
    (root / ANALYSIS).parent.mkdir(parents=True)
    shutil.copy(REPO / ANALYSIS, root / ANALYSIS)
    assert not rb.is_pending(root, e)
    assert rb.coverage(root, [e])["missing"] == sorted(e.outputs)
    # the repository: the run input and the outputs are there
    assert not rb.is_pending(REPO, e) and all((REPO / p).is_file() for p in e.outputs)
    assert rb.reduced_extracts(REPO, [e]) == []
