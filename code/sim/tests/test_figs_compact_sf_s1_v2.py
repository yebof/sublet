"""Tests of sf_s1_v2_c, the compact redraw of the supplementary figure sf_s1_v2 (figs/supp/sf_s1_v2_c.py;
figs/style.py's and figs/rebuild.py's Supplement compaction blocks).

Quick, no marker: the input is the base figure's versioned extract code/sim/out/figs/sf_s1_v2.json, and the fixture
extract tests/fixtures_figs_compact/sf_s1_v2_c.json is what the script writes on it
(tests/fixtures_figs_compact/sf_s1_v2_c_refresh.py). Every file is written under pytest's tmp_path.

- Registration: W2 x 2.1 in (the base 2.5 in), supplementary, the base's policy set; BASE, the one input, no tables,
  no run inputs.
- --from-extract on the fixture saves at the registered size with finalize() passing (every text at TICK_PT or
  LABEL_PT, no overlap, nothing off the page), writes the extract it read, and a second redraw gives the same bytes.
- build() on the repository gives the fixture's data, records only the base extract as its source with its sha256, and
  layout() reproduces the stored layout.
- The copied data equal the base extract's (rows, panels, default, counts), and the oracles from the registered
  analysis code/sim/out/s1v2/analysis.json hold for them: each setting's median and filled state, each bar's ends, the
  caption's counts (filled of drawn points) and the default's saving.
- Layout: the horizontal layout is the base's (one x scale, the same windows, ticks and end labels); (a) spreads its
  rows, (b) and (c) share (b)'s pitch, every bar the same thickness in pt; the legend fits (c)'s free rows.
- Drawing: per row one bar from lo to hi of the same printed thickness in every panel, the markers in their states,
  the default's grey line in each panel, the legend inside (c) below its last bar and above the x axis.
- The checks: a bar that is not the range of its medians, a count that departs from the rows and an unsorted panel are
  refused; a missing input exits 2; a stand-in tree is never written into paper/ or code/sim/out/figs/.
- figs/rebuild.py: an ordinary supplementary entry from its script, right after its base, not pending.
"""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import statistics
from pathlib import Path

import pytest

from figs import rebuild as rb
from figs import style
from figs.common import MissingKey
from figs.inputs import Inputs

NAME = "sf_s1_v2_c"
BASE = "sf_s1_v2"
FIX = Path(__file__).resolve().parent / "fixtures_figs_compact"
REPO = style.REPO
EXTRACT = "code/sim/out/figs/sf_s1_v2.json"
ANALYSIS = "code/sim/out/s1v2/analysis.json"
STALE = ("tests/fixtures_figs_compact/sf_s1_v2_c.json is stale (the script's data changed): refresh it with "
         "`python tests/fixtures_figs_compact/sf_s1_v2_c_refresh.py` from code/sim")

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs.supp import sf_s1_v2_c
    return sf_s1_v2_c


def jl(p: Path):
    return json.loads(Path(p).read_text())


def fixture_payload():
    return jl(FIX / f"{NAME}.json")


def base_data():
    return jl(REPO / EXTRACT)["data"]


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


@pytest.fixture()
def registry_without_test_figures(monkeypatch):
    for k in [k for k in style.FIGURES if k.startswith("test_")]:
        monkeypatch.delitem(style.FIGURES, k)


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    mod = module()
    spec, bspec = style.FIGURES[NAME], style.FIGURES[BASE]
    assert (spec.width, spec.height_in, spec.main) == ("W2", 2.1, False)
    assert (bspec.width, bspec.height_in) == ("W2", 2.5)                       # the frozen base is unchanged
    assert style.COMPACT_BASES[NAME] == mod.BASE == BASE
    assert tuple(mod.KEYS) == style.SUPP_POLICIES_COMPACT[NAME] == style.SUPP_POLICIES_MS7[BASE]
    style.check_policies(mod.KEYS)
    assert mod.INPUTS == (EXTRACT,) and mod.RUN_INPUTS == ()
    assert not hasattr(mod, "TABLES") and not hasattr(mod, "TABLE")


# ---------------------------------------------------------------------------------------------------------------
# Extract, build and oracles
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
    mod = module()
    inp = Inputs()
    data = json.loads(json.dumps(mod.build(inp), allow_nan=False))
    assert data == fixture_payload()["data"], STALE
    assert list(inp.sources) == [EXTRACT] and fixture_payload()["sources"] == [EXTRACT]
    assert data["meta"]["reduced"] is False
    assert data["meta"]["inputs_sha256"] == {EXTRACT: hashlib.sha256((REPO / EXTRACT).read_bytes()).hexdigest()}
    b = jl(REPO / EXTRACT)
    assert data["meta"]["base"] == {"figure": BASE, "sources": b["sources"],
                                    "git_revision": b["data"]["meta"]["git_revision"],
                                    "inputs_sha256": b["data"]["meta"]["inputs_sha256"]}
    assert mod.layout(data) == data["layout"]


def test_data_equal_the_base_extract():
    d, b = fixture_payload()["data"], base_data()
    assert d["panels"] == b["panels"] and d["weeks"] == b["weeks"]
    assert d["default_saving_pct"] == b["default_saving_pct"] and d["default_holds"] == b["default_holds"]
    assert set(d["rows"]) == set(b["rows"])
    for i, r in d["rows"].items():
        br = b["rows"][i]
        for k in module().ROW_FIELDS:
            assert r[k] == br[k], (i, k)
        assert r["default"] == {"label": br["default"]["label"], "median": br["default"]["median"]}
        assert r["points"] == [{k: p[k] for k in module().POINT_FIELDS} for p in br["points"]]
    for k in module().VALUE_FIELDS:
        assert d["labels"]["values"][k] == b["labels"]["values"][k], k
    for k in module().LABEL_FIELDS:
        assert d["labels"][k] == b["labels"][k], k


def test_value_oracles_from_the_analysis():
    """The caption's claims as data, from the registered analysis independently of both scripts."""
    d = fixture_payload()["data"]
    ana = jl(REPO / ANALYSIS)
    dflt = statistics.median(ana["points"]["default"]["by_tag"]["Sublet"]["saving_pct"].values())
    assert d["default_saving_pct"] == pytest.approx(dflt, abs=1e-9)
    assert f"{dflt:.1f}" == "45.8" and "45.8" in d["labels"]["caption"]
    n_pts = n_hold = 0
    for i, r in d["rows"].items():
        meds = []
        for p in r["points"]:
            pt = ana["points"][p["name"]]
            med = statistics.median(pt["by_tag"]["Sublet"]["saving_pct"].values())
            assert p["median"] == pytest.approx(med, abs=1e-9)
            vp = pt["vs_pair"]
            assert p["holds"] is (vp["n_weeks"] > 0 and vp["weeks_hold"] == vp["n_weeks"])
            n_pts += 1
            n_hold += p["holds"]
            meds.append(med)
        assert r["lo"] == pytest.approx(min(meds + [dflt]), abs=1e-9)            # a bar: lowest to highest median
        assert r["hi"] == pytest.approx(max(meds + [dflt]), abs=1e-9)            # over the settings and the default
    v = d["labels"]["values"]
    assert (v["n_points"], v["n_hold"]) == (n_pts, n_hold) == (59, 50)
    assert f"({n_hold} of {n_pts})" in d["labels"]["caption"]
    cap = d["labels"]["caption"]                                                # what the x axis measures
    assert "overflow accounting" in cap and "each setting against its own all-fallback cost" in cap
    for p, ids in d["panels"].items():                                          # rows sorted by span
        spans = [d["rows"][i]["span"] for i in ids]
        assert spans == sorted(spans, reverse=True), p


def test_layout():
    d = fixture_payload()["data"]
    lay, blay = d["layout"], base_data()["layout"]
    for k in ("reserves_in", "title_min_pt", "widths_pt", "scale_pt_per_pp", "windows", "tick_step", "ticks",
              "end_labels", "side", "moved", "all_fit", "data_share"):
        assert lay[k] == blay[k], k                     # one x scale, the base's windows, ticks and end labels
    assert lay["moved"] == [] and all(lay["end_labels"].values())
    n = {p: len(ids) for p, ids in d["panels"].items()}
    assert lay["slots"] == {"a": n["a"], "b": n["b"], "c": n["b"]} and n["b"] == max(n.values())
    h_pt = (2.1 - style.MARGIN_BOTTOM - style.MARGIN_TOP) * style.BP_PER_IN
    for p in "abc":
        assert lay["pitch_pt"][p] == pytest.approx(h_pt / lay["slots"][p], abs=1e-3)
        assert lay["bar_h"][p] * lay["pitch_pt"][p] == pytest.approx(lay["bar_pt"], abs=1e-3)   # same pt everywhere
    assert lay["pitch_pt"]["a"] > lay["pitch_pt"]["b"] == lay["pitch_pt"]["c"] >= 10.0
    assert lay["bar_pt"] == pytest.approx(module().BAR_H * lay["pitch_pt"]["b"], abs=1e-3)
    leg = lay["legend"]
    assert (leg["mode"], leg["panel"], leg["free_rows"]) == ("panel", "c", n["b"] - n["c"])
    assert leg["height_in"] * style.BP_PER_IN <= leg["room_pt"]


def test_drawing():
    mod = module()
    d = fixture_payload()["data"]
    fig = mod.draw(d)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    axes = fig._sublet_axes
    bar_heights = []
    for p, ax in axes.items():
        ids = d["panels"][p]
        bars = [pa for pa in ax.patches if getattr(pa, "_sublet_row", None)]
        assert [pa._sublet_row for pa in bars] == [i for i in ids if d["rows"][i]["lo"] is not None]
        for pa in bars:
            row = d["rows"][pa._sublet_row]
            assert pa.get_x() == pytest.approx(row["lo"]) and pa.get_width() == pytest.approx(row["hi"] - row["lo"])
            bar_heights.append(pa.get_window_extent(r).height / fig.dpi * style.BP_PER_IN)
        marks = [ln for ln in ax.lines if getattr(ln, "_sublet_row", None)]
        for i in ids:
            for state in (True, False):
                want = sorted(q["median"] for q in d["rows"][i]["points"] if q["holds"] is state)
                got = sorted(x for ln in marks if ln._sublet_row == i and ln._sublet_holds is state
                             for x in ln.get_xdata())
                assert got == pytest.approx(want), (i, state)
        refs = [c for c in ax.collections if getattr(c, "_sublet_role", None) == "reference"]
        assert len(refs) == 1
        assert ax.get_ylim() == (d["layout"]["slots"][p] - 0.5, -0.5)
    assert max(bar_heights) - min(bar_heights) < 0.05                     # the same printed thickness everywhere
    ax = axes["c"]
    lg = ax.get_legend()
    assert lg is not None and [t.get_text() for t in lg.get_texts()] == [
        d["labels"]["holds"], d["labels"]["fails"], d["labels"]["default_key"].format(v=d["default_saving_pct"])]
    lb, ab = lg.get_window_extent(r), ax.get_window_extent(r)
    last = max((pa for pa in ax.patches if getattr(pa, "_sublet_row", None)),
               key=lambda pa: pa.get_y())                                  # the lowest bar (y grows downward)
    pad = mod.LEGEND_PAD_PT * fig.dpi / style.BP_PER_IN
    assert lb.y0 >= ab.y0 + pad - 0.5 and lb.y1 <= last.get_window_extent(r).y0 - pad + 0.5
    assert lb.x1 <= ab.x1


# ---------------------------------------------------------------------------------------------------------------
# The checks
def test_check_refuses_departures():
    mod = module()
    d = fixture_payload()["data"]
    vals = base_data()["labels"]["values"]
    mod.check(d, vals)
    bad = copy.deepcopy(d)
    bad["rows"]["alpha"]["lo"] += 1.0
    with pytest.raises(MissingKey, match="range of its medians"):
        mod.check(bad, vals)
    with pytest.raises(MissingKey, match="labels.values"):
        mod.check(d, {**vals, "n_hold": vals["n_hold"] - 1})
    bad = copy.deepcopy(d)
    bad["panels"]["b"] = bad["panels"]["b"][::-1]
    with pytest.raises(MissingKey, match="sorted by span"):
        mod.check(bad, vals)


def test_missing_input_exits_2(tmp_path, monkeypatch, capsys):
    root = tmp_path / "empty"
    root.mkdir()
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    with pytest.raises(SystemExit) as ex:
        module().main([])
    assert ex.value.code == 2 and EXTRACT in capsys.readouterr().err


def test_stand_in_tree_is_never_written_into_the_repository(tmp_path, monkeypatch):
    root = tmp_path / "tree"
    (root / EXTRACT).parent.mkdir(parents=True)
    shutil.copy(REPO / EXTRACT, root / EXTRACT)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.delenv(style.ENV_OUT_DIR, raising=False)
    before = {p: (REPO / p).stat().st_mtime_ns for p in ("paper/supplement/figures/sf_s1_v2_c.pdf",
                                                        "code/sim/out/figs/sf_s1_v2_c.json")}
    with pytest.raises(SystemExit, match="meta.reduced"):
        module().main([])
    assert before == {p: (REPO / p).stat().st_mtime_ns for p in before}
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))         # scratch folders: written, marked reduced
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    module().main([])
    assert jl(tmp_path / "out" / f"{NAME}.json")["data"]["meta"]["reduced"] is True


# ---------------------------------------------------------------------------------------------------------------
# Rebuild
def test_rebuild_entry(registry_without_test_figures):
    ents = rb.entries()
    names = [e.name for e in ents]
    e = {x.name: x for x in ents}[NAME]
    assert (e.kind, e.script, e.module, e.extract) == ("supp", rb.COMPACT_SCRIPTS[NAME], f"figs.supp.{NAME}",
                                                       f"code/sim/out/figs/{NAME}.json")
    assert names.index(NAME) == names.index(BASE) + 1
    assert e.run_inputs == () and not rb.is_pending(REPO, e)
    for rel in e.outputs:
        assert (REPO / rel).is_file(), rel
    assert rb.reduced_extracts(REPO, [e]) == []
