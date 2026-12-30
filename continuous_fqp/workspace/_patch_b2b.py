"""Apply the three Batch-2 patches to workspace/exp_dinkelbach_ext.py.

(a) tail excludes e0
(b) floor-aware stopping indicator (lambda*-free)
(c) D-hat = max{D(x) : x in argmin_S G_{lam*}} and the sharper floor eps/D-hat
"""

PATH = "workspace/exp_dinkelbach_ext.py"

NEW = '''def run_batch2():
    rows = []
    t0 = time.time()
    n = 3
    eps_list = (1e-8, 1e-6, 1e-4)
    for r in (0.5, 1.0 / 3.0, 1.0 / 6.0):
        inst = make_convex_instance(n, r, 301 + int(round(100 * r)))
        l, u = np.zeros(n), np.ones(n)
        delta, M = denom_bounds(inst, l, u)
        rho = 1.0 - delta / M
        lam_star = lambda_star(inst, l, u)
        lam0 = f_val(inst, np.full(n, 0.5))
        e0 = lam0 - lam_star

        # ---- (c) D-hat = max{ D(x) : x in argmin_S G_{lam*} } -------------
        # (star-star) gives the sharper floor eps/D-hat <= eps/delta.
        Fstar, x_hat = F_val(inst, lam_star, l, u)
        D_hat_lb = D_val(inst, x_hat)          # rigorous lower bound on D-hat
        grid = np.linspace(0.0, 1.0, 41)
        G = np.stack(np.meshgrid(*([grid] * n), indexing="ij"), -1).reshape(-1, n)
        Gv = (np.einsum("ij,jk,ik->i", G, inst["A"], G) + 2.0 * G @ inst["a"]
              + inst["alpha"]
              - lam_star * (np.einsum("ij,jk,ik->i", G, inst["B"], G)
                            + 2.0 * G @ inst["b"] + inst["beta"]))
        Dv = (np.einsum("ij,jk,ik->i", G, inst["B"], G) + 2.0 * G @ inst["b"]
              + inst["beta"])
        zero = Gv <= 1e-10 * (1.0 + abs(lam_star))
        D_hat_grid = float(np.max(Dv[zero])) if zero.any() else D_hat_lb
        D_hat = max(D_hat_lb, D_hat_grid)

        for eps in eps_list:
            rng = np.random.default_rng(4242)
            oracle = (lambda lam, _i=inst, _l=l, _u=u, _e=eps, _r=rng:
                      oracle_eps(_i, lam, _l, _u, _e, _r))
            lam_fin, hist = dinkelbach(inst, lam0, oracle,
                                       max_iter=400, stop_tol=1e-16)
            lams = [lam0] + [h[2] for h in hist]
            errs = [x - lam_star for x in lams]
            eps_acts = [h[4] for h in hist]
            eps_max = max(eps_acts)
            floor_th = eps / delta                 # theorem floor with cap eps
            floor_meas = eps_max / delta           # floor with realised oracle error
            floor_dhat = eps / D_hat               # (star-star) sharper floor
            tol = 1e-13
            bound_ok = all(
                errs[k] <= floor_meas + (rho ** k) * max(e0 - floor_meas, 0.0) + tol
                for k in range(len(errs)))
            _hits = [k for k in range(len(errs)) if errs[k] <= floor_meas + tol]
            k_floor = _hits[0] if _hits else None
            inv_ok = (k_floor is not None) and all(
                errs[k] <= floor_meas + tol for k in range(k_floor, len(errs)))

            # ---- (a) tail must exclude e0 ---------------------------------
            tail = errs[-20:] if len(errs) >= 20 else errs[1:]
            if not tail:
                tail = errs[-1:]
            term_med = float(np.median(tail))
            term_max = float(np.max(tail))
            term_min = float(np.min(tail))

            # ---- (b) floor-aware stopping rule (lambda*-free) -------------
            # G_{lam_k}(x_k) = D(x_k) (lam_{k+1} - lam_k), so
            #   |G_{lam_k}(x_k)| <= eps  <=>  |lam_{k+1} - lam_k| <= eps/D(x_k).
            # Below that scale the oracle error dominates the step and no
            # further decrease of e_k can be certified.
            Gxs = [abs(h[3]) for h in hist]
            _ks = [k for k, g in enumerate(Gxs) if g <= eps]
            k_stop = _ks[0] if _ks else None
            e_at_stop = errs[k_stop + 1] if k_stop is not None else None

            row = dict(n=n, r_target=r, delta=delta, M=M, rho=rho, lam_star=lam_star,
                       eps=eps, eps_max_realised=eps_max, e0=e0,
                       D_hat=D_hat, D_hat_lb=D_hat_lb,
                       floor_theory=floor_th, floor_realised=floor_meas,
                       floor_dhat=floor_dhat,
                       terminal_median=term_med, terminal_max=term_max,
                       terminal_min=term_min,
                       ratio_median_over_theory_floor=term_med / floor_th,
                       ratio_max_over_theory_floor=term_max / floor_th,
                       ratio_median_over_dhat_floor=term_med / floor_dhat,
                       ratio_median_over_realised_floor=(term_med / floor_meas
                                                         if floor_meas > 0 else None),
                       bound_ok=bool(bound_ok), invariant_ok=bool(inv_ok),
                       k_floor=(k_floor if k_floor is not None else -1),
                       k_stop_flooraware=(k_stop if k_stop is not None else -1),
                       e_at_stop=e_at_stop,
                       ratio_e_at_stop_over_theory_floor=(e_at_stop / floor_th
                                                          if e_at_stop is not None else None),
                       ratio_e_at_stop_over_dhat_floor=(e_at_stop / floor_dhat
                                                        if e_at_stop is not None else None),
                       n_iter=len(hist),
                       reached_below_half_floor=bool(term_med <= 0.5 * floor_th))
            rows.append(row)
            print("r=%.4f delta=%.3f eps=%.0e eps_max=%.2e floor=%.2e Dhat=%.3f "
                  "e0=%.3e term_med=%.3e ratio=%.3f ratio_dhat=%.3f k_stop=%s "
                  "inv_ok=%s bound_ok=%s iters=%d"
                  % (r, delta, eps, eps_max, floor_th, D_hat, e0, term_med,
                     row["ratio_median_over_theory_floor"],
                     row["ratio_median_over_dhat_floor"],
                     row["k_stop_flooraware"], inv_ok, bound_ok, len(hist)),
                  flush=True)
    summary = dict(n_runs=len(rows),
                   all_bound_ok=all(x["bound_ok"] for x in rows),
                   all_invariant_ok=all(x["invariant_ok"] for x in rows),
                   ratio_median_range=(min(x["ratio_median_over_theory_floor"] for x in rows),
                                       max(x["ratio_median_over_theory_floor"] for x in rows)),
                   ratio_max_range=(min(x["ratio_max_over_theory_floor"] for x in rows),
                                    max(x["ratio_max_over_theory_floor"] for x in rows)),
                   ratio_median_over_dhat_floor_range=(
                       min(x["ratio_median_over_dhat_floor"] for x in rows),
                       max(x["ratio_median_over_dhat_floor"] for x in rows)),
                   elapsed=time.time() - t0)
    out = dict(rows=rows, summary=summary)
    print("\\nSUMMARY:", json.dumps(summary, indent=1, default=float))
    print("saved:", dump("batch2.json", out))


'''

with open(PATH, "r", encoding="utf-8") as fh:
    src = fh.read()

start = src.index("def run_batch2():")
end = src.index("# batch 3: nonconvex / B not NSD")
# back up to the separator line preceding the batch-3 comment
sep = src.rindex("# ---", start, end)
new_src = src[:start] + NEW + src[sep:]

with open(PATH, "w", encoding="utf-8") as fh:
    fh.write(new_src)

print("patched; old len=%d new len=%d" % (len(src), len(new_src)))
print("checks:",
      "errs[1:]" in new_src,
      "floor_dhat" in new_src,
      "k_stop_flooraware" in new_src)
