from app.tools.customer_tools import get_customer_for_project


def test_get_customer_for_project_found(test_db):
    customer = get_customer_for_project("PRJ-UAV")

    assert customer["customer_code"] == "CUST-001"
    assert customer["customer_name"] == "Ministry of Defense - Program Orion"
    assert customer["account_status"] == "STRATEGIC"


def test_get_customer_for_project_not_found(test_db):
    customer = get_customer_for_project("PRJ-DOES-NOT-EXIST")

    assert customer is None
