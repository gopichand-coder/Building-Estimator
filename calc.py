import math
import pandas as pd
from calc_items import calc_22_items


def run_estimation(d):
    meas_df, v = calc_22_items(d)

    # --- Materials (Wet to Dry) ---
    tot_bw = v["pl_bw"] + v["sup_bw"] + v["par_bw"]
    pcc_d = (v["pcc"] + v["fa"] * 0.075) * 1.54
    rcc_d = (v["rcc"] + v["dpc"] * 0.04) * 1.54
    rr_m = v["rr_foot"] * 0.33 * 1.33
    bw_m = tot_bw * 0.25 * 1.33
    pl_m = (v["int_pl"] * 0.012 + v["ext_pl"] * 0.015 + v["ceil_pl"] * 0.012) * 1.33

    cem = round(((pcc_d / 13) + (rcc_d / 5.5) + (rr_m / 7) + (bw_m / 7) + (pl_m / 6)) * 28.8)
    snd = round((pcc_d * 4 / 13) + (rcc_d * 1.5 / 5.5) + (rr_m * 6 / 7) + (bw_m * 6 / 7) + (pl_m * 5 / 6) + v["sand_fill"], 2)
    agg40 = round(pcc_d * 8 / 13, 2)
    agg20 = round(rcc_d * 3 / 5.5, 2)
    rr_st = round(v["rr_foot"] * 1.10, 2)
    brk = round(tot_bw * 500)
    pnt_L = round((v["pw"] / 10.0) + (v["p_wood"] / 12.0), 1)
    stl = round(v["steel_kg"])

    mat_df = pd.DataFrame([
        {"Material": "Cement (50 kg bags)", "Qty": cem, "Unit": "Bags"},
        {"Material": "River / M-Sand (incl. filling)", "Qty": snd, "Unit": "m³"},
        {"Material": "40mm HBG Metal (PCC)", "Qty": agg40, "Unit": "m³"},
        {"Material": "20mm Coarse Aggregate (RCC)", "Qty": agg20, "Unit": "m³"},
        {"Material": "RR Stone (Footings)", "Qty": rr_st, "Unit": "m³"},
        {"Material": "Standard Bricks (500/m³)", "Qty": brk, "Unit": "Nos."},
        {"Material": "Fe 500 Steel Reinforcement", "Qty": stl, "Unit": "kg"},
        {"Material": "Timber (Chowkhats)", "Qty": round(v["wood_m3"], 3), "Unit": "m³"},
        {"Material": "Flooring & Skirting Tiles", "Qty": round((v["fa"] + v["skirt"]) * 1.05, 1), "Unit": "m²"},
        {"Material": "Paint / Emulsion / Enamel", "Qty": pnt_L, "Unit": "Litres"},
    ])

    # --- Cost Estimation (₹) ---
    c_cem, c_snd = cem * d["r_cem"], snd * d["r_snd"]
    c_agg = (agg40 + agg20) * d["r_agg"]
    c_rr = rr_st * 1100
    c_brk, c_stl = brk * d["r_brk"], stl * d["r_stl"]
    c_dw = v["op_a"] * d["r_dw"]
    c_tile = (v["fa"] + v["skirt"]) * 750
    c_pnt = pnt_L * 320
    mat_t = c_cem + c_snd + c_agg + c_rr + c_brk + c_stl + c_dw + c_tile + c_pnt
    lab = mat_t * (d["labor_pct"] / 100.0)
    sub = mat_t + lab
    wat, elc = sub * (d["water_pct"] / 100.0), sub * (d["elec_pct"] / 100.0)
    con = (sub + wat + elc) * (d["contractor_pct"] / 100.0)
    grand = sub + wat + elc + con

    cost_df = pd.DataFrame([
        {"Item": "Cement (50 kg bags)", "Qty": cem, "Amount (₹)": round(c_cem)},
        {"Item": "River / M-Sand", "Qty": snd, "Amount (₹)": round(c_snd)},
        {"Item": "Coarse Aggregate (40mm+20mm)", "Qty": round(agg40 + agg20, 2), "Amount (₹)": round(c_agg)},
        {"Item": "RR Stone (Footings)", "Qty": rr_st, "Amount (₹)": round(c_rr)},
        {"Item": "Standard Bricks", "Qty": brk, "Amount (₹)": round(c_brk)},
        {"Item": "Fe 500 Steel", "Qty": stl, "Amount (₹)": round(c_stl)},
        {"Item": "Doors, Windows & Shutters", "Qty": round(v["op_a"], 2), "Amount (₹)": round(c_dw)},
        {"Item": "Flooring, Skirting & Weathering", "Qty": round(v["fa"] + v["skirt"], 1), "Amount (₹)": round(c_tile)},
        {"Item": "Painting & Varnishing", "Qty": pnt_L, "Amount (₹)": round(c_pnt)},
        {"Item": f"Labor Charges ({d['labor_pct']}%)", "Qty": "-", "Amount (₹)": round(lab)},
        {"Item": f"Water Supply & Sanitary ({d['water_pct']}%)", "Qty": "-", "Amount (₹)": round(wat)},
        {"Item": f"Electrification ({d['elec_pct']}%)", "Qty": "-", "Amount (₹)": round(elc)},
        {"Item": f"Contractor Margin ({d['contractor_pct']}%)", "Qty": "-", "Amount (₹)": round(con)},
        {"Item": "GRAND TOTAL", "Qty": "-", "Amount (₹)": round(grand)},
    ])

    # --- Time Schedule (Days & Phases) ---
    d1 = max(4, math.ceil(v["ew"] / 6.0) + math.ceil((v["pcc"] + v["rr_foot"]) / 3.0))
    d2 = max(4, math.ceil((v["pl_bw"] + v["sand_fill"]) / 3.5) + 2)
    d3 = max(7, math.ceil((v["sup_bw"] + v["par_bw"]) / 3.0))
    d4 = max(18, math.ceil(v["fw"] / 12.0) + math.ceil(v["rcc"] / 4.0) + 14)
    d5 = max(6, math.ceil((v["int_pl"] + v["ext_pl"] + v["ceil_pl"]) / 35.0))
    d6 = max(5, math.ceil((v["fa"] + v["weath"]) / 18.0))
    d7 = max(6, math.ceil(v["pw"] / 55.0) + 3)
    days = d1 + d2 + d3 + d4 + d5 + d6 + d7

    time_df = pd.DataFrame([
        {"Phase": "1. Excavation, PCC & RR Footings", "Days": d1, "Crew": "2 Masons + 4 Helpers"},
        {"Phase": "2. Plinth, Sand Fill, DPC & Refill", "Days": d2, "Crew": "2 Masons + 4 Helpers"},
        {"Phase": "3. Superstructure & Parapet Brickwork", "Days": d3, "Crew": "3 Masons + 5 Helpers"},
        {"Phase": "4. RCC Formwork, Steel, Cast & 14d Cure", "Days": d4, "Crew": "4 Carpenters/Benders"},
        {"Phase": "5. Internal, External & Ceiling Plaster", "Days": d5, "Crew": "3 Masons + 4 Helpers"},
        {"Phase": "6. Flooring, Skirting & Weathering", "Days": d6, "Crew": "2 Tile Masons + 3 Helpers"},
        {"Phase": "7. Doors, Plumbing, Elec & Painting", "Days": d7, "Crew": "Carpenters + Painters"},
        {"Phase": "TOTAL PROJECT DURATION", "Days": days, "Crew": f"~{round(days/30, 1)} Months"},
    ])
    summary = {"grand": grand, "cost_sqft": grand / (v["bL"] * v["bB"] * 10.7639), "cement": cem, "days": days}
    return meas_df, mat_df, cost_df, time_df, summary
    
