import streamlit as st
from calc import run_estimation

st.set_page_config(page_title="Quantity Surveying Estimator", layout="wide")
st.title("🏗️ Plan & C/S Building Estimator")
st.caption("Generates Detailed Measurement Sheet (L × B × D), Material Breakdown, and Abstract of Cost.")

st.subheader("1. Upload Drawings")
u1, u2 = st.columns(2)
with u1:
    plan = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
    if plan:
        st.image(plan, caption="Floor Plan", use_container_width=True)
with u2:
    cs = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
    if cs:
        st.image(cs, caption="Cross-Section (C/S)", use_container_width=True)

st.subheader("2. Enter / Verify Dimensions")
d = {}

with st.expander("📐 Floor Plan Dimensions", expanded=True):
    c1, c2 = st.columns(2)
    d["outer_cl"] = c1.number_input("Outer Wall Centreline (m)", 1.0, value=31.60, step=0.1)
    d["cross_len"] = c2.number_input("Cross Wall Length (m)", 0.0, value=6.00, step=0.1)
    d["outer_t"] = c1.number_input("Outer Wall Thickness (m)", 0.10, value=0.30, step=0.05)
    d["cross_t"] = c2.number_input("Cross Wall Thickness (m)", 0.10, value=0.20, step=0.05)
    d["bldg_L"] = c1.number_input("Building Outer Length (m)", 1.0, value=9.80, step=0.1)
    d["bldg_B"] = c2.number_input("Building Outer Breadth (m)", 1.0, value=6.60, step=0.1)
    d["floor_area"] = c1.number_input("Internal Floor Area (m²)", 1.0, value=54.0, step=1.0)
    d["n_doors"] = c2.number_input("No. of Doors", 0, value=2, step=1)
    d["door_w"] = c1.number_input("Door Width (m)", 0.5, value=1.0, step=0.1)
    d["door_h"] = c2.number_input("Door Height (m)", 1.5, value=2.0, step=0.1)
    d["n_windows"] = c1.number_input("No. of Windows", 0, value=4, step=1)
    d["win_w"] = c2.number_input("Window Width (m)", 0.4, value=1.5, step=0.1)
    d["win_h"] = c1.number_input("Window Height (m)", 0.4, value=1.0, step=0.1)

with st.expander("📏 Cross-Section (C/S) Dimensions", expanded=True):
    c1, c2 = st.columns(2)
    d["trench_w"] = c1.number_input("Trench / PCC Width (m)", 0.30, value=0.80, step=0.05)
    d["exc_depth"] = c2.number_input("Excavation Depth (m)", 0.30, value=0.90, step=0.05)
    d["pcc_d"] = c1.number_input("PCC Bed Depth (m)", 0.05, value=0.10, step=0.05)
    d["f1_w"] = c2.number_input("1st Footing Width (m)", 0.20, value=0.60, step=0.05)
    d["f1_d"] = c1.number_input("1st Footing Depth (m)", 0.05, value=0.10, step=0.05)
    d["f2_w"] = c2.number_input("2nd Footing Width (m)", 0.20, value=0.40, step=0.05)
    d["f2_d"] = c1.number_input("2nd Footing Depth (m)", 0.05, value=0.10, step=0.05)
    d["plinth_h"] = c2.number_input("Plinth Wall Height (m)", 0.15, value=0.70, step=0.05)
    d["super_h"] = c1.number_input("Superstructure Height (m)", 2.0, value=3.20, step=0.1)
    d["slab_d"] = c2.number_input("RCC Slab Thickness (m)", 0.08, value=0.15, step=0.01)
    d["parapet_t"] = c1.number_input("Parapet Thickness (m)", 0.10, value=0.20, step=0.05)
    d["parapet_h"] = c2.number_input("Parapet Height (m)", 0.0, value=0.90, step=0.05)
    d["lintel_d"] = c1.number_input("Lintel Depth (m)", 0.10, value=0.20, step=0.05)
    d["sunshade_w"] = c2.number_input("Sunshade Width (m)", 0.0, value=0.60, step=0.05)
    d["sand_fill_d"] = c1.number_input("Sand Fill Depth (m)", 0.0, value=0.10, step=0.05)
    d["subfloor_d"] = c2.number_input("Sub-floor Concrete (m)", 0.0, value=0.10, step=0.05)

with st.expander("💰 Rates (₹) & Provisions (%)", expanded=False):
    c1, c2 = st.columns(2)
    d["r_cem"] = c1.number_input("Cement (₹/bag)", value=380.0, step=10.0)
    d["r_snd"] = c2.number_input("Sand (₹/m³)", value=1800.0, step=50.0)
    d["r_agg"] = c1.number_input("Aggregate (₹/m³)", value=1600.0, step=50.0)
    d["r_brk"] = c2.number_input("Bricks (₹/nos.)", value=9.0, step=0.5)
    d["r_stl"] = c1.number_input("Steel (₹/kg)", value=68.0, step=1.0)
    d["r_dw"] = c2.number_input("Doors & Windows (₹/m²)", value=4500.0, step=100.0)
    d["labor_pct"] = c1.number_input("Labor (%)", value=30.0, step=1.0)
    d["water_pct"] = c2.number_input("Water Supply (%)", value=12.5, step=0.5)
    d["elec_pct"] = c1.number_input("Electrification (%)", value=7.0, step=0.5)
    d["contractor_pct"] = c2.number_input("Contractor Margin (%)", value=10.0, step=0.5)

if st.button("Generate Complete Estimate", type="primary", use_container_width=True):
    meas_df, mat_df, cost_df, s = run_estimation(d)
    st.subheader("3. Estimation Results")
    k1, k2 = st.columns(2)
    k1.metric("Grand Total", f"₹{s['grand']:,.0f}")
    k2.metric("Cost / sq.ft", f"₹{s['cost_sqft']:,.0f}")
    k3, k4 = st.columns(2)
    k3.metric("Cement", f"{s['cement']} bags")
    k4.metric("Steel (1.5%)", f"{s['steel']:,} kg")

    t1, t2, t3 = st.tabs(["📋 Measurement Sheet", "🧱 Materials", "💰 Abstract of Cost"])
    with t1:
        st.dataframe(meas_df, use_container_width=True, hide_index=True)
        st.download_button("Download Measurement Sheet", meas_df.to_csv(index=False).encode(), "measurement_sheet.csv", "text/csv")
    with t2:
        st.dataframe(mat_df, use_container_width=True, hide_index=True)
    with t3:
        st.dataframe(cost_df, use_container_width=True, hide_index=True)
        st.download_button("Download Abstract of Cost", cost_df.to_csv(index=False).encode(), "abstract_of_cost.csv", "text/csv")
    
