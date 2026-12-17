from calc_part2 import calc_part2


def calc_22_items(d):
    ocl, nc, cl = d["outer_cl"], int(d["n_cross"]), d["cross_len"]
    ot, ct = d["outer_t"], d["cross_t"]
    bL, bB, fa = d["bldg_L"], d["bldg_B"], d["floor_area"]
    nd, dw, dh = int(d["n_doors"]), d["door_w"], d["door_h"]
    nw, ww, wh = int(d["n_windows"]), d["win_w"], d["win_h"]
    nv, vw, vh = int(d["n_vents"]), 0.60, 0.45
    tw, ed, pdp = d["trench_w"], d["exc_depth"], d["pcc_d"]
    f1w, f1d, f2w, ph = d["f1_w"], d["f1_d"], d["f2_w"], d["plinth_h"]
    s2w, s2d = d.get("s2_w", 0.0), d.get("s2_d", 0.0)
    s3w, s3d = d.get("s3_w", 0.0), d.get("s3_d", 0.0)
    has_ver = bool(d.get("has_verandah", False))
    ver_open_len = d.get("ver_open_len", 0.0)
    n_pillars = int(d.get("n_pillars", 0))
    pillar_w = d.get("pillar_w", 0.30)
    sh, sd = d["super_h"], d["slab_d"]
    pt, prh, ld, sw, sfd = d["parapet_t"], d["parapet_h"], d["lintel_d"], d["sunshade_w"], d["sand_fill_d"]

    ce = lambda w: 0.0 if (cl <= 0 or nc <= 0) else max(0.0, round(cl + nc * (ot - w), 2))
    rows = []
    def add(sn, desc, no, L, B, D, q, tot=""):
        rows.append({"S.No": sn, "Description of item": desc, "Nos": no,
                     "Length (L)": L, "Breadth (B)": B, "Depth (D)": D,
                     "Quantity": round(q, 2) if isinstance(q, (int, float)) else q, "Total Quantity": tot})

    # 1. Earth work excavation in foundation trenches
    ew_o, ew_cL = ocl * tw * ed, ce(tw)
    ew_c = ew_cL * tw * ed
    ew = ew_o + ew_c
    add("1", "Earth work excavation in foundation trenches. Overall Centre line length around the building", 1, ocl, tw, ed, ew_o)
    add("", f"Cross wall between rooms ({nc} nos.)", 1, ew_cL, tw, ed, ew_c, f"{ew:.2f} m³")

    # 2. Cement Concrete (1:5:10) in foundation
    pcc_o, pcc_c = ocl * tw * pdp, ew_cL * tw * pdp
    pcc = pcc_o + pcc_c
    add("2", "Cement Concrete (1:5:10) mix in foundation. Overall Centre line length around wall", 1, ocl, tw, pdp, pcc_o)
    add("", f"Cross wall between rooms ({nc} nos.)", 1, ew_cL, tw, pdp, pcc_c, f"{pcc:.2f} m³")

    # 3. R.R. Masonry in C.M. (1:6) for footing and basement
    rr_foot = 0.0
    steps = [(1, f1w, f1d), (2, s2w, s2d), (3, s3w, s3d)]
    active_steps = [(n, w, dp) for n, w, dp in steps if w > 0 and dp > 0]
    for idx, (n, w, dp) in enumerate(active_steps):
        cL = ce(w)
        v_o, v_c = ocl * w * dp, cL * w * dp
        rr_foot += v_o + v_c
        sn = "3" if idx == 0 else ""
        label = "R.R. Masonry in C.M. (1:6) for footing and basement — " if idx == 0 else ""
        add(sn, f"{label}{n} footing: Alround building", 1, ocl, w, dp, v_o)
        add("", f"{n} footing: Cross wall", 1, cL, w, dp, v_c)

    pl_cL = ce(f2w)
    pl_o, pl_c = ocl * f2w * ph, pl_cL * f2w * ph
    pl_bw = pl_o + pl_c
    tot_fp = rr_foot + pl_bw
    add("", "Basement alround the building", 1, ocl, f2w, ph, pl_o)
    add("", "Cross wall for basement", 1, pl_cL, f2w, ph, pl_c, f"{tot_fp:.2f} m³")

    # 4. 50mm thick DPC with cement concrete (1:2:4) mix
    eff_ocl = max(0.0, ocl - ver_open_len) if has_ver else ocl
    dpc_g, dpc_ded = eff_ocl * ot + ce(ot) * ct, -nd * dw * ot
    dpc = max(0.0, dpc_g + dpc_ded)
    add("4", "50mm thick DPC with cement concrete (1:2:4) mix — Centre line length around the building", 1, round(eff_ocl + ce(ot), 2), ot, "-", dpc_g)
    add("", "Deduct door portions", nd, dw, ot, "-", dpc_ded, f"{dpc:.2f} m²")

    sand_fill = max(0.0, fa * 0.93 * sfd)
    v = dict(ew=ew, sand_fill=sand_fill, pcc=pcc, rr_foot=rr_foot, pl_bw=pl_bw, dpc=dpc,
             fa=fa, bL=bL, bB=bB, ocl=eff_ocl, nc=nc, cl=cl, ot=ot, ct=ct, nd=nd, dw=dw, dh=dh,
             nw=nw, ww=ww, wh=wh, nv=nv, vw=vw, vh=vh, sh=sh, sd=sd, pt=pt, prh=prh, ld=ld, sw=sw,
             sfd=sfd, has_ver=has_ver, n_pillars=n_pillars, pillar_w=pillar_w,
             water_pct=d["water_pct"], elec_pct=d["elec_pct"], contractor_pct=d["contractor_pct"])
    return calc_part2(rows, add, v)
    
