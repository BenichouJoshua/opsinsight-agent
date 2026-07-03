from app.database import get_connection


def get_inventory_status(part_number: str) -> dict | None:
    """
    Return inventory status for a part.

    This tool simulates an inventory/warehouse system.
    """
    conn = get_connection()
    row = conn.execute(
        """
        SELECT
            part.part_number,
            part.description,
            part.is_critical,
            part.approved_alternative_part_number,
            inv.quantity,
            inv.location
        FROM parts part
        LEFT JOIN inventory inv ON inv.part_id = part.id
        WHERE part.part_number = ?
        """,
        (part_number,),
    ).fetchone()
    conn.close()

    if row is None:
        return None

    return dict(row)