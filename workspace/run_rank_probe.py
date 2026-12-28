"""Rank / sign structure probe + Dinkelbach iteration scaling.

Part A: structured families (rank-1 A, rank-1 B, diagonal A, diagonal B,
        rank-1 both, sign-condition family).  For each instance we report
        the true optimum, whether x=1 is optimal, the Shor SDP bound at
        lambda*, the SDP integrality gap, and Dinkelbach behaviour with
        each inner solver.

Part B: how the number of exact-Dinkelbach iterations grows with n.

Outputs: workspace/results_rank_probe.json
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import (all_vertices, quad_vals, exact_optimum, dinkelbach,
                      inner_exact, inner_spectral, inner_sdp, inner_cont,
                      make_instance)

HERE = os.path.dirname(os.path.abspath(__file__))


def sdp_bound(M, c):
    """Shor SDP relaxation bound for min x^T M x + c over x in {-1,1}^n."""
    import cvxpy as cp
    n = M.shape[0]
    X = cp.Variable((n, n), symmetric=True)
    prob = cp.Problem(cp.Minimize(cp.trace(M @ X)), [X >> 0, cp.diag(X) == 1])
    status = None
    try:
        prob.solve(solver=cp.CLARABEL)
        status = prob.status
    except Exception as e:
        try:
            prob.solve(solver=cp.SCS)
            status = prob.status
        except Exception as e2:
            return None, "failed: %r / %r" % (e, e2)
    if X.value is None:
        return None, status
    return float(np.trace(M @ X.value) + c), status


def gen_family(fam, n, seed):
    rng = np.random.default_rng(seed)
    beta = None
    if fam == "rank1_A_psd":
        a = rng.normal(size=n)
        A = np.outer(a, a)
        B = np.eye(n)
        alpha = 0.0
        beta = n + 1.0
    elif fam == "rank1_A_nsd":
        a = rng.normal(size=n)
        A = -np.outer(a, a)
        B = np.eye(n)
        alpha = 0.0
        beta = n + 1.0
    elif fam == "rank1_B":
        b = rng.normal(size=n)
        B = np.outer(b, b)
        A = rng.normal(size=(n, n))
        A = (A + A.T) / 2
        alpha = float(rng.uniform(-1, 1))
        beta = 1.0
    elif fam == "diag_A":
        A = np.diag(rng.normal(size=n))
        B = rng.normal(size=(n, n))
        B = (B + B.T) / 2
        alpha = float(rng.uniform(-1, 1))
    elif fam == "diag_B":
        B = np.diag(rng.uniform(0.5, 2.0, size=n))
        A = rng.normal(size=(n, n))
        A = (A + A.T) / 2
        alpha = float(rng.uniform(-1, 1))
        beta = 1.0
    elif fam == "rank1_both":
        a = rng.normal(size=n)
        b = rng.normal(size=n)
        A = np.outer(a, a)
        B = np.outer(b, b)
        alpha = float(rng.uniform(-1, 1))
        beta = 1.0
    elif fam == "sign_cond":
        # A_ij <= 0 and B_ij >= 0 for i != j, with diagonals large enough
        # that numerator and denominator stay positive on {-1,1}^n.
        A = -rng.uniform(0.0, 0.2, size=(n, n))
        A = (A + A.T) / 2
        np.fill_diagonal(A, rng.uniform(2.0, 4.0, size=n))
        B = rng.uniform(0.0, 0.2, size=(n, n))
        B = (B + B.T) / 2
        np.fill_diagonal(B, rng.uniform(0.5, 2.0, size=n))
        alpha = float(rng.uniform(0.0, 1.0))
        beta = 1.0
    else:
        raise ValueError(fam)
    X = all_vertices(n)
    if beta is None:
        beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    return dict(n=n, A=A, B=B, alpha=alpha, beta=beta, kind=fam, seed=seed)


SOLVERS = {
    "exact": inner_exact,
    "spectral": lambda M, c, X: inner_spectral(M, c, X, refine=False),
    "spectral+ls": lambda M, c, X: inner_spectral(M, c, X, refine=True),
    "sdp": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=False),
    "sdp+ls": lambda M, c, X: inner_sdp(M, c, X, n_samples=200, seed=0, refine=True),
    "cont": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=False),
    "cont+ls": lambda M, c, X: inner_cont(M, c, X, n_restarts=5, n_iter=500, seed=0, refine=True),
}

FAMS = ["rank1_A_psd", "rank1_A_nsd", "rank1_B", "diag_A", "diag_B",
        "rank1_both", "sign_cond"]


def check_sign_lemma():
    """Numerically confirm: M_ij <= 0 for i != j  =>  min_x x^T M x = 1^T M 1."""
    rng = np.random.default_rng(7)
    worst = 0.0
    for n in [4, 6, 8, 10]:
        X = all_vertices(n)
        for _ in range(20):
            M = -rng.uniform(0.0, 1.0, size=(n, n))
            M = (M + M.T) / 2
            np.fill_diagonal(M, rng.normal(size=n))
            vals = quad_vals(M, X)
            one = float(np.ones(n) @ M @ np.ones(n))
            worst = max(worst, abs(float(vals.min()) - one))
    return worst


def part_a():
    records = []
    for fam in FAMS:
        for n in [6, 8]:
            for seed in [11, 22]:
                inst = gen_family(fam, n, seed)
                X = all_vertices(n)
                opt_f, opt_x, _ = exact_optimum(inst)
                one = np.ones(n)
                f1 = float((one @ inst["A"] @ one + inst["alpha"]) /
                           (one @ inst["B"] @ one + inst["beta"]))
                M = inst["A"] - opt_f * inst["B"]
                c = inst["alpha"] - opt_f * inst["beta"]
                off = M - np.diag(np.diag(M))
                F_exact = float(np.min(quad_vals(M, X) + c))
                sb, st = sdp_bound(M, c)
                ig = None if sb is None else float(F_exact - sb)
                rec = dict(family=fam, n=n, seed=seed, true_opt_f=opt_f,
                           f_of_ones=f1, ones_optimal=bool(abs(f1 - opt_f) < 1e-9),
                           max_offdiag_M=float(off.max()),
                           sign_cond_holds=bool(off.max() <= 1e-12),
                           F_exact_at_lam=F_exact, sdp_bound=sb,
                           sdp_status=st, sdp_integrality_gap=ig,
                           solvers={})
                for sname, solver in SOLVERS.items():
                    try:
                        out = dinkelbach(inst, solver, max_iter=30, tol=1e-9,
                                         eps_inner=1e-6)
                        rec["solvers"][sname] = dict(
                            iterations=out["iterations"],
                            final_f=out["final_f"],
                            final_gap_to_opt=out["final_gap_to_opt"],
                            all_inner_ok=out["all_inner_ok"],
                            max_inner_gap=out["max_inner_gap"],
                            total_time=out["total_time"],
                            stop_reason=out["stop_reason"])
                    except Exception as e:
                        rec["solvers"][sname] = dict(error=repr(e))
                records.append(rec)
                print(f"{fam:14s} n={n} s={seed} opt={opt_f:9.4f} f(1)={f1:9.4f} "
                      f"ones_opt={rec['ones_optimal']} sign={rec['sign_cond_holds']} "
                      f"sdp_gap={ig if ig is None else round(ig, 4)}")
                for sname in SOLVERS:
                    o = rec["solvers"][sname]
                    if o.get("error"):
                        print(f"    {sname:12s} ERROR {o['error']}")
                    else:
                        print(f"    {sname:12s} it={o['iterations']:2d} "
                              f"gap_opt={o['final_gap_to_opt']:.3e} "
                              f"inner_ok={o['all_inner_ok']} "
                              f"max_inner_gap={o['max_inner_gap']:.3e}")
    return records


def part_b():
    rows = []
    for n in [4, 6, 8, 10, 12, 14]:
        its = []
        for seed in range(5):
            inst = make_instance(n, 1000 + 17 * seed + n, "random")
            out = dinkelbach(inst, inner_exact, max_iter=50)
            its.append(out["iterations"])
            rows.append(dict(n=n, seed=seed, iterations=out["iterations"],
                             final_gap_to_opt=out["final_gap_to_opt"]))
        print(f"n={n:2d} exact-Dinkelbach iterations over 5 seeds: {its} "
              f"mean={np.mean(its):.2f} max={max(its)}")
    return rows


def main():
    print("sign-condition lemma check (max |min_x x^T M x - 1^T M 1|):",
          check_sign_lemma())
    print("\n=== Part A: structured families ===")
    recs = part_a()
    print("\n=== Part B: iteration scaling ===")
    rows = part_b()
    out = dict(sign_lemma_worst=check_sign_lemma(), part_a=recs, part_b=rows)
    path = os.path.join(HERE, "results_rank_probe.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nSaved:", path)


if __name__ == "__main__":
    main()
