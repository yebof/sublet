"""Tests of figs/supp/sf_e7_decomp_c.py (figure name sf_e7_decomp_c): the compact redraw of the supplement's
decomposition figure (fig:s-sf_e7_decomp), W2 x 1.9 in in place of the frozen sf_e7_decomp's W2 x 2.4 in.

Quick. The input is the repository's versioned base extract code/sim/out/figs/sf_e7_decomp.json; the fixture
tests/fixtures_figs_compact/sf_e7_decomp_c.json is what the script writes on it
(tests/fixtures_figs_compact/sf_e7_decomp_c_refresh.py). Every file is written under pytest's tmp_path.

- Registration: W2 x 1.9 in, supplementary, below the base's 2.4 in; BASE, no table, no RUN_INPUTS; the base's set.
- --from-extract on the fixture saves at the registered size with finalize() passing (texts at TICK_PT or LABEL_PT),
  writes the extract it read, and a second redraw gives the same PDF bytes; build() on the repository gives the
  fixture's data, records only the base extract as its source, with its sha256; the versioned outputs are the fixture.
- The data drawn are the base extract's values (every point's medians, interval ends and n; the panels, arrows,
  clipped ends, coinciding group and the weeks beyond the drawn range), and the value registry's sf2.dec.* entries
  (the caption's \\val names) read the same numbers at the same keys of the compact extract.
- The caption's claims as drawn: Sublet at the origin; (a) Delta W0 symlog, linear within +-0.02; critical-ratio
  renting and its no-insurance ablation share Sublet's name, on two lines; the ablations without the commitment rule
  and without site marking below 0 with their intervals; (b) an arrow from each base to its transplant in the base's
  label color; the key names the five arrow ends, each base before its transplants; Sublet, one-way's interval on
  Delta r0 clipped with an arrowhead and its one-line name at it; no name carries the weeks beyond the drawn range;
  every point named or keyed once; no name above or below right of its point next to another point's bar end or
  less than NEAREST_FACTOR times nearer to its own marker than to another's; "k* contract" above right of its marker;
  each transplant arrow's drawn tip ARROW_TIP_GAP_PT outside its own target's marker, nearer to it than to any other.
- The checks: a base extract of another figure, or keys of another set, raise StyleError; a missing input exits 2; a
  stand-in input tree never writes into paper/ or code/sim/out/figs/.
- figs/rebuild.py: an ordinary supplementary entry once the script exists, never pending in the repository.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path

import pytest
from matplotlib.colors import to_rgba
from matplotlib.legend import Legend
from matplotlib.text import Annotation

from figs import rebuild as rb
from figs import style
from figs.inputs import Inputs
from figs.supp import sf_e7_decomp as F

NAME = "sf_e7_decomp_c"
BASE = "sf_e7_decomp"
FIX = Path(__file__).resolve().parent / "fixtures_figs_compact"
REPO = style.REPO
SOURCE = "code/sim/out/figs/sf_e7_decomp.json"
VALUES = REPO / "paper" / "values" / "supp_s_f2.json"
STALE = ("tests/fixtures_figs_compact/sf_e7_decomp_c.json is stale: refresh it with "
         "`python tests/fixtures_figs_compact/sf_e7_decomp_c_refresh.py` from code/sim")
ARROW_ENDS = ["bl1", "bl1n", "bl1_gp", "bl5_cur", "bl5n"]

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs.supp import sf_e7_decomp_c
    return sf_e7_decomp_c


def jl(p: Path):
    return json.loads(Path(p).read_text())


def fixture_payload():
    return jl(FIX / f"{NAME}.json")


def base_data():
    return jl(REPO / SOURCE)["data"]


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def stand_in_tree(tmp_path: Path) -> Path:
    root = tmp_path / "tree"
    (root / SOURCE).parent.mkdir(parents=True)
    shutil.copy(REPO / SOURCE, root / SOURCE)
    return root


@pytest.fixture(scope="module")
def drawn():
    fig = module().draw(fixture_payload()["data"])
    fig.canvas.draw()
    return fig


def _axes(fig):
    return [a for a in fig.axes if getattr(a, "_sublet_rect_in", None)]


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    mod = module()
    spec, base = style.FIGURES[NAME], style.FIGURES[BASE]
    assert (spec.width, spec.height_in, spec.main) == ("W2", 1.9, False)
    assert spec.width == base.width and spec.height_in < base.height_in == 2.4
    assert mod.NAME == NAME and mod.BASE == BASE == style.COMPACT_BASES[NAME]
    assert tuple(mod.KEYS) == style.SUPP_POLICIES_COMPACT[NAME] == style.figure_sets()[BASE]
    assert not hasattr(mod, "TABLES") and not hasattr(mod, "TABLE") and not getattr(mod, "RUN_INPUTS", ())


# ---------------------------------------------------------------------------------------------------------------
# Extract and build
def test_from_extract_saves_and_is_byte_stable(figs_env):
    mod = module()
    rep = mod.main(["--from-extract", str(FIX / f"{NAME}.json")])
    spec = style.figure_spec(NAME)
    assert abs(rep["width_bp"] - spec.width_in * 72) <= 0.5 and abs(rep["height_bp"] - spec.height_in * 72) <= 0.5
    assert rep["pages"] == 1 and rep["outside_page"] == []
    assert rep["text_pt"] and set(rep["text_pt"]) <= {style.TICK_PT, style.LABEL_PT}
    assert not any("dejavu" in f.lower() for f in rep["fonts"])
    assert jl(figs_env / "out" / f"{NAME}.json") == fixture_payload()
    first = Path(rep["pdf"]).read_bytes()
    rep2 = mod.main(["--from-extract", str(figs_env / "out" / f"{NAME}.json")])
    assert Path(rep2["pdf"]).read_bytes() == first


def test_build_on_the_repository_matches_the_fixture(figs_env):
    inp = Inputs()
    data = json.loads(json.dumps(module().build(inp), allow_nan=False))
    assert data == fixture_payload()["data"], STALE
    assert list(inp.sources) == [SOURCE] and fixture_payload()["sources"] == [SOURCE]
    assert data["meta"]["reduced"] is False
    assert data["meta"]["inputs_sha256"] == {SOURCE: hashlib.sha256((REPO / SOURCE).read_bytes()).hexdigest()}


def test_versioned_outputs_are_the_fixture():
    ext = REPO / "code/sim/out/figs" / f"{NAME}.json"
    if not ext.is_file():
        pytest.skip("the compact figure is not written into the repository yet")
    assert jl(ext) == fixture_payload()
    assert (REPO / "paper/supplement/figures" / f"{NAME}.pdf").is_file()
    assert (REPO / "code/sim/out/figs" / f"{NAME}.png").is_file()


# ---------------------------------------------------------------------------------------------------------------
# The data are the base extract's
def test_data_equal_the_base_extract():
    d, b = fixture_payload()["data"], base_data()
    for k in ("keys", "weeks", "panels", "arrows", "bootstrap", "clipped", "coincide", "beyond"):
        assert d[k] == b[k], k
    assert set(d["points"]) == set(b["points"]) == set(style.SUPP_POLICIES_COMPACT[NAME])
    for k, p in d["points"].items():
        assert p["tag"] == b["points"][k]["tag"]
        for f in ("dr", "dw"):
            assert p[f] == {s: b["points"][k][f][s] for s in ("median", "lo", "hi", "n")}, (k, f)
    assert d["labels"]["x"] == b["labels"]["x"] and d["labels"]["y"] == b["labels"]["y"]
    assert "tables" not in d                       # the tables stay with the frozen figure


def _at(payload, key: str):
    node = payload
    for part in key.split("."):
        m = re.fullmatch(r"(\w+)\[(\d+)\]", part)
        node = node[m.group(1)][int(m.group(2))] if m else node[part]
    return node


def test_registry_values_read_the_same_numbers():
    reg = jl(VALUES)
    reg = reg.get("values", reg)
    names = [n for n in reg if n.startswith("sf2.dec.")]
    assert len(names) == 13
    base, comp = jl(REPO / SOURCE), fixture_payload()
    for n in names:
        e = reg[n]
        assert e["file"] == SOURCE, n
        assert _at(comp, e["key"]) == _at(base, e["key"]), n


def test_caption_draft_numbers():
    d = fixture_payload()["data"]
    cap = d["labels"]["caption"]
    b = d["beyond"][0]
    for s in ("$-$0.012 and $-$0.018", "0.0009 and 0.0014", f"{len(b['weeks'])} weeks", "42 of 112 runs",
              "0.44--0.51", "0.21--0.29, right of the drawn range", "other 10 weeks", "reaches 0.45", r"$\pm0.02$",
              "301--316", "Critical-ratio renting and its ablation without insurance coincide with Sublet",
              "Greedy + guard is greedy renting inside Sublet's guard"):
        assert s in cap, s
    assert len(cap) < len(base_data()["labels"]["caption"])


# ---------------------------------------------------------------------------------------------------------------
# The caption's claims as drawn
def _names(fig):
    return [n for panel in fig._sublet_names for n in panel]


def test_every_point_named_or_keyed_once(drawn):
    seen = [k for n in _names(drawn) for k in n["keys"]]
    every = ["sublet_v2"] * 2 + [k for p in base_data()["panels"] for k in p["keys"]]     # Sublet in each panel
    assert sorted(seen) == sorted(every)
    a, b = drawn._sublet_names
    assert ["sublet_v2", "a9", "a9_noins"] in [n["keys"] for n in a]
    key = [n for n in b if n["place"] == "key"]
    assert len(key) == 1 and key[0]["keys"] == ARROW_ENDS


def test_names_text(drawn):
    texts = {t._sublet_keys: t.get_text() for t in drawn.findobj(Annotation) if getattr(t, "_sublet_role", "") ==
             "name"}
    assert texts[("sublet_v2", "a9", "a9_noins")] == "Sublet = Critical-ratio renting\n= no insurance"
    assert texts[("sublet_1way",)] == "Sublet, one-way"
    assert not any("weeks" in t for t in texts.values())
    legs = [lg for lg in drawn.findobj(Legend)]
    assert len(legs) == 1 and [t.get_text() for t in legs[0].get_texts()] == \
        [style.POLICIES[k].label for k in ARROW_ENDS]
    assert _axes(drawn)[1].get_legend() is legs[0]


def test_one_way_named_at_its_clip_arrow(drawn):
    ax = _axes(drawn)[1]
    arrows = [a for a in ax.findobj(Annotation) if getattr(a, "_sublet_role", "") == "clip_arrow"]
    assert len(arrows) == 1
    tip = ax.transData.transform(arrows[0].xy)
    name = [n for n in drawn._sublet_names[1] if n["keys"] == ["sublet_1way"]][0]
    x0, y0, x1, y1 = name["box"]
    assert y0 <= tip[1] <= y1 and 0 < x0 - tip[0] <= 12 * drawn.dpi / 72


def test_scales_and_points(drawn):
    a, b = _axes(drawn)
    assert a.get_yscale() == "symlog" and a.yaxis.get_transform().linthresh == 0.02
    assert b.get_yscale() == "linear"
    d = fixture_payload()["data"]
    below = sorted(k for k, p in d["points"].items() if p["dw"]["hi"] < 0)
    assert below == ["a9_nocommit", "a9_static"]
    for k in below:
        assert a.get_ylim()[0] < d["points"][k]["dw"]["lo"]        # the whole interval drawn below 0


def test_arrows_in_the_base_color(drawn):
    b = _axes(drawn)[1]
    arrows = [a for a in b.findobj(Annotation) if getattr(a, "_sublet_role", "") == "arrow"]
    assert len(arrows) == 3
    want = {to_rgba(style.policy(base).label_color) for base, _ in fixture_payload()["data"]["arrows"]}
    got = {to_rgba(a.arrow_patch.get_edgecolor()) for a in arrows}
    assert got == want


def test_no_name_next_to_another_points_bar_end(drawn):
    """The changed rule: no name above or below right of its point starts within AMBIG_ABOVE_PT right of another
    point's Delta r0 bar end at its height (the frozen rule set Greedy + guard so at 1.9 in)."""
    mod = module()
    for ax, names in zip(_axes(drawn), drawn._sublet_names):
        d = mod.names_view(fixture_payload()["data"])
        p = next(p for p in d["panels"] if p["letter"] == ax._sublet_letter)
        r = F.panel_ranges(d, p["keys"], p.get("symlog"))
        marks = F._marks(ax, d, p, r, F.name_groups(d, p["keys"]))
        for n in names:
            if n["place"] in ("above_right", "below_right"):
                assert mod._left_free(n["box"], marks, tuple(n["keys"]), mod.AMBIG_ABOVE_PT * drawn.dpi / 72), n


# ---------------------------------------------------------------------------------------------------------------
# The checks
def test_another_base_extract_is_refused(tmp_path, monkeypatch):
    root = stand_in_tree(tmp_path)
    p = jl(root / SOURCE)
    p["figure"] = "sf_e7_grid_dev"
    (root / SOURCE).write_text(json.dumps(p))
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    with pytest.raises(style.StyleError, match="extract of"):
        module().build(Inputs())
    p["figure"] = BASE
    p["data"]["keys"] = p["data"]["keys"][:-1]
    (root / SOURCE).write_text(json.dumps(p))
    with pytest.raises(style.StyleError, match="keys"):
        module().build(Inputs())


def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    root = tmp_path / "empty"
    root.mkdir()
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
    supp = REPO / "paper" / "supplement" / "figures"
    before = {p.name: p.stat().st_mtime_ns for p in supp.iterdir()}
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit, match="reduced"):
        module().main([])
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.delenv(style.ENV_OUT_DIR, raising=False)
    with pytest.raises(SystemExit, match="reduced"):
        module().main([])
    assert {p.name: p.stat().st_mtime_ns for p in supp.iterdir()} == before
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    rep = module().main([])                         # scratch folders: written, marked reduced
    assert jl(Path(rep["json"]))["data"]["meta"]["reduced"] is True


# ---------------------------------------------------------------------------------------------------------------
# Rebuild
def test_rebuild_entry(monkeypatch):
    for k in [k for k in style.FIGURES if k.startswith("test_")]:     # test-only figures of earlier modules
        monkeypatch.delitem(style.FIGURES, k)
    e = {x.name: x for x in rb.entries()}[NAME]
    assert (e.kind, e.module, e.run_inputs) == ("supp", f"figs.supp.{NAME}", ())
    assert not rb.is_pending(REPO, e)


def test_names_nearest_their_own_marker(drawn):
    """A name above or below right of its point is NEAREST_FACTOR times nearer to its own marker than to any other
    point's; "k* contract" is above right of its marker (the critique: below right it sat halfway between two)."""
    mod = module()
    places = {}
    for ax, names in zip(_axes(drawn), drawn._sublet_names):
        d = mod.names_view(fixture_payload()["data"])
        p = next(p for p in d["panels"] if p["letter"] == ax._sublet_letter)
        r = F.panel_ranges(d, p["keys"], p.get("symlog"))
        marks = F._marks(ax, d, p, r, F.name_groups(d, p["keys"]))
        for n in names:
            places[(ax._sublet_letter, tuple(n["keys"]))] = n["place"]
            if n["place"] in ("above_right", "below_right"):
                assert mod._nearest_own(n["box"], marks, tuple(n["keys"]), mod.NEAREST_FACTOR), n
    assert places[("a", ("a9_kstar",))] == "above_right"


def test_nearest_rule_refuses_a_name_between_two_markers():
    mod = module()
    m = F._Marks()
    m.circles += [((0.0, 0.0), 2.0, ("a",)), ((0.0, -20.0), 2.0, ("b",)), ((0.0, 0.5), 2.0, ("c",))]
    between = (3.0, -12.0, 40.0, -6.0)              # 6 below a, 6 above b
    near_a = (3.0, -6.0, 40.0, 0.0)
    assert not mod._nearest_own(between, m, ("a",), mod.NEAREST_FACTOR)
    assert mod._nearest_own(near_a, m, ("a",), mod.NEAREST_FACTOR)   # c lies on a's marker: not counted


def test_top_room_of_panel_a(drawn):
    """Panel (a)'s y axis top lies TOP_ROOM_PT above where the frozen rule puts it."""
    import numpy as np
    mod = module()
    a = _axes(drawn)[0]
    d = mod.names_view(fixture_payload()["data"])
    r = F.ranges(d)[0]
    ax_pt = a.get_window_extent().height * 72 / drawn.dpi
    h_pt = (drawn.get_size_inches()[1] - style.MARGIN_BOTTOM - style.MARGIN_TOP) * style.BP_PER_IN   # as draw_with
    tf = a.yaxis.get_transform()
    lo, top = a.get_ylim()
    t0 = max(F.y_ticks(r, h_pt))
    y0, y1 = r["y"]
    ta, tb, tt, tn = (float(v) for v in tf.transform(np.array([y0, y1, t0, top])))
    frozen_top = max(tb, (tt - F.TOP_TICK_PT / h_pt * ta) / (1.0 - F.TOP_TICK_PT / h_pt))
    per_pt = (tn - ta) / ax_pt
    assert abs((tn - frozen_top) / per_pt - mod.TOP_ROOM_PT["a"]) < 0.05
    assert _axes(drawn)[1].get_ylim()[1] == pytest.approx(F.ranges(d)[1]["y"][1])   # (b) as the frozen rule


def test_arrow_tips_touch_their_own_target(drawn):
    """Each transplant arrow's drawn tip (the head's vertex nearest its target, less half the line width that the
    round join draws beyond it) lies ARROW_TIP_GAP_PT outside its target's marker radius, and its target is the
    nearest point to it (the critique: two heads ended on another point's interval bar)."""
    import math
    mod = module()
    d = fixture_payload()["data"]
    b = _axes(drawn)[1]
    px = drawn.dpi / 72
    arrows = [a for a in b.findobj(Annotation) if getattr(a, "_sublet_role", "") == "arrow"]
    assert sorted(a._sublet_ends for a in arrows) == sorted(tuple(x) for x in d["arrows"])
    centers = {k: b.transData.transform((d["points"][k]["dr"]["median"], d["points"][k]["dw"]["median"]))
               for k in ARROW_ENDS}
    for a in arrows:
        src, tgt = a._sublet_ends
        paths, fills = a.arrow_patch._get_path_in_displaycoord()
        assert fills[-1] is True                     # the filled head
        head = paths[-1].vertices
        c = centers[tgt]
        vx = min(head, key=lambda v: math.hypot(v[0] - c[0], v[1] - c[1]))
        tip = math.hypot(vx[0] - c[0], vx[1] - c[1]) / px - 0.5 * a.arrow_patch.get_linewidth()
        rad = mod.marker_radius_pt(tgt)
        assert rad < tip <= rad + mod.ARROW_TIP_GAP_PT + 0.05, (src, tgt, tip)
        for k, o in centers.items():
            if k != tgt:
                assert math.hypot(vx[0] - o[0], vx[1] - o[1]) / px > tip + 1.0, (src, tgt, k)
