# app/crud/product_dispatch_hourly_crud.py
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.digital_logbook.digital_line_fill_despatch_mlr.product_dispatch_hourly_log_schema import (
    ProductDispatchHourlyCreate,
    ProductDispatchHourlyUpdate
)


def create_product_dispatch_hourly(db: Session, payload: ProductDispatchHourlyCreate):
    query = text("""
        INSERT INTO product_dispatch_hourly_log (
            category_master_id,
            log_date, log_time,
            mangalore_pres, mangalore_tnk, mangalore_suc, mangalore_vol,
            mangalore_cur, mangalore_den, mangalore_tmp, mangalore_flw,
            nadiya_pres, nadiya_vlv, nadiya_mat, nadiya_flw,
            hassan_pres, hassan_bat, hassan_mat, hassan_qty,
            hassan_den, hassan_frm, hassan_flw,
            bangalore_pres, bangalore_bat, bangalore_mat, bangalore_frm,
            bangalore_to, bangalore_flw, bangalore_tnk
                    ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :category_master_id,
            :log_date, :log_time,
            :mangalore_pres, :mangalore_tnk, :mangalore_suc, :mangalore_vol,
            :mangalore_cur, :mangalore_den, :mangalore_tmp, :mangalore_flw,
            :nadiya_pres, :nadiya_vlv, :nadiya_mat, :nadiya_flw,
            :hassan_pres, :hassan_bat, :hassan_mat, :hassan_qty,
            :hassan_den, :hassan_frm, :hassan_flw,
            :bangalore_pres, :bangalore_bat, :bangalore_mat, :bangalore_frm,
            :bangalore_to, :bangalore_flw, :bangalore_tnk
                 ,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING p_dispatch_hour_id
    """)

    result = db.execute(query, payload.model_dump())
    db.commit()
    return result.fetchone()[0]


def update_product_dispatch_hourly(
    db: Session,
    p_dispatch_hour_id: int,
    payload: ProductDispatchHourlyUpdate
):
    data = payload.model_dump(exclude_unset=True)
    if not data:
        return False

    set_clause = ", ".join([f"{k} = :{k}" for k in data.keys()])
    data["p_dispatch_hour_id"] = p_dispatch_hour_id

    query = text(f"""
        UPDATE product_dispatch_hourly_log
        SET {set_clause}
        WHERE p_dispatch_hour_id = :p_dispatch_hour_id
    """)

    db.execute(query, data)
    db.commit()
    return True


def delete_product_dispatch_hourly(db: Session, p_dispatch_hour_id: int):
    query = text("""
        DELETE FROM product_dispatch_hourly_log
        WHERE p_dispatch_hour_id = :p_dispatch_hour_id
    """)
    result = db.execute(query, {"p_dispatch_hour_id": p_dispatch_hour_id})
    db.commit()
    return result.rowcount > 0
