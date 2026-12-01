"""Tests of Fig. 6, figs/fig8_loss.py (figure name fig8loss; registry block MS9): the measured revocation
loss against Section IV's bounds.

Quick. The inputs are the repository's versioned files (code/sim/out/figs/fig5.json, fig6.json and
code/theory_checks/c3/o1/out/o1_lb.json); the fixture extract tests/fixtures_figs_ms9/fig8loss.json is what the script
writes on them (tests/fixtures_figs_ms9/fig8loss_refresh.py). Every file is written under pytest's tmp_path.

- Registration: W1 x 1.95 in, main text, the set (rr_renew_ad, rr_renew, marking) passing check_policies, no (marker,
  fill) twice; RUN_INPUTS empty; the print sheet orders fig8loss after fig8bound.
- --from-extract on the fixture saves at the registered size with finalize() passing (texts at TICK_PT or LABEL_PT),
  writes the extract it read, and a second redraw gives the same PDF bytes.
- build() on the repository gives the fixture's data, records only the three inputs as sources (result files), and
  meta: not reduced, each input's sha256.
- Value oracles, recomputed from the primary files independently of the script: (b)'s three series and their
  intervals from code/sim/out/e10/summary.json (a.adaptive.16, a.safe_site.16, a.iid_step.16), its bounds from
  o1_lb.json's table A and e10's bounds.16; (a)'s instances from E1's tight family, c3_benchmark and the small-rho
  check; the m = 64 values the value registry prints (ev.l.rr.m64, ev.l.lba.m64, ev.l.mark.m64; also ev.l.t3000,
  ev.l.t60 and the caption's ev9.loss.rho, whose entry U5b adds) are the extract's labels.values, at the registry's
  file and key.
- (b)'s bounds as drawn (data.b.lines): table A's values and E10's at m = 32, the limit through every hexagon; the
  caption draft names Theorems 1(b) and 2(a), the dotted lower bounds, the orange shading, and no bars.
- The checks: inputs that disagree (fig6's LB_A, fig5's adaptive RR-renew off its limit) raise StyleError; a missing
  input exits 2 and names the file; a stand-in input tree never writes into paper/figures/ or code/sim/out/figs/.
- Text sizes and print checks: every text at 7 pt or the caption size (letters, titles and x labels at the caption
  size); in the PDF as printed (PyMuPDF), every span between 4.9 pt (a first-level script) and 7.97 pt, the drawn
  labels present, every text inside the page; direct labels clear of every marker (and a label moved onto a marker
  fails); the two panels share one y axis starting at Y_FLOOR, (b)'s letter right of (a)'s axes; no legend: the
  three series of (b) labeled along their lines in their colour, rotated and clear of every marker and other line;
  LB_A and LB_C dotted above the policy lines, with no ribbon; the tight family's filled circles above the larger
  open ones; the trace instances as their bound brackets (a thin grey line from lo to hi with caps), side by side
  about their true rho, their caps clear of one another; the markers of (a) clear of one another (and the rho < 2
  diamond at 1.9, drawn, fails); an interval of (b) that reaches beyond its marker fails (the caption's claim).
- figs/rebuild.py: fig8loss listed as a main entry from its script, with no run inputs: never pending.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import pytest
from matplotlib import colors as mpl_colors

from figs import print_sheet, style
from figs import rebuild as rb
from figs.inputs import Inputs

NAME = "fig8loss"
FIX = Path(__file__).resolve().parent / "fixtures_figs_ms9"
REPO = style.REPO
OUT = REPO / "code" / "sim" / "out"
STALE = ("tests/fixtures_figs_ms9/fig8loss.json is stale (the script's data changed): refresh it with "
         "`python tests/fixtures_figs_ms9/fig8loss_refresh.py` from code/sim")

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs import fig8_loss
    return fig8_loss


def fixture_payload():
    return json.loads((FIX / f"{NAME}.json").read_text())


def jl(p: Path):
    return json.loads(Path(p).read_text())


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def stand_in_tree(tmp_path: Path) -> Path:
    """A copy of the three inputs under tmp_path, in the repository's layout."""
    root = tmp_path / "tree"
    for rel in module().INPUTS:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / rel, root / rel)
    return root


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    mod = module()
    spec = style.FIGURES[NAME]
    assert (spec.width, spec.height_in, spec.main) == ("W1", 1.95, True)
    keys = style.FIGURE_POLICIES[NAME]
    assert keys == mod.KEYS == ("rr_renew_ad", "rr_renew", "marking")
    style.check_policies(keys)
    pairs = [(style.POLICIES[k].marker, style.POLICIES[k].fill) for k in keys]
    assert len(pairs) == len(set(pairs))
    assert mod.RUN_INPUTS == () and mod.INPUTS == ("code/sim/out/figs/fig5.json", "code/sim/out/figs/fig6.json",
                                                   "code/theory_checks/c3/o1/out/o1_lb.json")
    main = print_sheet.main_figures()
    assert main.index(NAME) == main.index("fig8bound") + 1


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
    assert all(style.check_source(s) == s for s in inp.sources)
    assert data["meta"]["reduced"] is False
    assert data["meta"]["inputs_sha256"] == {n: hashlib.sha256((REPO / n).read_bytes()).hexdigest()
                                             for n in mod.INPUTS}
    # the versioned extract is the fixture
    assert jl(OUT / "figs" / f"{NAME}.json") == fixture_payload()


# ---------------------------------------------------------------------------------------------------------------
# Value oracles (independent of the script)
def test_value_oracles_b():
    d = fixture_payload()["data"]["b"]
    e10 = jl(OUT / "e10" / "summary.json")
    o1 = jl(REPO / "code/theory_checks/c3/o1/out/o1_lb.json")
    assert d["rho"] == 16
    for key, sched, tag in (("rr_renew_ad", "adaptive", "RR"), ("rr_renew", "safe_site", "RR"),
                            ("marking", "iid_step", "MARK")):
        blk = e10["a"][sched]["16"]
        ms = sorted(blk, key=float)
        assert d[key]["m"] == [float(m) for m in ms], key
        assert d[key]["ratio"] == [blk[m][tag]["ratio"] for m in ms], key
        if key != "rr_renew_ad":
            assert d[key]["ci_lo"] == [blk[m][tag]["ci95"][0] for m in ms], key
            assert d[key]["ci_hi"] == [blk[m][tag]["ci95"][1] for m in ms], key
    # RR-renew under the adaptive lender attains the limit at every m (E10's bounds), and the limit is rho m/(m+rho-1)
    for m, v in zip(d["rr_renew_ad"]["m"], d["rr_renew_ad"]["ratio"]):
        assert v == e10["bounds"]["16"][f"{m:g}"]["limit"]
        assert abs(v - 16 * m / (m + 15)) <= 1e-12
    rows = {int(r["m"]): r for r in o1["A"] if r["rho"] == 16 and str(r["m"]).isdigit()}
    th = d["theory"]
    for field in ("adaptive_T4", "LB_A", "LB_C", "UB_I1", "UB_I2"):
        want_m = [m for m in (2, 3, 4, 8, 16, 64) if not (field == "LB_A" and m < 3)]
        assert th[field]["m"] == want_m, field
        assert th[field]["value"] == [float(rows[m][field]) for m in want_m], field
        for m, v in zip(want_m, th[field]["value"]):       # the theory check's bounds agree with E10's driver's
            b = e10["bounds"]["16"].get(str(m))
            if b is None:
                continue
            other = {"adaptive_T4": "limit", "LB_C": "LB_C_max", "UB_I2": "two_h_m_plus_1"}.get(field, field)
            if b.get(other) is not None:
                assert abs(v - b[other]) <= 1e-9 * max(1.0, v), (field, m)
    assert th["UB_I1"]["value"] == [min(16.0, 2.0 * m) for m in th["UB_I1"]["m"]]
    # Marking stays below RR-renew (private) from m = 4 on: the shaded region exists
    assert all(p > q for p, q in zip(d["rr_renew"]["ratio"][1:], d["marking"]["ratio"][1:]))


def test_value_oracles_a():
    d = fixture_payload()["data"]["a"]
    c3 = jl(REPO / "code/theory_checks/c3/out/c3_benchmark.json")
    tf = jl(OUT / "e1" / "tight_family.json")["rows"]
    t_big = max(float(r["T"]) for r in tf)
    big = sorted((r for r in tf if float(r["T"]) == t_big), key=lambda r: float(r["rho"]))
    assert d["tight_T3000"]["T"] == t_big == 3000
    assert d["tight_T3000"]["ratio"] == [float(r["ratio"]) for r in big]
    a60 = sorted(c3["a"], key=lambda r: r["rho"])
    assert d["tight_T60"]["ratio"] == [r["OPTeager_over_OPTnone"] for r in a60] and d["tight_T60"]["T"] == 60
    rand = [pr["eager_over_omega"] for b in c3["b"] for pr in b["per_rate"]]
    assert d["random_core"]["ratio"] == rand
    small = (REPO / "code/theory_checks/c3/audit/out/a1_lemma2_tight_small_rho.txt").read_text()
    assert all(f"ratio={v:.3f}" in small for v in d["small_rho"]["ratio"]) and max(d["small_rho"]["rho"]) < 2
    assert d["bound"]["value"] == [max(2.0, r) for r in d["bound"]["rho"]]
    # the tight family stays below max(2, rho) and reaches rho within 2% at T = 3000
    for r, v in zip(d["tight_T3000"]["rho"], d["tight_T3000"]["ratio"]):
        assert 0.98 * r <= v <= max(2.0, r)


def test_bounds_as_drawn():
    """(b)'s bounds as drawn (data.b.lines): table A's values at its m and E10's equal values at m = 32 (the bounds of
    code/sim/out/e10/summary.json), so that each passes through its value at every measured m."""
    d = fixture_payload()["data"]["b"]
    e10 = jl(OUT / "e10" / "summary.json")["bounds"]["16"]
    th, lines = d["theory"], d["lines"]
    other = {"adaptive_T4": "limit", "LB_A": "LB_A", "LB_C": "LB_C_max", "UB_I2": "two_h_m_plus_1"}
    for field, ln in lines.items():
        assert ln["m"] == sorted(ln["m"]) and set(th[field]["m"]) <= set(ln["m"]), field
        for m, v in zip(th[field]["m"], th[field]["value"]):
            assert ln["value"][ln["m"].index(m)] == v, (field, m)
        for m, v in zip(ln["m"], ln["value"]):
            if m not in th[field]["m"]:
                assert m == 32.0 and field in other, (field, m)
                assert v == pytest.approx(e10["32"][other[field]], rel=1e-12), field
    assert 32.0 in lines["adaptive_T4"]["m"] and lines["UB_I1"] == th["UB_I1"]
    # the hexagons lie on the limit as drawn, at every m
    lim = dict(zip(lines["adaptive_T4"]["m"], lines["adaptive_T4"]["value"]))
    for m, v in zip(d["rr_renew_ad"]["m"], d["rr_renew_ad"]["ratio"]):
        assert v == pytest.approx(lim[m], rel=1e-12)


def test_caption_draft():
    cap = fixture_payload()["data"]["labels"]["caption"]
    assert "bars" not in cap and "pale bands" not in cap and "dotted: lower" in cap and "grey solid: limit" in cap
    assert "orange shading" in cap and "smaller than the marks" in cap
    assert "Theorem 1(b)'s tight instance" in cap and "Theorem 2(a)'s adaptive lender" in cap
    assert "Theorem 4" not in cap and "Theorem 5" not in cap


def test_registry_values():
    """The m = 64 points and the caption's values are the value registry's entries (paper/values/evaluation.json),
    at the registry's file and key; ev9.loss.rho is added by U5b (checked only once it is there)."""
    vals = fixture_payload()["data"]["labels"]["values"]
    reg = jl(REPO / "paper" / "values" / "evaluation.json")
    f6 = jl(OUT / "figs" / "fig6.json")
    assert vals["ev.l.rr.m64"]["value"] == f6["data"]["rr_renew"]["ratio"][5] and f6["data"]["rr_renew"]["m"][5] == 64
    assert vals["ev.l.lba.m64"]["value"] == f6["data"]["LB_A"]["value"][4] and f6["data"]["LB_A"]["m"][4] == 64
    assert vals["ev.l.mark.m64"]["value"] == f6["data"]["marking"]["ratio"][5] and f6["data"]["marking"]["m"][5] == 64
    assert (round(vals["ev.l.rr.m64"]["value"], 2), round(vals["ev.l.lba.m64"]["value"], 2),
            round(vals["ev.l.mark.m64"]["value"], 2)) == (8.57, 8.23, 2.81)
    for name, v in vals.items():
        if name not in reg:
            assert name == "ev9.loss.rho", name
            continue
        assert (reg[name]["file"], reg[name]["key"]) == (v["file"], v["key"]), name
    assert vals["ev9.loss.rho"]["value"] == 16 and vals["ev.l.t3000"]["value"] == 3000 and vals["ev.l.t60"]["value"] == 60
    b = fixture_payload()["data"]["b"]
    assert b["rr_renew"]["ratio"][-1] == vals["ev.l.rr.m64"]["value"]
    assert b["theory"]["LB_A"]["value"][-1] == pytest.approx(vals["ev.l.lba.m64"]["value"], rel=1e-12)
    assert b["marking"]["ratio"][-1] == vals["ev.l.mark.m64"]["value"]


# ---------------------------------------------------------------------------------------------------------------
# The checks
def test_inconsistent_inputs_are_refused(tmp_path, monkeypatch):
    mod = module()
    root = stand_in_tree(tmp_path)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    for rel, edit, match in (
            ("code/sim/out/figs/fig6.json", lambda p: p["data"]["LB_A"]["value"].__setitem__(4, 8.3), "LB_A"),
            ("code/sim/out/figs/fig5.json", lambda p: p["data"]["c"]["rr_renew"]["ratio"].__setitem__(2, 5.6),
             "adaptive lender"),
            ("code/sim/out/figs/fig6.json", lambda p: p["data"].__setitem__("rho", 4), "rho")):
        f = root / rel
        good = f.read_text()
        p = json.loads(good)
        edit(p)
        f.write_text(json.dumps(p))
        with pytest.raises(style.StyleError, match=match):
            mod.build(Inputs())
        f.write_text(good)
    assert json.loads(json.dumps(mod.build(Inputs())))["meta"]["reduced"] is True


def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    root = stand_in_tree(tmp_path)
    (root / "code/theory_checks/c3/o1/out/o1_lb.json").unlink()
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit) as e:
        module().main([])
    assert e.value.code == 2 and "code/theory_checks/c3/o1/out/o1_lb.json" in capsys.readouterr().err
    assert not (tmp_path / "pdf").exists()


def test_stand_in_tree_is_never_written_into_paper(tmp_path, monkeypatch):
    root = stand_in_tree(tmp_path)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    pdfs = REPO / "paper" / "figures"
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
    assert not (tmp_path / "pdf").exists() and not (tmp_path / "out").exists()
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
# text and print checks, layout
def _draw():
    return module().draw(fixture_payload()["data"])


def test_texts_layout_and_labels():
    mod = module()
    fig = _draw()
    r = fig.canvas.get_renderer()
    ax_a, ax_b = [ax for ax in fig.axes if hasattr(ax, "_sublet_rect_in")]
    # one y axis, shared; (b) without y tick labels; no y label (the titles name the ratios)
    assert ax_b.get_shared_y_axes().joined(ax_a, ax_b)
    assert not any(t.get_visible() and t.get_text() for t in ax_b.get_yticklabels())
    assert ax_a.get_ylabel() == "" and ax_b.get_ylabel() == ""
    # letters, titles and x labels at the caption size, everything else at 7 pt
    texts = [t for t in fig.texts if t.get_text().strip()]
    letters = [t for t in texts if getattr(t, "_sublet_role", "") == "panel_letter"]
    assert [t.get_text() for t in letters] == ["(a)", "(b)"]
    titles = [t for t in texts if t not in letters]
    lab = fixture_payload()["data"]["labels"]
    assert [t.get_text() for t in titles] == [lab["a_title"], lab["b_title"]]
    for t in letters + titles + [ax_a.xaxis.label, ax_b.xaxis.label]:
        assert t.get_fontsize() == pytest.approx(style.LABEL_PT)
    for ax in (ax_a, ax_b):
        for t in ax.texts:
            if t.get_text().strip():
                assert t.get_fontsize() == pytest.approx(style.TICK_PT), t.get_text()
    # each title on its letter's baseline, right of it; (b)'s letter right of (a)'s axes
    for letter, title in zip(letters, titles):
        assert title.get_position()[1] == letter.get_position()[1]
        assert title.get_window_extent(r).x0 > letter.get_window_extent(r).x1
    assert letters[1].get_window_extent(r).x0 >= ax_a.get_window_extent(r).x1 - 1e-6
    # direct labels of (a): every marker kind named, inside the axes, clear of every marker
    a_lab = [t for t in ax_a.texts if getattr(t, "_sublet_role", "") == "direct_label"]
    assert sorted(t.get_text() for t in a_lab) == sorted(lab["a_direct"].values())
    for ax in (ax_a, ax_b):                     # every label inside its axes (theory labels: the label column)
        box = ax.get_window_extent(r)
        for t in ax.texts:
            if t.get_text().strip():
                bb = t.get_window_extent(r)
                assert box.x0 <= bb.x0 and bb.x1 <= box.x1 + 1 and box.y0 <= bb.y0 and bb.y1 <= box.y1 + 1, \
                    t.get_text()
    mod.check_labels_clear(ax_a, a_lab)
    # (b)'s five theory labels, each once; 2 h_m + 1 named without min(rho, .), which it equals at every m drawn
    names = sorted(t.get_text() for t in ax_b.texts if getattr(t, "_sublet_role", "").startswith("theory_label"))
    assert names == sorted(lab["b_theory"].values())
    assert lab["b_theory"]["UB_I2"] == r"$2h_m+1$" and lab["b_theory"]["adaptive_T4"] == "limit"
    assert max(fixture_payload()["data"]["b"]["lines"]["UB_I2"]["value"]) < 16
    # no legend: the three series of (b) labeled along their lines, in their colour
    assert fig.legends == []
    assert lab["b_direct"] == {"adaptive_T4": "adaptive", "rr_renew": "private", "marking": "public"}
    direct = {getattr(t, "_sublet_role", "").split(":")[1]: t for t in ax_b.texts
              if getattr(t, "_sublet_role", "").startswith("direct_label:")}
    assert {k: t.get_text() for k, t in direct.items()} == lab["b_direct"]
    for k, t in direct.items():
        key = "rr_renew_ad" if k == "adaptive_T4" else k
        assert t.get_color() == style.readable_on_white(style.POLICIES[key].color), k
        assert t.get_rotation() != 0.0 and mod.rotated_clearance(ax_b, t)[0] >= 0.0, k
    # the y axis starts at Y_FLOOR, so that the marks at a ratio of 1 clear the x spine
    assert ax_a.get_ylim()[0] == pytest.approx(mod.Y_FLOOR)
    # the titles in the paper's notation, with no spaces around the slash
    assert lab["a_title"] == r"$\mathrm{OPT}_{\mathrm{eager}}/\mathrm{OPT}(\sigma,\omega)$"
    assert lab["b_title"].startswith(r"$\mathrm{\mathbb{E}}[\mathrm{ALG}]/\mathrm{\mathbb{E}}[\mathrm{OPT}]$")
    assert style.text_overlaps(fig) == [] and style.texts_outside_page(fig) == []


def test_lower_bounds_are_dotted_and_marks_are_clear():
    """LB_A and LB_C dotted (LOWER_GREY, LOWER_PT, LOWER_DASHES) above the policy lines, no ribbon, each at the
    measured m only (LB_A from m = 4; m = 3 left out); the policy markers drawn again above them; the tight family's
    filled circles above the larger open ones; the trace brackets side by side about their rho; (a)'s markers clear."""
    mod = module()
    fig = _draw()
    ax_a, ax_b = [ax for ax in fig.axes if hasattr(ax, "_sublet_rect_in")]
    b = fixture_payload()["data"]["b"]
    lows = [ln for ln in ax_b.lines if getattr(ln, "_sublet_role", "") == "theory:lower"
            and ln.get_linestyle() not in ("None", "none", "")]
    assert len(lows) == 2
    policy_lines = [ln for ln in ax_b.lines if hasattr(ln, "_sublet_policy") and ln.get_linestyle() not in
                    ("None", "none", "")]
    top = max(ln.get_zorder() for ln in policy_lines)
    for ln, f in zip(lows, ("LB_A", "LB_C")):
        assert ln.get_linewidth() == mod.LOWER_PT and ln.get_color() == mod.LOWER_GREY and ln.get_zorder() > top
        offset, dashes = ln.get_dashes() if hasattr(ln, "get_dashes") else ln._unscaled_dash_pattern
        assert tuple(dashes) == mod.LOWER_DASHES
        ms = [m for m in b["lines"][f]["m"] if m in b["rr_renew"]["m"]]
        assert list(ln.get_xdata()) == ms
    assert list(lows[0].get_xdata()) == [4.0, 8.0, 16.0, 32.0, 64.0]     # LB_A from m = 4, no m = 3
    assert list(lows[1].get_xdata()) == [2.0, 4.0, 8.0, 16.0, 32.0, 64.0]
    assert not any(ln.get_linewidth() > 2.0 for ln in ax_b.lines)        # no ribbon
    over = [ln for ln in ax_b.lines if getattr(ln, "_sublet_role", "") == "markers_over_bounds"]
    assert sorted(ln._sublet_policy for ln in over) == ["marking", "rr_renew"]
    assert all(ln.get_zorder() > lows[0].get_zorder() for ln in over)
    # (a): the filled circles (A_MARKER_PT) above the open ones (T60_RING_PT, larger: a ring where they meet)
    marks = {getattr(ln, "_sublet_marks", ""): ln for ln in ax_a.lines if getattr(ln, "_sublet_marks", "")}
    f, o = marks["tight_T3000"], marks["tight_T60"]
    assert f.get_zorder() > o.get_zorder() and f.get_markersize() < o.get_markersize()
    assert f.get_markerfacecolor() == "black" and o.get_markerfacecolor() == "white"
    assert marks["small_rho"].get_markersize() == mod.SMALL_RHO_PT
    assert list(marks["small_rho"].get_xdata()) == [r for r in fixture_payload()["data"]["a"]["small_rho"]["rho"]
                                                    if r <= mod.SMALL_RHO_DRAWN_MAX] == [1.2, 1.5]
    # the trace instances: one bracket each, a thin dark grey line from lo to hi with a cap at each end, the
    # instances of one rho side by side about it (TRACE_DODGE_PT apart as drawn, centered on rho)
    tr = fixture_payload()["data"]["a"]["trace"]
    brs = [ln for ln in ax_a.lines if getattr(ln, "_sublet_marks", "") == "trace"]
    assert len(brs) == len(tr["rho"])
    k = 72.0 / ax_a.figure.dpi
    for ln, rho, lo, hi in zip(brs, tr["rho"], tr["lo"], tr["hi"]):
        x0, x1 = ln.get_xdata()
        assert x0 == x1 and list(ln.get_ydata()) == [lo, hi] and lo <= hi
        assert ln.get_marker() == "_" and ln.get_markersize() == mod.TRACE_CAP_PT
        assert ln.get_color() == mod.TRACE_GREY and ln.get_linewidth() == mod.TRACE_LW
    for rho in sorted(set(tr["rho"])):
        xs = sorted(ax_a.transData.transform((ln.get_xdata()[0], 1.0))[0] * k
                    for ln, r in zip(brs, tr["rho"]) if r == rho)
        assert np.allclose(np.diff(xs), mod.TRACE_DODGE_PT, atol=1e-6)
        assert abs(0.5 * (xs[0] + xs[-1]) - ax_a.transData.transform((rho, 1.0))[0] * k) < 1e-6
    assert mod.TRACE_DODGE_PT > mod.TRACE_CAP_PT + mod.MARK_CLEAR_PT     # caps side by side do not touch
    lab = fixture_payload()["data"]["labels"]
    assert lab["a_direct"]["trace"] == "trace,\nbrackets"
    assert marks["random_core"].get_color() == mod.CORE_GREY
    mod.check_marks_clear(ax_a)


def test_marks_that_touch_fail():
    """The rho < 2 diamond at 1.9, drawn, sits on the tight family's point at rho = 2: check_marks_clear fails."""
    mod = module()
    old = mod.SMALL_RHO_DRAWN_MAX
    try:
        mod.SMALL_RHO_DRAWN_MAX = 2.0
        with pytest.raises(style.StyleError, match="markers of \\(a\\) touch"):
            mod.draw(fixture_payload()["data"])
    finally:
        mod.SMALL_RHO_DRAWN_MAX = old


def test_intervals_beyond_the_marks_fail():
    """The caption says (b)'s intervals are smaller than the marks: a wider interval fails ((a)'s trace brackets are
    drawn, so a wider bracket draws)."""
    mod = module()
    data = fixture_payload()["data"]
    data["b"]["rr_renew"]["ci_hi"][5] = 10.5
    with pytest.raises(style.StyleError, match="smaller than the marks"):
        mod.draw(data)
    data = fixture_payload()["data"]
    data["a"]["trace"]["hi"][1] = 1.3
    fig = mod.draw(data)
    (ax_a, _) = fig.axes[:2]
    assert any(list(ln.get_ydata()) == [data["a"]["trace"]["lo"][1], 1.3] for ln in ax_a.lines
               if getattr(ln, "_sublet_marks", "") == "trace")


def test_a_label_on_a_marker_fails():
    mod = module()
    data = fixture_payload()["data"]
    old = dict(mod.A_LABELS)
    try:
        mod.A_LABELS["tight_T60"] = (("tight_T60", 3), (0.0, 0.0), "center", "center")     # on its own circle
        with pytest.raises(style.StyleError, match="cover markers"):
            mod.draw(data)
    finally:
        mod.A_LABELS.clear()
        mod.A_LABELS.update(old)


def test_shading_lies_between_the_two_policies():
    fig = _draw()
    ax_b = [ax for ax in fig.axes if hasattr(ax, "_sublet_rect_in")][1]
    (poly,) = [c for c in ax_b.collections if c.__class__.__name__ in ("PolyCollection", "FillBetweenPolyCollection")]
    verts = np.vstack([p.vertices for p in poly.get_paths()])
    b = fixture_payload()["data"]["b"]
    m = np.asarray(b["rr_renew"]["m"])
    up = np.interp(np.log(verts[:, 0]), np.log(m), np.log(b["rr_renew"]["ratio"]))
    lo = np.interp(np.log(verts[:, 0]), np.log(m), np.log(b["marking"]["ratio"]))
    v = np.log(verts[:, 1])
    assert np.all(v <= up + 1e-4) and np.all(v >= lo - 1e-4)
    assert verts[:, 0].min() > 2.0 and verts[:, 0].max() == pytest.approx(64.0)     # from the crossing on
    # in Marking's colour, faint (no grey: the bounds are grey)
    rgba = poly.get_facecolor()[0]
    assert tuple(np.round(rgba[:3], 6)) == tuple(np.round(mpl_colors.to_rgb(style.POLICIES["marking"].color), 6))
    assert rgba[3] == pytest.approx(module().SHADE_ALPHA)


def test_print_check_in_the_pdf(figs_env):
    fitz = pytest.importorskip("fitz")
    rep = module().main(["--from-extract", str(FIX / f"{NAME}.json")])
    doc = fitz.open(rep["pdf"])
    page = doc[0]
    spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", []) for s in ln["spans"]
             if s["text"].strip()]
    sizes = [s["size"] for s in spans]
    assert min(sizes) >= style.SCRIPT_MIN_PT - 0.05 and max(sizes) <= style.CAPTION_PT + 0.01
    text = page.get_text()
    for word in ("trace", "random", "core", "adaptive", "private", "public", "Sites", "[ALG]/", "[OPT]"):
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
    ents = rb.entries()
    by = {e.name: e for e in ents}
    e = by[NAME]
    assert (e.kind, e.script, e.module) == ("main", "code/sim/figs/fig8_loss.py", "figs.fig8_loss")
    assert e.outputs == (f"paper/figures/{NAME}.pdf", f"code/sim/out/figs/{NAME}.json", f"code/sim/out/figs/{NAME}.png")
    assert e.run_inputs == () and rb.pending_inputs(e) == ()
    root = tmp_path / "root"
    root.mkdir()
    assert not rb.is_pending(root, e)
    cov = rb.coverage(root, [e])
    assert cov["pending"] == [] and cov["missing"] == sorted(e.outputs)
    assert not rb.is_pending(REPO, e) and rb.coverage(REPO, [e])["missing"] == []
