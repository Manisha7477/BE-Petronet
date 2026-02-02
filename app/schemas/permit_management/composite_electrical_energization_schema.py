from pydantic import BaseModel
from typing import Optional
from datetime import date, time


class CompositeElectricalEnergizationPermitBase(BaseModel):
    composite_work_permit_id: Optional[int] = None

    work_permit_number: Optional[str] = None
    work_clearance_time: Optional[time] = None
    work_clearance_date: Optional[date] = None

    name_of_equipment_circuit: Optional[str] = None
    department_section_area: Optional[str] = None
    equipment_number_to_be_energized: Optional[str] = None
    cross_reference_of_other_permit: Optional[str] = None

    issuer_name: Optional[str] = None
    issuer_designation: Optional[str] = None
    issuer_signature: Optional[str] = None

    status: Optional[str] = None
    created_by: Optional[str] = None


class CompositeElectricalEnergizationPermitCreate(
    CompositeElectricalEnergizationPermitBase
):
    pass


class CompositeElectricalEnergizationPermitUpdate(
    CompositeElectricalEnergizationPermitBase
):
    pass
