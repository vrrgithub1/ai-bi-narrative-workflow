from typing import TypedDict, Optional
from pydantic import BaseModel, Field

class ExecutiveBrief(BaseModel):
    headline: str = Field(description="One-line executive takeaway.")
    status: str = Field(description="NORMAL, WATCH, or ALERT")
    narrative: str = Field(description="3-4 sentence plain-English summary of performance.")
    key_drivers: list[str] = Field(description="Top contributing regions, products, or trends.")
    recommended_actions: list[str]

class BIWorkflowState(TypedDict):
    kpi_summary: list[dict]
    anomalies_detected: list[dict]
    has_anomaly: bool
    root_cause_findings: Optional[list[dict]]
    executive_brief: Optional[dict]