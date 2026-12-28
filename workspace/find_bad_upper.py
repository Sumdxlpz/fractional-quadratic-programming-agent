"""Find a concrete counterexample to the (invalid) upper bound  lam + U/d_min.

U = G_lam(x_hat) = den(x_hat)*(f(x_hat) - lam), so
    lam + U/d_min = lam + (den(x_hat)/d_min)*(f(x_hat) - lam),
which is strictly below f(x_hat) whenever den(x_hat) > d_min and f(x_hat) < lam.
We search small random instances for a case where lam + U/d_min < f*.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fqp_core import all_vertices, quad_vals

rng = np.random.default_rng(7)
found = []
for trial in range(4000):
    n = 3
    A = rng.normal(size=(n, n)); A = (A + A.T) / 2
    B = rng.normal(size=(n, n)); B = (B + B.T) / 2
    alpha = float(rng.uniform(-2, 2))
    X = all_vertices(n)
    beta = float(max(1.0, -quad_vals(B, X).min() + 1.0))
    den = quad_vals(B, X) + beta
    d_min = float(den.min()); D_max = float(den.max())
    fv = (quad_vals(A, X) + alpha) / den
    f_star = float(fv.min())
    lam = float(fv[0])                      # lam = f(1)
    G = quad_vals(A, X) + alpha - lam * den
    i = int(np.argmin(G))
    U = float(G[i]); f_xhat = float(fv[i]); den_xhat = float(den[i])
    bad = lam + U / d_min
    if bad < f_star - 1e-9:
        found.append(dict(trial=trial, n=n, A=A.tolist(), B=B.tolist(),
                          alpha=alpha, beta=beta, d_min=d_min, D_max=D_max,
                          f_star=f_star, lam=lam, U=U, f_xhat=f_xhat,
                          den_xhat=den_xhat, bad_upper=bad,
                          bad_below_fstar=bool(bad < f_star)))
        if len(found) >= 3:
            break

print("found", len(found))
for r in found:
    print({k: r[k] for k in ("trial", "d_min", "D_max", "f_star", "lam", "U",
                             "f_xhat", "den_xhat", "bad_upper")})
