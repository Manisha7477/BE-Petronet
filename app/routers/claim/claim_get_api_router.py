from decimal import Decimal
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.crud.claim.get_apis import get_approved_asset_claims_by_user_id_sql, get_asset_claims_by_user_id_sql
from app.database import get_db
from app.routers.UserAuthR2 import make_download_url
from sqlalchemy.sql import text as sql_text
router = APIRouter(prefix="/get", tags=["Claims Get API's"])
from sqlalchemy import text


def attach_submissions_to_claims(db, claims):

    if not claims:
        return []

    claims_dict = [dict(c) for c in claims]
    claim_ids = [c["asset_claim_id"] for c in claims_dict]

    submissions = db.execute(
        text("""
            SELECT *
            FROM asset_claim_submission
            WHERE asset_claim_id = ANY(:claim_ids)
        """),
        {"claim_ids": claim_ids}
    ).mappings().all()

    submissions_map = {}

    for s in submissions:
        sub = dict(s)

        # ✅ MAKE DOCUMENTS DOWNLOADABLE
        if sub.get("document_names"):
            sub["document_names"] = [
                make_download_url(p.strip())
                for p in sub["document_names"].split(",")
                if p.strip()
            ]
        else:
            sub["document_names"] = []

        submissions_map.setdefault(
            sub["asset_claim_id"], []
        ).append(sub)

    for claim in claims_dict:
        claim["submissions"] = submissions_map.get(
            claim["asset_claim_id"], []
        )

    return claims_dict

def serialize_common(row):

    def fix_file(path):
        if not path:
            return None
        return make_download_url(path)

    def fix_multiple(path_list):
        if not path_list:
            return None
        return [fix_file(p.strip()) for p in path_list.split(",") if p.strip()]

    return {
        **row,


        # ✅ DOWNLOADABLE LINKS
        "document_names": fix_multiple(row.get("document_names")),
    }


@router.get("/asset-claims/user_id")
def get_asset_claims(


    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    claims = get_asset_claims_by_user_id_sql(db, user_id)

    if not claims:
        raise HTTPException(
            status_code=404,
            detail="No asset claims found for this user"
        )

    claims = attach_submissions_to_claims(db, claims)

    return {
        "success": True,
        "user_id": user_id,
        "data": claims
    }



@router.get("/approved-asset-claims/user_id")
def get_asset_claims(


    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    claims = get_approved_asset_claims_by_user_id_sql(db, user_id)

    if not claims:
        raise HTTPException(
            status_code=200,
            detail="No asset claims found for this user"
        )

    return {
        "success": True,
        "user_id": user_id,
        "data": claims
    }






@router.get("/asset-claims/all")
def get_asset_claims(
    user_id: str = Query(...),
    db: Session = Depends(get_db)
):
    # Step 1: requester
    requester = db.execute(
        text("""
            SELECT user_id
            FROM users
            WHERE user_id = :user_id
             
             
        """),
        {"user_id": user_id}
    ).fetchone()

    if not requester:
        raise HTTPException(status_code=404, detail="User not found")

    requester_id = requester.user_id

    # Step 2: role permission check
    has_role = db.execute(
        text("""
            SELECT 1
            FROM role_permissions
            WHERE user_id = :user_id
              AND submenu_id = 12
              AND role_id IN (4, 7, 10, 11)
            LIMIT 1
        """),
        {"user_id": requester_id}
    ).fetchone()

    # Step 3: fetch asset claims
    if has_role:
        # privileged → all assets
        claims = db.execute(
            text("""
                SELECT *
                FROM asset_claim
                ORDER BY created_at DESC NULLS LAST
            """)
        ).mappings().all()
    else:
        # not privileged → assets of subordinates only
        claims = db.execute(
            text("""
                SELECT ac.*
                FROM asset_claim ac
                JOIN users u
                  ON u.user_id = ac.created_by
                WHERE u.supervisor_id = :user_id
                 ORDER BY created_at DESC NULLS LAST
            """),
            {"user_id": requester_id}
        ).mappings().all()

# ✅ CALL IT HERE
    claims = attach_submissions_to_claims(db, claims)

    # Step 4: role-based arrays FROM role_permissions
    hr_ids = db.execute(
        text("""
            SELECT DISTINCT user_id
            FROM role_permissions
            WHERE submenu_id = 12
              AND role_id = 7
        """)
    ).scalars().all()

    finance_ids = db.execute(
        text("""
            SELECT DISTINCT user_id
            FROM role_permissions
            WHERE submenu_id = 12
              AND role_id = 11
        """)
    ).scalars().all()

    md_ids = db.execute(
        text("""
            SELECT DISTINCT user_id
            FROM role_permissions
            WHERE submenu_id = 12
              AND role_id = 10
        """)
    ).scalars().all()

    # Step 5: inject per asset record
    data = []
    for claim in claims:
        record = dict(claim)

        # supervisor_ids for THIS asset owner
        supervisor_row = db.execute(
            text("""
                SELECT supervisor_id
                FROM users
                WHERE user_id = :emp_id
            """),
            {"emp_id": claim["created_by"]}
        ).fetchone()

        record["supervisor_ids"] = (
            [supervisor_row.supervisor_id]
            if supervisor_row and supervisor_row.supervisor_id
            else []
        )

        record["hr_ids"] = hr_ids
        record["finance_ids"] = finance_ids
        record["md_ids"] = md_ids

        data.append(record)

    return {
        "success": True,
        "data": data
    }


@router.get("/asset-claims/by-id")
def get_asset_claim_by_id(
    asset_claim_id: int = Query(...),
    db: Session = Depends(get_db)
):
    asset_claim = db.execute(
        text("""
            SELECT *
            FROM asset_claim
            WHERE asset_claim_id = :asset_claim_id
             ORDER BY created_at DESC NULLS LAST
        """),
        {"asset_claim_id": asset_claim_id}
    ).mappings().first()

    if not asset_claim:
        raise HTTPException(status_code=404, detail="Asset claim not found")

    submissions = db.execute(
        text("""
            SELECT *
            FROM asset_claim_submission
            WHERE asset_claim_id = :asset_claim_id
        """),
        {"asset_claim_id": asset_claim_id}
    ).mappings().all()

    # 👇 CALL HERE
    serialized_submissions = [
        serialize_common(
            row=s,
           
        )
        for s in submissions
    ]

    return {
        "success": True,
        "asset_claim": asset_claim,
        "asset_claim_submissions": serialized_submissions
    }

@router.get("/encashment-claims/by-id")
def get_encashment_by_id(
    encashment_main_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # Encashment Main
    encashment_main = db.execute(
        text("""
            SELECT *
            FROM encashment_main
            WHERE encashment_main_id = :encashment_main_id
        """),
        {"encashment_main_id": encashment_main_id}
    ).mappings().first()

    if not encashment_main:
        raise HTTPException(status_code=404, detail="Encashment not found")

    # Leave Encashment (child table)
    leave_encashments = db.execute(
        text("""
            SELECT *
            FROM leave_encashment
            WHERE encashment_main_id = :encashment_main_id
        """),
        {"encashment_main_id": encashment_main_id}
    ).mappings().all()

    return {
        "success": True,
        "encashment_main": encashment_main,
        "leave_encashment": leave_encashments
    }

@router.get("/encashment-claims/by-user_id")
def get_encashment_by_employee(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    encashments = db.execute(
        text("""
            SELECT *
            FROM encashment_main
            WHERE created_by = :user_id
            ORDER BY created_at DESC NULLS LAST
        """),
        {"user_id": user_id}
    ).mappings().all()

    if not encashments:
        return {"success": True, "data": []}

    result = []

    for enc in encashments:
        leaves = db.execute(
            text("""
                SELECT *
                FROM leave_encashment
                WHERE encashment_main_id = :encashment_main_id
            """),
            {"encashment_main_id": enc["encashment_main_id"]}
        ).mappings().all()

        enc_dict = dict(enc)
        enc_dict["leave_encashment"] = leaves
        result.append(enc_dict)

    return {
        "success": True,
        "data": result
    }



@router.get("/encashment-claims/all")
def get_all_encashments(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # -------------------------------------------------
    # Role check (UNCHANGED)
    # -------------------------------------------------
    has_role = db.execute(
        text("""
            SELECT 1
            FROM role_permissions
            WHERE user_id = :user_id
              AND submenu_id = :submenu_id
              AND role_id IN (4, 7, 10, 11)
            LIMIT 1
        """),
        {"user_id": user_id, "submenu_id": 12}
    ).fetchone()

    # -------------------------------------------------
    # Fetch encashments (UNCHANGED)
    # -------------------------------------------------
    if has_role:
        encashments = db.execute(
            text("""
                SELECT *
                FROM encashment_main
                ORDER BY created_at DESC NULLS LAST
            """)
        ).mappings().all()
    else:
        encashments = db.execute(
            text("""
                SELECT em.*
                FROM encashment_main em
                JOIN users u ON u.user_id = em.created_by
                WHERE u.supervisor_id = :user_id
                ORDER BY em.encashment_main_id DESC
            """),
            {"user_id": user_id}
        ).mappings().all()

    # -------------------------------------------------
    # 🔥 NEW: role-based arrays (SAME AS ASSET CLAIM)
    # -------------------------------------------------
    hr_ids = db.execute(
        text("""
            SELECT DISTINCT user_id
            FROM role_permissions
            WHERE submenu_id = 12
              AND role_id = 7
        """)
    ).scalars().all()

    finance_ids = db.execute(
        text("""
            SELECT DISTINCT user_id
            FROM role_permissions
            WHERE submenu_id = 12
              AND role_id = 11
        """)
    ).scalars().all()

    md_ids = db.execute(
        text("""
            SELECT DISTINCT user_id
            FROM role_permissions
            WHERE submenu_id = 12
              AND role_id = 10
        """)
    ).scalars().all()

    # -------------------------------------------------
    # Response building (ONLY EXTENDED)
    # -------------------------------------------------
    result = []

    for enc in encashments:
        # leaves (UNCHANGED)
        leaves = db.execute(
            text("""
                SELECT *
                FROM leave_encashment
                WHERE encashment_main_id = :encashment_main_id
            """),
            {"encashment_main_id": enc["encashment_main_id"]}
        ).mappings().all()

        enc_dict = dict(enc)
        enc_dict["leave_encashment"] = leaves

        # -------------------------------------------------
        # 🔥 supervisor_ids (SAME LOGIC AS ASSET CLAIM)
        # -------------------------------------------------
        supervisor_row = db.execute(
            text("""
                SELECT supervisor_id
                FROM users
                WHERE user_id = :emp_id
            """),
            {"emp_id": enc["created_by"]}
        ).fetchone()

        enc_dict["supervisor_ids"] = (
            [supervisor_row.supervisor_id]
            if supervisor_row and supervisor_row.supervisor_id
            else []
        )

        # 🔥 role arrays
        enc_dict["hr_ids"] = hr_ids
        enc_dict["finance_ids"] = finance_ids
        enc_dict["md_ids"] = md_ids

        result.append(enc_dict)

    return {
        "success": True,
        "data": result
    }

def serialize_documents(rows):
    data = []
    for r in rows:
        r = dict(r)
        r = make_document_fields_downloadable(
            r,
            ["document_names", "bill_path", "attachment_path"]
        )
        data.append(r)
    return data

from sqlalchemy import text
from sqlalchemy.orm import Session
from app.routers.UserAuthR2 import make_download_url
import os

import os
import json

BASE_STORAGE_DIR = "files"
import os
import json

def make_downloadable(value) -> list[str]:
    """
    Always returns a list of downloadable URLs.
    Handles:
    - comma-separated paths
    - JSON string arrays
    - absolute Windows paths
    """
    if not value:
        return []

    # ----------------------------
    # Normalize input to list
    # ----------------------------
    if isinstance(value, str):
        value = value.strip()
        if value.startswith("["):
            try:
                paths = json.loads(value)
            except Exception:
                paths = [value]
        else:
            paths = value.split(",")
    elif isinstance(value, list):
        paths = value
    else:
        return []

    urls = []

    for p in paths:
        if not p:
            continue

        # normalize slashes
        p = p.strip().replace("\\", "/")

        # ----------------------------
        # Convert absolute → relative
        # ----------------------------
        if "/files/" in p:
            p = "files/" + p.split("/files/", 1)[1]

        # safety: remove accidental quotes
        p = p.strip('"').strip("'")

        urls.append(make_download_url(p))

    return urls

def make_document_fields_downloadable(row: dict, fields: list[str]) -> dict:
    for field in fields:
        row[field] = make_downloadable(row.get(field))
    return row



# @router.get("/asset-claims/cards")
# def get_asset_claim_cards(
#     user_id: int = Query(...),
#     db: Session = Depends(get_db)
# ):
#     # --------------------------------------------------
#     # 1️⃣ USER CHECK
#     # --------------------------------------------------
#     requester = db.execute(
#         text("""
#             SELECT user_id
#             FROM users
#             WHERE user_id = :user_id
#         """),
#         {"user_id": user_id}
#     ).fetchone()

#     if not requester:
#         raise HTTPException(status_code=404, detail="User not found")

#     # --------------------------------------------------
#     # 2️⃣ ROLE CHECK
#     # --------------------------------------------------
#     has_role = db.execute(
#         text("""
#             SELECT 1
#             FROM role_permissions
#             WHERE user_id = :user_id
#               AND submenu_id = 12
#               AND role_id IN (4, 7, 10, 11)
#             LIMIT 1
#         """),
#         {"user_id": user_id}
#     ).fetchone()

#     # --------------------------------------------------
#     # 3️⃣ WHERE CLAUSE (FIXED)
#     # --------------------------------------------------
#     if has_role:
#         where_clause = ""
#         params = {}
#     else:
#         # 👇 include SELF + subordinates
#         where_clause = """
#             WHERE ac.created_by = :user_id
#                OR ac.created_by IN (
#                     SELECT user_id
#                     FROM users
#                     WHERE supervisor_id = :user_id
#                )
#         """
#         params = {"user_id": user_id}

#     # --------------------------------------------------
#     # 4️⃣ DASHBOARD QUERY (FIXED STATUS LOGIC)
#     # --------------------------------------------------
#     cards = db.execute(
#         text(f"""
#             SELECT
#                 COUNT(*) AS total_claims,

#                 COUNT(*) FILTER (
#                     WHERE status ILIKE '%approved%'
#                 ) AS approved,

#                 COUNT(*) FILTER (
#                     WHERE status ILIKE '%pending%'
#                 ) AS pending,

#                 COALESCE(SUM(amount_utilized), 0) AS total_claimed
#             FROM asset_claim ac
#             {where_clause}
#         """),
#         params
#     ).mappings().one()

#     # --------------------------------------------------
#     # 5️⃣ RESPONSE
#     # --------------------------------------------------
#     return {
#         "success": True,
#         "data": {
#             "total_claims": cards["total_claims"],
#             "approved": cards["approved"],
#             "pending": cards["pending"],
#             "total_claimed": float(cards["total_claimed"])
#         }
#     }
@router.get("/asset-claims/cards")
def get_asset_claim_cards(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # --------------------------------------------------
    # 1️⃣ USER CHECK
    # --------------------------------------------------
    user_exists = db.execute(
        text("""
            SELECT 1
            FROM users
            WHERE user_id = :user_id
        """),
        {"user_id": user_id}
    ).fetchone()

    if not user_exists:
        raise HTTPException(status_code=404, detail="User not found")

    # --------------------------------------------------
    # 2️⃣ ADMIN ROLE CHECK (STRICT)
    #    ONLY ADMIN / HR / FINANCE SEE ALL
    # --------------------------------------------------
    is_admin = db.execute(
        text("""
            SELECT 1
            FROM role_permissions
            WHERE user_id = :user_id
              AND submenu_id = 12
              AND role_id IN (10, 11)
            LIMIT 1
        """),
        {"user_id": user_id}
    ).fetchone()

    # --------------------------------------------------
    # 3️⃣ WHERE CLAUSE
    # --------------------------------------------------
    if is_admin:
        where_clause = ""
        params = {}
    else:
        where_clause = """
            WHERE ac.created_by = :user_id
               OR ac.created_by IN (
                    SELECT user_id
                    FROM users
                    WHERE supervisor_id = :user_id
               )
        """
        params = {"user_id": user_id}

    # --------------------------------------------------
    # 4️⃣ DASHBOARD QUERY
    # --------------------------------------------------
    cards = db.execute(
        text(f"""
            SELECT
                COUNT(*) AS total_claims,

                COUNT(*) FILTER (
                    WHERE ac.status ILIKE '%approved%'
                ) AS approved,

                COUNT(*) FILTER (
                    WHERE ac.status ILIKE '%pending%'
                ) AS pending,

                COALESCE(SUM(ac.amount_utilized), 0) AS total_claimed
            FROM asset_claim ac
            {where_clause}
        """),
        params
    ).mappings().one()

    # --------------------------------------------------
    # 5️⃣ RESPONSE
    # --------------------------------------------------
    return {
        "success": True,
        "data": {
            "total_claims": cards["total_claims"],
            "approved": cards["approved"],
            "pending": cards["pending"],
            "total_claimed": float(cards["total_claimed"])
        }
    }


# =====================================================
# Main Fetch Function
# =====================================================
def fetch_ra_entries(db: Session, ra_claim: dict):
    """
    ra_claim expected structure:
    {
        "ra_claim_id": int,
        "claim_module": "Reimbursement" | "Allowance",
        "category": str | None
    }
    """

    ra_id = ra_claim.get("ra_claim_id")
    module = ra_claim.get("claim_module")
    # if module != "Reimbursement":
        
        # print("aman  bau yaha hub yaha",ra_id)
    category = ra_claim.get("category")
    # print("module hai malik",module)

    # print("ra_id hai malik",ra_id)
    # print("category hai malik",category)

    if not ra_id or not module:
        return []

    # ==================================================
    # REIMBURSEMENT (RA)
    # ==================================================
    # print(module,"= module")
    if module == "Reimbursement":
        table_map = {
            "VEHICLE C&M Reimbursement": "vehicle_cm_reimbursement",
            "Mobile Bill Reimbursement": "mobile_bill_reimbursement",
            "LAPTOP Maintenance": "laptop_maintenance_reimbursement",
            "FURNITURE R&M Reimbursement": "furniture_rm_reimbursement",
            "Data Card Charges Reimbursement": "data_card_reimbursement",
            "Out of Pocket Claim": "out_of_pocket_claim",
        }

        table_name = table_map.get(category)
        if not table_name:
            return []

        parents = db.execute(
            text(f"""
                SELECT *
                FROM {table_name}
                WHERE ra_claim_id = :ra_id
                ORDER BY created_at
            """),
            {"ra_id": ra_id}
        ).mappings().all()

        results = []

        for p in parents:
            parent = dict(p)

            # 📎 Parent documents
            parent = make_document_fields_downloadable(
                parent,
                fields=["document_names"]
            )

            # ==================================================
            # 🔥 OUT OF POCKET → FETCH CHILD ENTRIES
            # ==================================================
            if category == "Out of Pocket Claim":
                entries = db.execute(
                    text("""
                        SELECT *
                        FROM out_of_pocket_claim_entry
                        WHERE out_of_pocket_claim_id = :pid
                        ORDER BY created_at
                    """),
                    {
                        "pid": parent["out_of_pocket_claim_id"]
                    }
                ).mappings().all()

                parent["entries"] = [dict(e) for e in entries]

            results.append(parent)

        return results

    # ==================================================
    # ALLOWANCE (Admission Children)
    # ==================================================

    else:
        # print("➡️ Entered ALLOWANCE block")

        parents = db.execute(
            text("""
                SELECT *
                FROM allowance_claim
                WHERE ra_claim_id = :ra_id
                ORDER BY created_at
            """),
            {"ra_id": ra_id}
        ).mappings().all()

        if not parents:
            # print("❌ No allowance_claim found")
            return []

        results = []

        for p in parents:
            parent = dict(p)
            allowance_claim_id = parent.get("allowance_claim_id")

            # print("🧾 Processing allowance_claim_id:", allowance_claim_id)

            # 📎 Parent documents
            parent = make_document_fields_downloadable(
                parent,
                fields=["document_names"]
            )

            # 👶 Fetch child entries
            # 👶 Fetch child entries
            children = db.execute(
                text("""
                    SELECT *
                    FROM allowance_admission_child
                    WHERE allowance_claim_id = :id
                """),
                {"id": allowance_claim_id}
            ).mappings().all()

            # ✅ FIX: serialize children properly
            child_list = []
            for c in children:
                c_dict = dict(c)
                c_dict = make_document_fields_downloadable(
                    c_dict,
                    fields=["document_names"]
                )
                child_list.append(c_dict)

            parent["children"] = child_list


            # parent["children"] = [dict(c) for c in children]

            results.append(parent)

        return results

    return []


# def fetch_ra_entries(db: Session, ra_claim: dict):

#     ra_id = ra_claim.get("ra_claim_id")
#     module = ra_claim.get("claim_module")
#     category = ra_claim.get("category")
#     print("module hai malik",module)

#     print("ra_id hai malik",ra_id)
#     print("category hai malik",category)

#     if not ra_id or not module:
#         return []
#     print("module hai malik",module)

#     # =================================================
#     # REIMBURSEMENT
#     # =================================================
#     if module == "Reimbursement":

#         table_map = {
#             "VEHICLE C&M Reimbursement": "vehicle_cm_reimbursement",
#             "Mobile Bill Reimbursement": "mobile_bill_reimbursement",
#             "LAPTOP Maintenance": "laptop_maintenance_reimbursement",
#             "FURNITURE R&M Reimbursement": "furniture_rm_reimbursement",
#             "Data Card Charges Reimbursement": "data_card_reimbursement",
#             "Out of Pocket Claim": "out_of_pocket_claim",
#         }

#         table_name = table_map.get(category)
#         if not table_name:
#             return []

#         parents = db.execute(
#             text(f"""
#                 SELECT *
#                 FROM {table_name}
#                 WHERE ra_claim_id = :ra_id
#                 ORDER BY created_at
#             """),
#             {"ra_id": ra_id}
#         ).mappings().all()

#         results = []

#         for p in parents:
#             parent = dict(p)

#             parent = make_document_fields_downloadable(
#                 parent,
#                 fields=["document_names"]
#             )

#             # Out of pocket → child entries
#             if category == "Out of Pocket Claim":
#                 children = db.execute(
#                     text("""
#                         SELECT *
#                         FROM out_of_pocket_claim_entry
#                         WHERE out_of_pocket_claim_id = :pid
#                         ORDER BY created_at
#                     """),
#                     {"pid": parent["out_of_pocket_claim_id"]}
#                 ).mappings().all()

#                 parent["children"] = [dict(c) for c in children]
#             else:
#                 parent["children"] = []

#             results.append(parent)

#         return results

#     # =================================================
#     # ALLOWANCE (ra_claim → allowance_claim → children)
#     # =================================================
#     if module == "Allowance":

#         allowances = db.execute(
#             text("""
#                 SELECT *
#                 FROM allowance_claim
#                 WHERE ra_claim_id = :ra_id
#                 ORDER BY created_at
#             """),
#             {"ra_id": ra_id}
#         ).mappings().all()

#         results = []

#         for a in allowances:
#             allowance = dict(a)

#             allowance = make_document_fields_downloadable(
#                 allowance,
#                 fields=["document_names", "attachment_path"]
#             )

#             children = db.execute(
#                 text("""
#                     SELECT *
#                     FROM allowance_admission_child
#                     WHERE allowance_claim_id = :aid
#                     ORDER BY allowance_admission_child_id
#                 """),
#                 {"aid": allowance["allowance_claim_id"]}
#             ).mappings().all()

#             allowance["children"] = [
#                 make_document_fields_downloadable(
#                     dict(c),
#                     fields=["document_names"]
#                 )
#                 for c in children
#             ]

#             results.append(allowance)

#         return results

#     return []

def build_ra_payload(data: dict):
    
    return {
        "ra_claim_id": data.get("ra_claim_id"),
        "claim_module": data.get("claim_module"),  # Reimbursement | Allowance
        "category": data.get("category")
    }

# =================================================
# GET CLAIM BY ID
# =================================================
@router.get("/ra-claims/by-id")
def get_claim_by_id(
    module: str = Query(..., regex="^(RA|ALLOWANCE)$"),
    claim_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # print("========== GET CLAIM BY ID API HIT ==========")
    # print(f"Incoming params -> module: {module}, claim_id: {claim_id}")

    if module == "RA":
        # print("Module is RA → Fetching from ra_claim table")

        main = db.execute(
            text("""
                SELECT *
                FROM ra_claim
                WHERE ra_claim_id = :id
            """),
            {"id": claim_id}
        ).mappings().first()

        claim_module = "Reimbursement"
        document_fields = ["bill_path", "invoice_path", "supporting_documents"]

    else:
        # print("Module is ALLOWANCE → Joining ra_claim & allowance_claim")

        main = db.execute(
            text("""
               SELECT *
                FROM ra_claim
                WHERE ra_claim_id = :id
            """),
            {"id": claim_id}
        ).mappings().first()

        claim_module = "Allowance"
        document_fields = ["bill_path", "invoice_path", "supporting_documents"]

    if not main:
        # print("❌ No claim found for given ID")
        raise HTTPException(404, "Claim not found")

    # print("✅ Main claim fetched successfully")
    # print("Main claim raw data:", dict(main))

    main = make_document_fields_downloadable(dict(main), document_fields)
    # print("📎 Document fields processed for download")

    payload_data = {
        **main,
        "claim_module": claim_module
    }

    # print("📦 Payload before build_ra_payload:", payload_data)

    payload = build_ra_payload(payload_data)
    # print("🛠️ Payload after build_ra_payload:", payload)

    # print("🔍 Fetching RA entries using payload")
    entries = fetch_ra_entries(db, payload)

    # print(f"📄 Entries fetched count: {len(entries) if entries else 0}")
    # print("========== API END ==========")

    return {
        "success": True,
        "module": module,
        "claim": main,
        "entries": entries
    }

@router.get("/ra-claims/user-id")
def get_claims_by_user_id(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    ra_claims = db.execute(
     text("""
    SELECT *,
        CASE
            WHEN claim_module = 'Allowance' THEN 'ALLOWANCE'
            ELSE 'RA'
        END AS module
    FROM ra_claim
    WHERE created_by = :uid
"""),  {"uid": user_id}
    ).mappings().all()

  
    all_claims = ra_claims 

    if not all_claims:
        raise HTTPException(404, "No claims found")

    data = []
    for c in all_claims:
        record = dict(c)

        payload = build_ra_payload({
            **record,
           "claim_module":c.claim_module
        })
        # print("payload",payload)
        record["entries"] = fetch_ra_entries(db, payload)
        data.append(record)

    return {
        "success": True,
        "user_id": user_id,
        "data": data
    }
@router.get("/ra-claims/all")
def get_all_claims(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):  
    # print("amsn jii")
    exists = db.execute(
        text("SELECT 1 FROM users WHERE user_id = :id"),
        {"id": user_id}
    ).fetchone()

    if not exists:
        raise HTTPException(404, "User not found")

    privileged = db.execute(
        text("""
            SELECT 1
            FROM role_permissions
            WHERE user_id = :id
              AND submenu_id = 12
              AND role_id IN (4,7,10,11)
            LIMIT 1
        """),
        {"id": user_id}
    ).fetchone()

    if privileged:
        ra_claims = db.execute(
            text("SELECT *, CASE            WHEN claim_module = 'Allowance' THEN 'ALLOWANCE'            ELSE 'RA'        END AS module  FROM ra_claim")
        ).mappings().all()

        # allowance_claims = db.execute(
        #     text("SELECT *, 'ALLOWANCE' AS module FROM allowance_claim")
        # ).mappings().all()
    else:
        ra_claims = db.execute(
            text("""
                SELECT rc.*, CASE
            WHEN claim_module = 'Allowance' THEN 'ALLOWANCE'
            ELSE 'RA'
        END AS module
                FROM ra_claim rc
                JOIN users u ON u.user_id = rc.created_by
                WHERE u.supervisor_id = :id
            """),
            {"id": user_id}
        ).mappings().all()

        # allowance_claims = db.execute(
        #     text("""
        #         SELECT ac.*, 'ALLOWANCE' AS module
        #         FROM allowance_claim ac
        #         JOIN users u ON u.user_id = ac.created_by
        #         WHERE u.supervisor_id = :id
        #     """),
        #     {"id": user_id}
        # ).mappings().all()

    # all_claims = ra_claims + allowance_claims
    all_claims = ra_claims 

    def role_users(role_id):
        return db.execute(
            text("""
                SELECT DISTINCT user_id
                FROM role_permissions
                WHERE submenu_id = 12
                  AND role_id = :rid
            """),
            {"rid": role_id}
        ).scalars().all()

    hr_ids = role_users(7)
    finance_ids = role_users(11)
    md_ids = role_users(10)

    data = []
    # print("users are here bro")
    for c in all_claims:
        record = dict(c)
        # print("heelo bhai ji ")
        payload = build_ra_payload({
            **record,
                     "claim_module":c.claim_module

        })
        # print("payload",payload)
        record["entries"] = fetch_ra_entries(db, payload)

        # record["entries"] = fetch_ra_entries(db, payload)

        sup = db.execute(
            text("SELECT supervisor_id FROM users WHERE user_id = :id"),
            {"id": record["created_by"]}
        ).fetchone()

        record["supervisor_ids"] = (
            [sup.supervisor_id] if sup and sup.supervisor_id else []
        )

        record["hr_ids"] = hr_ids
        record["finance_ids"] = finance_ids
        record["md_ids"] = md_ids

        data.append(record)

    return {
        "success": True,
        "data": data
    }



@router.get("/ra-claims/cards")
def get_ra_claim_cards(
    user_id: int = Query(...),
    db: Session = Depends(get_db)
):
    # -------------------------------------------------
    # 1️⃣ USER VALIDATION
    # -------------------------------------------------
    exists = db.execute(
        sql_text("SELECT 1 FROM users WHERE user_id = :id"),
        {"id": user_id}
    ).fetchone()

    if not exists:
        raise HTTPException(status_code=404, detail="User not found")

    # -------------------------------------------------
    # 2️⃣ TOTAL CLAIM COUNT (RA + ALLOWANCE)
    # -------------------------------------------------
    total_claims = db.execute(
        sql_text("""
            SELECT
                (
                    SELECT COUNT(*)
                    FROM ra_claim
                    WHERE created_by = :id
                )
                +
                (
                    SELECT COUNT(*)
                    FROM allowance_claim
                    WHERE created_by = :id
                ) AS total_claims
        """),
        {"id": user_id}
    ).scalar()

    # -------------------------------------------------
    # 3️⃣ APPROVED & PENDING (RA + ALLOWANCE STATUS)
    # -------------------------------------------------
    status_counts = db.execute(
        sql_text("""
            SELECT
                COUNT(*) FILTER (
                    WHERE status ILIKE '%approved%'
                ) AS approved,

                COUNT(*) FILTER (
                    WHERE status ILIKE '%pending%'
                ) AS pending
            FROM (
                SELECT status
                FROM ra_claim
                WHERE created_by = :id

                UNION ALL

                SELECT status
                FROM allowance_claim
                WHERE created_by = :id
            ) t
        """),
        {"id": user_id}
    ).mappings().one()

    # -------------------------------------------------
    # 4️⃣ TOTAL CLAIMED AMOUNT (ALL MODULES)
    # -------------------------------------------------
    total_claimed = db.execute(
        sql_text("""
            SELECT COALESCE(SUM(amount), 0)
            FROM (
                SELECT total_claimed_amount AS amount
                FROM mobile_bill_reimbursement
                WHERE created_by = :id

                UNION ALL
                SELECT amount_claimed
                FROM laptop_maintenance_reimbursement
                WHERE created_by = :id

                UNION ALL
                SELECT bill_amount
                FROM data_card_reimbursement
                WHERE created_by = :id

                UNION ALL
                SELECT amount_claimed
                FROM furniture_rm_reimbursement
                WHERE created_by = :id

                UNION ALL
                SELECT fuel_claim_amount + maintenance_claim_amount
                FROM vehicle_cm_reimbursement
                WHERE created_by = :id

                UNION ALL
                SELECT total_amount
                FROM out_of_pocket_claim
                WHERE created_by = :id

                UNION ALL
                SELECT grand_total
                FROM allowance_claim
                WHERE created_by = :id
            ) t
        """),
        {"id": user_id}
    ).scalar()

    # -------------------------------------------------
    # 5️⃣ RESPONSE
    # -------------------------------------------------
    return {
        "success": True,
        "data": {
            "total_claims": total_claims,
            "approved": status_counts["approved"],
            "pending": status_counts["pending"],
            "total_claimed": float(total_claimed)
        }
    }


@router.get("/encashment-cards")
def get_el_balance(
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    # -------------------------------------------------
    # 1. Fetch EL leave type IDs
    # -------------------------------------------------
    leave_types = {
        r.code.lower(): r.type_id
        for r in db.execute(text("SELECT type_id, code FROM leave_types"))
    }

    if "el_e" not in leave_types or "el_ne" not in leave_types:
        raise HTTPException(
            status_code=500,
            detail="EL_E / EL_NE leave types not configured"
        )

    EL_E = leave_types["el_e"]
    EL_NE = leave_types["el_ne"]

    # -------------------------------------------------
    # 2. Allocated EL (Decimal)
    # -------------------------------------------------
    alloc = db.execute(text("""
        SELECT
            COALESCE(SUM(CASE WHEN type_id = :enc THEN allocated ELSE 0 END), 0) AS enc,
            COALESCE(SUM(CASE WHEN type_id = :non THEN allocated ELSE 0 END), 0) AS non
        FROM leave_balances
        WHERE user_id = :uid
    """), {
        "uid": user_id,
        "enc": EL_E,
        "non": EL_NE
    }).mappings().first()

    alloc_enc = Decimal(alloc["enc"] or 0)
    alloc_non = Decimal(alloc["non"] or 0)

    # -------------------------------------------------
    # 3. Used EL (Decimal)
    # -------------------------------------------------
    used = Decimal(db.execute(text("""
        SELECT COALESCE(SUM(number_of_days), 0)
        FROM hr_leave_application
        WHERE user_id = :uid
          AND leave_type = 'EL'
          AND LOWER(status) IN (
              'approved',
              'reversal approved',
              'withdraw rejected'
          )
    """), {"uid": user_id}).scalar() or 0)

    # -------------------------------------------------
    # 4. Encashed EL (Decimal)
    # -------------------------------------------------
    encashed = Decimal(db.execute(text("""
        SELECT COALESCE(SUM(le.encash_el), 0)
        FROM leave_encashment le
        JOIN encashment_main em
          ON em.encashment_main_id = le.encashment_main_id
        WHERE em.created_by = :uid
          AND LOWER(le.status) NOT IN ('supervisor rejected','rejected', 'cancelled')
    """), {"uid": user_id}).scalar() or 0)

    # -------------------------------------------------
    # 4.1 Total Amount Claimed (Decimal)
    # -------------------------------------------------
    total_amount_claimed = Decimal(db.execute(text("""
        SELECT COALESCE(SUM(le.amount_claimed), 0)
        FROM leave_encashment le
        JOIN encashment_main em
        ON em.encashment_main_id = le.encashment_main_id
        WHERE em.created_by = :uid
        AND LOWER(le.status) NOT IN ('supervisor rejected','rejected', 'cancelled')
    """), {"uid": user_id}).scalar() or 0)

    # -------------------------------------------------
    # 5. Final EL Calculation (Decimal-safe)
    # -------------------------------------------------
    total_alloc = alloc_enc + alloc_non
    total_deduct = used + encashed

    remaining = total_alloc - total_deduct
    if remaining < 0:
        remaining = Decimal("0")

    # Proportional split
    if total_alloc > 0:
        enc_ratio = alloc_enc / total_alloc
    else:
        enc_ratio = Decimal("0")

    el_enc = (remaining * enc_ratio).quantize(Decimal("1"))
    el_non = remaining - el_enc

    # Auto-adjust negatives
    if el_enc < 0:
        el_non += el_enc
        el_enc = Decimal("0")

    if el_non < 0:
        el_enc += el_non
        el_non = Decimal("0")

    # -------------------------------------------------
    # 6. Response
    # -------------------------------------------------
    return {
        "user_id": user_id,
        "el_encashable": int(el_enc),
        "el_non_encashable": int(el_non),
        "total_el": int(el_enc + el_non),
         "total_amount_claimed": float(total_amount_claimed)

    }