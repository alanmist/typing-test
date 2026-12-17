import pytest
import storage
import filepath


@pytest.fixture
def db(monkeypatch, tmp_path):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(filepath, "DB_PATH", test_db)
    storage.db_init()
    yield test_db


def test_insert_summary(db):
    result = storage.insert_summary(
        "20-12-2002",
        "timed",
        60,
        7909,
        200,
    )

    assert result == 1


def test_fact(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_event(1, 0, "k", "char", 0, 0)
    storage.insert_event(1, 0, "backspace", "edit", None, 100)
    storage.insert_event(1, 0, "j", "char", 1, 200)
    result = storage.facts(1)
    assert result == {
        "session_id": 1,
        "mode": "timed",
        "end_reason": "limit",
        "summary_duration": 60,
        "duration_ms": 200,
        "total_keystroke": 2,
        "position_reach": 1,
        "total_correct_key": 1,
        "incorrect_key": 0,
        "correct_keystroke": 1,
    }
