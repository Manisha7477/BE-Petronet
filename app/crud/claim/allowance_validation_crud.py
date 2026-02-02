from decimal import Decimal

from fastapi import HTTPException

from typing import List

from app.models.claim.allowance_admission_child import AllowanceAdmissionChild
from app.models.claim.allowance_claim import AllowanceClaim
from app.schemas.claim.allowance_validation_schema import AdmissionChild
 
 
# -------------------------

# Grade-wise limits

# -------------------------

PACKING_GRADE_LIMITS = {

    "E1": Decimal("13000"),

    "E2": Decimal("13000"),

    "E3": Decimal("13000"),

    "E4": Decimal("13000"),

    "E5": Decimal("16000"),

    "E6": Decimal("16000"),

    "E7": Decimal("16000"),

}
 
 
# -------------------------

# Packing Charges Validation

# -------------------------

def validate_packing_charges(grade: str, amount_claimed: Decimal):

    if grade not in PACKING_GRADE_LIMITS:

        raise HTTPException(

            status_code=400,

            detail="Invalid grade"

        )
 
    max_allowed = PACKING_GRADE_LIMITS[grade]
 
    if amount_claimed > max_allowed:

        raise HTTPException(

            status_code=400,

            detail=f"Packing & loading charges for grade {grade} cannot exceed ₹{max_allowed}"

        )
 
    return {

        "status": "APPROVED",

        "grade": grade,

        "approved_amount": amount_claimed,

        "max_allowed": max_allowed

    }
 
 
# -------------------------

# Admission Validation

# -------------------------

# def validate_admission_claim(children: List[AdmissionChild]):

#     MAX_CHILDREN = 2

#     MAX_PER_CHILD = Decimal("2500")
 
#     if len(children) > MAX_CHILDREN:

#         raise HTTPException(

#             status_code=400,

#             detail="Maximum 2 dependent children are allowed"

#         )
 
#     total_amount = Decimal("0")
 
#     for child in children:

#         if child.amount_claimed > MAX_PER_CHILD:

#             raise HTTPException(

#                 status_code=400,

#                 detail=f"Amount for {child.child_name} exceeds ₹{MAX_PER_CHILD}"

#             )

#         total_amount += child.amount_claimed
 
#     return {

#         "status": "APPROVED",

#         "children_count": len(children),

#         "total_approved_amount": total_amount

#     }


from sqlalchemy.orm import Session
from decimal import Decimal
from fastapi import HTTPException

def validate_admission_claim(
    user_id: int,
    station_id: int,
    children: list[AdmissionChild],
    db: Session
):
    MAX_CHILDREN = 2
    MAX_PER_CHILD = Decimal("2500")

    # ======================================================
    # STEP 1: Count existing children for THIS station
    # ======================================================
    existing_children_count = (
        db.query(AllowanceAdmissionChild)
        .filter(
            AllowanceAdmissionChild.user_id == user_id,
            AllowanceAdmissionChild.station_id == station_id
        )
        .count()
    )

    # ======================================================
    # STEP 2: If already reached limit → check latest status
    # ======================================================
    if existing_children_count >= MAX_CHILDREN:
        latest_entry = (
            db.query(AllowanceAdmissionChild, AllowanceClaim.status)
            .join(
                AllowanceClaim,
                AllowanceAdmissionChild.allowance_claim_id
                == AllowanceClaim.allowance_claim_id
            )
            .filter(
                AllowanceAdmissionChild.user_id == user_id,
                AllowanceAdmissionChild.station_id == station_id
            )
            .order_by(
                AllowanceAdmissionChild.allowance_admission_child_id.desc()
            )
            .first()
        )

        if latest_entry:
            _, claim_status = latest_entry
            status = (claim_status or "").lower()

            if "rejected" not in status:
                raise HTTPException(
                    status_code=400,
                    detail="Admission allowance already claimed for this station."
                )

    # ======================================================
    # STEP 3: Prevent exceeding limit with current request
    # ======================================================
    if existing_children_count + len(children) > MAX_CHILDREN:
        raise HTTPException(
            status_code=400,
            detail="Admission allowance allowed only for 2 children per station."
        )

    # ======================================================
    # STEP 4: Already claimed child names (same station)
    # ======================================================
    existing_children = (
        db.query(AllowanceAdmissionChild.child_name)
        .filter(
            AllowanceAdmissionChild.user_id == user_id,
            AllowanceAdmissionChild.station_id == station_id
        )
        .all()
    )

    claimed_child_names = {
        c.child_name.lower() for c in existing_children if c.child_name
    }

    incoming_names = [
        c.child_name.lower() for c in children if c.child_name
    ]

    if len(incoming_names) != len(set(incoming_names)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate child found in request."
        )

    # ======================================================
    # STEP 5: Per-child validation
    # ======================================================
    total_amount = Decimal("0")

    for child in children:
        name = child.child_name.lower()

        if name in claimed_child_names:
            raise HTTPException(
                status_code=400,
                detail=f"Admission allowance already claimed for {child.child_name} at this station."
            )

        if child.amount_claimed > MAX_PER_CHILD:
            raise HTTPException(
                status_code=400,
                detail=f"Amount for {child.child_name} exceeds ₹{MAX_PER_CHILD}"
            )

        total_amount += child.amount_claimed

    # ======================================================
    # SUCCESS
    # ======================================================
    return {
        "status": "APPROVED",
        "children_count": len(children),
        "total_approved_amount": total_amount
    }

