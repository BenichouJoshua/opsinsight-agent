import pytest

from app import database
from app.database import create_schema
from app.seed import seed_data


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """
    Point the app at a temporary SQLite file, seeded with the same
    deterministic demo data used for the real database.

    This keeps tests isolated from opsinsight.db.
    """
    db_path = tmp_path / "opsinsight_test.db"
    monkeypatch.setattr(database, "DB_PATH", db_path)

    create_schema()
    seed_data()
