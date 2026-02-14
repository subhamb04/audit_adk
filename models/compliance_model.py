from enum import Enum
from typing import List
from pydantic import BaseModel, Field


class ControlStatus(str, Enum):
    COMPLIANT = "COMPLIANT"
    PARTIAL = "PARTIAL"
    NON_COMPLIANT = "NON_COMPLIANT"


class ControlEvaluation(BaseModel):
    control_id: str = Field(...)
    status: ControlStatus
    evidence_excerpt: str
    reason: str


class ComplianceReport(BaseModel):
    controls: List[ControlEvaluation]