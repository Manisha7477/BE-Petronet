# app/crud/product_dispatch_shutdown_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_shutdown_log_schema import (
    ProductDispatchShutdownCreate,
    ProductDispatchShutdownUpdate
)


def create_product_dispatch_shutdown(db: Session, payload: ProductDispatchShutdownCreate):
    query = text("""
        INSERT INTO product_dispatch_shutdown_log (
            category_master_id,
            log_date,
            shift_v_from, shift_v_to, shift_v_sub_total,
            shift_w_from, shift_w_to, shift_w_sub_total,
            shift_c_from, shift_c_to, shift_c_sub_total,
            total, previous, sd_hours, cumulative, reason_remarks   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :category_master_id,
            :log_date,
            :shift_v_from, :shift_v_to, :shift_v_sub_total,
            :shift_w_from, :shift_w_to, :shift_w_sub_total,
            :shift_c_from, :shift_c_to, :shift_c_sub_total,
            :total, :previous, :sd_hours, :cumulative, :reason_remarks
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING p_dispatch_shutdown_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_product_dispatch_shutdown(
    db: Session,
    p_dispatch_shutdown_id: int,
    payload: ProductDispatchShutdownUpdate
):
    data = payload.model_dump(exclude_unset=True)

    if not data:
        return False

    set_clause = ", ".join([f"{key} = :{key}" for key in data.keys()])
    data["p_dispatch_shutdown_id"] = p_dispatch_shutdown_id

    query = text(f"""
        UPDATE product_dispatch_shutdown_log
        SET {set_clause}
        WHERE p_dispatch_shutdown_id = :p_dispatch_shutdown_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_product_dispatch_shutdown(db: Session, p_dispatch_shutdown_id: int):
    query = text("""
        DELETE FROM product_dispatch_shutdown_log
        WHERE p_dispatch_shutdown_id = :p_dispatch_shutdown_id
    """)
    result = db.execute(query, {"p_dispatch_shutdown_id": p_dispatch_shutdown_id})
    db.commit()
    return result.rowcount > 0
