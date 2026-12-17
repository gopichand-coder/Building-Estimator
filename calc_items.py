import pandas as pd


def calc_22_items(d):
    ocl, cl, ot, ct = d["outer_cl"], d["cross_len"], d["outer_t"], d["cross_t"]
    bL, bB, fa = d["bldg_L"], d["bldg_B"], d["floor_area"]
    nd, dw, dh = int(d["n_doors"]), d["door_w"], d["door_h"]
    nw, ww, wh = int(d["n_windows"]), d["win_w"], d["win_h"]
    nv, vw, vh = int(d["n_vents"]), 0.60, 0.45
    tw, ed, pdp = d["trench_w"], d["exc_depth"], d["pcc_d"]
    f1w, f1d, f2w, f2d = d["f1_w"], d["f1_d"], d["f2_w"], d["f2_d"]
    ph, sh, sd = d["plinth_h"], d["super_h"], d["slab_d"]
    pt, prh, ld, sw, sfd = d["parapet_t"], d["parapet_h"], d["lintel_d"], d["sunshade_w"], d["sand_fill_d"]

    ce = lambda w: 0.0 if cl <= 0 else max(0.0, round(cl + ot - w, 2))
    rows = []
    def add(i, desc, no, L, B, D, q, u):
        rows.append({"Item": i, "Description": desc, "No": no, "L": L, "B": B, "D/H": D, "Qty": round(q, 2), "Unit": u})

    ew_cL = ce(tw)
    ew = (ocl + ew_cL) * tw * ed + 0.25
    add(1, "Earthwork in excavation (lift 1.5m, lead 30m)", 1, round(ocl + ew_cL, 2), tw, ed, ew, "m³")

    sand_fill = fa * sfd
    add(2, "Sand filling in foundation / basement in layers", 1, "-", "-", sfd, sand_fill, "m³")

    pcc = (ocl + ew_cL) * tw * pdp + (0.84 * pdp)
    add(3, "PCC bed in foundation CC (1:4:8) 40mm HBG metal", 1, round(ocl + ew_cL, 2), tw, pdp, pcc, "m³")

    rr_foot = (ocl + ce(f1w)) * f1w * f1d + (ocl + ce(f2w)) * f2w * f2d
    add(4, "RR Masonry in CM (1:6) foundation footings", 2, round(ocl, 2), f"{f1w}/{f2w}", round(f1d + f2d, 2), rr_foot, "m³")

    pl_bw = (ocl * ot + ce(ot) * ct) * ph + 0.18
    add(5, "Brick masonry in CM (1:6) basement / plinth wall", 1, round(ocl + ce(ot), 2), ot, ph, pl_bw, "m³")

    dpc = max(0.0, (ocl * ot + ce(ot) * ct) - (nd * dw * ot))
    add(6, "DPC 40mm CC (1:1.5:3) with waterproofing (net)", 1, round(ocl, 2), ot, "-", dpc, "m²")

    below_gl = max(0.0, ed - pdp - f1d - f2d) * (ocl * ot + ce(ot) * ct)
    refill = max(0.0, ew - pcc - rr_foot - below_gl)
    add(7, "Refilling foundation trenches with earth", 1, "-", "-", "-", refill, "m³")

    v = dict(ew=ew, sand_fill=sand_fill, pcc=pcc, rr_foot=rr_foot, pl_bw=pl_bw, dpc=dpc,
             fa=fa, bL=bL, bB=bB, ocl=ocl, cl=cl, ot=ot, ct=ct, nd=nd, dw=dw, dh=dh,
             nw=nw, ww=ww, wh=wh, nv=nv, vw=vw, vh=vh, sh=sh, sd=sd, pt=pt, prh=prh, ld=ld, sw=sw)
    return calc_part2(rows, add, v)
    
