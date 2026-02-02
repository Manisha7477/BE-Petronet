from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date, time


class CompositeElectricalIsolationPermitSchema(BaseModel):
    ceip_id: int

    composite_work_permit_id: Optional[int]

    work_permit_number: Optional[str]

    work_clearance_time: Optional[time]
    work_clearance_date: Optional[date]

    cross_reference_of_other_permit: Optional[str]

    department_section_area: Optional[str]

    equipment_number_to_be_isolated: Optional[str]

    name_of_equipment_circuit: Optional[str]

    description_of_work: Optional[str]

    issuer_name: Optional[str]
    issuer_designation: Optional[str]
    issuer_signature: Optional[str]

    status: Optional[str]

    created_by: Optional[str]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
