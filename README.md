# AI BI Narrative & Anomaly Investigation Workflow

An AI-assisted business intelligence application that calculates weekly revenue KPIs, detects statistical anomalies, performs regional root-cause drill-downs, and produces a structured executive narrative.

The workflow uses DuckDB for deterministic KPI and drill-down analysis, LangGraph to coordinate nodes and conditional routing, and OpenAI with Pydantic-structured output to generate the executive brief.

## Stakeholder Pain Points

- Eliminates hours of manual weekly variance investigation by separating deterministic SQL/statistical math from LLM narrative synthesis.
- Helps executives identify revenue anomalies quickly instead of reviewing long tables of weekly KPIs.
- Replaces ad hoc root-cause analysis with an automated regional and product-level drill-down.
- Provides consistent, structured executive summaries that can be reviewed and shared without relying on manual report rewriting.

## Features

- Builds sample weekly sales data for East and West regions
- Calculates weekly revenue, week-over-week change, and z-scores
- Detects anomalies using an absolute z-score threshold
- Conditionally investigates the latest anomalous week by region and product
- Generates a structured executive brief with:
  - Status
  - Headline
  - Narrative
  - Key drivers
  - Recommended actions
- Exposes results through a Streamlit dashboard

## Workflow

1. `compute_kpis` aggregates revenue by week and calculates WoW change and z-score.
2. `should_investigate` routes to regional drill-down only when an anomaly is found.
3. `drilldown_root_cause` compares the anomalous week with the prior week.
4. `generate_narrative` sends the verified KPIs and findings to GPT-4o.
5. Pydantic validates the structured `ExecutiveBrief`.
6. The final state is saved to `outputs/reports/executive_brief.json`.

## Workflow Architecture

![Workflow Architecture](./Workflow-Architecture-Diagram.png)

All math and anomaly detection run deterministically in DuckDB/Pandas; GPT-4o is restricted to synthesis and executive communication.

## Project Structure

```text
ai-bi-narrative-workflow/
├── app.py
├── environment.yml
├── src/
│   ├── data_tools.py
│   ├── main.py
│   ├── state.py
│   ├── workflow.py
│   └── __init__.py
└── outputs/
    └── reports/
        ├── executive_brief.json
        └── Automated_BI_Narative_Anomaly_Investigation.pdf
```

## Requirements

- Conda or Miniconda
- Python 3.11
- An OpenAI API key

## Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/vrrgithub1/ai-bi-narrative-workflow.git
cd ai-bi-narrative-workflow
```

Create and activate the environment:

```bash
conda env create -f environment.yml
conda activate env-bi-narrative
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openai_api_key_here
```

The `.env` file is ignored by Git.

## Run the Workflow

```bash
python -m src.main
```

This executes the LangGraph nodes and writes the final state to:

```text
outputs/reports/executive_brief.json
```

The command prints progress and the generated executive status, headline, and narrative.

## Launch the Dashboard

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

Use **Re-run LangGraph Workflow** in the sidebar to refresh the analysis and report.

The dashboard displays:

- Latest week revenue
- Week-over-week change
- Z-score
- Anomaly status
- Revenue trend and anomaly marker
- Executive narrative
- Key drivers
- Recommended actions
- Regional root-cause findings

## Streamlit Dashboard Report

The generated Streamlit dashboard report is available as a PDF:

[Automated_BI_Narrative_Anomaly_Investigation.pdf](./outputs/reports/Automated_BI_Narrative_Anomaly_Investigation.pdf)

### Dashboard Preview

![Streamlit Dashboard Preview](./outputs/reports/dashboard-preview/page-1.png)

**Latest Week Revenue:** $76,000  
**Week-over-Week Change:** -26.57%  
**Z-Score:** -15.83  
**Anomaly Flag:** Yes

**Executive Narrative**

The total revenue for the week starting December 21, 2026, experienced a significant drop to $76,000, marking a 26.57% decrease from the previous week. This decline is statistically significant, with a z-score of -15.83, indicating an anomaly. The overall trend prior to this week showed stable revenue with slight increases, suggesting this drop is unexpected.

**Key Drivers**

- West region Enterprise revenue decreased by $28,000, or 57.14%.
- East region Enterprise revenue increased by $500, or 0.92%.

**Recommended Actions**

1. Conduct a detailed investigation into the West region Enterprise product to identify the revenue decline.
2. Engage the sales and marketing teams to develop targeted strategies to recover West region revenue.
3. Monitor East region performance to maintain stability and identify growth opportunities.
4. Prepare a contingency plan to mitigate further revenue declines in the coming weeks.

**Regional Root-Cause Drill-Down**

| Region | Product | Previous Revenue | Current Revenue | Revenue Change | Percent Change |
|---|---|---:|---:|---:|---:|
| West | Enterprise | $49,000 | $21,000 | -$28,000 | -57.14% |
| East | Enterprise | $54,500 | $55,000 | $500 | 0.92% |

## Anomaly Logic

The sample workflow uses the prior seven weeks as the baseline:

- Mean revenue is calculated from the baseline weeks
- Standard deviation is calculated from the baseline weeks
- The latest week's z-score is calculated against that baseline
- An absolute z-score greater than or equal to `1.8` is marked as an anomaly

The regional drill-down compares the latest anomaly week with the previous week.

## Technologies

- Python 3.11
- DuckDB
- Pandas
- NumPy
- LangGraph
- LangChain OpenAI
- LangChain Core
- OpenAI GPT-4o
- Pydantic
- python-dotenv
- Streamlit
- Plotly

## Next Steps / Limitations

- This project uses synthetic weekly sales data generated in DuckDB; it does not currently connect to production BI or warehouse systems.
- Production use would add Snowflake or BigQuery connectivity for source ingestion and scalable KPI computation.
- Slack or email alerting could notify stakeholders automatically when an anomaly is detected.
- Expand `pytest` unit coverage for KPI calculations, anomaly thresholds, conditional routing, structured LLM output, and regional drill-down logic.
