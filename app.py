import streamlit as st
import pandas as pd

st.set_page_config(page_title="Plan & C/S Estimator", layout="centered")

st.title("🏗️ Plan & C/S Building Estimator")
st.caption("Upload your Floor Plan and Cross-Section (C/S) to generate a detailed quantity takeoff and cost estimate.")

# --- 1. Drawing Uploads ---
st.subheader("1. Upload Drawings")
col1, col2 = st.columns(2)
with col1:
    plan_file = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
    if plan_file:
        st.image(plan_file, caption="Floor Plan", use_container_width=True)
with col2:
    cs_file = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
    if cs_file:
        st.image(cs_file, caption="Cross-Section (C/S)", use_container_width=True)

# --- 2. Dimensions Input ---
st.subheader("2. Verify Dimensions")
st.info("Enter dimensions from your Plan & C/S below (in Phase 3, AI will auto-fill these from your uploaded images).")

with st.expander("📐 Dimensions from Floor Plan", expanded=True):
    p1, p2 = st.columns(2)
    centerline_len = p1.number_input("Total Wall Centreline Length (m)", min_value=1.0, value=36.0, step=0.5)
    wall_thick = p2.number_input("Wall Thickness (m)", min_value=0.10, value=0.23, step=0.01)
    plinth_area = p1.number_input("Plinth / Built-up Area (m²)", min_value=5.0, value=60.0, step=1.0)
    num_doors = p2.number_input("Number of Doors (1.0m × 2.1m)", min_value=0, value=4, step=1)
    num_windows = p1.number_input("Number of Windows (1.2m × 1.2m)", min_value=0, value=4, step=1)

with st.expander("📏 Dimensions from Cross-Section (C/S)", expanded=True):
    c1, c2 = st.columns(2)
    trench_width = c1.number_input("Foundation Trench Width (m)", min_value=0.30, value=0.90, step=0.05)
    exc_depth = c2.number_input("Excavation Depth below GL (m)", min_value=0.30, value=1.20, step=0.05)
    pcc_thick = c1.number_input("PCC Bed Thickness (m)", min_value=0.05, value=0.15, step=0.05)
    plinth_height = c2.number_input("Plinth Height above GL (m)", min_value=0.15, value=0.60, step=0.05)
    wall_height = c1.number_input("Floor-to-Ceiling Height (m)", min_value=2.0, value=3.0, step=0.1)
    slab_thick = c2.number_input("RCC Roof Slab Thickness (m)", min_value=0.08, value=0.125, step=0.005)

with st.expander("💰 Local Material & Labor Rates (₹)", expanded=False):
    r1, r2 = st.columns(2)
    rate_cement = r1.number_input("Cement (₹ per 50 kg bag)", value=380.0, step=10.0)
    rate_sand = r2.number_input("Sand (₹ per m³)", value=1800.0, step=50.0)
    rate_agg = r1.number_input("Aggregate (₹ per m³)", value=1600.0, step=50.0)
    rate_brick = r2.number_input("Bricks (₹ per brick)", value=9.0, step=0.5)
    rate_steel = r1.number_input("Steel (₹ per kg)", value=68.0, step=1.0)
    labor_pct = r2.slider("Labor Cost (% of Material Cost)", min_value=15, max_value=50, value=35)

# --- 3. Civil Engineering Calculations (Centre Line Method) ---
if st.button("Calculate Detailed Estimation", type="primary", use_container_width=True):
    # A. Work Quantities
    earthwork_m3 = centerline_len * trench_width * exc_depth
    pcc_m3 = centerline_len * trench_width * pcc_thick

    # Footing + Plinth Masonry
    below_gl_h = max(0.0, exc_depth - pcc_thick)
    footing_masonry_m3 = centerline_len * (wall_thick + 0.15) * below_gl_h
    plinth_masonry_m3 = centerline_len * wall_thick * plinth_height

    # Superstructure Brickwork with Deductions
    gross_wall_m3 = centerline_len * wall_thick * wall_height
    door_area = num_doors * (1.0 * 2.1)
    window_area = num_windows * (1.2 * 1.2)
    opening_deduction_m3 = (door_area + window_area) * wall_thick
    net_super_bw_m3 = max(0.0, gross_wall_m3 - opening_deduction_m3)
    total_bw_m3 = footing_masonry_m3 + plinth_masonry_m3 + net_super_bw_m3

    # RCC Roof Slab (M20 - 1:1.5:3)
    rcc_slab_m3 = plinth_area * slab_thick

    # Plastering (both sides of superstructure wall minus openings)
    plaster_m2 = max(0.0, (2 * centerline_len * wall_height) - 2 * (door_area + window_area))

    # Flooring (approx 85% of plinth area)
    flooring_m2 = plinth_area * 0.85

    # B. Material Breakdown (Wet to Dry Volume Conversion)
    # 1 m3 cement = 28.8 bags (50 kg each)
    # PCC 1:4:8 (sum=13, dry=1.54)
    pcc_dry = pcc_m3 * 1.54
    cement_pcc = (pcc_dry / 13) * 28.8
    sand_pcc = (pcc_dry * 4) / 13
    agg_pcc = (pcc_dry * 8) / 13

    # RCC M20 1:1.5:3 (sum=5.5, dry=1.54)
    rcc_dry = rcc_slab_m3 * 1.54
    cement_rcc = (rcc_dry / 5.5) * 28.8
    sand_rcc = (rcc_dry * 1.5) / 5.5
    agg_rcc = (rcc_dry * 3) / 5.5

    # Brickwork Mortar 1:6 (25% of brickwork volume, dry=1.33)
    bw_mortar_dry = total_bw_m3 * 0.25 * 1.33
    cement_bw = (bw_mortar_dry / 7) * 28.8
    sand_bw = (bw_mortar_dry * 6) / 7
    total_bricks = total_bw_m3 * 500

    # Plastering Mortar 1:5 (avg 13.5mm thick, dry=1.33)
    plaster_mortar_dry = plaster_m2 * 0.0135 * 1.33
    cement_plaster = (plaster_mortar_dry / 6) * 28.8
    sand_plaster = (plaster_mortar_dry * 5) / 6

    total_cement_bags = round(cement_pcc + cement_rcc + cement_bw + cement_plaster)
    total_sand_m3 = round(sand_pcc + sand_rcc + sand_bw + sand_plaster, 2)
    total_agg_m3 = round(agg_pcc + agg_rcc, 2)
    total_bricks = round(total_bricks)
    total_steel_kg = round(rcc_slab_m3 * 90)  # Standard thumb rule: ~90 kg/m3 for slab & lintels

    # C. Cost Calculation
    cost_cement = total_cement_bags * rate_cement
    cost_sand = total_sand_m3 * rate_sand
    cost_agg = total_agg_m3 * rate_agg
    cost_bricks = total_bricks * rate_brick
    cost_steel = total_steel_kg * rate_steel

    material_total = cost_cement + cost_sand + cost_agg + cost_bricks + cost_steel
    labor_cost = material_total * (labor_pct / 100.0)
    contingency = (material_total + labor_cost) * 0.05
    grand_total = material_total + labor_cost + contingency
    sqft_area = plinth_area * 10.7639
    cost_per_sqft = grand_total / sqft_area

    # --- 4. Display Results ---
    st.subheader("3. Estimation Summary")
    m1, m2 = st.columns(2)
    m1.metric("Total Estimated Cost", f"₹{grand_total:,.0f}")
    m2.metric("Cost per sq.ft", f"₹{cost_per_sqft:,.0f} / sq.ft")

    m3, m4 = st.columns(2)
    m3.metric("Cement Required", f"{total_cement_bags} bags")
    m4.metric("Bricks Required", f"{total_bricks:,} nos.")

    st.markdown("#### A. Itemized Work Quantities (Takeoff)")
    work_df = pd.DataFrame([
        {"Item of Work": "Earthwork in Excavation", "Quantity": round(earthwork_m3, 2), "Unit": "m³"},
        {"Item of Work": "PCC Bed (1:4:8)", "Quantity": round(pcc_m3, 2), "Unit": "m³"},
        {"Item of Work": "Foundation & Plinth Masonry", "Quantity": round(footing_masonry_m3 + plinth_masonry_m3, 2), "Unit": "m³"},
        {"Item of Work": "Superstructure Brickwork (Net after Deductions)", "Quantity": round(net_super_bw_m3, 2), "Unit": "m³"},
        {"Item of Work": "Less: Door & Window Deductions", "Quantity": round(opening_deduction_m3, 2), "Unit": "m³"},
        {"Item of Work": "RCC Roof Slab (M20)", "Quantity": round(rcc_slab_m3, 2), "Unit": "m³"},
        {"Item of Work": "Wall Plastering (Both Sides, Net)", "Quantity": round(plaster_m2, 2), "Unit": "m²"},
        {"Item of Work": "Flooring Area (Approx.)", "Quantity": round(flooring_m2, 2), "Unit": "m²"},
    ])
    st.dataframe(work_df, use_container_width=True, hide_index=True)

    st.markdown("#### B. Material & Cost BOQ (Abstract of Cost)")
    boq_df = pd.DataFrame([
        {"Material / Item": "Cement (50 kg bags)", "Quantity": total_cement_bags, "Unit": "Bags", "Rate (₹)": rate_cement, "Amount (₹)": round(cost_cement)},
        {"Material / Item": "River / M-Sand", "Quantity": total_sand_m3, "Unit": "m³", "Rate (₹)": rate_sand, "Amount (₹)": round(cost_sand)},
        {"Material / Item": "Coarse Aggregate (20mm)", "Quantity": total_agg_m3, "Unit": "m³", "Rate (₹)": rate_agg, "Amount (₹)": round(cost_agg)},
        {"Material / Item": "Standard Bricks", "Quantity": total_bricks, "Unit": "Nos.", "Rate (₹)": rate_brick, "Amount (₹)": round(cost_bricks)},
        {"Material / Item": "Reinforcement Steel (Fe500)", "Quantity": total_steel_kg, "Unit": "kg", "Rate (₹)": rate_steel, "Amount (₹)": round(cost_steel)},
        {"Material / Item": f"Labor Charges ({labor_pct}%)", "Quantity": 1, "Unit": "LS", "Rate (₹)": round(labor_cost), "Amount (₹)": round(labor_cost)},
        {"Material / Item": "Contingencies (5%)", "Quantity": 1, "Unit": "LS", "Rate (₹)": round(contingency), "Amount (₹)": round(contingency)},
        {"Material / Item": "GRAND TOTAL", "Quantity": "-", "Unit": "-", "Rate (₹)": "-", "Amount (₹)": round(grand_total)},
    ])
    st.dataframe(boq_df, use_container_width=True, hide_index=True)

    # Download BOQ as CSV
    csv_data = boq_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download BOQ Report (CSV / Excel)",
        data=csv_data,
        file_name="building_estimation_boq.csv",
        mime="text/csv",
        use_container_width=True,
  )
  
