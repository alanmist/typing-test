import pytest
from typing_test import filepath
from typing_test import storage
from contextlib import closing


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


def test_session_id(db):
    storage.insert_summary("2026-12-01 20:32", "timed", 60, 79614, 200, "limit")
    storage.insert_summary("2026-12-01 20:33", "timed", 60, 79614, 200, "limit")
    storage.insert_summary("2026-12-01 20:41", "timed", 60, 79614, 200, "limit")
    result = storage.get_session_ids()
    assert result == [1, 2, 3]


def test_update_session_duration(db):
    storage.insert_summary("2026-12-01 20:32", "timed", 60, 79614, 200, "limit")
    result = storage.update_duration(1, 30)
    with closing(storage.get_connection()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT duration FROM summary WHERE session_id=1")
        duration = cur.fetchone()[0]
    assert duration == 30
    assert result is True


def test_update_false_session_duration(db):
    storage.insert_summary("2026-12-01 20:32", "timed", 60, 79614, 200, "limit")
    result = storage.update_duration(3, 30)
    assert result is False


def test_update_end_reason(db):
    storage.insert_summary("2026-12-01 20:32", "timed", 60, 79614, 200, "limit")
    result = storage.update_end_reason(1, "completed")
    with closing(storage.get_connection()) as conn:
        cur = conn.cursor()
        cur.execute("SELECT end_reason FROM summary WHERE session_id=1")
        end_reason = cur.fetchone()[0]
    assert end_reason == "completed"
    assert result is True


def test_failed_update_end_reason(db):
    storage.insert_summary("2026-12-01 20:32", "timed", 60, 79614, 200, "limit")
    result = storage.update_end_reason(3, "completed")
    assert result is False


def test_fail_no_session_id_fact(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_event(1, 0, "k", "char", 0, 0)
    storage.insert_event(1, 0, "backspace", "edit", None, 100)
    storage.insert_event(1, 0, "j", "char", 1, 200)
    result = storage.facts(10)
    assert result is None


def test_fail_no_event_fact(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    result = storage.facts(1)
    assert result is None


def test_defualt_to_latest(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_event(2, 0, "k", "char", 0, 0)
    storage.insert_event(2, 0, "backspace", "edit", None, 100)
    storage.insert_event(2, 0, "j", "char", 1, 200)
    result = storage.facts()
    assert result == {
        "session_id": 2,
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


def test_faild_deaflt_reading(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_event(1, 0, "k", "char", 0, 0)
    storage.insert_event(1, 0, "backspace", "edit", None, 100)
    storage.insert_event(1, 0, "j", "char", 1, 200)
    result = storage.facts()
    assert result is None


def test_faild_no_base(db):
    result = storage.facts()
    assert result is None


def test_inncorrect(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_event(1, 0, "k", "char", 0, 0)
    storage.insert_event(1, 0, "backspace", "edit", None, 100)
    storage.insert_event(1, 0, "j", "char", 0, 200)
    result = storage.facts(1)
    assert result == {
        "session_id": 1,
        "mode": "timed",
        "end_reason": "limit",
        "summary_duration": 60,
        "duration_ms": 200,
        "total_keystroke": 2,
        "position_reach": 1,
        "total_correct_key": 0,
        "incorrect_key": 1,
        "correct_keystroke": 0,
    }


def test_reach(db):
    storage.insert_summary("20-12-2002", "timed", 60, 7909, 200, "limit")
    storage.insert_event(1, 0, "k", "char", 0, 0)
    storage.insert_event(1, 0, "backspace", "edit", None, 100)

    result = storage.facts(1)
    assert result == {
        "session_id": 1,
        "mode": "timed",
        "end_reason": "limit",
        "summary_duration": 60,
        "duration_ms": 100,
        "total_keystroke": 1,
        "position_reach": 0,
        "total_correct_key": 0,
        "incorrect_key": 0,
        "correct_keystroke": 0,
    }
