# Proposition S — final (verify_overall scope="final" PASSED)

Verified: 2026-12-28T20:54:34Z, overall_verdict = correct
(assumption 0.95 / computation 0.99 / logic 0.99, repair_targets = [])

## Part (i) — the negative-semidefiniteness hypothesis of Proposition R Part I is NOT necessary

Setting: n = 3, d = 2, M = [[1,1,0],[1,1,1]] (rows m1 = (1,1,0), m2 = (1,1,1)),
D_A = diag(1,-1), D_B = diag(1,0), alpha = 0, beta = 1,
A = M^T D_A M, B = M^T D_B M,
num(x) = x^T A x + alpha, den(x) = x^T B x + beta, f(x) = num(x)/den(x),
f* = min_{x in {-1,1}^3} f(x), G_lambda(x) = num(x) - lambda*den(x),
Y = {Mx}, Z = conv(Y), V(Z) = vertices of Z, Q = D_A - f* D_B, q(y) = y^T Q y.

(a) rank(A) = 2, rank(B) = 1, A_ii <= 0 (A = [[0,0,-1],[0,0,-1],[-1,-1,-1]]),
    B_ii >= 0 (B = [[1,1,0],[1,1,0],[0,0,0]]), den(x) = (x1+x2)^2 + 1 >= 1.
(b) f* = -1.  [a := x1+x2 in {-2,0,2}, b := a+x3; f = (a^2-b^2)/(a^2+1).]
(c) Q = diag(2,-1) is indefinite: e1^T Q e1 = 2 > 0 > -1 = e2^T Q e2.
(d) V(Z) = {(2,1),(2,3),(-2,-1),(-2,-3)}; (0,1) = ½(2,3)+½(-2,-1) and
    (0,-1) = ½(2,1)+½(-2,-3) lie on edges.
(e) min_x G_{f*}(x) = 0 and min{G_{f*}(x) : Mx in V(Z)} = 0.
    [G_{f*}(x) = 2a^2 - b^2 + 1; values on Y: 8, 0, 8, 0, 0, 0.]
(f) min_{y in Z} q(y) = -2, attained exactly at (-1,-2) and (1,2), both in the
    relative interior of edges of Z, neither a vertex; min_{v in V(Z)} q(v) = -1.
    [edge [p1,p4]: q = 7 - 24t + 16t^2, min -2 at t = 3/4;
     edge [p2,p3]: q = -1 - 8t + 16t^2, min -2 at t = 1/4;
     edges [p1,p2], [p3,p4]: q = 8 - s^2 >= -1; interior critical point y = 0, q = 0.]

Consequence: Q indefinite yet min_x G_{f*}(x) = min{G_{f*}(x) : Mx in V(Z)} = 0.
Hence D'_A - f'* D'_B <= 0 is sufficient but NOT necessary for the conclusion of
Proposition R Part I.

## Part (ii) — exact restart-success formula

Let n >= 1, f : {-1,1}^n -> R with nonempty argmin S*, LS : {-1,1}^n -> {-1,1}^n
deterministic, p1 = |{x : LS(x) in S*}| / 2^n. For i.i.d. uniform x^(1),...,x^(R):

    P(exists k <= R : LS(x^(k)) in S*) = 1 - (1 - p1)^R.

If LS is the greedy local search (moves only to a strictly improving neighbour),
then LS(x*) = x* for every x* in S*, hence p1 >= |S*|/2^n > 0.

## Numerical support
- workspace/verify_lemma_s_necessity.py -> results_lemma_s_necessity.json
  (exact rational arithmetic; ALL checks as stated; random scan n=4, d=2:
   Q indefinite 364/364, vertex enumeration exact 293/364 = 80.5%).
- workspace/run_restart_theory.py -> results_restart_theory.json
  (p1 by exhaustive 2^n enumeration; max |predicted - observed| = 0.1916,
   mean = 0.0250 over 20-trial nested restarts).
