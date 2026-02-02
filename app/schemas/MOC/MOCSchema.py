from pydantic import BaseModel
import datetime
from typing import Any, Optional, List
 
 
# =========================================================
# CREATE REQUEST
# =========================================================
class MOCRequest(BaseModel):
    station_name: str
    title: str
    date: datetime.date                     # ✅ fixed
    priority: str
    modification_type: str
    time_limit: str
    shutdown_required: bool
    present_system: Optional[str] = None
    proposed_change: Optional[str] = None
    justification: Optional[str] = None
    objectives: Optional[str] = None
    other_units_impacted: Optional[str] = None
    statutory_approval_required: Optional[bool] = None
    statutory_approval_details: Optional[str] = None
    impact_of_modification: Optional[str] = None
    consequences_non_implementation: Optional[str] = None
    hse: bool
    efficiency: bool
    quality: bool
    reliability: bool
    other_aspects: Optional[str] = None
    objectives_achieved: Optional[str] = None
    attachments: Optional[str] = None
    comments: Optional[str] = None
    status: str
    is_active: bool
    created_by: str
    updated_by: str
    submission_date: Optional[datetime.datetime]   # ✅ fixed
 
 
# =========================================================
# DETAIL RESPONSE
# =========================================================
class MOCRequestDetail(BaseModel):
    moc_request_id: Optional[int] = None
    moc_request_no: str
    station_name: str
    title: str
    date: datetime.date                     # ✅ fixed
    priority: str
    modification_type: str
 
    time_limit: Optional[str] = None
    shutdown_required: Optional[bool] = None
    present_system: Optional[str] = None
    proposed_change: Optional[str] = None
    justification: Optional[str] = None
    objectives: Optional[str] = None
    other_units_impacted: Optional[str] = None
    statutory_approval_required: Optional[bool] = None
    statutory_approval_details: Optional[str] = None
    impact_of_modification: Optional[str] = None
    consequences_non_implementation: Optional[str] = None
 
    hse: Optional[bool] = None
    efficiency: Optional[bool] = None
    quality: Optional[bool] = None
    reliability: Optional[bool] = None
 
    other_aspects: Optional[str] = None
    objectives_achieved: Optional[str] = None
    attachments: Optional[str] = None
    comments: Optional[str] = None
    reviewer_comments: Optional[str] = None
    approver_comments: Optional[str] = None
 
    status: Optional[str] = None
    is_active: Optional[bool] = None
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
 
    submission_date: Optional[datetime.datetime] = None
    hira_approved_date: Optional[datetime.datetime] = None
    sic_approved_date: Optional[datetime.datetime] = None
    approved_date: Optional[datetime.datetime] = None
    closure_date: Optional[datetime.datetime] = None
 
    sic_comments: Optional[str] = None
    closure_comments: Optional[str] = None
 
    created_at: Optional[datetime.datetime] = None
    updated_at: Optional[datetime.datetime] = None
 
    hira_entries: Optional[List[Any]] = None
    hira_reviewer_id: Optional[int] = None
    hira_reviewer_name: Optional[str] = None
    sic_id: Optional[int] = None
    sic_name: Optional[str] = None
    approver_id: Optional[int] = None
    approver_name: Optional[str] = None
 
    closure_exists: Optional[bool] = None
    closure_data: Optional[dict] = None
 
    class Config:
        from_attributes = True   # ✅ Pydantic v2 fix
 
 
# =========================================================
# STATUS COUNT
# =========================================================
class MOCStatusCountRequest(BaseModel):
    user_id: int
 
 
# =========================================================
# UPDATE REQUEST
# =========================================================
class UpdateMOCRequest(BaseModel):
    moc_request_no: str
    station_name: str
    title: str
    date: datetime.date                      # ✅ fixed
    priority: str
    modification_type: str
    time_limit:str               # ✅ fixed
    shutdown_required: bool
 
    present_system: str
    proposed_change: str
    justification: str
    objectives: str
    other_units_impacted: str
    statutory_approval_required: bool
    statutory_approval_details: Optional[str]
    impact_of_modification: Optional[str]
    consequences_non_implementation: Optional[str]
 
    hse: bool
    efficiency: bool
    quality: bool
    reliability: bool
    other_aspects: Optional[str]
    objectives_achieved: Optional[str]
 
    attachments: Optional[str]
    comments: Optional[str]
    reviewer_comments: Optional[str]
    approver_comments: Optional[str]
 
    submission_date: Optional[datetime.datetime]
    hira_approved_date: Optional[datetime.datetime]
    sic_approved_date: Optional[datetime.datetime]
    approved_date: Optional[datetime.datetime]
    closure_date: Optional[datetime.datetime] = None
 
    sic_comments: Optional[str] = None
    closure_comments: Optional[str] = None
 
    status: str
    is_active: bool
    updated_by: str
 
 
# =========================================================
# ENGINEER
# =========================================================
class EngineerDetail(BaseModel):
    user_id: Optional[int]
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    email: Optional[str]
    contact_phone: Optional[str]
    role_name: Optional[str]
 
    class Config:
        from_attributes = True   # ✅ Pydantic v2 fix
 
 
class EngineerListResponse(BaseModel):
    statusCode: str
    statusMessage: str
    data: List[EngineerDetail]
 
 
# =========================================================
# LIST BY USER
# =========================================================
class MOCRequestByUser(BaseModel):
    moc_request_id: Optional[int]
    moc_request_no: Optional[str]
    station_name: Optional[str]
    title: Optional[str]
    date: Optional[datetime.date]            # ✅ fixed
    priority: Optional[str]
    modification_type: Optional[str]
    time_limit: Optional[str]
    shutdown_required: Optional[bool]
    present_system: Optional[str]
    proposed_change: Optional[str]
    justification: Optional[str]
    objectives: Optional[str]
    other_units_impacted: Optional[str]
    statutory_approval_required: Optional[bool]
    statutory_approval_details: Optional[str]
    impact_of_modification: Optional[str]
    consequences_non_implementation: Optional[str]
 
    hse: Optional[bool]
    efficiency: Optional[bool]
    quality: Optional[bool]
    reliability: Optional[bool]
 
    other_aspects: Optional[str]
    objectives_achieved: Optional[str]
    attachments: Optional[str]
    comments: Optional[str]
    reviewer_comments: Optional[str]
    approver_comments: Optional[str]
 
    status: Optional[str]
    is_active: Optional[bool]
    created_by: Optional[str]
    updated_by: Optional[str]
 
    closure_date: Optional[datetime.datetime] = None
    sic_comments: Optional[str] = None
    closure_comments: Optional[str] = None
 
    submission_date: Optional[datetime.datetime]
    hira_approved_date: Optional[datetime.datetime]
    sic_approved_date: Optional[datetime.datetime]
    approved_date: Optional[datetime.datetime]
 
    created_at: Optional[datetime.datetime]
    updated_at: Optional[datetime.datetime]
 
    class Config:
        from_attributes = True   # ✅ Pydantic v2 fix
