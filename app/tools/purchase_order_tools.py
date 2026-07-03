from app.database import get_connection


def get_purchase_orders_for_part(part_number: str) -> list[dict]:
    """
    Return purchase orders related to a part.

    This tool simulates a procurement / ERP system.
    """
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            po.po_number,
            po.expected_arrival_date,
            po.received,
            po.status,
            part.part_number,
            s.supplier_code,
            s.name AS supplier_name,
            s.reliability_score
        FROM purchase_orders po
        JOIN parts part ON part.id = po.part_id
        JOIN suppliers s ON s.id = po.supplier_id
        WHERE part.part_number = ?
        ORDER BY date(po.expected_arrival_date)
        """,
        (part_number,),
    ).fetchall()
    conn.close()

    return [dict(row) for row in rows]