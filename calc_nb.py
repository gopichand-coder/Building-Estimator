import pandas as pd


def calc_notebook_estimate(d):
    tot_cl = float(d["tot_cl"])
    n_t = int(d["n_t"])
    n_x = int(d.get("n_x", 0))
    bL, bB = float(d["bldg_L"]), float(d["bldg_B"])
    ot = float(d["outer_t"])
    fa = float(d["floor_area"])

    trench_w, exc_d, pcc_d = float(d["trench_w"]), float(d["exc_depth"]), float(d["pcc_d"])
    f1w, f1d = float(d["f1_w"]), float(d["f1_d"])
    f2w, f2d = float(d.get("f2_w", 0.0)), float(d.get("f2_d", 0.0))
    f3w, f3d = float(d.get("f3_w", 0.0)), float(d.get("f3_d", 0.0))
    pl_w, pl_h = float(d["plinth_w"]), float(d["plinth_h"])
    sh, sd = float(d["super_h"]), float(d["slab_d"])
    pt, prh = float(d["parapet_t"]), float(d["parapet_h"])

    nd, dw, dh = int(d["n_doors"]), float(d["door_w"]), float(d["door_h"])
    nw, ww, wh = int(d["n_windows"]), float(d["win_w"]), float(d["win_h"])
    nw1, w1w, w1h = int(d.get("n_w1", 0)), float(d.get("w1_w", 1.2)), float(d.get("w1_h", 0.6))
    in_p = float(d.get("inner_perim", 0.0)) or max(1.0, round(tot_cl - 4 * ot, 2))

    # Master Centre Line formula: L_eff = Sigma L_c/c - (n_T/2)*B - n_X*B
    leff = lambda B: max(0.0, round(tot_cl - (n_t / 2.0) * B - n_x * B, 2))

    rows = []
    def add(sn, desc, nos, L, B, D, qty, total="", unit=""):
        rows.append({
            "S.No": sn,
            "Description of item": desc,
            "NOS": nos,
            "Length (L) m": L,
            "Breadth (B) m": B,
            "Depth (D/H) m": D,
            "Quantity (Qty)": round(qty, 2) if isinstance(qty, (int, float)) else qty,
            "Total Quantity": total,
            "Units": unit,
        })

    L1 = leff(trench_w)
    ew = L1 * trench_w * exc_d
    add("1.", "Earth work Excavation", 1, L1, trench_w, exc_d, ew, f"{ew:.2f}", "m³")

    pcc = L1 * trench_w * pcc_d
    add("2.", "CC (1:5:10) Bed for foundation", 1, L1, trench_w, pcc_d, pcc, f"{pcc:.2f}", "m³")

    steps = [("1st footing", f1w, f1d), ("2nd footing", f2w, f2d), ("3rd footing", f3w, f3d)]
    active = [(lbl, w, dp) for lbl, w, dp in steps if w > 0 and dp > 0]
    rr_tot = sum(leff(w) * w * dp for _, w, dp in active)
    for idx, (lbl, w, dp) in enumerate(active):
        Ls = leff(w)
        q = Ls * w * dp
        is_last = idx == len(active) - 1
        sn = "3." if idx == 0 else ""
        desc = f"RR masonry with cm (1:4) for {lbl}" if idx == 0 else f"for {lbl}"
        add(sn, desc, 1, Ls, w, dp, q, f"{rr_tot:.2f}" if is_last else "", "m³")

    L4 = leff(pl_w)
    pl_bm = L4 * pl_w * pl_h
    add("4.", "BM with cm (1:5) for Basement with sand filling", 1, L4, pl_w, pl_h, pl_bm, f"{pl_bm:.2f}", "m³")

    L5 = leff(ot)
    sup_g = L5 * ot * sh
    d_v = -nd * dw * ot * dh
    w_v = -nw * ww * ot * wh
    w1_v = -nw1 * w1w * ot * w1h
    sup_net = max(0.0, sup_g + d_v + w_v + w1_v)
    add("5.", "Brick Masonry with cm (1:5) for SuperStructure", 1, L5, ot, sh, sup_g, "", "m³")
    add("", "Deductions for openings — Door (D)", nd, dw, ot, dh, d_v, "", "m³")
    if nw > 0:
        add("", "Windows (W)", nw, ww, ot, wh, w_v, "", "m³")
    if nw1 > 0:
        add("", "Window (W1)", nw1, w1w, ot, w1h, w1_v, "", "m³")
    rows[-1]["Total Quantity"] = f"{sup_net:.2f}"

    rcc = bL * bB * sd
    add("6.", f"RCC (1:1.5:3) Slab with {int(round(sd*1000))}mm thickness", 1, bL, bB, sd, rcc, f"{rcc:.2f}", "m³")

    par_L = round(2 * ((bL - pt) + (bB - pt)), 2) if (pt > 0 and prh > 0) else 0.0
    par_v = par_L * pt * prh
    add("7.", "Brick Masonry with cm (1:6) for parapet wall", 1, par_L, pt, prh, par_v, f"{par_v:.2f}", "m³")

    add("8.", "Ceiling plastering with cm (1:3)", 1, "-", "-", "-", fa, f"{fa:.2f}", "m²")

    int_g = in_p * sh
    d_a = -nd * dw * dh
    w_a = -nw * ww * wh
    w1_a = -nw1 * w1w * w1h
    int_net = max(0.0, int_g + d_a + w_a + w1_a)
    add("9.", "plastering with cm (1:5) 12mm thickness for Internal wall", 1, in_p, "-", sh, int_g, "", "m²")
    add("", "Deduction for openings — Door (D)", nd, dw, "-", dh, d_a, "", "m²")
    if nw > 0:
        add("", "Windows (W)", nw, ww, "-", wh, w_a, "", "m²")
    if nw1 > 0:
        add("", "Window (W1)", nw1, w1w, "-", w1h, w1_a, "", "m²")
    rows[-1]["Total Quantity"] = f"{int_net:.2f}"

    ext_p = round(2 * (bL + bB), 2)
    ext_h = round(sh + sd + prh, 2)
    ext_g = ext_p * ext_h
    ext_net = max(0.0, ext_g + w_a + w1_a)
    add("10.", "plastering with cm (1:5) 12mm thickness for External wall", 1, ext_p, "-", ext_h, ext_g, "", "m²")
    if nw > 0:
        add("", "Deduction for ext. openings — Windows (W)", nw, ww, "-", wh, w_a, "", "m²")
    if nw1 > 0:
        add("", "Window (W1)", nw1, w1w, "-", w1h, w1_a, "", "m²")
    rows[-1]["Total Quantity"] = f"{ext_net:.2f}"

    add("11.", "Flooring with cm (1:3:6)", 1, "-", "-", "-", fa, f"{fa:.2f}", "m²")

    par_in_L = round(2 * ((bL - 2 * pt) + (bB - 2 * pt)), 2) if (pt > 0 and prh > 0) else 0.0
    par_in_H = round(prh + pt, 2)
    par_in_a = par_in_L * par_in_H
    add("12.", "Plastering with cm (1:5) for Inside of parapet wall", 1, par_in_L, "-", par_in_H, par_in_a, f"{par_in_a:.2f}", "m²")

    wpc_L, wpc_B = round(bL - 2 * pt, 2), round(bB - 2 * pt, 2)
    wpc_a = max(0.0, wpc_L * wpc_B)
    add("13.", "Weather proof course top of with cm (1:3) roof slab", 1, wpc_L, wpc_B, "-", wpc_a, f"{wpc_a:.2f}", "m²")

    info = dict(
        ew=ew, pcc=pcc, rr=rr_tot, pl_bm=pl_bm, sup_net=sup_net,
        rcc=rcc, par_v=par_v, fa=fa, int_net=int_net, ext_net=ext_net,
        par_in_a=par_in_a, wpc_a=wpc_a,
        op_a=abs(d_a + w_a + w1_a),
        steel_kg=round(rcc * 0.015 * 7850),
        sand_fill=round(fa * pl_h * 0.90, 2),
        bL=bL, bB=bB,
    )
    return pd.DataFrame(rows), info
    
