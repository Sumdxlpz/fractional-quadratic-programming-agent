"""Follow-up experiment: fix the maxcut family, test the sign-condition
theorem and its sharpness, test rank-1 PSD (= number partitioning) vs
rank-1 NSD (trivial), and check exact-Dinkelbach finite termination.

Outputs: workspace/results_followup.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (all_vertices, quad_vals, exact_optimum, dinkelbach,
                      inner_exact, inner_spectral, inner_sdp, inner_cont)

HERE = os.path.dirname(os.path.abspath(__file__))

SOLVERS = {
    "exact": inner_exact,
    "spectral": lambda M, c, X: inner_spectral(M, c, X, refine=False),
    "spectral+ls": lambda M, c, X: inner_spectral(M, c, X, refine=True),
    "sdp": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=False),
    "sdp+ls": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=True),
    "cont": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=False),
    "cont+ls": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=True),
}


def run_all(inst, max_iter=30):
    out = {}
    for sname, solver in SOLVERS.items():
        try:
            r = dinkelbach(inst, solver, max_iter=max_iter, tol=1e-9, eps_inner=1e-6)
            out[sname] = dict(iterations=r["iterations"], final_f=r["final_f"],
                              final_gap_to_opt=r["final_gap_to_opt"],
                              all_inner_ok=r["all_inner_ok"],
                              max_inner_gap=r["max_inner_gap"],
                              total_time=r["total_time"],
                              stop_reason=r["stop_reason"],
                              f_traj=[t["f_x"] for t in r["trajectory"]])
        except Exception as e:
            out[sname] = dict(error=repr(e))
    return out


# ---------------------------------------------------------------------------
# 1. Corrected max-cut family:  A = +W  (W >= 0 off-diagonal, zero diagonal)
#    min_x x^T W x  <=>  max cut.
# ---------------------------------------------------------------------------
def gen_maxcut(n, seed):
    rng = np.random.default_rng(seed)
    W = rng.uniform(0.0, 1.0, size=(n, n))
    W = (W + W.T) / 2.0
    np.fill_diagonal(W, 0.0)
    A = W
    S = rng.normal(size=(n, n))
    S = (S + S.T) / 2.0
    B = np.eye(n) + 0.1 * S
    alpha = float(rng.uniform(-1.0, 1.0))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind="maxcut_fixed", seed=seed)


def part_maxcut():
    recs = []
    for n in [6, 8]:
        for seed in [303, 606, 707]:
            inst = gen_maxcut(n, seed)
            X = all_vertices(n)
            opt_f, opt_x, _ = exact_optimum(inst)
            one = np.ones(n)
            f1 = float((one @ inst["A"] @ one + inst["alpha"]) /
                       (one @ inst["B"] @ one + inst["beta"]))
            # max-cut value of W
            W = inst["A"]
            cut = 0.25 * (W.sum() - float(opt_x @ W @ opt_x))
            rec = dict(n=n, seed=seed, true_opt_f=opt_f, f_of_ones=f1,
                       ones_optimal=bool(abs(f1 - opt_f) < 1e-9),
                       maxcut_value=float(cut), solvers=run_all(inst))
            recs.append(rec)
            print(f"maxcut_fixed n={n} s={seed} opt={opt_f:9.4f} f(1)={f1:9.4f} "
                  f"ones_opt={rec['ones_optimal']} maxcut={cut:.4f}")
            for sname, o in rec["solvers"].items():
                if o.get("error"):
                    print(f"    {sname:12s} ERROR {o['error']}")
                else:
                    print(f"    {sname:12s} it={o['iterations']:2d} "
                          f"gap_opt={o['final_gap_to_opt']:.3e} "
                          f"inner_ok={o['all_inner_ok']} "
                          f"max_inner_gap={o['max_inner_gap']:.3e}")
    return recs


# ---------------------------------------------------------------------------
# 2. Sign-condition theorem and its sharpness.
#    Theorem: A_ij <= 0, B_ij >= 0 (i != j), denominators > 0, and
#    1^T A 1 + alpha >= 0  =>  x = 1 is a global minimizer of f.
# ---------------------------------------------------------------------------
def part_sign():
    recs = []
    rng = np.random.default_rng(5)
    for n in [6, 8]:
        for trial in range(6):
            A = -rng.uniform(0.0, 0.3, size=(n, n))
            A = (A + A.T) / 2
            np.fill_diagonal(A, rng.uniform(1.0, 3.0, size=n))
            B = rng.uniform(0.0, 0.3, size=(n, n))
            B = (B + B.T) / 2
            np.fill_diagonal(B, rng.uniform(0.5, 2.0, size=n))
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            one = np.ones(n)
            num1 = float(one @ A @ one)
            # case (a): alpha chosen so numerator(1) >= 0 ; case (b): < 0
            for tag, alpha in [("num1_pos", 0.5), ("num1_neg", -(num1 + 5.0))]:
                inst = dict(n=n, A=A, B=B, alpha=alpha, beta=beta,
                            kind="sign_" + tag, seed=trial)
                opt_f, opt_x, _ = exact_optimum(inst)
                f1 = float((one @ A @ one + alpha) / (one @ B @ one + beta))
                rec = dict(n=n, trial=trial, tag=tag,
                           numerator_at_ones=num1 + alpha,
                           true_opt_f=opt_f, f_of_ones=f1,
                           ones_optimal=bool(abs(f1 - opt_f) < 1e-9))
                recs.append(rec)
                print(f"sign n={n} t={trial} {tag:9s} num(1)={num1 + alpha:8.3f} "
                      f"opt={opt_f:9.4f} f(1)={f1:9.4f} ones_opt={rec['ones_optimal']}")
    return recs


# ---------------------------------------------------------------------------
# 3. rank-1 PSD A  <=>  number partitioning (NP-hard);  rank-1 NSD A trivial.
# ---------------------------------------------------------------------------
def part_rank1():
    recs = []
    for n in [6, 8, 10]:
        for seed in [1, 2, 3]:
            rng = np.random.default_rng(seed)
            a = rng.uniform(0.5, 3.0, size=n)
            X = all_vertices(n)
            # PSD: A = a a^T, B = I, alpha = 0, beta = n+1
            A = np.outer(a, a)
            B = np.eye(n)
            inst = dict(n=n, A=A, B=B, alpha=0.0, beta=n + 1.0,
                        kind="rank1_psd", seed=seed)
            opt_f, opt_x, _ = exact_optimum(inst)
            part_resid = float(abs(a @ opt_x))
            rec = dict(n=n, seed=seed, family="rank1_psd",
                       true_opt_f=opt_f, partition_residual=part_resid,
                       solvers=run_all(inst))
            recs.append(rec)
            print(f"rank1_psd n={n} s={seed} opt={opt_f:.6f} "
                  f"partition_residual={part_resid:.4f}")
            for sname, o in rec["solvers"].items():
                if o.get("error"):
                    print(f"    {sname:12s} ERROR {o['error']}")
                else:
                    print(f"    {sname:12s} it={o['iterations']:2d} "
                          f"gap_opt={o['final_gap_to_opt']:.3e} "
                          f"inner_ok={o['all_inner_ok']} "
                          f"max_inner_gap={o['max_inner_gap']:.3e}")
            # NSD: A = -a a^T, B = I
            A2 = -np.outer(a, a)
            inst2 = dict(n=n, A=A2, B=B, alpha=0.0, beta=n + 1.0,
                         kind="rank1_nsd", seed=seed)
            opt2, opt_x2, _ = exact_optimum(inst2)
            sign_a = np.where(a >= 0, 1.0, -1.0)
            f_sign = float((sign_a @ A2 @ sign_a) / (sign_a @ B @ sign_a + n + 1.0))
            rec2 = dict(n=n, seed=seed, family="rank1_nsd",
                        true_opt_f=opt2, f_at_sign_a=f_sign,
                        sign_a_optimal=bool(abs(f_sign - opt2) < 1e-9),
                        solvers=run_all(inst2))
            recs.append(rec2)
            print(f"rank1_nsd n={n} s={seed} opt={opt2:.6f} f(sign a)={f_sign:.6f} "
                  f"sign_a_optimal={rec2['sign_a_optimal']}")
    return recs


# ---------------------------------------------------------------------------
# 4. Exact-Dinkelbach finite termination: lambda_k strictly increases and
#    the final iterate attains the global optimum.
# ---------------------------------------------------------------------------
def part_termination():
    recs = []
    for n in [6, 8, 10]:
        for seed in range(4):
            rng = np.random.default_rng(900 + seed)
            A = rng.normal(size=(n, n)); A = (A + A.T) / 2
            B = rng.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
            alpha = float(rng.uniform(-2, 2))
            X = all_vertices(n)
            beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
            inst = dict(n=n, A=A, B=B, alpha=alpha, beta=beta,
                        kind="random", seed=seed)
            r = dinkelbach(inst, inner_exact, max_iter=50)
            lams = [t["lam"] for t in r["trajectory"]]
            inc = all(lams[i + 1] > lams[i] - 1e-12 for i in range(len(lams) - 1))
            rec = dict(n=n, seed=seed, iterations=r["iterations"],
                       lambdas=lams, monotone_increasing=bool(inc),
                       final_gap_to_opt=r["final_gap_to_opt"],
                       all_inner_ok=r["all_inner_ok"])
            recs.append(rec)
            print(f"termination n={n} s={seed} it={r['iterations']} "
                  f"monotone={inc} gap_opt={r['final_gap_to_opt']:.3e} "
                  f"lams={[round(v, 4) for v in lams]}")
    return recs


def main():
    print("=== 1. corrected max-cut family (A = +W) ===")
    mc = part_maxcut()
    print("\n=== 2. sign-condition theorem and sharpness ===")
    sg = part_sign()
    print("\n=== 3. rank-1 PSD (partition) vs rank-1 NSD (trivial) ===")
    r1 = part_rank1()
    print("\n=== 4. exact-Dinkelbach finite termination ===")
    tm = part_termination()
    out = dict(maxcut=mc, sign=sg, rank1=r1, termination=tm)
    path = os.path.join(HERE, "results_followup.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
