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
    def add(sn, desc, no, L, B, D, q, tot=""):
        rows.append({"S.No": sn, "Description of item": desc, "Nos": no,
                     "Length (L)": L, "Breadth (B)": B, "Depth (D)": D,
                     "Quantity": round(q, 2) if isinstance(q, (int, float)) else q, "Total Quantity": tot})

    # 1. Earthwork in excavation
    ew_o, ew_cL = ocl * tw * ed, ce(tw)
    ew_c = ew_cL * tw * ed
    ew = ew_o + ew_c
    add("1", "Earthwork in excavation - Overall centre line around building", 1, ocl, tw, ed, ew_o)
    add("", f"Cross walls ({nc} nos., junctions deducted)", 1, ew_cL, tw, ed, ew_c, f"{ew:.2f} m³")

    # 2. Sand filling in plinth / basement
    sand_fill = max(0.0, fa * 0.93 * sfd)
    add("2", "Sand filling in foundation / plinth under floors", 1, "-", "-", sfd, sand_fill, f"{sand_fill:.2f} m³")

    # 3. PCC bed in foundation
    pcc_o, pcc_c = ocl * tw * pdp, ew_cL * tw * pdp
    pcc = pcc_o + pcc_c
    add("3", "PCC bed in foundation CC (1:4:8/1:5:10) - Overall centre line", 1, ocl, tw, pdp, pcc_o)
    add("", "Cross walls (junctions deducted)", 1, ew_cL, tw, pdp, pcc_c, f"{pcc:.2f} m³")

    # 4. RR Masonry in CM (1:6) for foundation footing (1st step)
    f1_cL = ce(f1w)
    f1_o, f1_c = ocl * f1w * f1d, f1_cL * f1w * f1d
    rr_foot = f1_o + f1_c
    add("4", "RR Masonry in CM (1:6) 1st footing - Around building", 1, ocl, f1w, f1d, f1_o)
    add("", "Cross walls (1st footing)", 1, f1_cL, f1w, f1d, f1_c, f"{rr_foot:.2f} m³")

    # 5. Brick masonry for basement / plinth wall (2nd step)
    pl_cL = ce(f2w)
    pl_o, pl_c = ocl * f2w * ph, pl_cL * f2w * ph
    pl_bw = pl_o + pl_c
    add("5", "Brick masonry CM (1:6) basement/plinth - Around building", 1, ocl, f2w, ph, pl_o)
    add("", "Cross walls (plinth/basement)", 1, pl_cL, f2w, ph, pl_c, f"{pl_bw:.2f} m³")

    # 6. DPC 40mm CC (1:1.5:3)
    dpc_g, dpc_ded = ocl * ot + ce(ot) * ct, -nd * dw * ot
    dpc = max(0.0, dpc_g + dpc_ded)
    add("6", "DPC 40mm CC (1:1.5:3) with waterproofing - Walls", 1, round(ocl + ce(ot), 2), ot, "-", dpc_g)
    add("", "Less: Deduct door portions", nd, dw, ot, "-", dpc_ded, f"{dpc:.2f} m²")

    # 7. Refilling foundation trenches
    refill = max(0.0, ew - pcc - rr_foot)
    add("7", "Refilling foundation trenches with excavated earth", 1, "-", "-", "-", refill, f"{refill:.2f} m³")

    v = dict(ew=ew, sand_fill=sand_fill, pcc=pcc, rr_foot=rr_foot, pl_bw=pl_bw, dpc=dpc,
             fa=fa, bL=bL, bB=bB, ocl=ocl, nc=nc, cl=cl, ot=ot, ct=ct, nd=nd, dw=dw, dh=dh,
             nw=nw, ww=ww, wh=wh, nv=nv, vw=vw, vh=vh, sh=sh, sd=sd, pt=pt, prh=prh, ld=ld, sw=sw)
    return calc_part2(rows, add, v)
    
