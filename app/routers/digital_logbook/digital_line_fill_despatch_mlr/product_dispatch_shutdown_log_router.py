# app/routers/product_dispatch_shutdown_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_shutdown_log_schema import (
    ProductDispatchShutdownCreate,
    ProductDispatchShutdownUpdate
)
from app.crud.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_shutdown_log_crud import (
    create_product_dispatch_shutdown,
    update_product_dispatch_shutdown,
    delete_product_dispatch_shutdown
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/product-dispatch-shutdown",
    tags=["Product Dispatch Shutdown"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_product_dispatch_shutdown_api(
    payload: ProductDispatchShutdownCreate,
    db: Session = Depends(get_db)
):
    shutdown_id = create_product_dispatch_shutdown(db, payload)
    return {
        "message": "Product dispatch shutdown log created successfully",
        "p_dispatch_shutdown_id": shutdown_id
    }


@router.put("/{p_dispatch_shutdown_id}")
def update_product_dispatch_shutdown_api(
    p_dispatch_shutdown_id: int,
    payload: ProductDispatchShutdownUpdate,
    db: Session = Depends(get_db)
):
    updated = update_product_dispatch_shutdown(db, p_dispatch_shutdown_id, payload)
    if not updated:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    return {"message": "Product dispatch shutdown log updated successfully"}


@router.delete("/{p_dispatch_shutdown_id}")
def delete_product_dispatch_shutdown_api(
    p_dispatch_shutdown_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_product_dispatch_shutdown(db, p_dispatch_shutdown_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Product dispatch shutdown log not found"
        )

    return {"message": "Product dispatch shutdown log deleted successfully"}
