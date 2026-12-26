import json
from pathlib import Path
from src.workflow import build_bi_graph

def main():
    app = build_bi_graph()

    print("Running LangGraph BI Narrative Workflow...\n")
    final_state = {}
    for event in app.stream({}, stream_mode="updates"):
        for node_name, updates in event.items():
            print(f"-> Executed node: [{node_name}]")
            final_state.update(updates)
            if node_name == "compute_kpis":
                print(f"   Anomaly detected? {updates['has_anomaly']}")
            elif node_name == "drilldown_root_cause":
                print(f"   Drill-down rows retrieved: {len(updates['root_cause_findings'])}")

    out_dir = Path("outputs/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "executive_brief.json"
    out_file.write_text(json.dumps(final_state, indent=2), encoding="utf-8")

    brief = final_state["executive_brief"]
    print(f"\nStatus: {brief['status']}")
    print(f"Headline: {brief['headline']}")
    print(f"Narrative: {brief['narrative']}")
    print(f"\nSaved full output to: {out_file}")

if __name__ == "__main__":
    main()