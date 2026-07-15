import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "opsinsight.db"


def get_connection() -> sqlite3.Connection:
    """
    Open a connection to the SQLite database.

    row_factory allows us to access columns by name:
    row["delivery_code"] instead of row[0].
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_schema() -> None:
    """
    Create the database schema from scratch.

    For the POC, we drop existing tables and recreate them.
    This makes the demo deterministic and easy to reset.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript(
        """
        PRAGMA foreign_keys = ON;

        DROP TABLE IF EXISTS agent_tool_calls;
        DROP TABLE IF EXISTS alert_history;
        DROP TABLE IF EXISTS supplier_updates;
        DROP TABLE IF EXISTS delivery_requirements;
        DROP TABLE IF EXISTS purchase_orders;
        DROP TABLE IF EXISTS inventory;
        DROP TABLE IF EXISTS deliveries;
        DROP TABLE IF EXISTS parts;
        DROP TABLE IF EXISTS suppliers;
        DROP TABLE IF EXISTS projects;
        DROP TABLE IF EXISTS customers;

        CREATE TABLE agent_tool_calls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            selected_tool TEXT,
            tool_arguments TEXT,
            success INTEGER NOT NULL,
            sources TEXT,
            raw_tool_selection TEXT,
            error TEXT,
            llm_used INTEGER NOT NULL DEFAULT 1,
            llm_error TEXT,
            created_at TEXT NOT NULL,
            tool_result TEXT,
            turn_id TEXT,
            step_index INTEGER,
            agent_version TEXT NOT NULL DEFAULT 'v1',
            answer TEXT
        );

        CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            account_status TEXT NOT NULL,
            account_owner TEXT NOT NULL,
            contract_value INTEGER NOT NULL
        );

        CREATE TABLE projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            owner TEXT NOT NULL,
            priority TEXT NOT NULL,
            customer_id INTEGER,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        );

        CREATE TABLE suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            contact_email TEXT NOT NULL,
            reliability_score INTEGER NOT NULL
        );

        CREATE TABLE parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            part_number TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL,
            is_critical INTEGER NOT NULL,
            approved_alternative_part_number TEXT
        );

        CREATE TABLE deliveries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            delivery_code TEXT NOT NULL UNIQUE,
            project_id INTEGER NOT NULL,
            delivery_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        );

        CREATE TABLE inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            part_id INTEGER NOT NULL UNIQUE,
            quantity INTEGER NOT NULL,
            location TEXT NOT NULL,
            FOREIGN KEY (part_id) REFERENCES parts(id)
        );

        CREATE TABLE purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            po_number TEXT NOT NULL UNIQUE,
            part_id INTEGER NOT NULL,
            supplier_id INTEGER NOT NULL,
            expected_arrival_date TEXT NOT NULL,
            received INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (part_id) REFERENCES parts(id),
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        );

        CREATE TABLE delivery_requirements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            delivery_id INTEGER NOT NULL,
            part_id INTEGER NOT NULL,
            required_quantity INTEGER NOT NULL,
            FOREIGN KEY (delivery_id) REFERENCES deliveries(id),
            FOREIGN KEY (part_id) REFERENCES parts(id)
        );

        CREATE TABLE supplier_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER NOT NULL,
            update_date TEXT NOT NULL,
            message TEXT NOT NULL,
            severity TEXT NOT NULL,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        );

        CREATE TABLE alert_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_code TEXT NOT NULL UNIQUE,
            delivery_id INTEGER,
            part_id INTEGER,
            risk_level TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            acknowledged_at TEXT,
            FOREIGN KEY (delivery_id) REFERENCES deliveries(id),
            FOREIGN KEY (part_id) REFERENCES parts(id)
        );
        """
    )

    conn.commit()
    conn.close()