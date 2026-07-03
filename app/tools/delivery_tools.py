from app.database import get_connection


def get_upcoming_deliveries(today: str, days: int = 14) -> list[dict]:
    """
    Return deliveries planned between today and today + days.

    This tool simulates a delivery planning system.
    """
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            d.delivery_code,
            d.delivery_date,
            d.status,
            p.project_code,
            p.name AS project_name,
            p.owner AS project_owner,
            p.priority AS project_priority
        FROM deliveries d
        JOIN projects p ON p.id = d.project_id
        WHERE date(d.delivery_date) BETWEEN date(?) AND date(?, '+' || ? || ' days')
        ORDER BY date(d.delivery_date)
        """,
        (today, today, days),
    ).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_delivery_details(delivery_code: str) -> dict | None:
    """
    Return full details for one delivery, including required parts.
    """
    conn = get_connection()

    delivery = conn.execute(
        """
        SELECT
            d.id,
            d.delivery_code,
            d.delivery_date,
            d.status,
            p.project_code,
            p.name AS project_name,
            p.owner AS project_owner,
            p.priority AS project_priority
        FROM deliveries d
        JOIN projects p ON p.id = d.project_id
        WHERE d.delivery_code = ?
        """,
        (delivery_code,),
    ).fetchone()

    if delivery is None:
        conn.close()
        return None

    required_parts = conn.execute(
        """
        SELECT
            part.part_number,
            part.description,
            part.is_critical,
            part.approved_alternative_part_number,
            dr.required_quantity
        FROM delivery_requirements dr
        JOIN parts part ON part.id = dr.part_id
        WHERE dr.delivery_id = ?
        ORDER BY part.part_number
        """,
        (delivery["id"],),
    ).fetchall()

    conn.close()

    result = dict(delivery)
    result.pop("id")
    result["required_parts"] = [dict(row) for row in required_parts]

    return result