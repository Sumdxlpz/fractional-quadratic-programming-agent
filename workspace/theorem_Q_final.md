# Proposition Q — triangle inequalities do not close the certified gap for rank-1 PSD instances

**Status: verified, `verify_overall(scope="final")` passed** (2026-12-28T19:57:37Z;
assumption / computation / logic all `correct`, `repair_targets = []`).

## Setting

n >= 4 integer, a = (1,...,1) in R^n, A = B = a a^T, alpha = 0, beta = 1.
For x in {-1,1}^n:
- num(x) = x^T A x + alpha = (a^T x)^2, den(x) = x^T B x + beta = (a^T x)^2 + 1 > 0,
- f(x) = num(x)/den(x), f* = min_x f(x), r = min_x |a^T x|, d_min = min_x den(x).

Let T be the set of symmetric n x n real matrices X with X >= 0, diag(X) = 1, and for
every triple of pairwise distinct indices i, j, k the four triangle (metric) inequalities

    X_ij + X_jk + X_ik >= -1,   X_ij - X_jk - X_ik >= -1,
   -X_ij + X_jk - X_ik >= -1,  -X_ij - X_jk + X_ik >= -1.

Define m_tri(a) = min{ a^T X a : X in T } and
L_tri(lambda) = min{ tr((A - lambda B) X) + alpha - lambda beta : X in T }.

## Statement

(a) r = 0 if n is even, r = 1 if n is odd; f* = r^2/(1+r^2); d_min = 1 + r^2.
(b) X* := (n/(n-1)) I - (1/(n-1)) J belongs to T and a^T X* a = 0; hence m_tri(a) = 0.
(c) For every real lambda <= 1, L_tri(lambda) = -lambda; in particular L_tri(f*) = -f*.
(d) If n is odd (so n >= 5), then f* = 1/2, d_min = 2, the certified lower bound
    f* + L_tri(f*)/d_min equals 1/4, and the certified gap |L_tri(f*)|/d_min equals
    exactly 1/4 > 0. Hence the triangle-strengthened SDP does not close the certified gap.

## Proof

(a) a^T x = sum_i x_i is a sum of n terms each +-1, so it has the parity of n and lies in
[-n, n]. Even n: n/2 entries +1 and n/2 entries -1 give a^T x = 0, so r = 0. Odd n: a^T x
is odd, so |a^T x| >= 1; (n+1)/2 entries +1 and (n-1)/2 entries -1 give a^T x = 1, so r = 1.
t -> t^2/(t^2+1) is strictly increasing on [0, infinity), so f* = r^2/(1+r^2). Finally
d_min = min_x ((a^T x)^2 + 1) = r^2 + 1.

(b) Diagonal entries of X* are n/(n-1) - 1/(n-1) = 1; off-diagonal entries are -1/(n-1).
X* = (n/(n-1)) (I - (1/n) J), and I - (1/n) J is the orthogonal projection onto the
hyperplane orthogonal to the all-ones vector, hence X* >= 0. Also
a^T X* a = 1^T X* 1 = (n/(n-1)) n - (1/(n-1)) n^2 = 0.
Triangle inequalities: for distinct i, j, k all three entries equal -1/(n-1), so
  X*_ij + X*_jk + X*_ik = -3/(n-1) >= -1  (equivalent to n >= 4),
  X*_ij - X*_jk - X*_ik = 1/(n-1) >= -1,
and the other two are the same by symmetry. Hence X* in T. Since X >= 0 implies
a^T X a >= 0, and a^T X* a = 0 with X* in T, m_tri(a) = 0.

(c) tr((A - lambda B) X) + alpha - lambda beta = (1 - lambda) a^T X a - lambda. For
lambda <= 1, 1 - lambda >= 0, so minimizing over T gives
L_tri(lambda) = (1 - lambda) m_tri(a) - lambda = -lambda. Since f* <= 1/2 < 1, take
lambda = f*: L_tri(f*) = -f*.

(d) n odd => n >= 5, r = 1, f* = 1/2, d_min = 2. Every rank-one matrix x x^T (x in
{-1,1}^n) lies in T, so T contains the feasible set of the Shor relaxation and hence
L_tri <= F; the argument of Theorem A therefore applies verbatim and gives
f* >= lambda + L_tri(lambda)/d_min whenever L_tri(lambda) < 0. At lambda = f*,
L_tri(f*) = -1/2 < 0, so f* >= 1/2 - (1/2)/2 = 1/4, and the certified gap is
|L_tri(f*)|/d_min = (1/2)/2 = 1/4 > 0. QED

## Numerical evidence (all returncode 0)

- `workspace/run_tri_witness.py` -> `results_tri_witness.json`: n = 5, 7, 9, 11 with
  a = ones: min eigenvalue of X* >= -1.67e-16, diag error 0, a^T X* a = 0 (|.| <= 4.2e-16),
  worst triangle slack = -3/(n-1) (-0.75, -0.5, -0.375, -0.3), r = 1, gap = 0.25 in all
  four cases; even n = 4, 6, 8 give r = 0.
- `workspace/run_tri_followup.py` -> `results_tri_followup.json`:
  Part B: a = ones, n = 5, 7, 9: m_shor ~ 1e-9 (i.e. 0), m_tri ~ 1e-9 (i.e. 0),
  gap_tri = 0.24999999992; even n = 4, 6, 8, 10: r = 0, gap_tri ~ 0.
  Part A: the earlier F4 n=8 s=3 anomaly (L_tri = 1.02e-06 > F = -8.5e-14) is a solver
  artifact: CLARABEL (default and tightened) returns status `optimal_inaccurate` with the
  same value, while SCS at eps = 1e-9 returns `optimal` with L_tri = -8.86e-10 <= F.
  Part C: triangle SDP timing n = 10 / 12 / 14: 0.23 s / 0.43 s / 0.73 s versus
  0.005 s / 0.005 s / 0.006 s for the plain Shor SDP (ratio 43x / 85x / 124x).

## Consequence

The certified gap of Theorem A is closed by triangle inequalities on generic instances
(7/8 rows of `results_cert_gap_improve.json`, gap 1e-8..1e-7), but **not** on rank-1 PSD
(number-partitioning) instances: there the gap stays exactly 1/4 for a = ones with n odd.
This matches Proposition P (Shor exact iff a has a dominant coordinate) and shows that
the obstruction is structural, not a matter of adding a few valid inequalities.
