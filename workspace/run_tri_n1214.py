"""Task 1 of next_prompt3.md: does the triangle-strengthened SDP close the
certified gap on GENERAL instances at n = 12 and n = 14?

For each instance we compute
    f*       = min_x f(x)                              (brute force, 2^n)
    L_shor   = min tr((A - f* B) X) + alpha - f* beta  s.t. X >= 0, diag X = 1
    L_tri    = same + triangle inequalities
    d_min    = min_x den(x)
    gap_shor = |L_shor| / d_min,  gap_tri = |L_tri| / d_min   (Theorem A)
Families: random (n = 12, 14, seeds 11, 22), F4 diag-sign-only (seeds 1, 2),
F5 rank(A) = rank(B) = 2 (seeds 1, 2).

Numerical experiment only; no proof claim is made here.
"""
import json
import os
import sys
import time

import numpy as np
import cvxpy as cp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------
# SDP helpers
# --------------------------------------------------------------------------
def tri_constraints(X, n):
    """Triangle (metric) inequalities valid for X = x x^T, x in {-1,1}^n."""
    cons = []
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                xij, xjk, xik = X[i, j], X[j, k], X[i, k]
                cons += [
                    xij + xjk + xik >= -1,
                    xij - xjk - xik >= -1,
                    -xij + xjk - xik >= -1,
                    -xij - xjk + xik >= -1,
                ]
    return cons


def sdp_min(M, c, triangle=False, solver="CLARABEL", **kw):
    """min tr(M X) + c  s.t.  X >= 0, diag X = 1 (+ triangle inequalities)."""
    n = M.shape[0]
    X = cp.Variable((n, n), symmetric=True)
    cons = [X >> 0, cp.diag(X) == 1]
    if triangle:
        cons += tri_constraints(X, n)
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X) + c), cons)
    t0 = time.perf_counter()
    try:
        prob.solve(solver=solver, **kw)
    except Exception as e:  # noqa: BLE001
        return None, "fail:%r" % (e,), time.perf_counter() - t0
    t = time.perf_counter() - t0
    if X.value is None:
        return None, prob.status, t
    Xv = 0.5 * (X.value + X.value.T)
    return float(np.trace(M @ Xv) + c), prob.status, t


# --------------------------------------------------------------------------
# instance generators (same conventions as run_n12_rank.py)
# --------------------------------------------------------------------------
def gen_random(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n))
    A = (A + A.T) / 2.0
    B = rng.normal(size=(n, n)) / np.sqrt(n)
    B = (B + B.T) / 2.0
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta)


def gen_f4(n, seed):
    rng = np.random.default_rng(200 + seed)
    A = rng.normal(size=(n, n))
    A = (A + A.T) / 2.0
    np.fill_diagonal(A, -rng.uniform(0.5, 2.0, size=n))
    B = rng.normal(size=(n, n)) / np.sqrt(n)
    B = (B + B.T) / 2.0
    np.fill_diagonal(B, rng.uniform(0.5, 2.0, size=n))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=0.0, beta=beta)


def gen_f5(n, seed):
    rng = np.random.default_rng(300 + seed)
    U = rng.normal(size=(n, 2))
    V = rng.normal(size=(n, 2))
    A = U @ np.diag([1.0, -1.0]) @ U.T
    B = V @ V.T
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=0.0, beta=beta)


# --------------------------------------------------------------------------
def analyse(inst, tag):
    n = inst["n"]
    A, B = inst["A"], inst["B"]
    alpha, beta = inst["alpha"], inst["beta"]
    X = all_vertices(n)
    den = quad_vals(B, X) + beta
    num = quad_vals(A, X) + alpha
    fstar = float((num / den).min())
    d_min = float(den.min())
    M = A - fstar * B
    c = alpha - fstar * beta
    F_at = float(np.min(quad_vals(M, X) + c))

    Ls, st_s, t_s = sdp_min(M, c, triangle=False)
    Lt, st_t, t_t = sdp_min(M, c, triangle=True)

    rec = dict(tag=tag, n=n, f_star=fstar, d_min=d_min, F_at_fstar=F_at,
               L_shor=Ls, status_shor=st_s, t_shor=t_s,
               L_tri=Lt, status_tri=st_t, t_tri=t_t)
    if Ls is not None:
        rec["gap_shor"] = abs(Ls) / d_min
    if Lt is not None:
        rec["gap_tri"] = abs(Lt) / d_min
    if Ls is not None and Lt is not None:
        rec["ratio_gap"] = (rec["gap_tri"] / rec["gap_shor"]
                            if rec["gap_shor"] > 0 else None)
        rec["tri_closes"] = bool(rec["gap_tri"] <= 1e-6)
        rec["tri_valid"] = bool(Lt <= F_at + 1e-6)
        rec["time_ratio"] = (t_t / t_s if t_s > 0 else None)
    return rec


def main():
    rows = []
    for n in (12, 14):
        for seed in (11, 22):
            rec = analyse(gen_random(n, seed), "random")
            rec["seed"] = seed
            rows.append(rec)
            print("random n=%2d s=%2d f*=%+.6f gap_shor=%.3e gap_tri=%.3e "
                  "closes=%s t_shor=%.3fs t_tri=%.3fs"
                  % (n, seed, rec["f_star"], rec.get("gap_shor", float("nan")),
                     rec.get("gap_tri", float("nan")), rec.get("tri_closes"),
                     rec["t_shor"], rec["t_tri"]))
        for seed in (1, 2):
            rec = analyse(gen_f4(n, seed), "F4_diag_sign_only")
            rec["seed"] = seed
            rows.append(rec)
            print("F4     n=%2d s=%2d f*=%+.6f gap_shor=%.3e gap_tri=%.3e "
                  "closes=%s t_shor=%.3fs t_tri=%.3fs"
                  % (n, seed, rec["f_star"], rec.get("gap_shor", float("nan")),
                     rec.get("gap_tri", float("nan")), rec.get("tri_closes"),
                     rec["t_shor"], rec["t_tri"]))
        for seed in (1, 2):
            rec = analyse(gen_f5(n, seed), "F5_rank2_both")
            rec["seed"] = seed
            rows.append(rec)
            print("F5     n=%2d s=%2d f*=%+.6f gap_shor=%.3e gap_tri=%.3e "
                  "closes=%s t_shor=%.3fs t_tri=%.3fs"
                  % (n, seed, rec["f_star"], rec.get("gap_shor", float("nan")),
                     rec.get("gap_tri", float("nan")), rec.get("tri_closes"),
                     rec["t_shor"], rec["t_tri"]))

    ok = [r for r in rows if "gap_tri" in r and "gap_shor" in r]
    summary = dict(
        n_rows=len(rows),
        n_with_both=len(ok),
        n_tri_closes=sum(1 for r in ok if r["tri_closes"]),
        n_tri_valid=sum(1 for r in ok if r["tri_valid"]),
        max_gap_shor=max((r["gap_shor"] for r in ok), default=None),
        max_gap_tri=max((r["gap_tri"] for r in ok), default=None),
        mean_ratio_gap=(float(np.mean([r["ratio_gap"] for r in ok
                                       if r["ratio_gap"] is not None]))
                        if ok else None),
        mean_time_ratio=(float(np.mean([r["time_ratio"] for r in ok
                                        if r["time_ratio"] is not None]))
                         if ok else None),
    )
    print("\nSUMMARY:", json.dumps(summary, indent=1))

    path = os.path.join(HERE, "results_tri_n1214.json")
    with open(path, "w") as fh:
        json.dump(dict(rows=rows, summary=summary), fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
