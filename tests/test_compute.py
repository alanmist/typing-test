import pytest
from logic import compute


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
