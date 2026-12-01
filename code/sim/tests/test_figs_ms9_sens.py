"""Tests of Fig. 8, figs/fig8_sens.py (figure name fig8sens: Sublet's sensitivity tornado on the confirmation
weeks, the ten assumptions of widest range), its registration in figs/style.py and its rebuild entry in
figs/rebuild.py.

Quick, no marker: the inputs are versioned results (code/sim/out/s1v2/analysis.json, the registered analysis of X3's S1
v2, and code/sim/out/figs/sf_s1_v2.json, the supplementary figure's extract), and the fixture extract
tests/fixtures_figs_ms9/fig8sens.json is what the script writes on them (tests/fixtures_figs_ms9/fig8sens_refresh.py).
Every file is written under pytest's tmp_path. The oracles recompute the plotted numbers from the analysis
independently of the script.

- Registration: W1 x 1.95 in, main text, the set (Sublet alone), check_policies, no (marker, fill) twice.
- --from-extract on the fixture saves at the registered size with finalize() passing (every text at TICK_PT or
  LABEL_PT, no overlap, nothing off the page), writes the extract it read, and a second redraw gives the same bytes.
- build() on the repository gives the fixture's data, records only result files as sources (the two inputs), and
  layout() reproduces the stored layout.
- Value oracles from s1v2/analysis.json: the ten rows of largest span, widest first; each setting's median (the
  median of its per-week savings) and its state from vs_pair.by_week and its weeks_hold (filled: Sublet's cost below
  both baselines' in every week, half-filled: in some, open: in none); each bar's ends; the open set is exactly the
  four settings at which Sublet loses every week (the open-ends assert); labels.values.n_rows = 10.
- Layout and wording: the window starts at or right of -15 %, the low end labels of the load scenario and the transfer
  fee sit inside their bars, ticks every 10 from -10 to 70; the figure's row labels, defaults and end texts where they
  depart from the supplement's, no end label at the default, and the caption's three states and its default clause.
- Drawing: one opaque bar per row from lo to hi in front of the two reference lines (each in one piece), the default's
  grey tick on every bar, the markers in the three states as the data say, each on its white halo, every end label in
  Sublet's blue outside its bar (inside, right of its marker and clear of the next, for the two inside labels) and
  inside the axes, every marker inside, each row label with its default in grey, the key right of the zero line with
  its entries midway between rows and clear of every text, marker and bar, the reference labels above the axes.
- The checks: a missing input exits 2 naming the file; an extract made from another analysis, and a script whose open
  settings are not exactly the four, are refused; reduced input is never written into paper/figures/ or
  code/sim/out/figs/.
- figs/rebuild.py: fig8sens a main entry from its script, with its run input; pending in a root without it.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import statistics
from pathlib import Path

import pytest

from figs import style
from figs import rebuild as rb
from figs.inputs import Inputs

NAME = "fig8sens"
FIX = Path(__file__).resolve().parent / "fixtures_figs_ms9"
REPO = style.REPO
ANALYSIS = "code/sim/out/s1v2/analysis.json"
EXTRACT = "code/sim/out/figs/sf_s1_v2.json"
STALE = ("tests/fixtures_figs_ms9/fig8sens.json is stale (the script's data changed): refresh it with "
         "`python tests/fixtures_figs_ms9/fig8sens_refresh.py` from code/sim")
LOSE_EVERY_WEEK = {"alpha06", "alphap06", "fee16", "scen_cold_wan_1gbps"}

pytestmark = pytest.mark.filterwarnings("ignore::figs.style.GlyphSizeWarning")


def module():
    from figs import fig8_sens
    return fig8_sens


def jl(p: Path):
    return json.loads(Path(p).read_text())


def fixture_payload():
    return jl(FIX / f"{NAME}.json")


@pytest.fixture
def figs_env(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBLET_FIGS_IN_ROOT", raising=False)
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    return tmp_path


def copy_tree(tmp_path: Path, names=(ANALYSIS, EXTRACT)) -> Path:
    root = tmp_path / "tree"
    for n in names:
        (root / n).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / n, root / n)
    return root


def set_tree(monkeypatch, tmp_path, root):
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))


def resha(root: Path) -> None:
    """Record the tree's analysis sha256 in the tree's sf_s1_v2 extract (as a rerun of sf_s1_v2 would)."""
    ext = jl(root / EXTRACT)
    ext["data"]["meta"]["inputs_sha256"][ANALYSIS] = hashlib.sha256((root / ANALYSIS).read_bytes()).hexdigest()
    (root / EXTRACT).write_text(json.dumps(ext))


# ---------------------------------------------------------------------------------------------------------------
# Registration
def test_registered():
    spec = style.FIGURES[NAME]
    assert (spec.width, spec.height_in, spec.main) == ("W1", 1.95, True)
    keys = style.FIGURE_POLICIES[NAME]
    assert keys == ("sublet_v2",) and tuple(module().KEYS) == keys
    style.check_policies(keys)
    pairs = [(style.POLICIES[k].marker, style.POLICIES[k].fill) for k in keys]
    assert len(set(pairs)) == len(pairs)
    assert module().RUN_INPUTS == (ANALYSIS,) and set(module().INPUTS) == {ANALYSIS, EXTRACT}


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
    assert all(style.check_source(s) == s for s in inp.sources)
    assert set(inp.sources) == {ANALYSIS, EXTRACT} and not any("/runs/" in s for s in inp.sources)
    assert fixture_payload()["sources"] == [EXTRACT, ANALYSIS]
    assert data["meta"]["reduced"] is False
    assert data["meta"]["inputs_sha256"] == {n: hashlib.sha256((REPO / n).read_bytes()).hexdigest()
                                             for n in (ANALYSIS, EXTRACT)}
    assert mod.layout(data) == data["layout"]


def test_value_oracles():
    d = fixture_payload()["data"]
    ana = jl(REPO / ANALYSIS)
    order = sorted(ana["rows"], key=lambda r: -ana["rows"][r]["span"])
    assert [r["id"] for r in d["rows"]] == order[:10]
    assert d["labels"]["values"]["n_rows"] == 10 and len(d["rows"]) == 10
    assert d["labels"]["values"]["max_span_left_out"] == pytest.approx(ana["rows"][order[10]]["span"])
    assert [r["span"] for r in d["rows"]] == sorted((r["span"] for r in d["rows"]), reverse=True)
    dflt = statistics.median(ana["points"]["default"]["by_tag"]["Sublet"]["saving_pct"].values())
    assert d["default_saving_pct"] == pytest.approx(dflt, abs=1e-9)
    opened, some = set(), set()
    for r in d["rows"]:
        a = ana["rows"][r["id"]]
        assert [p["name"] for p in r["points"]] == a["points"]
        meds = []
        for p in r["points"]:
            pt = ana["points"][p["name"]]
            med = statistics.median(pt["by_tag"]["Sublet"]["saving_pct"].values())
            assert p["median"] == pytest.approx(med, abs=1e-9)
            bw = pt["vs_pair"]["by_week"]
            holds = len(bw) == len(ana["weeks"]) and all(w["delta"] > 0 and not w["missing"] for w in bw.values())
            assert p["holds"] is holds and p["holds"] is (pt["vs_pair"]["weeks_hold"] == pt["vs_pair"]["n_weeks"])
            wins = sum(1 for w in bw.values() if w["delta"] > 0 and not w["missing"])
            assert wins == pt["vs_pair"]["weeks_hold"]
            state = "every" if holds else ("none" if wins == 0 else "some")
            assert p["state"] == state
            (opened if state == "none" else some if state == "some" else set()).add(p["name"])
            meds.append(med)
        assert r["lo"] == pytest.approx(min(meds + [dflt]), abs=1e-9)
        assert r["hi"] == pytest.approx(max(meds + [dflt]), abs=1e-9)
        assert r["span"] == pytest.approx(r["hi"] - r["lo"], abs=1e-9)
    assert opened == LOSE_EVERY_WEEK                              # the open ends of the caption, exactly
    assert {p for p in LOSE_EVERY_WEEK if ana["points"][p]["vs_pair"]["weeks_hold"] == 0} == LOSE_EVERY_WEEK
    assert set(d["labels"]["values"]["lose_every_week"]) == LOSE_EVERY_WEEK
    assert some == {"alpha02", "fee8", "kv10", "xi1"}    # the text's "every week but one or two" (slow1: not drawn)
    v = d["labels"]["values"]
    assert v["n_none"] == len(opened) and {o["point"] for o in v["some"]} == some and v["n_some"] == len(some)
    assert v["n_points"] == sum(len(r["points"]) for r in d["rows"]) == v["n_hold"] + v["n_some"] + v["n_none"]
    assert v["n_weeks"] == len(ana["weeks"]) == 4
    assert "ten" in d["labels"]["caption"]
    sup = jl(REPO / EXTRACT)["data"]["rows"]                     # the defaults: the supplement's register labels
    for r in d["rows"]:
        want = "15 min" if r["id"] == "smoothing" else sup[r["id"]]["default"]["label"]
        assert r["default_text"] == want and r["default_text_supp"] == sup[r["id"]]["default"]["label"]
        assert sup[r["id"]]["default"]["median"] == pytest.approx(dflt, abs=1e-9)
    assert v["defaults"]["alpha_p"] == "0.835" and v["defaults"]["load_scenario"] == "10 and 2 GB/s"


def test_layout_and_wording():
    d = fixture_payload()["data"]
    lay = d["layout"]
    assert -15.0 <= lay["window"][0] < -10.87 and lay["ticks"] == [-10.0 + 10.0 * k for k in range(9)]
    assert set(lay["inside"]) == {"load_scenario", "transfer_fee"}
    assert lay["scale_pt_per_pp"] > 1.7
    rows = {r["id"]: r for r in d["rows"]}
    assert rows["alpha"]["label"] == "Lease price $\\alpha$" and rows["alpha"]["label_supp"] == "$\\alpha$"
    assert rows["alpha_p"]["label"] == "Protected price $\\alpha_p$"
    assert (rows["load_scenario"]["label"], rows["load_scenario"]["label_supp"]) == ("Load rate", "Load scenario")
    assert (rows["smoothing"]["label"], rows["smoothing"]["lo_text"], rows["smoothing"]["hi_text"],
            rows["smoothing"]["default_text"]) == ("Smoothing", "5 min", "60 min", "15 min")
    assert "catalog" not in rows and "slow_slot" not in rows        # the eleventh and twelfth widest, left out
    # the four rows with a setting at which Sublet loses every week are drawn
    assert {"alpha", "load_scenario", "transfer_fee", "alpha_p"} <= set(rows)
    for r in d["rows"]:                                           # an end without a marker is the default ...
        for end in ("lo", "hi"):
            assert (r[f"{end}_point"] == "default") is (r[f"{end}_point"] not in {p["name"] for p in r["points"]})
            if r[f"{end}_point"] == "default":                    # ... and has no label: the row label gives it
                assert r[f"{end}_text"] is None and r[f"{end}_text_supp"]
            else:
                assert r[f"{end}_text"]
    assert {r["id"] for r in d["rows"] if r["lo_text"] is None or r["hi_text"] is None} == {
        "transfer_fee", "mu_split", "tightness", "xi"}
    lab = d["labels"]
    assert (lab["fallback"], lab["default"], " ".join(lab["key_title"])) == (
        "All-fallback", "Default {v:.1f}%", "Cheaper than both in:")
    assert [lab[s] for s in ("every", "some", "none")] == ["every week", "some weeks", "no week"]
    k = lay["key"]
    n = len(d["rows"])
    assert k["y_entries"] == [n - 3.5, n - 2.5, n - 1.5] and k["y_title"][-1] == n - 4.5     # midway between rows
    cap = lab["caption"]
    assert "filled, half-filled or open" in cap and "in every, some or no week" in cap
    assert "grey tick and dashed line: the default, its setting in parentheses" in cap
    assert "an end on the dashed line" not in cap and "%" not in cap        # the default's saving: in the figure only


def _bbox_pt(artist, r):
    bb = artist.get_window_extent(r)
    k = 72.0 / artist.get_figure(root=True).dpi
    return bb.x0 * k, bb.y0 * k, bb.x1 * k, bb.y1 * k


def test_drawing():
    mod = module()
    d = fixture_payload()["data"]
    fig = mod.draw(d)
    ax = fig._sublet_axes["a"]
    r = fig.canvas.get_renderer()
    fig.canvas.draw()
    k = 72.0 / fig.dpi
    ax0, ay0, ax1, ay1 = _bbox_pt(ax, r)
    rows = {row["id"]: (i, row) for i, row in enumerate(d["rows"])}
    dflt = d["default_saving_pct"]
    zero = ax.transData.transform((0.0, 0))[0] * k
    # the reference lines: each in one piece, behind the opaque bars
    (zl,) = [c for c in ax.collections if getattr(c, "_sublet_role", "") == "reference:fallback"]
    assert len(zl.get_segments()) == 1
    (seg,) = zl.get_segments()
    assert sorted(seg[:, 1]) == pytest.approx(sorted(d["layout"]["ylim"])) and set(seg[:, 0]) == {0.0}
    (dl,) = [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "reference:default"]
    assert list(dl.get_xdata()) == [dflt, dflt]
    bars = [p for p in ax.patches if hasattr(p, "_sublet_row")]
    assert sorted(p._sublet_row for p in bars) == sorted(rows)
    for p in bars:
        _, row = rows[p._sublet_row]
        assert p.get_x() == pytest.approx(row["lo"]) and p.get_x() + p.get_width() == pytest.approx(row["hi"])
        assert p.get_facecolor()[3] == 1.0 and p.zorder > max(zl.zorder, dl.zorder)
    ticks = [c for c in ax.collections if getattr(c, "_sublet_role", "") == "default_tick"]
    assert sorted(c._sublet_row for c in ticks) == sorted(rows)
    for c in ticks:                                                          # on the bar, taller than it
        (sg,) = c.get_segments()
        i, _ = rows[c._sublet_row]
        assert set(sg[:, 0]) == {dflt} and min(sg[:, 1]) < i - mod.BAR_H / 2 and max(sg[:, 1]) > i + mod.BAR_H / 2
        assert c.zorder > bars[0].zorder
    # the markers: one per setting, in its state, each right after its white halo
    marks = [ln for ln in ax.lines if hasattr(ln, "_sublet_state")]
    assert sorted((ln._sublet_row, ln._sublet_point) for ln in marks) == sorted(
        (row["id"], p["name"]) for _, row in rows.values() for p in row["points"])
    for ln in marks:
        _, row = rows[ln._sublet_row]
        (p,) = [p for p in row["points"] if p["name"] == ln._sublet_point]
        assert ln._sublet_state == p["state"] and list(ln.get_xdata()) == [p["median"]]
        face, fill = ln.get_markerfacecolor(), ln.get_fillstyle()
        if ln._sublet_state == "every":
            assert fill == "full" and face != "white"
        elif ln._sublet_state == "some":
            assert fill == "left" and face != "white" and ln.get_markerfacecoloralt() == "white"
        else:
            assert fill == "full" and face == "white"
        halo = ax.lines[ax.lines.index(ln) - 1]
        assert halo._sublet_role == "halo" and list(halo.get_xdata()) == [p["median"]]
        assert halo.get_markerfacecolor() == "white" and halo.get_markersize() > ln.get_markersize() + \
            ln.get_markeredgewidth()
        px, py = ax.transData.transform((p["median"], rows[ln._sublet_row][0])) * k
        assert ax0 + 2.0 <= px <= ax1 - 2.0 and ay0 + 2.0 <= py <= ay1 - 2.0
        # the settings at the bar's ends at the registry's size, the interior ones smaller
        interior = p["name"] not in {row["lo_point"], row["hi_point"]}
        assert ln._sublet_interior is interior
        assert ln.get_markersize() == (mod.INTERIOR_PT if interior else style.SUBLET_MARKER_PT)
    assert sum(ln._sublet_interior for ln in marks) == 13                    # alpha 2, load 6, fee 2, mu 1, tight 2
    for rid in rows:             # per row: the interior first, then the ends; each every, some, none on top
        sub = [ln for ln in marks if ln._sublet_row == rid]
        assert [ln._sublet_interior for ln in sub] == sorted((ln._sublet_interior for ln in sub), reverse=True)
        for part in (True, False):
            order = [mod.STATES.index(ln._sublet_state) for ln in sub if ln._sublet_interior is part]
            assert order == sorted(order)
    # the end labels
    ends = [t for t in ax.texts if str(getattr(t, "_sublet_role", "")).startswith("end_label")]
    assert len(ends) == sum(bool(row["lo_text"]) + bool(row["hi_text"]) for row in d["rows"])
    inside = [t for t in ends if t._sublet_role == "end_label:lo_inside"]
    assert {t._sublet_row for t in inside} == set(d["layout"]["inside"])
    for t in ends:
        _, row = rows[t._sublet_row]
        assert t.get_color() == mod.END_COLOR
        x0, _, x1, _ = _bbox_pt(t, r)
        assert ax0 + 1.0 <= x0 and x1 <= ax1 - 1.0                          # inside the axes
        lo = ax.transData.transform((row["lo"], 0))[0] * k
        hi = ax.transData.transform((row["hi"], 0))[0] * k
        if t._sublet_role == "end_label:lo_inside":                         # right of its marker, before the next
            nxt = min(p["median"] for p in row["points"] if p["median"] > row["lo"] + 1e-9)
            assert x0 >= lo + style.SUBLET_MARKER_PT / 2.0 + 1.0
            assert x1 <= ax.transData.transform((nxt, 0))[0] * k - style.SUBLET_MARKER_PT / 2.0 - 1.0
            assert x0 < zero < x1                                            # on the bar, over the hidden zero line
        else:
            assert (x1 <= lo - 2.0) if t._sublet_role.endswith(":lo") else (x0 >= hi + 2.0)   # outside its bar
    # the row labels: the name in black, the default in grey right of it
    for rid, (i, row) in rows.items():
        parts = {t._sublet_role: t for t in ax.texts if getattr(t, "_sublet_row", None) == rid
                 and t._sublet_role.startswith("row_label")}
        dft = parts["row_label_default"]
        assert dft.get_text() == f"({row['default_text']})" and dft.get_color() == mod.DEFAULT_TEXT_COLOR
        assert parts["row_label"].get_color() == "black"
        assert _bbox_pt(parts["row_label"], r)[2] < _bbox_pt(dft, r)[0] <= _bbox_pt(dft, r)[2] < ax0
        assert _bbox_pt(parts["row_label"], r)[0] >= mod.OUTER_IN * 72.0 - 0.5
    # the key: no legend; right of the zero line; entries midway between two rows' centers; clear of the data
    assert ax.get_legend() is None
    key = [a for a in list(ax.texts) + list(ax.lines) if str(getattr(a, "_sublet_role", "")).startswith("key")]
    assert [t.get_text() for t in key if t._sublet_role == "key_entry"] == ["every week", "some weeks", "no week"]
    assert [t.get_text() for t in key if t._sublet_role == "key_title"] == ["Cheaper than", "both in:"]
    assert [h._sublet_key_state for h in key if h._sublet_role == "key_handle"] == ["every", "some", "none"]
    for t in key:
        if t._sublet_role == "key_entry":
            assert t.get_position()[1] % 1.0 == pytest.approx(0.5)
    boxes = [_bbox_pt(a, r) for a in key]
    assert min(b[0] for b in boxes) > zero + 2.0
    others = [t for t in ax.texts if t not in key and t.get_text()]
    for kx0, ky0, kx1, ky1 in boxes:
        for t in others:
            x0, y0, x1, y1 = _bbox_pt(t, r)
            assert x1 < kx0 or x0 > kx1 or y1 < ky0 or y0 > ky1, t.get_text()   # the key covers no text
        for ln in marks:                                                     # ... no marker
            px, py = ax.transData.transform((ln.get_xdata()[0], ln.get_ydata()[0])) * k
            assert not (kx0 - 2.0 < px < kx1 + 2.0 and ky0 - 2.0 < py < ky1 + 2.0)
        for p in bars:                                                       # ... and no bar
            x0, y0, x1, y1 = _bbox_pt(p, r)
            assert x1 < kx0 or x0 > kx1 or y1 < ky0 or y0 > ky1
    refs = [t for t in ax.texts if getattr(t, "_sublet_role", "") == "reference_label"]
    assert len(refs) == 2 and all(_bbox_pt(t, r)[1] > ay1 for t in refs)
    assert [t.get_text() for t in refs] == ["All-fallback", f"Default {d['default_saving_pct']:.1f}%"]
    assert not [ln for ln in ax.lines if getattr(ln, "_sublet_role", "") == "guide"]
    assert not style.text_overlaps(fig)


# ---------------------------------------------------------------------------------------------------------------
# Checks
@pytest.mark.parametrize("gone", [ANALYSIS, EXTRACT])
def test_missing_input_exits_2(tmp_path, monkeypatch, capsys, gone):
    root = copy_tree(tmp_path)
    (root / gone).unlink()
    set_tree(monkeypatch, tmp_path, root)
    with pytest.raises(SystemExit) as e:
        module().main([])
    assert e.value.code == 2 and gone in capsys.readouterr().err
    assert not (tmp_path / "pdf").exists()


def test_stale_extract_and_missing_open_end_are_refused(tmp_path, monkeypatch):
    mod = module()
    root = copy_tree(tmp_path)
    set_tree(monkeypatch, tmp_path, root)
    a = jl(root / ANALYSIS)
    a["headline"] = dict(a.get("headline") or {}, note="changed")
    (root / ANALYSIS).write_text(json.dumps(a))
    with pytest.raises(style.StyleError, match="stale extract"):
        mod.build(Inputs())
    resha(root)
    mod.build(Inputs())
    monkeypatch.setattr(mod, "OPEN_REQUIRED", mod.OPEN_REQUIRED + ("alpha03",))   # alpha = 0.3 holds every week
    with pytest.raises(style.StyleError, match="alpha03"):
        mod.build(Inputs())
    monkeypatch.setattr(mod, "OPEN_REQUIRED", mod.OPEN_REQUIRED[:3])            # an open setting the text omits
    with pytest.raises(style.StyleError, match="scen_cold_wan_1gbps"):
        mod.build(Inputs())


def test_reduced_input_is_not_written_into_paper(monkeypatch, tmp_path):
    root = copy_tree(tmp_path)
    a = jl(root / ANALYSIS)
    a["meta"]["reduced"] = True
    (root / ANALYSIS).write_text(json.dumps(a))
    resha(root)
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(root))
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    before = sorted(p.name for p in (REPO / "paper" / "figures").iterdir())
    with pytest.raises(SystemExit) as e:
        module().main([])
    assert "reduced" in str(e.value.code)
    assert sorted(p.name for p in (REPO / "paper" / "figures").iterdir()) == before
    # a reduced extract, nor into code/sim/out/figs/
    p = fixture_payload()
    p["data"]["meta"]["reduced"] = True
    red = tmp_path / "reduced.json"
    red.write_text(json.dumps(p))
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))
    monkeypatch.delenv(style.ENV_OUT_DIR, raising=False)
    had = (style.DEFAULT_OUT_DIR / f"{NAME}.json").read_bytes()
    with pytest.raises(SystemExit) as e:
        module().main(["--from-extract", str(red)])
    assert "reduced" in str(e.value.code) and (style.DEFAULT_OUT_DIR / f"{NAME}.json").read_bytes() == had
    assert not (tmp_path / "pdf").exists()
    # with both folders elsewhere it draws
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    module().main(["--from-extract", str(red)])
    assert (tmp_path / "pdf" / f"{NAME}.pdf").is_file()


# ---------------------------------------------------------------------------------------------------------------
# Rebuild entry
@pytest.fixture
def registry_without_test_figures():
    leaked = {k: v for k, v in style.FIGURES.items() if k.startswith("test_")}
    for k in leaked:
        del style.FIGURES[k]
    yield
    style.FIGURES.update(leaked)


def test_rebuild_lists_fig8sens_and_keeps_it_pending(registry_without_test_figures, tmp_path):
    ents = rb.entries()
    by = {e.name: e for e in ents}
    e = by[NAME]
    assert e.kind == "main" and (e.script, e.module) == ("code/sim/figs/fig8_sens.py", "figs.fig8_sens")
    assert e.outputs == ("paper/figures/fig8sens.pdf", "code/sim/out/figs/fig8sens.json",
                         "code/sim/out/figs/fig8sens.png")
    assert rb.MS9_SCRIPTS[NAME] == e.script and tuple(e.run_inputs) == module().RUN_INPUTS
    assert tuple(rb.MS9_RUN_INPUTS[NAME]) == module().RUN_INPUTS
    root = tmp_path / "root"
    root.mkdir()
    assert rb.is_pending(root, e)
    cov = rb.coverage(root, [e])
    assert cov["pending"] == [NAME] and cov["missing"] == []
    for rel in module().RUN_INPUTS:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("{}")
    assert not rb.is_pending(root, e)
    assert rb.coverage(root, [e])["missing"] == sorted(e.outputs)
    for rel in e.outputs:                                        # the repository: the outputs are there
        assert (REPO / rel).is_file()
