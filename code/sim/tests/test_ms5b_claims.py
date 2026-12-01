"""Tests of the MS5b claims report sublet/experiments/ms5b_claims.py. Quick: the inputs are the MS5b fixture tree
tests/fixtures_figs_ms5b/inputs/ (reduced-mode outputs of e7h's confirmation parts and the analysis on them, README
there; its values are not results) and copies of it in tmp_path, made unreduced and given a confirmation gate and a
copy record in the drivers' form, plus synthetic extracts, tables, float heights and rebuild records in the forms the
MS5b scripts and figs/rebuild.py write. Every output goes under pytest's tmp_path (never into paper/ or code/sim/out/).

- the verdict of each status; the fixture tree as it is (every summary reduced): every row that reads the summaries a
  bug, the others missing;
- the caption forms that C-H2b reads; the policy names and H1's names;
- RB-1; the jobs, copy, rebuild and caption blocks; the figure reruns.
"""
import copy
import hashlib
import json
import re
import shutil
from pathlib import Path

import pytest

from fixtures import SIM

from figs import rebuild as rb
from figs import style
from sublet.experiments import ms5b_claims as cb

REPO = SIM.parents[1]
FIX = Path(__file__).resolve().parent / "fixtures_figs_ms5b"
IN_ROOT = FIX / "inputs"
NOTE, PREREG, DESIGN = (REPO / "design" / "sublet_v2.md", REPO / "design" / "sublet_v2_prereg.md",
                        REPO / "design" / "Sublet_design.md")
OUT = "code/sim/out"
PARTS = ("main", "seeds", "second", "e3", "fam", "grid")
# the supplementary tables of W4 with the script that writes each (their file names fixed for the claims report)


# ---------------------------------------------------------------------------------------------------------------
def _p(root: Path, rel: str) -> Path:
    return root / OUT / rel


def _load(root: Path, rel: str):
    return json.loads(_p(root, rel).read_text())


def _save(root: Path, rel: str, obj) -> None:
    p = _p(root, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1))


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _row(root: Path, cid: str) -> dict:
    """One row computed on a fresh read of the tree."""
    return cb._Inputs(root).row(cid)


def _tree(tmp_path, reduced: bool = True, docs: bool = True) -> Path:
    """A copy of the fixture tree under tmp_path/in with meta.reduced set to `reduced` in the six summaries and, with
    `docs`, the design documents that the report reads copied into its design/."""
    root = tmp_path / "in"
    shutil.copytree(IN_ROOT / "code", root / "code")
    for p in PARTS:
        d = _load(root, f"sublet_v2/{p}/summary.json")
        d["meta"]["reduced"] = reduced
        _save(root, f"sublet_v2/{p}/summary.json", d)
    if docs:
        (root / "design").mkdir()
        for f in (NOTE, PREREG, DESIGN):
            shutil.copy(f, root / "design" / f.name)
    return root


def _tree_digests(top: Path) -> tuple[str, str]:
    """(versioned, full) digest of the six part folders: sha256 over the sorted lines '<path>\\t<sha256>' of their
    files, without runs/ for the versioned one (this test's own computation of the copy check's digests)."""
    files = [p for p in top.rglob("*") if p.is_file() and p.relative_to(top).parts[0] in PARTS]
    lines = sorted((p.relative_to(top).as_posix(), _sha(p)) for p in files)

    def dig(ls):
        h = hashlib.sha256()
        for a, b in ls:
            h.update(f"{a}\t{b}\n".encode())
        return h.hexdigest()
    return dig([x for x in lines if "/runs/" not in f"/{x[0]}"]), dig(lines)


def _copy_record(root: Path) -> None:
    """A passing copy record of the tree as it is now (ms5b_common.check_copy's fields)."""
    commit = _load(root, "sublet_v2/main/summary.json")["meta"]["git_revision"]
    ver, full = _tree_digests(root / OUT / "sublet_v2")
    checks = {k: True for k in ("same_file_list", "same_sha256", "no_symlinks", "json_readable", "revisions",
                                "revisions_recorded", "manifest_revision", "summary_ok", "no_running_records",
                                "run_log_done")}
    _save(root, "ms3_copy_sublet_v2.json", {"check": "copy", "exp": "sublet_v2", "driver": "e7h", "pass": True,
                                            "checks": checks, "clone_commit": commit, "parts": list(PARTS),
                                            "tree_sha256": full, "tree_sha256_versioned": ver, "n_files_copy": 1,
                                            "time": "2026-11-03T12:00:00"})


def _valid(tmp_path) -> Path:
    """An unreduced copy whose gate records are those of a passing confirmation gate at the summaries' commit (the
    pre-registration and the analysis hash of the copied documents), with a matching copy record."""
    root = _tree(tmp_path, reduced=False)
    pre = (root / "design" / PREREG.name).read_text()
    line = re.search(r"^analysis_sha256:\s*([0-9a-f]{64})\s*$", pre, re.M).group(1)
    for p in PARTS:
        d = _load(root, f"sublet_v2/{p}/summary.json")
        commit = d["meta"]["git_revision"]
        d["meta"]["confirmation_gate"] = {
            "ok": True, "reason": "pre-registration at HEAD, clean tree, analysis sha256 as recorded",
            "record": {"head": commit, "prereg": "design/sublet_v2_prereg.md", "prereg_at_head": True,
                       "prereg_sha256": _sha(root / "design" / PREREG.name), "analysis_sha256_prereg": line,
                       "analysis_sha256_head": line, "analysis_sha256_disk": line, "dirty_paths": [],
                       "pilot": {"anchor_is_ancestor": True, "sections_changed_since_anchor": []}}}
        _save(root, f"sublet_v2/{p}/summary.json", d)
    _copy_record(root)
    return root


@pytest.mark.parametrize("kind, status, explainable, want", [
    ("reproduction", "pass", False, "reproduced"), ("property", "pass", False, "holds"),
    ("hypothesis", "pass", True, "holds"), ("consequence", "pass", False, "holds"),
    ("informative", "pass", False, "informative"), ("informative", "informative", False, "informative"),
    ("consequence", "informative", False, "informative"), ("hypothesis", "informative", True, "informative"),
    ("property", "informative", False, "bug"), ("property", "fail", False, "bug"), ("hypothesis", "fail", True, "bug"),
    ("hypothesis", "explained", True, "explained"), ("property", "explained", False, "bug"),
    ("property", "missing", False, "missing"), ("property", "pending", False, "pending"),
    ("property", "bug_input", False, "bug"), ("property", None, False, "bug"), ("property", "done", False, "bug"),
])
def test_verdict_of_each_status(kind, status, explainable, want):
    v, note = cb.verdict(kind, status, explainable)
    assert v == want
    if want == "bug" and status not in ("fail", "bug_input"):
        assert note


def test_fixture_tree_as_is():
    """The fixture tree (every summary reduced): each row that reads the summaries or analysis.json (G, A, H, C, R) is
    a bug whose note names the reduced summaries; D-1, the F rows, FL-1 and RB-1 are missing (no pre-registration, no
    script, extract, heights or rebuild record there); the criterion does not hold."""
    rep = cb.build(IN_ROOT, figures=False)
    for r in rep["rows"]:
        if r["group"] in ("G", "A", "H", "C", "R"):
            assert r["verdict"] == "bug" and "reduced run" in r["note"], (r["id"], r["note"])
            assert f"{OUT}/sublet_v2/main/summary.json" in r["note"]
        elif r["group"] == "F" and (REPO / cb.F_ENTRIES[int(r["id"][2:]) - 1][1]).is_file():
            assert r["verdict"] in ("missing", "bug"), r["id"]          # a script landed: its extract is not there
        else:
            assert r["verdict"] == "missing", (r["id"], r["note"])
    c = rep["criterion"]
    assert not c["holds"] and set(c["bug"]) >= {"G-1", "A-1", "H1", "C-H5", "R-1"}






def test_caption_forms():
    """H2b's count as 'k of n', 'k of the n', 'k out of n' or 'k/n' (not inside a longer number); H1's set named by the
    phrase or by every policy, a registry label found through LaTeX wrappers (\\mbox, braces)."""
    assert cb.states_count("below in 3/16: 302", 3, 16) and cb.states_count("in 3 of the 16 weeks", 3, 16)
    assert cb.states_count("3 out of 16", 3, 16) and not cb.states_count("13 of 16", 3, 16)
    assert not cb.states_count("3 of 160", 3, 16)
    assert cb.names_policy(r"SpotHedge-style, \mbox{$N_{\mathrm{Extra}}=0$}; CoCaR-style", "BL3-0")
    assert cb.names_h1_set("the least of H1's set minus Sublet") == (True, list(cb.m5.H1_SET))
    named, unnamed = cb.names_h1_set("Greedy renting and CoCaR-style")
    assert not named and "BL2" in unnamed and "BL1" not in unnamed




def test_names_policy_and_h1_names():
    """A policy of H1's set is named by its tag as a whole token or by its registry label where no longer label of
    the registry starts; BL5's label is that of the lagged build."""
    assert cb.names_policy("rows BL1, BL2", "BL1") and not cb.names_policy("BL1-GP and BL1N", "BL1")
    assert not cb.names_policy("BL5-cur, BL5-tau60, BL5N", "BL5") and cb.names_policy("BL5 (lagged)", "BL5")
    assert cb.names_policy("RetroRenting-style, lagged", "BL5")
    assert not cb.names_policy("RetroRenting-style, lagged", "BL5-cur")
    assert cb.names_policy("RetroRenting-style and more", "BL5-cur")
    for tag, key in cb.H1_KEYS.items():
        assert cb.names_policy(style.POLICIES[key].label, tag), tag


# ---------------------------------------------------------------- F rows on a stand-in figure module


def _rb_record(root: Path) -> dict:
    """A rebuild record of a passing MS5b exit run (figs/rebuild.py's fields that RB-1 reads), whose one compared
    output is a file of the tree, with today's entries and every hand-set file checked."""
    rel = f"{OUT}/sublet_v2/analysis.md"
    sha = _sha(root / rel)
    return {"status": "pass", "pass": True, "error": None, "reasons": [],
            "meta": {"module": "figs.rebuild", "mode": "check", "only": None, "root_is_repository": True,
                     "git_revision": "0" * 40, "tracked_files_dirty": False, "written": "2026-11-05T12:00:00",
                     "versions": {"python": "3.12.3"}, "fonts": {}},
            "coverage": {"ok": True, "unlisted": [], "missing": [], "errors": []},
            "outputs": [{"path": rel, "entry": "x", "sha256": sha, "versioned_sha256": sha, "identical": True,
                         "written": True}],
            "entries": [{"name": n, "kind": k, "outputs": o, "run": True} for n, k, o in cb._rebuild_entries()],
            "heights": {"plain": {"equal": True}, "ms4": {"equal": True}, "ms5b": {"equal": True}},
            "hand_set": [{"path": p, "ok": True} for p in rb.HAND_SET], "unexpected": [],
            "totals": {"n_scripts": 1, "n_ok": 1, "failed": [], "n_outputs": 1, "n_identical": 1, "different": [],
                       "not_written": [], "heights_equal": {"plain": True, "ms4": True, "ms5b": True}}}


def test_rb1(tmp_path):
    """RB-1 holds on the record of a passing MS5b exit run; a record without the 'ms5b' heights (MS5's exit run) is
    missing; unequal ms5b heights, a hand-set file of figs.rebuild.HAND_SET unchecked, entries other than today's
    list, and ms5_claims' conditions (here a stale output and the mode) make it a bug; no record is missing."""
    root = _tree(tmp_path)
    assert _row(root, "RB-1")["verdict"] == "missing"
    good = _rb_record(root)
    _save(root, "figs/rebuild.json", good)
    r = _row(root, "RB-1")
    assert r["verdict"] == "holds", r["note"]
    for name, change, want, words in (
            ("ms5", lambda d: d["heights"].pop("ms5b"), "missing", "earlier milestone"),
            ("heights", lambda d: d["heights"]["ms5b"].update(equal=False), "bug", "ms5b equal False"),
            ("hand", lambda d: d["hand_set"].pop(), "bug", "not checked"),
            ("entries", lambda d: d["entries"].pop(), "bug", "today's rebuild list"),
            ("stale", lambda d: d["outputs"][0].update(versioned_sha256="f" * 64), "bug", "stale"),
            ("mode", lambda d: d["meta"].update(mode="in_place"), "bug", "mode 'in_place'")):
        d = copy.deepcopy(good)
        change(d)
        _save(root, "figs/rebuild.json", d)
        r = _row(root, "RB-1")
        assert r["verdict"] == want and words in r["note"], (name, r["note"])


# ---------------------------------------------------------------- blocks, figures, command line
def test_jobs_copy_rebuild_and_caption_blocks(tmp_path):
    """The jobs block lists every job of the six manifests with the two e7h records (all 'ok' in the fixture); a
    removed record is blocking and an e3 MILP job stopped at the wall-clock limit is not, so G-4 still holds;
    the copy block reads the sublet_v2 record; the rebuild block the record; the caption drafts come from the
    extracts of the MS5b figures and Table III v2, a reduced one noted."""
    root = _valid(tmp_path)
    jb = cb.jobs_block(cb._Inputs(root))
    assert list(jb["rows"]) == list(PARTS) and jb["n_blocking"] == 0
    for p in PARTS:
        n = len(_load(root, f"sublet_v2/{p}/manifest.json")["jobs"])
        r = jb["rows"][p]
        assert r["present"] and r["n_listed"] == n and r["by_status"] == {"ok": n + 2} and r["n_unlisted_records"] == 0
    jobs = _p(root, "sublet_v2/e3/jobs")
    milp = next(p for p in sorted(jobs.glob("e3__milp__*.json")))
    rec = json.loads(milp.read_text())
    rec["status"] = "wall_limit"
    milp.write_text(json.dumps(rec))
    week = next(p for p in sorted(_p(root, "sublet_v2/main/jobs").glob("e7h__main__*.json")))
    week.unlink()
    jb = cb.jobs_block(cb._Inputs(root))
    assert jb["rows"]["e3"]["n_blocking"] == 0 and jb["rows"]["e3"]["n_milp_lp_fallback"] == 1
    assert jb["rows"]["main"]["n_blocking"] == 1 and jb["rows"]["main"]["blocking"][0]["status"] == "no record"
    g4 = _row(root, "G-4")
    assert g4["verdict"] == "bug" and "main: " in g4["note"] and "e3: " not in g4["note"]
    cp = cb.copy_block(cb._Inputs(root))
    assert list(cp["records"]) == ["sublet_v2"] and cp["records"]["sublet_v2"]["pass"] is True
    assert cp["one_commit"] is True
    assert not cb.rebuild_block(cb._Inputs(root))["present"]
    _save(root, "figs/fig4v2.json", {"figure": "fig4v2", "data": {"labels": {"caption": "Draft."},
                                                                 "meta": {"reduced": True}}, "sources": []})
    _save(root, "figs/table3_v2.json", {"table": "table3_v2", "data": {"caption": "Table draft."}, "sources": []})
    cap = cb.captions_block(cb._Inputs(root), root / OUT / "figs")
    assert list(cap) == [n for n, _, _ in cb.F_ENTRIES]
    assert cap["fig4v2"]["text"] == "Draft." and cap["fig4v2"]["reduced"]
    assert "drafted from a reduced run (never a result)" in cap["fig4v2"]["notes"]
    assert cap["table3_v2"]["text"] == "Table draft." and cap["table3_v2"]["n_chars"] == 12
    assert cap["sf_e3_v2"]["text"] is None and "missing" in cap["sf_e3_v2"]["notes"][0]


def _outputs_snapshot() -> dict:
    snap = {}
    for d in (REPO / "paper" / "figures", REPO / "paper" / "supplement", REPO / "paper" / "floats",
              SIM / "out" / "figs"):
        for p in sorted(d.rglob("*")) if d.is_dir() else []:
            if p.is_file():
                snap[str(p)] = p.stat().st_mtime_ns
    for name in (cb.OUT_MD, cb.OUT_JSON):
        p = SIM / "out" / name
        snap[str(p)] = p.stat().st_mtime_ns if p.exists() else None
    return snap


def test_figures_block(tmp_path, monkeypatch):
    """The figure reruns cover the eight MS5b figures (not Table III v2, a float), in MS5B_SCRIPTS' order: a script
    not yet written is an error row, one written redraws from its fixture extract with finalize() passing; nothing is
    written into paper/ or code/sim/out/figs/, and the temporary folder is removed."""
    import tempfile
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    before = _outputs_snapshot()
    fg = cb.figures_block(IN_ROOT, FIX)
    assert [r["figure"] for r in fg["rows"]] == list(rb.MS5B_SCRIPTS)
    for r, (name, script) in zip(fg["rows"], rb.MS5B_SCRIPTS.items()):
        if not (REPO / script).is_file():
            assert r["status"] == "error" and "missing" in r["error"], name
        elif (FIX / f"{name}.json").is_file():
            assert r["status"] == "ok", (name, r["error"])
    assert not list(tmp_path.glob("ms4_claims_figs_*"))
    with pytest.raises(ValueError):
        cb.figures_block(IN_ROOT, FIX, only=["sf_e9"])
    assert _outputs_snapshot() == before


