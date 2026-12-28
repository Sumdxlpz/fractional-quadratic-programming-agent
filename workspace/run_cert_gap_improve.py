"""Time-boxed attempt to improve the certified gap by strengthening the SDP lower bound.

Baseline (Theorem A):  L_shor(lam) = min{ tr((A - lam B) X) + alpha - lam beta :
                                          X >= 0, diag(X) = 1 }  <=  F(lam).
Certified gap at lam = f*:  |L(f*)| / d_min   (Theorem A, case L(f*) < 0).

Strengthening: add the triangle (metric) inequalities, valid for X = x x^T with
x in {-1,1}^n.  For every triple i < j < k, the four quantities
    X_ij + X_jk + X_ik,  X_ij - X_jk - X_ik,
   -X_ij + X_jk - X_ik, -X_ij - X_jk + X_ik
take values in {3, -1}, hence are >= -1.

We compare L_shor(f*) and L_tri(f*) on a few instances and report the certified
gaps.  This is a numerical experiment only; no claim of a proof is made.
"""
import json
import time

import numpy as np
import cvxpy as cp

import fqp_core as core


def sdp_bound(M, c, triangle=False):
    """Return (bound, status, t_solve) for min tr(MX)+c over the (strengthened) SDP."""
    n = M.shape[0]
    Xv = cp.Variable((n, n), symmetric=True)
    cons = [Xv >> 0, cp.diag(Xv) == 1]
    if triangle:
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    xij, xjk, xik = Xv[i, j], Xv[j, k], Xv[i, k]
                    cons += [
                        xij + xjk + xik >= -1,
                        xij - xjk - xik >= -1,
                        -xij + xjk - xik >= -1,
                        -xij - xjk + xik >= -1,
                    ]
    prob = cp.Problem(cp.Minimize(cp.trace(M @ Xv) + c), cons)
    t0 = time.perf_counter()
    status = None
    try:
        prob.solve(solver=cp.CLARABEL)
        status = prob.status
    except Exception as e:
        status = "CLARABEL failed: %r" % (e,)
        try:
            prob.solve(solver=cp.SCS)
            status = prob.status
        except Exception as e2:
            status = "SCS failed: %r" % (e2,)
    t_solve = time.perf_counter() - t0
    if Xv.value is None:
        return None, status, t_solve
    Xval = 0.5 * (Xv.value + Xv.value.T)
    return float(np.trace(M @ Xval) + c), status, t_solve


def gen_f1(n, seed):
    rng = np.random.default_rng(seed)
    a = rng.uniform(0.5, 3.0, size=n)
    A = np.outer(a, a)
    B = np.outer(a, a)
    return dict(n=n, A=A, B=B, alpha=0.0, beta=1.0, kind="F1_rank1_psd", seed=seed)


def gen_f4(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n))
    A = (A + A.T) / 2.0
    np.fill_diagonal(A, -rng.uniform(0.5, 2.0, size=n))
    B = rng.normal(size=(n, n))
    B = (B + B.T) / 2.0
    np.fill_diagonal(B, rng.uniform(0.5, 2.0, size=n))
    X = core.all_vertices(n)
    beta = float(max(1.0, -core.quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=0.0, beta=beta, kind="F4_diag_sign_only", seed=seed)


def gen_f5(n, seed):
    rng = np.random.default_rng(seed)
    a1 = rng.normal(size=n)
    a2 = rng.normal(size=n)
    b1 = rng.normal(size=n)
    b2 = rng.normal(size=n)
    A = np.outer(a1, a1) - np.outer(a2, a2)
    B = np.outer(b1, b1) + np.outer(b2, b2)
    X = core.all_vertices(n)
    beta = float(max(1.0, -core.quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=0.0, beta=beta, kind="F5_rank2_both", seed=seed)


def gen_varying(n, seed):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n))
    A = (A + A.T) / 2.0
    B = rng.normal(size=(n, n))
    B = (B + B.T) / 2.0
    alpha = float(rng.uniform(-2.0, 2.0))
    X = core.all_vertices(n)
    beta = float(max(1.0, -core.quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind="varying_den", seed=seed)


def analyse(inst):
    n = inst["n"]
    A = np.asarray(inst["A"], dtype=float)
    B = np.asarray(inst["B"], dtype=float)
    alpha = float(inst["alpha"])
    beta = float(inst["beta"])
    X = core.all_vertices(n)
    den = core.quad_vals(B, X) + beta
    num = core.quad_vals(A, X) + alpha
    fvals = num / den
    fstar = float(fvals.min())
    d_min = float(den.min())
    D_max = float(den.max())
    M = A - fstar * B
    c = alpha - fstar * beta
    F_at_fstar = float(np.min(core.quad_vals(M, X) + c))
    L_shor, st1, t1 = sdp_bound(M, c, triangle=False)
    L_tri, st2, t2 = sdp_bound(M, c, triangle=True)
    row = dict(
        kind=inst["kind"], n=n, seed=inst["seed"],
        f_star=fstar, d_min=d_min, D_max=D_max,
        F_at_fstar=F_at_fstar,
        L_shor=L_shor, L_tri=L_tri,
        status_shor=st1, status_tri=st2,
        t_shor=t1, t_tri=t2,
    )
    if L_shor is not None:
        row["gap_shor"] = abs(L_shor) / d_min
    if L_tri is not None:
        row["gap_tri"] = abs(L_tri) / d_min
    if L_shor is not None and L_tri is not None:
        row["improvement"] = row["gap_shor"] - row["gap_tri"]
        row["ratio"] = (row["gap_tri"] / row["gap_shor"]) if row["gap_shor"] > 0 else None
        row["tri_valid"] = bool(L_tri <= F_at_fstar + 1e-6)
        row["tri_tighter"] = bool(L_tri >= L_shor - 1e-6)
    return row


def main():
    instances = []
    for n in (6, 8, 10):
        instances.append(core.make_instance(n, 100 + n, "random"))
    instances.append(gen_varying(8, 12))
    instances.append(gen_f1(8, 2))
    instances.append(gen_f4(8, 3))
    instances.append(gen_f5(8, 2))
    instances.append(gen_f5(10, 2))

    rows = []
    for inst in instances:
        row = analyse(inst)
        rows.append(row)
        print(json.dumps(row))

    summary = dict(
        n_rows=len(rows),
        all_tri_valid=all(r.get("tri_valid", False) for r in rows),
        all_tri_tighter=all(r.get("tri_tighter", False) for r in rows),
        max_gap_shor=max(r.get("gap_shor", 0.0) for r in rows),
        max_gap_tri=max(r.get("gap_tri", 0.0) for r in rows),
        mean_ratio=float(np.mean([r["ratio"] for r in rows if r.get("ratio") is not None])),
    )
    print("SUMMARY", json.dumps(summary))
    with open("results_cert_gap_improve.json", "w") as fh:
        json.dump(dict(rows=rows, summary=summary), fh, indent=1)


if __name__ == "__main__":
    main()
