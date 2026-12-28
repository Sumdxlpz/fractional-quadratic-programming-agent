"""Exact verification of the Proposition: zonotope-vertex enumeration fails
even under the paper's hypotheses (rank(A)=rank(B)=1, A_ii<=0, B_ii>=0).

Instance: n=4, u=(3,0,2,0), v=(0,2,2,-3), A=-uu^T, B=vv^T, alpha=0, beta=1.
Everything below is exact rational arithmetic (fractions.Fraction).

Checks
  (a) rank(A)=rank(B)=1, A_ii=-u_i^2<=0, B_ii=v_i^2>=0, den(x)=(v.x)^2+1>=1>0
  (b) f* = -25/2, minimisers exactly {+-(1,1,1,1)}
  (c) V(Z) = {(5,7),(5,-3),(1,-7),(-5,-7),(-5,3),(-1,7)}  (6 vertices)
  (d) y* = M x* = (-5,-1) is not in V(Z)
  (e) min_x G_{f*}(x) = 0,  min_{x: Mx in V(Z)} G_{f*}(x) = 100
  (f) restricted Dinkelbach (candidates = vertex-image x) converges to -5/2,
      whereas the true optimum is -25/2 (gap 10); the trajectory starts at
      lambda_0 = f(1,1,1,1) = -25/2 (the true optimum) and moves AWAY to -5/2.

Outputs workspace/results_zonotope_prop.json
"""
import itertools
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))

U = [F(3), F(0), F(2), F(0)]
V = [F(0), F(2), F(2), F(-3)]
N = 4


def all_x():
    return [tuple(t) for t in itertools.product((1, -1), repeat=N)]


def dot(a, x):
    return sum(ai * F(xi) for ai, xi in zip(a, x))


def f_of(x):
    ux = dot(U, x)
    vx = dot(V, x)
    return -(ux * ux) / (vx * vx + 1)


def G_of(x, lam):
    ux = dot(U, x)
    vx = dot(V, x)
    return -(ux * ux) - lam * (vx * vx + 1)


def vertices_of_Z():
    """Exact vertex set of Z = {sum_k t_k m_k : t in [-1,1]^4}, m_k=(u_k,v_k).

    The arrangement of the lines {m_k . c = 0} in the c-plane has 3 distinct
    lines here (c1=0, c2=0, c1+c2=0), giving 6 cells; the maximiser of c.y over
    Z is y(c) = sum_k sign(m_k.c) m_k, constant on each cell.  We sample one
    rational direction in each cell (all four inner products nonzero).
    """
    m = [(U[k], V[k]) for k in range(N)]
    verts = set()
    dirs = [(1, 2), (2, 1), (1, -2), (2, -1),
            (-1, 2), (-2, 1), (-1, -2), (-2, -1)]
    for a, b in dirs:
        s = [a * mk[0] + b * mk[1] for mk in m]
        assert all(t != 0 for t in s), (a, b, s)
        y = (sum((1 if t > 0 else -1) * mk[0] for t, mk in zip(s, m)),
             sum((1 if t > 0 else -1) * mk[1] for t, mk in zip(s, m)))
        verts.add(y)
    return verts


def main():
    X = all_x()
    # (a)
    A_diag = [-t * t for t in U]
    B_diag = [t * t for t in V]
    den = [dot(V, x) ** 2 + 1 for x in X]
    a_ok = (all(t <= 0 for t in A_diag) and all(t >= 0 for t in B_diag)
            and min(den) >= 1)
    # (b)
    fvals = [f_of(x) for x in X]
    f_star = min(fvals)
    minimisers = sorted([list(x) for x, fv in zip(X, fvals) if fv == f_star])
    b_ok = (f_star == F(-25, 2)
            and minimisers == [[-1, -1, -1, -1], [1, 1, 1, 1]])
    # (c)
    verts = vertices_of_Z()
    expected = {(F(5), F(7)), (F(5), F(-3)), (F(1), F(-7)),
                (F(-5), F(-7)), (F(-5), F(3)), (F(-1), F(7))}
    c_ok = (verts == expected and len(verts) == 6)
    # (d)
    x_star = (-1, -1, -1, -1)
    y_star = (dot(U, x_star), dot(V, x_star))
    d_ok = (y_star == (F(-5), F(-1)) and y_star not in verts)
    # (e)
    g_exact = min(G_of(x, f_star) for x in X)
    vertex_image_x = [x for x in X if (dot(U, x), dot(V, x)) in verts]
    g_vertex = min(G_of(x, f_star) for x in vertex_image_x)
    e_ok = (g_exact == 0 and g_vertex == 100)
    # (f) restricted Dinkelbach
    lam = f_of((1, 1, 1, 1))
    traj = [lam]
    for _ in range(50):
        x_new = min(vertex_image_x, key=lambda x: G_of(x, lam))
        lam_new = f_of(x_new)
        traj.append(lam_new)
        if lam_new == lam:
            break
        lam = lam_new
    f_restricted = min(f_of(x) for x in vertex_image_x)
    f_ok = (f_restricted == F(-5, 2) and f_star == F(-25, 2)
            and f_restricted - f_star == F(10))

    rows = []
    for x in vertex_image_x:
        rows.append(dict(x=list(x), y=[str(dot(U, x)), str(dot(V, x))],
                         f=str(f_of(x)), G_at_fstar=str(G_of(x, f_star))))
    rows.sort(key=lambda r: r["f"])

    res = dict(
        a_ok=a_ok, b_ok=b_ok, c_ok=c_ok, d_ok=d_ok, e_ok=e_ok, f_ok=f_ok,
        A_diag=[str(t) for t in A_diag], B_diag=[str(t) for t in B_diag],
        den_min=str(min(den)),
        f_star=str(f_star), minimisers=minimisers,
        vertices=sorted([[str(p[0]), str(p[1])] for p in verts]),
        y_star=[str(y_star[0]), str(y_star[1])],
        g_exact=str(g_exact), g_vertex=str(g_vertex),
        vertex_image_x=rows,
        f_restricted=str(f_restricted),
        restricted_gap=str(f_restricted - f_star),
        restricted_dinkelbach_traj=[str(t) for t in traj],
        ALL_OK=all([a_ok, b_ok, c_ok, d_ok, e_ok, f_ok]),
    )
    for k in ("a_ok", "b_ok", "c_ok", "d_ok", "e_ok", "f_ok", "ALL_OK"):
        print("%-8s %s" % (k, res[k]))
    print("f* =", res["f_star"], " minimisers =", res["minimisers"])
    print("V(Z) =", res["vertices"])
    print("y* =", res["y_star"])
    print("g_exact =", res["g_exact"], " g_vertex =", res["g_vertex"])
    print("f_restricted =", res["f_restricted"],
          " restricted_gap =", res["restricted_gap"],
          " traj =", res["restricted_dinkelbach_traj"])
    print("vertex-image x (sorted by f):")
    for r in rows:
        print("   x=%s y=%s f=%s G(f*)=%s"
              % (r["x"], r["y"], r["f"], r["G_at_fstar"]))
    path = os.path.join(HERE, "results_zonotope_prop.json")
    with open(path, "w") as fh:
        json.dump(res, fh, indent=1)
    print("saved", path)


if __name__ == "__main__":
    main()
