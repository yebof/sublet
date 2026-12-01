"""Tests of the registrations of the MS9 main-text figures: figs/style.py's MS9 block (the
four figures fig8robust, fig8bound, fig8loss and fig8sens with their sizes and FIGURE_POLICIES sets, and the key
rr_renew_ad) and figs/rebuild.py's MS9 block (MS9_SCRIPTS, MS9_RUN_DIRS, MS9_RUN_INPUTS and their entries). Quick;
every file is written under pytest's tmp_path.

- Figures: the four at their sizes, main-text figures, each set within the registry, passing check_policies with unique
  labels and no (marker, fill) twice, without a legacy key; figure_sets() holds them and check_legacy() passes; the
  print sheet orders them after fig7.
- Key: rr_renew_ad as specified (label, color, marker, fill, line style, group, family, no edge color, the registry's
  line width, marker size and z-order), its triple, its (color, marker) pair and its label no other key's, no pinned
  (color, marker) pair; right after rr_renew, the earlier keys in their order (MS7_KEYS, MS7_SUPP_KEYS and
  MS8_SUPP_KEYS still last); beside BL1 it fails the color rule.
- Block: style.py's MS9 block, after the MS8 block X7, sets every MS9 figure and its set, and no line outside it
  does; the same for rebuild.py's MS9 block and its maps.
- Rebuild: the four entries listed from MS9_SCRIPTS while their scripts are missing (main text, module from the path;
  PDF, extract and preview; run inputs MS9_RUN_INPUTS, none for fig8loss), pending in a tree without their run outputs
  (fig8loss never: an ordinary entry), ordinary once the run outputs are there; a reduced extract is a list error; a
  script at its path gives the entry its RUN_INPUTS; a script away from its path, with run inputs outside the MS9 run
  folders, or without RUN_INPUTS where MS9_RUN_INPUTS names them is a list error, and fig8loss with RUN_INPUTS () is
  an ordinary entry.
"""
from __future__ import annotations

import json
import re
import types
from pathlib import Path

import pytest

from fixtures import SIM

from figs import print_sheet
from figs import rebuild as rb
from figs import style as st

REPO = SIM.parents[1]
SIZES = {"fig8robust": ("W2", 2.00), "fig8bound": ("W1", 1.85), "fig8loss": ("W1", 1.95), "fig8sens": ("W1", 1.95)}
SETS = {"fig8robust": ("sublet_v2", "bl1", "bl1_bo", "bl5_cur", "bl2", "bl3_0", "bl4", "mpc", "mpc_oracle", "a9p"),
        "fig8bound": ("sublet_v2", "bl1_gp", "cap_cr_b", "cap_cr_slot", "cap_cr_latch", "cap_gr_b", "a9", "bl1"),
        "fig8loss": ("rr_renew_ad", "rr_renew", "marking"),
        "fig8sens": ("sublet_v2",)}
SCRIPTS = {"fig8robust": "code/sim/figs/fig8_robust.py", "fig8bound": "code/sim/figs/fig8_bound.py",
           "fig8loss": "code/sim/figs/fig8_loss.py", "fig8sens": "code/sim/figs/fig8_sens.py"}
RUN_DIRS = ("code/sim/out/e7r/", "code/sim/out/e7o/", "code/sim/out/e7b/", "code/sim/out/s1v2/")
RUN_INPUTS = {"fig8robust": ("code/sim/out/e7r/analysis.json", "code/sim/out/e7o/analysis.json"),
              "fig8bound": ("code/sim/out/e7b/analysis.json",),
              "fig8sens": ("code/sim/out/s1v2/analysis.json",)}
# the (color, marker) pairs that tests/test_ms3_additions.py and test_ms4_additions.py pin (the PINNED list)
PINNED = ("a3_rot", "cold", "psi_01", "psi_03", "psi_05", "a6_red_off", "a6_always2", "bl3_n0", "bl3_n1")


@pytest.fixture()
def registry_without_test_figures(monkeypatch):
    """rebuild.entries() needs a script for every figure of style.FIGURES; the test-only figures that earlier test
    modules register ('test_*') are left out for the test (as tests/test_rebuild.py does)."""
    for k in [k for k in st.FIGURES if k.startswith("test_")]:
        monkeypatch.delitem(st.FIGURES, k)


def _mf(keys):
    return [(st.POLICIES[k].marker, st.POLICIES[k].fill) for k in keys if st.POLICIES[k].marker is not None]


# ---------------------------------------------------------------- figures and sets
def test_figures_and_sets():
    for name, (width, height) in SIZES.items():
        spec = st.FIGURES[name]
        assert (spec.width, spec.height_in, spec.main) == (width, height, True), name
        assert st.figure_spec(name).size_in == (st.WIDTHS[width], height)
        keys = st.FIGURE_POLICIES[name]
        assert keys == SETS[name] and set(keys) <= set(st.POLICIES), name
        st.check_policies(keys)
        assert len(set(_mf(keys))) == len(_mf(keys)), name                    # no (marker, fill) twice
        labels = [st.POLICIES[k].label for k in keys]
        assert len(set(labels)) == len(labels), name
        assert not set(keys) & set(st.LEGACY_KEYS) and name not in st.LEGACY_PENDING, name
        assert st.figure_sets()[name] == keys
    st.check_legacy()
    main = print_sheet.main_figures()
    assert main[main.index("fig7") + 1:] == ["fig8bound", "fig8loss", "fig8robust", "fig8sens"]


# ---------------------------------------------------------------- the key
def test_rr_renew_ad_as_built(tmp_path):
    assert st.MS9_KEYS == ("rr_renew_ad",)
    p = st.POLICIES["rr_renew_ad"]
    assert (p.label, p.color, p.marker, p.fill, p.linestyle, p.group, p.family, p.edgecolor) == \
        ("RR-renew, adaptive lender", "#E69F00", "h", "filled", "-", "ours", "o1", None)
    assert (p.linewidth, p.markersize, p.zorder) == (st.LINE_PT, st.MARKER_PT, st.Z_DATA)
    assert p.note.startswith("MS9") and p.color == st.POLICIES["rr_renew"].color
    others = [q for q in st.POLICIES.values() if q.key != p.key]
    assert p.triple not in {q.triple for q in others}
    assert (p.color.upper(), p.marker) not in {(q.color.upper(), q.marker) for q in others}
    assert p.label not in {q.label for q in others}
    for q in PINNED:
        assert (p.color.upper(), p.marker) != (st.POLICIES[q].color.upper(), st.POLICIES[q].marker), q
    # right after rr_renew; the earlier keys in their order, the appended MS7 and MS8 keys still last
    order = list(st.POLICIES)
    i = order.index("rr_renew")
    assert order[i:i + 3] == ["rr_renew", "rr_renew_ad", "marking"] and order.count("rr_renew_ad") == 1
    rest = [k for k in order if k not in st.MS9_KEYS]
    m = len(st.MS7_KEYS) + len(st.MS7_SUPP_KEYS) + len(st.MS8_SUPP_KEYS)
    assert tuple(rest[len(rest) - m:]) == st.MS7_KEYS + st.MS7_SUPP_KEYS + st.MS8_SUPP_KEYS
    assert st.legend_order(SETS["fig8loss"]) == ["rr_renew", "rr_renew_ad", "marking"]
    # BL1's orange is another family's: never in one figure with it
    with pytest.raises(st.StyleError, match="share"):
        st.check_policies(["rr_renew_ad", "bl1"])
    assert not any("rr_renew_ad" in ks and "bl1" in ks for ks in st.figure_sets().values())
    # the label sets at TICK_PT with the registry's fonts
    name = "test_ms9_labels"
    st.register_supplementary(name, "W1", 2.2)
    fig = st.new_figure(name)
    fig.text(0.05, 0.9, p.label, fontsize=st.TICK_PT, va="top")
    rep = st.save(fig, name, {"keys": list(st.MS9_KEYS)}, pdf_dir=tmp_path / "p", out_dir=tmp_path / "o")
    assert rep["outside_page"] == [] and (tmp_path / "p" / f"{name}.pdf").is_file()


# ---------------------------------------------------------------- the blocks
def _block(src: str, start: str, end: str) -> tuple[str, str]:
    """(the block's body, the source without it); exactly one block."""
    blocks = re.findall(rf"^{re.escape(start)}.*?^{re.escape(end)}\n", src, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 1, start
    return blocks[0], src.replace(blocks[0], "")


def test_style_block():
    src = (SIM / "figs" / "style.py").read_text(encoding="utf-8")
    body, rest = _block(src, "# MS9 block", "# end MS9 block")
    assert src.index("# end MS8 block X7") < re.search(r"^# MS9 block", src, re.MULTILINE).start()
    assert set(re.findall(r'^FIGURES\["(\w+)"\] = FigureSpec\("\1"', body, re.MULTILINE)) == set(SIZES)
    assert set(re.findall(r'^FIGURE_POLICIES\["(\w+)"\]', body, re.MULTILINE)) == set(SETS)
    assert re.search(r'Policy\("rr_renew_ad"', body) and not re.search(r'Policy\("rr_renew_ad"', rest)
    for name in SIZES:
        assert f'FIGURES["{name}"]' not in rest and f'FIGURE_POLICIES["{name}"]' not in rest, name


def test_rebuild_block():
    src = (SIM / "figs" / "rebuild.py").read_text(encoding="utf-8")
    body, rest = _block(src, "# MS9 block", "# end MS9 block")
    assert src.index("# end MS8 block X6") < re.search(r"^# MS9 block", src, re.MULTILINE).start()
    for var in ("MS9_SCRIPTS", "MS9_RUN_DIRS", "MS9_RUN_INPUTS"):
        assert re.search(rf"^{var} = ", body, re.MULTILINE) and not re.search(rf"^{var} = ", rest, re.MULTILINE), var
    assert rb.MS9_SCRIPTS == SCRIPTS and rb.MS9_RUN_DIRS == RUN_DIRS and rb.MS9_RUN_INPUTS == RUN_INPUTS
    assert set(rb.MS9_SCRIPTS) == set(SIZES) and set(rb.MS9_RUN_INPUTS) == set(SIZES) - {"fig8loss"}
    for name, script in SCRIPTS.items():
        assert re.fullmatch(r"code/sim/figs/fig\d+_\w+\.py", script), name        # rb.figure_scripts() lists it
    for ri in RUN_INPUTS.values():
        assert all(p.startswith(RUN_DIRS) and (REPO / p).is_file() for p in ri), ri      # the versioned analyses
    assert not set(rb.MS9_SCRIPTS) & (set(rb.MS5B_SCRIPTS) | set(rb.MS6_SCRIPTS) | set(rb.MS7_SCRIPTS)
                                      | set(rb.MS7_SUPP_SCRIPTS) | set(rb.MS8_SUPP_SCRIPTS))


# ---------------------------------------------------------------- rebuild
def test_rebuild_lists_the_figures(registry_without_test_figures, tmp_path):
    ents = rb.entries()
    by = {e.name: e for e in ents}
    main = [e.name for e in ents if e.kind == "main"]
    assert main[main.index("fig7") + 1:] == ["fig8bound", "fig8loss", "fig8robust", "fig8sens"]
    for name, script in SCRIPTS.items():
        e = by[name]
        assert (e.kind, e.script, e.module, e.extract) == \
            ("main", script, f"figs.{Path(script).stem}", f"code/sim/out/figs/{name}.json"), name
        assert e.outputs == (f"paper/figures/{name}.pdf", f"code/sim/out/figs/{name}.json",
                             f"code/sim/out/figs/{name}.png"), name
        if not (REPO / script).is_file():
            assert e.run_inputs == RUN_INPUTS.get(name, ()), name
        else:
            assert e.run_inputs == tuple(rb._import(e.module).RUN_INPUTS), name
        assert rb.pending_inputs(e) == e.run_inputs
        if name in RUN_INPUTS:
            assert any(p.startswith(RUN_DIRS) for p in e.run_inputs), name
    ours = [by[n] for n in SCRIPTS]
    # a tree without the run outputs: three pending, fig8loss an ordinary entry whose outputs are missing
    root = tmp_path / "root"
    root.mkdir()
    cov = rb.coverage(root, ours)
    assert cov["pending"] == ["fig8robust", "fig8bound", "fig8sens"]          # in the order of `ours`
    assert cov["missing"] == sorted(by["fig8loss"].outputs)
    work = tmp_path / "work"
    work.mkdir()
    rows = rb.run_entries(rb.Run(root, work, True, None, True), ents, [by["fig8bound"], by["fig8sens"]])
    assert [r["status"] for r in rows] == ["pending", "pending"] and not (work / "_time").exists()
    assert rb.totals(rows, [], {})["failed"] == []
    # once the run outputs are in the tree, ordinary entries
    for e in ours:
        for rel in e.run_inputs:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text("{}")
    assert not any(rb.is_pending(root, e) for e in ours)
    assert rb.coverage(root, ours)["missing"] == sorted(p for e in ours for p in e.outputs)
    # fig8robust stays pending while one of its two analyses is missing
    root2 = tmp_path / "root2"
    (root2 / RUN_INPUTS["fig8robust"][0]).parent.mkdir(parents=True)
    (root2 / RUN_INPUTS["fig8robust"][0]).write_text("{}")
    assert rb.is_pending(root2, by["fig8robust"]) and not rb.is_pending(root2, by["fig8loss"])
    # a reduced extract is a list error of the coverage (style.save's layout: meta under data)
    root3 = tmp_path / "root3"
    (root3 / "code/sim/out/figs").mkdir(parents=True)
    (root3 / by["fig8sens"].extract).write_text(json.dumps({"figure": "fig8sens", "data": {"meta": {"reduced": True}}}))
    cov = rb.coverage(root3, ours)
    assert not cov["ok"] and len(cov["errors"]) == 1 and cov["errors"][0].startswith("code/sim/out/figs/fig8sens.json")


def _with_script(monkeypatch, name: str, script: str, **attrs):
    """rebuild's list with the main-text script `script` drawing `name` (attributes `attrs`), any real script of that
    figure left out."""
    module = ".".join(Path(script).relative_to("code/sim").with_suffix("").parts)
    fake = types.SimpleNamespace(NAME=name, **attrs)
    real = [s for s in rb.figure_scripts() if s[1] != module and s[2] != SCRIPTS[name]]
    monkeypatch.setattr(rb, "figure_scripts", lambda: real + [("main", module, script)])
    imp = rb._import
    monkeypatch.setattr(rb, "_import", lambda m: fake if m == module else imp(m))


def test_rebuild_reads_the_script_once_it_exists(registry_without_test_figures, monkeypatch, tmp_path):
    ri = ("code/sim/out/e7b/analysis.json", "code/sim/out/sublet_v2/main/summary.json")
    _with_script(monkeypatch, "fig8bound", SCRIPTS["fig8bound"], RUN_INPUTS=ri)
    e = {x.name: x for x in rb.entries()}["fig8bound"]
    assert e.run_inputs == ri and rb.pending_inputs(e) == ri and rb.is_pending(tmp_path, e)
    for rel in ri:
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("{}")
    assert not rb.is_pending(tmp_path, e)


def test_rebuild_fig8loss_is_an_ordinary_entry(registry_without_test_figures, monkeypatch, tmp_path):
    _with_script(monkeypatch, "fig8loss", SCRIPTS["fig8loss"], RUN_INPUTS=())
    e = {x.name: x for x in rb.entries()}["fig8loss"]
    assert e.run_inputs == () and rb.pending_inputs(e) == () and not rb.is_pending(tmp_path, e)


@pytest.mark.parametrize("name,script,attrs,match", [
    ("fig8sens", "code/sim/figs/fig8_tornado.py", dict(RUN_INPUTS=("code/sim/out/s1v2/analysis.json",)),
     "whose script is"),
    ("fig8sens", SCRIPTS["fig8sens"], dict(), "declares no RUN_INPUTS"),
    ("fig8robust", SCRIPTS["fig8robust"], dict(RUN_INPUTS=()), "declares no RUN_INPUTS"),
    ("fig8bound", SCRIPTS["fig8bound"], dict(RUN_INPUTS=("code/sim/out/e8q/analysis.json",)),
     "no file in an MS9 run folder"),
    ("fig8robust", SCRIPTS["fig8robust"], dict(RUN_INPUTS=("code/sim/out/figs/sf_stress_ms7.json",)),
     "not run outputs"),
    ("fig8loss", SCRIPTS["fig8loss"], dict(RUN_INPUTS=("paper/values/evaluation.json",)), "not run outputs"),
])
def test_rebuild_list_errors_of_a_script(registry_without_test_figures, monkeypatch, name, script, attrs, match):
    _with_script(monkeypatch, name, script, **attrs)
    with pytest.raises(rb.RebuildError, match=match):
        rb.entries()
