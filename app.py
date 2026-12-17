import streamlit as st
from calc import run_estimation
from ai_reader import extract_dimensions

st.set_page_config(page_title="AI Plan & C/S Estimator", layout="wide")
st.title("🏗️ AI Plan & C/S Building Estimator")
st.caption("Upload Floor Plan & Cross-Section (C/S) → AI extracts dimensions → 22-Item Estimate, Materials, Cost & Time.")

DEFAULTS = {
    "outer_cl": 31.6, "cross_len": 6.0, "outer_t": 0.30, "cross_t": 0.20,
    "bldg_L": 9.8, "bldg_B": 6.6, "floor_area": 54.0,
    "n_doors": 2, "door_w": 1.0, "door_h": 2.0,
    "n_windows": 4, "win_w": 1.5, "win_h": 1.0, "n_vents": 2,
    "trench_w": 0.80, "exc_depth": 0.90, "pcc_d": 0.10,
    "f1_w": 0.60, "f1_d": 0.15, "f2_w": 0.45, "f2_d": 0.15,
    "plinth_h": 0.60, "super_h": 3.00, "slab_d": 0.125,
    "parapet_t": 0.20, "parapet_h": 0.90, "lintel_d": 0.15,
    "sunshade_w": 0.60, "sand_fill_d": 0.15,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

st.subheader("1. Upload Plan & Cross-Section (C/S)")
u1, u2 = st.columns(2)
with u1:
    plan = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
    if plan:
        st.image(plan, caption="Floor Plan", use_container_width=True)
with u2:
    cs = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
    if cs:
        st.image(cs, caption="Cross-Section (C/S)", use_container_width=True)

api_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not api_key:
    api_key = st.text_input("Gemini API Key (free from aistudio.google.com)", type="password")

if st.button("✨ Auto-Extract Dimensions from Drawings (AI)", use_container_width=True):
    if not api_key:
        st.warning("Please enter your free Gemini API Key above first.")
    elif not plan and not cs:
        st.warning("Please upload your Floor Plan and/or Cross-Section image first.")
    else:
        with st.spinner("Reading dimensions from your Plan & C/S diagrams..."):
            try:
                ext = extract_dimensions(api_key, plan, cs)
                for k in DEFAULTS:
                    if k in ext and ext[k] is not None:
                        st.session_state[k] = int(ext[k]) if k.startswith("n_") else float(ext[k])
                st.success(f"Dimensions extracted! {ext.get('notes', '')}")
            except Exception as e:
                st.error(f"Could not extract: {e}")

st.subheader("2. Verify Extracted Dimensions")
d = {}
with st.expander("📐 Floor Plan Dimensions", expanded=False):
    c1, c2 = st.columns(2)
    d["outer_cl"] = c1.number_input("Outer Wall Centreline (m)", 1.0, value=float(st.session_state["outer_cl"]), step=0.1)
    d["cross_len"] = c2.number_input("Cross Wall Length (m)", 0.0, value=float(st.session_state["cross_len"]), step=0.1)
    d["outer_t"] = c1.number_input("Outer Wall Thickness (m)", 0.10, value=float(st.session_state["outer_t"]), step=0.05)
    d["cross_t"] = c2.number_input("Cross Wall Thickness (m)", 0.10, value=float(st.session_state["cross_t"]), step=0.05)
    d["bldg_L"] = c1.number_input("Building Outer Length (m)", 1.0, value=float(st.session_state["bldg_L"]), step=0.1)
    d["bldg_B"] = c2.number_input("Building Outer Breadth (m)", 1.0, value=float(st.session_state["bldg_B"]), step=0.1)
    d["floor_area"] = c1.number_input("Internal Floor Area (m²)", 1.0, value=float(st.session_state["floor_area"]), step=1.0)
    d["n_doors"] = c2.number_input("No. of Doors", 0, value=int(st.session_state["n_doors"]), step=1)
    d["door_w"] = c1.number_input("Door Width (m)", 0.5, value=float(st.session_state["door_w"]), step=0.1)
    d["door_h"] = c2.number_input("Door Height (m)", 1.5, value=float(st.session_state["door_h"]), step=0.1)
    d["n_windows"] = c1.number_input("No. of Windows", 0, value=int(st.session_state["n_windows"]), step=1)
    d["win_w"] = c2.number_input("Window Width (m)", 0.4, value=float(st.session_state["win_w"]), step=0.1)
    d["win_h"] = c1.number_input("Window Height (m)", 0.4, value=float(st.session_state["win_h"]), step=0.1)
    d["n_vents"] = c2.number_input("No. of Ventilators", 0, value=int(st.session_state["n_vents"]), step=1)

with st.expander("📏 Cross-Section (C/S) Dimensions", expanded=False):
    c1, c2 = st.columns(2)
    d["trench_w"] = c1.number_input("Trench / PCC Width (m)", 0.30, value=float(st.session_state["trench_w"]), step=0.05)
    d["exc_depth"] = c2.number_input("Excavation Depth (m)", 0.30, value=float(st.session_state["exc_depth"]), step=0.05)
    d["pcc_d"] = c1.number_input("PCC Bed Depth (m)", 0.05, value=float(st.session_state["pcc_d"]), step=0.05)
    d["f1_w"] = c2.number_input("1st Footing Width (m)", 0.20, value=float(st.session_state["f1_w"]), step=0.05)
    d["f1_d"] = c1.number_input("1st Footing Depth (m)", 0.05, value=float(st.session_state["f1_d"]), step=0.05)
    d["f2_w"] = c2.number_input("2nd Footing Width (m)", 0.20, value=float(st.session_state["f2_w"]), step=0.05)
    d["f2_d"] = c1.number_input("2nd Footing Depth (m)", 0.05, value=float(st.session_state["f2_d"]), step=0.05)
    d["plinth_h"] = c2.number_input("Plinth Wall Height (m)", 0.15, value=float(st.session_state["plinth_h"]), step=0.05)
    d["super_h"] = c1.number_input("Superstructure Height (m)", 2.0, value=float(st.session_state["super_h"]), step=0.1)
    d["slab_d"] = c2.number_input("RCC Slab Thickness (m)", 0.08, value=float(st.session_state["slab_d"]), step=0.01)
    d["parapet_t"] = c1.number_input("Parapet Thickness (m)", 0.10, value=float(st.session_state["parapet_t"]), step=0.05)
    d["parapet_h"] = c2.number_input("Parapet Height (m)", 0.0, value=float(st.session_state["parapet_h"]), step=0.05)
    d["lintel_d"] = c1.number_input("Lintel Depth (m)", 0.10, value=float(st.session_state["lintel_d"]), step=0.05)
    d["sunshade_w"] = c2.number_input("Sunshade Width (m)", 0.0, value=float(st.session_state["sunshade_w"]), step=0.05)
    d["sand_fill_d"] = c1.number_input("Sand Fill Depth (m)", 0.0, value=float(st.session_state["sand_fill_d"]), step=0.05)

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

if st.button("Generate 22-Item Estimate, Cost & Time Schedule", type="primary", use_container_width=True):
    meas_df, mat_df, cost_df, time_df, s = run_estimation(d)
    st.subheader("3. Complete Estimation Results")
    k1, k2 = st.columns(2)
    k1.metric("Grand Total Cost", f"₹{s['grand']:,.0f}")
    k2.metric("Cost / sq.ft", f"₹{s['cost_sqft']:,.0f}")
    k3, k4 = st.columns(2)
    k3.metric("Cement Required", f"{s['cement']} bags")
    k4.metric("Est. Build Time", f"{s['days']} days")

    t1, t2, t3, t4 = st.tabs(["📋 22-Item Estimate", "🧱 Materials", "💰 Cost (₹)", "⏱️ Time Schedule"])
    with t1:
        st.dataframe(meas_df, use_container_width=True, hide_index=True)
        st.download_button("Download 22-Item Estimate (CSV)", meas_df.to_csv(index=False).encode(), "22_item_estimate.csv", "text/csv")
    with t2:
        st.dataframe(mat_df, use_container_width=True, hide_index=True)
        st.download_button("Download Materials (CSV)", mat_df.to_csv(index=False).encode(), "materials.csv", "text/csv")
    with t3:
        st.dataframe(cost_df, use_container_width=True, hide_index=True)
        st.download_button("Download Cost Abstract (CSV)", cost_df.to_csv(index=False).encode(), "cost_abstract.csv", "text/csv")
    with t4:
        st.dataframe(time_df, use_container_width=True, hide_index=True)
        st.download_button("Download Time Schedule (CSV)", time_df.to_csv(index=False).encode(), "time_schedule.csv", "text/csv")
    
