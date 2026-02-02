from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud.claim.get_all_asset_claim_details_crud import get_asset_entitlement
from app.schemas.claim.get_all_asset_claim_details_schema import AssetEntitlementResponse



router = APIRouter(
    prefix="/get-all-asset-claim_card_details",
    tags=["Asset Claim"],
)


@router.get(
    "/entitlement",
    response_model=AssetEntitlementResponse,
)
def get_asset_entitlement_api(
    user_id: int,
    category: str,
    item_type: str,
    sub_category: Optional[str] = None,   # ✅ ADD THIS
    db: Session = Depends(get_db),
):
    try:
        return get_asset_entitlement(
            db=db,
            user_id=user_id,
            category=category,
            item_type=item_type,
            sub_category=sub_category,     # ✅ PASS IT
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    

