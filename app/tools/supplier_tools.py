from app.database import get_connection


def get_supplier_updates(supplier_code: str | None = None) -> list[dict]:
    """
    Return supplier updates.

    If supplier_code is provided, return updates only for that supplier.
    Otherwise, return all updates.
    """
    conn = get_connection()

    if supplier_code:
        rows = conn.execute(
            """
            SELECT
                s.supplier_code,
                s.name AS supplier_name,
                s.reliability_score,
                su.update_date,
                su.message,
                su.severity
            FROM supplier_updates su
            JOIN suppliers s ON s.id = su.supplier_id
            WHERE s.supplier_code = ?
            ORDER BY date(su.update_date) DESC
            """,
            (supplier_code,),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT
                s.supplier_code,
                s.name AS supplier_name,
                s.reliability_score,
                su.update_date,
                su.message,
                su.severity
            FROM supplier_updates su
            JOIN suppliers s ON s.id = su.supplier_id
            ORDER BY date(su.update_date) DESC
            """
        ).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def get_supplier_profile(supplier_code: str) -> dict | None:
    """
    Return supplier profile.
    """
    conn = get_connection()
    row = conn.execute(
        """
        SELECT
            supplier_code,
            name,
            contact_email,
            reliability_score
        FROM suppliers
        WHERE supplier_code = ?
        """,
        (supplier_code,),
    ).fetchone()
    conn.close()

    if row is None:
        return None

    return dict(row)