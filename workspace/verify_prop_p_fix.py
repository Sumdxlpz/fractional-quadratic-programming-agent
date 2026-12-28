"""Numerical audit of the repaired proof of Proposition P (fixed X = U U^T)."""
import numpy as np
import cvxpy as cp

rng = np.random.default_rng(2024)


def polygon_vectors(b, z):
    b = np.asarray(b, dtype=float)
    z = np.asarray(z, dtype=float)
    n = len(b)
    if n == 1:
        r = np.linalg.norm(z)
        if r < 1e-15:
            return [np.array([1.0, 0.0])]
        return [z / r]
    k = int(np.argmax(b))
    order = [i for i in range(n) if i != k] + [k]
    b2 = b[order]
    bn = b2[-1]
    Sp = float(b2[:-1].sum())
    bp_max = float(b2[:-1].max())
    lo = max(0.0, 2.0 * bp_max - Sp)
    hi = Sp
    r0 = float(np.linalg.norm(z))
    a1 = abs(r0 - bn)
    a2 = r0 + bn
    t = min(max(lo, a1), hi)
    t = min(max(t, a1), a2)
    if r0 < 1e-15:
        vn = np.array([1.0, 0.0])
    else:
        c = (r0 ** 2 + bn ** 2 - t ** 2) / (2.0 * r0 * bn)
        c = min(1.0, max(-1.0, c))
        zh = z / r0
        perp = np.array([-zh[1], zh[0]])
        vn = c * zh + np.sqrt(max(0.0, 1.0 - c * c)) * perp
    z2 = z - bn * vn
    vs = polygon_vectors(b2[:-1], z2)
    vs.append(vn)
    out = [None] * n
    for pos, idx in enumerate(order):
        out[idx] = vs[pos]
    return out


def sdp_min(a):
    n = len(a)
    X = cp.Variable((n, n), symmetric=True)
    prob = cp.Problem(cp.Minimize(cp.quad_form(a, X)), [X >> 0, cp.diag(X) == 1])
    prob.solve(solver=cp.CLARABEL)
    return float(prob.value)


def sdp_L(a, lam):
    n = len(a)
    X = cp.Variable((n, n), symmetric=True)
    prob = cp.Problem(cp.Minimize((1.0 - lam) * cp.quad_form(a, X) - lam),
                      [X >> 0, cp.diag(X) == 1])
    prob.solve(solver=cp.CLARABEL)
    return float(prob.value)


def signs_of(a):
    return np.where(a >= 0, 1.0, -1.0)


# ---------- (C) m(a) = delta^2 and explicit X ----------
rows = []
for trial in range(30):
    n = int(rng.integers(2, 8))
    a = rng.uniform(0.5, 3.0, size=n)
    if trial % 2 == 1:
        a[0] = a[1:].sum() + rng.uniform(0.0, 2.0)  # dominant
    b = np.abs(a)
    S = b.sum()
    bmax = b.max()
    D = 2 * bmax - S
    delta = max(D, 0.0)
    m_sdp = sdp_min(a)
    s = signs_of(a)
    if D >= 0:
        i = int(np.argmax(b))
        u = [(-s[j]) * np.array([1.0, 0.0]) for j in range(n)]
        u[i] = s[i] * np.array([1.0, 0.0])
    else:
        vs = polygon_vectors(b, np.zeros(2))
        u = [s[j] * vs[j] for j in range(n)]
    U = np.array(u)          # (n,2)
    X = U @ U.T              # (n,n), X_ij = u_i . u_j
    diag_ok = np.allclose(np.diag(X), 1.0, atol=1e-12)
    val = float(a @ X @ a)
    rows.append((n, D, delta, m_sdp, val, abs(m_sdp - delta ** 2), diag_ok))

max_m_err = max(r[5] for r in rows)
max_construct_err = max(abs(r[4] - r[2] ** 2) for r in rows)
all_diag = all(r[6] for r in rows)
print("(C) m(a)=delta^2: rows=%d  max|m_sdp-delta^2|=%.3e  max|aXa-delta^2|=%.3e  diag_ok=%s"
      % (len(rows), max_m_err, max_construct_err, all_diag))
print("    dominant rows=%d  non-dominant rows=%d"
      % (sum(1 for r in rows if r[1] >= 0), sum(1 for r in rows if r[1] < 0)))

# ---------- (D) L(lambda) formula for lambda <= 1 vs lambda > 1 ----------
err_le1 = []
err_gt1 = []
for trial in range(12):
    n = int(rng.integers(2, 6))
    a = rng.uniform(0.5, 3.0, size=n)
    m = sdp_min(a)
    M = float(np.abs(a).sum() ** 2)
    for lam in [0.0, 0.3, 0.9, 1.0]:
        L = sdp_L(a, lam)
        err_le1.append(abs(L - ((1 - lam) * m - lam)))
    for lam in [1.5, 2.0, 3.0]:
        L = sdp_L(a, lam)
        err_gt1.append(abs(L - ((1 - lam) * M - lam)))
print("(D) lambda<=1: max|L - ((1-lam)m - lam)| = %.3e" % max(err_le1))
print("(D) lambda>1 : max|L - ((1-lam)M - lam)| = %.3e" % max(err_gt1))

a = np.array([1.0, 1.0])
m = sdp_min(a)
M = float(np.abs(a).sum() ** 2)
lam = 2.0
L = sdp_L(a, lam)
print("(D) demo a=(1,1), lam=2: L=%.6f  naive=(1-lam)m-lam=%.6f  correct=(1-lam)M-lam=%.6f"
      % (L, (1 - lam) * m - lam, (1 - lam) * M - lam))

# ---------- (E) zero-coordinate edge case ----------
a = np.array([0.0, 0.0, 1.0])
s = signs_of(a)
print("(E) a=(0,0,1): signs=%s  all in {-1,1}: %s" % (s, bool(np.all(np.abs(s) == 1))))
print("    m_sdp=%.6f  delta^2=%.6f" % (sdp_min(a), 0.0))
