"""Task 2 of next_prompt3.md: restart count vs success rate / time.

Hard instances (where 1-flip local search from the spectral start fails):
  H1: n=10, make_instance(10, 3022, "random")   (known failure of ls1)
  H2: n=12, timing_block generator seed 11
  H3: n=12, timing_block generator seed 22

At lambda = f* we have F(lambda) = 0, so the inner gap is simply g(x).
For restart counts R in {0, 1, 5, 10, 20, 40} and local-search variants
  ls1 : greedy 1-flip
  ls2 : greedy 1-flip + 2-flip
we run the procedure n_trials = 10 times with different RNG seeds and record
  success = (gap <= 1e-6), gap, wall time.
R = 0 means: only the spectral start (no random restart).

Numerical observation only; no proof claim.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, local_search, make_instance

HERE = os.path.dirname(os.path.abspath(__file__))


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


def hard_instances():
    out = []
    inst = make_instance(10, 3022, "random")
    out.append(("H1_n10_s22", inst))
    for seed in (11, 22):
        n = 12
        rng = np.random.default_rng(seed)
        A = rng.normal(size=(n, n)); A = (A + A.T) / 2
        B = rng.normal(size=(n, n)) / np.sqrt(n); B = (B + B.T) / 2
        alpha = float(rng.uniform(-2, 2))
        X = all_vertices(n)
        beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
        out.append(("H%d_n12_s%d" % (2 if seed == 11 else 3, seed),
                    dict(n=n, A=A, B=B, alpha=alpha, beta=beta)))
    return out


def run_one(M, c, F_exact, x_spec, R, variant, rng):
    """R random restarts + local search variant; R=0 means spectral start only."""
    t0 = time.perf_counter()
    if variant == "ls1":
        ls = local_search
    else:
        ls = local_search2
    best_x = ls(x_spec, M)
    best_val = float(best_x @ M @ best_x + c)
    for _ in range(R):
        x0 = rng.choice([-1.0, 1.0], size=M.shape[0])
        x = ls(x0, M)
        val = float(x @ M @ x + c)
        if val < best_val:
            best_val = val
            best_x = x
    t = time.perf_counter() - t0
    return dict(gap=float(best_val - F_exact), time=t,
                success=bool(best_val - F_exact <= 1e-6))


def main():
    rows = []
    n_trials = 10
    for tag, inst in hard_instances():
        n = inst["n"]
        A, B = inst["A"], inst["B"]
        alpha, beta = inst["alpha"], inst["beta"]
        X = all_vertices(n)
        f_star, _, _ = exact_optimum(inst)
        M = A - f_star * B
        c = alpha - f_star * beta
        F_exact = float(np.min(quad_vals(M, X) + c))
        w, V = np.linalg.eigh(M)
        x_spec = np.where(V[:, 0] >= 0.0, 1.0, -1.0)
        print("\n=== %s  n=%d  f*=%.6f  F(f*)=%.3e ===" % (tag, n, f_star, F_exact))

        for variant in ("ls1", "ls2"):
            for R in (0, 1, 5, 10, 20, 40):
                gaps, times, succ = [], [], []
                for trial in range(n_trials):
                    rng = np.random.default_rng(1000 * trial + R)
                    r = run_one(M, c, F_exact, x_spec, R, variant, rng)
                    gaps.append(r["gap"]); times.append(r["time"])
                    succ.append(r["success"])
                rec = dict(tag=tag, n=n, variant=variant, R=R,
                           n_trials=n_trials,
                           success_rate=float(np.mean(succ)),
                           mean_gap=float(np.mean(gaps)),
                           median_gap=float(np.median(gaps)),
                           max_gap=float(np.max(gaps)),
                           mean_time=float(np.mean(times)),
                           max_time=float(np.max(times)))
                rows.append(rec)
                print("%s R=%2d  succ=%.2f  mean_gap=%.3e  max_gap=%.3e  "
                      "mean_t=%.3fms  max_t=%.3fms"
                      % (variant, R, rec["success_rate"], rec["mean_gap"],
                         rec["max_gap"], rec["mean_time"] * 1e3,
                         rec["max_time"] * 1e3))

    path = os.path.join(HERE, "results_restarts.json")
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=1)
    print("\nsaved", path)


if __name__ == "__main__":
    main()
