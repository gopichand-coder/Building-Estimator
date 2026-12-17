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
            "Quantity": round(qty, 2) if isinstance(qty, (
            
