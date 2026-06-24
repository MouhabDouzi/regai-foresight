"""
RegAI Foresight Dashboard
==========================
Interactive regulatory intelligence platform predicting the next wave of
financial AI regulation. Built for Talan Tunisie × BPI France.

Run: streamlit run dashboard/app.py
"""

import sys, os
sys.path.insert(0, os.environ.get("PYTHONPATH", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

from regai_foresight.models.risk_taxonomy import RISK_TAXONOMY, get_gap_score, HISTORICAL_CALIBRATION
from regai_foresight.models.prediction_engine import RegulatoryPredictionEngine

st.set_page_config(
    page_title="RegAI Foresight — Regulatory Intelligence",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.main { background: #060D1A; color: #E2E8F0; }
.metric-val { font-size: 28px; font-weight: 700; color: #00CFFF; }
.metric-lbl { font-size: 11px; color: #64748B; text-transform: uppercase; letter-spacing: .06em; }
.risk-pill { display:inline-block; padding:2px 8px; border-radius:8px; font-size:11px; font-weight:600; }
.risk-high { background:rgba(240,78,78,.15); color:#F04E4E; }
.risk-med  { background:rgba(245,158,11,.15); color:#F59E0B; }
.risk-low  { background:rgba(29,190,125,.15); color:#1DBE7D; }
</style>
""", unsafe_allow_html=True)

engine = RegulatoryPredictionEngine()
all_predictions = engine.predict_all()
bpi_analysis = engine.portfolio_analysis("public_investment_bank")
scenarios = engine.scenario_comparison()

# Build dataframes
df = pd.DataFrame([{
    "id": r.id,
    "risk_name": r.name_fr,
    "category": r.category,
    "impact": r.impact_score,
    "severity": r.severity_score,
    "coverage": r.reg_coverage,
    "momentum": r.momentum_score,
    "bpifrance": r.bpifrance_exposure,
    "gap_score": get_gap_score(r),
    "year_min": p.baseline_year_min,
    "year_max": p.baseline_year_max,
    "acc_min": p.accelerated_year_min,
    "probability_2030": p.baseline_probability,
    "capital_charge": p.capital_charge_likely,
    "corep_extension": p.reporting_extension_likely,
    "predicted_reg": p.predicted_regulation_name[:55] + "...",
    "predicted_body": p.predicted_body,
} for r, p in zip(RISK_TAXONOMY, all_predictions)])

CATEGORY_COLORS = {
    "market_stability": "#F04E4E",
    "credit": "#00CFFF",
    "operational": "#F59E0B",
    "governance": "#1DBE7D",
    "data": "#A855F7",
}

with st.sidebar:
    st.markdown("**RegAI Foresight v1.0**")
    st.markdown("*Predictive Regulatory Intelligence*")
    st.markdown("*Talan Tunisie × BPI France · 2026*")
    st.divider()
    page = st.radio("Navigation", [
        "🎯 Risk Matrix",
        "📅 Timeline Predictor",
        "🏦 BPI France Exposure",
        "📊 Scenario Modeling",
        "📚 Regulatory Landscape",
    ])
    st.divider()
    st.markdown("**Regulatory Gap Score**")
    for r in sorted(RISK_TAXONOMY, key=get_gap_score, reverse=True)[:5]:
        gs = get_gap_score(r)
        color = "#F04E4E" if gs > 0.6 else "#F59E0B"
        st.markdown(f"<span style='color:{color};font-size:12px'>● {r.id}</span> <span style='font-size:11px;color:#94a3b8'>{r.name_fr[:30]}...</span>", unsafe_allow_html=True)

# ── Page 1: Risk Matrix ────────────────────────────────────────────────────────
if "Risk Matrix" in page:
    st.title("🎯 AI Risk Matrix — Impact vs Regulatory Coverage")
    st.markdown("Each bubble = one AI-induced financial risk. Position reveals urgency. **Top-left = most critical gaps.**")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("AI Risks Identified", "10")
    col2.metric("Fully Unregulated", f"{sum(1 for r in RISK_TAXONOMY if r.reg_coverage < 0.2)}/10")
    col3.metric("Capital Charges Expected", bpi_analysis["capital_charges_expected"])
    col4.metric("COREP Extensions Likely", bpi_analysis["corep_extensions_expected"])

    fig = go.Figure()

    quadrant_fill = [
        dict(type="rect", xref="x", yref="y", x0=0, y0=0.5, x1=0.5, y1=1.0,
             fillcolor="rgba(240,78,78,0.06)", line_width=0),
        dict(type="rect", xref="x", yref="y", x0=0.5, y0=0.5, x1=1.0, y1=1.0,
             fillcolor="rgba(245,158,11,0.04)", line_width=0),
        dict(type="rect", xref="x", yref="y", x0=0, y0=0, x1=0.5, y1=0.5,
             fillcolor="rgba(245,158,11,0.03)", line_width=0),
        dict(type="rect", xref="x", yref="y", x0=0.5, y0=0, x1=1.0, y1=0.5,
             fillcolor="rgba(29,190,125,0.04)", line_width=0),
    ]
    quadrant_labels = [
        dict(xref="x", yref="y", x=0.12, y=0.97, text="URGENT GAP", showarrow=False,
             font=dict(size=10, color="#F04E4E"), opacity=0.6),
        dict(xref="x", yref="y", x=0.75, y=0.97, text="HIGH IMPACT, PARTIAL COVERAGE", showarrow=False,
             font=dict(size=10, color="#F59E0B"), opacity=0.6),
        dict(xref="x", yref="y", x=0.12, y=0.03, text="MONITOR", showarrow=False,
             font=dict(size=10, color="#64748B"), opacity=0.6),
        dict(xref="x", yref="y", x=0.75, y=0.03, text="LOWER PRIORITY", showarrow=False,
             font=dict(size=10, color="#1DBE7D"), opacity=0.6),
    ]

    for cat, color in CATEGORY_COLORS.items():
        subset = df[df["category"] == cat]
        if len(subset) == 0:
            continue
        fig.add_trace(go.Scatter(
            x=subset["coverage"],
            y=subset["impact"],
            mode="markers+text",
            name=cat.replace("_", " ").title(),
            text=subset["id"],
            textposition="top center",
            textfont=dict(size=10, color="#E2E8F0"),
            marker=dict(
                size=subset["bpifrance"] * 60 + 18,
                color=color,
                opacity=0.80,
                line=dict(width=1.5, color="rgba(255,255,255,0.3)"),
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Coverage: %{x:.0%}<br>Impact: %{y:.0%}<br>"
                "BPI France exposure: %{customdata[1]:.0%}<br>"
                "Gap Score: %{customdata[2]:.3f}<br>"
                "Predicted: %{customdata[3]}<extra></extra>"
            ),
            customdata=subset[["risk_name", "bpifrance", "gap_score", "predicted_reg"]].values,
        ))

    fig.update_layout(
        shapes=quadrant_fill,
        annotations=quadrant_labels + [
            dict(xref="x", yref="paper", x=0.5, y=-0.08,
                 text="← Less regulated     Regulatory Coverage     More regulated →",
                 showarrow=False, font=dict(size=11, color="#64748B")),
        ],
        xaxis=dict(title="Regulatory Coverage (0 = no regulation, 1 = fully covered)",
                   range=[-0.02, 1.05], tickformat=".0%",
                   gridcolor="#1E3A5F", zerolinecolor="#1E3A5F"),
        yaxis=dict(title="Impact Severity (0 = low, 1 = systemic)",
                   range=[-0.02, 1.05], tickformat=".0%",
                   gridcolor="#1E3A5F", zerolinecolor="#1E3A5F"),
        plot_bgcolor="#0D1627", paper_bgcolor="#060D1A",
        font=dict(color="#E2E8F0"), legend=dict(bgcolor="#0D1627"),
        height=520,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Bubble size = BPI France direct exposure. Color = risk category. Top-left quadrant = urgent regulatory gaps.")

# ── Page 2: Timeline Predictor ────────────────────────────────────────────────
elif "Timeline" in page:
    st.title("📅 Regulatory Timeline Predictor")
    st.markdown("Predicted regulation windows calibrated on historical Basel accord timelines (1933–2025).")

    scenario = st.selectbox("Scenario", ["Baseline", "Accelerated (AI crisis)", "Delayed (political resistance)"])

    fig = go.Figure()
    colors = {"Baseline": "#00CFFF", "Accelerated (AI crisis)": "#F04E4E", "Delayed (political resistance)": "#F59E0B"}
    color = colors[scenario]

    for i, (risk, pred) in enumerate(zip(RISK_TAXONOMY, all_predictions)):
        if scenario == "Baseline":
            y_min, y_max = pred.baseline_year_min, pred.baseline_year_max
        elif "Accelerated" in scenario:
            y_min, y_max = pred.accelerated_year_min, pred.accelerated_year_max
        else:
            y_min, y_max = pred.delayed_year_min, pred.delayed_year_max

        fig.add_trace(go.Scatter(
            x=[y_min, y_max],
            y=[risk.name_fr[:35], risk.name_fr[:35]],
            mode="lines+markers",
            line=dict(color=color, width=12),
            marker=dict(size=10, color=color),
            showlegend=False,
            hovertemplate=f"<b>{risk.name_fr}</b><br>Window: {y_min}–{y_max}<br>Gap Score: {get_gap_score(risk):.3f}<br>Prob. by 2030: {pred.baseline_probability:.0%}<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=[(y_min + y_max) / 2],
            y=[risk.name_fr[:35]],
            mode="text",
            text=[f"{y_min}–{y_max}"],
            textfont=dict(size=10, color="#E2E8F0"),
            showlegend=False,
            hoverinfo="skip",
        ))

    fig.add_vline(x=2025, line_color="#1DBE7D", line_dash="dot", annotation_text="Now (2025)",
                  annotation_font_color="#1DBE7D")
    fig.add_vline(x=2030, line_color="#F59E0B", line_dash="dot", annotation_text="2030",
                  annotation_font_color="#F59E0B")

    fig.update_layout(
        xaxis=dict(title="Year", range=[2024.5, 2033], dtick=1, gridcolor="#1E3A5F"),
        yaxis=dict(autorange="reversed"),
        plot_bgcolor="#0D1627", paper_bgcolor="#060D1A",
        font=dict(color="#E2E8F0"), height=500, margin=dict(l=280),
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    sc = scenarios
    col1.metric("Avg. First Regulation", f"{sc['baseline']['avg_first_regulation']:.0f}", help="Baseline scenario")
    col2.metric("Regulated by 2028", f"{sc['baseline']['regulated_by_2028']}/10")
    col3.metric("All Regulated by", str(sc["baseline"]["all_regulated_by"]))

# ── Page 3: BPI France Exposure ───────────────────────────────────────────────
elif "BPI France" in page:
    st.title("🏦 BPI France Risk Exposure Analysis")
    st.markdown("Regulatory risks directly relevant to BPI France's dual mandate: **financing innovation** + **prudential compliance**.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Regulations Before 2027", bpi_analysis["regulations_before_2027"])
    col2.metric("Capital Charges Expected", bpi_analysis["capital_charges_expected"])
    col3.metric("COREP Extensions Likely", bpi_analysis["corep_extensions_expected"])

    # Radar chart: BPI exposure vs gap score
    cats = [r.name_fr[:20] + "..." for r in RISK_TAXONOMY]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=[r.bpifrance_exposure for r in RISK_TAXONOMY] + [RISK_TAXONOMY[0].bpifrance_exposure],
        theta=cats + [cats[0]],
        fill="toself",
        name="BPI France Exposure",
        line_color="#00CFFF",
        fillcolor="rgba(0,207,255,0.15)",
    ))
    fig.add_trace(go.Scatterpolar(
        r=[get_gap_score(r) for r in RISK_TAXONOMY] + [get_gap_score(RISK_TAXONOMY[0])],
        theta=cats + [cats[0]],
        fill="toself",
        name="Regulatory Gap Score",
        line_color="#F04E4E",
        fillcolor="rgba(240,78,78,0.10)",
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1], gridcolor="#1E3A5F"),
                   angularaxis=dict(gridcolor="#1E3A5F")),
        plot_bgcolor="#0D1627", paper_bgcolor="#060D1A",
        font=dict(color="#E2E8F0"), height=450,
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 3 Priority Risks for BPI France")
    for item in bpi_analysis["top_3_urgent_risks"]:
        with st.expander(f"{item['id']} — {item['name_fr']} | Gap Score: {item['gap_score']} | BPI Exposure: {item['exposure']:.0%}"):
            risk = next(r for r in RISK_TAXONOMY if r.id == item["id"])
            st.markdown(f"**Description :** {risk.description}")
            st.markdown(f"**Pire scénario :** {risk.worst_case_scenario}")
            st.markdown(f"**Réglementation attendue :** {risk.predicted_regulation}")
            st.markdown(f"**Fenêtre :** {item['baseline_window']}")

# ── Page 4: Scenario Modeling ─────────────────────────────────────────────────
elif "Scenario" in page:
    st.title("📊 Regulatory Scenario Modeling")
    st.markdown("Three scenarios calibrated on historical Basel response patterns.")

    sc = scenarios
    fig = go.Figure(data=[
        go.Bar(name="Baseline", x=["Avg. First Reg.", "Regulated by 2028", "All Regulated by"],
               y=[sc["baseline"]["avg_first_regulation"], sc["baseline"]["regulated_by_2028"], sc["baseline"]["all_regulated_by"]],
               marker_color="#00CFFF"),
        go.Bar(name="Accelerated (AI Crisis)", x=["Avg. First Reg.", "Regulated by 2028", "All Regulated by"],
               y=[sc["accelerated_if_ai_crisis"]["avg_first_regulation"], sc["accelerated_if_ai_crisis"]["regulated_by_2028"], sc["accelerated_if_ai_crisis"]["all_regulated_by"]],
               marker_color="#F04E4E"),
        go.Bar(name="Delayed (Political)", x=["Avg. First Reg.", "Regulated by 2028", "All Regulated by"],
               y=[sc["delayed_political_resistance"]["avg_first_regulation"], sc["delayed_political_resistance"]["regulated_by_2028"], sc["delayed_political_resistance"]["all_regulated_by"]],
               marker_color="#F59E0B"),
    ])
    fig.update_layout(
        barmode="group", plot_bgcolor="#0D1627", paper_bgcolor="#060D1A",
        font=dict(color="#E2E8F0"), height=360, yaxis=dict(gridcolor="#1E3A5F"),
    )
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Historical Calibration")
        hist_df = pd.DataFrame(HISTORICAL_CALIBRATION)
        hist_df.columns = ["Crise", "Norme", "Délai (ans)", "Sévérité", "Urgence politique"]
        st.dataframe(hist_df, use_container_width=True)

    with col2:
        st.subheader("AI Era Acceleration Factor")
        st.markdown("""
        The AI era introduces **structural acceleration** in regulation:
        - Political pressure from AI failures generates faster G7/G20 responses
        - EBA/ECB have pre-positioned frameworks (EU AI Act as foundation)
        - DORA already in force — extension faster than new regulation
        
        **Model: regulations happen ~35% faster** than historical Basel averages.
        """)

# ── Page 5: Regulatory Landscape ─────────────────────────────────────────────
elif "Landscape" in page:
    st.title("📚 Current Regulatory Landscape for AI in Finance")
    st.markdown("What exists today vs what is missing.")

    cov_df = pd.DataFrame([{
        "Risk": r.name_fr[:30] + "...",
        "Pillar 1 Capital": r.reg_coverage_by_pillar.get("pillar1_capital", 0),
        "Pillar 2 Supervision": r.reg_coverage_by_pillar.get("pillar2_supervision", 0),
        "Pillar 3 Disclosure": r.reg_coverage_by_pillar.get("pillar3_disclosure", 0),
        "Operational": r.reg_coverage_by_pillar.get("operational", 0),
        "Governance": r.reg_coverage_by_pillar.get("governance", 0),
    } for r in RISK_TAXONOMY])

    fig = go.Figure(data=go.Heatmap(
        z=cov_df.iloc[:, 1:].values,
        x=list(cov_df.columns[1:]),
        y=cov_df["Risk"].tolist(),
        colorscale=[[0, "#F04E4E"], [0.5, "#F59E0B"], [1, "#1DBE7D"]],
        zmin=0, zmax=1,
        text=[[f"{v:.0%}" for v in row] for row in cov_df.iloc[:, 1:].values],
        texttemplate="%{text}",
        textfont=dict(size=11),
        hoverongaps=False,
    ))
    fig.update_layout(
        title="Regulatory Coverage Heatmap — Red = Gap, Green = Covered",
        plot_bgcolor="#0D1627", paper_bgcolor="#060D1A",
        font=dict(color="#E2E8F0"), height=420,
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Clear pattern: Pillar 1 capital column is almost entirely red — AI risks carry zero mandatory capital charge today.")
