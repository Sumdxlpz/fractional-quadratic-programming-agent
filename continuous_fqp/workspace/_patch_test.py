"""Append the two floor-sharpness cases to workspace/test_qp_solver.py."""

PATH = "workspace/test_qp_solver.py"
src = open(PATH, "r", encoding="utf-8").read()

MARKER = 'if __name__ == "__main__":'
assert MARKER in src, "main block not found"
head = src.split(MARKER)[0]

NEW_FUNCS = '''
# ---------------------------------------------------------------------------
# Floor-sharpness tests for the inexact (eps-oracle) Dinkelbach iteration.
#
# Verified intermediate result (star-star): with an eps-oracle,
#     G_{lam_k}(x_k) <= F(lam_k) + eps,
# the error e_k = lam_k - lam* satisfies
#     e_{k+1} - eps/D_hat <= (e_k - eps/D_hat) * (1 - D_hat/d_k),
# where D_hat = max{D(x) : x in X*}.  Hence the floor is eps/D_hat, which can
# be strictly smaller than the coarse floor eps/delta.
#
# Case A: N(x) = x,     D(x) = 1 + x on [0,1].  lam* = 0,   delta = 1, D_hat = 1.
#         floor = eps/D_hat = eps = eps/delta  (the two floors coincide).
# Case B: N(x) = 2 - x, D(x) = 1 + x on [0,1].  lam* = 1/2, delta = 1, D_hat = 2.
#         floor = eps/D_hat = eps/2 < eps = eps/delta  (strict sharpness).
# ---------------------------------------------------------------------------


def _eps_oracle_1d(a, b, lam, eps):
    """1-D eps-oracle for an affine G_lam (A = B = 0).

    G_lam(x) = 2(a - lam b) x + (alpha - lam beta) is affine on [0,1] with
    slope s = 2(a - lam b).  The exact minimizer is x* = 0 if s > 0 else 1;
    returning x = x* + eps/s gives G_lam(x) = F(lam) + eps exactly.
    """
    s = 2.0 * (a - lam * b)
    x_star = 0.0 if s > 0.0 else 1.0
    return x_star + eps / s


def run_floor_sharpness_test(kind, eps=1e-6, n_iter=400, verbose=True):
    """Check that the eps-oracle floor is eps/D_hat and that (star-star) holds."""
    if kind == "A":
        A = np.zeros((1, 1)); a = np.array([0.5]); alpha = 0.0
        B = np.zeros((1, 1)); b = np.array([0.5]); beta = 1.0
        lam_star, D_hat = 0.0, 1.0
    elif kind == "B":
        A = np.zeros((1, 1)); a = np.array([-0.5]); alpha = 2.0
        B = np.zeros((1, 1)); b = np.array([0.5]); beta = 1.0
        lam_star, D_hat = 0.5, 2.0
    else:
        raise ValueError(kind)

    lower = np.zeros(1)
    upper = np.ones(1)
    delta, M = 1.0, 2.0

    # independent check of lambda* via the exact Dinkelbach solver
    lam_exact, x_exact, _ = dinkelbach_box(A, B, a, b, alpha, beta, lower, upper)
    assert abs(lam_exact - lam_star) < 1e-9, (
        f"case {kind}: exact Dinkelbach gave {lam_exact:.12f}, expected {lam_star}")

    # eps-oracle iteration
    lam = float(frac_obj(np.array([0.5]), A, a, alpha, B, b, beta))
    errs, dks = [], []
    for _ in range(n_iter):
        x = _eps_oracle_1d(a[0], b[0], lam, eps)
        x = min(max(x, 0.0), 1.0)
        d = float(x @ B @ x + 2.0 * b @ x + beta)
        lam_next = float(frac_obj(np.array([x]), A, a, alpha, B, b, beta))
        errs.append(lam - lam_star)
        dks.append(d)
        lam = lam_next
    errs.append(lam - lam_star)

    floor_dhat = eps / D_hat
    floor_delta = eps / delta
    e_inf = errs[-1]

    # (star-star): e_{k+1} - eps/D_hat <= (e_k - eps/D_hat)(1 - D_hat/d_k)
    bound_ok = all(
        errs[k + 1] - floor_dhat
        <= (errs[k] - floor_dhat) * (1.0 - D_hat / dks[k]) + 1e-14
        for k in range(len(dks))
    )

    if verbose:
        print(f"FLOOR-SHARPNESS TEST {kind}")
        print(f"  eps={eps:.1e}, delta={delta}, M={M}, D_hat={D_hat}")
        print(f"  lambda*={lam_star} (exact Dinkelbach: {lam_exact:.12f})")
        print(f"  floor eps/D_hat={floor_dhat:.6e}, coarse eps/delta={floor_delta:.6e}")
        print(f"  e_inf={e_inf:.6e}, e_inf/(eps/D_hat)={e_inf / floor_dhat:.6f}")
        print(f"  (star-star) bound satisfied: {bound_ok}")

    return {
        "kind": kind, "eps": eps, "lam_star": lam_star, "D_hat": D_hat,
        "delta": delta, "floor_dhat": floor_dhat, "floor_delta": floor_delta,
        "e_inf": e_inf, "ratio": e_inf / floor_dhat, "bound_ok": bound_ok,
    }


'''

NEW_MAIN = '''if __name__ == "__main__":
    box = run_box_test(verbose=True)
    simplex = run_simplex_test(verbose=True)

    assert box["rate_ok"], "box rate bound violated"
    assert simplex["rate_ok"], "simplex rate bound violated"
    assert box["agree"] < REF_TOL, f"box final agreement {box['agree']:.3e} >= {REF_TOL}"
    assert simplex["agree"] < REF_TOL, f"simplex final agreement {simplex['agree']:.3e} >= {REF_TOL}"

    fa = run_floor_sharpness_test("A", eps=1e-6, verbose=True)
    fb = run_floor_sharpness_test("B", eps=1e-6, verbose=True)

    # both floors are attained: e_inf -> eps/D_hat
    assert abs(fa["ratio"] - 1.0) < 1e-3, f"case A floor not attained: ratio={fa['ratio']:.6f}"
    assert abs(fb["ratio"] - 1.0) < 1e-3, f"case B floor not attained: ratio={fb['ratio']:.6f}"
    # case B: the D_hat-floor is strictly sharper than the coarse delta-floor
    assert fb["e_inf"] < 0.75 * fb["floor_delta"], (
        f"case B: e_inf={fb['e_inf']:.3e} not below 0.75*eps/delta="
        f"{0.75 * fb['floor_delta']:.3e}")
    # (star-star) holds along both trajectories
    assert fa["bound_ok"], "case A: (star-star) bound violated"
    assert fb["bound_ok"], "case B: (star-star) bound violated"

    print("ALL NUMERICAL CHECKS PASSED")
'''

new_src = head + NEW_FUNCS + NEW_MAIN
open(PATH, "w", encoding="utf-8").write(new_src)
print("patched test_qp_solver.py; old len=%d new len=%d" % (len(src), len(new_src)))
for needle in ["_eps_oracle_1d", "run_floor_sharpness_test", "floor_dhat", "star-star"]:
    print("has", repr(needle), "->", needle in new_src)
