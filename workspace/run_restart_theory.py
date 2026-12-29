"""Task 5 of next_prompt4.md: quantitative theory for restart success rate.

Claim (rigorous, trivial): local search started at a global minimiser returns
that minimiser (no improving flip exists), so the basin of attraction of the
global minimiser contains at least that point.  Hence for R independent uniform
random starts

    p(R) >= 1 - (1 - 2^{-n})^R .

This bound is exponentially weak.  A much sharper, *exactly computable*
prediction: enumerate ALL 2^n starts, run the local search, and let p1 be the
fraction that reach the global minimum.  Then, since the R restarts are
independent and uniform,

    p(R) = 1 - (1 - p1)^R          (for R >= 1, when the spectral start fails).

This script computes p1 exactly (full enumeration of the hypercube) for the
three hard instances H1, H2, H3 and compares the prediction with the observed
nested-restart success rates in results_restarts_nested.json.

Outputs: workspace/results_restart_theory.json
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals, exact_optimum, local_search
from run_restarts import local_search2, hard_instances

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    Rs = (0, 1, 5, 10, 20, 40)
    obs_path = os.path.join(HERE, "results_restarts_nested.json")
    obs = []
    if os.path.exists(obs_path):
        with open(obs_path) as fh:
            obs = json.load(fh)

    rows = []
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
            ls = local_search if variant == "ls1" else local_search2
            # spectral start
            xs = ls(x_spec, M)
            spec_gap = float(xs @ M @ xs + c - F_exact)
            spec_ok = bool(spec_gap <= 1e-6)
            # full enumeration of the basin
            n_ok = 0
            gaps = []
            for x0 in X:
                x = ls(x0, M)
                g = float(x @ M @ x + c - F_exact)
                gaps.append(g)
                if g <= 1e-6:
                    n_ok += 1
            p1 = n_ok / float(len(X))
            gaps = np.array(gaps)
            # distinct local minima values
            vals = np.unique(np.round(gaps, 9))
            print("  %s: spectral_ok=%s  basin=%d/%d  p1=%.6f  "
                  "n_distinct_local_min=%d" % (variant, spec_ok, n_ok, len(X),
                                               p1, len(vals)))
            print("     local-min gap values (first 8): %s"
                  % np.round(vals[:8], 6).tolist())

            pred = {}
            for R in Rs:
                if R == 0:
                    p = 1.0 if spec_ok else 0.0
                else:
                    p = 1.0 if spec_ok else 1.0 - (1.0 - p1) ** R
                pred[R] = float(p)
            # rigorous trivial lower bound
            lb = {R: float(1.0 - (1.0 - 2.0 ** (-n)) ** R) for R in Rs if R >= 1}

            obs_rows = {r["R"]: r for r in obs
                        if r["tag"] == tag and r["variant"] == variant}
            cmp_rows = []
            for R in Rs:
                o = obs_rows.get(R)
                cmp_rows.append(dict(
                    R=R, predicted=pred[R],
                    observed=(o["success_rate"] if o else None),
                    abs_diff=(abs(pred[R] - o["success_rate"]) if o else None),
                    trivial_lower_bound=lb.get(R)))
            print("     R : predicted / observed")
            for cr in cmp_rows:
                print("     %2d : %.4f / %s" % (cr["R"], cr["predicted"],
                                                ("%.4f" % cr["observed"])
                                                if cr["observed"] is not None
                                                else "n/a"))
            rows.append(dict(tag=tag, n=n, variant=variant,
                             spectral_ok=spec_ok, spectral_gap=spec_gap,
                             basin_size=n_ok, n_starts=len(X), p1=p1,
                             n_distinct_local_min=int(len(vals)),
                             local_min_gaps=[float(v) for v in vals[:12]],
                             comparison=cmp_rows))

    path = os.path.join(HERE, "results_restart_theory.json")
    with open(path, "w") as fh:
        json.dump(rows, fh, indent=1)

    # summary
    diffs = [c["abs_diff"] for r in rows for c in r["comparison"]
             if c["abs_diff"] is not None]
    print("\n--- summary ---")
    print("max |predicted - observed| = %.4f" % (max(diffs) if diffs else -1))
    print("mean |predicted - observed| = %.4f" % (np.mean(diffs) if diffs else -1))
    print("saved", path)


if __name__ == "__main__":
    main()
