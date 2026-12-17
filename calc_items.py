import pandas as pd


def calc_22_items(d):
    ocl, nc, cl = d["outer_cl"], int(d["n_cross"]), d["cross_len"]
    ot, ct = d["outer_t"], d["cross_t"]
    bL, bB, fa = d["bldg_L"], d["bldg_B"], d["floor_area"]
    nd, dw, dh = int(d["n_doors"]), d["door_w"], d["door_h"]
    nw, ww, wh = int(d["n_windows"]), d["win_w"], d["win_h"]
    nv, vw, vh = int(d["n_vents"]), 0.60, 0.45
    tw, ed, pdp = d["trench_w"], d["exc_depth"], d["pcc_d"]
    f1w, f1d, f2w, ph = d["f1_w"], d["f1_d"], d["f2_w"], d["plinth_h"]
    sh, sd = d["super_h"], d["slab_d"]
    pt, prh, ld, sw, sfd = d["parapet_t"], d["parapet_h"], d["lintel_d"], d["sunshade_w"], d["sand_fill_d"]

    ce = lambda w: 0.0 if (cl <= 0 or nc <= 0) else max(0.0, round(cl + nc * (ot - w), 2))
    rows = []
    def add(i, desc, no, L, B, D, q, u):
        rows.append({"Item": i, "Description": desc, "No": no, "L": L, "B": B, "D/H": D, "Qty": round(q, 2), "Unit": u})

    ew_L = round(ocl + ce(tw), 2)
    ew = ew_L * tw * ed
    add(1, "Earthwork in excavation (lift 1.5m, lead 30m)", 1, ew_L, tw, ed, ew, "m³")

    sand_fill = max(0.0, fa * 0.93 * sfd)
    add(2, "Sand filling in foundation / basement in layers", 1, "-", "-", sfd, sand_fill, "m³")

    pcc = ew_L * tw * pdp
    add(3, "PCC bed in foundation CC (1:4:8 / 1:5:10) 40mm HBG", 1, ew_L, tw, pdp, pcc, "m³")

    f1_L = round(ocl + ce(f1w), 2)
    rr_foot = f1_L * f1w * f1d
    add(4, "RR Masonry in CM (1:6) foundation footing (1st step)", 1, f1_L, f1w, f1d, rr_foot, "m³")

    pl_L = round(ocl + ce(f2w), 2)
    pl_bw = pl_L * f2w * ph
    add(5, "Brick masonry in CM (1:6) basement / plinth wall", 1, pl_L, f2w, ph, pl_bw, "m³")

    dpc = max(0.0, (ocl * ot + ce(ot) * ct) - (nd * dw * ot))
    add(6, "DPC 40mm CC (1:1.5:3) with waterproofing (net)", 1, round(ocl, 2), ot, "-", dpc, "m²")

    refill = max(0.0, ew - pcc - rr_foot)
    add(7, "Refilling foundation trenches with excavated earth", 1, "-", "-", "-", refill, "m³")

    v = dict(ew=ew, sand_fill=sand_fill, pcc=pcc, rr_foot=rr_foot, pl_bw=pl_bw, dpc=dpc,
             fa=fa, bL=bL, bB=bB, ocl=ocl, nc=nc, cl=cl, ot=ot, ct=ct, nd=nd, dw=dw, dh=dh,
             nw=nw, ww=ww, wh=wh, nv=nv, vw=vw, vh=vh, sh=sh, sd=sd, pt=pt, prh=prh, ld=ld, sw=sw)
    return calc_part2(rows, add, v)
    
def calc_part2(rows, add, v):
    ocl, cl, ot, ct = v["ocl"], v["cl"], v["ot"], v["ct"]
    bL, bB, fa = v["bL"], v["bB"], v["fa"]
    nd, dw, dh, nw, ww, wh = v["nd"], v["dw"], v["dh"], v["nw"], v["ww"], v["wh"]
    nv, vw, vh, sh, sd = v["nv"], v["vw"], v["vh"], v["sh"], v["sd"]
    pt, prh, ld, sw = v["pt"], v["prh"], v["ld"], v["sw"]

    ldL, lwL, lvL = round(dw + 0.3, 2), round(ww + 0.3, 2), round(vw + 0.3, 2)
    op_a = nd * dw * dh + nw * ww * wh + nv * vw * vh
    ded_lin = (nd * ldL + nw * lwL + nv * lvL) * ot * ld
    steps_bw = 0.82
    sup_bw = max(0.0, (ocl * ot + cl * ct) * sh + steps_bw - op_a * ot - ded_lin)
    add(8, "Brick masonry CM (1:6) superstructure + steps (net)", 1, round(ocl + cl, 2), ot, sh, sup_bw, "m³")

    rcc_lin = (nd * (dw + 0.4) + nw * (ww + 0.4) + nv * (vw + 0.4)) * ot * max(0.15, ld)
    rcc = bL * bB * sd + rcc_lin + (nd * ldL + nw * lwL) * sw * 0.10
    add(9, "RCC M20 (1:1.5:3) slab, lintels & sunshades", 1, bL, bB, sd, rcc, "m³")

    steel_m3 = 0.015 * rcc
    steel_kg = round(steel_m3 * 7850, 1)
    add(10, f"Steel Fe 500 HYSD (1.5% = {steel_m3:.2f} m³ / {steel_kg/100:.2f} qtl)", 1, "-", "-", "-", steel_kg, "kg")

    fw = (bL * bB + 2 * (bL + bB) * max(0.15, sd) +
          (nd * dw + nw * ww + nv * vw) * (2 * ot + 0.4) + (nd * ldL + nw * lwL) * sw)
    add(11, "Centering & shuttering (formwork) for RCC", 1, bL, bB, "-", fw, "m²")

    par_cl = round(2 * (bL - pt) + 2 * (bB - pt), 2)
    par_bw = par_cl * pt * prh
    add(12, "Brick masonry CM (1:6) parapet wall", 1, par_cl, pt, prh, par_bw, "m³")

    f_len = nd * (dw + 2 * dh) + nw * 2 * (ww + wh) + nv * 2 * (vw + vh)
    wood_m3 = f_len * 0.10 * 0.08
    add(13, "Woodwork in frames (chowkhats) doors/windows", nd + nw + nv, round(f_len, 2), 0.10, 0.08, wood_m3, "m³")
    shut = (nd * max(0.2, (dw - 0.16) * (dh - 0.08)) + nw * max(0.2, (ww - 0.16) * (wh - 0.16)) +
            nv * max(0.1, (vw - 0.12) * (vh - 0.12)))
    add(14, "Shutters (panelled/glazed/flush) doors/windows", nd + nw + nv, "-", "-", "-", shut, "m²")

    add(15, "Flooring - CC (1:3:6) base & vitrified tiles", 1, "-", "-", "-", fa, "m²")
    in_p = max(1.0, round(ocl - 4 * ot + 2 * cl, 2))
    skirt = max(0.0, (in_p - nd * dw) * 0.15)
    add(16, "Skirting / Dado around rooms (150mm high)", 1, round(in_p - nd * dw, 2), "-", 0.15, skirt, "m²")

    ceil_pl = fa + (nd * ldL + nw * lwL) * sw
    add(17, "Ceiling plastering CM (1:3) 12mm thick", 1, "-", "-", "-", ceil_pl, "m²")
    int_pl = max(0.0, in_p * sh - op_a)
    add(18, "Internal wall plastering CM (1:6) 12mm (net)", 1, in_p, "-", sh, int_pl, "m²")
    ext_p, ext_h = round(2 * (bL + bB), 2), round(sh + sd + prh, 2)
    ext_pl = max(0.0, ext_p * ext_h + par_cl * pt + max(0.0, par_cl - 4 * pt) * prh - op_a)
    add(19, "External wall plastering CM (1:5) 15mm", 1, ext_p, "-", ext_h, ext_pl, "m²")

    weath = max(0.0, (bL - 2 * pt) * (bB - 2 * pt))
    add(20, "Weathering course on roof slab", 1, round(bL - 2 * pt, 2), round(bB - 2 * pt, 2), "-", weath, "m²")
    pw = int_pl + ceil_pl + ext_pl
    add(21, "Emulsion (internal/ceiling) & Cement paint", 1, "-", "-", "-", pw, "m²")
    p_wood = op_a * 2.25
    add(22, "Painting / Varnishing on woodwork & steelwork", nd + nw + nv, "-", "-", "-", p_wood, "m²")

    v.update(sup_bw=sup_bw, rcc=rcc, steel_kg=steel_kg, fw=fw, par_bw=par_bw, wood_m3=wood_m3,
             skirt=skirt, ceil_pl=ceil_pl, int_pl=int_pl, ext_pl=ext_pl, weath=weath,
             pw=pw, p_wood=p_wood, op_a=op_a)
    return pd.DataFrame(rows), v
    
