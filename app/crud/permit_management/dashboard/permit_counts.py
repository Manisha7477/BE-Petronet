from sqlalchemy.orm import Session
from sqlalchemy.sql import text


def get_permit_dashboard_counts(db: Session):
    query = text("""
        SELECT
            /* TOTAL PERMITS */
            (
                (SELECT COUNT(*) FROM work_at_height_permit)
              + (SELECT COUNT(*) FROM composite_work_permit)
            ) AS total_permits,

            /* ONGOING PERMITS (COMBINED) */
            (
                (SELECT COUNT(*)
                 FROM work_at_height_permit
                 WHERE status IS NULL OR LOWER(status) != 'closed'
                )
              + (SELECT COUNT(*)
                 FROM composite_work_permit
                 WHERE status IS NULL OR LOWER(status) != 'closed'
                )
            ) AS ongoing_permits,

            /* COMPLETED PERMITS (COMBINED) */
            (
                (SELECT COUNT(*)
                 FROM work_at_height_permit
                 WHERE LOWER(COALESCE(status, '')) IN ('completed', 'closed')
                )
              + (SELECT COUNT(*)
                 FROM composite_work_permit
                 WHERE LOWER(COALESCE(status, '')) IN ('completed', 'closed')
                )
            ) AS completed_permits,

            /* COMPOSITE WORK (ONGOING) */
            (
                SELECT COUNT(*)
                FROM composite_work_permit
                WHERE status IS NULL OR LOWER(status) != 'closed'
            ) AS composite_work,

            /* HEIGHT WORK (ONGOING) */
            (
                SELECT COUNT(*)
                FROM work_at_height_permit
                WHERE status IS NULL OR LOWER(status) != 'closed'
            ) AS height_work,

            /* ELECTRICAL ISOLATION (TOTAL) */
            (
                (SELECT COUNT(*) FROM work_at_height_electrical_isolation_permit)
              + (SELECT COUNT(*) FROM composite_electrical_isolation_permit)
            ) AS electrical_isolation
    """)

    return db.execute(query).mappings().first()
