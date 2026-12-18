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
    background: linear-gradient(135deg, #0b2c6b 0%, #1d5bb8 65%, #f2741f 100%);
    padding: 1.2rem 1.4rem;
    border-radius: 16px;
    color: white;
    margin-bottom: 1rem;
    box-shadow: 0 6px 18px rgba(11,44,107,0.28);
}
.hero h1 { margin: 0; font-size: 1.7rem; color: #ffffff !important; }
.hero p { margin: 0.25rem 0 0; font-size: 0.92rem; color: #eef4ff; }
.kpi {
    background: linear-gradient(145deg, #132238, #1d3557);
    border: 1px solid rgba(242,116,31,0.45);
    border-radius: 14px;
    padding: 0.9rem 1rem;
    text-align: center;
    color: white;
    margin-bottom: 0.7rem;
}
.kpi .lbl { font-size: 0.78rem; color: #b8c7e0; text-transform: uppercase; letter-spacing: 0.5px; }
.kpi .val { font-size: 1.35rem; font-weight: 700; color: #ff9f4a; margin-top: 0.2rem; }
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
        st.image(logo_path, width=72)
with h2:
    st.markdown(
        '<div class="hero"><h1>Building Estimator</h1>'
        '<p>IS 1200 Centre Line Method • Exact 13-Item Estimate • Materials • Cost • Time</p></div>',
        unsafe_allow_html=True,
    )

DEFAULTS = {
    "tot_cl": 66.20, "n_t": 8, "n_x": 0, "outer_t": 0.30,
    "bldg_L": 7.40, "bldg_B": 10.70, "floor_area": 62.80, "inner_perim": 70.60,
    "trench_w": 1.20, "exc_depth": 1.40, "pcc_d": 0.30,
    "f1_w": 0.90, "f1_d": 0.50, "f2_w": 0.60, "f2_d": 0.60, "f3_w": 0.0, "f3_d": 0.0,
    "plinth_w": 0.45, "plinth_h": 0.60, "super_h": 3.10, "slab_d": 0.12,
    "parapet_t": 0.10, "parapet_h": 0.60,
    "n_doors": 5, "door_w": 1.00, "door_h": 2.10,
    "n_windows": 6, "win_w": 1.20, "win_h": 1.20,
    "n_w1": 1, "w1_w": 1.20, "w1_h": 0.60,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

page = st.radio(
    "Choose Section",
    ["📐 Input & AI", "📋 Estimation", "🧱 Materials & Cost", "⏱️ Time Schedule"],
    horizontal=True,
    label_visibility="collapsed",
)

d = {k: st.session_state[k] for k in DEFAULTS}
d.update(
    r_cem=st.session_state.get("r_cem", 380.0),
    r_snd=st.session_state.get("r_snd", 1800.0),
    r_agg=st.session_state.get("r_agg", 1600.0),
    r_brk=st.session_state.get("r_brk", 9.0),
    r_stl=st.session_state.get("r_stl", 68.0),
    r_dw=st.session_state.get("r_dw", 4500.0),
    labor_pct=st.session_state.get("labor_pct", 30.0),
    water_pct=st.session_state.get("water_pct", 12.5),
    elec_pct=st.session_state.get("elec_pct", 7.0),
    contractor_pct=st.session_state.get("contractor_pct", 15.0),
)

est_df, info = calc_notebook_estimate(d)
mat_df, cost_df, time_df, s = calc_materials_cost_time(info, d)

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f'<div class="kpi"><div class="lbl">Grand Total</div><div class="val">₹{s["grand"]:,.0f}</div></div>', unsafe_allow_html=True)
k2.markdown(f'<div class="kpi"><div class="lbl">Cost / sq.ft</div><div class="val">₹{s["cost_sqft"]:,.0f}</div></div>', unsafe_allow_html=True)
k3.markdown(f'<div class="kpi"><div class="lbl">Cement</div><div class="val">{s["cement"]} bags</div></div>', unsafe_allow_html=True)
k4.markdown(f'<div class="kpi"><div class="lbl">Duration</div><div class="val">{s["days"]} days</div></div>', unsafe_allow_html=True)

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

    st.subheader("2. Verify Plan & Cross-Section Dimensions")
    with st.expander("📏 Centre-Line & Plan Dimensions", expanded=True):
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
        c1.number_input("Cement (₹/bag)", value=380.0, step=10.0, key="r_cem")
        c2.number_input("Sand (₹/m³)", value=1800.0, step=50.0, key="r_snd")
        c1.number_input("Aggregate (₹/m³)", value=1600.0, step=50.0, key="r_agg")
        c2.number_input("Bricks (₹/nos.)", value=9.0, step=0.5, key="r_brk")
        c1.number_input("Steel (₹/kg)", value=68.0, step=1.0, key="r_stl")
        c2.number_input("Doors & Windows (₹/m²)", value=4500.0, step=100.0, key="r_dw")
        c1.number_input("Labor (%)", value=30.0, step=1.0, key="labor_pct")
        c2.number_input("Water Supply (%)", value=12.5, step=0.5, key="water_pct")
        c1.number_input("Electrification (%)", value=7.0, step=0.5, key="elec_pct")
        c2.number_input("Contractor Margin (%)", value=15.0, step=0.5, key="contractor_pct")

elif page == "📋 Estimation":
    st.subheader("Detailed Estimation Table (Items 1–13)")
    st.dataframe(est_df, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download Estimation (CSV)", est_df.to_csv(index=False).encode(), "building_estimation.csv", "text/csv", use_container_width=True)

elif page == "🧱 Materials & Cost":
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Material Breakdown")
        st.dataframe(mat_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Materials (CSV)", mat_df.to_csv(index=False).encode(), "materials.csv", "text/csv", use_container_width=True)
    with c2:
        st.subheader("Cost Abstract (₹)")
        st.dataframe(cost_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Cost Abstract (CSV)", cost_df.to_csv(index=False).encode(), "cost_abstract.csv", "text/csv", use_container_width=True)

else:
    st.subheader("Construction Time Schedule")
    st.dataframe(time_df, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download Time Schedule (CSV)", time_df.to_csv(index=False).encode(), "time_schedule.csv", "text/csv", use_container_width=True)
                                                                                
