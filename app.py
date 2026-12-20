import io, os
import pandas as pd
import streamlit as st
from calc_mct import calc_materials_cost_time
from ai_reader import extract_dimensions
from viewer3d import render_3d_building, extract_3d_layout

logo = "logo.jpg" if os.path.exists("logo.jpg") else ("logo.png" if os.path.exists("logo.png") else None)
st.set_page_config(page_title="Building Estimator", page_icon=logo or "🏗️", layout="wide")


def calc_notebook_estimate(d):
    cl, nt, nx = float(d["tot_cl"]), int(d["n_t"]), int(d.get("n_x", 0))
    bL, bB, ot, fa = float(d["bldg_L"]), float(d["bldg_B"]), float(d["outer_t"]), float(d["floor_area"])
    tw, ed, pdp = float(d["trench_w"]), float(d["exc_depth"]), float(d["pcc_d"])
    f1w, f1d = float(d["f1_w"]), float(d["f1_d"])
    f2w, f2d = float(d.get("f2_w", 0)), float(d.get("f2_d", 0))
    f3w, f3d = float(d.get("f3_w", 0)), float(d.get("f3_d", 0))
    pw, ph, sh, sd = float(d["plinth_w"]), float(d["plinth_h"]), float(d["super_h"]), float(d["slab_d"])
    pt, prh = float(d["parapet_t"]), float(d["parapet_h"])
    nd, dw, dh = int(d["n_doors"]), float(d["door_w"]), float(d["door_h"])
    nw, ww, wh = int(d["n_windows"]), float(d["win_w"]), float(d["win_h"])
    nw1, w1w, w1h = int(d.get("n_w1", 0)), float(d.get("w1_w", 1.2)), float(d.get("w1_h", 0.6))
    ip = float(d.get("inner_perim", 0)) or max(1.0, round(cl - 4 * ot, 2))
    leff = lambda B: max(0.0, round(cl - (nt / 2.0) * B - nx * B, 2))
    rows = []

    def add(sn, desc, nos, L, B, D, qty, tot="", unit=""):
        rows.append({"S.No": sn, "Description of item": desc, "NOS": nos, "Length (L) m": L, "Breadth (B) m": B, "Depth (D/H) m": D, "Quantity (Qty)": round(qty, 2) if isinstance(qty, (int, float)) else qty, "Total Quantity": tot, "Units": unit})

    L1 = leff(tw); ew = L1 * tw * ed; pcc = L1 * tw * pdp
    add("1.", "Earth work Excavation", 1, L1, tw, ed, ew, f"{ew:.2f}", "m³")
    add("2.", "CC (1:5:10) Bed for foundation", 1, L1, tw, pdp, pcc, f"{pcc:.2f}", "m³")
    act = [(l, w, dp) for l, w, dp in [("1st footing", f1w, f1d), ("2nd footing", f2w, f2d), ("3rd footing", f3w, f3d)] if w > 0 and dp > 0]
    rr = sum(leff(w) * w * dp for _, w, dp in act)
    for i, (l, w, dp) in enumerate(act):
        Ls = leff(w)
        add("3." if i == 0 else "", f"RR masonry with cm (1:4) for {l}" if i == 0 else f"for {l}", 1, Ls, w, dp, Ls * w * dp, f"{rr:.2f}" if i == len(act) - 1 else "", "m³")
    L4 = leff(pw); pl = L4 * pw * ph
    add("4.", "BM with cm (1:5) for Basement with sand filling", 1, L4, pw, ph, pl, f"{pl:.2f}", "m³")
    L5 = leff(ot); sg = L5 * ot * sh; dv, wv, w1v = -nd * dw * ot * dh, -nw * ww * ot * wh, -nw1 * w1w * ot * w1h
    sn = max(0.0, sg + dv + wv + w1v)
    add("5.", "Brick Masonry with cm (1:5) for SuperStructure", 1, L5, ot, sh, sg, "", "m³")
    add("", "Deductions for openings — Door (D)", nd, dw, ot, dh, dv, "", "m³")
    if nw > 0: add("", "Windows (W)", nw, ww, ot, wh, wv, "", "m³")
    if nw1 > 0: add("", "Window (W1)", nw1, w1w, ot, w1h, w1v, "", "m³")
    rows[-1]["Total Quantity"] = f"{sn:.2f}"
    rcc = bL * bB * sd
    add("6.", f"RCC (1:1.5:3) Slab with {int(round(sd * 1000))}mm thickness", 1, bL, bB, sd, rcc, f"{rcc:.2f}", "m³")
    pL = round(2 * ((bL - pt) + (bB - pt)), 2) if (pt > 0 and prh > 0) else 0.0; pv = pL * pt * prh
    add("7.", "Brick Masonry with cm (1:6) for parapet wall", 1, pL, pt, prh, pv, f"{pv:.2f}", "m³")
    add("8.", "Ceiling plastering with cm (1:3)", 1, "-", "-", "-", fa, f"{fa:.2f}", "m²")
    ig, da, wa, w1a = ip * sh, -nd * dw * dh, -nw * ww * wh, -nw1 * w1w * w1h
    inet = max(0.0, ig + da + wa + w1a)
    add("9.", "plastering with cm (1:5) 12mm thickness for Internal wall", 1, ip, "-", sh, ig, "", "m²")
    add("", "Deduction for openings — Door (D)", nd, dw, "-", dh, da, "", "m²")
    if nw > 0: add("", "Windows (W)", nw, ww, "-", wh, wa, "", "m²")
    if nw1 > 0: add("", "Window (W1)", nw1, w1w, "-", w1h, w1a, "", "m²")
    rows[-1]["Total Quantity"] = f"{inet:.2f}"
    ep, eh = round(2 * (bL + bB), 2), round(sh + sd + prh, 2); eg = ep * eh; enet = max(0.0, eg + wa + w1a)
    add("10.", "plastering with cm (1:5) 12mm thickness for External wall", 1, ep, "-", eh, eg, "", "m²")
    if nw > 0: add("", "Deduction for ext. openings — Windows (W)", nw, ww, "-", wh, wa, "", "m²")
    if nw1 > 0: add("", "Window (W1)", nw1, w1w, "-", w1h, w1a, "", "m²")
    rows[-1]["Total Quantity"] = f"{enet:.2f}"
    add("11.", "Flooring with cm (1:3:6)", 1, "-", "-", "-", fa, f"{fa:.2f}", "m²")
    piL = round(2 * ((bL - 2 * pt) + (bB - 2 * pt)), 2) if (pt > 0 and prh > 0) else 0.0; piH = round(prh + pt, 2); pia = piL * piH
    add("12.", "Plastering with cm (1:5) for Inside of parapet wall", 1, piL, "-", piH, pia, f"{pia:.2f}", "m²")
    wL, wB = round(bL - 2 * pt, 2), round(bB - 2 * pt, 2); wpca = max(0.0, wL * wB)
    add("13.", "Weather proof course top of with cm (1:3) roof slab", 1, wL, wB, "-", wpca, f"{wpca:.2f}", "m²")
    info = dict(ew=ew, pcc=pcc, rr=rr, pl_bm=pl, sup_net=sn, rcc=rcc, par_v=pv, fa=fa, int_net=inet, ext_net=enet, par_in_a=pia, wpc_a=wpca, op_a=abs(da + wa + w1a), steel_kg=round(rcc * 0.015 * 7850), sand_fill=round(fa * ph * 0.9, 2), bL=bL, bB=bB)
    return pd.DataFrame(rows), info


class _Mem(io.BytesIO):
    def __init__(self, b, n):
        super().__init__(b)
        self.name = n


st.markdown("""<style>
.hero{background:linear-gradient(135deg,#0b2c6b 0%,#1d5bb8 70%,#f2741f 100%);padding:.9rem 1.2rem;border-radius:14px;color:#fff;margin-bottom:.8rem}
.hero h1{margin:0;font-size:1.55rem;color:#fff!important}
.hero p{margin:.3rem 0 0;font-size:.9rem;color:rgba(255,255,255,.92);font-weight:500}
.kpi-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:.6rem;margin:1rem 0 .5rem}
.kpi{background:linear-gradient(145deg,#132238,#1d3557);border:1px solid rgba(242,116,31,.5);border-radius:12px;padding:.7rem .6rem;text-align:center;color:#fff}
.kpi .lbl{font-size:.7rem;color:#b8c7e0;text-transform:uppercase;letter-spacing:.4px}
.kpi .val{font-size:1.2rem;font-weight:700;color:#ff9f4a;margin-top:.15rem}
div[data-testid="stRadio"]>div{background:#10203a;padding:.45rem;border-radius:12px;border:1px solid #2b4c7e}
</style>""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>Building Estimator</h1><p>📐 Upload Plan → 🧱 Quantity • Materials • Cost • Schedule in Seconds</p></div>', unsafe_allow_html=True)

DEFAULTS = {
    "tot_cl": 0.0, "n_t": 0, "n_x": 0, "outer_t": 0.0, "bldg_L": 0.0, "bldg_B": 0.0, "floor_area": 0.0, "inner_perim": 0.0,
    "trench_w": 0.0, "exc_depth": 0.0, "pcc_d": 0.0, "f1_w": 0.0, "f1_d": 0.0, "f2_w": 0.0, "f2_d": 0.0, "f3_w": 0.0, "f3_d": 0.0,
    "plinth_w": 0.0, "plinth_h": 0.0, "super_h": 0.0, "slab_d": 0.0, "parapet_t": 0.0, "parapet_h": 0.0,
    "n_doors": 0, "door_w": 0.0, "door_h": 0.0, "n_windows": 0, "win_w": 0.0, "win_h": 0.0, "n_w1": 0, "w1_w": 0.0, "w1_h": 0.0,
    "r_cem": 380.0, "r_snd": 1800.0, "r_agg": 1600.0, "r_brk": 9.0, "r_stl": 68.0, "r_dw": 4500.0,
    "labor_pct": 30.0, "water_pct": 12.5, "elec_pct": 7.0, "contractor_pct": 15.0,
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)
st.session_state.setdefault("page", "📋 Estimation")

st.subheader("1. Upload Plan & Cross-Section (C/S)")
u1, u2 = st.columns(2)
with u1:
    pu = st.file_uploader("Upload Floor Plan", type=["png", "jpg", "jpeg"])
    if pu is not None:
        st.session_state["plan_bytes"], st.session_state["plan_name"] = pu.getvalue(), pu.name
    if st.session_state.get("plan_bytes"):
        st.image(st.session_state["plan_bytes"], caption="Floor Plan", use_container_width=True)
with u2:
    cu = st.file_uploader("Upload Cross-Section (C/S)", type=["png", "jpg", "jpeg"])
    if cu is not None:
        st.session_state["cs_bytes"], st.session_state["cs_name"] = cu.getvalue(), cu.name
    if st.session_state.get("cs_bytes"):
        st.image(st.session_state["cs_bytes"], caption="Cross-Section (C/S)", use_container_width=True)

api_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
if not api_key:
    api_key = st.text_input("Gemini API Key (free from aistudio.google.com)", type="password")

if st.button("✨ Auto-Extract Dimensions (AI)", use_container_width=True, type="primary"):
    hp, hc = bool(st.session_state.get("plan_bytes")), bool(st.session_state.get("cs_bytes"))
    if not api_key:
        st.warning("Enter your Gemini API Key first.")
    elif not hp and not hc:
        st.warning("Upload a Floor Plan or Cross-Section first.")
    else:
        po = _Mem(st.session_state["plan_bytes"], st.session_state["plan_name"]) if hp else None
        co = _Mem(st.session_state["cs_bytes"], st.session_state["cs_name"]) if hc else None
        with st.spinner("Analyzing drawings..."):
            try:
                ext = extract_dimensions(api_key, po, co)
                if ext.get("outer_cl") and ext.get("cross_len"):
                    st.session_state["tot_cl"] = round(float(ext["outer_cl"]) + float(ext["cross_len"]) + int(ext.get("n_cross", 0)) * float(ext.get("outer_t", 0.3)), 2)
                if ext.get("n_cross") is not None:
                    st.session_state["n_t"] = max(0, int(ext["n_cross"]) * 2)
                for mk, ek in [("outer_t", "outer_t"), ("bldg_L", "bldg_L"), ("bldg_B", "bldg_B"), ("floor_area", "floor_area"), ("trench_w", "trench_w"), ("exc_depth", "exc_depth"), ("pcc_d", "pcc_d"), ("f1_w", "f1_w"), ("f1_d", "f1_d"), ("f2_w", "s2_w"), ("f2_d", "s2_d"), ("f3_w", "s3_w"), ("f3_d", "s3_d"), ("plinth_w", "f2_w"), ("plinth_h", "plinth_h"), ("super_h", "super_h"), ("slab_d", "slab_d"), ("parapet_t", "parapet_t"), ("parapet_h", "parapet_h"), ("n_doors", "n_doors"), ("door_w", "door_w"), ("door_h", "door_h"), ("n_windows", "n_windows"), ("win_w", "win_w"), ("win_h", "win_h")]:
                    if ek in ext and ext[ek] is not None:
                        st.session_state[mk] = max(0, int(round(float(ext[ek])))) if mk.startswith("n_") else max(0.0, float(ext[ek]))
                st.session_state["ai_notes"] = ext.get("notes", "Extracted! Verify below.")
                st.session_state["page"] = "📋 Estimation"
                st.rerun()
            except Exception as e:
                st.error(f"Could not extract: {e}")

if st.session_state.get("ai_notes"):
    st.success(f"✅ {st.session_state['ai_notes']}")

st.divider()
page = st.radio("Navigation", ["📐 Verify Inputs", "📋 Estimation", "🧱 Materials & Cost", "⏱️ Time Schedule", "🏠 3D View"], horizontal=True, label_visibility="collapsed", key="page")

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
        for i, (lbl, k, stp) in enumerate([("Trench / PCC Width (m)", "trench_w", 0.05), ("Total Excavation Depth (m)", "exc_depth", 0.05), ("PCC Bed Depth (m)", "pcc_d", 0.05), ("Basement Width (m)", "plinth_w", 0.05), ("1st Footing Width (m)", "f1_w", 0.05), ("1st Footing Depth (m)", "f1_d", 0.05), ("2nd Footing Width (m)", "f2_w", 0.05), ("2nd Footing Depth (m)", "f2_d", 0.05), ("3rd Footing Width (m)", "f3_w", 0.05), ("3rd Footing Depth (m)", "f3_d", 0.05), ("Basement Height (m)", "plinth_h", 0.05), ("Superstructure Height (m)", "super_h", 0.1), ("RCC Slab Thickness (m)", "slab_d", 0.01), ("Parapet Thickness (m)", "parapet_t", 0.05), ("Parapet Height (m)", "parapet_h", 0.05)]):
            (c1 if i % 2 == 0 else c2).number_input(lbl, min_value=0.0, step=stp, key=k)
    with st.expander("🚪 Openings (D, W, W1)", expanded=False):
        c1, c2, c3 = st.columns(3)
        c1.number_input("Doors (D) Nos", min_value=0, step=1, key="n_doors"); c2.number_input("Door Width (m)", min_value=0.0, step=0.1, key="door_w"); c3.number_input("Door Height (m)", min_value=0.0, step=0.1, key="door_h")
        c1.number_input("Windows (W) Nos", min_value=0, step=1, key="n_windows"); c2.number_input("Window W Width (m)", min_value=0.0, step=0.1, key="win_w"); c3.number_input("Window W Height (m)", min_value=0.0, step=0.1, key="win_h")
        c1.number_input("Windows (W1) Nos", min_value=0, step=1, key="n_w1"); c2.number_input("Window W1 Width (m)", min_value=0.0, step=0.1, key="w1_w"); c3.number_input("Window W1 Height (m)", min_value=0.0, step=0.1, key="w1_h")
    with st.expander("💰 Rates (₹) & Provisions (%)", expanded=False):
        c1, c2 = st.columns(2)
        for i, (lbl, k, stp) in enumerate([("Cement (₹/bag)", "r_cem", 10.0), ("Sand (₹/m³)", "r_snd", 50.0), ("Aggregate (₹/m³)", "r_agg", 50.0), ("Bricks (₹/nos.)", "r_brk", 0.5), ("Steel (₹/kg)", "r_stl", 1.0), ("Doors & Windows (₹/m²)", "r_dw", 100.0), ("Labor (%)", "labor_pct", 1.0), ("Water Supply (%)", "water_pct", 0.5), ("Electrification (%)", "elec_pct", 0.5), ("Contractor Margin (%)", "contractor_pct", 0.5)]):
            (c1 if i % 2 == 0 else c2).number_input(lbl, step=stp, key=k)

d = {k: st.session_state[k] for k in DEFAULTS}
has_data = d["tot_cl"] > 0 or d["bldg_L"] > 0 or d["floor_area"] > 0
if has_data:
    est_df, info = calc_notebook_estimate(d)
    mat_df, cost_df, time_df, s = calc_materials_cost_time(info, d)
else:
    s = {"grand": 0, "cost_sqft": 0, "cement": 0, "days": 0}
    est_df = mat_df = cost_df = time_df = None

if page == "📋 Estimation":
    st.subheader("Detailed Estimation Table (Items 1–13)")
    if not has_data: st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see the answer.")
    else:
        st.dataframe(est_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Estimation (CSV)", est_df.to_csv(index=False).encode(), "building_estimation.csv", "text/csv", use_container_width=True)
elif page == "🧱 Materials & Cost":
    if not has_data: st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see materials & cost.")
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
    if not has_data: st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see time schedule.")
    else:
        st.dataframe(time_df, use_container_width=True, hide_index=True)
        st.download_button("⬇️ Download Time Schedule (CSV)", time_df.to_csv(index=False).encode(), "time_schedule.csv", "text/csv", use_container_width=True)
elif page == "🏠 3D View":
    st.subheader("Interactive 3D Building View")
    if not has_data: st.info("Upload Plan & C/S images above and tap **Auto-Extract Dimensions (AI)** to see your 3D house.")
    else:
        if st.button("✨ Generate 3D from Uploaded Plan (AI)", use_container_width=True):
            if not api_key: st.warning("Enter your Gemini API Key first.")
            elif not st.session_state.get("plan_bytes"): st.warning("Upload a Floor Plan image first.")
            else:
                with st.spinner("Building 3D model from your plan..."):
                    try:
                        st.session_state["layout_3d"] = extract_3d_layout(api_key, st.session_state["plan_bytes"], d["bldg_L"], d["bldg_B"])
                        st.rerun()
                    except Exception as e:
                        st.error(f"3D AI read failed: {e}")
        render_3d_building(d, layout=st.session_state.get("layout_3d"))

st.markdown(f"""<div class="kpi-grid">
  <div class="kpi"><div class="lbl">Grand Total</div><div class="val">₹{s['grand']:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Cost / sq.ft</div><div class="val">₹{s['cost_sqft']:,.0f}</div></div>
  <div class="kpi"><div class="lbl">Cement</div><div class="val">{s['cement']} bags</div></div>
  <div class="kpi"><div class="lbl">Duration</div><div class="val">{s['days']} days</div></div>
</div>""", unsafe_allow_html=True)
