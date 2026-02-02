# app/crud/product_dispatch_category_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_category_schema import (
    ProductDispatchCategoryCreate,
    ProductDispatchCategoryUpdate
)


def create_product_dispatch_category(db: Session, payload: ProductDispatchCategoryCreate):
    query = text("""
        INSERT INTO product_dispatch_category_master (
            station,
            station_in_charge,
            shift,
            start_time,
            logbook_date   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station,
            :station_in_charge,
            :shift,
            :start_time,
            :logbook_date,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING p_dispatch_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_product_dispatch_category(
    db: Session,
    p_dispatch_id: int,
    payload: ProductDispatchCategoryUpdate
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return False

    set_clause = ", ".join([f"{k} = :{k}" for k in data.keys()])
    data["p_dispatch_id"] = p_dispatch_id

    query = text(f"""
        UPDATE product_dispatch_category_master
        SET {set_clause}
        WHERE p_dispatch_id = :p_dispatch_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_product_dispatch_category(db: Session, p_dispatch_id: int):
    query = text("""
        DELETE FROM product_dispatch_category_master
        WHERE p_dispatch_id = :p_dispatch_id
    """)
    result = db.execute(query, {"p_dispatch_id": p_dispatch_id})
    db.commit()
    return result.rowcount > 0
