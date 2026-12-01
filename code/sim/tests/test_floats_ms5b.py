"""Tests of the MS5b floats: Table III v2, written by figs/table3_v2.py; the hand-set Table II v2
(paper/floats/table2_policies_v2.tex) and Algorithm 1 v2 (paper/floats/alg1_guard_v2.tex); the hand-set supplementary
table paper/supplement/tables/ms5b_deviations.tex.

- Table III v2, from the input tree tests/fixtures_figs_ms5b/inputs/ (reduced-mode driver outputs, not results): the
  rows in order, each named by its style.POLICIES label of the MS5b registry (no legacy key, check_policies and
  check_legacy pass), the seven columns, every cell equal to an independent recomputation from the fixture summaries,
  analysis.json and run files (medians by numpy, p* from analysis.json's crossing table by the lower median), the
  dashes (no gap run for BL2, A6 and Sublet one-way; BL0a's RC and p*); the caption and its note with the scope, the
  allowance, the certificate count and the cases of Theorem~\\ref{thm:fullmodel} (naming the legacy guarded runs that
  the count includes), Corollary~\\ref{cor:ratio}(b) for the guarded rows around A9 only, the aborts, the primary
  baselines, H2b's count and BL0b's ratio in overflow accounting, every number from the inputs, and never "every
  baseline"; the extract's scope block covers every row, week, gap day and mode; the writer refuses reduced input for
  paper/floats/, writes into SUBLET_FIGS_PDF_DIR when it is set, and --from-extract rewrites the same float; build() on
  the input tree equals the fixture extract, opens only result files, and lists every run file it read with its
  sha256.
- Table II v2: a one-column float of the rows "Policy: rule" and "Guarantee"; every policy named in a main-text figure
  or table (FIGURE_POLICIES of the manuscript's figures, Table III v2's rows, A9 and the lagged BL5) is a row, by its
  registry label or, for a legacy key, its configuration's name; the information class is a mark on the name ($^N$:
  the a-priori bound N; $^P$: public reclaim information).
- Algorithm 1 v2: E is A9; the candidate ladder (A_E(t), the prefixes P1 with their sizes, P0, K0) in the order of
  ProjectedGuarded.candidates, an abort only if none passes; the allowance any nondecreasing online allowance, Sublet's
  min{W_k, LB'} written with the paper's macro \\Wk; FB defined; S = Comb(FB, PD); the lines of the frozen float's mode
  S and wind-down, line 12 with T0g in its bound form (up to a box that keeps math on one line and a group that sets a
  line ragged right).
- The main-text floats cite results by \\ref to the paper's labels and print no experiment ID, no design name of a
  result, no audit word, no all-caps status word and no contribution ID.
- ms5b_deviations.tex: exactly the items of the pre-registration's list (B1, B2, B3, B5, B12, B13, C2), each text equal
  to the pre-registration's §7 item after the markdown-to-LaTeX conversion is undone.
- Every float compiles with paper/layout_check/IEEEtran.cls and the label stub paper/generated/labels_stub.tex without
  an overfull box or an undefined reference (Table III v2 also at real-scale cell widths), and floats_heights.py
  measures the v2 floats next to BUDGETS_MS5B (skipped without pdflatex).
Every file is written under pytest's tmp_path; nothing is written into paper/ or code/sim/out/.
"""
from __future__ import annotations

import builtins
import copy
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from figs import style
from figs import table3_v2 as t3
from figs.common import json_number
from figs.inputs import Inputs

REPO = style.REPO
SIM = REPO / "code" / "sim"
FIX = Path(__file__).resolve().parent / "fixtures_figs_ms5b"
IN_ROOT = FIX / "inputs"
CONF = IN_ROOT / "code" / "sim" / "out" / "sublet_v2"
LAYOUT = REPO / "paper" / "layout_check"
FLOATS = REPO / "paper" / "floats"
DEVIATIONS = REPO / "paper" / "supplement" / "tables" / "ms5b_deviations.tex"
PREREG = REPO / "design" / "sublet_v2_prereg.md"
PDFLATEX = Path.home() / ".local" / "bin" / "pdflatex"
STALE = ("tests/fixtures_figs_ms5b/table3_v2.json is stale (the script's data changed): refresh it with "
         "`python tests/fixtures_figs_ms5b/refresh_extracts.py --only table3_v2` from code/sim")
# Table III v2's rows in order, by registry key
ROW_KEYS = ("sublet_v2", "sublet_1way", "bl1_gp", "bl1n", "bl5n", "bl1", "bl1_bo", "bl5_cur", "bl5_tau60", "bl2",
            "bl3_0", "bl4", "a6", "bl0a")
NO_GAP = ("Sublet-1way", "BL2", "A6")            # "--" for BL2, A6 and Sublet one-way
COLUMNS = ("usd", "saving_pct", "gap", "RC", "W0", "p_star")
MAIN_FIGURES = ("fig1", "fig2", "fig3", "fig4v2", "fig5", "fig6", "fig7")      # the manuscript's
# Table II v2's rows by registry key; a legacy key is named by its configuration
# the eight rows with a guarantee first, then the full-width rows: the policies
# without a guarantee (Two-timescale PD and PD heuristic merged) and the references with the offline benchmarks
TABLE2_ROWS = (("sublet_v2",), ("sublet_1way",), ("bl1_gp",), ("sublet", "bl1_guard", "a7_guard"),
               ("a2_frac", "a2_r1", "a2_theory"), ("a3",), ("rr_renew", "marking"), ("a1",),
               ("a9",), ("bl1n", "bl5n"), ("bl1", "bl1_bo"), ("bl5_cur", "bl5_lag", "bl5_tau60"),
               ("bl2", "bl3_0", "bl4"), ("a6", "a7"), ("prewarm", "bl6", None),
               ("bl0a", "bl0b", "opt", "opt_eager", "lb"))
TABLE2_GUARANTEED = 8  # the rows with a Guarantee cell; the others span both columns
LEGACY_NAMES = {"sublet": style.POLICIES["bl5_g1"].label, "bl1_guard": style.POLICIES["bl1_g1"].label,
                "bl5": style.POLICIES["bl5_lag"].label, "a7_guard": "PD heuristic + one-way guard"}
STATUS_WORD = re.compile(r"PROVEN|VERIFIED NUMERICALLY|CONJECTURE")
ALG_STAR = r"ALG$^\ast$"  # Table II v2's name of ALG* (registry label "ALG*", which the figures draw)
MACROS = REPO / "paper" / "macros.tex"  # the paper's definition of \Wk
DEVIATION_ITEMS = ("B1", "B2", "B3", "B5", "B12", "B13", "C2")
# the label stub that gives \ref its printed numbers on the test documents
LABELS = REPO / "paper" / "generated" / "labels_stub.tex"
# words that stay out of the main-text floats (the supplement's mapping table lists the audit words), and the
# contribution IDs C1-C7, which only Theorem 16's conditions C1-C3 may print (as "C1--C3" and "C1 of Theorem");
# checked in Tables I, II v2, III v2 and Algorithm 1 v2
MAIN_TEXT_FORBIDDEN = re.compile(r"audited|numerically checked|\\mathrm\{Proj\}_")
CONTRIB_ID = re.compile(r"\bC[1-7]\b(?:--C[1-7]\b)?(?:\s+of\s+Theorem)?")
MAIN_TEXT_FLOATS = ("table1_price_of_revocation.tex", "table2_policies_v2.tex", "table3_v2.tex", "alg1_guard_v2.tex")
# no design name of a result is printed in Table II v2 or Algorithm 1 v2
DESIGN_NAMES = re.compile(r"G3\(b\)|G[35]\$'\$|\bW\([abc]\)|Theorem W|C3-T1|C3-Cor3|O1-[A-D]|C2-T4|Remark R|"
                          r"Lemma P\.1|Proposition P\b|\(P\.1, P\)|T11")


def _body(tex: str) -> str:
    return "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%"))


def _rows(tex: str, start: str = r"\midrule", end: str = r"\bottomrule") -> list[list[str]]:
    body = _body(tex)
    part = body[body.index(start) + len(start):body.index(end)].replace(r"\addlinespace", "")
    return [[c.strip() for c in r.split("&")] for r in part.split(r"\\") if r.strip()]


def _ws(s: str) -> str:
    return " ".join(s.split())


def _fmt(v, d):
    if v is None:
        return "--"
    s = f"{v:.{d}f}"
    if float(s) == 0.0:
        s = s.lstrip("-")
    return "$-$" + s[1:] if s.startswith("-") else s


def _tree(rel: str):
    return json.loads((CONF / rel).read_text())


def _run_file(part: str, job: str) -> dict:
    name = re.sub(r"[^A-Za-z0-9_.-]+", "__", job) + ".json"
    return json.loads((CONF / part / "runs" / name).read_text())


@pytest.fixture
def written(tmp_path, monkeypatch):
    """The float and extract that the writer writes from the input tree, in tmp_path (--out)."""
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(IN_ROOT))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    t3.main(["--out", str(tmp_path / "floats")])
    tex = (tmp_path / "floats" / "table3_v2.tex").read_text(encoding="utf-8")
    ext = json.loads((tmp_path / "out" / "table3_v2.json").read_text(encoding="utf-8"))
    return tmp_path, tex, ext


# ---------------------------------------------------------------------------------------------------------------
# Table III v2
def test_rows_columns_and_registry(written):
    _, tex, ext = written
    assert tuple(k for _, k in t3.ROWS) == ROW_KEYS and t3.NAME == "table3_v2"
    assert r"\begin{table}[t]" in tex and r"\label{tab:e7}" in tex and r"\footnotesize" in tex
    assert r"\begin{tabular*}{\columnwidth}" in tex and r"\toprule" in tex and r"\cite" not in tex
    head, body = _rows(tex, r"\toprule", r"\midrule"), _rows(tex)
    assert len(head) == 2 and len(body) == len(ROW_KEYS) and all(len(r) == 7 for r in head + body)
    assert [r[0] for r in body] == [style.POLICIES[k].label for k in ROW_KEYS]
    header = " ".join(" ".join(r) for r in head)
    for word in ("Policy", "USD/week (k)", "overflow (total)", "Saving", r"(\%)", "ALG/", "LB", "RC", "$W_0$",
                 r"$p^\ast$"):
        assert word in header, word
    keys = set(ROW_KEYS)
    assert keys <= set(style.MS5B_KEYS) | {"bl1", "bl2", "bl4", "a6", "bl0a"}
    assert not keys & set(style.LEGACY_KEYS)
    style.check_policies(keys)
    style.check_legacy({"table3_v2": keys}, {})
    assert ext["data"]["order"] == [t for t, _ in t3.ROWS] and ext["data"]["columns"] == list(COLUMNS)
    assert "REDUCED INPUT" in tex                         # the fixture is a smoke run


def test_cells_equal_an_independent_recomputation(written):
    """Every printed cell recomputed from the fixture summaries, analysis.json and run files (numpy medians; p* from
    analysis.json's crossing table, a source other than the curves the script reads)."""
    _, tex, _ = written
    main, second, ana = _tree("main/summary.json"), _tree("second/summary.json"), _tree("analysis.json")
    body = {r[0]: r[1:] for r in _rows(tex)}
    weeks = sorted({r["cell"] for r in main["runs"] if r["kind"] == "week"})
    gap = [r for r in second["runs"] if r["kind"] == "gap"]
    gap_cells = sorted({r["cell"] for r in gap})
    p_weeks = sorted({r["cell"] for r in second["runs"] if r["kind"] == "week"})
    cross, curves = ana["reported"]["intensity_crossings"], ana["reported"]["intensity_curves"]
    top = max(p for c in curves.values() for w in c.values() for p, r in w["points"] if r is not None)
    for tag, key in t3.ROWS:
        cells = body[style.POLICIES[key].label]
        lr = {w: next(r for r in main["runs"] if r["tag"] == ("Sublet" if tag == "BL0a" else tag)
                      and r["mode"] == "L-tr" and r["cell"] == w and r["kind"] == "week") for w in weeks}
        files = {w: _run_file("main", lr[w]["job"]) for w in weeks}
        if tag == "BL0a":
            ovf = [lr[w]["bl0a_usd"] for w in weeks]
            tot = [files[w]["instances"]["base"]["references"]["bl0a_total_usd"] for w in weeks]
            want = [f"{_fmt(np.median(ovf) / 1e3, 1)} ({_fmt(np.median(tot) / 1e3, 1)})", _fmt(0.0, 1),
                    _fmt(np.median([next(r["bl0a_usd"] for r in gap if r["cell"] == c) / second["gap_lp"][c]
                                    for c in gap_cells]), 2), "--", _fmt(1.0, 3), "--"]
            assert cells == want, (tag, cells, want)
            continue
        r0 = [lr[w]["r0"] for w in weeks]
        ovf = [lr[w]["r0"] * lr[w]["bl0a_usd"] for w in weeks]
        tot = [next(r for r in files[w]["runs"] if r["mode"] == "L-tr")["accountings"]["total_usd"] for w in weeks]
        assert cells[0] == f"{_fmt(np.median(ovf) / 1e3, 1)} ({_fmt(np.median(tot) / 1e3, 1)})", tag
        assert cells[1] == _fmt(np.median([100 * (1 - x) for x in r0]), 1), tag
        if tag in NO_GAP:
            assert cells[2] == "--", tag
        else:
            assert cells[2] == _fmt(np.median([second["gap_ratio"][f"{tag}:{c}:0"] for c in gap_cells]), 2), tag
        assert cells[3] == _fmt(np.median([main["RC"][tag]["L-tr"][w]["0"] for w in weeks]), 3), tag
        assert cells[4] == _fmt(np.median([main["W0"]["0"][tag][w] for w in weeks]), 3), tag
        per = sorted((cross[tag][w] for w in p_weeks), key=lambda x: np.inf if x is None else x)
        low = per[(len(per) + 1) // 2 - 1]
        reach = min(max(p for p, r in curves[tag][w]["points"] if r is not None) for w in p_weeks)
        want_p = _fmt(low, 2) if low is not None else ("none" if reach >= top else f"$>${reach:g}")
        assert cells[5] == want_p, (tag, cells[5], want_p)


def test_caption_note_and_scope(written):
    _, tex, ext = written
    d = ext["data"]
    main, ana = _tree("main/summary.json"), _tree("analysis.json")
    m = re.search(r"\\caption\{(.*?)\}\n\\label\{tab:e7\}", _body(tex), re.S)
    assert m and m.group(1) == d["caption"]
    assert r"\parbox{\columnwidth}{\footnotesize\raggedright " + d["note"] + "}" in tex
    assert d["labels"]["caption"] == d["caption"] + " " + d["note"]
    full = d["labels"]["caption"]
    weeks = sorted({r["cell"] for r in main["runs"] if r["kind"] == "week"})
    gs, guarded = main["guard_summary"], main["guarded"]
    assert ("confirmation week" in d["caption"]) and "trace lender" in d["caption"] and "full menu" in d["caption"]
    assert r"$\mu/\tilde\beta=1$" in d["caption"] and "policy seed" not in d["caption"]
    assert all(w in d["caption"] for w in weeks)
    note = d["note"]
    # Section VI's name of the allowance, the cap by the paper's macro \Wk, no "kappa none"
    assert r"Guarded rows: per-group allowance $\min\{\Wk,\mathrm{LB}'\}$." in note
    assert "W_k" not in note and r"\kappa" not in note
    assert r"\providecommand{\Wk}{B_{\mathrm{peak}}}" in tex
    assert r"\newcommand{\Wk}{B_{\mathrm{peak}}}" in MACROS.read_text(encoding="utf-8")
    cases = {c: sum(1 for g in guarded if g["case"] == c) for c in ("W(a)", "W(b)", "W(c)")}
    n_modes = len({g["mode"] for g in guarded})
    # the certificate's cases W(a) and W(b) are the parts (a) and (b) of Theorem~\ref{thm:fullmodel}; W(c), a
    # conjecture after the theorem in the text, is "the conjectured case", printed only where it has runs (the theorem
    # has no part (c))
    # the modes by Section VII's lenders, every mode of the confirmation
    assert n_modes == len(t3.m5b.conf_modes())
    # "bound" (the certificate checks Theorem 16's parts; "envelope" is Theorem 12's)
    assert (f"Theorem~\\ref{{thm:fullmodel}}'s bound held in {gs['held']} of {gs['n_runs']} guarded runs (trace, "
            f"five stress and honoring lenders; " in note) and "lender modes" not in note
    assert "envelope" not in note
    with pytest.raises(t3.MissingKey):
        t3.modes_text(n_modes - 1)
    want = [f"{c[1:]} {n}" for c, n in cases.items() if c != "W(c)"] + (
        [f"the conjectured case {cases['W(c)']}"] if cases["W(c)"] else [])
    assert "cases " + ", ".join(want) + ")" in note                                          # (a) 382, (b) 66
    assert t3.cases_text({"W(a)": 1, "W(b)": 2, "W(c)": 0}) == "cases (a) 1, (b) 2"
    assert t3.cases_text({"W(a)": 1, "W(b)": 2, "W(c)": 3}) == "cases (a) 1, (b) 2, the conjectured case 3"
    # the count covers every guarded run of part main: the legacy row without a row here is named with its runs
    rows = {t for t, _ in t3.ROWS}
    legacy = sorted({g["tag"] for g in guarded} - rows)
    assert legacy == ["Sublet-MS4"]
    # the MS4 configuration's allowance "of the all-fallback bill", the main text's name of the configuration; no
    # "BL0a" and no "the supplement's" in the note
    lab = re.sub(r"\$([^$]*)\$", r"\\mbox{$\1$}", t3.note_label(style.POLICIES["sublet_ms4"].label, t3.FB_BILL))
    # the registry label writes the allowance in words itself, so note_label leaves it as it is (the versioned
    # float, rewritten from its extract, keeps "(\mbox{$B_0$}~=~10\% of the all-fallback bill)")
    assert lab == r"Lagged RetroRenting + one-way guard (\mbox{$B_0=10\%$} of the all-fallback bill)"
    assert f"; {sum(g['tag'] == 'Sublet-MS4' for g in guarded)} of {lab}; cases (a)" in note
    assert "the supplement's" not in note
    assert "BL0a" not in note and "BL0a" not in d["caption"]
    # Corollary~\ref{cor:ratio}(b) only for the guarded rows around A9 (Table II v2 gives BL1-GP none)
    g3 = [t for t, _ in t3.ROWS if any(g["tag"] == t for g in guarded) and main["meta"]["tags"][t]["a9_family"]]
    assert g3 == ["Sublet", "Sublet-1way"]
    # the bound holds on core instances only, not for these runs; its shortest form
    assert ("; Corollary~\\ref{cor:ratio}(b) holds for Sublet and Sublet, one-way, on core instances "
            "(Lemma~\\ref{lem:projection}(e));" in note) and "Greedy + guard, on core" not in note
    assert "rests on" not in note
    # no design name of a result and no experiment ID in the caption, nor an experiment-derived name such as the
    # menu base "e7r" (the ID test is case-insensitive)
    assert not re.search(r"Theorem W|G3\(b\)|G3\$'\$|\bW\([abc]\)|\bE\d+[a-z]?\b", d["labels"]["caption"], re.I)
    assert d["caption"].startswith("End-to-end cost per policy, ")              # the fixture has one week
    lender = {_run_file("main", r["job"])["lender_models"]["L-tr"]["schedule"] for r in main["runs"]
              if r["tag"] == "Sublet" and r["mode"] == "L-tr" and r["kind"] == "week"}
    assert lender == {"trace"} and d["caption_source"]["lender"] == "trace"
    one = [g for g in guarded if g["tag"] == "Sublet-1way"]
    assert f"Sublet, one-way aborted in {sum(g['aborted'] for g in one)} of {len(one)} runs" in note
    # its aborts under the trace lender, read from main.guarded (mode L-tr), with its cost there
    tr = sorted((g for g in one if g["mode"] == "L-tr" and g["aborted"]), key=lambda g: g["cell"])
    ta = d["caption_source"]["trace_aborts"]["Sublet-1way"]
    assert ta["weeks"] == [g["cell"] for g in tr]
    assert ta["t_a"] == [min(g["t_a"] for g in tr), max(g["t_a"] for g in tr)]
    r0 = [main["table"]["Sublet-1way"]["L-tr"][g["cell"]]["0"] for g in tr]
    assert ta["r0_aborted"] == [min(r0), max(r0)]
    assert f"(under the trace lender in {len(tr)} of {len(weeks)} week" in note
    for tag in ana["H2"]["set"]:                          # labels with their math boxed (no line break inside)
        key = dict(t3.ROWS).get(tag) or t3.CAPTION_ONLY[tag]
        assert re.sub(r"\$([^$]*)\$", r"\\mbox{$\1$}", style.POLICIES[key].label) in note, tag
    # Section VII-C's "the primary baselines", defined as the policies this note lists
    assert "RetroRenting-style, lagged (supplement)" in note and "Primary baselines (H1):" in note
    assert "H1's set" not in note
    assert "H2b" not in note                            # Section VII's "Pre-registered outcomes" reports H2b
    bl0b = [_run_file("main", r["job"])["instances"]["base"]["references"] for r in main["runs"]
            if r["tag"] == "Sublet" and r["mode"] == "L-tr" and r["kind"] == "week"]
    ratio = np.median([x["bl0b_overflow_usd"] / x["bl0a_usd"] for x in bl0b])
    # a normalized cost "times the all-fallback bill", not "times All-fallback"
    assert f"Provision for peak: {ratio:.1f} times the all-fallback bill in overflow accounting." in note
    assert "All-fallback" not in note and "of the all-fallback bill)" in note
    zero = [t for t in d["order"] if d["rows"][t]["cells"]["p_star"]["value"] == 0.0]
    assert d["caption_source"]["p_zero_rows"] == zero and zero          # the fixture has rows with p* = 0
    assert "(0.00: $r_0>1$ already without reclaims; none:" in note and "$p=0$: no reclaim" not in note
    # the gap's menu by its name, "reduced", not its base name e7r
    # Section VII's words for the gap reruns: 5-min routing, the LP bound, the ratio to the optimum
    assert "every baseline" not in full and "reduced menu" in note and "e7r" not in full
    assert ("(5-min routing, reduced menu) over the LP bound, an upper bound on the ratio to the offline optimum."
            in note) and "slow grid" not in note and "merged" not in note and "on the gap" not in note
    assert t3.grid_text("slow") == "5-min routing"
    scope = d["tables"]["table3_v2.tex"]["scope"]
    assert scope["tags"] == [t for t, _ in t3.ROWS] and scope["keys"] == list(ROW_KEYS)
    assert scope["cells"] == weeks and scope["seeds"] == [0]
    assert scope["modes"] == ["L-tr", "L-eg", "L-ss", "L-iid-0.05", "L-iid-0.2", "L-co", "L-hon"]
    assert scope["gap_cells"] == sorted({r["cell"] for r in _tree("second/summary.json")["runs"] if r["kind"] == "gap"})
    assert d["meta"]["reduced"] is True and d["meta"]["git_revision"] == main["meta"]["git_revision"]


def test_caption_h2b_counts_on_real_shaped_input():
    """caption_parts on caption numbers of the confirmation's shape: no H2b sentence even with H2b failing, the
    lagged BL5 pointed to the supplement, H1's set in the rows' order, three-point-grid readings."""
    cap = copy.deepcopy(json.loads((FIX / "table3_v2.json").read_text())["data"]["caption_source"])
    cap.update(weeks=[str(w) for w in range(301, 317)], n_weeks=16)
    cap["h2b"].update({"n_weeks": 16, "below_1": 16, "pass": False})
    cap["h2b"]["not_below_weeks"] = {"BL5-tau60": ["302", "307", "309"], "BL1-GP": [], "BL1N": [], "BL5N": []}
    cap["h2b"]["equal_weeks"] = {p: [] for p in cap["h2b"]["set"]}
    title, note = t3.caption_parts(cap)
    assert title.startswith("End-to-end cost per policy, medians of 16 confirmation weeks (301--316;")
    assert "H2b" not in note and "3 of 16 weeks" not in note
    head = "Primary baselines (H1):"                                                                      # G3
    order = note[note.index(head):note.index(".", note.index(head) + 30)]
    assert order.index("Greedy renting") < order.index("RetroRenting-style;") < order.index("CoCaR-style")
    assert order.endswith("RetroRenting-style, lagged (supplement)")


def test_trace_abort_text_on_real_shaped_input():
    """The note's account of a guarded row that aborts under the trace lender: weeks, cost ("the
    all-fallback bill" where r0 prints 1.000, no slots), and the rest at Sublet's cost or within a distance of it; no
    text for a row without such aborts; no '0.00' reading without a row whose p* is 0."""
    cap = copy.deepcopy(json.loads((FIX / "table3_v2.json").read_text())["data"]["caption_source"])
    cap.update(weeks=[str(w) for w in range(301, 317)], n_weeks=16, p_zero_rows=[])
    cap["aborts"] = {"Sublet": [0, 112], "Sublet-1way": [42, 112], "BL1-GP": [0, 112]}
    cap["trace_aborts"] = {"Sublet-1way": {
        "weeks": ["301", "306", "309", "311", "313", "316"], "n_weeks": 16, "t_a": [0, 22],
        "r0_aborted": [0.9999952, 1.0], "other_weeks": ["302", "303", "304", "305", "307", "308", "310", "312",
                                                         "314", "315"], "other_max_abs_diff_to_Sublet": 0.0}}
    _, note = t3.caption_parts(cap)
    assert ("Sublet, one-way aborted in 42 of 112 runs (under the trace lender in 6 of 16 weeks, at the all-fallback "
            "bill; in the rest at Sublet's cost); Sublet and Greedy + guard in none.") in note
    assert "slots" not in note and "mix" not in note
    assert "0.00:" not in note and "($p=0$" not in note
    cap["trace_aborts"]["Sublet-1way"].update(t_a=[5, 5], r0_aborted=[0.98, 1.0], other_max_abs_diff_to_Sublet=2e-4)
    _, note = t3.caption_parts(cap)
    assert ("6 of 16 weeks, at 0.980--1.000 times the all-fallback bill; in the rest within 0.0002 of Sublet's "
            "cost") in note
    cap["trace_aborts"] = {}
    _, note = t3.caption_parts(cap)
    assert "Sublet, one-way aborted in 42 of 112 runs; Sublet and Greedy + guard in none." in note


def test_writer_refuses_reduced_input_in_paper_and_honors_the_pdf_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(IN_ROOT))
    monkeypatch.setenv(style.ENV_OUT_DIR, str(tmp_path / "out"))
    monkeypatch.delenv(style.ENV_PDF_DIR, raising=False)
    monkeypatch.setattr(t3, "FLOATS_DIR", tmp_path / "paper_floats")
    with pytest.raises(SystemExit, match="reduced"):
        t3.main([])
    assert not (tmp_path / "paper_floats").exists()
    with pytest.raises(SystemExit, match="reduced"):
        t3.main(["--from-extract", str(FIX / "table3_v2.json")])
    monkeypatch.setenv(style.ENV_PDF_DIR, str(tmp_path / "pdf"))         # a scratch build or a test
    rep = t3.main(["--from-extract", str(FIX / "table3_v2.json")])
    assert Path(rep["tex"]) == tmp_path / "pdf" / "table3_v2.tex" and not (tmp_path / "paper_floats").exists()


def test_from_extract_rewrites_the_same_float(written):
    tmp, tex, ext = written
    rep = t3.main(["--from-extract", str(tmp / "out" / "table3_v2.json"), "--out", str(tmp / "again")])
    assert (tmp / "again" / "table3_v2.tex").read_text(encoding="utf-8") == tex
    assert json.loads((tmp / "out" / "table3_v2.json").read_text()) == ext
    assert rep["data"]["caption"] == ext["data"]["caption"]


def test_build_on_the_input_tree_matches_the_fixture(monkeypatch):
    """build() opens only result files of the input root (patched open), equals the fixture extract's data, and lists
    every run file it read with the file's sha256."""
    monkeypatch.setenv("SUBLET_FIGS_IN_ROOT", str(IN_ROOT))
    opened = []
    real_open, real_io_open = builtins.open, io.open

    def spy(file, *a, **k):
        if isinstance(file, (str, os.PathLike)):
            opened.append(Path(os.path.abspath(os.fspath(file))))
        return real_open(file, *a, **k)

    def spy_io(file, *a, **k):
        if isinstance(file, (str, os.PathLike)):
            opened.append(Path(os.path.abspath(os.fspath(file))))
        return real_io_open(file, *a, **k)

    monkeypatch.setattr(builtins, "open", spy)
    monkeypatch.setattr(io, "open", spy_io)
    inp = Inputs()
    data = t3.build(inp)
    monkeypatch.undo()
    for p in opened:
        if REPO in p.parents:
            assert IN_ROOT in p.parents, f"opened {p}"
            style.check_source(p.relative_to(IN_ROOT).as_posix())
    data = json.loads(json.dumps(data, allow_nan=False, default=json_number))
    sources = data.pop("sources")
    fixture = json.loads((FIX / "table3_v2.json").read_text())
    assert data == fixture["data"], STALE
    assert fixture["sources"] == sources == inp.sources
    runs = {s for s in sources if "/runs/" in s}
    assert runs and runs == set(data["runs_sha256"])
    for rel, sha in data["runs_sha256"].items():
        assert hashlib.sha256((IN_ROOT / rel).read_bytes()).hexdigest() == sha, rel


def test_formats_and_helpers():
    assert t3.tex_value(None, 2) == "--" and t3.tex_value(-5.376, 1) == "$-$5.4" and t3.tex_value(-0.0004, 3) == "0.000"
    assert t3.lower_median([0.8, None, 1.0, None]) == 1.0 and t3.lower_median([None, None, 0.0, 0.0]) == 0.0
    assert t3.lower_median([0.34, 0.8, 0.8, 0.5]) == 0.5 and t3.lower_median([None, 0.5, None, None]) is None
    assert t3.weeks_text(["302", "301", "303"]) == "weeks 301--303" and t3.weeks_text(["101"]) == "week 101"
    assert t3.horizon_text(1440) == "day" and t3.horizon_text(120) == "120 min"


# ---------------------------------------------------------------------------------------------------------------
# Table II v2
def _has_words(tex: str, phrase: str) -> bool:
    """`phrase` occurs in `tex` up to whitespace, line breaks and ties (~)."""
    return re.search(r"(?:\s|~)+".join(re.escape(w) for w in phrase.split()), tex) is not None


def _name(key) -> str:
    if key is None:
        return "Revocable-only"
    if key == "a1":                         # Table II v2 sets ALG* as ALG$^\ast$
        return ALG_STAR
    return LEGACY_NAMES.get(key) or style.POLICIES[key].label


def _t2_text(cell: str) -> str:
    """A cell's text; a full-width row's without its \\multicolumn{2}{<spec>} wrapper."""
    m = re.match(r"^\\multicolumn\{2\}\{(?:[^{}]|\{[^{}]*\})*\}\s*\{(.*)\}$", cell.strip(), re.S)
    return m.group(1) if m else cell


def _t2_key(cell: str) -> str:
    """A row's first name, without its italic label, its rule and the marks $^N$ and $^P$."""
    text = re.sub(r"^\\textit\{[^}]*\}\s*", "", _t2_text(cell).strip())
    return _ws(re.split(r"[;:]", text)[0].replace("$^N$", "").replace("$^P$", ""))


def test_table2_v2_rows_cover_every_policy_of_the_main_text():
    """Every policy that a main-text figure or table draws or names is a row of Table II v2, a one-column float: the
    rows "Policy: rule" with a Guarantee cell, then the full-width rows; the information class is a mark on the name,
    and the note defines only the marks."""
    t = _body((FLOATS / "table2_policies_v2.tex").read_text(encoding="utf-8"))
    assert r"\begin{table}[t]" in t and r"\begin{table*}" not in t and r"\label{tab:policies}" in t
    rows = _rows(t)
    assert len(rows) == len(TABLE2_ROWS)
    assert [len(r) for r in rows] == [2] * TABLE2_GUARANTEED + [1] * (len(rows) - TABLE2_GUARANTEED)
    for row, keys in zip(rows, TABLE2_ROWS):
        assert all(_has_words(row[0], _name(k)) for k in keys), (keys, row[0])
    names = " ".join(r[0] for r in rows)
    need = {k for f in MAIN_FIGURES for k in style.FIGURE_POLICIES[f]} | set(ROW_KEYS) | {"a9", "bl5_lag"}
    missing = [k for k in sorted(need) if not _has_words(names, _name(k))]
    assert not missing, missing
    assert "fig4" not in MAIN_FIGURES                                     # the frozen MS4 Fig. 4 is not in it
    by = {_t2_key(r[0]): r for r in rows}
    # the class I1+N is the mark $^N$ on each name it applies to (the guarded rows and A2 with the
    # theory r-bar), I2 the mark $^P$ (Marking); the note defines both, and private reclaim information otherwise
    marked = [_ws(n) for r in rows for n in re.findall(r"([^;:]+?)\$\^N\$", _t2_text(r[0]))]
    assert marked == ["Sublet", "Sublet, one-way", "Greedy + guard", "Lagged RetroRenting + one-way guard",
                      "Greedy + one-way guard", "PD heuristic + one-way guard", r"A2, theory~$\bar{r}$"]
    assert [_ws(n) for r in rows for n in re.findall(r"([^;:]+?)\$\^P\$", _t2_text(r[0]))] == ["Marking"]
    note = _ws(t[t.index(r"\parbox"):t.index(r"\end{table}")])
    assert "Unmarked: private information; $^P$public; $^N$with the a-priori bound $N$." in note and len(note) < 120
    # Corollary~\ref{cor:ratio}: not for Greedy + guard
    assert "may abort" in _ws(by["Sublet, one-way"][1]) and r"\ref{cor:ratio}" not in by["Greedy + guard"][1]
    # the guarded rows at Sublet's allowance name it in their rule ("as Sublet"), the one-way guards of the
    # frozen figures Algorithm 1's original allowance, "the per-LLM allowance"; no allowance mark, dagger or note mark
    # is left
    assert "as Sublet" in by["Sublet, one-way"][0] and "as Sublet" in by["Greedy + guard"][0]
    assert "at the per-LLM allowance" in _ws(by["Lagged RetroRenting + one-way guard"][0])
    assert "original allowance" not in _ws(t)
    assert not re.search(r"\$\^(?:\\S|\\P|\\dagger)\$", t)


@pytest.mark.parametrize("name", MAIN_TEXT_FLOATS)
def test_main_text_floats_print_no_audit_word_and_no_contribution_id(name):
    """The main-text floats print neither "audited" nor "numerically checked" (the supplement's mapping table lists
    them), no Proj with a subscript (theta is critical-ratio renting's theta_c), no all-caps status word, and no
    contribution ID C1-C7: only Theorem 16's conditions, as "C1--C3" or "C1 of Theorem~\\ref{thm:fullmodel}". Table III
    v2 is written by its script; its versioned float is checked here, the writer's own note in
    test_caption_note_and_scope. ALG*'s rule is read from its "Policy: rule" cell of Table II v2."""
    t = _body((FLOATS / name).read_text(encoding="utf-8"))
    assert not MAIN_TEXT_FORBIDDEN.search(t), MAIN_TEXT_FORBIDDEN.findall(t)
    assert not STATUS_WORD.search(t), STATUS_WORD.findall(t)                     # no all-caps status word
    ids = [m.group(0) for m in CONTRIB_ID.finditer(t)]
    assert all(i in ("C1--C3", "C1 of Theorem") for i in ids), ids
    if name == "table2_policies_v2.tex":
        rule = {_t2_key(r[0]): _ws(_t2_text(r[0]).split(":", 1)[1]) for r in _rows(t)}[ALG_STAR]
        assert rule == "single-site notice rule"
        assert "numerically verified" in t                                     # A3's status kept, in plain words

# ---------------------------------------------------------------------------------------------------------------
# Algorithm 1 v2
def test_algorithm1_v2_ladder_and_allowance():
    t = _body((FLOATS / "alg1_guard_v2.tex").read_text(encoding="utf-8"))
    assert r"\begin{figure}[t]" in t and r"\textbf{Algorithm 1}" in t and r"\footnotesize" in t
    assert not re.search(r"\\(usepackage|begin)\{(algorithm|algorithmic|algorithm2e|algpseudocode)", t)
    lines = re.findall(r"\\algl\{(\d+)\}", t)
    assert lines == [str(i) for i in range(1, len(lines) + 1)] and 12 <= len(lines) <= 18
    # the cap W_k by the paper's macro \Wk, which the float provides as paper/macros.tex defines it
    assert r"\providecommand{\Wk}{B_{\mathrm{peak}}}" in t and "W_k" not in t
    assert r"\newcommand{\Wk}{B_{\mathrm{peak}}}" in MACROS.read_text(encoding="utf-8")
    for s in ("Sublet: $E$ is critical-ratio renting", r"Sublet's allowance $B(t)=\min\{\Wk(t),\mathrm{LB}'(t)\}$",
              r"any nondecreasing online allowance $B(t)$", "FB: all-fallback",
              # the doubling combination Comb of FB and PD, defined in the note
              r"S=\mathrm{Comb}_{\gamma'}(\mathrm{FB},\mathrm{PD})", "PD: the rounded primal-dual expert",
              r"$\mathrm{Comb}_{\gamma'}$: their doubling combination",
              r"\textbf{for} $Y$ in $A_E(t)$, P1, P0, K0 \textbf{do} \hfill(candidate ladder)",
              r"\hat a_Y\leftarrow\mathrm{ALG}(t-1)+p_Y+\mathrm{rent}_Y+G_Y+\Sigma_Y", "(test T0g)",
              r"\textbf{if} $\hat a_Y+R_Y\le\gamma C_S(t)+B(t)$ \textbf{then} execute $Y$; \textbf{next} $t$",
              r"$t_a\leftarrow t$; discard $A_E(t)$; mode $\leftarrow$ S \hfill(no candidate passed: abort)",
              r"$n'=n_b-1$, $\lfloor n_b/2\rfloor$,", r"$\lfloor n_b/4\rfloor$, 1 in turn", "$0<n'<n_b$",
              "P0: $A_E(t)$ without purchases", "K0: release every held lease", "adaptive wind-down",
              r"$\beta(K)=G+\Sigma+\mathrm{rent}-Q+R$", r"(Lemma~\ref{lem:onlinelb})",
              # line 12's "bound form", defined in the note
              r"T0g's bound form: C1 of Theorem~\ref{thm:fullmodel} holds, no counted purchase or load was refused "
              r"other than as unavailable, and no counted lease ended early."):
        assert _ws(s) in _ws(t), s
    assert not DESIGN_NAMES.search(t), DESIGN_NAMES.findall(t)
    # the ladder's order and P1's sizes are those of ProjectedGuarded.candidates
    code = (SIM / "sublet" / "algos" / "guard.py").read_text(encoding="utf-8")
    cand = code[code.index("    def candidates("):code.index("    def _evaluate(")]
    assert cand.index('("E", acts') < cand.index('("P1"') < cand.index('("P0"') < cand.index('("K0"')
    assert "{nb - 1, nb // 2, nb // 4, 1} - {0, nb}" in cand
    order = [t.index(x) for x in ("$A_E(t)$, P1, P0, K0", "(no candidate passed: abort)",
                                  r"$t>t_a$ \textbf{then}")]
    assert order == sorted(order)
    frozen = _body((FLOATS / "alg1_guard.tex").read_text(encoding="utf-8"))
    line = r"\\algl\{%d\}\{(\d)\}\{(.*?)\}\s*\n(?=\\algl|\\vspace)"
    def unbox(x):          # a box that keeps math on one line, a line set ragged right in a group of its own
        x = re.sub(r"\\mbox\{(\$[^$]*\$)\}", r"\1", _ws(x))
        return re.sub(r"^\{\\raggedright (.*)\\par\}$", r"\1", x)
    for i in range(9, 15):                                                 # mode S and the wind-down, unchanged
        old, new = re.search(line % i, frozen, re.S), re.search(line % (i + 1), t, re.S)
        assert old and new and old.group(1) == new.group(1), i
        # line 12's adaptive wind-down condition adds T0g's bound form to the frozen line
        want = unbox(old.group(2))
        if i == 11:
            want = want.replace("if $S$ follows FB", "if T0g is in its bound form and $S$ follows FB")
            assert want != unbox(old.group(2))
        assert unbox(new.group(2)) == want, i
    # the condition is Guarded._wind_down's: every held lease is released when T0gBound is in its robust form
    wd = code[code.index("    def _wind_down("):code.index("    def _commit_wind_down(")]
    assert wd.index("if tb.robust:") < wd.index('why = "robust"') < wd.index('sx.followed != "FB"')


# ---------------------------------------------------------------------------------------------------------------
# ms5b_deviations.tex
def _prereg_items() -> dict:
    text = PREREG.read_text(encoding="utf-8")
    sec = text[text.index("## 7. Deviations and clarifications"):text.index("## 8. The gates")]
    out, block = {}, None
    for line in sec.splitlines():
        m = re.match(r"^\*([A-E])\. ", line)
        if m:
            block = m.group(1)
            continue
        m = re.match(r"^(\d+)\. (.*)$", line)
        if m and block:
            out[f"{block}{m.group(1)}"] = m.group(2)
    listed = re.search(r"reported in the paper with their reasons: (.*?)\. The other items", sec, re.S).group(1)
    return out, re.findall(r"\b([A-E]\d+)\b", listed)


def _dev_plain(s: str) -> str:
    def code(m):
        return m.group(1).replace(r"\_", "_").replace(r"\{", "{").replace(r"\}", "}")
    s = re.sub(r"\\devcode\{((?:[^{}]|\\[{}])*)\}", code, s)
    s = re.sub(r"\\emph\{([^{}]*)\}", r"\1", s)
    s = s.replace(r"\S{}", "§").replace(r"\_", "_").replace(r"\#", "#").replace(r"\%", "%").replace(r"\&", "&")
    s = s.replace("``", '"').replace("''", '"').replace("`", "'").replace("--", "–").replace("$'$", "'")
    return _ws(s)


# the table states each registered item in the paper's
# names, without the copy's process records; the verbatim items stay in the pre-registration, which this test
# still reads. The rule checked: the seven registered items, in the registration's order, one row each, no design ID.
DEVIATION_ROWS = ("H3's abort clause", "Refuting the no-abort proposition", "Runs that H3's endpoint selects",
                  "Allowance of the guarded comparison rows", "RetroRenting + notice layer as built",
                  "Empty demand in critical-ratio renting", "Hypotheses of the no-abort proposition")
DESIGN_IDS = re.compile(r"\b(?:A8P?|A9(?:\.\d)?|BL\d[A-Za-z0-9-]*|Sublet-1way|Sublet-MS4|C3 §9|P\d|U\d\d)\b")


def test_deviations_table_equals_the_preregistration():
    items, listed = _prereg_items()
    assert tuple(listed) == DEVIATION_ITEMS                          # the registration still lists the seven items
    assert all(items[i].strip() for i in DEVIATION_ITEMS)
    rows = _rows(DEVIATIONS.read_text(encoding="utf-8"))
    assert [r[0] for r in rows] == list(DEVIATION_ROWS)
    assert len(DEVIATION_ROWS) == len(DEVIATION_ITEMS)
    for r in rows:
        text = _dev_plain("&".join(r[1:]))
        assert len(text.split()) >= 20, r[0]                         # each row states its item and its reason
        assert not DESIGN_IDS.search(text), (r[0], DESIGN_IDS.search(text).group(0))
    tex = _body(DEVIATIONS.read_text(encoding="utf-8"))
    assert r"\begin{table*}[t]" in tex and r"\label{tab:ms5b-deviations}" in tex


# ---------------------------------------------------------------------------------------------------------------
# Compilation and heights
def _compile(tmp_path: Path, folder: Path, name: str) -> str:
    # with the label stub, so that the floats' \ref print their numbers
    doc = ("\\documentclass[journal]{IEEEtran}\\usepackage{booktabs}\\usepackage{array}\n\\input{labels_stub.tex}\n"
           f"\\begin{{document}}\n\\input{{{name}.tex}}\nText.\n\\end{{document}}\n")
    (tmp_path / "doc.tex").write_text(doc)
    env = dict(os.environ, TEXINPUTS=f"{LAYOUT}:{folder}:{LABELS.parent}:")
    r = subprocess.run([str(PDFLATEX), "-interaction=nonstopmode", "-halt-on-error", "doc.tex"], cwd=tmp_path,
                       capture_output=True, text=True, env=env, timeout=300)
    log = (tmp_path / "doc.log").read_text(errors="replace")
    assert r.returncode == 0 and (tmp_path / "doc.pdf").is_file(), log[-2000:]
    return log


def _clean(log: str) -> None:
    assert "Overfull" not in log, [l for l in log.splitlines() if "Overfull" in l]
    assert "LaTeX Error" not in log and "Float too large" not in log and "not loadable" not in log
    assert "LaTeX Warning: Reference" not in log, [l for l in log.splitlines() if "Reference" in l]


@pytest.mark.skipif(not PDFLATEX.is_file(), reason=f"{PDFLATEX} is not installed")
@pytest.mark.parametrize("path", [FLOATS / "table2_policies_v2.tex", FLOATS / "alg1_guard_v2.tex", DEVIATIONS],
                         ids=lambda p: p.stem)
def test_hand_set_floats_compile(tmp_path, path):
    _clean(_compile(tmp_path, path.parent, path.stem))


@pytest.mark.skipif(not PDFLATEX.is_file(), reason=f"{PDFLATEX} is not installed")
def test_table3_v2_compiles_also_at_real_scale(written):
    """The float from the fixture, and from its extract with every cell at a real-scale width (USD in hundreds of
    thousands, a negative saving, a negative RC, W0 above 1, p*'s widest reading), without an overfull box."""
    tmp, _, ext = written
    (tmp / "c1").mkdir()
    _clean(_compile(tmp / "c1", tmp / "floats", "table3_v2"))
    big = copy.deepcopy(ext)
    for r in big["data"]["rows"].values():
        for col, text in zip(COLUMNS, ("135.0 (402.1)", "$-$71.7", "2.19", "$-$0.012", "1.565", "$>$0.2")):
            r["cells"][col]["text"] = text
    (tmp / "big.json").write_text(json.dumps(big))
    t3.main(["--from-extract", str(tmp / "big.json"), "--out", str(tmp / "bigfloats")])
    (tmp / "c2").mkdir()
    _clean(_compile(tmp / "c2", tmp / "bigfloats", "table3_v2"))


@pytest.mark.skipif(not PDFLATEX.is_file(), reason=f"{PDFLATEX} is not installed")
def test_v2_floats_are_measured(written):
    """floats_heights.measure with BUDGETS_MS5B on Table III v2 (from the fixture) and the two hand-set v2 floats, each
    next to its budget (informative)."""
    tmp, _, _ = written
    for name in ("table2_policies_v2", "alg1_guard_v2"):
        shutil.copy(FLOATS / f"{name}.tex", tmp / "floats" / f"{name}.tex")
    sys.path.insert(0, str(LAYOUT / "pageplan"))
    try:
        import floats_heights as fh
    finally:
        sys.path.remove(str(LAYOUT / "pageplan"))
    (tmp / "heights").mkdir()
    rep = fh.measure(fh.BUDGETS_MS5B, workdir=tmp / "heights", floats_dir=tmp / "floats")
    assert list(rep["floats"]) == list(fh.BUDGETS_MS5B)
    for name, v in rep["floats"].items():
        assert 0 < v["measured_pages"] < 1 and v["budget_pages"] == fh.BUDGETS_MS5B[name], name
        assert v["within_budget"] == (v["measured_pages"] <= v["budget_pages"] + 1e-9)
    assert rep["labels"]["file"] == "paper/generated/labels_stub.tex"           # measured with the label stub
