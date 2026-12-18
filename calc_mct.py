import math
import pandas as pd


def calc_materials_cost_time(info, d):
    tot_bw = info["pl_bm"] + info["sup_net"] + info["par_v"]
    pcc_d = (info["pcc"] + info["fa"] * 0.075) * 1.54
    rcc_d = info["rcc"] * 1.54
    rr_m = info["rr"] * 0.33 * 1.33
    bw_m = tot_bw * 0.25 * 1.33
    pl_m = (info["int_net"] * 0.012 + info["ext_net"] * 0.012 + info["fa"] * 0.012 + info["par_in_a"] * 0.012) * 1.33

    cem = round(((pcc_d / 16) + (rcc_d / 5.5) + (rr_m / 5) + (bw_m / 6) + (pl_m / 6)) * 28.8)
    snd = round((pcc_d * 5 / 16) + (rcc_d * 1.5 / 5.5) + (rr_m * 4 / 5) + (bw_m * 5 / 6) + (pl_m * 5 / 6) + info["sand_fill"], 2)
    agg40 = round(pcc_d * 10 / 16, 2)
    agg20 = round(rcc_d * 3 / 5.5, 2)
    rr_st = round(info["rr"] * 1.10, 2)
    brk = round(tot_bw * 500)
    stl = int(info["steel_kg"])
    pnt_L = round((info["int_net"] + info["ext_net"] + info["fa"] + info["par_in_a"]) / 10.0, 1)

    mat_df = pd.DataFrame([
        {"Material": "Cement (50 kg bags)", "Quantity": cem, "Unit": "Bags"},
        {"Material": "River / M-Sand (incl. plinth fill)", "Quantity": snd, "Unit": "m³"},
        {"Material": "40mm HBG Metal (PCC)", "Quantity": agg40, "Unit": "m³"},
        {"Material": "20mm Coarse Aggregate (RCC)", "Quantity": agg20, "Unit": "m³"},
        {"Material": "RR Stone (Footings)", "Quantity": rr_st, "Unit": "m³"},
        {"Material": "Standard Bricks (500/m³)", "Quantity": brk, "Unit": "Nos."},
        {"Material": "Fe 500 Steel Reinforcement (1.5%)", "Quantity": stl, "Unit": "kg"},
        {"Material": "Flooring Tiles / Finish", "Quantity": round(info["fa"] * 1.05, 1), "Unit": "m²"},
        {"Material": "Paint / Whitewash / Emulsion", "Quantity": pnt_L, "Unit": "Litres"},
    ])

    c_cem, c_snd = cem * d["r_cem"], snd * d["r_snd"]
    c_agg = (agg40 + agg20) * d["r_agg"]
    c_rr, c_brk, c_stl = rr_st * 1100, brk * d["r_brk"], stl * d["r_stl"]
    c_dw = info["op_a"] * d["r_dw"]
    c_tile = info["fa"] * 750
    c_pnt = pnt_L * 320
    mat_t = c_cem + c_snd + c_agg + c_rr + c_brk + c_stl + c_dw + c_tile + c_pnt
    lab = mat_t * (d["labor_pct"] / 100.0)
    sub = mat_t + lab
    wat, elc = sub * (d["water_pct"] / 100.0), sub * (d["elec_pct"] / 100.0)
    con = (sub + wat + elc) * (d["contractor_pct"] / 100.0)
    grand = sub + wat + elc + con

    cost_df = pd.DataFrame([
        {"Item": "Cement (50 kg bags)", "Amount (₹)": round(c_cem)},
        {"Item": "River / M-Sand", "Amount (₹)": round(c_snd)},
        {"Item": "Coarse Aggregate (40mm + 20mm)", "Amount (₹)": round(c_agg)},
        {"Item": "RR Stone (Footings)", "Amount (₹)": round(c_rr)},
        {"Item": "Standard Bricks", "Amount (₹)": round(c_brk)},
        {"Item": "Fe 500 Steel", "Amount (₹)": round(c_stl)},
        {"Item": "Doors & Windows", "Amount (₹)": round(c_dw)},
        {"Item": "Flooring & Weather Proof Course", "Amount (₹)": round(c_tile)},
        {"Item": "Painting & Colour Wash", "Amount (₹)": round(c_pnt)},
        {"Item": f"Labor Charges ({d['labor_pct']}%)", "Amount (₹)": round(lab)},
        {"Item": f"Water Supply & Sanitary ({d['water_pct']}%)", "Amount (₹)": round(wat)},
        {"Item": f"Electrification ({d['elec_pct']}%)", "Amount (₹)": round(elc)},
        {"Item": f"Contractor Margin ({d['contractor_pct']}%)", "Amount (₹)": round(con)},
        {"Item": "GRAND TOTAL", "Amount (₹)": round(grand)},
    ])

    d1 = max(5, math.ceil(info["ew"] / 8.0) + math.ceil((info["pcc"] + info["rr"]) / 4.0))
    d2 = max(4, math.ceil((info["pl_bm"] + info["sand_fill"]) / 4.0) + 2)
    d3 = max(8, math.ceil((info["sup_net"] + info["par_v"]) / 3.5))
    d4 = max(18, math.ceil(info["rcc"] / 3.5) + 14)
    d5 = max(6, math.ceil((info["int_net"] + info["ext_net"] + info["fa"] + info["par_in_a"]) / 40.0))
    d6 = max(5, math.ceil((info["fa"] + info["wpc_a"]) / 20.0))
    d7 = max(5, math.ceil((info["int_net"] + info["ext_net"]) / 60.0) + 2)
    days = d1 + d2 + d3 + d4 + d5 + d6 + d7

    time_df = pd.DataFrame([
        {"Phase": "1. Excavation, PCC & RR Footings", "Days": d1, "Crew": "2 Masons + 4 Helpers"},
        {"Phase": "2. Basement Masonry & Sand Filling", "Days": d2, "Crew": "2 Masons + 4 Helpers"},
        {"Phase": "3. Superstructure & Parapet Brickwork", "Days": d3, "Crew": "3 Masons + 5 Helpers"},
        {"Phase": "4. RCC Slab Formwork, Steel & 14d Cure", "Days": d4, "Crew": "4 Carpenters/Benders"},
        {"Phase": "5. Internal, External & Ceiling Plaster", "Days": d5, "Crew": "3 Masons + 4 Helpers"},
        {"Phase": "6. Flooring & Weather Proof Course", "Days": d6, "Crew": "2 Tile Masons + 3 Helpers"},
        {"Phase": "7. Doors, Windows, Plumbing, Elec & Paint", "Days": d7, "Crew": "Carpenters + Painters"},
        {"Phase": "TOTAL PROJECT DURATION", "Days": days, "Crew": f"~{round(days/30, 1)} Months"},
    ])

    summary = {"grand": grand, "cost_sqft": grand / max(1.0, info["bL"] * info["bB"] * 10.7639), "cement": cem, "days": days}
    return mat_df, cost_df, time_df, summary
  
