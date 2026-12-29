# Notes on arXiv:2411.09190 (Meijia Yang, Yong Xia, 2024)

Source text read in full: references/notes/arxiv_2411.09190v1.txt (13 pages).
Title: "A polynomially solvable case of unconstrained (-1,1)-quadratic fractional optimization".

## What the paper actually states

- Problem (P): min (x^T A x + alpha)/(x^T B x + beta), x in {-1,1}^n, A, B symmetric,
  x^T B x + beta > 0 for all x, optimal value delta*.
- WLOG delta* >= 0 by adding gamma > 0 to the objective: A -> A + gamma B, alpha -> alpha + gamma beta.
- Parametric function f(delta) = min_x { x^T A x + alpha - delta (x^T B x + beta) }:
  concave, strictly decreasing, piecewise linear, f(delta*) = 0. This is exactly F(lambda)
  of our Theorem A.
- Classical Newton-Dinkelbach: delta_{i+1} = delta_i - f(delta_i)/g_i with g_i in df(delta_i);
  substituting g_i = -x_i^T Btilde x_i (Btilde = B + (beta/n) I) gives delta_{i+1} = f(x_i),
  identical to our Dinkelbach update lambda_{k+1} = f(x_k). Lemma 2.1: delta_i decreasing,
  f(delta_i) increasing (matches our observed non-increasing lambda_k).
- Algorithm 1 (look-ahead Newton): delta' = 2 delta - delta^{(i)}; accept if f(delta') < 0 and g' < 0.
  Lemma 2.4: Bregman divergence D_f(delta*, delta_i) < (1/2) D_f(delta*, delta_{i-2}).
  Theorem 2.8: O(n^2 log n) iterations (via Lemma 2.7, an n^2-dimensional Radzik-type lemma).
- Theorem 2.9: rank(A) <= r_a, rank(B) <= r_b, A_ii <= 0, B_ii >= 0, delta_bar >= 0
  => (A - delta_bar B)_ii <= 0 and rank(A - delta_bar B) <= r_a + r_b, so the inner QP(delta_bar)
  is solved in O(n^{r_a + r_b - 1} log n) by Ben-Ameur-Neto Proposition 1.1.
- Theorem 2.10: A has O(log n) positive diagonal entries, B has O(log n) negative diagonal
  entries => O(n^{r_a + r_b} log n).
- Theorem 2.11 / 2.12: (P) solvable in O(n^{r_a + r_b + 1} log^2 n) and O(n^{r_a + r_b + 2} log^2 n).
- Footnote 1: the authors note that "rank(Q) = 1 => (QP) polynomially solvable" is NOT always
  true, because the partition problem (Q = a a^T) is NP-hard.

## Cross-checks against our results

1. F1 (A = B = a a^T): rank condition holds (r_a = r_b = 1) but A_ii = a_i^2 > 0 violates
   A_ii <= 0 => outside the paper's hypotheses, NOT a counterexample. Consistent with
   Footnote 1 and with our Proposition P (rank-1 PSD Shor relaxation exact iff a has a
   dominant coordinate).
2. F2 (A = -a a^T, B = a a^T): satisfies ALL paper hypotheses (r_a = r_b = 1, A_ii = -a_i^2 <= 0,
   B_ii = a_i^2 >= 0). Our measurements: sign_a_optimal = True, ones_optimal = True,
   L(f*) ~ 0 (Shor exact) for n = 6, 8, 10 (6/6) and n = 12, 14 (4/4) => consistent with the paper.
   Note F2 has delta* < 0; the WLOG shift with gamma in [max_x f_abs, 1] keeps A'_ii <= 0,
   so F2 does lie inside the paper's framework.
3. F4 (diagonal sign only, full rank): diagonal sign holds but rank(A) = rank(B) = n, so the
   fixed r_a, r_b hypothesis fails => outside the paper's class.
4. F5 (rank(A) = rank(B) = 2): A = U diag(1,-1) U^T has diagonal entries u_{i1}^2 - u_{i2}^2 of
   both signs => violates A_ii <= 0 => outside the paper's class. This explains why the
   triangle-strengthened SDP fails to close the gap on F5 (Proposition T).
5. Our symbol-condition lemma (intermediate-verified) concerns OFF-diagonal signs
   (A_ij <= 0, B_ij >= 0 for i != j); the paper's condition is on DIAGONAL signs. No conflict.
6. Proposition R (final-verified): on the T1 family (which satisfies all paper hypotheses),
   the naive inner reconstruction "enumerate the vertices of the zonotope Z = conv{Mx}"
   misses the inner minimiser (gap 100; restricted Dinkelbach converges to -5/2 instead of -25/2).
   This is NOT a counterexample to the paper: the paper's inner solver is the Ben-Ameur-Neto
   recursion (Proposition 1.1), not vertex enumeration.
7. Proposition Q (final-verified): for a = ones and n odd, the triangle-strengthened SDP has
   certified gap exactly 1/4. That instance is rank-1 PSD with A_ii > 0, again outside the
   paper's hypotheses.

## Two textual observations (reading only; not formally verified, not used as conclusions)

(a) The WLOG shift A -> A + gamma B does not preserve A_ii <= 0 in general: A'_ii = A_ii + gamma B_ii.
    Explicit example: n = 2, A = diag(-1,-1), B = diag(10,10), alpha = -5, beta = 1 gives
    f(x) = (-2-5)/(20+1) = -1/3 for all x, so f* = -1/3 < 0; delta* >= 0 needs gamma >= 1/3,
    while A'_ii <= 0 needs gamma <= 1/10. No gamma satisfies both.
    Random scan (n = 4, 4000 instances with f* < 0): 4000/4000 have no such gamma.
    So the step "delta_bar >= 0 and (A - delta_bar B)_ii <= 0" in the proof of Theorem 2.9
    needs an extra argument when delta* < 0.
(b) Footnote 1 writes "rank(Q) = 1, Q <= 0, (QP) is NP-hard ... wherein Q = a a^T". But a a^T is
    PSD (eigenvalue ||a||^2 >= 0), not NSD; and rank-1 NSD Q = -a a^T is trivially solved by
    x = sign(a). The symbol should be Q >= 0. Verified numerically: a a^T is PSD (200/200),
    -a a^T trivially solvable by sign(a).
