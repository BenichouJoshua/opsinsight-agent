from datetime import datetime

from app.database import get_connection


def get_open_alerts() -> list[dict]:
    """
    Return all open alerts.
    """
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            ah.alert_code,
            ah.risk_level,
            ah.title,
            ah.message,
            ah.status,
            ah.created_at,
            ah.acknowledged_at,
            d.delivery_code,
            part.part_number
        FROM alert_history ah
        LEFT JOIN deliveries d ON d.id = ah.delivery_id
        LEFT JOIN parts part ON part.id = ah.part_id
        WHERE ah.status = 'OPEN'
        ORDER BY ah.created_at DESC
        """
    ).fetchall()
    conn.close()

    return [dict(row) for row in rows]


def acknowledge_alert(alert_code: str) -> dict:
    """
    Mark an alert as acknowledged.
    """
    conn = get_connection()
    now = datetime.now().isoformat(timespec="seconds")

    cursor = conn.execute(
        """
        UPDATE alert_history
        SET status = 'ACKNOWLEDGED',
            acknowledged_at = ?
        WHERE alert_code = ? AND status = 'OPEN'
        """,
        (now, alert_code),
    )

    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return {
            "success": False,
            "message": f"No open alert found with code {alert_code}.",
        }

    conn.close()
    return {
        "success": True,
        "message": f"Alert {alert_code} acknowledged.",
        "acknowledged_at": now,
    }