import streamlit as st
from calc import run_estimation
from ai_reader import extract_dimensions

st.set_page_config(page_title="AI Plan & C/S Estimator", layout="wide")
st.title("🏗️ AI Plan & C/S Building Estimator")
st.caption("Upload Plan & C/S → Tap AI Extract → Get Exact 22-Item Estimate, Materials, Cost & Time.")

DEFAULTS = {
    "outer_cl": 31.40, "n_cross": 2, "cross_len": 10.80, "outer_t": 0.30, "cross_t": 0.30,
    "bldg_L": 8.90, "bldg_B": 7.40, "floor_area": 53.20,
    "n_doors": 4, "door_w": 1.0, "door_h": 2.0,
    "n_windows": 6, "win_w": 1.0, "win_h": 1.25, "n_vents": 0,
    "trench_w": 1.00, "exc_depth": 0.90, "pcc_d": 0.30,
    "f1_w": 0.60, "f1_d": 0.60, "f2_w": 0.45, "plinth_h": 0.45,
    "super_h": 3.00, "slab_d": 0.12, "parapet_t": 0.0, "parapet_h": 0.0,
    "lintel_d": 0.15, "sunshade_w": 0.0, "sand_fill_d": 0.45,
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
    cs = st.file_uploader("Upload Cross-Section (C/
                          
