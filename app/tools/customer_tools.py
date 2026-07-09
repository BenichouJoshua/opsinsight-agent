from app.database import get_connection


def get_customer_for_project(project_code: str) -> dict | None:
    """
    Return the CRM account linked to a project.

    This tool simulates a CRM / Salesforce-like system.
    """
    conn = get_connection()
    row = conn.execute(
        """
        SELECT
            c.customer_code,
            c.name AS customer_name,
            c.account_status,
            c.account_owner,
            c.contract_value
        FROM projects p
        JOIN customers c ON c.id = p.customer_id
        WHERE p.project_code = ?
        """,
        (project_code,),
    ).fetchone()
    conn.close()

    if row is None:
        return None

    return dict(row)
