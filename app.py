import streamlit as st
import pandas as pd

st.set_page_config(page_title="Quantity Surveying Estimator", layout="wide")

st.title("🏗️ Plan & C/S Detailed Building Estimator")
st.caption("Generates a Civil Engineering Measurement Sheet (L × B × D), Material Breakdown, and Abstract of Cost.")

# --- 1. Drawing Uploads ---
st.subheader("1. Upload Drawings")
u1, u2 = st.columns(2)
with u1:
    plan_file = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
    if plan_file:
        st.image(plan_file, caption="Floor Plan", use_container_width=True)
with u2:
    cs_file = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
    if cs_file:
        st.image(cs_file, caption="Cross-Section (C/S)", use_container_width=True)

# --- 2. Dimensions Input (Defaults match standard 2-room textbook example) ---
st.subheader("2. Enter / Verify Dimensions")

with st.expander("📐 Floor Plan Dimensions", expanded=True):
    p1, p2, p3 = st.columns(3)
    outer_cl = p1.number_input("Outer Wall Centreline Length (m)", min_value=1.0, value=31.60, step=0.1)
    cross_len = p2.number_input("Cross/Partition Wall Clear Length (m)", min_value=0.0, value=6.00, step=0.1)
    outer_t = p3.number_input("Outer Wall Thickness (m)", min_value=0.10, value=0.30, step=0.05)

    p4, p5, p6 = st.columns(3)
    cross_t = p4.number_input("Cross Wall Thickness (m)", min_value=0.10, value=0.20, step=0.05)
    bldg_L = p5.number_input("Overall Building Length (m)", min_value=1.0, value=9.80, step=0.1)
    bldg_B = p6.number_input("Overall Building Breadth (m)", min_value=1.0, value=6.60, step=0.1)

    p7, p8, p9 = st.columns(3)
    floor_area = p7.number_input("Total Internal Floor Area (m²)", min_value=1.0, value=54.0, step=1.0)
    n_doors = p8.number_input("No. of Doors", min_value=0, value=2, step=1)
    n_windows = p9.number_input("No. of Windows", min_value=0, value=4, step=1)

    p10, p11, p12, p13 = st.columns(4)
    door_w = p10.number_input("Door Width (m)", min_value=0.5, value=1.0, step=0.1)
    door_h = p11.number_input("Door Height (m)", min_value=1.5, value=2.0, step=0.1)
    win_w = p12.number_input("Window Width (m)", min_value=0.4, value=1.5, step=0.1)
    win_h = p13.number_input("Window Height (m)", min_value=0.4, value=1.0, step=0.1)

with st.expander("📏 Cross-Section (C/S) Dimensions", expanded=True):
    c1, c2, c3 = st.columns(3)
    trench_w = c1.number_input("Foundation Trench / PCC Width (m)", min_value=0.30, value=0.80, step=0.05)
    exc_depth = c2.number_input("Total Excavation Depth (m)", min_value=0.30, value=0.90, step=0.05)
    pcc_d = c3.number_input("Foundation Concrete (PCC) Depth (m)", min_value=0.05, value=0.10, step=0.05)

    c4, c5, c6, c7 = st.columns(4)
    f1_w = c4.number_input("1st Footing Width (m)", min_value=0.20, value=0.60, step=0.05)
    f1_d = c5.number_input("1st Footing Depth (m)", min_value=0.05, value=0.10, step=0.05)
    f2_w = c6.number_input("2nd Footing Width (m)", min_value=0.20, value=0.40, step=0.05)
    f2_d = c7.number_input("2nd Footing Depth (m)", min_value=0.05, value=0.10, step=0.05)

    c8, c9, c10 = st.columns(3)
    plinth_h = c8.number_input("Wall Height up to Plinth (m)", min_value=0.15, value=0.70, step=0.05)
    super_h = c9.number_input("Superstructure Wall Height (m)", min_value=2.0, value=3.20, step=0.1)
    slab_d = c10.number_input("RCC Roof Slab Thickness (m)", min_value=0.08, value=0.15, step=0.01)

    c11, c12, c13 = st.columns(3)
    parapet_t = c11.number_input("Parapet Wall Thickness (m)", min_value=0.10, value=0.20, step=0.05)
    parapet_h = c12.number_input("Parapet Wall Height (m)", min_value=0.0, value=0.90, step=0.05)
    lintel_d = c13.number_input("Lintel Depth (m)", min_value=0.10, value=0.20, step=0.05)

    c14, c15, c16 = st.columns(3)
    sunshade_w = c14.number_input("Sunshade Projection Width (m)", min_value=0.0, value=0.60, step=0.05)
    sand_fill_d = c15.number_input("Sand Filling Depth in Plinth (m)", min_value=0.0, value=0.10, step=0.05)
    subfloor_d = c16.number_input("Sub-floor Concrete Depth (m)", min_value=0.0, value=0.10, step=0.05)

with st.expander("💰 Rates (₹) & Provisions (%)", expanded=False):
    r1, r2, r3 = st.columns(3)
    rate_cement = r1.number_input("Cement (₹/50kg bag)", value=380.0, step=10.0)
    rate_sand = r2.number_input("Sand (₹/m³)", value=1800.0, step=50.0)
    rate_agg = r3.number_input("Aggregate (₹/m³)", value=1600.0, step=50.0)

    r4, r5, r6 = st.columns(3)
    rate_brick = r4.number_input("Bricks (₹/nos.)", value=9.0, step=0.5)
    rate_steel = r5.number_input("Steel (₹/kg)", value=68.0, step=1.0)
    rate_dw = r6.number_input("Doors & Windows (₹/m²)", value=4500.0, step=100.0)

    r7, r8, r9, r10 = st.columns(4)
    labor_pct = r7.number_input("Labor (% of Materials)", value=30.0, step=1.0)
    water_pct = r8.number_input("Water Supply & Sanitary (%)", value=12.5, step=0.5)
    elec_pct = r9.number_input("Electrification (%)", value=7.0, step=0.5)
    contractor_pct = r10.number_input("Contractor Margin (%)", value=10.0, step=0.5)

# Helper to calculate cross wall length with T-junction deduction
def cross_eff(w):
    if cross_len <= 0:
        return 0.0
    return max(0.0, round(cross_len + outer_t - w, 2))

if st.button("Generate Complete Quantity Surveying Estimate", type="primary", use_container_width=True):
    rows = []
    def add_row(item_no, desc, no, L, B, D, qty, total=""):
        rows.append({
            "Item No.": item_no,
            "Description of Item": desc,
            "No.": no,
            "L (m)": L,
            "B (m)": B,
            "D/H (m)": D,
            "Quantity": round(qty, 2) if isinstance(qty, (int, float)) else qty,
            "Total": total,
        })

    # 1. Earthwork in Excavation
    ew_outer = outer_cl * trench_w * exc_depth
    ew_cross_L = cross_eff(trench_w)
    ew_cross = ew_cross_L * trench_w * exc_depth
    ew_steps = 1.20 * 0.70 * 0.30
    ew_total = ew_outer + ew_cross + ew_steps
    add_row("1", "Earthwork in excavation — Outer wall centreline", 1, outer_cl, trench_w, exc_depth, ew_outer)
    if cross_len > 0:
        add_row("", "Cross wall between rooms (junction deducted)", 1, ew_cross_L, trench_w, exc_depth, ew_cross)
    add_row("", "Steps foundation excavation", 1, 1.20, 0.70, 0.30, ew_steps, f"{ew_total:.2f} m³")

    # 2. Cement Concrete (1:5:10) in Foundation
    pcc_outer = outer_cl * trench_w * pcc_d
    pcc_cross_L = cross_eff(trench_w)
    pcc_cross = pcc_cross_L * trench_w * pcc_d
    pcc_steps = 1.20 * 0.70 * pcc_d
    pcc_total = pcc_outer + pcc_cross + pcc_steps
    add_row("2", "Cement Concrete (1:5:10) in foundation — Outer wall", 1, outer_cl, trench_w, pcc_d, pcc_outer)
    if cross_len > 0:
        add_row("", "Cross wall (junction deducted)", 1, pcc_cross_L, trench_w, pcc_d, pcc_cross)
    add_row("", "Under steps", 1, 1.20, 0.70, pcc_d, pcc_steps, f"{pcc_total:.2f} m³")

    # 3. Brickwork in Foundation & Plinth (C.M. 1:6)
    f1_outer = outer_cl * f1_w * f1_d
    f1_cross_L = cross_eff(f1_w)
    f1_cross = f1_cross_L * max(0.20, f1_w - 0.20) * f1_d
    f2_outer = outer_cl * f2_w * f2_d
    f2_cross_L = cross_eff(f2_w)
    f2_cross = f2_cross_L * max(0.20, f2_w - 0.10) * f2_d
    pl_outer = outer_cl * outer_t * plinth_h
    pl_cross_L = cross_eff(outer_t)
    pl_cross = pl_cross_L * cross_t * plinth_h
    step1 = 1.0 * 0.60 * 0.20
    step2 = 1.0 * 0.30 * 0.20
    fp_bw_total = f1_outer + f1_cross + f2_outer + f2_cross + pl_outer + pl_cross + step1 + step2

    add_row("3", "Brickwork in foundation & plinth (C.M. 1:6) — 1st Footing Outer", 1, outer_cl, f1_w, f1_d, f1_outer)
    if cross_len > 0:
        add_row("", "1st Footing Cross wall", 1, f1_cross_L, round(max(0.20, f1_w - 0.20), 2), f1_d, f1_cross)
    add_row("", "2nd Footing Outer wall", 1, outer_cl, f2_w, f2_d, f2_outer)
    if cross_len > 0:
        add_row("", "2nd Footing Cross wall", 1, f2_cross_L, round(max(0.20, f2_w - 0.10), 2), f2_d, f2_cross)
    add_row("", "Wall up to plinth level — Outer wall", 1, outer_cl, outer_t, plinth_h, pl_outer)
    if cross_len > 0:
        add_row("", "Wall up to plinth level — Cross wall", 1, pl_cross_L, cross_t, plinth_h, pl_cross)
    add_row("", "Steps (1st step + 2nd step)", 1, 1.0, "0.60 / 0.30", 0.20, step1 + step2, f"{fp_bw_total:.2f} m³")

    # 4. 50mm Thick DPC (1:2:4)
    dpc_outer = outer_cl * outer_t
    dpc_ded_doors = -1 * n_doors * door_w * outer_t
    dpc_total = max(0.0, dpc_outer + dpc_ded_doors)
    add_row("4", "50mm thick DPC (1:2:4) — Outer wall centreline", 1, outer_cl, outer_t, "-", dpc_outer)
    add_row("", "Less: Deduct door portions", n_doors, door_w, outer_t, "-", dpc_ded_doors, f"{dpc_total:.2f} m²")

    # 5. Brickwork in Superstructure (C.M. 1:6) + Parapet - Deductions
    sup_outer = outer_cl * outer_t * super_h
    sup_cross = cross_len * cross_t * super_h
    parapet_cl = round(2 * (bldg_L - parapet_t) + 2 * (bldg_B - parapet_t), 2)
    parapet_vol = parapet_cl * parapet_t * parapet_h

    ded_doors = -1 * n_doors * door_w * outer_t * door_h
    ded_windows = -1 * n_windows * win_w * outer_t * win_h
    lintel_door_L = round(door_w + 0.40, 2)  # 0.20m bearing on each side
    lintel_win_L = round(win_w + 0.40, 2)
    ded_lintel_d = -1 * n_doors * lintel_door_L * outer_t * lintel_d
    ded_lintel_w = -1 * n_windows * lintel_win_L * outer_t * lintel_d
    sup_total = max(0.0, sup_outer + sup_cross + parapet_vol + ded_doors + ded_windows + ded_lintel_d + ded_lintel_w)

    add_row("5", "Brickwork in superstructure (C.M. 1:6) — Outer wall", 1, outer_cl, outer_t, super_h, sup_outer)
    if cross_len > 0:
        add_row("", "Cross wall", 1, cross_len, cross_t, super_h, sup_cross)
    add_row("", "Parapet wall around roof", 1, parapet_cl, parapet_t, parapet_h, parapet_vol)
    add_row("", "Less: Door openings", n_doors, door_w, outer_t, door_h, ded_doors)
    add_row("", "Less: Window openings", n_windows, win_w, outer_t, win_h, ded_windows)
    add_row("", "Less: Lintel over doors (0.20m bearing each side)", n_doors, lintel_door_L, outer_t, lintel_d, ded_lintel_d)
    add_row("", "Less: Lintel over windows (0.20m bearing each side)", n_windows, lintel_win_L, outer_t, lintel_d, ded_lintel_w, f"{sup_total:.2f} m³")

    # 6. Centering & Shuttering for RCC Work
    shut_slab_bot = bldg_L * bldg_B
    shut_slab_sides = 2 * (bldg_L + bldg_B) * slab_d
    shut_lintel_d = n_doors * (door_w * outer_t + 2 * lintel_door_L * lintel_d)
    shut_lintel_w = n_windows * (win_w * outer_t + 2 * lintel_win_L * lintel_d)
    shut_sunshade = (n_doors * (lintel_door_L * sunshade_w + 2 * sunshade_w * 0.10 + lintel_door_L * 0.10) +
                     n_windows * (lintel_win_L * sunshade_w + 2 * sunshade_w * 0.10 + lintel_win_L * 0.10))
    shut_total = shut_slab_bot + shut_slab_sides + shut_lintel_d + shut_lintel_w + shut_sunshade

    add_row("6", "Centering & Shuttering — RCC Roof slab bottom", 1, bldg_L, bldg_B, "-", shut_slab_bot)
    add_row("", "Roof slab side faces", 2, f"{bldg_L} + {bldg_B}", slab_d, "-", shut_slab_sides)
    add_row("", "Lintels (door & window bottoms + sides)", n_doors + n_windows, "-", "-", "-", shut_lintel_d + shut_lintel_w)
    add_row("", "Sunshades (bottom, sides & face)", n_doors + n_windows, "-", sunshade_w, 0.10, shut_sunshade, f"{shut_total:.2f} m²")

    # 7. R.C.C. Work (1:2:4 / M20)
    rcc_slab = bldg_L * bldg_B * slab_d
    rcc_lintel_d = n_doors * lintel_door_L * outer_t * lintel_d
    rcc_lintel_w = n_windows * lintel_win_L * outer_t * lintel_d
    rcc_sun_d = n_doors * lintel_door_L * sunshade_w * 0.10
    rcc_sun_w = n_windows * lintel_win_L * sunshade_w * 0.10
    rcc_total = rcc_slab + rcc_lintel_d + rcc_lintel_w + rcc_sun_d + rcc_sun_w

    add_row("7", "R.C.C. work (1:2:4 / M20) — Roof slab over rooms", 1, bldg_L, bldg_B, slab_d, rcc_slab)
    add_row("", "Lintels over doors & windows", n_doors + n_windows, "-", outer_t, lintel_d, rcc_lintel_d + rcc_lintel_w)
    add_row("", "Sunshades over doors & windows", n_doors + n_windows, "-", sunshade_w, 0.10, rcc_sun_d + rcc_sun_w, f"{rcc_total:.2f} m³")

    # 8. Steel Reinforcement (1.5% of RCC volume)
    steel_m3 = 0.015 * rcc_total
    steel_kg = round(steel_m3 * 7850)
    add_row("8", f"Steel Reinforcement (1.5% of RCC = {steel_kg:,} kg)", 1, "-", "-", "-", steel_m3, f"{steel_m3:.2f} m³ ({steel_kg:,} kg)")

    # 9. Wall Plastering 12mm (C.M. 1:6)
    outer_perim = round(2 * (bldg_L + bldg_B), 2)
    ext_h = round(super_h + slab_d + parapet_h, 2)
    pl_ext_walls = outer_perim * ext_h
    pl_parapet_top = parapet_cl * parapet_t
    pl_parapet_in = max(0.0, (parapet_cl - 4 * parapet_t)) * parapet_h
    pl_ext_ded = -1 * (n_doors * door_w * door_h + n_windows * win_w * win_h)
    pl_ext_total = max(0.0, pl_ext_walls + pl_parapet_top + pl_parapet_in + pl_ext_ded)

    inner_perim = round(outer_cl - 4 * outer_t + 2 * cross_len, 2)
    pl_int_walls = inner_perim * super_h
    pl_int_ded = -1 * (n_doors * door_w * door_h + n_windows * win_w * win_h)
    pl_int_total = max(0.0, pl_int_walls + pl_int_ded)
    pl_wall_total = pl_ext_total + pl_int_total

    add_row("9", "12mm Wall Plastering (C.M. 1:6) — Outside walls (A)", 1, outer_perim, "-", ext_h, pl_ext_walls)
    add_row("", "Top & inside of parapet wall", 1, parapet_cl, parapet_t, parapet_h, pl_parapet_top + pl_parapet_in)
    add_row("", "Inside rooms walls (B)", 1, inner_perim, "-", super_h, pl_int_walls)
    add_row("", "Less: Door & window deductions (both sides)", n_doors + n_windows, "-", "-", "-", pl_ext_ded + pl_int_ded, f"{pl_wall_total:.2f} m²")

    # 10. 6mm Ceiling Plastering (C.M. 1:3)
    ceil_sunshade = (n_doors * lintel_door_L + n_windows * lintel_win_L) * sunshade_w
    ceil_total = floor_area + ceil_sunshade
    add_row("10", "6mm Ceiling Plastering (C.M. 1:3) — Rooms ceiling", 1, "-", "-", "-", floor_area)
    add_row("", "Sunshades underside", n_doors + n_windows, "-", sunshade_w, "-", ceil_sunshade, f"{ceil_total:.2f} m²")

    # 11. Doors & Windows
    dw_doors = n_doors * door_w * door_h
    dw_wins = n_windows * win_w * win_h
    dw_total = dw_doors + dw_wins
    add_row("11", "Supplying & fixing Doors (country wood + fittings)", n_doors, door_w, "-", door_h, dw_doors)
    add_row("", "Supplying & fixing Windows", n_windows, win_w, "-", win_h, dw_wins, f"{dw_total:.2f} m²")

    # 12. Sand Filling in Plinth
    sand_fill_vol = floor_area * sand_fill_d
    add_row("12", "Filling in plinth with river sand under floors", 1, "-", "-", sand_fill_d, sand_fill_vol, f"{sand_fill_vol:.2f} m³")

    # 13. Sub-floor Concrete under Floors
    subfloor_vol = floor_area * subfloor_d
    add_row("13", "Foundation lime / PCC concrete under floors", 1, "-", "-", subfloor_d, subfloor_vol, f"{subfloor_vol:.2f} m³")

    # 14. 50mm C.C. Flooring (1:2:4)
    add_row("14", "50mm C.C. Flooring (1:2:4 mix)", 1, "-", "-", "-", floor_area, f"{floor_area:.2f} m²")

    # 15 & 16. White Washing & Colour Washing
    white_wash = pl_int_total + ceil_total
    colour_wash = pl_ext_total
    add_row("15", "White washing with lime (Inside walls + Ceiling)", 1, "-", "-", "-", white_wash, f"{white_wash:.2f} m²")
    add_row("16", "Colour washing on new work (Outside walls)", 1, "-", "-", "-", colour_wash, f"{colour_wash:.2f} m²")

    # --- Material Breakdown (Wet to Dry Conversion) ---
    total_bw = fp_bw_total + sup_total
    total_pcc = pcc_total + subfloor_vol
    total_rcc_all = rcc_total + (dpc_total * 0.05) + (floor_area * 0.05)

    # PCC 1:5:10 (sum=16, dry=1.54)
    pcc_dry = total_pcc * 1.54
    cem_pcc = (pcc_dry / 16) * 28.8
    snd_pcc = (pcc_dry * 5) / 16
    agg_pcc = (pcc_dry * 10) / 16

    # RCC / DPC / Flooring 1:2:4 (sum=7, dry=1.54)
    rcc_dry = total_rcc_all * 1.54
    cem_rcc = (rcc_dry / 7) * 28.8
    snd_rcc = (rcc_dry * 2) / 7
    agg_rcc = (rcc_dry * 4) / 7

    # Brickwork Mortar 1:6 (25% of brickwork, dry=1.33)
    bw_m_dry = total_bw * 0.25 * 1.33
    cem_bw = (bw_m_dry / 7) * 28.8
    snd_bw = (bw_m_dry * 6) / 7
    total_bricks = round(total_bw * 500)

    # Wall Plastering 12mm (1:6, dry=1.33) + Ceiling Plastering 6mm (1:3, dry=1.33)
    pl_w_dry = pl_wall_total * 0.012 * 1.33
    pl_c_dry = ceil_total * 0.006 * 1.33
    cem_pl = ((pl_w_dry / 7) + (pl_c_dry / 4)) * 28.8
    snd_pl = ((pl_w_dry * 6) / 7) + ((pl_c_dry * 3) / 4)

    total_cement_bags = round(cem_pcc + cem_rcc + cem_bw + cem_pl)
    total_sand_m3 = round(snd_pcc + snd_rcc + snd_bw + snd_pl + sand_fill_vol, 2)
    total_agg_m3 = round(agg_pcc + agg_rcc, 2)

    # --- Cost Calculation with Textbook Provisions (Items 17, 18, 19) ---
    c_cem = total_cement_bags * rate_cement
    c_snd = total_sand_m3 * rate_sand
    c_agg = total_agg_m3 * rate_agg
    c_brk = total_bricks * rate_brick
    c_stl = steel_kg * rate_steel
    c_dw = dw_total * rate_dw

    mat_total = c_cem + c_snd + c_agg + c_brk + c_stl + c_dw
    labor_cost = mat_total * (labor_pct / 100.0)
    building_subtotal = mat_total + labor_cost

    water_cost = building_subtotal * (water_pct / 100.0)
    elec_cost = building_subtotal * (elec_pct / 100.0)
    contractor_cost = (building_subtotal + water_cost + elec_cost) * (contractor_pct / 100.0)
    grand_total = building_subtotal + water_cost + elec_cost + contractor_cost
    cost_sqft = grand_total / (bldg_L * bldg_B * 10.7639)

    # --- Display Summary KPIs ---
    st.subheader("3. Estimation Results")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Grand Total Estimate", f"₹{grand_total:,.0f}")
    k2.metric("Cost per sq.ft", f"₹{cost_sqft:,.0f}")
    k3.metric("Cement Required", f"{total_cement_bags} bags")
    k4.metric("Steel (1.5% RCC)", f"{steel_kg:,} kg")

    tab1, tab2, tab3 = st.tabs(["📋 Detailed Measurement Sheet", "🧱 Material Breakdown", "💰 Abstract of Cost (₹)"])

    with tab1:
        meas_df = pd.DataFrame(rows)
        st.dataframe(meas_df, use_container_width=True, hide_index=True)
        st.download_button(
            "📥 Download Measurement Sheet (CSV / Excel)",
            meas_df.to_csv(index=False).encode("utf-8"),
            file_name="detailed_measurement_sheet.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with tab2:
        mat_df = pd.DataFrame([
            {"Material": "Cement (50 kg bags)", "Quantity": total_cement_bags, "Unit": "Bags"},
            {"Material": "River / M-Sand (incl. plinth filling)", "Quantity": total_sand_m3, "Unit": "m³"},
            {"Material": "Coarse Aggregate", "Quantity": total_agg_m3, "Unit": "m³"},
            {"Material": "Standard Bricks (500/m³)", "Quantity": total_bricks, "Unit": "Nos."},
            {"Material": "Reinforcement Steel (1.5% of RCC)", "Quantity": steel_kg, "Unit": "kg"},
            {"Material": "Doors & Windows Area", "Quantity": round(dw_total, 2), "Unit": "m²"},
        ])
        st.dataframe(mat_df, use_container_width=True, hide_index=True)

    with tab3:
        cost_df = pd.DataFrame([
            {"Item": "Cement (50 kg bags)", "Qty": total_cement_bags, "Unit": "Bags", "Rate (₹)": rate_cement, "Amount (₹)": round(c_cem)},
            {"Item": "River / M-Sand", "Qty": total_sand_m3, "Unit": "m³", "Rate (₹)": rate_sand, "Amount (₹)": round(c_snd)},
            {"Item": "Coarse Aggregate", "Qty": total_agg_m3, "Unit": "m³", "Rate (₹)": rate_agg, "Amount (₹)": round(c_agg)},
            {"Item": "Standard Bricks", "Qty": total_bricks, "Unit": "Nos.", "Rate (₹)": rate_brick, "Amount (₹)": round(c_brk)},
            {"Item": "Reinforcement Steel", "Qty": steel_kg, "Unit": "kg", "Rate (₹)": rate_steel, "Amount (₹)": round(c_stl)},
            {"Item": "Doors & Windows (Supply & Fixing)", "Qty": round(dw_total, 2), "Unit": "m²", "Rate (₹)": rate_dw, "Amount (₹)": round(c_dw)},
            {"Item": f"Labor Charges ({labor_pct}%)", "Qty": 1, "Unit": "LS", "Rate (₹)": "-", "Amount (₹)": round(labor_cost)},
            {"Item": f"17. Provision for Water Supply & Sanitary ({water_pct}%)", "Qty": 1, "Unit": "LS"
