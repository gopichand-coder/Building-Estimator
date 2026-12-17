import streamlit as st
from calc import run_estimation
from ai_reader import extract_dimensions
from view3d import build_3d_figure

st.set_page_config(page_title="AI Plan & C/S Estimator", layout="wide")
st.title("🏗️ AI Plan & C/S Building Estimator")
st.caption("Upload Plan & C/S → Tap AI Extract → Get Textbook Estimate, Materials, Cost, Time & 360° 3D View.")

DEFAULTS = {
    "outer_cl": 31.40, "n_cross": 2, "cross_len": 10.80, "outer_t": 0.30, "cross_t": 0.30,
    "bldg_L": 8.90, "bldg_B": 7.40, "floor_area": 53.20,
    "n_doors": 4, "door_w": 1.0, "door_h": 2.0,
    "n_windows": 6, "win_w": 1.0, "win_h": 1.25, "n_vents": 0,
    "trench_w": 1.00, "exc_depth": 0.90, "pcc_d": 0.30,
    "f1_w": 0.60, "f1_d": 0.60, "s2_w": 0.0, "s2_d": 0.0, "s3_w": 0.0, "s3_d": 0.0,
    "f2_w": 0.45, "plinth_h": 0.45,
    "super_h": 3.00, "slab_d": 0.12, "parapet_t": 0.0, "parapet_h": 0.0,
    "lintel_d": 0.15, "sunshade_w": 0.0, "sand_fill_d": 0.45,
    "has_verandah": False, "ver_open_len": 0.0, "n_pillars": 0, "pillar_w": 0.30,
}

FIG_213 = {
    "outer_cl": 20.20, "n_cross": 1, "cross_len": 4.20, "outer_t": 0.30, "cross_t": 0.30,
    "bldg_L": 5.90, "bldg_B": 4.80, "floor_area": 12.60,
    "n_doors": 2, "door_w": 1.0, "door_h": 2.1,
    "n_windows": 4, "win_w": 1.2, "win_h": 1.2, "n_vents": 0,
    "trench_w": 1.00, "exc_depth": 1.00, "pcc_d": 0.30,
    "f1_w": 0.80, "f1_d": 0.15, "s2_w": 0.70, "s2_d": 0.15, "s3_w": 0.60, "s3_d": 0.15,
    "f2_w": 0.40, "plinth_h": 0.80,
    "super_h": 3.00, "slab_d": 0.12, "parapet_t": 0.10, "parapet_h": 0.90,
    "lintel_d": 0.15, "sunshade_w": 0.0, "sand_fill_d": 0.45,
    "has_verandah": True, "ver_open_len": 6.20, "n_pillars": 3, "pillar_w": 0.30,
}

for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Quick demo presets for tech fest stage
p1, p2 = st.columns(2)
if p1.button("📘 Load Fig. 2.13 (Room + Verandah)", use_container_width=True):
    for k, v in FIG_213.items():
        st.session_state[k] = v
    st.session_state["ai_notes"] = "Loaded exact textbook Fig. 2.13 dimensions!"
    st.rerun()
if p2.button("📗 Load Fig. 2.17 (1BHK)", use_container_width=True):
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    st.session_state["ai_notes"] = "Loaded exact textbook Fig. 2.17 dimensions!"
    st.rerun()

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
                        if k == "has_verandah":
                            st.session_state[k] = bool(ext[k])
                        elif k.startswith("n_"):
                            st.session_state[k] = max(0, int(round(float(ext[k]))))
                        else:
                            st.session_state[k] = max(0.0, float(ext[k]))
                st.session_state["ai_notes"] = ext.get("notes", "Dimensions extracted!")
                st.rerun()
            except Exception as e:
                st.error(f"Could not extract: {e}")

if st.session_state.get("ai_notes"):
    st.success(f"✅ {st.session_state['ai_notes']}")

st.subheader("2. Verify Extracted Dimensions")
d = {}
with st.expander("📐 Floor Plan Dimensions", expanded=False):
    c1, c2 = st.columns(2)
    d["outer_cl"] = c1.number_input("Outer Wall Centreline (m)", min_value=0.0, step=0.1, key="outer_cl")
    d["n_cross"] = c2.number_input("No. of Cross/Partition Walls", min_value=0, step=1, key="n_cross")
    d["cross_len"] = c1.number_input("Total Cross Walls Clear Length (m)", min_value=0.0, step=0.1, key="cross_len")
    d["outer_t"] = c2.number_input("Outer Wall Thickness (m)", min_value=0.0, step=0.05, key="outer_t")
    d["cross_t"] = c1.number_input("Cross Wall Thickness (m)", min_value=0.0, step=0.05, key="cross_t")
    d["bldg_L"] = c2.number_input("Building Outer Length (m)", min_value=0.0, step=0.1, key="bldg_L")
    d["bldg_B"] = c1.number_input("Building Outer Breadth (m)", min_value=0.0, step=0.1, key="bldg_B")
    d["floor_area"] = c2.number_input("Internal Floor Area (m²)", min_value=0.0, step=0.5, key="floor_area")
    d["n_doors"] = c1.number_input("No. of Doors", min_value=0, step=1, key="n_doors")
    d["door_w"] = c2.number_input("Door Width (m)", min_value=0.0, step=0.1, key="door_w")
    d["door_h"] = c1.number_input("Door Height (m)", min_value=0.0, step=0.1, key="door_h")
    d["n_windows"] = c2.number_input("No. of Windows", min_value=0, step=1, key="n_windows")
    d["win_w"] = c1.number_input("Window Width (m)", min_value=0.0, step=0.1, key="win_w")
    d["win_h"] = c2.number_input("Window Height (m)", min_value=0.0, step=0.05, key="win_h")
    d["n_vents"] = c1.number_input("No. of Ventilators", min_value=0, step=1, key="n_vents")

with st.expander("📏 Cross-Section (C/S) Dimensions", expanded=False):
    c1, c2 = st.columns(2)
    d["trench_w"] = c1.number_input("Trench / PCC Width (m)", min_value=0.0, step=0.05, key="trench_w")
    d["exc_depth"] = c2.number_input("Excavation Depth (m)", min_value=0.0, step=0.05, key="exc_depth")
    d["pcc_d"] = c1.number_input("PCC Bed Depth (m)", min_value=0.0, step=0.05, key="pcc_d")
    d["f1_w"] = c2.number_input("RR / 1st Footing Width (m)", min_value=0.0, step=0.05, key="f1_w")
    d["f1_d"] = c1.number_input("RR / 1st Footing Depth (m)", min_value=0.0, step=0.05, key="f1_d")
    d["f2_w"] = c2.number_input("Plinth / Basement Width (m)", min_value=0.0, step=0.05, key="f2_w")
    d["plinth_h"] = c1.number_input("Plinth / Basement Height (m)", min_value=0.0, step=0.05, key="plinth_h")
    d["super_h"] = c2.number_input("Superstructure Height (m)", min_value=0.0, step=0.1, key="super_h")
    d["slab_d"] = c1.number_input("RCC Slab Thickness (m)", min_value=0.0, step=0.01, key="slab_d")
    d["parapet_t"] = c2.number_input("Parapet Thickness (m)", min_value=0.0, step=0.05, key="parapet_t")
    d["parapet_h"] = c1.number_input("Parapet Height (m)", min_value=0.0, step=0.05, key="parapet_h")
    d["lintel_d"] = c2.number_input("Lintel Depth (m)", min_value=0.0, step=0.05, key="lintel_d")
    d["sunshade_w"] = c1.number_input("Sunshade Width (m)", min_value=0.0, step=0.05, key="sunshade_w")
    d["sand_fill_d"] = c2.number_input("Sand Fill Depth (m)", min_value=0.0, step=0.05, key="sand_fill_d")

with st.expander("🪜 3-Step Footing & Open Verandah", expanded=False):
    c1, c2 = st.columns(2)
    d["s2_w"] = c1.number_input("2nd Footing Step Width (m)", min_value=0.0, step=0.05, key="s2_w")
    d["s2_d"] = c2.number_input("2nd Footing Step Depth (m)", min_value=0.0, step=0.05, key="s2_d")
    d["s3_w"] = c1.number_input("3rd Footing Step Width (m)", min_value=0.0, step=0.05, key="s3_w")
    d["s3_d"] = c2.number_input("3rd Footing Step Depth (m)", min_value=0.0, step=0.05, key="s3_d")
    d["has_verandah"] = st.checkbox("Has Open Verandah (with brick pillars)?", key="has_verandah")
    if d["has_verandah"]:
        d["ver_open_len"] = c1.number_input("Open Verandah Length (m)", min_value=0.0, step=0.1, key="ver_open_len")
        d["n_pillars"] = c2.number_input("No. of Brick Pillars", min_value=0, step=1, key="n_pillars")
        d["pillar_w"] = st.number_input("Pillar Size (m)", min_value=0.1, step=0.05, key="pillar_w")
    else:
        d["ver_open_len"], d["n_pillars"], d["pillar_w"] = 0.0, 0, 0.30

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
    d["contractor_pct"] = c2.number_input("Contractor Margin (%)", value=15.0, step=0.5)

meas_df, mat_df, cost_df, time_df, s = run_estimation(d)
st.subheader("3. Complete Estimation Results (Auto-Updated)")
k1, k2 = st.columns(2)
k1.metric("Grand Total Cost", f"₹{s['grand']:,.0f}")
k2.metric("Cost / sq.ft", f"₹{s['cost_sqft']:,.0f}")
k3, k4 = st.columns(2)
k3.metric("Cement Required", f"{s['cement']} bags")
k4.metric("Est. Build Time", f"{s['days']} days")

t1, t2, t3, t4, t5 = st.tabs(["🏠 3D View (360°)", "📋 Textbook Estimate", "🧱 Materials", "💰 Cost (₹)", "⏱️ Time Schedule"])
with t1:
    mode = st.radio("View Mode", ["Outside 360°", "Inside 360° Cutaway"], horizontal=True)
    st.plotly_chart(build_3d_figure(d, mode), use_container_width=True)
with t2:
    st.dataframe(meas_df, use_container_width=True, hide_index=True)
    st.download_button("Download Estimate (CSV)", meas_df.to_csv(index=False).encode(), "textbook_estimate.csv", "text/csv")
with t3:
    st.dataframe(mat_df, use_container_width=True, hide_index=True)
    st.download_button("Download Materials (CSV)", mat_df.to_csv(index=False).encode(), "materials.csv", "text/csv")
with t4:
    st.dataframe(cost_df, use_container_width=True, hide_index=True)
    st.download_button("Download Cost Abstract (CSV)", cost_df.to_csv(index=False).encode(), "cost_abstract.csv", "text/csv")
with t5:
    st.dataframe(time_df, use_container_width=True, hide_index=True)
    st.download_button("Download Time Schedule (CSV)", time_df.to_csv(index=False).encode(), "time_schedule.csv", "text/csv")
    
