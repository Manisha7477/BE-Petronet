# app/routers/product_dispatch_category_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_category_schema import (
    ProductDispatchCategoryCreate,
    ProductDispatchCategoryUpdate
)
from app.crud.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_category_crud import (
    create_product_dispatch_category,
    update_product_dispatch_category,
    delete_product_dispatch_category
)
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/product-dispatch-category",
    tags=["Product Dispatch Category"],dependencies=[Depends(validate_token)]
)


@router.post("/")
def create_product_dispatch_category_api(
    payload: ProductDispatchCategoryCreate,
    db: Session = Depends(get_db)
):
    category_id = create_product_dispatch_category(db, payload)
    return {
        "message": "Product dispatch category created successfully",
        "p_dispatch_id": category_id
    }


@router.put("/{p_dispatch_id}")
def update_product_dispatch_category_api(
    p_dispatch_id: int,
    payload: ProductDispatchCategoryUpdate,
    db: Session = Depends(get_db)
):
    updated = update_product_dispatch_category(db, p_dispatch_id, payload)
    if not updated:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    return {"message": "Product dispatch category updated successfully"}


@router.delete("/{p_dispatch_id}")
def delete_product_dispatch_category_api(
    p_dispatch_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_product_dispatch_category(db, p_dispatch_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product dispatch category not found")

    return {"message": "Product dispatch category deleted successfully"}
