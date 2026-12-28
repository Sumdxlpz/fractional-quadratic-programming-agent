"""Task 1 of next_prompt2.md: rank-condition tests at n=12/14 and 2-flip timing.

Part A: rank-condition families at n=12 and n=14 (2^n = 4096 / 16384, so exact
brute force is still affordable; no need to fall back to SDP-only bounds).
Families (same as run_rank_cond.py):
  F1 rank1_psd_same : A = B = a a^T, alpha = 0, beta = 1   (number partitioning)
  F2 rank1_nsd_same : A = -a a^T, B = a a^T, alpha = 0, beta = 1
  F3 rank2_mixed    : A = a1 a1^T - a2 a2^T, B = I, beta = n+1
  F4 diag_sign_only : A_ii <= 0, B_ii >= 0, full rank random off-diagonal
  F5 rank2_both     : rank(A) = rank(B) = 2
For each instance we record rank(A), rank(B), true optimum (brute force),
ones_optimal, the Shor bound L(f*) at lambda = f*, the TRUE integrality gap
F(f*) - L(f*) = -L(f*) (F(f*) = 0 at lambda = f*), and the Theorem A
certified gap |L(f*)| / d_min.

Part B: timing of local search variants at n=12 and n=14.
  ls1  : greedy 1-flip
  ls2  : greedy 1-flip + 2-flip (best move among all 1- and 2-flips)
  ls1r : 20 random restarts + 1-flip
For each we record wall time per call and the inner gap g(x) - F(lam) at
lam = f* (so F(lam) = 0 and the gap is simply g(x)).

Outputs: workspace/results_n12_rank.json
"""
import json
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, local_search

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
    den = quad_vals(B, X) + inst["beta"]
    d_min = float(den.min())
    D_max = float(den.max())
    M = A - opt_f * B
    c = inst["alpha"] - opt_f * inst["beta"]
    L, status = sdp_bound(M, c)
    rec = dict(
        tag=tag, n=n,
        rank_A=int(np.linalg.matrix_rank(A, tol=1e-9)),
        rank_B=int(np.linalg.matrix_rank(B, tol=1e-9)),
        diag_A_min=float(np.min(np.diag(A))),
        diag_B_min=float(np.min(np.diag(B))),
        true_opt_f=float(opt_f),
        f_of_ones=f1,
        ones_optimal=bool(abs(f1 - opt_f) < 1e-9),
        d_min=d_min, D_max=D_max,
        sdp_bound_at_fstar=L,
        sdp_status=status,
        true_integrality_gap=(None if L is None else float(-L)),
        certified_gap=(None if L is None else float(abs(L) / d_min)),
    )
    return rec


def local_search2(x, M, max_steps=200):
    """Greedy local search over all 1-flips and 2-flips."""
    x = x.copy()
    diag = np.diag(M)
    for _ in range(max_steps):
        Mx = M @ x
        d1 = -4.0 * x * Mx + 4.0 * diag
        i1 = int(np.argmin(d1))
        best_delta = float(d1[i1])
        best_move = (i1,)
        D2 = d1[:, None] + d1[None, :] + 8.0 * np.outer(x, x) * M
        np.fill_diagonal(D2, np.inf)
        idx = np.unravel_index(int(np.argmin(D2)), D2.shape)
        if float(D2[idx]) < best_delta:
            best_delta = float(D2[idx])
            best_move = (int(idx[0]), int(idx[1]))
        if best_delta < -1e-12:
            for i in best_move:
                x[i] = -x[i]
        else:
            break
    return x


def restarts_ls1(M, n_restarts=20, seed=0):
    rng = np.random.default_rng(seed)
    best_x = None
    best_val = np.inf
    for _ in range(n_restarts):
        x0 = rng.choice([-1.0, 1.0], size=M.shape[0])
        x = local_search(x0, M)
        val = float(x @ M @ x)
        if val < best_val:
            best_val = val
            best_x = x
    return best_x, best_val


def timing_block(n, seed):
    """Timing of ls1 / ls2 / ls1r on a random instance at lambda = f*."""
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n, n)); A = (A + A.T) / 2
    B = rng.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    inst = dict(n=n, A=A, B=B, alpha=alpha, beta=beta)
    f_star, _, _ = exact_optimum(inst)
    M = A - f_star * B
    c = alpha - f_star * beta
    F_exact = float(np.min(quad_vals(M, X) + c))
    w, V = np.linalg.eigh(M)
    x0 = np.where(V[:, 0] >= 0.0, 1.0, -1.0)

    t0 = time.perf_counter()
    x1 = local_search(x0, M)
    t1 = time.perf_counter() - t0
    g1 = float(x1 @ M @ x1 + c)

    t0 = time.perf_counter()
    x2 = local_search2(x0, M)
    t2 = time.perf_counter() - t0
    g2 = float(x2 @ M @ x2 + c)

    t0 = time.perf_counter()
    x3, v3 = restarts_ls1(M, n_restarts=20, seed=0)
    t3 = time.perf_counter() - t0
    g3 = float(v3 + c)

    return dict(n=n, seed=seed, F_exact=F_exact,
                ls1_time=t1, ls1_gap=float(g1 - F_exact),
                ls2_time=t2, ls2_gap=float(g2 - F_exact),
                ls1r_time=t3, ls1r_gap=float(g3 - F_exact))


def main():
    out = {"families": [], "timing": []}

    for n in [12, 14]:
        # F1 rank1 PSD same (number partitioning)
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            A = np.outer(a, a)
            inst = dict(n=n, A=A, B=A.copy(), alpha=0.0, beta=1.0)
            rec = analyse(inst, "F1_rank1_psd_same")
            X = all_vertices(n)
            resid = float(np.min(np.abs(X @ a)))
            rec["partition_residual"] = resid
            rec["predicted_opt_f"] = resid ** 2 / (resid ** 2 + 1.0)
            rec["prediction_matches"] = bool(
                abs(rec["predicted_opt_f"] - rec["true_opt_f"]) < 1e-9)
            out["families"].append(rec)
            print(f"F1 n={n:2d} s={seed} opt={rec['true_opt_f']:.6f} "
                  f"resid={resid:.4f} pred_match={rec['prediction_matches']} "
                  f"ones_opt={rec['ones_optimal']} "
                  f"L(f*)={rec['sdp_bound_at_fstar']:.6f} "
                  f"true_gap={rec['true_integrality_gap']:.6f} "
                  f"cert_gap={rec['certified_gap']:.6f}")

        # F2 rank1 NSD same
        for seed in [1, 2]:
            r = np.random.default_rng(seed)
            a = r.uniform(0.5, 3.0, size=n)
            A = -np.outer(a, a)
            B = np.outer(a, a)
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=1.0)
            rec = analyse(inst, "F2_rank1_nsd_same")
            sa = np.where(a >= 0, 1.0, -1.0)
            f_sa = float((sa @ A @ sa) / (sa @ B @ sa + 1.0))
            rec["f_at_sign_a"] = f_sa
            rec["sign_a_optimal"] = bool(abs(f_sa - rec["true_opt_f"]) < 1e-9)
            out["families"].append(rec)
            print(f"F2 n={n:2d} s={seed} opt={rec['true_opt_f']:.6f} "
                  f"sign_a_opt={rec['sign_a_optimal']} "
                  f"ones_opt={rec['ones_optimal']} "
                  f"L(f*)={rec['sdp_bound_at_fstar']:.3e} "
                  f"cert_gap={rec['certified_gap']:.3e}")

        # F3 rank2 mixed
        for seed in [1, 2]:
            r = np.random.default_rng(100 + seed)
            a1 = r.uniform(0.5, 3.0, size=n)
            a2 = r.uniform(0.5, 3.0, size=n)
            A = np.outer(a1, a1) - np.outer(a2, a2)
            inst = dict(n=n, A=A, B=np.eye(n), alpha=0.0, beta=n + 1.0)
            rec = analyse(inst, "F3_rank2_mixed")
            out["families"].append(rec)
            print(f"F3 n={n:2d} s={seed} rankA={rec['rank_A']} "
                  f"opt={rec['true_opt_f']:.6f} ones_opt={rec['ones_optimal']} "
                  f"L(f*)={rec['sdp_bound_at_fstar']:.6f} "
                  f"cert_gap={rec['certified_gap']:.6f}")

        # F4 diagonal sign condition only (full rank)
        for seed in [1, 2]:
            r = np.random.default_rng(200 + seed)
            A = r.normal(size=(n, n)); A = (A + A.T) / 2
            np.fill_diagonal(A, -r.uniform(0.5, 2.0, size=n))
            B = r.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
            np.fill_diagonal(B, r.uniform(0.5, 2.0, size=n))
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=beta)
            rec = analyse(inst, "F4_diag_sign_only")
            out["families"].append(rec)
            print(f"F4 n={n:2d} s={seed} opt={rec['true_opt_f']:.6f} "
                  f"f(1)={rec['f_of_ones']:.6f} "
                  f"ones_opt={rec['ones_optimal']} "
                  f"L(f*)={rec['sdp_bound_at_fstar']:.6f} "
                  f"cert_gap={rec['certified_gap']:.6f}")

        # F5 rank(A) = rank(B) = 2
        for seed in [1, 2]:
            r = np.random.default_rng(300 + seed)
            U = r.normal(size=(n, 2))
            V = r.normal(size=(n, 2))
            A = U @ np.diag([1.0, -1.0]) @ U.T
            B = V @ V.T
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=beta)
            rec = analyse(inst, "F5_rank2_both")
            out["families"].append(rec)
            print(f"F5 n={n:2d} s={seed} rankA={rec['rank_A']} "
                  f"rankB={rec['rank_B']} opt={rec['true_opt_f']:.6f} "
                  f"ones_opt={rec['ones_optimal']} "
                  f"L(f*)={rec['sdp_bound_at_fstar']:.6f} "
                  f"cert_gap={rec['certified_gap']:.6f}")

    print("\n=== local search timing (lambda = f*) ===")
    for n in [12, 14]:
        for seed in [11, 22]:
            rec = timing_block(n, seed)
            out["timing"].append(rec)
            print(f"n={n:2d} s={seed} F={rec['F_exact']:.6f} "
                  f"ls1: t={rec['ls1_time']*1e3:8.3f}ms gap={rec['ls1_gap']:.3e} | "
                  f"ls2: t={rec['ls2_time']*1e3:8.3f}ms gap={rec['ls2_gap']:.3e} | "
                  f"ls1r: t={rec['ls1r_time']*1e3:8.3f}ms gap={rec['ls1r_gap']:.3e}")

    path = os.path.join(HERE, "results_n12_rank.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
