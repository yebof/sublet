"""Tests of figs/supp/sf_e11_guard_c.py (figure name sf_e11_guard_c): the compact redraw of the supplement's figure of
the one-way guard (fig:s-sf_e11_guard), W2 x 2.0 in in place of the frozen sf_e11_guard's W2 x 2.5 in.

Quick. The input is the repository's versioned base extract code/sim/out/figs/sf_e11_guard.json; the fixture
tests/fixtures_figs_compact/sf_e11_guard_c.json is what the script writes on it
(tests/fixtures_figs_compact/sf_e11_guard_c_refresh.py). Every file is written under pytest's tmp_path.

- Registration: W2 x 2.0 in, supplementary, below the base's 2.5 in; BASE, no table, no RUN_INPUTS; the base's policy
  set.
- --from-extract on the fixture saves at the registered size with finalize() passing (texts at TICK_PT or LABEL_PT),
  writes the extract it read, and a second redraw gives the same PDF bytes; build() on the repository gives the
  fixture's data, records only the base extract as its source, with its sha256; the versioned outputs are the fixture.
- The data drawn are the base extract's values (a, b and c field by field), and the numbers the caption prints are the
  value registry's entries at the base extract's keys.
- The caption's claims as drawn: (a) a bar per policy and lender at its share, ended by the policy's marker, a dot per
  instance, the lenders named; (b) the medians with their intervals per instance; (c) one ECDF per configuration over
  its runs, markers only below 0.99, the shares at the bound; the legend in (c), one entry per line in the base's
  order, clear of every curve and marker; no legend row.
- The checks: inputs that disagree raise StyleError; a legend moved onto the curves fails; a missing input exits 2;
  a stand-in input tree never writes into paper/ or code/sim/out/figs/.
- The PDF as printed (PyMuPDF): every span between 7 pt and the caption size, inside the page.
- figs/rebuild.py: an ordinary supplementary entry once the script exists, never pending in the repository.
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
from figs.inputs import Inputs

NAME = "sf_e11_guard_c"
BASE = "sf_e11_guard"
FIX = Path(__file__).resolve().parent / "fixtures_figs_compact"
REPO = style.REPO
SOURCE = "code/sim/out/figs/sf_e11_guard.json"
VALUES = REPO / "paper" / "values" / "supp_s_f1.json"
STALE = ("tests/fixtures_figs_compact/sf_e11_guard_c.json is stale: refresh it with "
         "`python tests/fixtures_figs_compact/sf_e11_guard_c_refresh.py` from code/sim")

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs.supp import sf_e11_guard_c
    return sf_e11_guard_c


def base_module():
    from figs.supp import sf_e11_guard
    return sf_e11_guard


def jl(p: Path):
    return json.loads(Path(p).read_text())


def fixture_payload():
    return jl(FIX / f"{NAME}.json")


def base_payload():
    return jl(REPO / SOURCE)


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def stand_in_tree(tmp_path: Path) -> Path:
    root = tmp_path / "tree"
    (root / SOURCE).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(REPO / SOURCE, root / SOURCE)
    return root


def _draw():
    return module().draw(fixture_payload()["data"])


def _axes(fig):
    return [ax for ax in fig.axes if hasattr(ax, "_sublet_rect_in")]


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    mod = module()
    spec, base = style.FIGURES[NAME], style.FIGURES[BASE]
    assert (spec.width, spec.height_in, spec.main) == ("W2", 2.0, False)
    assert (base.width, base.height_in) == ("W2", 2.5)                       # the frozen figure keeps its size
    assert mod.BASE == BASE == style.COMPACT_BASES[NAME] == rb.COMPACT_BASES[NAME]
    assert not hasattr(mod, "TABLES") and not hasattr(mod, "TABLE") and not getattr(mod, "RUN_INPUTS", ())
    assert mod.INPUTS == (SOURCE,)
    assert style.figure_sets()[NAME] == style.figure_sets()[BASE]
    assert set(mod.KEYS) <= set(style.figure_sets()[NAME]) and mod.KEYS == ("bl5_g1", "a7_g1", "bl1_g1")


# ---------------------------------------------------------------------------------------------------------------
# The script on the fixture and on the repository
def test_from_extract_saves_and_is_byte_stable(figs_env):
    mod = module()
    rep = mod.main(["--from-extract", str(FIX / f"{NAME}.json")])
    spec = style.figure_spec(NAME)
    assert abs(rep["width_bp"] - spec.width_in * 72) <= 0.5 and abs(rep["height_bp"] - 2.0 * 72) <= 0.5
    assert rep["pages"] == 1 and rep["outside_page"] == []
    assert set(rep["text_pt"]) == {style.TICK_PT, style.LABEL_PT}
    assert not any("dejavu" in f.lower() for f in rep["fonts"])
    assert Path(rep["pdf"]).parent == figs_env / "pdf"
    assert jl(figs_env / "out" / f"{NAME}.json") == fixture_payload()
    first = Path(rep["pdf"]).read_bytes()
    rep2 = mod.main(["--from-extract", str(figs_env / "out" / f"{NAME}.json")])
    assert Path(rep2["pdf"]).read_bytes() == first


def test_build_on_the_repository_matches_the_fixture(figs_env):
    mod = module()
    inp = Inputs()
    data = json.loads(json.dumps(mod.build(inp), allow_nan=False))
    assert data == fixture_payload()["data"], STALE
    assert inp.sources == [SOURCE] == fixture_payload()["sources"]
    assert data["meta"]["reduced"] is False and data["meta"]["base"] == BASE
    assert data["meta"]["inputs_sha256"] == {SOURCE: hashlib.sha256((REPO / SOURCE).read_bytes()).hexdigest()}
    # the versioned outputs: the extract is the fixture, the PDF and the preview exist
    assert jl(REPO / "code/sim/out/figs" / f"{NAME}.json") == fixture_payload()
    assert (REPO / "paper/supplement/figures" / f"{NAME}.pdf").is_file()
    assert (REPO / "code/sim/out/figs" / f"{NAME}.png").is_file()


# ---------------------------------------------------------------------------------------------------------------
# The data are the base extract's
def test_data_are_the_base_extracts():
    d, b = fixture_payload()["data"], base_payload()["data"]
    assert base_payload()["figure"] == BASE
    for f in ("modes", "mode_labels", "instances"):
        assert d[f] == b[f], f
    for k in module().KEYS:
        assert d["a"][k] == {f: b["a"][k][f] for f in ("tag", "modes", "share", "per_instance")}, k
        assert d["b"][k] == {f: b["b"][k][f] for f in ("tag", "inner", "instance", "median", "ci_lo", "ci_hi", "n")}
        assert d["c"][k] == {f: b["c"][k][f] for f in ("sorted", "n", "n_full", "n_core", "max", "min", "held")}
    for f in ("a_x", "a_y", "b_x", "b_y", "c_x", "c_y", "at_bound"):
        assert d["labels"][f] == b["labels"][f], f


def test_caption_values_are_the_registrys():
    reg = jl(VALUES)
    vals = fixture_payload()["data"]["labels"]["values"]
    assert set(vals) == set(module().CAPTION_VALUES)
    base = base_payload()
    for name, v in vals.items():
        assert (reg[name]["file"], reg[name]["key"]) == (v["file"], v["key"]) == (SOURCE, v["key"]), name
        node = base
        for part in v["key"].split("."):
            node = node[part]
        assert node == v["value"], name
    cap = fixture_payload()["data"]["labels"]["caption"]
    assert "1,394" in cap and "864" in cap and "530" in cap and "28\\%, 41\\% and 44\\%" in cap
    assert "thm:fullmodel" in cap and "conjectured otherwise" in cap and "thm:envelope" in cap
    assert len(cap) < len(base["data"]["labels"]["caption"])


# ---------------------------------------------------------------------------------------------------------------
# The caption's claims as drawn
def test_panel_a_as_drawn():
    mod = module()
    d = fixture_payload()["data"]
    fig = _draw()
    ax = _axes(fig)[0]
    assert [t.get_text() for t in ax.get_yticklabels()] == d["mode_labels"]
    assert ax.get_xlabel() == "Share of runs that abort" and ax.get_ylabel() == "Lender"
    bars = [p for p in ax.patches]
    assert len(bars) == len(mod.KEYS) * len(d["modes"])
    widths = np.array([p.get_width() for p in bars]).reshape(len(mod.KEYS), -1)
    for j, k in enumerate(mod.KEYS):
        assert widths[j].tolist() == pytest.approx(d["a"][k]["share"])
    ends = {ln._sublet_policy: ln for ln in ax.lines if getattr(ln, "_sublet_policy", None)}
    assert list(ends) == list(mod.KEYS)
    for k, ln in ends.items():                       # the policy's marker at each bar's end
        assert list(ln.get_xdata()) == pytest.approx(d["a"][k]["share"])
        assert ln.get_marker() == style.POLICIES[k].marker
    dots = [ln for ln in ax.lines if ln.get_marker() == "o" and ln.get_markerfacecolor() == "black"]
    assert sum(len(ln.get_xdata()) for ln in dots) == sum(len(pi) for k in mod.KEYS for pi in d["a"][k]["per_instance"])
    # the bars of a group 4.3 pt apart at 2.0 in (BAR_GROUP 0.84), more than a marker's 3.5 pt
    y0, y1 = ax.transData.transform([(0, 0), (0, mod.BAR_GROUP / 3)])[:, 1] * 72 / fig.dpi
    assert abs(y1 - y0) == pytest.approx(4.3, abs=0.2) and abs(y1 - y0) > style.MARKER_PT


def test_panels_b_and_c_as_drawn():
    mod = module()
    d = fixture_payload()["data"]
    fig = _draw()
    ax_b, ax_c = _axes(fig)[1:]
    pts = {ln._sublet_policy: ln for ln in ax_b.lines if getattr(ln, "_sublet_policy", None)
           and ln.get_linestyle() in ("None", "none", "")}
    for k in mod.KEYS:
        assert list(pts[k].get_ydata()) == pytest.approx(d["b"][k]["median"])
    assert [t.get_text() for t in ax_b.get_xticklabels()] == d["instances"]
    curves = {ln._sublet_policy: ln for ln in ax_c.lines if getattr(ln, "_sublet_policy", None)}
    assert list(curves) == list(mod.KEYS)
    for k, ln in curves.items():
        r = np.asarray(d["c"][k]["sorted"])
        assert len(ln.get_xdata()) == r.size + 1 and ln.get_drawstyle() == "steps-post"
        assert ln.get_ydata()[-1] == 1.0
        me = np.asarray(ln.get_markevery())
        assert len(me) > 5 and np.all(np.asarray(ln.get_xdata())[me] < mod.AT_BOUND)    # markers stop at 0.99
        assert float(np.mean(r >= mod.AT_BOUND)) == d["labels"]["at_bound"][k]
    assert any(ln.get_xdata()[0] == 1.0 for ln in ax_c.lines if not getattr(ln, "_sublet_policy", None))


def test_legend_in_c():
    mod = module()
    fig = _draw()
    ax_a, ax_b, ax_c = _axes(fig)
    assert not fig.legends and ax_a.get_legend() is None and ax_b.get_legend() is None     # no legend row
    leg = ax_c.get_legend()
    assert [t.get_text() for t in leg.get_texts()] == [style.POLICIES[k].label for k in mod.KEYS]
    assert leg._ncols == 1 and not leg.get_frame_on()
    for h, k in zip(leg.legend_handles, mod.KEYS):
        assert h.get_marker() == style.POLICIES[k].marker and h.get_linestyle() not in ("None", "none", "")
    c, _ = mod.legend_clearance(ax_c, leg)
    assert c >= mod.LEGEND_CLEAR_PT
    # in the upper left, above every curve's share of 0.62 (where all curves are at a ratio of 0.97 or more)
    r = fig.canvas.get_renderer()
    bb = leg.get_window_extent(r).transformed(ax_c.transData.inverted())
    assert bb.y0 > 0.62 and bb.x1 < 0.97
    # the height saved: no legend row, axes 1.5 in high (the base: 1.79 in)
    assert style.axes_rect_in(ax_c)[3] == pytest.approx(2.0 - style.MARGIN_BOTTOM - style.MARGIN_TOP)


def test_a_legend_on_the_curves_fails():
    mod = module()
    fig = _draw()
    ax_c = _axes(fig)[2]
    leg = mod.legend_c(ax_c, list(mod.KEYS))
    leg.set_loc("center")
    with pytest.raises(style.StyleError, match="legend is"):
        mod.check_legend_clear(ax_c, leg)


# ---------------------------------------------------------------------------------------------------------------
# The checks
@pytest.mark.parametrize("edit,match", [
    (lambda p: p.__setitem__("figure", "sf_e11_inst"), "not 'sf_e11_guard'"),
    (lambda p: p["data"]["a"]["a7_g1"]["share"].__setitem__(1, 0.2), "outside its instances' range"),
    (lambda p: p["data"]["b"]["bl1_g1"]["median"].__setitem__(1, 2.0), "outside its interval"),
    (lambda p: p["data"]["c"]["bl5_g1"].__setitem__("n_core", 529), "n_full"),
    (lambda p: p["data"]["labels"]["at_bound"].__setitem__("bl1_g1", 0.5), "labels.at_bound"),
    (lambda p: p["data"]["mode_labels"].__setitem__(6, "corr."), "lender names"),
])
def test_inconsistent_input_is_refused(tmp_path, monkeypatch, edit, match):
    root = stand_in_tree(tmp_path)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    p = jl(root / SOURCE)
    edit(p)
    (root / SOURCE).write_text(json.dumps(p))
    with pytest.raises(style.StyleError, match=match):
        module().build(Inputs())


def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    root = stand_in_tree(tmp_path)
    (root / SOURCE).unlink()
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit) as e:
        module().main([])
    assert e.value.code == 2 and SOURCE in capsys.readouterr().err
    assert not (tmp_path / "pdf").exists()


def test_stand_in_tree_is_never_written_into_paper(tmp_path, monkeypatch):
    root = stand_in_tree(tmp_path)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    pdfs = REPO / "paper" / "supplement" / "figures"
    before = {p.name: p.stat().st_mtime_ns for p in pdfs.iterdir()}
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
    assert {p.name: p.stat().st_mtime_ns for p in pdfs.iterdir()} == before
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
# The PDF as printed
def test_print_check_in_the_pdf(figs_env):
    fitz = pytest.importorskip("fitz")
    rep = module().main(["--from-extract", str(FIX / f"{NAME}.json")])
    page = fitz.open(rep["pdf"])[0]
    spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", []) for s in ln["spans"]
             if s["text"].strip()]
    sizes = [s["size"] for s in spans]
    assert min(sizes) >= style.TICK_PT - 0.05 and max(sizes) <= style.CAPTION_PT + 0.01
    text = page.get_text()
    for word in ("correlated", "i.i.d. 0.0124", "Lagged RetroRenting + one-way guard", "PD heuristic",
                 "Greedy + one-way guard", "Instance", "certificate bound", "Share of runs"):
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


def test_rebuild_entry_is_ordinary(registry_without_test_figures, tmp_path):
    e = {x.name: x for x in rb.entries()}[NAME]
    assert (e.kind, e.script, e.module) == ("supp", rb.COMPACT_SCRIPTS[NAME], f"figs.supp.{NAME}")
    assert e.outputs == (f"paper/supplement/figures/{NAME}.pdf", f"code/sim/out/figs/{NAME}.json",
                         f"code/sim/out/figs/{NAME}.png")
    assert e.run_inputs == () and not rb.is_pending(REPO, e) and not rb.is_pending(tmp_path, e)
    cov = rb.coverage(REPO, [e])
    assert cov["missing"] == [] and cov["errors"] == [] and cov["pending"] == []    # its outputs exist, not reduced
    assert base_module().NAME == BASE
