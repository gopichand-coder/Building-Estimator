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

    ew_o, ew_cL = ocl * tw * ed, ce(tw)
    ew_c = ew_cL * tw * ed
    ew = ew_o + ew_c
    add("1", "Earthwork in excavation - Overall centre line", 1, ocl, tw, ed, ew_o)
    add("", f"Cross walls ({nc} nos., junctions deducted)", 1, ew_cL, tw, ed, ew_c, f"{ew:.2f} m³")

    sand_fill = max(0.0, fa * 0.93 * sfd)
    add("2", "Sand filling in foundation / plinth under floors", 1, "-", "-", sfd, sand_fill, f"{sand_fill:.2f} m³")

    pcc_o, pcc_c = ocl * tw * pdp, ew_cL * tw * pdp
    pcc = pcc_o + pcc_c
    add("3", "PCC bed in foundation CC (1:4:8/1:5:10) - Overall", 1, ocl, tw, pdp, pcc_o)
    add("", "Cross walls (junctions deducted)", 1, ew_cL, tw, pdp, pcc_c, f"{pcc:.2f} m³")

    rr_foot = 0.0
    steps = [(1, f1w, f1d), (2, s2w, s2d), (3, s3w, s3d)]
    active_steps = [(n, w, dp) for n, w, dp in steps if w > 0 and dp > 0]
    for idx, (n, w, dp) in enumerate(active_steps):
        cL = ce(w)
        v_o, v_c = ocl * w * dp, cL * w * dp
        rr_foot += v_o + v_c
        sn = "4" if idx == 0 else ""
        add(sn, f"RR Masonry CM (1:6) - Step {n} around building", 1, ocl, w, dp, v_o)
        is_last = idx == len(active_steps) - 1
        add("", f"Step {n} cross walls", 1, cL, w, dp, v_c, f"{rr_foot:.2f} m³" if is_last else "")

    pl_cL = ce(f2w)
    pl_o, pl_c = ocl * f2w * ph, pl_cL * f2w * ph
    pl_bw = pl_o + pl_c
    add("5", "Brick masonry CM (1:6) basement/plinth - Overall", 1, ocl, f2w, ph, pl_o)
    add("", "Cross walls (plinth/basement)", 1, pl_cL, f2w, ph, pl_c, f"{pl_bw:.2f} m³")

    eff_ocl = max(0.0, ocl - ver_open_len) if has_ver else ocl
    dpc_g, dpc_ded = eff_ocl * ot + ce(ot) * ct, -nd * dw * ot
    dpc = max(0.0, dpc_g + dpc_ded)
    add("6", "DPC 40mm CC (1:1.5:3) with waterproofing - Walls", 1, round(eff_ocl + ce(ot), 2), ot, "-", dpc_g)
    add("", "Less: Deduct door portions", nd, dw, ot, "-", dpc_ded, f"{dpc:.2f} m²")

    refill = max(0.0, ew - pcc - rr_foot)
    add("7", "Refilling foundation trenches with excavated earth", 1, "-", "-", "-", refill, f"{refill:.2f} m³")

    v = dict(ew=ew, sand_fill=sand_fill, pcc=pcc, rr_foot=rr_foot, pl_bw=pl_bw, dpc=dpc,
             fa=fa, bL=bL, bB=bB, ocl=eff_ocl, nc=nc, cl=cl, ot=ot, ct=ct, nd=nd, dw=dw, dh=dh,
             nw=nw, ww=ww, wh=wh, nv=nv, vw=vw, vh=vh, sh=sh, sd=sd, pt=pt, prh=prh, ld=ld, sw=sw,
             has_ver=has_ver, n_pillars=n_pillars, pillar_w=pillar_w)
    return calc_part2(rows, add, v)
    
