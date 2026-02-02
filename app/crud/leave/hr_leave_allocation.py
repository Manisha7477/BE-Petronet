# ==================================================
# Monthly Leave Allocation Cron
# FULL LOG FILE VERSION
# ==================================================

from datetime import date
import os
from sqlalchemy import text
import logging
from logging.handlers import RotatingFileHandler
import traceback

# ==================================================
# LOGGING CONFIGURATION
# ==================================================

# ==================================================
# LOGGING CONFIGURATION (FIXED)
# ==================================================

LOG_FILE = "files/leave_allocation_cron.log"

# ✅ CREATE DIRECTORY, NOT FILE
log_dir = os.path.dirname(LOG_FILE)
if log_dir:
    os.makedirs(log_dir, exist_ok=True)

handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=10 * 1024 * 1024,   # 10 MB
    backupCount=5
)

logging.basicConfig(
    level=logging.INFO,
    handlers=[handler],
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# logger = logging.getLogger("leave_cron")

# ==================================================
# HARD-CODED ROUNDED TABLES
# ==================================================

CL_BY_MONTH = {
    1: 10, 2: 9, 3: 8, 4: 8, 5: 7, 6: 6,
    7: 5, 8: 4, 9: 3, 10: 3, 11: 2, 12: 1
}

HPL_BY_MONTH = {
    1: 20, 2: 18, 3: 17, 4: 15, 5: 13, 6: 12,
    7: 10, 8: 8, 9: 7, 10: 5, 11: 3, 12: 2
}

EL_BY_Q_MONTH = {
    1: {"enc": 6, "non": 2},
    2: {"enc": 4, "non": 1},
    3: {"enc": 2, "non": 1},
}

MAX_EL = 300

# ==================================================
# DATE HELPERS
# ==================================================

def current_quarter(today: date) -> int:
    return (today.month - 1) // 3 + 1

from datetime import date

def resolve_probation_period(user, today: date):
    """
    Returns (probation_from, probation_to)
    Fallback:
    - probation_from → today
    - probation_to   → 31st Dec of current year
    """
    start = user.get("probation_from") or today
    end = user.get("probation_to") or date(today.year, 12, 31)

    if start > end:
        # Safety correction
        start = today
        end = date(today.year, 12, 31)

    return start, end

def quarter_month_index(today: date) -> int:
    return ((today.month - 1) % 3) + 1
def effective_start_month(user, current_year):
    doj = user.get("date_of_joining")
    perm = user.get("permanent_from")

    if not doj and not perm:
        # logger.warning(
        #     "User %s skipped: missing DOJ and permanent_from",
        #     user["user_id"]
        # )
        return None, None

    start = max(filter(None, [doj, perm]))

    # logger.info(
    #     "User %s eligibility start date=%s (DOJ=%s, Permanent=%s)",
    #     user["user_id"], start, doj, perm
    # )

    return start.year, start.month

# ==================================================
# DB HELPERS
# ==================================================



def _insert_rh_balance(db, user_id, type_id, qty):
    # logger.info(
    #     "RH allocation | user=%s qty=%s (fixed annual entitlement)",
    #     user_id, qty
    # )

    db.execute(text("""
        INSERT INTO leave_balances
            (user_id, type_id, allocated, used, balance, is_usable, created_date)
        VALUES
            (:uid, :tid, :qty, 0, :qty, FALSE, NOW())
    """), {
        "uid": user_id,
        "tid": type_id,
        "qty": qty
    })


# EMAIL (LOG ONLY)
# ==================================================

def send_leave_email(db, user_id, period, payload):
    print("sending email")
    # logger.info(
    #     "Email notification queued | user=%s period=%s payload=%s",
    #     user_id, period, payload
    # )
import math
from datetime import date
from sqlalchemy import text

MAX_EL = 300
STATUS_PENDING = "Approval Pending"
SYSTEM_USER_ID = 0
def calculate_el_for_quarter(q_month_idx):
    # eligible months mapping
    eligible_months = {1: 3, 2: 2, 3: 1}[q_month_idx]

    enc_exact = 6 * eligible_months / 3
    non_exact = 2 * eligible_months / 3

    enc = int(enc_exact)
    non = math.ceil(non_exact) if non_exact > 0 else 0

    # print(
    #     f"[EL FORMULA] q_month={q_month_idx} "
    #     f"enc={enc} non={non} total={enc+non}"
    # )

    return enc, non, enc + non
from sqlalchemy import text


import math
from datetime import date
from sqlalchemy import text

MAX_EL = 300
STATUS_PENDING = "Approval Pending"
SYSTEM_USER_ID = 0

def _insert_balance(db, user_id, type_id, qty, force=False):
    """Insert leave balance - always if force=True, only if qty > 0 otherwise"""
    if qty <= 0 and not force:
        # print(f"[INSERT] skipped user={user_id} type={type_id} qty={qty} (<=0)")
        return

    try:
        db.execute(text("""
            INSERT INTO leave_balances
                (user_id, type_id, allocated, used, balance, is_usable, created_date)
            VALUES
                (:uid, :tid, :qty, 0, :qty, TRUE, NOW())
        """), {
            "uid": user_id,
            "tid": type_id,
            "qty": qty
        })

        # print(f"[INSERT] leave inserted user={user_id} type={type_id} qty={qty}")

    except Exception:
        # print(f"[INSERT] failed user={user_id} type={type_id}")
        import traceback
        # print(traceback.format_exc())
        raise


def deduct_el_fifo(db, user_id, qty, EL_E, EL_NE):
    """Deduct EL from existing balance using FIFO"""
    rows = db.execute(text("""
        SELECT balance_id, balance
        FROM leave_balances
        WHERE user_id = :uid
          AND type_id IN (:enc, :non)
          AND balance > 0
        ORDER BY created_date
    """), {
        "uid": user_id,
        "enc": EL_E,
        "non": EL_NE
    }).fetchall()

    remaining = qty

    for r in rows:
        if remaining <= 0:
            break

        balance = r[1]
        balance_id = r[0]
        consume = min(balance, remaining)

        db.execute(text("""
            UPDATE leave_balances
            SET used = used + :q,
                balance = balance - :q
            WHERE balance_id = :bid
        """), {"q": consume, "bid": balance_id})

        remaining -= consume

    # print(f"[FIFO DEDUCTION DONE] deducted = {qty}")

from sqlalchemy import text

def get_user_by_id(db, user_id):
    # 🛡️ Defensive: unwrap RowMapping or dict if accidentally passed
    if isinstance(user_id, dict):
        user_id = user_id.get("user_id")

    if hasattr(user_id, "_mapping"):  # RowMapping
        user_id = user_id["user_id"]

    user_id = int(user_id)

    return db.execute(
        text("""
            SELECT
                u.user_id,
                CONCAT(u.first_name, ' ', u.last_name) AS employee_name,
                u.employee_code,
                u.designation,
                u.station
            FROM users u
            WHERE u.user_id = :uid
        """),
        {"uid": user_id}
    ).mappings().first()

from datetime import datetime
from sqlalchemy import text
from sqlalchemy.orm import Session

def generate_encashment_ref(db: Session) -> str:
    year = datetime.now().year
    prefix = f"ENC/{year}/"

    query = text("""
        SELECT encashment_ref_id
        FROM encashment_main
        WHERE encashment_ref_id LIKE :prefix
        ORDER BY encashment_main_id DESC
        LIMIT 1
    """)

    last = db.execute(query, {"prefix": f"{prefix}%"}).scalar()

    next_no = 1
    if last:
        try:
            next_no = int(last.split("/")[-1]) + 1
        except ValueError:
            next_no = 1

    return f"{prefix}{str(next_no).zfill(6)}"
def create_encashment_main(db, user_id):
    user = get_user_by_id(db, user_id)

    enc_ref = generate_encashment_ref(db)

    res = db.execute(
        text("""
            INSERT INTO encashment_main (
                encashment_ref_id,
                employee_name,
                employee_code,
                designation,
                station,
                claim_module,
                status,
                created_by
            )
            VALUES (
                :ref,
                :name,
                :code,
                :desg,
                :station,
                'Leave Encashment',
                :status,
                :by
            )
            RETURNING encashment_main_id
        """),
        {
            "ref": enc_ref,
            "name": user["employee_name"],
            "code": user["employee_code"],
            "desg": user["designation"],
            "station": user["station"],
            "status": STATUS_PENDING,
            "by": user["user_id"]
        }
    )

    mid = res.scalar()
    return mid

def create_leave_encashment(db, mid, user_id, encash_qty, balance):
    user = get_user_by_id(db, user_id)

    db.execute(
        text("""
            INSERT INTO leave_encashment (
                encashment_main_id,
                employee_name,
                employee_code,
                designation,
                station,
                encashment_date,
                leave_type,
                el_encashable,
                encash_el,
                balance_as_on_date,
                status,
                created_by
            )
            VALUES (
                :mid,
                :name,
                :code,
                :desg,
                :station,
                :dt,
                'EL',
                :bal,
                :encash,
                :remain,
                :status,
                :by
            )
        """),
        {
            "mid": mid,
            "name": user["employee_name"],
            "code": user["employee_code"],
            "desg": user["designation"],
            "station": user["station"],
            "dt": date.today(),
            "bal": balance,
            "encash": encash_qty,
            "remain": balance ,
            "status": STATUS_PENDING,
            "by": user["user_id"]
        }
    )

EL_HARDCODED_TABLE = {
    292: {"enc": 6, "non": 2, "encash": 0},
    293: {"enc": 5, "non": 2, "encash": 1},
    294: {"enc": 5, "non": 1, "encash": 2},
    295: {"enc": 4, "non": 1, "encash": 3},
    296: {"enc": 3, "non": 1, "encash": 4},
    297: {"enc": 2, "non": 1, "encash": 5},
    298: {"enc": 2, "non": 0, "encash": 6},
    299: {"enc": 1, "non": 0, "encash": 7},
    300: {"enc": 0, "non": 0, "encash": 8},
}
def process_el_allocation(db, user, current, EL_E, EL_NE):
    """
    HARDCODED TABLE LOGIC WITH ENCASHMENT RULE:
    - Allocation rows ALWAYS created (even 0)
    - Encashment tables created ONLY if opening EL > 292
    """

    opening = min(current, 300)

    if opening < 292:
        # Normal EL users → NO auto encashment
        return


    row = EL_HARDCODED_TABLE[opening]

    enc_to_allocate = row["enc"]
    non_to_allocate = row["non"]
    auto_encash = row["encash"]

    # ✅ ALWAYS insert allocation rows
    _insert_balance(db, user["user_id"], EL_E, enc_to_allocate, force=True)
    _insert_balance(db, user["user_id"], EL_NE, non_to_allocate, force=True)

    # 🔑 ENCASHMENT RULE (THIS IS THE KEY)
    if opening > 292:
        mid = create_encashment_main(db, user["user_id"])
        create_leave_encashment(
            db=db,
            mid=mid,
            user_id=user["user_id"],
            encash_qty=auto_encash,
            balance=current
        )

    # 🔒 Safety guarantee
    final_balance = opening + enc_to_allocate + non_to_allocate
    assert final_balance == 300, f"EL mismatch: {final_balance}"
# MAIN CRON
# ==================================================

from sqlalchemy import text

def _current_el_balance(db, user_id, EL_E, EL_NE):
    """
    OPENING EL BALANCE (Authoritative)

    EL Balance =
        Allocated (EL_E + EL_NE)
      - Used (approved EL leaves)
      - Encashed (leave_encashment)

    Encashment is counted if:
    - leave_encashment.created_by = user_id
       OR
    - encashment_main.created_by = user_id
    """

    # 1️⃣ TOTAL ALLOCATED EL
    alloc = db.execute(text("""
        SELECT COALESCE(SUM(allocated), 0)
        FROM leave_balances
        WHERE user_id = :uid
          AND type_id IN (:enc, :non)
    """), {
        "uid": user_id,
        "enc": EL_E,
        "non": EL_NE
    }).scalar() or 0

    # 2️⃣ TOTAL USED EL (approved leave)
    used = db.execute(text("""
        SELECT COALESCE(SUM(number_of_days), 0)
        FROM hr_leave_application
        WHERE user_id = :uid
          AND leave_type = 'EL'
          AND LOWER(status) IN (
              'approved',
              'reversal approved',
              'withdraw rejected'
          )
    """), {
        "uid": user_id
    }).scalar() or 0

    # 3️⃣ TOTAL ENCASHED EL
    encashed = db.execute(text("""
        SELECT COALESCE(SUM(le.encash_el), 0)
        FROM leave_encashment le
        LEFT JOIN encashment_main em
               ON em.encashment_main_id = le.encashment_main_id
        WHERE LOWER(le.status) NOT IN ('rejected', 'cancelled')
          AND (
                le.created_by = :uid
             OR em.created_by = :uid
          )
    """), {
        "uid": user_id
    }).scalar() or 0

    # 4️⃣ FINAL OPENING BALANCE
    balance = int(alloc - used - encashed)

    # print(f"[EL OPENING BALANCE]")
    # print(f"  User        : {user_id}")
    # print(f"  Allocated   : {alloc}")
    # print(f"  Used        : {used}")
    # print(f"  Encashed    : {encashed}")
    # print(f"  Opening EL  : {balance}")

    return max(balance, 0)

def run_monthly_leave_cron(db):
    # print("hiii bro i wam here in th ecron ")

    # logger.info("========== LEAVE CRON START ==========")

    today = date.today()
    year = today.year
    quarter = current_quarter(today)
    q_month_idx = quarter_month_index(today)

    # logger.info(
    #     "Cron context | date=%s year=%s quarter=%s",
    #     today, year, quarter
    # )

    # --------------------------------------------------
    # Fetch eligible users
    # --------------------------------------------------
    users = db.execute(text("""
        SELECT user_id,
               employment_type,
               date_of_joining,
               probation_from,
               probation_to,
               permanent_from
        FROM users
        WHERE employment_type IN ('Permanent', 'Probation')
          AND is_deleted = FALSE
    """)).mappings().all()

    # logger.info("Eligible users fetched=%s", len(users))

    # --------------------------------------------------
    # Load leave type IDs
    # --------------------------------------------------
    leave_types = {
        r.code: r.type_id
        for r in db.execute(text("SELECT type_id, code FROM leave_types"))
    }

    CL = leave_types["CL"]
    HPL = leave_types["HPL"]
    EL_E = leave_types["EL_E"]
    EL_NE = leave_types["EL_NE"]
    RH = leave_types["RH"]

    # ==================================================
    # ANNUAL CL / HPL / RH ALLOCATION
    # ==================================================
    for u in users:
        # logger.info(
        #     "Processing user | id=%s type=%s",
        #     u["user_id"], u["employment_type"]
        # )

        # ---- Skip if already allocated this year ----
        exists = db.execute(text("""
            SELECT 1
            FROM leave_balances
            WHERE user_id = :uid
              AND type_id IN (:cl, :hpl)
              AND DATE_PART('year', created_date) = :yr
        """), {
            "uid": u["user_id"],
            "cl": CL,
            "hpl": HPL,
            "yr": year
        }).first()

        if exists:
            # logger.info(
            #     "Annual CL/HPL skipped | user=%s already allocated for year=%s",
            #     u["user_id"], year
            # )
            continue

        # --------------------------------------------------
        # PERMANENT EMPLOYEES
        # --------------------------------------------------
        if u["employment_type"] == "Permanent":
            start_year, start_month = effective_start_month(u, year)

            if not start_year:
                continue

            # Eligible before this year → FULL allocation
            if start_year < year:
                cl_qty = CL_BY_MONTH[1]
                hpl_qty = HPL_BY_MONTH[1]

                # logger.info(
                #     "Full annual allocation | user=%s (eligible since %s)",
                #     u["user_id"], start_year
                # )

            # Eligible this year → PRORATED
            elif start_year == year:
                cl_qty = CL_BY_MONTH[start_month]
                hpl_qty = HPL_BY_MONTH[start_month]

                # logger.info(
                #     "Prorated annual allocation | user=%s CL=%s HPL=%s "
                #     "(eligible from %s-%s)",
                #     u["user_id"], cl_qty, hpl_qty,
                #     start_year, start_month
                # )

            # Eligibility starts in future
            else:
                # logger.info(
                #     "Annual allocation skipped | user=%s eligibility starts in %s",
                #     u["user_id"], start_year
                # )
                continue

            _insert_balance(db, u["user_id"], CL, cl_qty)
            _insert_balance(db, u["user_id"], HPL, hpl_qty)

            send_leave_email(db, u["user_id"], str(year), {
                "CL": cl_qty,
                "HPL": hpl_qty,
                "RH": 2
            })

        # --------------------------------------------------
        # PROBATION EMPLOYEES (CL ONLY)
        # --------------------------------------------------
        elif u["employment_type"] == "Probation":
            if not u["probation_to"]:
                # logger.warning(
                #     "Probation user skipped | user=%s probation_to missing",
                #     u["user_id"]
                # )
                continue

            probation_year = u["probation_to"].year
            probation_month = u["probation_to"].month

            if probation_year < year:
                cl_qty = CL_BY_MONTH[1]
                # logger.info(
                #     "Probation CL full allocation | user=%s (probation ended in %s)",
                #     u["user_id"], probation_year
                # )
            elif probation_year == year:
                cl_qty = CL_BY_MONTH[probation_month]
                # logger.info(
                #     "Probation CL prorated | user=%s CL=%s (probation ends %s-%s)",
                #     u["user_id"], cl_qty, probation_year, probation_month
                # )
            else:
                # logger.info(
                #     "Probation CL skipped | user=%s probation ends in future (%s)",
                #     u["user_id"], probation_year
                # )
                continue

            _insert_balance(db, u["user_id"], CL, cl_qty)

        # --------------------------------------------------
        # RH (FIXED ANNUAL)
        # --------------------------------------------------
        rh_exists = db.execute(text("""
            SELECT 1
            FROM leave_balances
            WHERE user_id = :uid
              AND type_id = :rh
              AND DATE_PART('year', created_date) = :yr
        """), {
            "uid": u["user_id"],
            "rh": RH,
            "yr": year
        }).first()

        if not rh_exists:
            _insert_rh_balance(db, u["user_id"], RH, 2)


    # ==================================================
    # QUARTERLY EL (PERMANENT ONLY — CORRECT LOGIC)
    # ==================================================
    # ==================================================
    # QUARTERLY EL SYSTEM (CORRECT FLOW)
    # ==================================================
    for u in users:

        if u["employment_type"] != "Permanent":
            continue

        # already allocated this quarter?
        exists = db.execute(text("""
            SELECT 1
            FROM leave_balances
            WHERE user_id = :uid
            AND type_id IN (:enc, :non)
            AND DATE_PART('year', created_date) = :yr
            AND DATE_PART('quarter', created_date) = :qr
        """), {
            "uid": u["user_id"],
            "enc": EL_E,
            "non": EL_NE,
            "yr": year,
            "qr": quarter
        }).first()

        if exists:
            continue

        doj = u.get("date_of_joining")
        perm = u.get("permanent_from")
        if not doj and not perm:
            continue

        elig = max(filter(None, [doj, perm]))
        elig_q = ((elig.month - 1) // 3) + 1

        if elig.year > year or (elig.year == year and elig_q > quarter):
            continue

        # slab decision
        if elig.year < year or elig_q < quarter:
            q_month_idx = 1
        else:
            q_month_idx = ((elig.month - 1) % 3) + 1

        # 🔢 NEW EL (formula based)
        enc, non, total_new = calculate_el_for_quarter(q_month_idx)

        # 📊 CURRENT EL
        current = _current_el_balance(db, u["user_id"], EL_E, EL_NE)

        # print("\n==============================")
        # print("👤 USER:", u["user_id"])
        # print("📊 Current EL:", current)
        # print("➕ New EL:", total_new)

       # 🧮 TOTAL EL AFTER CREDIT
        total_after_credit = current + total_new
        # print("📈 Total EL (after credit):", total_after_credit)
        # print("calling auto encash")
        
        # ✅ FIXED: Pass the ACTUAL current balance (not total after credit)
        # auto_encash_el will add the new allocation internally
        process_el_allocation(
            db=db,
            user=u,
            current=current,
            EL_E=EL_E,
            EL_NE=EL_NE
        )

        # print("amana bhai yoyoy ")
        
        # print("amana bhai yoyoy ")

        # # ✅ NOW INSERT NEW EL
        # _insert_balance(db, u["user_id"], EL_E, enc)
        # _insert_balance(db, u["user_id"], EL_NE, non)



    # logger.info("Marking previous-year CL as unusable")

    db.execute(text("""
        UPDATE leave_balances
        SET is_usable = FALSE
        WHERE type_id = :cl
          AND DATE_PART('year', created_date) < :yr
    """), {"cl": CL, "yr": year})

    db.commit()

    # logger.info("========== LEAVE CRON END ==========")


