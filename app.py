import os
import streamlit as st
from calc_nb import calc_notebook_estimate
from calc_mct import calc_materials_cost_time
from ai_reader import extract_dimensions

logo_path = "logo.jpg" if os.path.exists("logo.jpg") else ("logo.png" if os.path.exists("logo.png") else None)
st.set_page_config(page_title="Building Estimator", page_icon=logo_path or "🏗️", layout="wide")

st.markdown("""
<style>
.hero {
    background: linear-gradient(135deg, #0b2c6b 0%, #1d5bb8 70%, #f2741f 100%);
    padding: 0.9rem 1.2rem;
    border-radius: 14px;
    color: white;
    margin-bottom: 0.9rem;
}
.hero h1 { margin: 0; font-size: 1.55rem; color: #ffffff !important; }
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.6rem;
    margin: 0.9rem 0;
}
.kpi {
    background: linear-gradient(145deg, #132238, #1d3557);
    border: 1px solid rgba(242,116,31,0.5);
    border-radius: 12px;
    padding: 0.7rem 0.6rem;
    text-align: center;
    color: white;
}
.kpi .lbl { font-size: 0.7rem; color: #b8c7e0; text-transform: uppercase; letter-spacing: 0.4px; }
.kpi .val { font-size: 1.2rem; font-weight: 700; color: #ff9f4a; margin-top: 0.15rem; }
div[data-testid="stRadio"] > div {
    background: #10203a;
    padding: 0.45rem;
    border-radius: 12px;
    border: 1px solid #2b4c7e;
}
</style>
""", unsafe_allow_html=True)

h1, h2 = st.columns([1, 6])
with h1:
    if logo_path:
        st.image(logo_path, width=64)
with h2:
    st.markdown('<div class="hero"><h1>Building Estimator</h1></div>', unsafe_allow_html=True)

DEFAULTS = {
    "tot_cl": 0.0, "n_t": 0, "n_x": 0, "outer_t": 0.0,
    "bldg_L": 0.0, "bldg_B": 0.0, "floor_area": 0.0, "inner_perim": 0.0,
    "trench_w": 0.0, "exc_depth": 0.0, "pcc_d": 0.0,
    "f1_w": 0.0, "f1_d": 0.0, "f2_w": 0.0, "f2_d": 0.0, "f3_w": 0.0, "f3_d": 0.0,
    "plinth_w": 0.0, "plinth_h": 0.0, "super_h": 0.0, "slab_d": 0.0,
    "parapet_t": 0.0, "parapet_h": 0.0,
    "n_doors": 0, "door_w": 0.0, "door_h": 0.0,
    "n_windows": 0, "win_w": 0.0, "win_h": 0.0,
    "n_w1": 0, "w1_w": 0.0, "w1_h": 0.0,
    "r_cem": 380.0, "r_snd": 1800.0, "r_agg": 1600.0, "r_brk": 9.0, "r_stl": 68.0, "r_dw": 4500.0,
    "labor_pct": 30.0, "water_pct": 12.5, "elec_pct": 7.0, "contractor_pct": 15.0,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v
if "page" not in st.session_state:
    st.session_state["page"] = "📐 Input & AI"

page = st.session_state["page"]

if page == "📐 Input & AI":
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

    if st.button("✨ Auto-Extract Dimensions (AI)", use_container_width=True, type="primary"):
        if not api_key:
            st.warning("Enter your Gemini API Key first.")
        elif not plan and not cs:
            st.warning("Upload a Floor Plan or Cross-Section first.")
        else:
            with st.spinner("Analyzing drawings..."):
                try:
                    ext = extract_dimensions(api_key, plan, cs)
                    if ext.get("outer_cl") and ext.get("cross_len"):
                        st.session_state["tot_cl"] = round(float(ext["outer_cl"]) + float(ext["cross_len"]) + int(ext.get("n_cross", 0)) * float(ext.get("outer_t", 0.30)), 2)
                    if ext.get("n_cross") is not None:
                        st.session_state["n_t"] = max(0, int(ext["n_cross"]) * 2)
                    for m_k, e_k in [("outer_t","outer_t"),("bldg_L","bldg_L"),("bldg_B","bldg_B"),("floor_area","floor_area"),
                                     ("trench_w","trench_w"),("exc_depth","exc_depth"),("pcc_d","pcc_d"),
                                     ("f1_w","f1_w"),("f1_d","f1_d"),("f2_w","s2_w"),("f2_d","s2_d"),
                                     ("f3_w","s3_w"),("f3_d","s3_d"),("plinth_w","f2_w"),("plinth_h","plinth_h"),
                                     ("super_h","super_h"),("slab_d","slab_d"),("parapet_t","parapet_t"),("parapet_h","parapet_h"),
                                     ("n_doors","n_doors"),("door_w","door_w"),("door_h","door_h"),
                                     ("n_windows","n_windows"),("win_w","win_w"),("win_h","win_h")]:
                        if e_k in ext and ext[e_k] is not None:
                            st.session_state[m_k] = max(0, int(round(float(ext[e_k])))) if m_k.startswith("n_") else max(0.0, float(ext[e_k]))
                    st.session_state["ai_notes"] = ext.get("notes", "Extracted! Verify below.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not extract: {e}")

    if st.session_state.get("ai_notes"):
        st.success(f"✅ {st.session_state['ai_notes']}")

    st.subheader("2. Verify Dimensions")
    with st.expander("📏 Centre-Line & Plan Dimensions", expanded=False):
        c1, c2 = st.columns(2)
        c1.number_input("Total Centre-Line ΣL_c/c (m)", min_value=0.0, step=0.1, key="tot_cl")
        c2.number_input("No. of T-Junctions (n)", min_value=0, step=1, key="n_t")
        c1.number_input("No. of Cross-Junctions", min_value=0, step=1, key="n_x")
        c2.number_input("Wall Thickness t (m)", min_value=0.0, step=0.05, key="outer_t")
        c1.number_input("Out-to-Out Length L_out (m)", min_value=0.0, step=0.1, key="bldg_L")
        c2.number_input("Out-to-Out Breadth B_out (m)", min_value=0.0, step=0.1, key="bldg_B")
        c1.number_input("Total Inner Floor Area (m²)", min_value=0.0, step=0.5, key="floor_area")
        c2.number_input("Total Inner Room Perimeter (m)", min_value=0.0, step=0.5, key="inner_perim")

    with st.expander("🧱 Cross-Section Layers (Bottom to Top)", expanded=False):
        c1, c2 = st.columns(2)
        c1.number_input("Trench / PCC Width B_bed (m)", min_value=0.0, step=0.05, key="trench_w")
        c2.number_input("Total Excavation Depth D_total (m)", min_value=0.0, step=0.05, key="exc_depth")
        c1.number_input("PCC Bed Depth D_bed (m)", min_value=0.0, step=0.05, key="pcc_d")
        c2.number_input("Basement Width B_plinth (m)", min_value=0.0, step=0.05, key="plinth_w")
        c1.number_input("1st Footing Width (m)", min_value=0.0, step=0.05, key="f1_w")
        c2.number_input("1st Footing Depth (m)", min_value=0.0, step=0.05, key="f1_d")
        c1.number_input("2nd Footing Width (m)", min_value=0.0, step=0.05, key="f2_w")
        c2.number_input("2nd Footing Depth (m)", min_value=0.0, step=0.05, key="f2_d")
        c1.number_input("3rd Footing Width (m)", min_value=0.0, step=0.05, key="f3_w")
        c2.number_input("3rd Footing Depth (m)", min_value=0.0, step=0.05, key="f3_d")
        c1.number_input("Basement Height H_plinth (m)", min_value=0.0, step=0.05, key="plinth_h")
        c2.number_input("Superstructure Height H_wall (m)", min_value=0.0, step=0.1, key="super_h")
        c1.number_input("RCC Slab Thickness T_slab (m)", min_value=0.0, step=0.01, key="slab_d")
        c2.number_input("Parapet Thickness t_p (m)", min_value=0.0, step=0.05, key="parapet_t")
        c1.number_input("Parapet Height H_p (m)", min_value=0.0, step=0.05, key="parapet_h")

    with st.expander("🚪 Openings (D, W, W1)", expanded=False):
        c1, c2, c3 = st.columns(3)
        c1.number_input("Doors (D) Nos", min_value=0, step=1, key="n_doors")
        c2.number_input("Door Width (m)", min_value=0.0, step=0.1, key="door_w")
        c3.number_input("Door Height (m)", min_value=0.0, step=0.1, key="door_h")
        c1.number_input("Windows (W) Nos", min_value=0, step=1, key="n_windows")
        c2.number_input("Window W Width (m)", min_value=0.0, step=0.1, key="win_w")
        c3.number_input("Window W Height (m)", min_value=0.0, step=0.1, key="win_h")
        c1.number_input("Windows (W1) Nos", min_value=0, step=1, key="n_w1")
        c2.number_input("Window W1 Width (m)", min_value=0.0, step=0.1, key="w1_w")
        c3.number_input("Window W1 Height (m)", min_value=0.0, step=0.1, key="w1_h")

    with st.expander("💰 Rates (₹) & Provisions (%)", expanded=False):
        c1, c2 = st.columns(2)
        c1.number_input("Cement (₹/bag)", step=10.0, key="r_cem")
        c2.number_input("Sand (₹/m³)", step=50.0, key="r_snd")
        c1.number_input("Aggregate (₹/m³)", step=50.0, key="r_agg")
        c2.number_input("Bricks (₹/nos.)", step=0.5, key="r_brk")
        c1.number_input("Steel (₹/kg)", step=1.0, key="r_stl")
        c2.number_input("Doors & Windows (₹/m²)", step=100.0, key="r_dw")
        c1.number_input("Labor (%)", step=1.0, key="labor_pct")
        c2.number_input("Water Supply (%)", step=0.5, key="water_pct")
        c1.number_input("Electrification (%)", step=0.5, key="elec_pct")
        c2.number_input("Contractor Margin (%)", step=0.5, key="contractor_pct")

d = {k: st.session_state[k] for k in DEFAULTS}
has_data = (d["tot_cl"] > 0 or d["bldg_L"] > 0 or d["floor_area"] > 0)

if has_data:
    est_df, info = calc_notebook_estimate(d)
    mat_df, cost_df, time_df, s = calc_materials_cost_time(info, d)
else:
    s = {"grand": 0, "cost_sqft": 0, "cement": 0, "days": 0}
    est_df = mat_df = cost_df = time_df = None

if page == "📋 Estimation":
    st.subheader("Detailed Estimation Table (Items 1–13)")
    if not has_data:
        st.info("Upload Plan & C/S images and tap **Auto-Extract Dimensions (AI)** (or enter dimensions) to see results.")
    else:
        st.dataframe(est_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Estimation (CSV)", est_df.to_csv(index=False).encode(), "building_estimation.csv", "text/csv", use_container_width=True)

elif page == "🧱 Materials & Cost":
    if not has_data:
        st.info("Upload Plan & C/S images and tap **Auto-Extract Dimensions (AI)** (or enter dimensions) to see materials & cost.")
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Material Breakdown")
            st.dataframe(mat_df, use_container_width=True, hide_index=True)
            st.download_button("⬇️ Download Materials (CSV)", mat_df.to_csv(index=False).encode(), "materials.csv", "text/csv", use_container_width=True)
        with c2:
            st.subheader("Cost Abstract (₹)")
            st.dataframe(cost_df, use_container_width=True, hide_index=True)
            st.download_button("⬇️ Download Cost Abstract (CSV)", cost_df.to_csv(index=False).encode(), "cost_abstract.csv", "text/csv", use_container_width=True)

elif page == "⏱️ Time Schedule":
    st.subheader("Construction Time Schedule")
    if not has_data:
        st.info("Upload Plan & C/S images and tap **Auto-Extract Dimensions (AI)** (or enter dimensions) to see time schedule.")
    else:
        st.dataframe(time_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Time Schedule (CSV)", time_df.to_csv(index=False).encode(), "time_schedule.csv", "text/csv", use_container_width=True)

st.markdown(
    f"""<div class="kpi-grid">
      <div class="kpi"><div class="lbl">Grand Total</div><div class="val">₹{s['grand']:,.0f}</div></div>
      <div class="kpi"><div class="lbl">Cost / sq.ft</div><div class="val">₹{s['cost_sqft']:,.0f}</div></div>
      <div class="kpi"><div class="lbl">Cement</div><div class="val">{s['cement']} bags</div></div>
      <div class="kpi"><div class="lbl">Duration</div><div class="val">{s['days']} days</div></div>
    </div>""",
    unsafe_allow_html=True,
)

st.radio(
    "Navigation",
    ["📐 Input & AI", "📋 Estimation", "🧱 Materials & Cost", "⏱️ Time Schedule"],
    horizontal=True,
    label_visibility="collapsed",
    key="page",
        )
        
