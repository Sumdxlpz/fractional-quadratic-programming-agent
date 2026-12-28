"""Rank-condition probe (task 3 of next_prompt.md).

Question: does "rank(A) <= r_a, rank(B) <= r_b plus a diagonal sign condition"
make the binary fractional QP tractable?

Families tested (all with denominator > 0 on {-1,1}^n):

  F1  rank1_psd_same : A = a a^T, B = a a^T, alpha = 0, beta = 1
        => f(x) = (a^T x)^2 / ((a^T x)^2 + 1), strictly increasing in (a^T x)^2
        => minimizing f  <=>  minimizing |a^T x|  <=>  NUMBER PARTITIONING.
        rank(A) = rank(B) = 1, all diagonal entries >= 0.
  F2  rank1_nsd_same : A = -a a^T, B = a a^T, alpha = 0, beta = 1
        => f(x) = -(a^T x)^2 / ((a^T x)^2 + 1), minimized by maximizing |a^T x|
        => x = sign(a) is optimal (trivial).
  F3  rank2_mixed    : A = a1 a1^T - a2 a2^T, B = I  (rank(A) = 2)
  F4  diag_sign_only : A_ii <= 0, B_ii >= 0, random off-diagonal, full rank
        (tests whether a DIAGONAL sign condition alone suffices)
  F5  rank2_both     : A = U S U^T with rank 2, B = V T V^T with rank 2

For each instance we record: rank(A), rank(B), diagonal sign pattern,
true optimum (brute force), whether x = 1 is optimal, the Shor/SDP bound
L(f*) at lambda = f*, and the resulting integrality gap.

Outputs: workspace/results_rank_cond.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_bound(M, c):
    """Shor bound: min tr(M X) + c  s.t. X >= 0, diag(X) = 1."""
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
        return None, status
    return float(np.trace(M @ Xv.value) + c), status


def analyse(inst, tag):
    n = inst["n"]
    A = np.asarray(inst["A"], float)
    B = np.asarray(inst["B"], float)
    X = all_vertices(n)
    opt_f, opt_x, _ = exact_optimum(inst)
    one = np.ones(n)
    f1 = float((one @ A @ one + inst["alpha"]) /
               (one @ B @ one + inst["beta"]))
    # Shor bound at lambda = f*
    M = A - opt_f * B
    c = inst["alpha"] - opt_f * inst["beta"]
    L, status = sdp_bound(M, c)
    rec = dict(
        tag=tag, n=n,
        rank_A=int(np.linalg.matrix_rank(A, tol=1e-9)),
        rank_B=int(np.linalg.matrix_rank(B, tol=1e-9)),
        diag_A_min=float(np.min(np.diag(A))),
        diag_A_max=float(np.max(np.diag(A))),
        diag_B_min=float(np.min(np.diag(B))),
        diag_B_max=float(np.max(np.diag(B))),
        offdiag_A_max=float(np.max(A - np.diag(np.diag(A)))),
        offdiag_B_min=float(np.min(B - np.diag(np.diag(B)))),
        true_opt_f=float(opt_f),
        f_of_ones=f1,
        ones_optimal=bool(abs(f1 - opt_f) < 1e-9),
        sdp_bound_at_fstar=L,
        sdp_status=status,
        integrality_gap=(None if L is None else float(opt_f - L)),
    )
    return rec


def main():
    out = {"families": []}
    rng = np.random.default_rng(2024)

    # ---- F1: rank1 PSD, A = B = a a^T  (number partitioning) --------------
    for n in [6, 8, 10, 12]:
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            A = np.outer(a, a)
            inst = dict(n=n, A=A, B=A.copy(), alpha=0.0, beta=1.0,
                        kind="rank1_psd_same", seed=seed)
            rec = analyse(inst, "F1_rank1_psd_same")
            # exact partition residual
            X = all_vertices(n)
            resid = float(np.min(np.abs(X @ a)))
            rec["partition_residual"] = resid
            rec["predicted_opt_f"] = resid ** 2 / (resid ** 2 + 1.0)
            rec["prediction_matches"] = bool(
                abs(rec["predicted_opt_f"] - rec["true_opt_f"]) < 1e-9)
            out["families"].append(rec)
            print(f"F1 n={n:2d} s={seed} rankA={rec['rank_A']} rankB={rec['rank_B']} "
                  f"opt={rec['true_opt_f']:.6f} resid={resid:.4f} "
                  f"pred_match={rec['prediction_matches']} "
                  f"ones_opt={rec['ones_optimal']} "
                  f"gap={rec['integrality_gap']}")

    # ---- F2: rank1 NSD, A = -a a^T, B = a a^T ----------------------------
    for n in [6, 8, 10]:
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            A = -np.outer(a, a)
            B = np.outer(a, a)
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=1.0,
                        kind="rank1_nsd_same", seed=seed)
            rec = analyse(inst, "F2_rank1_nsd_same")
            sa = np.where(a >= 0, 1.0, -1.0)
            f_sa = float((sa @ A @ sa) / (sa @ B @ sa + 1.0))
            rec["f_at_sign_a"] = f_sa
            rec["sign_a_optimal"] = bool(abs(f_sa - rec["true_opt_f"]) < 1e-9)
            out["families"].append(rec)
            print(f"F2 n={n:2d} s={seed} opt={rec['true_opt_f']:.6f} "
                  f"f(sign a)={f_sa:.6f} sign_a_opt={rec['sign_a_optimal']} "
                  f"ones_opt={rec['ones_optimal']} gap={rec['integrality_gap']}")

    # ---- F3: rank(A) = 2, B = I ------------------------------------------
    for n in [6, 8, 10]:
        for seed in [1, 2]:
            r = np.random.default_rng(100 + seed)
            a1 = r.uniform(0.5, 3.0, size=n)
            a2 = r.uniform(0.5, 3.0, size=n)
            A = np.outer(a1, a1) - np.outer(a2, a2)
            B = np.eye(n)
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=n + 1.0,
                        kind="rank2_mixed", seed=seed)
            rec = analyse(inst, "F3_rank2_mixed")
            out["families"].append(rec)
            print(f"F3 n={n:2d} s={seed} rankA={rec['rank_A']} "
                  f"opt={rec['true_opt_f']:.6f} ones_opt={rec['ones_optimal']} "
                  f"gap={rec['integrality_gap']}")

    # ---- F4: diagonal sign condition only (full rank) --------------------
    for n in [6, 8]:
        for seed in [1, 2, 3]:
            r = np.random.default_rng(200 + seed)
            A = r.normal(size=(n, n)); A = (A + A.T) / 2
            np.fill_diagonal(A, -r.uniform(0.5, 2.0, size=n))   # A_ii <= 0
            B = r.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
            np.fill_diagonal(B, r.uniform(0.5, 2.0, size=n))    # B_ii >= 0
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=beta,
                        kind="diag_sign_only", seed=seed)
            rec = analyse(inst, "F4_diag_sign_only")
            out["families"].append(rec)
            print(f"F4 n={n:2d} s={seed} diagA<=0 diagB>=0 "
                  f"opt={rec['true_opt_f']:.6f} f(1)={rec['f_of_ones']:.6f} "
                  f"ones_opt={rec['ones_optimal']} gap={rec['integrality_gap']}")

    # ---- F5: rank(A) = rank(B) = 2 ---------------------------------------
    for n in [6, 8, 10]:
        for seed in [1, 2]:
            r = np.random.default_rng(300 + seed)
            U = r.normal(size=(n, 2))
            V = r.normal(size=(n, 2))
            A = U @ np.diag([1.0, -1.0]) @ U.T
            B = V @ V.T
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=beta,
                        kind="rank2_both", seed=seed)
            rec = analyse(inst, "F5_rank2_both")
            out["families"].append(rec)
            print(f"F5 n={n:2d} s={seed} rankA={rec['rank_A']} rankB={rec['rank_B']} "
                  f"opt={rec['true_opt_f']:.6f} ones_opt={rec['ones_optimal']} "
                  f"gap={rec['integrality_gap']}")

    path = os.path.join(HERE, "results_rank_cond.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
