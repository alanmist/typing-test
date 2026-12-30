import pytest
from typing_test.logic import compute


def test_time_mode_metrics_compute():
    facts = {
        "session_id": 4,
        "mode": "timed",
        "end_reason": "limit",
        "summary_duration": 60,
        "duration_ms": 59653,
        "total_keystroke": 250,
        "position_reach": 228,
        "total_correct_key": 227,
        "incorrect_key": 1,
        "correct_keystroke": 231,
    }

    result = compute(facts)
    assert result is not None
    assert result["session_id"] == 4
    assert result["raw_accuracy"] == pytest.approx(92.4)
    assert result["cpm"] == pytest.approx(250)
    assert result["raw_wpm"] == pytest.approx(50)
    assert result["net_accuracy"] == pytest.approx(99.56140)
    assert result["net_wpm"] == pytest.approx(49)


def test_page_mode_completed_metric_compute():
    facts = {
        "session_id": 6,
        "mode": "page",
        "end_reason": "completed",
        "summary_duration": 254,
        "duration_ms": 252245,
        "total_keystroke": 1076,
        "position_reach": 991,
        "total_correct_key": 988,
        "incorrect_key": 3,
        "correct_keystroke": 1001,
    }
    result = compute(facts)
    assert result is not None
    assert result["session_id"] == 6
    assert result["raw_accuracy"] == pytest.approx(93.029739)
    assert result["cpm"] == pytest.approx(255.94166)
    assert result["raw_wpm"] == pytest.approx(51.188332)
    assert result["net_accuracy"] == pytest.approx(99.69727)
    assert result["net_wpm"] == pytest.approx(50.47474)


def test_page_mode_quit_metric_compute():
    facts = {
        "session_id": 6,
        "mode": "page",
        "end_reason": "quit",
        "summary_duration": 254,
        "duration_ms": 252245,
        "total_keystroke": 1076,
        "position_reach": 991,
        "total_correct_key": 988,
        "incorrect_key": 3,
        "correct_keystroke": 1001,
    }

    result = compute(facts)
    assert result is not None
    assert result["session_id"] == 6
    assert result["raw_accuracy"] == pytest.approx(93.029739)
    assert result["cpm"] == pytest.approx(255.94166)
    assert result["raw_wpm"] == pytest.approx(51.188332)
    assert result["net_accuracy"] == pytest.approx(99.69727)
    assert result["net_wpm"] == pytest.approx(50.47474)


def test_time_mode_quit_meteric():
    facts = {
        "session_id": 4,
        "mode": "timed",
        "end_reason": "quit",
        "summary_duration": 60,
        "duration_ms": 59653,
        "total_keystroke": 250,
        "position_reach": 228,
        "total_correct_key": 227,
        "incorrect_key": 1,
        "correct_keystroke": 231,
    }
    result = compute(facts)
    assert result is None


def test_time_mode_completed_metric():
    facts = {
        "session_id": 4,
        "mode": "timed",
        "end_reason": "completed",
        "summary_duration": 60,
        "duration_ms": 59653,
        "total_keystroke": 250,
        "position_reach": 228,
        "total_correct_key": 227,
        "incorrect_key": 1,
        "correct_keystroke": 231,
    }
    result = compute(facts)
    assert result is None


def test_time_mode_0reach_metrics():
    facts = {
        "session_id": 4,
        "mode": "timed",
        "end_reason": "limit",
        "summary_duration": 60,
        "duration_ms": 59653,
        "total_keystroke": 250,
        "position_reach": 0,
        "total_correct_key": 227,
        "incorrect_key": 1,
        "correct_keystroke": 231,
    }
    result = compute(facts)
    assert result is None


def test_page_mode_0_duration():
    facts = {
        "session_id": 4,
        "mode": "page",
        "end_reason": "completed",
        "summary_duration": 254,
        "duration_ms": 0,
        "total_keystroke": 250,
        "position_reach": 228,
        "total_correct_key": 227,
        "incorrect_key": 1,
        "correct_keystroke": 231,
    }
    result = compute(facts)
    assert result is None


def test_net_wpm():
    facts = {
        "session_id": 9,
        "mode": "timed",
        "end_reason": "limit",
        "summary_duration": 5,
        "duration_ms": 4772,
        "total_keystroke": 24,
        "position_reach": 24,
        "total_correct_key": 2,
        "incorrect_key": 22,
        "correct_keystroke": 2,
    }
    result = compute(facts)
    assert result is not None
    assert result["session_id"] == 9
    assert result["raw_accuracy"] == pytest.approx(8.333333333332)
    assert result["cpm"] == pytest.approx(288)
    assert result["raw_wpm"] == pytest.approx(57.6)
    assert result["net_accuracy"] == pytest.approx(8.33333333332)
    assert result["net_wpm"] == pytest.approx(0)
