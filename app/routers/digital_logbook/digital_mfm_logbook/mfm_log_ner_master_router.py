from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import date, datetime, time

from app.database import get_db
from app.utils.access_service import validate_token

router = APIRouter(
    prefix="/mfm-log-ner-master",
    tags=["MFM Log NER Master"],dependencies=[Depends(validate_token)]
)

# =====================================================
# SCHEMAS (ALL FIELDS)
# =====================================================

class MFMLogNERMasterCreate(BaseModel):
    station: Optional[str]
    station_in_charge: Optional[str]
    shift: Optional[str]
    start_time: Optional[time]
    log_date: Optional[date]

    psp: Optional[float]

    dc_voltage_op: Optional[float]
    dc_current_op: Optional[float]

    cp_charger: Optional[str]
    cp_ac_ip_voltage: Optional[float]
    cp_ac_ip_current: Optional[float]
    cp_dc_op_voltage: Optional[float]
    cp_dc_op_current: Optional[float]
    cp_battery_cell_voltage: Optional[float]
    cp_battery_earth_leak: Optional[float]

    telecom_charger: Optional[str]
    ac_ip_voltage_telecom: Optional[float]
    ac_ip_current_telecom: Optional[float]
    telecom_charger_dc_op_voltage: Optional[float]
    telecom_charger_dc_op_current: Optional[float]
    telecom_charger_battery_cell_voltage: Optional[float]
    telecom_charger_battery_earth_leak: Optional[float]

    kva_dg: Optional[float]
    dg_ltrs: Optional[float]

    # ---------- SV-3 ----------
    sv3_import: Optional[float]
    sv3_export: Optional[float]
    sv3_dg_ltrs: Optional[float]
    sv3_neriya_station: Optional[str]
    sv3_kwh: Optional[float]
    sv3_kvarh: Optional[float]
    sv3_pf: Optional[float]
    sv3_psp: Optional[float]
    sv3_volt: Optional[float]
    sv3_curr: Optional[float]
    sv3_tc: Optional[float]
    sv3_fwt_level: Optional[float]
    sv3_fwt_1: Optional[float]
    sv3_fwt_2: Optional[float]
    sv3_dg_ltrs_2: Optional[float]

    # ---------- SV-4 ----------
    sv4_import: Optional[float]
    sv4_export: Optional[float]
    sv4_dg_ltrs: Optional[float]
    sv4_neriya_station: Optional[str]
    sv4_kwh: Optional[float]
    sv4_kvarh: Optional[float]
    sv4_pf: Optional[float]
    sv4_psp: Optional[float]
    sv4_volt: Optional[float]
    sv4_curr: Optional[float]
    sv4_tc: Optional[float]
    sv4_fwt_level: Optional[float]
    sv4_fwt_1: Optional[float]
    sv4_fwt_2: Optional[float]
    sv4_dg_ltrs_2: Optional[float]

    remarks: Optional[str]
    status: Optional[str]

    created_at : Optional[datetime] = None
    created_by :Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class MFMLogNERMasterUpdate(MFMLogNERMasterCreate):
    pass


# =====================================================
# POST — CREATE MASTER
# =====================================================

@router.post("/")
def create_mfm_log_ner_master(
    payload: MFMLogNERMasterCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO mfm_log_ner_master (
            station, station_in_charge, shift, start_time, log_date,

            psp, dc_voltage_op, dc_current_op,

            cp_charger, cp_ac_ip_voltage, cp_ac_ip_current,
            cp_dc_op_voltage, cp_dc_op_current,
            cp_battery_cell_voltage, cp_battery_earth_leak,

            telecom_charger, ac_ip_voltage_telecom, ac_ip_current_telecom,
            telecom_charger_dc_op_voltage, telecom_charger_dc_op_current,
            telecom_charger_battery_cell_voltage, telecom_charger_battery_earth_leak,

            kva_dg, dg_ltrs,

            sv3_import, sv3_export, sv3_dg_ltrs, sv3_neriya_station,
            sv3_kwh, sv3_kvarh, sv3_pf, sv3_psp, sv3_volt, sv3_curr,
            sv3_tc, sv3_fwt_level, sv3_fwt_1, sv3_fwt_2, sv3_dg_ltrs_2,

            sv4_import, sv4_export, sv4_dg_ltrs, sv4_neriya_station,
            sv4_kwh, sv4_kvarh, sv4_pf, sv4_psp, sv4_volt, sv4_curr,
            sv4_tc, sv4_fwt_level, sv4_fwt_1, sv4_fwt_2, sv4_dg_ltrs_2,

            remarks, status   ,created_at,created_by ,updated_at ,updated_by

        )
        VALUES (
            :station, :station_in_charge, :shift, :start_time, :log_date,

            :psp, :dc_voltage_op, :dc_current_op,

            :cp_charger, :cp_ac_ip_voltage, :cp_ac_ip_current,
            :cp_dc_op_voltage, :cp_dc_op_current,
            :cp_battery_cell_voltage, :cp_battery_earth_leak,

            :telecom_charger, :ac_ip_voltage_telecom, :ac_ip_current_telecom,
            :telecom_charger_dc_op_voltage, :telecom_charger_dc_op_current,
            :telecom_charger_battery_cell_voltage, :telecom_charger_battery_earth_leak,

            :kva_dg, :dg_ltrs,

            :sv3_import, :sv3_export, :sv3_dg_ltrs, :sv3_neriya_station,
            :sv3_kwh, :sv3_kvarh, :sv3_pf, :sv3_psp, :sv3_volt, :sv3_curr,
            :sv3_tc, :sv3_fwt_level, :sv3_fwt_1, :sv3_fwt_2, :sv3_dg_ltrs_2,

            :sv4_import, :sv4_export, :sv4_dg_ltrs, :sv4_neriya_station,
            :sv4_kwh, :sv4_kvarh, :sv4_pf, :sv4_psp, :sv4_volt, :sv4_curr,
            :sv4_tc, :sv4_fwt_level, :sv4_fwt_1, :sv4_fwt_2, :sv4_dg_ltrs_2,

            :remarks, :status,:created_at,:created_by ,:updated_at ,:updated_by

        )
        RETURNING mfm_log_ner_id
    """)

    result = db.execute(query, payload.dict())
    db.commit()

    return {
        "message": "MFM Log NER Master created successfully",
        "mfm_log_ner_id": result.scalar()
    }


# =====================================================
# PUT — FULL UPDATE (ALL FIELDS)
# =====================================================

@router.put("/{mfm_log_ner_id}")
def update_mfm_log_ner_master(
    mfm_log_ner_id: int,
    payload: MFMLogNERMasterUpdate,
    db: Session = Depends(get_db)
):
    params = payload.dict()
    params["id"] = mfm_log_ner_id

    query = text("""
        UPDATE mfm_log_ner_master
        SET
            station = :station,
            station_in_charge = :station_in_charge,
            shift = :shift,
            start_time = :start_time,
            log_date = :log_date,

            psp = :psp,
            dc_voltage_op = :dc_voltage_op,
            dc_current_op = :dc_current_op,

            cp_charger = :cp_charger,
            cp_ac_ip_voltage = :cp_ac_ip_voltage,
            cp_ac_ip_current = :cp_ac_ip_current,
            cp_dc_op_voltage = :cp_dc_op_voltage,
            cp_dc_op_current = :cp_dc_op_current,
            cp_battery_cell_voltage = :cp_battery_cell_voltage,
            cp_battery_earth_leak = :cp_battery_earth_leak,

            telecom_charger = :telecom_charger,
            ac_ip_voltage_telecom = :ac_ip_voltage_telecom,
            ac_ip_current_telecom = :ac_ip_current_telecom,
            telecom_charger_dc_op_voltage = :telecom_charger_dc_op_voltage,
            telecom_charger_dc_op_current = :telecom_charger_dc_op_current,
            telecom_charger_battery_cell_voltage = :telecom_charger_battery_cell_voltage,
            telecom_charger_battery_earth_leak = :telecom_charger_battery_earth_leak,

            kva_dg = :kva_dg,
            dg_ltrs = :dg_ltrs,

            sv3_import = :sv3_import,
            sv3_export = :sv3_export,
            sv3_dg_ltrs = :sv3_dg_ltrs,
            sv3_neriya_station = :sv3_neriya_station,
            sv3_kwh = :sv3_kwh,
            sv3_kvarh = :sv3_kvarh,
            sv3_pf = :sv3_pf,
            sv3_psp = :sv3_psp,
            sv3_volt = :sv3_volt,
            sv3_curr = :sv3_curr,
            sv3_tc = :sv3_tc,
            sv3_fwt_level = :sv3_fwt_level,
            sv3_fwt_1 = :sv3_fwt_1,
            sv3_fwt_2 = :sv3_fwt_2,
            sv3_dg_ltrs_2 = :sv3_dg_ltrs_2,

            sv4_import = :sv4_import,
            sv4_export = :sv4_export,
            sv4_dg_ltrs = :sv4_dg_ltrs,
            sv4_neriya_station = :sv4_neriya_station,
            sv4_kwh = :sv4_kwh,
            sv4_kvarh = :sv4_kvarh,
            sv4_pf = :sv4_pf,
            sv4_psp = :sv4_psp,
            sv4_volt = :sv4_volt,
            sv4_curr = :sv4_curr,
            sv4_tc = :sv4_tc,
            sv4_fwt_level = :sv4_fwt_level,
            sv4_fwt_1 = :sv4_fwt_1,
            sv4_fwt_2 = :sv4_fwt_2,
            sv4_dg_ltrs_2 = :sv4_dg_ltrs_2,

            remarks = :remarks,
            status = :status
                  ,created_at =:created_at ,created_by =:created_by ,updated_at =:updated_at ,updated_by=:updated_by

        WHERE mfm_log_ner_id = :id
    """)

    result = db.execute(query, params)
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="MFM Log NER master not found"
        )

    return {"message": "MFM Log NER Master updated successfully"}


# =====================================================
# DELETE
# =====================================================

@router.delete("/{mfm_log_ner_id}")
def delete_mfm_log_ner_master(
    mfm_log_ner_id: int,
    db: Session = Depends(get_db)
):
    result = db.execute(
        text("""
            DELETE FROM mfm_log_ner_master
            WHERE mfm_log_ner_id = :id
        """),
        {"id": mfm_log_ner_id}
    )
    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="MFM Log NER master not found"
        )

    return {"message": "MFM Log NER Master deleted successfully"}
