from app.database import get_connection
from app.tools.risk_tools import analyze_delivery_risk

TODAY = "2026-07-03"


def _insert_non_critical_shortage_delivery(delivery_code: str, delivery_date: str) -> None:
    """
    Insert a delivery whose only issue is a non-critical part with no stock
    and no purchase order, to isolate the MEDIUM-only risk path.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("PART-MEDIUM-TEST", "Non-critical test part", 0, None),
    )
    part_id = cursor.lastrowid

    cursor.execute(
        "INSERT INTO inventory (part_id, quantity, location) VALUES (?, ?, ?)",
        (part_id, 0, "Warehouse Test"),
    )

    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        (delivery_code, 1, delivery_date, "PLANNED"),
    )
    delivery_id = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (delivery_id, part_id, 1),
    )

    conn.commit()
    conn.close()


def _insert_delivery_with_received_po(delivery_code: str, delivery_date: str, supplier_id: int) -> None:
    """
    Insert a delivery whose only purchase order is already received, to check
    that an already-alerting supplier is not flagged again for fulfilled orders.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("PART-RECEIVED-TEST", "Test part with a received PO", 0, None),
    )
    part_id = cursor.lastrowid

    cursor.execute(
        "INSERT INTO inventory (part_id, quantity, location) VALUES (?, ?, ?)",
        (part_id, 10, "Warehouse Test"),
    )

    cursor.execute(
        """
        INSERT INTO purchase_orders
        (po_number, part_id, supplier_id, expected_arrival_date, received, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("PO-RECEIVED-TEST", part_id, supplier_id, "2026-07-01", 1, "RECEIVED"),
    )

    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        (delivery_code, 1, delivery_date, "PLANNED"),
    )
    delivery_id = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (delivery_id, part_id, 1),
    )

    conn.commit()
    conn.close()


def test_low_risk_when_no_blocking_issue(test_db):
    risk = analyze_delivery_risk("D-310", today=TODAY)

    assert risk["found"] is True
    assert risk["risk_level"] == "LOW"
    assert risk["reasons"] == ["No blocking issue detected from current data."]


def test_high_risk_when_critical_part_out_of_stock_and_urgent(test_db):
    risk = analyze_delivery_risk("D-102", today=TODAY)

    assert risk["found"] is True
    assert risk["risk_level"] == "HIGH"
    assert risk["days_until_delivery"] == 5

    reasons = [item["reason"] for item in risk["risks"]]
    assert any("SENSOR-X19" in reason and "insufficient stock" in reason for reason in reasons)
    assert any(item["level"] == "HIGH" for item in risk["risks"])


def test_high_risk_when_purchase_order_late_for_critical_part(test_db):
    risk = analyze_delivery_risk("D-205", today=TODAY)

    assert risk["found"] is True
    assert risk["risk_level"] == "HIGH"

    po_risks = [item for item in risk["risks"] if item["source"] == "purchase_orders"]
    assert len(po_risks) == 1
    assert po_risks[0]["level"] == "HIGH"
    assert "PO-9002" in po_risks[0]["reason"]
    assert any("BOARD-A12-ALT" in action for action in risk["recommended_actions"])


def test_medium_risk_for_non_critical_shortage_without_purchase_order(test_db):
    _insert_non_critical_shortage_delivery("D-MEDIUM-TEST", "2026-08-01")

    risk = analyze_delivery_risk("D-MEDIUM-TEST", today=TODAY)

    assert risk["found"] is True
    assert risk["risk_level"] == "MEDIUM"
    assert len(risk["risks"]) == 1
    assert risk["risks"][0]["level"] == "MEDIUM"
    assert "PART-MEDIUM-TEST" in risk["risks"][0]["reason"]


def test_supplier_update_adds_high_severity_risk_for_pending_po(test_db):
    # D-102 depends on SENSOR-X19, sourced from SUP-A via pending PO-9001.
    # SUP-A's latest supplier update is HIGH severity and mentions a delay.
    risk = analyze_delivery_risk("D-102", today=TODAY)

    supplier_risks = [item for item in risk["risks"] if item["source"] == "supplier_updates"]
    assert len(supplier_risks) == 1
    assert supplier_risks[0]["level"] == "HIGH"
    assert "Supplier A" in supplier_risks[0]["reason"]
    assert any(
        "Review latest update from Supplier A" in action
        for action in risk["recommended_actions"]
    )


def test_supplier_update_adds_medium_severity_risk_for_pending_po(test_db):
    # D-205 depends on BOARD-A12, sourced from SUP-B via pending PO-9002.
    # SUP-B's latest supplier update is MEDIUM severity.
    risk = analyze_delivery_risk("D-205", today=TODAY)

    supplier_risks = [item for item in risk["risks"] if item["source"] == "supplier_updates"]
    assert len(supplier_risks) == 1
    assert supplier_risks[0]["level"] == "MEDIUM"
    assert "Supplier B" in supplier_risks[0]["reason"]


def test_supplier_update_not_flagged_when_po_already_received(test_db):
    # SUP-A has a HIGH severity update, but this delivery's only PO is
    # already received, so it should not be flagged again.
    _insert_delivery_with_received_po("D-RECEIVED-TEST", "2026-07-20", supplier_id=1)

    risk = analyze_delivery_risk("D-RECEIVED-TEST", today=TODAY)

    assert risk["found"] is True
    assert risk["risk_level"] == "LOW"


def test_delivery_not_found(test_db):
    risk = analyze_delivery_risk("D-DOES-NOT-EXIST", today=TODAY)

    assert risk["found"] is False
    assert risk["risk_level"] == "UNKNOWN"
    assert risk["sources"] == ["deliveries"]
