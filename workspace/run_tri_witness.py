"""Witness check: triangle inequalities do NOT close the certified gap for F1.

Claim (to be checked numerically here):
  a = (1,...,1) in R^n, n odd, n >= 5.  A = B = a a^T, alpha = 0, beta = 1.
  Then r = min_x |a^T x| = 1, r^2 = 1, and the matrix
        X = (n/(n-1)) I - (1/(n-1)) J
  satisfies  X >= 0,  diag(X) = 1,  all triangle inequalities,  and a^T X a = 0.
  Hence m_tri(a) = 0 < 1 = r^2, so the triangle-strengthened SDP still has
  certified gap (r^2 - m_tri)/(1+r^2)^2 = 1/4 > 0.

Also check the even-n case (r = 0, gap already 0) and a random non-dominant a.
"""
import json

import numpy as np

import fqp_core as core


def tri_worst(X):
    n = X.shape[0]
    worst = np.inf
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                xij, xjk, xik = X[i, j], X[j, k], X[i, k]
                worst = min(worst, xij + xjk + xik, xij - xjk - xik,
                            -xij + xjk - xik, -xij - xjk + xik)
    return float(worst)


def main():
    rows = []
    for n in (5, 7, 9, 11):
        a = np.ones(n)
        X = (n / (n - 1.0)) * np.eye(n) - (1.0 / (n - 1.0)) * np.ones((n, n))
        ev = np.linalg.eigvalsh(X)
        Xv = core.all_vertices(n)
        r = float(np.min(np.abs(Xv @ a)))
        row = dict(
            n=n,
            min_eig=float(ev.min()),
            diag_err=float(np.abs(np.diag(X) - 1).max()),
            aXa=float(a @ X @ a),
            worst_tri=tri_worst(X),
            r=r,
            r2=r * r,
            psd_ok=bool(ev.min() > -1e-12),
            tri_ok=bool(tri_worst(X) >= -1 - 1e-12),
            gap_if_m_zero=float((r * r) / (1.0 + r * r) ** 2),
        )
        row["witness_feasible"] = bool(row["psd_ok"] and row["tri_ok"]
                                       and row["diag_err"] < 1e-12)
        rows.append(row)
        print(json.dumps(row))

    # even n: r = 0, gap already 0
    even = []
    for n in (4, 6, 8):
        a = np.ones(n)
        Xv = core.all_vertices(n)
        r = float(np.min(np.abs(Xv @ a)))
        even.append(dict(n=n, r=r, r2=r * r))
    print("even:", json.dumps(even))

    summary = dict(
        all_witness_feasible=all(r["witness_feasible"] for r in rows),
        all_aXa_zero=all(abs(r["aXa"]) < 1e-12 for r in rows),
        all_r_eq_1=all(abs(r["r"] - 1.0) < 1e-12 for r in rows),
        all_gap_quarter=all(abs(r["gap_if_m_zero"] - 0.25) < 1e-12 for r in rows),
    )
    print("SUMMARY", json.dumps(summary))
    with open("results_tri_witness.json", "w") as fh:
        json.dump(dict(rows=rows, even=even, summary=summary), fh, indent=1)


if __name__ == "__main__":
    main()
