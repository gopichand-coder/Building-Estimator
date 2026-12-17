import pandas as pd

def run_estimation(d):
    ocl, cl, ot, ct = d["outer_cl"], d["cross_len"], d["outer_t"], d["cross_t"]
    bL, bB, fa = d["bldg_L"], d["bldg_B"], d["floor_area"]
    nd, dw, dh = d["n_doors"], d["door_w"], d["door_h"]
    nw, ww, wh = d["n_windows"], d["win_w"], d["win_h"]
    tw, ed, pdp = d["trench_w"], d["exc_depth"], d["pcc_d"]
    f1w, f1d, f2w, f2d = d["f1_w"], d["f1_d"], d["f2_w"], d["f2_d"]
    ph, sh, sd = d["plinth_h"], d["super_h"], d["slab_d"]
    pt, prh, ld, sw = d["parapet_t"], d["parapet_h"], d["lintel_d"], d["sunshade_w"]
    sfd, sbd = d["sand_fill_d"], d["subfloor_d"]

    ce = lambda w: 0.0 if cl <= 0 else max(0.0, round(cl + ot - w, 2))
    rows = []
    def add(i, desc, no, L, B, D, q, tot=""):
        rows.append({"Item": i, "Description": desc, "No": no, "L": L, "B": B, "D/H": D,
                     "Qty": round(q, 2) if isinstance(q, (int, float)) else q, "Total": tot})

    # 1. Earthwork
    ew_cL = ce(tw)
    ew_o, ew_c, ew_s = ocl * tw * ed, ew_cL * tw * ed, 1.2 * 0.7 * 0.3
    ew_t = ew_o + ew_c + ew_s
    add("1", "Earthwork excavation - Outer wall", 1, ocl, tw, ed, ew_o)
    if cl > 0: add("", "Cross wall (junction deducted)", 1, ew_cL, tw, ed, ew_c)
    add("", "Steps foundation", 1, 1.2, 0.7, 0.3, ew_s, f"{ew_t:.2f} m³")

    # 2. PCC (1:5:10)
    pcc_o, pcc_c, pcc_s = ocl * tw * pdp, ew_cL * tw * pdp, 1.2 * 0.7 * pdp
    pcc_t = pcc_o + pcc_c + pcc_s
    add("2", "PCC (1:5:10) foundation - Outer", 1, ocl, tw, pdp, pcc_o)
    if cl > 0: add("", "Cross wall", 1, ew_cL, tw, pdp, pcc_c)
    add("", "Under steps", 1, 1.2, 0.7, pdp, pcc_s, f"{pcc_t:.2f} m³")

    # 3. Brickwork in Foundation & Plinth (1:6)
    f1cL, f2cL, plcL = ce(f1w), ce(f2w), ce(ot)
    f1o, f1c = ocl * f1w * f1d, f1cL * max(0.2, f1w - 0.2) * f1d
    f2o, f2c = ocl * f2w * f2d, f2cL * max(0.2, f2w - 0.1) * f2d
    plo, plc, stp = ocl * ot * ph, plcL * ct * ph, (1.0 * 0.6 * 0.2) + (1.0 * 0.3 * 0.2)
    fp_bw = f1o + f1c + f2o + f2c + plo + plc + stp
    add("3", "Brickwork foundation - 1st Footing", 1, ocl, f1w, f1d, f1o + f1c)
    add("", "2nd Footing (Outer + Cross)", 1, ocl, f2w, f2d, f2o + f2c)
    add("", "Plinth wall (Outer + Cross)", 1, ocl, ot, ph, plo + plc)
    add("", "Steps (1st + 2nd)", 1, 1.0, "0.6/0.3", 0.2, stp, f"{fp_bw:.2f} m³")

    # 4. 50mm DPC (1:2:4)
    dpc_o, dpc_d = ocl * ot, -nd * dw * ot
    dpc_t = max(0.0, dpc_o + dpc_d)
    add("4", "50mm DPC (1:2:4) - Outer wall", 1, ocl, ot, "-", dpc_o)
    add("", "Less: Door portions", nd, dw, ot, "-", dpc_d, f"{dpc_t:.2f} m²")

    # 5. Superstructure Brickwork + Parapet - Deductions
    sup_o, sup_c = ocl * ot * sh, cl * ct * sh
    par_cl = round(2 * (bL - pt) + 2 * (bB - pt), 2)
    par_v = par_cl * pt * prh
    ldL, lwL = round(dw + 0.4, 2), round(ww + 0.4, 2)
    ded_op = -(nd * dw * dh + nw * ww * wh) * ot
    ded_ln = -(nd * ldL + nw * lwL) * ot * ld
    sup_t = max(0.0, sup_o + sup_c + par_v + ded_op + ded_ln)
    add("5", "Superstructure brickwork (1:6)", 1, ocl, ot, sh, sup_o + sup_c)
    add("", "Parapet wall around roof", 1, par_cl, pt, prh, par_v)
    add("", "Less: Doors & Windows openings", nd + nw, "-", ot, "-", ded_op)
    add("", "Less: Lintels (0.2m bearing)", nd + nw, "-", ot, ld, ded_ln, f"{sup_t:.2f} m³")

    # 6. Centering & Shuttering
    sh_t = (bL * bB + 2 * (bL + bB) * sd +
            nd * (dw * ot + 2 * ldL * ld + ldL * sw + 2 * sw * 0.1 + ldL * 0.1) +
            nw * (ww * ot + 2 * lwL * ld + lwL * sw + 2 * sw * 0.1 + lwL * 0.1))
    add("6", "Centering & Shuttering (Slab, Lintels, Sunshades)", 1, bL, bB, "-", sh_t, f"{sh_t:.2f} m²")

    # 7 & 8. RCC Work (1:2:4) & Steel (1.5%)
    rcc_s = bL * bB * sd
    rcc_ls = (nd * ldL + nw * lwL) * (ot * ld + sw * 0.1)
    rcc_t = rcc_s + rcc_ls
    add("7", "R.C.C. work (1:2:4) - Roof slab", 1, bL, bB, sd, rcc_s)
    add("", "Lintels & Sunshades", nd + nw, "-", "-", "-", rcc_ls, f"{rcc_t:.2f} m³")
    stl_m3 = 0.015 * rcc_t
    stl_kg = round(stl_m3 * 7850)
    add("8", f"Steel Reinforcement (1.5% RCC = {stl_kg:,} kg)", 1, "-", "-", "-", stl_m3, f"{stl_m3:.2f} m³")

    # 9 & 10. Plastering (12mm Wall, 6mm Ceiling)
    ext_p, ext_h = round(2 * (bL + bB), 2), round(sh + sd + prh, 2)
    open_a = nd * dw * dh + nw * ww * wh
    pl_ext = max(0.0, ext_p * ext_h + par_cl * pt + max(0.0, par_cl - 4 * pt) * prh - open_a)
    in_p = round(ocl - 4 * ot + 2 * cl, 2)
    pl_int = max(0.0, in_p * sh - open_a)
    pl_w = pl_ext + pl_int
    add("9", "12mm Wall Plastering (1:6) - Outside & Parapet", 1, ext_p, "-", ext_h, pl_ext)
    add("", "Inside rooms walls (net)", 1, in_p, "-", sh, pl_int, f"{pl_w:.2f} m²")
    ceil_t = fa + (nd * ldL + nw * lwL) * sw
    add("10", "6mm Ceiling Plastering (1:3) - Rooms + Sunshades", 1, "-", "-", "-", ceil_t, f"{ceil_t:.2f} m²")

    # 11-16. Doors/Windows, Sand Fill, Sub-floor, Flooring, Washing
    add("11", "Doors & Windows (supply & fixing)", nd + nw, "-", "-", "-", open_a, f"{open_a:.2f} m²")
    sf_v, sb_v = fa * sfd, fa * sbd
    add("12", "River sand filling in plinth", 1, "-", "-", sfd, sf_v, f"{sf_v:.2f} m³")
    add("13", "Foundation concrete under floors", 1, "-", "-", sbd, sb_v, f"{sb_v:.2f} m³")
    add("14", "50mm C.C. Flooring (1:2:4)", 1, "-", "-", "-", fa, f"{fa:.2f} m²")
    add("15", "White washing (Inside + Ceiling)", 1, "-", "-", "-", pl_int + ceil_t, f"{pl_int + ceil_t:.2f} m²")
    add("16", "Colour washing (Outside walls)", 1, "-", "-", "-", pl_ext, f"{pl_ext:.2f} m²")

    # Materials & Cost + Provisions (17, 18, 19)
    tot_bw = fp_bw + sup_t
    pcc_d = (pcc_t + sb_v) * 1.54
    rcc_d = (rcc_t + dpc_t * 0.05 + fa * 0.05) * 1.54
    bw_d, pw_d, pc_d = tot_bw * 0.25 * 1.33, pl_w * 0.012 * 1.33, ceil_t * 0.006 * 1.33
    cem = round(((pcc_d / 16) + (rcc_d / 7) + (bw_d / 7) + (pw_d / 7) + (pc_d / 4)) * 28.8)
    snd = round((pcc_d * 5 / 16) + (rcc_d * 2 / 7) + (bw_d * 6 / 7) + (pw_d * 6 / 7) + (pc_d * 3 / 4) + sf_v, 2)
    agg = round((pcc_d * 10 / 16) + (rcc_d * 4 / 7), 2)
    brk = round(tot_bw * 500)

    c_cem, c_snd, c_agg = cem * d["r_cem"], snd * d["r_snd"], agg * d["r_agg"]
    c_brk, c_stl, c_dw = brk * d["r_brk"], stl_kg * d["r_stl"], open_a * d["r_dw"]
    mat_t = c_cem + c_snd + c_agg + c_brk + c_stl + c_dw
    lab = mat_t * (d["labor_pct"] / 100.0)
    sub = mat_t + lab
    wat, elc = sub * (d["water_pct"] / 100.0), sub * (d["elec_pct"] / 100.0)
    con = (sub + wat + elc) * (d["contractor_pct"] / 100.0)
    grand = sub + wat + elc + con

    mat_df = pd.DataFrame([
        {"Material": "Cement (50 kg bags)", "Qty": cem, "Unit": "Bags"},
        {"Material": "River / M-Sand", "Qty": snd, "Unit": "m³"},
        {"Material": "Coarse Aggregate", "Qty": agg, "Unit": "m³"},
        {"Material": "Standard Bricks", "Qty": brk, "Unit": "Nos."},
        {"Material": "Steel (1.5% RCC)", "Qty": stl_kg, "Unit": "kg"},
        {"Material": "Doors & Windows", "Qty": round(open_a, 2), "Unit": "m²"},
    ])
    cost_df = pd.DataFrame([
        {"Item": "Cement (50 kg bags)", "Qty": cem, "Amount (₹)": round(c_cem)},
        {"Item": "River / M-Sand", "Qty": snd, "Amount (₹)": round(c_snd)},
        {"Item": "Coarse Aggregate", "Qty": agg, "Amount (₹)": round(c_agg)},
        {"Item": "Standard Bricks", "Qty": brk, "Amount (₹)": round(c_brk)},
        {"Item": "Reinforcement Steel", "Qty": stl_kg, "Amount (₹)": round(c_stl)},
        {"Item": "Doors & Windows", "Qty": round(open_a, 2), "Amount (₹)": round(c_dw)},
        {"Item": f"Labor Charges ({d['labor_pct']}%)", "Qty": "-", "Amount (₹)": round(lab)},
        {"Item": f"17. Water Supply & Sanitary ({d['water_pct']}%)", "Qty": "-", "Amount (₹)": round(wat)},
        {"Item": f"18. Electrification ({d['elec_pct']}%)", "Qty": "-", "Amount (₹)": round(elc)},
        {"Item": f"19. Contractor Margin ({d['contractor_pct']}%)", "Qty": "-", "Amount (₹)": round(con)},
        {"Item": "GRAND TOTAL", "Qty": "-", "Amount (₹)": round(grand)},
    ])
    return pd.DataFrame(rows), mat_df, cost_df, {
        "grand": grand, "cost_sqft": grand / (bL * bB * 10.7639), "cement": cem, "steel": stl_kg
  }
  
