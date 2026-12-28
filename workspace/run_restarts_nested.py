"""Task 2 (refinement): nested restarts so that success rate is monotone in R.

The previous run (run_restarts.py) drew a fresh RNG seed per (R, trial), so the
restart sequences for different R were unrelated and the success rate was not
monotone in R (e.g. H1 ls1: R=10 -> 1.00 but R=20 -> 0.90).  Here, for each
trial we draw 40 random starts ONCE and evaluate the prefixes
R in {0, 1, 5, 10, 20, 40}, which makes the success rate monotone by
construction.

Outputs: workspace/results_restarts_nested.json
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, local_search, make_instance
from run_restarts import local_search2, hard_instances

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rows = []
    n_trials = 20
    Rs = (0, 1, 5, 10, 20, 40)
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
        print("\n=== %s  n=%d  f*=%.6f ===" % (tag, n, f_star))

        for variant in ("ls1", "ls2"):
            ls = local_search if variant == "ls1" else local_search2
            # per trial: list of (gap, cumulative time) at each prefix
            per_R = {R: dict(gaps=[], times=[], succ=[]) for R in Rs}
            for trial in range(n_trials):
                rng = np.random.default_rng(7000 + trial)
                t0 = time.perf_counter()
                x = ls(x_spec, M)
                best = float(x @ M @ x + c)
                t_spec = time.perf_counter() - t0
                starts = [rng.choice([-1.0, 1.0], size=n) for _ in range(max(Rs))]
                # evaluate prefixes
                cur_best = best
                cur_time = t_spec
                done = 0
                for R in Rs:
                    while done < R:
                        t1 = time.perf_counter()
                        xr = ls(starts[done], M)
                        vr = float(xr @ M @ xr + c)
                        cur_time += time.perf_counter() - t1
                        if vr < cur_best:
                            cur_best = vr
                        done += 1
                    gap = cur_best - F_exact
                    per_R[R]["gaps"].append(gap)
                    per_R[R]["times"].append(cur_time)
                    per_R[R]["succ"].append(gap <= 1e-6)
            for R in Rs:
                d = per_R[R]
                rec = dict(tag=tag, n=n, variant=variant, R=R,
                           n_trials=n_trials,
                           success_rate=float(np.mean(d["succ"])),
                           mean_gap=float(np.mean(d["gaps"])),
                           max_gap=float(np.max(d["gaps"])),
                           mean_time=float(np.mean(d["times"])),
                           max_time=float(np.max(d["times"])))
                rows.append(rec)
                print("%s R=%2d  succ=%.2f  mean_gap=%.3e  max_gap=%.3e  "
                      "mean_t=%.3fms"
                      % (variant, R, rec["success_rate"], rec["mean_gap"],
                         rec["max_gap"], rec["mean_time"] * 1e3))

    path = os.path.join(HERE, "results_restarts_nested.json")
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=1)
    print("\nsaved", path)


if __name__ == "__main__":
    main()
