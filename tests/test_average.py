import pytest
from typing_test.logic import average


def test_avg_time_comput():
    ids = [1, 2, 3, 4, 5, 6]
    test_reading = {
        "1": {
            "session_id": 1,
            "mode": "timed",
            "end_reason": "limit",
            "summary_duration": 60,
            "duration_ms": 59922,
            "total_keystroke": 204,
            "position_reach": 191,
            "total_correct_key": 191,
            "incorrect_key": 0,
            "correct_keystroke": 194,
        },
        "2": {
            "session_id": 2,
            "mode": "timed",
            "end_reason": "limit",
            "summary_duration": 60,
            "duration_ms": 59944,
            "total_keystroke": 184,
            "position_reach": 164,
            "total_correct_key": 160,
            "incorrect_key": 4,
            "correct_keystroke": 165,
        },
        "3": {
            "session_id": 3,
            "mode": "timed",
            "end_reason": None,
            "summary_duration": 60,
            "duration_ms": 27886,
            "total_keystroke": 11,
            "position_reach": 11,
            "total_correct_key": 0,
            "incorrect_key": 11,
            "correct_keystroke": 0,
        },
        "4": {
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
        },
        "6": {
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
        },
    }
    mode = "timed"

    result = average(ids, test_reading, mode)
    assert result is not None
    assert result["avg_raw_acc"] == pytest.approx(92.390650)
    assert result["avg_cpm"] == pytest.approx(212.66666666)
    assert result["avg_raw_wpm"] == pytest.approx(42.533333333)
    assert result["avg_net_accuracy"] == pytest.approx(99.04079303950)
    assert result["avg_net_wpm"] == pytest.approx(40.866666666)
    assert result["total_test"] == 3


def test_avg_page_none_test_comput():
    ids = [1, 2, 3, 4, 5, 6]
    test_reading = {
        "1": {
            "session_id": 1,
            "mode": "timed",
            "end_reason": "limit",
            "summary_duration": 60,
            "duration_ms": 59922,
            "total_keystroke": 204,
            "position_reach": 191,
            "total_correct_key": 191,
            "incorrect_key": 0,
            "correct_keystroke": 194,
        },
        "2": {
            "session_id": 2,
            "mode": "timed",
            "end_reason": "limit",
            "summary_duration": 60,
            "duration_ms": 59944,
            "total_keystroke": 184,
            "position_reach": 164,
            "total_correct_key": 160,
            "incorrect_key": 4,
            "correct_keystroke": 165,
        },
        "3": {
            "session_id": 3,
            "mode": "timed",
            "end_reason": None,
            "summary_duration": 60,
            "duration_ms": 27886,
            "total_keystroke": 11,
            "position_reach": 11,
            "total_correct_key": 0,
            "incorrect_key": 11,
            "correct_keystroke": 0,
        },
        "4": {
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
        },
        "6": {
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
        },
    }
    mode = "page"
    result = average(ids, test_reading, mode)
    assert result is None


def test_avg_page_comput():
    ids = [1, 2, 3, 4, 5, 6]
    test_reading = {
        "1": {
            "session_id": 1,
            "mode": "timed",
            "end_reason": "limit",
            "summary_duration": 60,
            "duration_ms": 59922,
            "total_keystroke": 204,
            "position_reach": 191,
            "total_correct_key": 191,
            "incorrect_key": 0,
            "correct_keystroke": 194,
        },
        "2": {
            "session_id": 2,
            "mode": "timed",
            "end_reason": "limit",
            "summary_duration": 60,
            "duration_ms": 59944,
            "total_keystroke": 184,
            "position_reach": 164,
            "total_correct_key": 160,
            "incorrect_key": 4,
            "correct_keystroke": 165,
        },
        "3": {
            "session_id": 3,
            "mode": "timed",
            "end_reason": None,
            "summary_duration": 60,
            "duration_ms": 27886,
            "total_keystroke": 11,
            "position_reach": 11,
            "total_correct_key": 0,
            "incorrect_key": 11,
            "correct_keystroke": 0,
        },
        "4": {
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
        },
        "6": {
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
        },
    }
    mode = "page"
    result = average(ids, test_reading, mode)
    assert result is not None
    assert result["avg_raw_acc"] == pytest.approx(93.029739)
    assert result["avg_cpm"] == pytest.approx(255.94166)
    assert result["avg_raw_wpm"] == pytest.approx(51.188332)
    assert result["avg_net_accuracy"] == pytest.approx(99.69727)
    assert result["avg_net_wpm"] == pytest.approx(50.47474)
    assert result["total_test"] == 1
