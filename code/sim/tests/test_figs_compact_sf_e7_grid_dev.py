"""Tests of the compact redraw figs/supp/sf_e7_grid_dev_c.py (figure sf_e7_grid_dev_c) of the frozen sf_e7_grid_dev
(part grid, development-exposed).

Quick. The input is the base's versioned extract code/sim/out/figs/sf_e7_grid_dev.json; the fixture extract
tests/fixtures_figs_compact/sf_e7_grid_dev_c.json is what the script writes on it
(tests/fixtures_figs_compact/sf_e7_grid_dev_c_refresh.py). Every file is written under pytest's tmp_path.

- Registration: W2 x 1.9 in (the base: W2 x 2.4 in), supplementary, the base's set; BASE, no tables, no RUN_INPUTS.
- --from-extract on the fixture saves at the registered size with finalize() passing, writes the extract it read, and a
  second redraw gives the same PDF bytes; build() on the repository gives the fixture's data, reads only the base
  extract, records its sha256 and is not reduced; the versioned extract is the fixture.
- Values: every plotted number equals the base extract's (a: median, lo, hi per series; b: r0_tr and W0), and W0 is
  at least the trace median in every cell; a base whose S disagrees with its W0 is refused.
- As drawn: (a) markers at the medians, own y axis; (b) markers at the trace medians and one cap per cell at W0, the
  dashed threshold at 1 + y_S and its label; the caps above the threshold are exactly those of the series that fail
  criterion S (critical-ratio renting at I2 and I4, RetroRenting-style, lagged at I2), and the four that hold have none.
- The legend column: the seven keys top to bottom in the legend order (the slots' left-to-right order in both panels),
  then the encoding key; right of (b), inside the page; no legend row.
- A missing input exits 2 naming the file; a stand-in tree never writes into paper/ or code/sim/out/figs/.
- figs/rebuild.py: an ordinary supplementary entry from its script, not pending in the repository.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from figs import rebuild as rb
from figs import style

NAME = "sf_e7_grid_dev_c"
BASE = "sf_e7_grid_dev"
FIX = Path(__file__).resolve().parent / "fixtures_figs_compact"
REPO = style.REPO
BASE_EXTRACT = f"code/sim/out/figs/{BASE}.json"
STALE = (f"tests/fixtures_figs_compact/{NAME}.json is stale: refresh it with "
         f"`python tests/fixtures_figs_compact/{NAME}_refresh.py` from code/sim")

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs.supp import sf_e7_grid_dev_c
    return sf_e7_grid_dev_c


def fixture_payload():
    return json.loads((FIX / f"{NAME}.json").read_text())


def base_data():
    return json.loads((REPO / BASE_EXTRACT).read_text())["data"]


def jl(p):
    return json.loads(Path(p).read_text())


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def stand_in_tree(tmp_path: Path) -> Path:
    root = tmp_path / "tree"
    (root / BASE_EXTRACT).parent.mkdir(parents=True)
    shutil.copy(REPO / BASE_EXTRACT, root / BASE_EXTRACT)
    return root


# ---------------------------------------------------------------------------------------------------------------
# registration
def test_registered():
    mod = module()
    spec, bspec = style.FIGURES[NAME], style.FIGURES[BASE]
    assert (spec.width, spec.height_in, spec.main) == ("W2", 1.9, False)
    assert (bspec.width, bspec.height_in) == ("W2", 2.4)
    assert mod.NAME == NAME and mod.BASE == BASE == style.COMPACT_BASES[NAME]
    assert mod.KEYS == style.SUPP_POLICIES_COMPACT[NAME] == style.figure_sets()[BASE]
    assert not hasattr(mod, "TABLES") and not hasattr(mod, "TABLE") and not getattr(mod, "RUN_INPUTS", ())


# ---------------------------------------------------------------------------------------------------------------
# the script on the fixture and on the repository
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
    from figs.inputs import Inputs
    mod = module()
    inp = Inputs()
    data = json.loads(json.dumps(mod.build(inp), allow_nan=False))
    assert data == fixture_payload()["data"], STALE
    assert inp.sources == [BASE_EXTRACT] == fixture_payload()["sources"]
    meta = data["meta"]
    assert meta["reduced"] is False and meta["base"] == BASE
    assert meta["inputs_sha256"] == {BASE_EXTRACT: hashlib.sha256((REPO / BASE_EXTRACT).read_bytes()).hexdigest()}
    assert jl(style.DEFAULT_OUT_DIR / f"{NAME}.json") == fixture_payload()


# ---------------------------------------------------------------------------------------------------------------
# values against the base extract
def test_values_are_the_base_extracts():
    d, b = fixture_payload()["data"], base_data()
    assert d["a"]["alignments"] == b["a"]["alignments"] and d["a"]["max_range"] == b["a"]["max_range"]
    assert set(d["a"]["series"]) == set(module().A_SLOTS)
    for key, s in d["a"]["series"].items():
        for f in ("median", "lo", "hi", "n"):
            assert s[f] == b["a"]["series"][key][f], (key, f)
    q, bq = d["q44"], b["q44"]
    assert q["instances"] == bq["instances"] and q["y_S"] == bq["y_S"]
    assert set(q["series"]) == set(module().Q_SLOTS)
    for key, s in q["series"].items():
        for f in ("r0_tr", "W0", "S"):
            assert s[f] == bq["series"][key][f], (key, f)
        assert all(w >= r for r, w in zip(s["r0_tr"], s["W0"])), key        # every segment runs upward
    # the caption's claims of the old figure, as data
    thr = 1.0 + q["y_S"]
    assert {k for k, s in q["series"].items() if s["S"] is False} == {"a9", "bl5_lag"}
    assert {k for k, s in q["series"].items() if s["S"] is True} == {"sublet_v2", "bl1_gp", "bl1_g1", "bl5_g1"}
    assert d["a"]["series"]["a9"]["n"] == [1, 1, 1, 1] and round(d["a"]["max_range"], 3) == 0.017
    above = {(k, q["instances"][i]) for k, s in q["series"].items() for i, w in enumerate(s["W0"]) if w > thr}
    assert above == {("a9", "I2"), ("a9", "I4"), ("bl5_lag", "I2")}


def test_inconsistent_base_is_refused(tmp_path, monkeypatch):
    root = stand_in_tree(tmp_path)
    p = jl(root / BASE_EXTRACT)
    p["data"]["q44"]["series"]["a9"]["S"] = True
    (root / BASE_EXTRACT).write_text(json.dumps(p))
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    from figs.inputs import Inputs
    with pytest.raises(style.StyleError, match="criterion S"):
        module().build(Inputs())


# ---------------------------------------------------------------------------------------------------------------
# as drawn
def _draw():
    return module().draw(fixture_payload()["data"])


def _caps(ax):
    return [ln for ln in ax.lines if hasattr(ln, "_sublet_cap")]


def test_panels_caps_and_threshold():
    mod = module()
    d = fixture_payload()["data"]
    fig = _draw()
    ax_a, ax_b = [ax for ax in fig.axes if hasattr(ax, "_sublet_rect_in")]
    assert ax_a.get_ylabel() == d["labels"]["y"] and ax_b.get_ylabel() == ""
    lo, hi = ax_a.get_ylim()
    assert lo < 0.54 and 0.889 < hi < 1.0                    # (a) on its own axis, the level 1 out of range
    q = d["q44"]
    thr = 1.0 + q["y_S"]
    dashed = [ln for ln in ax_b.lines if getattr(ln, "_sublet_role", "") == "reference"
              and ln.get_linestyle() not in ("-", "solid")]
    assert len(dashed) == 1 and np.allclose(dashed[0].get_ydata(), thr)
    assert any(t.get_text() == d["labels"]["threshold"].format(v=thr) for t in ax_b.texts)
    caps = _caps(ax_b)
    n = len(q["instances"])
    assert len(caps) == len(mod.Q_SLOTS) * n
    for key, s in q["series"].items():
        ys = sorted(c._sublet_cap[1] for c in caps if c._sublet_cap[0] == key)
        assert ys == sorted(s["W0"]), key
        # the marker at the trace median of every instance
        mk = [ln for ln in ax_b.lines if getattr(ln, "_sublet_policy", None) == key]
        assert len(mk) == 1 and list(mk[0].get_ydata()) == s["r0_tr"], key
    over = {c._sublet_cap[0] for c in caps if c._sublet_cap[1] > thr}
    assert over == {k for k, s in q["series"].items() if s["S"] is False}
    # every cap inside the axes, a few pt wide
    to_pt = 72.0 / fig.dpi
    bb = ax_b.get_window_extent(fig.canvas.get_renderer())
    for c in caps:
        (x0, y0), (x1, _) = ax_b.transData.transform(np.column_stack([c.get_xdata(), c.get_ydata()]))
        assert abs((x1 - x0) * to_pt - 2 * mod.CAP_HALF_PT) < 0.05
        assert bb.x0 <= x0 and x1 <= bb.x1 and bb.y0 <= y0 <= bb.y1
    for key, s in d["a"]["series"].items():
        mk = [ln for ln in ax_a.lines if getattr(ln, "_sublet_policy", None) == key]
        assert len(mk) == 1 and list(mk[0].get_ydata()) == s["median"], key


def test_legend_column():
    mod = module()
    fig = _draw()
    legs = [lg for lg in fig.legends if getattr(lg, "_sublet_role", "") == "legend_column"]
    assert len(legs) == 2 and not [lg for lg in fig.legends if getattr(lg, "_sublet_role", "") == "legend_row"]
    top, bottom = legs
    names = [t.get_text() for t in top.get_texts()]
    order = style.legend_order(mod.KEYS)
    assert names == [style.POLICIES[k].label for k in order]
    # top to bottom of the legend is left to right in both panels' groups
    assert list(mod.A_SLOTS) == [k for k in order if k in mod.A_SLOTS]
    assert list(mod.Q_SLOTS) == [k for k in order if k in mod.Q_SLOTS]
    lab = fixture_payload()["data"]["labels"]
    assert [t.get_text() for t in bottom.get_texts()] == [lab["key_trace"], lab["key_w0"]]
    r = fig.canvas.get_renderer()
    ax_b = [ax for ax in fig.axes if hasattr(ax, "_sublet_rect_in")][1]
    xb = ax_b.get_window_extent(r).x1
    W = fig.get_size_inches()[0] * fig.dpi
    for lg in legs:
        e = lg.get_window_extent(r)
        assert e.x0 > xb and e.x1 <= W - style.MARGIN_RIGHT * fig.dpi + 1e-6
    assert bottom.get_window_extent(r).y1 < top.get_window_extent(r).y0
    assert style.text_overlaps(fig) == []


def test_print_check_in_the_pdf(figs_env):
    fitz = pytest.importorskip("fitz")
    rep = module().main(["--from-extract", str(FIX / f"{NAME}.json")])
    page = fitz.open(rep["pdf"])[0]
    spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", []) for s in ln["spans"]
             if s["text"].strip()]
    sizes = [s["size"] for s in spans]
    assert min(sizes) >= style.SCRIPT_MIN_PT - 0.05 and max(sizes) <= style.CAPTION_PT + 0.01
    text = page.get_text()
    for word in ("End-to-end week", "held-out cells", "Sublet", "Critical-ratio renting", "Trace lender", "Worst case",
                 "I4", "Instance"):
        assert word in text, word
    w, h = page.rect.width, page.rect.height
    for s in spans:
        x0, y0, x1, y1 = s["bbox"]
        assert x0 >= -0.5 and y0 >= -0.5 and x1 <= w + 0.5 and y1 <= h + 0.5, s["text"]


LATEX_TRIM_BOTTOM_PT = 8.3          # the supplement includes the PDF with trim=0 8.3pt 0 0,clip (as the base's bottom)


def test_bottom_trim_cuts_no_ink(figs_env):
    """The supplement trims the PDF's bottom 8.3 pt (its white below the x labels): no ink lies there, and the x label
    ends less than 2 pt above it, so the trim removes white only and leaves no white band."""
    fitz = pytest.importorskip("fitz")
    rep = module().main(["--from-extract", str(FIX / f"{NAME}.json")])
    page = fitz.open(rep["pdf"])[0]
    dpi = 600
    pix = page.get_pixmap(dpi=dpi, alpha=False, colorspace=fitz.csGRAY)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)
    ink_rows = np.nonzero((img < 250).any(axis=1))[0]
    last_ink_pt = (ink_rows.max() + 1) * 72.0 / dpi
    bottom_white_pt = page.rect.height - last_ink_pt
    assert LATEX_TRIM_BOTTOM_PT < bottom_white_pt < LATEX_TRIM_BOTTOM_PT + 2.0, bottom_white_pt


def test_caption_draft_names_only_the_failing_series():
    d = fixture_payload()["data"]
    cap = d["labels"]["caption"]
    fails = [style.POLICIES[k].label for k, s in d["q44"]["series"].items() if s["S"] is False]
    assert f"fails only for {' and '.join(fails)}" in cap and "holds" not in cap
    assert "Separate y axes" in cap and "line to a cap" in cap
    assert f"at most {d['a']['max_range']:.3f}" in cap and style.POLICIES["a9"].label in cap.split("with their range")[0]


# ---------------------------------------------------------------------------------------------------------------
# inputs
def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    root = tmp_path / "empty"
    root.mkdir()
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit) as e:
        module().main([])
    assert e.value.code == 2 and BASE_EXTRACT in capsys.readouterr().err
    assert not (tmp_path / "pdf").exists()


def test_stand_in_tree_is_never_written_into_paper(tmp_path, monkeypatch):
    root = stand_in_tree(tmp_path)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    pdfs = REPO / "paper" / "supplement" / "figures"
    before = sorted(p.name for p in pdfs.iterdir())
    had = {p: (style.DEFAULT_OUT_DIR / p).read_bytes() for p in (f"{NAME}.json", f"{NAME}.png")
           if (style.DEFAULT_OUT_DIR / p).is_file()}
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit, match="stand-in"):
        module().main([])
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.delenv(style.ENV_OUT_DIR, raising=False)
    with pytest.raises(SystemExit, match="stand-in"):
        module().main([])
    assert sorted(p.name for p in pdfs.iterdir()) == before
    assert {p: (style.DEFAULT_OUT_DIR / p).read_bytes() for p in had} == had
    # a reduced extract is refused the same way
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    p = fixture_payload()
    p["data"]["meta"]["reduced"] = True
    (tmp_path / "red.json").write_text(json.dumps(p))
    with pytest.raises(SystemExit, match="stand-in"):
        module().main(["--from-extract", str(tmp_path / "red.json")])
    # with both folders elsewhere the stand-in tree draws
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    rep = module().main([])
    assert Path(rep["pdf"]).is_file() and jl(tmp_path / "out" / f"{NAME}.json")["data"]["meta"]["reduced"] is True


# ---------------------------------------------------------------------------------------------------------------
# the rebuild entry
@pytest.fixture
def registry_without_test_figures(monkeypatch):
    for k in [k for k in style.FIGURES if k.startswith("test_")]:
        monkeypatch.delitem(style.FIGURES, k)


def test_rebuild_entry_is_ordinary(registry_without_test_figures, tmp_path):
    by = {e.name: e for e in rb.entries()}
    e = by[NAME]
    assert (e.kind, e.script, e.module) == ("supp", f"code/sim/figs/supp/{NAME}.py", f"figs.supp.{NAME}")
    assert e.outputs == (f"paper/supplement/figures/{NAME}.pdf", f"code/sim/out/figs/{NAME}.json",
                         f"code/sim/out/figs/{NAME}.png")
    assert e.run_inputs == ()
    assert not rb.is_pending(REPO, e) and rb.coverage(REPO, [e])["missing"] == []
    assert rb.reduced_extracts(REPO, [e]) == []
