# app/schemas/hira_entry_schema.py
from pydantic import BaseModel
from typing import Optional

class HiraEntryCreate(BaseModel):
    moc_request_no: str
    activity: str
    hazard: str
    consequence: str
    control_measures: str
    risk_level: str
    comments_initiator: Optional[str] = None
    hira_reviewer_id: int
    created_by: str


class UpdateHIRAEntry(BaseModel):
    moc_request_no: str
    hira_id: int
    activity: str
    hazard: str
    consequence: str
    control_measures: Optional[str] = None
    risk_level: str
    comments_initiator: Optional[str] = None
    hira_reviewer_id: int
    updated_by: str