import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.economics import co2_avoided_tonnes
from src.simulator import run_audit_simulation
from src.thermodynamics import (
    cooling_heat_debt_kwh,
    cooling_intelligence_score,
    derated_cop,
)

st.set_page_config(
    page_title="Hybrid Heat Debt | Campus Cooling Intelligence",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom Engineering UI Styling ---
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }
    .hero-banner {
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        background: linear-gradient(125deg, #0b132b 0%, #1c2541 55%, #1b4965 100%);
        color: #f8fafc;
        border: 1px solid rgba(56, 189, 248, 0.28);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
        margin-bottom: 1.2rem;
    }
    .hero-title { font-size: 1.85rem; font-weight: 700; margin: 0; letter-spacing: -0.02em; }
    .hero-sub { color: #cbd5e1; font-size: 0.96rem; margin-top: 0.3rem; }
    .pill-row { margin-top: 0.75rem; display: flex; flex-wrap: wrap; gap: 0.45rem; }
    .pill {
        padding: 0.2rem 0.65rem; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
        background: rgba(15, 23, 42, 0.75); color: #e2e8f0; border: 1px solid rgba(148, 163, 184, 0.35);
    }
    .pill-m { border-color: #22c55e; color: #86efac; }
    .pill-r { border-color: #38bdf8; color: #7dd3fc; }
    .pill-e { border-color: #f59e0b; color: #fde68a; }
    .pill-x { border-color: #a855f7; color: #d8b4fe; }
    .kpi-card {
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 14px;
        padding: 1rem 1.15rem;
    }
    .kpi-label { font-size: 0.8rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em; }
    .kpi-val { font-size: 1.7rem; font-weight: 700; color: #f8fafc; margin-top: 0.2rem; }
    .kpi-sub { font-size: 0.82rem; color: #38bdf8; margin-top: 0.15rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Hero Banner ---
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">❄️ Hybrid Heat Debt 2.0 — Campus Cooling Intelligence</div>
        <div class="hero-sub">
            Thermodynamic COP derating • OK-T technical-room protection • Conditional desuperheater recovery • Monte Carlo financial risk
        </div>
        <div class="pill-row">
            <span class="pill pill-m">[M] Measured Field Audit</span>
            <span class="pill pill-r">[R] Nameplate Rated</span>
            <span class="pill pill-e">[E] Engineering Estimate</span>
            <span class="pill pill-x">[X] Simulated / Assumed</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Sidebar Controls ---
with st.sidebar:
    st.header("⚙️ Audit Parameters")
    uploaded_file = st.file_uploader("Upload Field Audit CSV (optional)", type=["csv"])
    uploaded_df = pd.read_csv(uploaded_file) if uploaded_file is not None else None

    tariff = st.slider("Electricity Tariff (₹/kWh) [E]", 4.0, 15.0, 8.5, 0.5)
    cop_target = st.slider("Target COP Benchmark [X]", 3.0, 6.5, 4.5, 0.1)
    op_hours = st.slider("Operating Hours / Day [E]", 1.0, 24.0, 8.0, 0.5)
    op_days = st.slider("Operating Days / Year [E]", 100, 365, 240, 10)

    use_override = st.checkbox("Simulate Heatwave / Ambient Override")
    outdoor_override = st.slider("Outdoor Dry-Bulb (°C)", 25.0, 48.0, 41.0, 0.5) if use_override else None

    with st.expander("Advanced Physics & Uncertainty [X]"):
        superheat_frac = st.slider("Superheat Fraction", 0.02, 0.25, 0.12, 0.01)
        hx_eff = st.slider("Desuperheater HX Effectiveness", 0.30, 0.90, 0.65, 0.05)
        grid_ef = st.number_input("Grid Emission Factor (kg CO₂/kWh)", 0.40, 1.10, 0.72, 0.02)
        n_samples = st.select_slider("Monte Carlo Iterations", options=[500, 1000, 2000, 5000], value=2000)

res = run_audit_simulation(
    data_dir="data",
    tariff_inr_per_kwh=tariff,
    cop_target=cop_target,
    operating_hours_per_day=op_hours,
    operating_days_per_year=op_days,
    outdoor_override_c=outdoor_override,
    superheat_fraction=superheat_frac,
    hx_effectiveness=hx_eff,
    grid_ef=grid_ef,
    n_samples=n_samples,
    uploaded_logs=uploaded_df,
)
mc = res["annual_savings_mc_inr"]
rows = res["rows"]
roadmap = res["roadmap"]

# --- Top Executive KPI Row ---
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Cooling Intelligence Score</div>
            <div class="kpi-val">{res['cooling_intelligence_score']:.1f} / 100</div>
            <div class="kpi-sub">OK-T Technical Rooms Protected</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Annual Heat Debt</div>
            <div class="kpi-val">{res['annual_heat_debt_kwh']:,.0f} kWh</div>
            <div class="kpi-sub">{res['daily_heat_debt_kwh']:.1f} kWh/day avoidable</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">Annual Savings (P50)</div>
            <div class="kpi-val">₹{mc['p50']:,.0f}</div>
            <div class="kpi-sub">P10–P90: ₹{mc['p10']:,.0f} – ₹{mc['p90']:,.0f}</div>
        </div>""",
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-label">CO₂ Abatement Potential</div>
            <div class="kpi-val">{res['annual_co2_tonnes']:.2f} tCO₂/yr</div>
            <div class="kpi-sub">{res['daily_recoverable_heat_kwh_th']:.1f} kWh_th/day recoverable</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.write("")

# --- 4 Focused Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Executive Overview", "🏗️ Zone Diagnostics & Roadmap", "🎲 Monte Carlo & Risk", "🧪 Live What-If Lab"]
)

with tab1:
    left, right = st.columns([1, 1.45])
    with left:
        fig_gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=res["cooling_intelligence_score"],
                title={"text": "Campus Cooling Intelligence Score (CIS)", "font": {"size": 16}},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#38bdf8"},
                    "steps": [
                        {"range": [0, 50], "color": "rgba(239, 68, 68, 0.25)"},
                        {"range": [50, 75], "color": "rgba(245, 158, 11, 0.25)"},
                        {"range": [75, 100], "color": "rgba(34, 197, 94, 0.25)"},
                    ],
                },
            )
        )
        fig_gauge.update_layout(
            height=340,
            margin=dict(l=30, r=35, t=55, b=15),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    with right:
        fig_bar = go.Figure()
        fig_bar.add_trace(
            go.Bar(
                name="Daily Heat Debt (kWh_e)",
                x=rows["zone_name"],
                y=rows["heat_debt_kwh_day"],
                marker_color="#f43f5e",
            )
        )
        fig_bar.add_trace(
            go.Bar(
                name="Recoverable Superheat (kWh_th)",
                x=rows["zone_name"],
                y=rows["recoverable_heat_kwh_th_day"],
                marker_color="#38bdf8",
            )
        )
        fig_bar.update_layout(
            title=dict(text="Zone-Level Electrical Debt vs. Conditional Heat Recovery", y=0.96),
            barmode="group",
            height=340,
            margin=dict(l=20, r=20, t=75, b=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.download_button(
        label="⬇️ Export Full Audit Table (CSV)",
        data=rows.to_csv(index=False).encode("utf-8"),
        file_name="hybrid_heat_debt_audit_results.csv",
        mime="text/csv",
    )

with tab2:
    st.subheader("4-Tier Campus Intervention Roadmap (Zero-CapEx → Retrofit)")
    fig_road = go.Figure()
    fig_road.add_trace(
        go.Bar(
            x=roadmap["Intervention"],
            y=roadmap["Annual Savings (₹)"],
            marker_color=["#22c55e", "#38bdf8", "#f59e0b", "#a855f7"],
            text=[f"₹{v:,.0f}" for v in roadmap["Annual Savings (₹)"]],
            textposition="outside",
        )
    )
    fig_road.update_layout(
        title="Annual Financial Impact by Intervention Tier (₹/yr)",
        height=330,
        margin=dict(l=20, r=20, t=55, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_road, use_container_width=True)
    st.dataframe(roadmap, use_container_width=True, hide_index=True)

    st.subheader("Zone-Level Audit Ledger (Clean Data-Honesty Tags)")
    st.dataframe(rows, use_container_width=True, hide_index=True)

with tab3:
    st.subheader(f"Monte Carlo Annual Savings Distribution ({n_samples:,} Runs)")
    fig_hist = go.Figure()
    fig_hist.add_trace(
        go.Histogram(
            x=mc["samples"],
            nbinsx=40,
            marker_color="#38bdf8",
            opacity=0.75,
            name="Simulated Annual Savings",
        )
    )
    for label, val, color in [
        ("P10", mc["p10"], "#f59e0b"),
        ("P50 (Median)", mc["p50"], "#22c55e"),
        ("P90", mc["p90"], "#a855f7"),
    ]:
        fig_hist.add_vline(x=val, line_dash="dash", line_color=color, annotation_text=f"{label}: ₹{val:,.0f}")

    fig_hist.update_layout(
        xaxis_title="Annual Savings (₹/year)",
        yaxis_title="Frequency",
        height=380,
        margin=dict(l=20, r=20, t=30, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig_hist, use_container_width=True)

with tab4:
    st.subheader("Interactive Room & Plant Stress-Tester")
    st.caption("Test any campus room live during Q&A without modifying your audit CSVs.")
    w1, w2, w3 = st.columns(3)
    with w1:
        cap_th = st.number_input("Cooling Capacity (kW_th)", 1.0, 250.0, 14.0, 0.5)
        cop_rated = st.number_input("Nameplate COP [R]", 1.5, 8.0, 3.4, 0.1)
        outdoor_c = st.slider("Outdoor Ambient (°C)", 22.0, 48.0, 40.0, 0.5)
    with w2:
        indoor_c = st.slider("Measured Indoor Temp (°C)", 16.0, 30.0, 21.0, 0.5)
        setpoint_c = st.slider("Policy Setpoint (°C)", 18.0, 28.0, 24.0, 0.5)
        occupancy = st.number_input("Occupancy (people)", 0, 300, 3, 1)
    with w3:
        hours_w = st.slider("Daily Runtime (hrs)", 1.0, 24.0, 8.0, 0.5)
        ac_on = int(st.toggle("AC Active", value=True))
        is_tech = st.toggle("Technical / Server Room (OK-T Protection)", value=False)

    cop_eff = derated_cop(cop_rated, outdoor_c)
    debt_day = cooling_heat_debt_kwh(cap_th * ac_on * hours_w, cop_eff, cop_target, is_technical_room=is_tech)
    cis_w = cooling_intelligence_score(cop_eff, cop_target, indoor_c, setpoint_c, occupancy, ac_on, is_tech)
    ann_sav = debt_day * op_days * tariff
    ann_co2 = co2_avoided_tonnes(debt_day * op_days, grid_ef)

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Derated COP", f"{cop_eff:.2f}")
    r2.metric("Cooling Intelligence Score", f"{cis_w:.1f} / 100")
    r3.metric("Annual Avoidable Cost", f"₹{ann_sav:,.0f}/yr")
    r4.metric("CO₂ Avoided", f"{ann_co2:.2f} t/yr")