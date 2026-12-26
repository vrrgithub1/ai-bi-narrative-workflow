import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from src.state import BIWorkflowState, ExecutiveBrief
from src.data_tools import setup_bi_data, get_weekly_kpis_and_anomalies, run_regional_drilldown

load_dotenv()

def compute_kpis_node(state: BIWorkflowState) -> dict:
    con = setup_bi_data()
    kpis, anomalies = get_weekly_kpis_and_anomalies(con)
    return {
        "kpi_summary": kpis,
        "anomalies_detected": anomalies,
        "has_anomaly": len(anomalies) > 0,
    }

def should_investigate(state: BIWorkflowState) -> str:
    return "drilldown_root_cause" if state["has_anomaly"] else "generate_narrative"

def drilldown_root_cause_node(state: BIWorkflowState) -> dict:
    con = setup_bi_data()
    latest_anomaly_week = state["anomalies_detected"][-1]["week_num"]
    findings = run_regional_drilldown(con, target_week=latest_anomaly_week)
    return {"root_cause_findings": findings}

def generate_narrative_node(state: BIWorkflowState) -> dict:
    llm = ChatOpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"), temperature=0)
    structured_llm = llm.with_structured_output(ExecutiveBrief)

    prompt = f"""
    You are a Senior Business Analytics AI Copilot preparing a weekly executive brief.

    Weekly KPI Summary:
    {state["kpi_summary"]}

    Statistical Anomalies Detected:
    {state["anomalies_detected"]}

    Regional Root-Cause Drill-Down (if triggered):
    {state.get("root_cause_findings") or "None required — KPIs within normal range."}

    Write a concise, executive-ready brief explaining the performance, highlighting key drivers,
    and recommending next actions. Base every number strictly on the data above.
    """
    brief: ExecutiveBrief = structured_llm.invoke(prompt)
    return {"executive_brief": brief.model_dump()}

def build_bi_graph():
    graph = StateGraph(BIWorkflowState)

    graph.add_node("compute_kpis", compute_kpis_node)
    graph.add_node("drilldown_root_cause", drilldown_root_cause_node)
    graph.add_node("generate_narrative", generate_narrative_node)

    graph.add_edge(START, "compute_kpis")
    graph.add_conditional_edges(
        "compute_kpis",
        should_investigate,
        {
            "drilldown_root_cause": "drilldown_root_cause",
            "generate_narrative": "generate_narrative",
        },
    )
    graph.add_edge("drilldown_root_cause", "generate_narrative")
    graph.add_edge("generate_narrative", END)

    return graph.compile()