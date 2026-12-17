import pandas as pd


def calc_part2(rows, add, v):
    ocl, cl, ot, ct = v["ocl"], v["cl"], v["ot"], v["ct"]
    bL, bB, fa = v["bL"], v["bB"], v["fa"]
    nd, dw, dh, nw, ww, wh = v["nd"], v["dw"], v["dh"], v["nw"], v["ww"], v["wh"]
    nv, vw, vh, sh, sd = v["nv"], v["vw"], v["vh"], v["sh"], v["sd"]
    pt, prh, ld, sw = v["pt"], v["prh"], v["ld"], v["sw"]
    has_ver = v.get("has_ver", False)
    n_pillars = int(v.get("n_pillars", 0))
    pillar_w = v.get("pillar_w", 0.30)

    sup_o, sup_c, stp = ocl * ot * sh, cl * ct * sh, 0.82
    pil_v = (n_pillars * pillar_w * pillar_w * sh) if (has_ver and n_pillars > 0) else 0.0
    ldL, lwL, lvL = round(dw + 0.3, 2), round(ww + 0.3, 2), round(vw + 0.3, 2)
    ded_d, ded_w = -nd * dw * ot * dh, -nw * ww * ot * wh
    ded_v = -nv * vw * ot * vh
    ded_l = -(nd * ldL + nw * lwL + nv * lvL) * ot * ld
    sup_bw = max(0.0, sup_o + sup_c + pil_v + stp + ded_d + ded_w + ded_v + ded_l)
    add("8", "Brickwork in superstructure CM (1:6) - Enclosed walls", 1, round(ocl, 2), ot, sh, sup_o)
    if cl > 0:
        add("", "Cross walls between rooms", 1, cl, ct, sh, sup_c)
    if pil_v > 0:
        add("", f"Verandah brick pillars ({pillar_w}×{pillar_w}m)", n_pillars, pillar_w, pillar_w, sh, pil_v)
    add("", "Steps (1st, 2nd & 3rd step)", 2, 1.50, 0.30, "0.15-0.45", stp)
    add("", "Deduction: For doors", nd, dw, ot, dh, ded_d)
    add("", "Deduction: For windows", nw, ww, ot, wh, ded_w)
    add("", "Deduction: For lintels over doors & windows", nd + nw + nv, ldL, ot, ld, ded_l, f"{sup_bw:.2f} m³")

    rcc_s = bL * bB * sd
    rcc_ld = nd * (dw + 0.4) * ot * max(0.15, ld)
    rcc_lw = (nw * (ww + 0.4) + nv * (vw + 0.4)) * ot * max(0.15, ld)
    rcc_sn = (nd * ldL + nw * lwL) * sw * 0.10
    rcc = rcc_s + rcc_ld + rcc_lw + rcc_sn
    add("9", "R.C.C. work (M20 / 1:1.5:3) - In slab over rooms", 1, bL, bB, sd, rcc_s)
    add("", "Lintels over doors & windows", nd + nw + nv, round(dw + 0.4, 2), ot, max(0.15, ld), rcc_ld + rcc_lw)
    if sw > 0:
        add("", "Sunshades (chajjas)", nd + nw, "-", sw, 0.10, rcc_sn)
    rows[-1]["Total Quantity"] = f"{rcc:.2f} m³"

    stl_m3 = 0.015 * rcc
    steel_kg = round(stl_m3 * 7850, 1)
    add("10", f"Steel Fe 500 HYSD (1.5% of RCC = {steel_kg:,.0f} kg / {steel_kg/100:.2f} qtl)", 1, "-", "-", "-", stl_m3, f"{stl_m3:.2f} m³")

    fw_s, fw_sd = bL * bB, 2 * (bL + bB) * max(0.15, sd)
    fw_ls = (nd * dw + nw * ww + nv * vw) * (2 * ot + 0.4) + (nd * ldL + nw * lwL) * sw
    fw = fw_s + fw_sd + fw_ls
    add("11", "Centering & shuttering - Room slab bottom", 1, bL, bB, "-", fw_s)
    add("", "Slab side faces, lintels & sunshades", 1, "-", "-", "-", fw_sd + fw_ls, f"{fw:.2f} m²")

    par_cl = round(2 * (bL - pt) + 2 * (bB - pt), 2) if pt > 0 else 0.0
    par_bw = par_cl * pt * prh
    add("12", "Brick masonry CM (1:6) for parapet wall", 1, par_cl, pt, prh, par_bw, f"{par_bw:.2f} m³")
    f_len = nd * (dw + 2 * dh) + nw * 2 * (ww + wh) + nv * 2 * (vw + vh)
    wood_m3 = f_len * 0.10 * 0.08
    add("13", "Woodwork in frames (chowkhats) doors/windows", nd + nw + nv, round(f_len, 2), 0.10, 0.08, wood_m3, f"{wood_m3:.2f} m³")
    op_a = nd * dw * dh + nw * ww * wh + nv * vw * vh
    shut = nd * max(0.2, (dw - 0.16) * (dh - 0.08)) + nw * max(0.2, (ww - 0.16) * (wh - 0.16))
    add("14", "Shutters (panelled/glazed/flush) doors/windows", nd + nw + nv, "-", "-", "-", shut, f"{shut:.2f} m²")
    add("15", "Flooring - CC (1:3:6) base & tile flooring", 1, "-", "-", "-", fa, f"{fa:.2f} m²")
    in_p = max(1.0, round(ocl - 4 * ot + 2 * cl, 2))
    skirt = max(0.0, (in_p - nd * dw) * 0.15)
    add("16", "Skirting / Dado around rooms (150mm high)", 1, round(in_p - nd * dw, 2), "-", 0.15, skirt, f"{skirt:.2f} m²")

    ceil_pl = fa + (nd * ldL + nw * lwL) * sw
    add("17", "Ceiling plastering CM (1:3) 12mm thick", 1, "-", "-", "-", ceil_pl, f"{ceil_pl:.2f} m²")
    int_g = in_p * sh
    int_pl = max(0.0, int_g - op_a)
    add("18", "Internal wall plastering CM (1:6) 12mm - Rooms inside", 1, in_p, "-", sh, int_g)
    add("", "Less: Door & window openings (IS 1200)", nd + nw, "-", "-", "-", -op_a, f"{int_pl:.2f} m²")
    ext_p, ext_h = round(2 * (bL + bB), 2), round(sh + sd + prh, 2)
    ext_g = ext_p * ext_h + par_cl * pt + max(0.0, par_cl - 4 * pt) * prh
    ext_pl = max(0.0, ext_g - op_a)
    add("19", "External wall plastering CM (1:5) 15mm - Outside walls", 1, ext_p, "-", ext_h, ext_g)
    add("", "Less: Door & window openings", nd + nw, "-", "-", "-", -op_a, f"{ext_pl:.2f} m²")
    weath = max(0.0, (bL - 2 * pt) * (bB - 2 * pt))
    add("20", "Weathering course on top of roof slab", 1, round(bL - 2 * pt, 2), round(bB - 2 * pt, 2), "-", weath, f"{weath:.2f} m²")
    pw = int_pl + ceil_pl + ext_pl
    add("21", "Whitewashing / Emulsion (internal+ceiling) & Cement paint (ext)", 1, "-", "-", "-", pw, f"{pw:.2f} m²")
    p_wood = op_a * 2.25
    add("22", "Painting / Varnishing on woodwork & steelwork (both sides)", nd + nw + nv, "-", "-", "-", p_wood, f"{p_wood:.2f} m²")

    v.update(sup_bw=sup_bw, rcc=rcc, steel_kg=steel_kg, fw=fw, par_bw=par_bw, wood_m3=wood_m3,
             skirt=skirt, ceil_pl=ceil_pl, int_pl=int_pl, ext_pl=ext_pl, weath=weath,
             pw=pw, p_wood=p_wood, op_a=op_a)
    return pd.DataFrame(rows), v
    
