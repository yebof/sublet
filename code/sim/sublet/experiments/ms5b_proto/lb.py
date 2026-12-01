"""Per-group online lower bound in its form with the shortcut for uncapacitated replicas, and the fleet price W_fleet.

One of the forms of the bound that code/theory_checks/c3/check_g5p.py evaluates beside Lemma 7 (Supplement S-D.12),
computed from the instance data of run_proj.inst_dict.

Groups: per LLM j, the connected components of the bipartite graph of usable arcs (client c of j, site l) with
delta_cl finite and < q_j. Sites of different groups are disjoint, so a replica serves one group only.

LB_g(t): min over N >= 0 of N K_g + sum_{f <= t} c_f(min(N, n_f)) Delta_f / 60, with
  r_g = min over the group's sites and offered contracts of g_j a_lk (USD/h per replica),
  K_g = beta_g + r_g lambda_g / 60 (beta_g, lambda_g minimized over the group's sites; load charge and the rent of
        the loading minutes, which every replica pays before it serves),
  c_f(n) = n r_g + q_j (d_g(f) - n)^+ (capacitated: a replica serves at most one replica load), n_f the unconstrained
        minimizer; with kappa_infinite c_f(n) = q_j d_g(f) [n = 0] + r_g [n >= 1], N in {0, 1}.
  Each fast slot: OPT has n warm replicas usable by g (each paying >= r_g per hour while alive) and falls back on the
  rest; it bought >= max_f n(f) =: N replicas, each paying >= K_g. Routing and stranding >= 0 are dropped.
B_on(t) as in guard.SafeExpert (per LLM, min{F_j, C^min_j}).
W_fleet(t) = sum_g Cmin_g ceil(max_{f <= t} d_g(f)) (price of a fresh fleet sized to the observed peak; Cmin_g =
  min over the group's sites and contracts of beta_jl + g_j a_lk P_k / 60).
All series are per slow slot t, through the last fast slot of t (the demand of slot t is in the observation of t).
"""
from __future__ import annotations

import math

import numpy as np


def groups(d):
    cl, dl, q = d["client_llm"], d["delta"], d["q"]
    n, m = dl.shape
    ok = np.isfinite(dl) & (dl < q[cl][:, None])
    parent = list(range(n + m))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    out = []
    for j in range(len(q)):
        cs = np.flatnonzero(cl == j)
        par = {}
        for c in cs:
            par[('c', c)] = ('c', c)
        for c in cs:
            for l in np.flatnonzero(ok[c]):
                par.setdefault(('s', l), ('s', l))
        def f(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x
        for c in cs:
            for l in np.flatnonzero(ok[c]):
                a, b = f(('c', c)), f(('s', l))
                if a != b:
                    par[a] = b
        comp = {}
        for c in cs:
            comp.setdefault(f(('c', c)), {"clients": [], "sites": set()})["clients"].append(int(c))
        for c in cs:
            for l in np.flatnonzero(ok[c]):
                comp[f(('c', c))]["sites"].add(int(l))
        for v in comp.values():
            if v["sites"]:
                out.append({"llm": j, "clients": v["clients"], "sites": sorted(v["sites"])})
    return out


def group_params(d, gr):
    j = gr["llm"]
    g = int(d["g"][j])
    price, menu, beta, lam = d["price"], d["menu_mask"], d["beta"], d["lam_s"]
    P = d["prepaid_min"]
    r = math.inf
    cmin = math.inf
    for l in gr["sites"]:
        for k in np.flatnonzero(menu[l]):
            a = price[l, k]
            if np.isfinite(a):
                r = min(r, g * a)
                cmin = min(cmin, beta[j, l] + g * a * P[k] / 60.0)
    b = min(beta[j, l] for l in gr["sites"])
    lm = min(lam[j, l] for l in gr["sites"]) / 60.0
    return {"r": r, "K": b + r * lm / 60.0, "cmin": cmin, "q": float(d["q"][j]), "beta": b, "lam_min": lm}


def lb_series(d, kinf=None):
    """(T_slow,) LB(t), W_fleet(t), and per-group details."""
    phi, Df = int(d["phi"]), int(d["fast_min"])
    D = d["demand"]
    Tf = D.shape[1]
    Ts = Tf // phi
    kinf = bool(d["kinf"]) if kinf is None else kinf
    LB = np.zeros(Ts)
    W = np.zeros(Ts)
    info = []
    for gr in groups(d):
        p = group_params(d, gr)
        dg = D[gr["clients"]].sum(axis=0)
        r, q, K = p["r"], p["q"], p["K"]
        if not np.isfinite(r) or r >= q:
            lbg = np.cumsum(q * dg * Df / 60.0)
            info.append({**gr, **p, "Nmax": 0})
            LB += lbg[phi - 1::phi][:Ts]
            continue
        if kinf:
            nuc = (q * dg > r).astype(int)
            Ns = [0, 1]
        else:
            fl = np.floor(dg)
            nuc = (fl + ((dg - fl) * q > r)).astype(int)
            Ns = list(range(0, int(nuc.max()) + 1))
        best = None
        for N in Ns:
            n = np.minimum(nuc, N)
            if kinf:
                c = np.where(n >= 1, r, q * dg)
            else:
                c = n * r + q * np.maximum(dg - n, 0.0)
            cum = N * K + np.cumsum(c * Df / 60.0)
            best = cum if best is None else np.minimum(best, cum)
        LB += best[phi - 1::phi][:Ts]
        peak = np.maximum.accumulate(dg)
        wf = p["cmin"] * (np.ceil(peak - 1e-9) if not kinf else (peak > 0))
        W += wf[phi - 1::phi][:Ts]
        info.append({**{k: v for k, v in gr.items() if k != "sites"}, "n_sites": len(gr["sites"]), **p,
                     "Nmax": int(max(Ns))})
    return LB, W, info


def load(path):
    z = np.load(path, allow_pickle=False)
    return {k: z[k] for k in z.files}
