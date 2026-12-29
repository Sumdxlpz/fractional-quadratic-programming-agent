# Proposition T — final (verify_overall scope="final", passed 2026-12-28T22:00:21Z)

overall_verdict = correct; assumption (0.98) / computation (1.00) / logic (0.99) all correct; repair_targets = [].

## Statement

Let n >= 5 be odd. Let 1 denote the all-ones vector in R^n and e_1, e_2 the first two
standard basis vectors. Define the symmetric n x n matrices

    A = 1 1^T - e_1 e_1^T,      B = 1 1^T + e_2 e_2^T,      alpha = 0, beta = 1.

For x in {-1,1}^n put num(x) = x^T A x + alpha, den(x) = x^T B x + beta,
f(x) = num(x)/den(x), f* = min_x f(x), d_min = min_x den(x),
F(lambda) = min_x (num(x) - lambda den(x)).

Let T be the set of symmetric n x n matrices X with X >= 0 (PSD), diag(X) = 1, and, for all
pairwise distinct i, j, k, the four triangle inequalities

    X_ij + X_jk + X_ik >= -1,  X_ij - X_jk - X_ik >= -1,
   -X_ij + X_jk - X_ik >= -1, -X_ij - X_jk + X_ik >= -1.

L_tri(lambda) = min{ tr((A - lambda B) X) + alpha - lambda beta : X in T },
L_shor(lambda) = min{ tr((A - lambda B) X) + alpha - lambda beta : X symmetric, X >= 0, diag X = 1 }.

Then:
(a) rank(A) = rank(B) = 2;
(b) with s = sum_i x_i: num(x) = s^2 - 1, den(x) = s^2 + 2; hence den >= 3, d_min = 3,
    num >= 0, f* = 0;
(c) F(f*) = 0;
(d) L_tri(f*) = -1 and L_shor(f*) = -1;
(e) certified gap |L_tri(f*)| / d_min = 1/3 > 0, so the triangle-strengthened Shor
    relaxation does not close the certified gap on this instance.

## Proof

(a) A = 1 1^T - e_1 e_1^T has rank <= 2; row 1 - row 2 = -e_1^T != 0 gives rank >= 2.
    B = 1 1^T + e_2 e_2^T has rank <= 2; row 2 - row 1 = e_2^T != 0 gives rank >= 2.

(b) x_i^2 = 1 gives x^T(1 1^T)x = s^2, x^T e_1 e_1^T x = 1, x^T e_2 e_2^T x = 1, so
    num = s^2 - 1 and den = s^2 + 2. n odd => s odd => |s| >= 1 => s^2 >= 1 => den >= 3,
    num >= 0. s = 1 is attained ((n+1)/2 entries +1, (n-1)/2 entries -1), giving den = 3,
    num = 0. Hence d_min = 3 and f* = 0.

(c) F(f*) = min_x num(x) = min_x (s^2 - 1) = 0.

(d) Upper bound: P = I - (1/n) 1 1^T is symmetric and P^2 = P (orthogonal projection onto
    span{1}), so P >= 0; X* = (n/(n-1)) P >= 0, diag(X*) = (n/(n-1))(1 - 1/n) = 1.
    For i != j, X*_ij = -1/(n-1), so the four triangle left-hand sides are -3/(n-1) and
    +1/(n-1); since n >= 4, -3/(n-1) >= -1 and 1/(n-1) >= -1. So X* in T.
    Objective: tr((A - f* B) X*) + alpha - f* beta = tr(A X*) = 1^T X* 1 - X*_11
    = (n/(n-1)) 1^T P 1 - 1 = 0 - 1 = -1 (as P 1 = 0). Hence L_tri(f*) <= -1.
    Lower bound: for any X >= 0 with diag(X) = 1, tr(A X) = 1^T X 1 - 1 >= -1. With
    f* = 0, alpha = 0, beta = 1 the objective is tr(A X), so L_tri(f*) >= -1.
    Hence L_tri(f*) = -1; the same bounds apply to the larger Shor feasible set, so
    L_shor(f*) = -1.

(e) |L_tri(f*)| / d_min = 1/3 > 0 with F(f*) = 0. QED

## Numerical confirmation (exact rational arithmetic)

workspace/verify_tri_f5_theorem.py -> workspace/results_tri_f5_theorem.json

    n=5  f*=0 d_min=3 F(f*)=0 rankA=2 rankB=2
         witness diag_ok=True tri_ok=True worst_tri=-3/4 psd_ok=True obj=-1 gap_lb=1/3
    n=7  ... worst_tri=-1/2 ... obj=-1 gap_lb=1/3
    n=9  ... worst_tri=-3/8 ... obj=-1 gap_lb=1/3
    SDP (CLARABEL) n=5,7,9: L_shor = L_tri = -1.000000, gap = 0.333333, status optimal

## Scope note

This instance has A_11 = 0 and A_ii = 1 for i >= 2, so it violates A_ii <= 0 of
arXiv:2411.09190 Theorem 2.9 and lies outside that paper's polynomially solvable class.
Proposition T is therefore NOT a counterexample to that paper; it is the rigorous
counterpart of the numerical observation that the triangle-strengthened SDP fails to
close the certified gap on the F5 family (rank(A) = rank(B) = 2).
