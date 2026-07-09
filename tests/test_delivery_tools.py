from app.tools.delivery_tools import get_delivery_details, get_upcoming_deliveries

TODAY = "2026-07-03"


def test_get_upcoming_deliveries_uses_default_window(test_db):
    deliveries = get_upcoming_deliveries(today=TODAY)

    codes = [delivery["delivery_code"] for delivery in deliveries]
    assert codes == ["D-102", "D-520", "D-415", "D-205"]


def test_get_upcoming_deliveries_widened_window_includes_later_delivery(test_db):
    deliveries = get_upcoming_deliveries(today=TODAY, days=20)

    codes = [delivery["delivery_code"] for delivery in deliveries]
    assert codes == ["D-102", "D-520", "D-415", "D-205", "D-310"]


def test_get_upcoming_deliveries_empty_when_none_in_range(test_db):
    deliveries = get_upcoming_deliveries(today="2026-01-01", days=7)

    assert deliveries == []


def test_get_delivery_details_found_includes_required_parts(test_db):
    delivery = get_delivery_details("D-102")

    assert delivery["delivery_code"] == "D-102"
    assert delivery["project_name"] == "UAV Camera Module"
    assert delivery["delivery_date"] == "2026-07-08"

    part_numbers = {part["part_number"] for part in delivery["required_parts"]}
    assert part_numbers == {"SENSOR-X19", "CABLE-77"}

    sensor = next(
        part for part in delivery["required_parts"] if part["part_number"] == "SENSOR-X19"
    )
    assert sensor["is_critical"] == 1
    assert sensor["required_quantity"] == 1


def test_get_delivery_details_not_found_returns_none(test_db):
    delivery = get_delivery_details("D-DOES-NOT-EXIST")

    assert delivery is None
