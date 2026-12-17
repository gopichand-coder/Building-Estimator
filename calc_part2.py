import pandas as pd


def calc_part2(rows, add, v):
    ocl, cl, ot, ct = v["ocl"], v["cl"], v["ot"], v["ct"]
    bL, bB, fa = v["bL"], v["bB"], v["fa"]
    nd, dw, dh, nw, ww, wh = v["nd"], v["dw"], v["dh"], v["nw"], v["ww"], v["wh"]
    nv, vw, vh, sh, sd = v["nv"], v["vw"], v["vh"], v["sh"], v["sd"]
    pt, prh, ld, sw, sfd = v["pt"], v["prh"], v["ld"], v["sw"], v["sfd"]
    has_ver = v.get("has_ver", False)
    n_pillars, pillar_w = int(v.get("n_pillars", 0)), v.get("pillar_w", 0.30)

    # 5. Brick masonry for super structure and steps
    sup_o, sup_c, stp = ocl * ot * sh, cl * ct * sh, 0.82
    pil_v = (n_pillars * pillar_w * pillar_w * sh) if (has_ver and n_pillars > 0) else 0.0
    par_cl = round(2 * (bL - pt) + 2 * (bB - pt), 2) if pt > 0 else 0.0
    par_bw = par_cl * pt * prh
    ldL, lwL, lvL = round(dw + 0.3, 2), round(ww + 0.3, 2), round(vw + 0.3, 2)
    ded_d, ded_w = -nd * dw * ot * dh, -nw * ww * ot * wh
    ded_l = -(nd * ldL + nw * lwL + nv * lvL) * ot * ld
    sup_bw = max(0.0, sup_o + sup_c + pil_v + par_bw + stp + ded_d + ded_w + ded_l)
    add("5", "Second class brick work in super structure in cement mortar 1:6 mix — Alround the building", 1, round(ocl, 2), ot, sh, sup_o)
    if cl > 0: add("", "Cross wall between rooms", 1, cl, ct, sh, sup_c)
    if pil_v > 0: add("", f"Brick pillars ({pillar_w}x{pillar_w}m)", n_pillars, pillar_w, pillar_w, sh, pil_v)
    if par_bw > 0: add("", "Parapet wall", 1, par_cl, pt, prh, par_bw)
    add("", "Steps (1st step, 2nd step, 3rd step)", 2, 1.50, 0.30, "0.15-0.45", stp)
    add("", "Deductions: For doors", nd, dw, ot, dh, ded_d)
    add("", "For windows", nw, ww, ot, wh, ded_w)
    add("", "For lintel over doors and windows", nd + nw + nv, ldL, ot, ld, ded_l, f"{sup_bw:.2f} m³")

    # 6. Centering and shuttering for R.C.C work
    fw_s, fw_sd = bL * bB, 2 * (bL + bB) * max(0.15, sd)
    fw_ls = (nd * dw + nw * ww + nv * vw) * (2 * ot + 0.4) + (nd * ldL + nw * lwL) * sw
    fw = fw_s + fw_sd + fw_ls
    add("6", "Centering and shuttering for R.C.C work — For Room slab", 1, bL, bB, "-", fw_s)
    add("", "Room side faces", 2, f"{bL}+{bB}", max(0.15, sd), "-", fw_sd)
    add("", "For lintels & sunshades (doors and windows)", nd + nw + nv, "-", "-", "-", fw_ls, f"{fw:.2f} m²")

    # 7. R.C.C work (1:2:4) mix
    rcc_s = bL * bB * sd
    rcc_ld = nd * (dw + 0.4) * ot * max(0.15, ld)
    rcc_lw = (nw * (ww + 0.4) + nv * (vw + 0.4)) * ot * max(0.15, ld)
    rcc_sn = (nd * ldL + nw * lwL) * sw * 0.10
    rcc = rcc_s + rcc_ld + rcc_lw + rcc_sn
    add("7", "R.C.C work (1:2:4) mix — in slab over rooms", 1, bL, bB, sd, rcc_s)
    add("", "Lintels (Doors and Windows)", nd + nw + nv, round(dw + 0.4, 2), ot, max(0.15, ld), rcc_ld + rcc_lw)
    if sw > 0: add("", "Sunshades (Doors and Windows)", nd + nw, "-", sw, 0.10, rcc_sn)
    rows[-1]["Total Quantity"] = f"{rcc:.2f} m³"

    # 8. Mild steel reinforcement for R.C.C work
    stl_m3 = 0.015 * rcc
    steel_kg = round(stl_m3 * 7850, 1)
    add("8", f"Mild steel reinforcement for R.C.C work (1.5% of R.C.C. = {steel_kg:,.0f} kg)", 1, "-", "-", "-", stl_m3, f"{stl_m3:.2f} m³")

    # 9. Plastering with C.M. (1:6) mix for wall with 12mm thick
    ext_p, ext_h = round(2 * (bL + bB), 2), round(sh + sd + prh, 2)
    ext_g = ext_p * ext_h + par_cl * pt + max(0.0, par_cl - 4 * pt) * prh
    op_a = nd * dw * dh + nw * ww * wh + nv * vw * vh
    ext_pl = max(0.0, ext_g - op_a)
    in_p = max(1.0, round(ocl - 4 * ot + 2 * cl, 2))
    int_g = in_p * sh
    int_pl = max(0.0, int_g - op_a)
    tot_pl = ext_pl + int_pl
    add("9", "Plastering with C.M. (1:6) mix for wall with 12mm thick — PART(A) Outside walls", 1, ext_p, "-", ext_h, ext_g)
    add("", "Deductions: Door and window openings", nd + nw, "-", "-", "-", -op_a)
    add("", "PART(B) Rooms inside", 1, in_p, "-", sh, int_g)
    add("", "Deduct: Door and window openings", nd + nw, "-", "-", "-", -op_a, f"{tot_pl:.2f} m²")

    # 10. 6mm ceiling plastering of C.M. (1:3) mix
    ceil_pl = fa + (nd * ldL + nw * lwL) * sw
    add("10", "6mm ceiling plastering of C.M. (1:3) mix for rooms & sunshades", 1, "-", "-", "-", ceil_pl, f"{ceil_pl:.2f} m²")

    # 11. Supplying and fixing doors and windows
    add("11", "Supplying and fixing doors and windows in position with country wood including all fittings — For Doors", nd, dw, "-", dh, nd * dw * dh)
    add("", "For windows", nw, ww, "-", wh, nw * ww * wh, f"{op_a:.2f} m²")

    # 12, 13, 14, 15, 16, 17, 18, 19
    add("12", "Filling in plinth with river sand under floors", 1, "-", "-", sfd, v["sand_fill"], f"{v['sand_fill']:.2f} m³")
    add("13", "Laying in foundation lime concrete under floors", 1, "-", "-", 0.10, fa * 0.10, f"{fa * 0.10:.2f} m³")
    add("14", "50 mm C.C flooring (1:2:4) mix", 1, "-", "-", "-", fa, f"{fa:.2f} m²")
    add("15", "White washing with lime on new work (Same as item 9(B) + item 10)", 1, "-", "-", "-", int_pl + ceil_pl, f"{int_pl + ceil_pl:.2f} m²")
    add("16", "Colour washing on new work same as item 9(A)", 1, "-", "-", "-", ext_pl, f"{ext_pl:.2f} m²")
    add("17", "Provision for water supply and installations", "-", "-", "-", "-", f"{v['water_pct']}%", f"{v['water_pct']}%")
    add("18", "Provision for electrification and all fittings", "-", "-", "-", "-", f"{v['elec_pct']}%", f"{v['elec_pct']}%")
    add("19", "Add for contractor margin", "-", "-", "-", "-", f"{v['contractor_pct']}%", f"{v['contractor_pct']}%")

    f_len = nd * (dw + 2 * dh) + nw * 2 * (ww + wh) + nv * 2 * (vw + vh)
    v.update(sup_bw=sup_bw, rcc=rcc, steel_kg=steel_kg, fw=fw, par_bw=par_bw,
             wood_m3=f_len * 0.10 * 0.08, skirt=max(0.0, (in_p - nd * dw) * 0.15),
             ceil_pl=ceil_pl, int_pl=int_pl, ext_pl=ext_pl, weath=max(0.0, (bL - 2 * pt) * (bB - 2 * pt)),
             pw=tot_pl + ceil_pl, p_wood=op_a * 2.25, op_a=op_a)
    return pd.DataFrame(rows), v
    
