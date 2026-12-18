import io
import os
import pandas as pd
import streamlit as st
from calc_mct import calc_materials_cost_time
from ai_reader import extract_dimensions
from viewer3d import render_3d_building, extract_3d_layout

logo_path = "logo.jpg" if os.path.exists("logo.jpg") else ("logo.png" if os.path.exists("logo.png") else None)
st.set_page_config(page_title="Building Estimator", page_icon=logo_path or "🏗️", layout="wide")


def calc_notebook_estimate(d):
    tot_cl = float(d["tot_cl"])
    n_t = int(d["n_t"])
    n_x = int(d.get("n_x", 0))
    bL, bB = float(d["bldg_L"]), float(d["bldg_B"])
    ot = float(d["outer_t"])
    fa = float(d["floor_area"])

    trench_w, exc_d, pcc_d = float(d["trench_w"]), float(d["exc_depth"]), float(d["pcc_d"])
    f1w, f1d = float(d["f1_w"]), float(d["f1_d"])
    f2w, f2d = float(d.get("f2_w", 0.0)), float(d.get("f2_d", 0.0))
    f3w, f3d = float(d.get("f3_w", 0.0)), float(d.get("f3_d", 0.0))
    pl_w, pl_h = float(d["plinth_w"]), float(d["plinth_h"])
    sh, sd = float(d["super_h"]), float(d["slab_d"])
    pt, prh = float(d["parapet_t"]), float(d["parapet_h"])

    nd, dw, dh = int(d["n_doors"]), float(d["door_w"]), float(d["door_h"])
    nw, ww, wh = int(d["n_windows"]), float(d["win_w"]), float(d["win_h"])
    nw1, w1w, w1h = int(d.get("n_w1", 0)), float(d.get("w1_w", 1.2)), float(d.get("w1_h", 0.6))
    in_p = float(d.get("inner_perim", 0.0)) or max(1.0, round(tot_cl - 4 * ot, 2))

    # Master Centre Line formula: L_eff = Sigma L_c/c - (n_T/2)*B - n_X*B
    leff = lambda B: max(0.0, round(tot_cl - (n_t / 2.0) * B - n_x * B, 2))

    rows = []

    def add(sn, desc, nos, L, B, D, qty, total="", unit=""):
        rows.append({
            "S.No": sn,
            "Description of item": desc,
            "NOS": nos,
            "Length (L) m": L,
            "Breadth (B) m": B,
            "Depth (D/H) m": D,
            "Quantity (Qty)": round(qty, 2) if isinstance(qty, (int, float)) else qty,
            "Total Quantity": total,
            "Units": unit,
        })

    # 1. Earth work Excavation
    L1 = leff(trench_w)
    ew = L1 * trench_w * exc_d
    add("1.", "Earth work Excavation", 1, L1, trench_w, exc_d, ew, f"{ew:.2f}", "m³")

    # 2. CC (1:5:10) Bed for foundation
    pcc = L1 * trench_w * pcc_d
    add("2.", "CC (1:5:10) Bed for foundation", 1, L1, trench_w, pcc_d, pcc, f"{pcc:.2f}", "m³")

    # 3. RR masonry with cm (1:4) footings
    steps = [("1st footing", f1w, f1d), ("2nd footing", f2w, f2d), ("3rd footing", f3w, f3d)]
    active = [(lbl, w, dp) for lbl, w, dp in steps if w > 0 and dp > 0]
    rr_tot = sum(leff(w) * w * dp for _, w, dp in active)
    for idx, (lbl, w, dp) in enumerate(active):
        Ls = leff(w)
        q = Ls * w * dp
        is_last = idx == len(active) - 1
        sn = "3." if idx == 0 else ""
        desc = f"RR masonry with cm (1:4) for {lbl}" if idx == 0 else f"for {lbl}"
        add(sn, desc, 1, Ls, w, dp, q, f"{rr_tot:.2f}" if is_last else "", "m³")

    # 4. BM with cm (1:5) for Basement with sand filling
    L4 = leff(pl_w)
    pl_bm = L4 * pl_w * pl_h
    add("4.", "BM with cm (1:5) for Basement with sand filling", 1, L4, pl_w, pl_h, pl_bm, f"{pl_bm:.2f}", "m³")

    # 5. Brick Masonry with cm (1:5) for SuperStructure
    L5 = leff(ot)
    sup_g = L5 * ot * sh
    d_v = -nd * dw * ot * dh
    w_v = -nw * ww * ot * wh
    w1_v = -nw1 * w1w * ot * w1h
    sup_net = max(0.0, sup_g + d_v + w_v + w1_v)
    add("5.", "Brick Masonry with cm (1:5) for SuperStructure", 1, L5, ot, sh, sup_g, "", "m³")
    add("", "Deductions for openings — Door (D)", nd, dw, ot, dh, d_v, "", "m³")
    if nw > 0:
        add("", "Windows (W)", nw, ww, ot, wh, w_v, "", "m³")
    if nw1 > 0:
        add("", "Window (W1)", nw1, w1w, ot, w1h, w1_v, "", "m³")
    rows[-1]["Total Quantity"] = f"{sup_net:.2f}"

    # 6. RCC (1:1.5:3) Slab
    rcc = bL * bB * sd
    add("6.", f"RCC (1:1.5:3) Slab with {int(round(sd * 1000))}mm thickness", 1, bL, bB, sd, rcc, f"{rcc:.2f}", "m³")

    # 7. Brick Masonry with cm (1:6) for parapet wall
    par_L = round(2 * ((bL - pt) + (bB - pt)), 2) if (pt > 0 and prh > 0) else 0.0
    par_v = par_L * pt * prh
    add("7.", "Brick Masonry with cm (1:6) for parapet wall", 1, par_L, pt, prh, par_v, f"{par_v:.2f}", "m³")

    # 8. Ceiling plastering with cm (1:3)
    add("8.", "Ceiling plastering with cm (1:3)", 1, "-", "-", "-", fa, f"{fa:.2f}", "m²")

    # 9. Internal wall plastering (area only deduction)
    int_g = in_p * sh
    d_a = -nd * dw * dh
    w_a = -nw * ww * wh
    w1_a = -nw1 * w1w * w1h
    int_net = max(0.0, int_g + d_a + w_a + w1_a)
    add("9.", "plastering with cm (1:5) 12mm thickness for Internal wall", 1, in_p, "-", sh, int_g, "", "m²")
    add("", "Deduction for openings — Door (D)", nd, dw, "-", dh, d_a, "", "m²")
    if nw > 0:
        add("", "Windows (W)", nw, ww, "-", wh, w_a, "", "m²")
    if nw1 > 0:
        add("", "Window (W1)", nw1, w1w, "-", w1h, w1_a, "", "m²")
    rows[-1]["Total Quantity"] = f"{int_net:.2f}"

    # 10. External wall plastering (exterior openings area only)
    ext_p = round(2 * (bL + bB), 2)
    ext_h = round(sh + sd + prh, 2)
    ext_g = ext_p * ext_h
    ext_net = max(0.0, ext_g + w_a + w1_a)
    add("10.", "plastering with cm (1:5) 12mm thickness for External wall", 1, ext_p, "-", ext_h, ext_g, "", "m²")
    if nw > 0:
        add("", "Deduction for ext. openings — Windows (W)", nw, ww, "-", wh, w_a, "", "m²")
    if nw1 > 0:
        add("", "Window (W1)", nw1, w1w, "-", w1h, w1_a, "", "m²")
    rows[-1]["Total Quantity"] = f"{ext_net:.2f}"

    # 11. Flooring with cm (1:3:6)
    add("11.", "Flooring with cm (1:3:6)", 1, "-", "-", "-", fa, f"{fa:.2f}", "m²")

    # 12. Plastering inside of parapet wall
    par_in_L = round(2 * ((bL - 2 * pt) + (bB - 2 * pt)), 2) if (pt > 0 and prh > 0) else 0.0
    par_in_H = round(prh + pt, 2)
    par_in_a = par_in_L * par_in_H
    add("12.", "Plastering with cm (1:5) for Inside of parapet wall", 1, par_in_L, "-", par_in_H, par_in_a, f"{par_in_a:.2f}", "m²")

    # 13. Weather proof course top of roof slab
    wpc_L, wpc_B = round(bL - 2 * pt, 2), round(bB - 2 * pt, 2)
    wpc_a = max(0.0, wpc_L * wpc_B)
    add("13.", "Weather proof course top of with cm (1:3) roof slab", 1, wpc_L, wpc_B, "-", wpc_a, f"{wpc_a:.2f}", "m²")

    info = dict(
        ew=ew, pcc=pcc, rr=rr_tot, pl_bm=pl_bm, sup_net=sup_net,
        rcc=rcc, par_v=par_v, fa=fa, int_net=int_net, ext_net=ext_net,
        par_in_a=par_in_a, wpc_a=wpc_a,
        op_a=abs(d_a + w_a + w1_a),
        steel_kg=round(rcc * 0.015 * 7850),
        sand_fill=round(fa * pl_h * 0.90, 2),
        bL=bL, bB=bB,
    )
    return pd.DataFrame(rows), info


class _MemFile(io.BytesIO):
    def __init__(self, data, name):
        super().__init__(data)
        self.name = name


st.markdown("""
<style>
.hero {
    background: linear-gradient(135deg, #0b2c6b 0%, #1d5bb8 70%, #f2741f 100%);
    padding: 0.9rem 1.2rem;
    border-radius: 14px;
    color: white;
    margin-bottom: 0.8rem;
}
.hero h1 { margin: 0; font-size: 1.55rem; color: #ffffff !important; }
.hero p { margin: 0.3rem 0 0 0; font-size: 0.9rem; color: rgba(255,255,255,0.92); font-weight: 500; }
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.6rem;
    margin: 1rem 0 0.5rem 0;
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
    st.markdown('<div class="hero"><h1>Building Estimator</h1><p>📐 Upload Plan → 🧱 Quantity • Materials • Cost • Schedule in Seconds</p></div>', unsafe_allow_html=True)

# Start at ZERO until an image is extracted or dimensions are entered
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
    st.session_state["page"] = "📋 Estimation"

# --- ALWAYS VISIBLE: UPLOAD PLAN & C/S (NEVER REPLACED BY ANSWERS) ---
st.subheader("1. Upload Plan & Cross-Section (C/S)")
u1, u2 = st.columns(2)
with u1:
    plan_up = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
    if plan_up is not None:
        st.session_state["plan_bytes"] = plan_up.getvalue()
        st.session_state["plan_name"] = plan_up.name
    if st.session_state.get("plan_bytes"):
        st.image(st.session_state["plan_bytes"], caption="Floor Plan", use_container_width=True)
with u2:
    cs_up = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
    if cs_up is not None:
        st.session_state["cs_bytes"] = cs_up.getvalue()
        st.session_state["cs_name"] = cs_up.name
    if st.session_state.get("cs_bytes"):
        st.image(st.session_state["cs_bytes"], caption="Cross-Section (C/S)", use_container_width=True)

api_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not api_key:
    api_key = st.text_input("Gemini API Key (free from aistudio.google.com)", type="password")

if st.button("✨ Auto-Extract Dimensions (AI)", use_container_width=True, type="primary"):
    has_plan = bool(st.session_state.get("plan_bytes"))
    has_cs = bool(st.session_state.get("cs_bytes"))
    if not api_key:
        st.warning("Enter your Gemini API Key first.")
    elif not has_plan and not has_cs:
        st.warning("Upload a Floor Plan or Cross-Section first.")
    else:
        plan_obj = _MemFile(st.session_state["plan_bytes"], st.session_state["plan_name"]) if has_plan else None
        cs_obj = _MemFile(st.session_state["cs_bytes"], st.session_state["cs_name"]) if has_cs else None
        with st.spinner("Analyzing drawings..."):
            try:
                ext = extract_dimensions(api_key, plan_obj, cs_obj)
                if ext.get("outer_cl") and ext.get("cross_len"):
                    st.session_state["tot_cl"] = round(
                        float(ext["outer_cl"]) + float(ext["cross_len"]) + int(ext.get("n_cross", 0)) * float(ext.get("outer_t", 0.30)),
                        2,
                    )
                if ext.get("n_cross") is not None:
                    st.session_state["n_t"] = max(0, int(ext["n_cross"]) * 2)
                for m_k, e_k in [
                    ("outer_t", "outer_t"), ("bldg_L", "bldg_L"), ("bldg_B", "bldg_B"), ("floor_area", "floor_area"),
                    ("trench_w", "trench_w"), ("exc_depth", "exc_depth"), ("pcc_d", "pcc_d"),
                    ("f1_w", "f1_w"), ("f1_d", "f1_d"), ("f2_w", "s2_w"), ("f2_d", "s2_d"),
                    ("f3_w", "s3_w"), ("f3_d", "s3_d"), ("plinth_w", "f2_w"), ("plinth_h", "plinth_h"),
                    ("super_h", "super_h"), ("slab_d", "slab_d"), ("parapet_t", "parapet_t"), ("parapet_h", "parapet_h"),
                    ("n_doors", "n_doors"), ("door_w", "door_w"), ("door_h", "door_h"),
                    ("n_windows", "n_windows"), ("win_w", "win_w"), ("win_h", "win_h"),
                ]:
                    if e_k in ext and ext[e_k] is not None:
                        st.session_state[m_k] = max(0, int(round(float(ext[e_k])))) if m_k.startswith("n_") else max(0.0, float(ext[e_k]))
                st.session_state["ai_notes"] = ext.get("notes", "Extracted! Verify below.")
                st.session_state["page"] = "📋 Estimation"
                st.rerun()
            except Exception as e:
                st.error(f"Could not extract: {e}")

if st.session_state.get("ai_notes"):
    st.success(f"✅ {st.session_state['ai_notes']}")

st.divider()

# --- SEPARATE SELECTION BOX (ABOVE THE ANSWER) ---
page = st.radio(
    "Navigation",
    ["📐 Verify Inputs", "📋 Estimation", "🧱 Materials & Cost", "⏱️ Time Schedule", "🏠 3D View"],
    horizontal=True,
    label_visibility="collapsed",
    key="page",
)

# --- INPUT VERIFICATION (ONLY WHEN SELECTED) ---
if page == "📐 Verify Inputs":
    st.subheader("Verify Dimensions")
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

# --- COMPUTE AFTER INPUTS ---
d = {k: st.session_state[k] for k in DEFAULTS}
has_data = (d["tot_cl"] > 0 or d["bldg_L"] > 0 or d["floor_area"] > 0)

if has_data:
    est_df, info = calc_notebook_estimate(d)
    mat_df, cost_df, time_df, s = calc_materials_cost_time(info, d)
else:
    s = {"grand": 0, "cost_sqft": 0, "cement": 0, "days": 0}
    est_df = mat_df = cost_df = time_df = None

# --- ANSWER BELOW THE SELECTION BOX ---
if page == "📋 Estimation":
    st.subheader("Detailed Estimation Table (Items 1–13)")
    if not has_data:
        st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see the answer.")
    else:
        st.dataframe(est_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Estimation (CSV)", est_df.to_csv(index=False).encode(), "building_estimation.csv", "text/csv", use_container_width=True)

elif page == "🧱 Materials & Cost":
    if not has_data:
        st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see materials & cost.")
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
        st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see time schedule.")
    else:
        st.dataframe(time_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Time Schedule (CSV)", time_df.to_csv(index=False).encode(), "time_schedule.csv", "text/csv", use_container_width=True)

elif page == "🏠 3D View":
    st.subheader("Interactive 3D Building View")
    if not has_data:
        st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see your 3D house.")
    else:
        if st.button("✨ Generate 3D from Uploaded Plan (AI)", use_container_width=True):
            if not api_key:
                st.warning("Enter your Gemini API Key first.")
            elif not st.session_state.get("plan_bytes"):
                st.warning("Upload a Floor Plan image first.")
            else:
                with st.spinner("Building 3D model from your plan..."):
                    try:
                        st.session_state["layout_3d"] = extract_3d_layout(
                                                        api_key, st.session_state["plan_bytes"], d["bldg_L"], d["bldg_B"]
                        )
                        st.rerun()
                    except Exception as e:
                        st.error(f"3D AI read failed: {e}")
        render_3d_building(d, layout=st.session_state.get("layout_3d"))

# --- SUMMARY CARDS AT THE BOTTOM ---
st.markdown(
    f"""<div class="kpi-grid">
      <div class="kpi"><div class="lbl">Grand Total</div><div class="val">₹{s['grand']:,.0f}</div></div>
      <div class="kpi"><div class="lbl">Cost / sq.ft</div><div class="val">₹{s['cost_sqft']:,.0f}</div></div>
      <div class="kpi"><div class="lbl">Cement</div><div class="val">{s['cement']} bags</div></div>
      <div class="kpi"><div class="lbl">Duration</div><div class="val">{s['days']} days</div></div>
    </div>""",
    unsafe_allow_html=True,
)

