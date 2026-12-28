"""Re-analyse the rank-condition probe with the CORRECT integrality gap.

In run_rank_cond.py the recorded field `integrality_gap` was computed as
    true_opt_f - L(f*),
which is NOT the integrality gap of the Shor relaxation at lambda = f*.
Since F(f*) = 0 (the Dinkelbach inner minimum at lambda = f* is attained at
the optimal vertex), the correct gap is
    F(f*) - L(f*) = -L(f*)  >= 0.

This script regenerates the same instances (same seeds), recomputes
d_min, D_max, L(f*), the true gap -L(f*), and the certified lower bound
    f* + L(f*)/d_min      (valid when L(f*) < 0, see Theorem A)
and checks the analytic prediction for family F1:
    A = B = a a^T, alpha = 0, beta = 1
    => L(lambda) = (1 - lambda) * min_X a^T X a - lambda
                 = (1 - lambda) * resid^2 - lambda
    => L(f*) = (1 - f*) resid^2 - f* = 0   (since f* = resid^2/(resid^2+1)).

Outputs: workspace/results_rank_cond_analysis.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_bound(M, c):
    import cvxpy as cp
    n = M.shape[0]
    Xv = cp.Variable((n, n), symmetric=True)
    prob = cp.Problem(cp.Minimize(cp.trace(M @ Xv)),
                      [Xv >> 0, cp.diag(Xv) == 1])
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
    if Xv.value is None:
        return None, status, None
    return float(np.trace(M @ Xv.value) + c), status, Xv.value


def build_instances():
    """Yield (tag, inst) exactly as in run_rank_cond.py."""
    # F1
    for n in [6, 8, 10, 12]:
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            A = np.outer(a, a)
            yield "F1_rank1_psd_same", dict(n=n, A=A, B=A.copy(), alpha=0.0,
                                            beta=1.0, kind="rank1_psd_same",
                                            seed=seed, a=a)
    # F2
    for n in [6, 8, 10]:
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            A = -np.outer(a, a)
            B = np.outer(a, a)
            yield "F2_rank1_nsd_same", dict(n=n, A=A, B=B, alpha=0.0, beta=1.0,
                                            kind="rank1_nsd_same", seed=seed, a=a)
    # F3
    for n in [6, 8, 10]:
        for seed in [1, 2]:
            r = np.random.default_rng(100 + seed)
            a1 = r.uniform(0.5, 3.0, size=n)
            a2 = r.uniform(0.5, 3.0, size=n)
            A = np.outer(a1, a1) - np.outer(a2, a2)
            B = np.eye(n)
            yield "F3_rank2_mixed", dict(n=n, A=A, B=B, alpha=0.0, beta=n + 1.0,
                                         kind="rank2_mixed", seed=seed)
    # F4
    for n in [6, 8]:
        for seed in [1, 2, 3]:
            r = np.random.default_rng(200 + seed)
            A = r.normal(size=(n, n)); A = (A + A.T) / 2
            np.fill_diagonal(A, -r.uniform(0.5, 2.0, size=n))
            B = r.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
            np.fill_diagonal(B, r.uniform(0.5, 2.0, size=n))
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            yield "F4_diag_sign_only", dict(n=n, A=A, B=B, alpha=0.0, beta=beta,
                                            kind="diag_sign_only", seed=seed)
    # F5
    for n in [6, 8, 10]:
        for seed in [1, 2]:
            r = np.random.default_rng(300 + seed)
            U = r.normal(size=(n, 2))
            V = r.normal(size=(n, 2))
            A = U @ np.diag([1.0, -1.0]) @ U.T
            B = V @ V.T
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            yield "F5_rank2_both", dict(n=n, A=A, B=B, alpha=0.0, beta=beta,
                                        kind="rank2_both", seed=seed)


def main():
    out = {"rows": []}
    for tag, inst in build_instances():
        n = inst["n"]
        A = np.asarray(inst["A"], float)
        B = np.asarray(inst["B"], float)
        X = all_vertices(n)
        den = quad_vals(B, X) + inst["beta"]
        d_min = float(den.min())
        D_max = float(den.max())
        fstar, xstar, _ = exact_optimum(inst)
        M = A - fstar * B
        c = inst["alpha"] - fstar * inst["beta"]
        L, status, Xv = sdp_bound(M, c)
        gap_true = None if L is None else float(-L)
        cert_lo = None if L is None else float(fstar + L / d_min)
        row = dict(tag=tag, n=n, seed=inst["seed"], f_star=float(fstar),
                   d_min=d_min, D_max=D_max, L_at_fstar=L, sdp_status=status,
                   true_integrality_gap=gap_true, certified_lower_bound=cert_lo,
                   cert_gap=(None if cert_lo is None else float(fstar - cert_lo)))
        if tag == "F1_rank1_psd_same":
            a = inst["a"]
            resid = float(np.min(np.abs(X @ a)))
            pred_L = (1.0 - fstar) * resid ** 2 - fstar
            row["resid"] = resid
            row["predicted_L_at_fstar"] = float(pred_L)
            row["L_matches_prediction"] = bool(
                L is not None and abs(L - pred_L) < 1e-6)
            row["min_aXa_sdp"] = float(np.trace(np.outer(a, a) @ Xv)) if Xv is not None else None
            row["resid_sq"] = float(resid ** 2)
        out["rows"].append(row)
        print(f"{tag:20s} n={n:2d} s={inst['seed']} f*={fstar:+.6f} "
              f"d_min={d_min:.4f} D_max={D_max:.4f} L(f*)={L:+.6f} "
              f"true_gap={gap_true:.6f} cert_lo={cert_lo:+.6f} "
              f"cert_gap={row['cert_gap']:.6f}"
              + (f" predL={row['predicted_L_at_fstar']:+.6f} match={row['L_matches_prediction']}"
                 if tag == "F1_rank1_psd_same" else ""))

    path = os.path.join(HERE, "results_rank_cond_analysis.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
