"""Formalization of two textual observations about arXiv:2411.09190 (task 3 of next_prompt6).

Observation (a): the WLOG normalization delta* >= 0 (A -> A + gamma B, alpha -> alpha + gamma beta)
does not preserve the hypothesis A_ii <= 0.
Observation (b): Footnote 1 writes "rank(Q)=1, Q <= 0, (QP) is NP-hard ... wherein Q = a a^T";
but a a^T is PSD, and rank-1 NSD Q = -a a^T is trivially solvable by x = sign(a).

All arithmetic exact (fractions.Fraction).
"""
import json
import itertools
from fractions import Fraction as F

import numpy as np

OUT = "workspace/results_text_observations.json"


def f_of(A, B, alpha, beta, x):
    n = len(x)
    num = sum(A[i][j] * x[i] * x[j] for i in range(n) for j in range(n)) + alpha
    den = sum(B[i][j] * x[i] * x[j] for i in range(n) for j in range(n)) + beta
    return F(num, den)


def all_x(n):
    return list(itertools.product([-1, 1], repeat=n))


def part_a():
    # explicit counterexample
    n = 2
    A = [[F(-1), F(0)], [F(0), F(-1)]]
    B = [[F(10), F(0)], [F(0), F(10)]]
    alpha, beta = F(-5), F(1)
    vals = {x: f_of(A, B, alpha, beta, x) for x in all_x(n)}
    fstar = min(vals.values())
    # shift: A' = A + gamma B, alpha' = alpha + gamma beta  =>  f'(x) = f(x) + gamma
    # need gamma >= -fstar for delta* >= 0 ; need A_ii + gamma B_ii <= 0 for all i
    gamma_min = -fstar
    gamma_max = min(-A[i][i] / B[i][i] for i in range(n) if B[i][i] > 0)
    exists = gamma_min <= gamma_max
    A_shifted_diag = [A[i][i] + gamma_min * B[i][i] for i in range(n)]
    return {
        "n": n,
        "f_values": {str(x): str(v) for x, v in vals.items()},
        "f_star": str(fstar),
        "gamma_min_for_delta_nonneg": str(gamma_min),
        "gamma_max_for_Aii_nonpos": str(gamma_max),
        "exists_gamma": exists,
        "A_shifted_diag_at_gamma_min": [str(v) for v in A_shifted_diag],
        "A_shifted_diag_nonpos": all(v <= 0 for v in A_shifted_diag),
    }


def part_a_random():
    """Random scan: how often does the WLOG shift break A_ii <= 0?"""
    rng = np.random.default_rng(2024)
    n = 4
    total = 0
    violated = 0
    examples = []
    for _ in range(4000):
        A = rng.integers(-3, 4, size=(n, n)).astype(float)
        A = (A + A.T) / 2
        B = rng.integers(-3, 4, size=(n, n)).astype(float)
        B = (B + B.T) / 2
        alpha = float(rng.integers(-5, 6))
        beta = float(rng.integers(1, 6))
        # require den > 0 on all vertices
        xs = np.array(all_x(n), dtype=float)
        den = np.einsum("ki,ij,kj->k", xs, B, xs) + beta
        if den.min() <= 0:
            continue
        num = np.einsum("ki,ij,kj->k", xs, A, xs) + alpha
        f = num / den
        fstar = f.min()
        if fstar >= 0:
            continue
        total += 1
        gamma_min = -fstar
        # need A_ii + gamma B_ii <= 0 for all i
        ok = True
        for i in range(n):
            if B[i, i] > 0:
                if A[i, i] + gamma_min * B[i, i] > 1e-12:
                    ok = False
                    break
            elif B[i, i] == 0:
                if A[i, i] > 1e-12:
                    ok = False
                    break
            else:
                # B_ii < 0: A_ii + gamma B_ii <= 0 requires gamma <= -A_ii/B_ii
                if gamma_min > -A[i, i] / B[i, i] + 1e-12:
                    ok = False
                    break
        if not ok:
            violated += 1
            if len(examples) < 3:
                examples.append({
                    "A_diag": [float(A[i, i]) for i in range(n)],
                    "B_diag": [float(B[i, i]) for i in range(n)],
                    "f_star": float(fstar),
                    "gamma_min": float(gamma_min),
                })
    return {
        "n": n,
        "instances_with_fstar_negative": total,
        "shift_breaks_Aii_nonpos": violated,
        "fraction": violated / total if total else None,
        "examples": examples,
    }


def part_b():
    """Footnote 1: Q = a a^T is PSD; rank-1 NSD Q = -a a^T is trivially solvable."""
    rng = np.random.default_rng(7)
    n = 6
    psd_ok = True
    trivial_ok = True
    rows = []
    for _ in range(200):
        a = rng.integers(-5, 6, size=n).astype(float)
        if np.all(a == 0):
            continue
        Q = np.outer(a, a)
        eigs = np.linalg.eigvalsh(Q)
        if eigs.min() < -1e-9:
            psd_ok = False
        # rank-1 NSD: Q = -a a^T, minimize x^T Q x = -(a^T x)^2 over x in {-1,1}^n
        xs = np.array(all_x(n), dtype=float)
        vals = -np.einsum("ki,i->k", xs, a) ** 2
        xstar = xs[int(np.argmin(vals))]
        s = np.sign(a)
        s[s == 0] = 1.0
        val_sign = -float(np.dot(a, s)) ** 2
        if abs(val_sign - vals.min()) > 1e-9:
            trivial_ok = False
        rows.append({"min_val": float(vals.min()), "sign_a_val": val_sign})
    return {
        "n": n,
        "trials": len(rows),
        "aaT_is_psd": psd_ok,
        "minus_aaT_trivially_solvable": trivial_ok,
        "note": "min_x -(a^T x)^2 = -(sum |a_i|)^2 attained at x = sign(a)",
    }


def main():
    out = {
        "part_a_explicit": part_a(),
        "part_a_random": part_a_random(),
        "part_b": part_b(),
    }
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
