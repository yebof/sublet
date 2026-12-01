"""Tests of the registrations of the supplement's compact redraws: figs/style.py's Supplement compaction block
(COMPACT_BASES, COMPACT_SIZES, SUPP_POLICIES_COMPACT and the four supplementary figures sf_e7_decomp_c, sf_s1_v2_c,
sf_e7_grid_dev_c and sf_e11_guard_c) and figs/rebuild.py's Supplement compaction block (COMPACT_BASES, COMPACT_SCRIPTS
and their entries). Quick; every file is written under pytest's tmp_path.

- Figures: the four at their sizes, supplementary, each at its base's width and below its base's height, within the
  supplementary range and at a size the ink tests cover; each set is its base's set, within the registry, passing
  check_policies with unique labels and no (marker, fill) twice, without a legacy key; figure_sets() holds them and
  check_legacy() passes; no main-text figure changes.
- Blocks: style.py's block, after the MS9 block, sets the four figures' bases, sizes and sets, and no line outside it
  does; rebuild.py's block, after its MS9 block, defines COMPACT_BASES and COMPACT_SCRIPTS, and no line outside it does;
  the two COMPACT_BASES agree.
- Rebuild: the four entries listed from COMPACT_SCRIPTS while their scripts are missing (supplementary, module from
  the path; PDF, extract and preview; no run inputs), next to their bases; pending while the script is missing and
  none of its outputs exists, not once an output exists, and an ordinary entry once the script exists; a pending entry
  is not run and its record row names the missing script; a reduced extract is a list error; a script away from its
  path, with another BASE, with tables or with RUN_INPUTS is a list error.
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
BASES = {"sf_e7_decomp_c": "sf_e7_decomp", "sf_s1_v2_c": "sf_s1_v2", "sf_e7_grid_dev_c": "sf_e7_grid_dev",
         "sf_e11_guard_c": "sf_e11_guard"}
SIZES = {"sf_e7_decomp_c": ("W2", 1.9), "sf_s1_v2_c": ("W2", 2.1), "sf_e7_grid_dev_c": ("W2", 1.9),
         "sf_e11_guard_c": ("W2", 2.0)}
SCRIPTS = {n: f"code/sim/figs/supp/{n}.py" for n in BASES}
BASE_SIZES = {"sf_e7_decomp": ("W2", 2.4), "sf_s1_v2": ("W2", 2.5), "sf_e7_grid_dev": ("W2", 2.4),
              "sf_e11_guard": ("W2", 2.5)}


@pytest.fixture()
def registry_without_test_figures(monkeypatch):
    """rebuild.entries() needs a script for every figure of style.FIGURES; the test-only figures that earlier test
    modules register ('test_*') are left out for the test (as tests/test_rebuild.py does)."""
    for k in [k for k in st.FIGURES if k.startswith("test_")]:
        monkeypatch.delitem(st.FIGURES, k)


def _import_supp():
    import importlib
    import pkgutil

    import figs.supp
    for m in pkgutil.iter_modules(figs.supp.__path__):        # the MS3 scripts register their own sizes
        importlib.import_module(f"figs.supp.{m.name}")


def _mf(keys):
    return [(st.POLICIES[k].marker, st.POLICIES[k].fill) for k in keys if st.POLICIES[k].marker is not None]


# ---------------------------------------------------------------- figures and sets
def test_figures_sizes_and_sets():
    from test_figs_style import SUPP_SIZES_IN_USE
    _import_supp()
    assert st.COMPACT_BASES == BASES and st.COMPACT_SIZES == SIZES
    assert tuple(st.SUPP_POLICIES_COMPACT) == tuple(BASES)
    lo, hi = st.SUPP_HEIGHT_RANGE
    for name, (width, height) in SIZES.items():
        spec, base = st.FIGURES[name], st.FIGURES[BASES[name]]
        assert (spec.width, spec.height_in, spec.main) == (width, height, False), name
        assert (base.width, base.height_in, base.main) == BASE_SIZES[BASES[name]] + (False,), name   # frozen
        assert spec.width == base.width and lo <= height < base.height_in <= hi, name
        assert (width, height) in SUPP_SIZES_IN_USE, name
        assert st.register_supplementary(name, width, height) == spec
        with pytest.raises(st.StyleError, match="already registered"):
            st.register_supplementary(name, width, height + 0.1)
        keys = st.SUPP_POLICIES_COMPACT[name]
        assert keys == st.figure_sets()[BASES[name]] == st.figure_sets()[name], name
        assert set(keys) <= set(st.POLICIES) and len(set(keys)) == len(keys), name
        st.check_policies(keys)
        labels = [st.POLICIES[k].label for k in keys]
        assert len(set(labels)) == len(labels), name
        assert len(set(_mf(keys))) == len(_mf(keys)), name
        assert not set(keys) & set(st.LEGACY_KEYS) and name not in st.LEGACY_PENDING, name
    st.check_legacy()
    # no main-text figure: the print sheet's list is unchanged
    assert not set(BASES) & set(print_sheet.main_figures())
    assert not set(BASES) & set(st.FIGURE_POLICIES)


# ---------------------------------------------------------------- the blocks
def _block(src: str, start: str, end: str) -> tuple[str, str]:
    """(the block's body, the source without it); exactly one block."""
    blocks = re.findall(rf"^{re.escape(start)}.*?^{re.escape(end)}\n", src, re.MULTILINE | re.DOTALL)
    assert len(blocks) == 1, start
    return blocks[0], src.replace(blocks[0], "")


def test_style_block():
    src = (SIM / "figs" / "style.py").read_text(encoding="utf-8")
    body, rest = _block(src, "# Supplement compaction block", "# end Supplement compaction block")
    assert src.index("# end MS9 block") < re.search(r"^# Supplement compaction block", src, re.MULTILINE).start()
    for var in ("COMPACT_BASES", "COMPACT_SIZES", "SUPP_POLICIES_COMPACT"):
        assert re.search(rf"^{var}\b.* = ", body, re.MULTILINE), var
        assert not re.search(rf"^{var}\b.* = ", rest, re.MULTILINE), var
    for name in BASES:
        assert f'"{name}"' in body and f'"{name}"' not in rest, name
    assert "register_supplementary(_name, _width, _height)" in body


def test_rebuild_block():
    src = (SIM / "figs" / "rebuild.py").read_text(encoding="utf-8")
    body, rest = _block(src, "# Supplement compaction block", "# end Supplement compaction block")
    assert src.index("# end MS9 block") < re.search(r"^# Supplement compaction block", src, re.MULTILINE).start()
    for var in ("COMPACT_BASES", "COMPACT_SCRIPTS"):
        assert re.search(rf"^{var} = ", body, re.MULTILINE) and not re.search(rf"^{var} = ", rest, re.MULTILINE), var
    assert rb.COMPACT_BASES == BASES == st.COMPACT_BASES and rb.COMPACT_SCRIPTS == SCRIPTS
    for name in BASES:
        assert f'"{name}"' in body and f'"{name}"' not in rest, name
    assert not set(rb.COMPACT_SCRIPTS) & (set(rb.MS5B_SCRIPTS) | set(rb.MS6_SCRIPTS) | set(rb.MS7_SCRIPTS)
                                          | set(rb.MS7_SUPP_SCRIPTS) | set(rb.MS8_SUPP_SCRIPTS)
                                          | set(rb.MS9_SCRIPTS))
    for base in BASES.values():                     # each base's versioned extract, which its compact script reads
        assert (REPO / rb.EXTRACT_DIR / f"{base}.json").is_file(), base


# ---------------------------------------------------------------- rebuild
def test_rebuild_lists_the_figures(registry_without_test_figures, tmp_path):
    ents = rb.entries()
    names = [e.name for e in ents]
    by = {e.name: e for e in ents}
    for name, script in SCRIPTS.items():
        e = by[name]
        assert (e.kind, e.script, e.module, e.extract) == \
            ("supp", script, f"figs.supp.{name}", f"code/sim/out/figs/{name}.json"), name
        assert e.outputs == (f"paper/supplement/figures/{name}.pdf", f"code/sim/out/figs/{name}.json",
                             f"code/sim/out/figs/{name}.png"), name
        assert e.run_inputs == () and rb.pending_inputs(e) == (), name
        assert names.index(name) == names.index(BASES[name]) + 1, name          # by path: right after its base
        assert by[BASES[name]].kind == "supp"                                    # the frozen base keeps its entry
        if not (REPO / script).is_file():
            assert rb.is_pending(REPO, e) == (not any((REPO / p).is_file() for p in e.outputs)), name
        else:
            assert not rb.is_pending(REPO, e), name
    ours = [by[n] for n in SCRIPTS if not (REPO / SCRIPTS[n]).is_file()]
    if not ours:
        return
    # an empty tree: pending, not missing, and not run (the record's row names the missing script)
    root = tmp_path / "root"
    root.mkdir()
    cov = rb.coverage(root, ours)
    assert cov["pending"] == [e.name for e in ours] and cov["missing"] == [] and cov["ok"]
    work = tmp_path / "work"
    work.mkdir()
    rows = rb.run_entries(rb.Run(root, work, True, None, True), ents, ours[:1])
    assert [r["status"] for r in rows] == ["pending"] and ours[0].script in rows[0]["note"]
    assert not (work / "_time").exists() and rb.totals(rows, [], {})["failed"] == []
    # once one of its outputs is in the tree, an entry is no longer pending: its other outputs are missing
    e = ours[0]
    (root / e.outputs[0]).parent.mkdir(parents=True, exist_ok=True)
    (root / e.outputs[0]).write_bytes(b"%PDF placeholder\n")
    assert not rb.is_pending(root, e)
    assert rb.coverage(root, [e])["missing"] == sorted(e.outputs[1:])
    # a reduced extract is a list error of the coverage (style.save's layout: meta under data)
    root3 = tmp_path / "root3"
    (root3 / "code/sim/out/figs").mkdir(parents=True)
    (root3 / e.extract).write_text(json.dumps({"figure": e.name, "data": {"meta": {"reduced": True}}}))
    cov = rb.coverage(root3, [e])
    assert not cov["ok"] and len(cov["errors"]) == 1 and cov["errors"][0].startswith(e.extract)


def _with_script(monkeypatch, name: str, script: str, **attrs):
    """rebuild's list with the supplementary script `script` drawing `name` (attributes `attrs`), any real script of
    that figure left out."""
    module = ".".join(Path(script).relative_to("code/sim").with_suffix("").parts)
    fake = types.SimpleNamespace(NAME=name, **attrs)
    real = [s for s in rb.figure_scripts() if s[1] != module and s[2] != SCRIPTS[name]]
    monkeypatch.setattr(rb, "figure_scripts", lambda: real + [("supp", module, script)])
    imp = rb._import
    monkeypatch.setattr(rb, "_import", lambda m: fake if m == module else imp(m))
    return module


def test_rebuild_reads_the_script_once_it_exists(registry_without_test_figures, monkeypatch, tmp_path):
    name = "sf_e11_guard_c"
    _with_script(monkeypatch, name, SCRIPTS[name], BASE=BASES[name])
    monkeypatch.setattr(rb, "REPO", tmp_path)                  # the script "exists" in this checkout
    (tmp_path / SCRIPTS[name]).parent.mkdir(parents=True)
    (tmp_path / SCRIPTS[name]).write_text(f'NAME = "{name}"\n')
    e = {x.name: x for x in rb.entries()}[name]
    assert e.run_inputs == () and e.outputs[3:] == () and not rb.is_pending(tmp_path / "empty", e)
    assert rb.coverage(tmp_path / "empty", [e])["missing"] == sorted(e.outputs)


@pytest.mark.parametrize("script,attrs,match", [
    ("code/sim/figs/supp/sf_e11_guard_compact.py", dict(BASE="sf_e11_guard"), "whose script is"),
    (SCRIPTS["sf_e11_guard_c"], dict(), "BASE must be 'sf_e11_guard'"),
    (SCRIPTS["sf_e11_guard_c"], dict(BASE="sf_e11_inst"), "BASE must be 'sf_e11_guard'"),
    (SCRIPTS["sf_e11_guard_c"], dict(BASE="sf_e11_guard", TABLE="e11_scope.tex"), "writes tables"),
    (SCRIPTS["sf_e11_guard_c"], dict(BASE="sf_e11_guard", TABLES=("x.tex",)), "writes tables"),
    (SCRIPTS["sf_e11_guard_c"], dict(BASE="sf_e11_guard", RUN_INPUTS=("code/sim/out/e11/summary.json",)),
     "declares RUN_INPUTS"),
])
def test_rebuild_list_errors_of_a_script(registry_without_test_figures, monkeypatch, script, attrs, match):
    _with_script(monkeypatch, "sf_e11_guard_c", script, **attrs)
    with pytest.raises(rb.RebuildError, match=match):
        rb.entries()
