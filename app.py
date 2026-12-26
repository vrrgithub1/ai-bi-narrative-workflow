import json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.workflow import build_bi_graph

st.set_page_config(page_title="AI BI Narrative Dashboard", layout="wide")
st.title("Automated BI Narrative & Anomaly Investigation")

REPORT_PATH = Path("outputs/reports/executive_brief.json")

with st.sidebar:
    st.header("Controls")
    if st.button("Re-run LangGraph Workflow", type="primary"):
        with st.spinner("Running KPI checks, drill-downs & AI synthesis..."):
            graph = build_bi_graph()
            final_state = {}
            for event in graph.stream({}, stream_mode="updates"):
                for _, updates in event.items():
                    final_state.update(updates)
            REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
            REPORT_PATH.write_text(json.dumps(final_state, indent=2), encoding="utf-8")
        st.success("Workflow complete!")

if not REPORT_PATH.exists():
    st.warning("No report found. Click 'Re-run LangGraph Workflow' in the sidebar.")
    st.stop()

data = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
brief = data["executive_brief"]
kpi_df = pd.DataFrame(data["kpi_summary"])

# Status Banner & Headline
status = brief["status"]
if status == "NORMAL":
    st.success(f"**{status}** — {brief['headline']}")
elif status == "WATCH":
    st.warning(f"**{status}** — {brief['headline']}")
else:
    st.error(f"**{status}** — {brief['headline']}")

# KPI Summary Row
latest = kpi_df.iloc[-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest Week Revenue", f"${latest['total_revenue']:,.0f}")
c2.metric("WoW Change", f"{latest['wow_pct']:.2f}%")
c3.metric("Z-Score", f"{latest['z_score']:.2f}")
c4.metric("Anomaly Flag", "Yes" if latest["is_anomaly"] else "No")

st.divider()

# Plotly Revenue Trend Chart with Anomaly Marker
st.subheader("Weekly Revenue Trend & Anomaly Detection")
fig = go.Figure()
fig.add_trace(go.Scatter(
    x=kpi_df["week_start"],
    y=kpi_df["total_revenue"],
    mode="lines+markers",
    name="Total Revenue",
    line=dict(width=3)
))

anomalies = kpi_df[kpi_df["is_anomaly"]]
if not anomalies.empty:
    fig.add_trace(go.Scatter(
        x=anomalies["week_start"],
        y=anomalies["total_revenue"],
        mode="markers",
        name="Anomaly",
        marker=dict(color="red", size=14, symbol="diamond")
    ))

fig.update_layout(height=360, margin=dict(l=20, r=20, t=20, b=20), yaxis_title="Revenue ($)")
st.plotly_chart(fig, use_container_width=True)

st.divider()

# Executive Narrative & Recommended Actions
left, right = st.columns([1.2, 1])
with left:
    st.subheader("Executive Narrative")
    st.write(brief["narrative"])
    st.markdown("**Key Drivers**")
    for d in brief["key_drivers"]:
        st.markdown(f"- {d}")
with right:
    st.subheader("Recommended Actions")
    for idx, action in enumerate(brief["recommended_actions"], start=1):
        st.markdown(f"{idx}. {action}")

# Conditional Root-Cause Drill-Down Table
if data.get("root_cause_findings"):
    st.divider()
    st.subheader("Automated Regional Root-Cause Drill-Down")
    rc_df = pd.DataFrame(data["root_cause_findings"])
    st.dataframe(rc_df, use_container_width=True, hide_index=True)