"""Helpers for the per-group lower bound of lb.py on an instance of the simulator: the instance data (inst_dict), the
fleet price W_k(t) (wk_series) and the allowance series of a rule (allowance).

  RULE: hind<share> (B0 = share x BL0a, constant) | alg1 | mix:<eps>:<kw>:<kl>[:Wk] | lb:<k> | inf
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, HERE.rsplit("/sublet/", 1)[0])  # code/sim
import lb as L  # noqa: E402


def wk_series(view, d):
    """W_k(t) = sum over groups g of ceil(observed peak of g's demand through t) x the cheapest price over g's sites
    of one fresh replica on the baselines' contract k*(l) (beta~ + g a P / 60): b0_auto's unit per replica."""
    from sublet.baselines.common import k_star
    ks = k_star(view)
    phi = int(d["phi"])
    D = d["demand"]
    out = np.zeros(D.shape[1])
    for gr in L.groups(d):
        j = gr["llm"]
        best = np.inf
        for l in gr["sites"]:
            k = int(ks[l])
            if k < 0:
                continue
            best = min(best, float(view.beta_tilde_usd[j, l, k]) + view.llms[j].g * float(view.price[l, k])
                       * view.contracts[k].prepaid_min / 60.0)
        if not np.isfinite(best):
            continue
        peak = np.maximum.accumulate(D[gr["clients"]].sum(axis=0))
        out += best * np.ceil(peak - 1e-9)
    return out[phi - 1::phi]


def allowance(rule, inst, d, view=None):
    from sublet.experiments.e6 import bl0a_all
    if rule == "alg1":
        return None, {"B0": "auto", "kappa": 10.0}
    if rule == "inf":
        return None, {"B0": 1e12, "kappa": None}
    if rule.startswith("hind"):
        return None, {"B0": float(rule[4:]) * bl0a_all(inst), "kappa": None}
    LBv, W, _ = L.lb_series(d)
    phi, Df = int(d["phi"]), int(d["fast_min"])
    q = d["q"][d["client_llm"]]
    Qf = (q[:, None] * d["demand"]).sum(axis=0) * Df / 60.0
    F = np.cumsum(Qf)[phi - 1::phi]
    if rule.startswith("mix:"):
        parts = rule.split(":")[1:]
        e, kw, kl = (float(x) for x in parts[:3])
        if len(parts) > 3 and parts[3] == "Wk":
            W = wk_series(view, d)
        B = np.minimum(e * F + kw * W, kl * LBv)
    elif rule.startswith("lb:"):
        B = float(rule.split(":")[1]) * LBv
    else:
        raise SystemExit(rule)
    return B, {"B0": 1e12, "kappa": None}


def inst_dict(inst, view):
    from sublet.algos.guard import b0_auto, c_min
    return {"demand": np.asarray(inst.clients.demand, dtype=np.float64), "client_llm": np.asarray(view.client_llm),
            "delta": np.asarray(view.client_delta_usd_per_h, dtype=np.float64),
            "q": np.array([x.q_usd_per_h for x in view.llms]), "g": np.array([x.g for x in view.llms]),
            "price": np.asarray(view.price, dtype=np.float64), "beta": np.asarray(view.beta_usd, dtype=np.float64),
            "lam_s": np.asarray(view.lam_s, dtype=np.float64),
            "prepaid_min": np.array([c.prepaid_min for c in view.contracts]),
            "menu_mask": np.array([[k in s.menu for k in range(len(view.contracts))] for s in view.sites]),
            "kinf": bool(view.kappa_infinite), "fast_min": int(view.grid.fast_min), "phi": int(view.grid.phi)}

