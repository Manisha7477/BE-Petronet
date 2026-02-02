from pydantic import BaseModel
from typing import Optional
from datetime import date, time


class CompositeElectricalIsolationPermitBase(BaseModel):
    composite_work_permit_id: Optional[int] = None

    work_permit_number: Optional[str] = None
    work_clearance_time: Optional[time] = None
    work_clearance_date: Optional[date] = None

    cross_reference_of_other_permit: Optional[str] = None
    department_section_area: Optional[str] = None
    equipment_number_to_be_isolated: Optional[str] = None
    name_of_equipment_circuit: Optional[str] = None

    description_of_work: Optional[str] = None

    issuer_name: Optional[str] = None
    issuer_designation: Optional[str] = None
    issuer_signature: Optional[str] = None

    status: Optional[str] = None
    created_by: Optional[str] = None


class CompositeElectricalIsolationPermitCreate(
    CompositeElectricalIsolationPermitBase
):
    pass


class CompositeElectricalIsolationPermitUpdate(
    CompositeElectricalIsolationPermitBase
):
    pass
