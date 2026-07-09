from app.database import create_schema, get_connection


def seed_data() -> None:
    """
    Reset the database and insert deterministic demo data.
    """
    create_schema()

    conn = get_connection()
    cursor = conn.cursor()

    # Customers (mocked CRM)
    cursor.execute(
        """
        INSERT INTO customers (customer_code, name, account_status, account_owner, contract_value)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("CUST-001", "Ministry of Defense - Program Orion", "STRATEGIC", "Noa Peretz", 4200000),
    )

    cursor.execute(
        """
        INSERT INTO customers (customer_code, name, account_status, account_owner, contract_value)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("CUST-002", "Northern Border Defense Authority", "AT_RISK", "Itai Shalev", 1800000),
    )

    cursor.execute(
        """
        INSERT INTO customers (customer_code, name, account_status, account_owner, contract_value)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("CUST-003", "Allied Systems Integrator", "STANDARD", "Roni Adler", 650000),
    )

    cursor.execute(
        """
        INSERT INTO customers (customer_code, name, account_status, account_owner, contract_value)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("CUST-004", "Global Avionics Partners", "STANDARD", "Tal Golan", 950000),
    )

    cursor.execute(
        """
        INSERT INTO customers (customer_code, name, account_status, account_owner, contract_value)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("CUST-005", "Coastal Systems Ltd", "AT_RISK", "Dorit Amar", 2100000),
    )

    # Projects
    cursor.execute(
        """
        INSERT INTO projects (project_code, name, owner, priority, customer_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("PRJ-UAV", "UAV Camera Module", "Dana Cohen", "HIGH", 1),
    )

    cursor.execute(
        """
        INSERT INTO projects (project_code, name, owner, priority, customer_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("PRJ-RADAR", "Radar Control Unit", "Eyal Levi", "HIGH", 2),
    )

    cursor.execute(
        """
        INSERT INTO projects (project_code, name, owner, priority, customer_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("PRJ-COMMS", "Secure Communication Unit", "Maya Bar", "MEDIUM", 3),
    )

    cursor.execute(
        """
        INSERT INTO projects (project_code, name, owner, priority, customer_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("PRJ-SENSOR", "Sensor Fusion Suite", "Ronit Shani", "MEDIUM", 4),
    )

    cursor.execute(
        """
        INSERT INTO projects (project_code, name, owner, priority, customer_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("PRJ-NAV", "Navigation Suite", "Omer Sasson", "HIGH", 5),
    )

    # Suppliers
    cursor.execute(
        """
        INSERT INTO suppliers (supplier_code, name, contact_email, reliability_score)
        VALUES (?, ?, ?, ?)
        """,
        ("SUP-A", "Supplier A", "contact@supplier-a.example", 82),
    )

    cursor.execute(
        """
        INSERT INTO suppliers (supplier_code, name, contact_email, reliability_score)
        VALUES (?, ?, ?, ?)
        """,
        ("SUP-B", "Supplier B", "ops@supplier-b.example", 58),
    )

    cursor.execute(
        """
        INSERT INTO suppliers (supplier_code, name, contact_email, reliability_score)
        VALUES (?, ?, ?, ?)
        """,
        ("SUP-C", "Supplier C", "delivery@supplier-c.example", 91),
    )

    cursor.execute(
        """
        INSERT INTO suppliers (supplier_code, name, contact_email, reliability_score)
        VALUES (?, ?, ?, ?)
        """,
        ("SUP-D", "Supplier D", "sales@supplier-d.example", 75),
    )

    # Parts
    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("SENSOR-X19", "Optical sensor module", 1, None),
    )

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("BOARD-A12", "Main radar control board", 1, "BOARD-A12-ALT"),
    )

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("CABLE-77", "Internal shielded cable", 0, None),
    )

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("RADIO-M5", "Secure radio module", 1, None),
    )

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("GPS-M7", "Navigation GPS module", 1, None),
    )

    cursor.execute(
        """
        INSERT INTO parts (part_number, description, is_critical, approved_alternative_part_number)
        VALUES (?, ?, ?, ?)
        """,
        ("FILTER-22", "RF interference filter", 0, None),
    )

    # Deliveries
    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        ("D-102", 1, "2026-07-08", "PLANNED"),
    )

    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        ("D-205", 2, "2026-07-15", "PLANNED"),
    )

    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        ("D-310", 3, "2026-07-18", "PLANNED"),
    )

    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        ("D-415", 4, "2026-07-11", "PLANNED"),
    )

    cursor.execute(
        """
        INSERT INTO deliveries (delivery_code, project_id, delivery_date, status)
        VALUES (?, ?, ?, ?)
        """,
        ("D-520", 5, "2026-07-09", "PLANNED"),
    )

    # Inventory
    cursor.execute(
        """
        INSERT INTO inventory (part_id, quantity, location)
        VALUES (?, ?, ?)
        """,
        (1, 0, "Warehouse North"),
    )

    cursor.execute(
        """
        INSERT INTO inventory (part_id, quantity, location)
        VALUES (?, ?, ?)
        """,
        (2, 0, "Warehouse North"),
    )

    cursor.execute(
        """
        INSERT INTO inventory (part_id, quantity, location)
        VALUES (?, ?, ?)
        """,
        (3, 50, "Warehouse South"),
    )

    cursor.execute(
        """
        INSERT INTO inventory (part_id, quantity, location)
        VALUES (?, ?, ?)
        """,
        (4, 3, "Warehouse North"),
    )

    cursor.execute(
        """
        INSERT INTO inventory (part_id, quantity, location)
        VALUES (?, ?, ?)
        """,
        (5, 0, "Warehouse South"),
    )

    cursor.execute(
        """
        INSERT INTO inventory (part_id, quantity, location)
        VALUES (?, ?, ?)
        """,
        (6, 1, "Warehouse South"),
    )

    # Purchase Orders
    cursor.execute(
        """
        INSERT INTO purchase_orders
        (po_number, part_id, supplier_id, expected_arrival_date, received, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("PO-9001", 1, 1, "2026-07-10", 0, "DELAYED"),
    )

    cursor.execute(
        """
        INSERT INTO purchase_orders
        (po_number, part_id, supplier_id, expected_arrival_date, received, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("PO-9002", 2, 2, "2026-07-20", 0, "DELAYED"),
    )

    cursor.execute(
        """
        INSERT INTO purchase_orders
        (po_number, part_id, supplier_id, expected_arrival_date, received, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("PO-9003", 4, 3, "2026-07-12", 1, "RECEIVED"),
    )

    cursor.execute(
        """
        INSERT INTO purchase_orders
        (po_number, part_id, supplier_id, expected_arrival_date, received, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("PO-9004", 5, 4, "2026-07-14", 0, "DELAYED"),
    )

    # Delivery Requirements
    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (1, 1, 1),
    )

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (1, 3, 2),
    )

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (2, 2, 1),
    )

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (3, 4, 1),
    )

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (4, 6, 3),
    )

    cursor.execute(
        """
        INSERT INTO delivery_requirements (delivery_id, part_id, required_quantity)
        VALUES (?, ?, ?)
        """,
        (5, 5, 1),
    )

    # Supplier Updates
    cursor.execute(
        """
        INSERT INTO supplier_updates (supplier_id, update_date, message, severity)
        VALUES (?, ?, ?, ?)
        """,
        (
            1,
            "2026-07-03",
            "We are facing a delay due to component shortage. Current estimate is July 10.",
            "HIGH",
        ),
    )

    cursor.execute(
        """
        INSERT INTO supplier_updates (supplier_id, update_date, message, severity)
        VALUES (?, ?, ?, ?)
        """,
        (
            2,
            "2026-07-04",
            "Shipment may be delayed. We are checking if partial delivery is possible.",
            "MEDIUM",
        ),
    )

    cursor.execute(
        """
        INSERT INTO supplier_updates (supplier_id, update_date, message, severity)
        VALUES (?, ?, ?, ?)
        """,
        (
            3,
            "2026-07-02",
            "Order shipped and expected to arrive on schedule.",
            "LOW",
        ),
    )

    cursor.execute(
        """
        INSERT INTO supplier_updates (supplier_id, update_date, message, severity)
        VALUES (?, ?, ?, ?)
        """,
        (
            4,
            "2026-07-05",
            "We are experiencing a critical shortage and expect further delays.",
            "HIGH",
        ),
    )

    # Existing Alert History
    cursor.execute(
        """
        INSERT INTO alert_history
        (alert_code, delivery_id, part_id, risk_level, title, message, status, created_at, acknowledged_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "A-1001",
            1,
            1,
            "HIGH",
            "D-102 may be blocked by missing SENSOR-X19",
            "SENSOR-X19 is critical, inventory is 0, and PO-9001 is delayed.",
            "OPEN",
            "2026-07-03T08:00:00",
            None,
        ),
    )

    cursor.execute(
        """
        INSERT INTO alert_history
        (alert_code, delivery_id, part_id, risk_level, title, message, status, created_at, acknowledged_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "A-1002",
            5,
            5,
            "HIGH",
            "D-520 may be blocked by missing GPS-M7",
            "GPS-M7 is critical, inventory is 0, PO-9004 is delayed, and Supplier D reported a high severity update.",
            "OPEN",
            "2026-07-05T09:00:00",
            None,
        ),
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed_data()
    print("OpsInsight database seeded successfully.")