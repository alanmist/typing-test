"""Pure comparator: given the pressed key and the expected character, decide correct/incorrect. Holds no state, computes no metrics."""

from typing import Any


def correctness(typed_char: str, expected_char: str) -> int:
    if typed_char == expected_char:
        return 1
    else:
        return 0


def compute(facts: dict[str, Any]) -> dict[str, Any] | None:
    metrics = {}
    metrics["session_id"] = facts["session_id"]
    if facts["mode"] == "timed":
        if facts["end_reason"] != "limit":
            return None

        minutes = facts["summary_duration"] / 60
    elif facts["duration_ms"] == 0:
        return None
    else:
        minutes = facts["duration_ms"] / 60000
    if facts["position_reach"] == 0:
        return None

    raw_accuracy = (facts["correct_keystroke"] / facts["total_keystroke"]) * 100
    metrics["raw_accuracy"] = raw_accuracy

    cpm = facts["total_keystroke"] / minutes
    metrics["cpm"] = cpm
    raw_wpm = (facts["total_keystroke"] / 5) / minutes
    metrics["raw_wpm"] = raw_wpm
    net_accuracy = (facts["total_correct_key"] / facts["position_reach"]) * 100
    metrics["net_accuracy"] = net_accuracy
    net_wpm = raw_wpm - (facts["incorrect_key"] / minutes)
    if net_wpm < 0:
        net_wpm = 0
    metrics["net_wpm"] = net_wpm

    return metrics


def average(
    ids: list[int], test_reading: dict[str, Any], test_mode: str
) -> dict[str, Any] | None:
    # Mode-blind on purpose: correct only because (1) compute() rejects timed
    # tests that didn't end on "limit", and (2) page tests never end on "limit".
    # If either changes, replace this with a per-mode mapping
    # ({"timed": "limit", "page": "completed"}) checked against the test's mode.
    allow_reason = ["limit", "completed"]
    total_raw_accuracy = 0
    total_cpm = 0
    total_raw_wpm = 0
    total_net_accuracy = 0
    total_net_wpm = 0
    total_test = 0
    avg = {}
    for i in ids:
        test = test_reading.get(f"{i}")
        if test and test.get("mode") == test_mode:
            if test.get("end_reason") in allow_reason:

                test_data = compute(test)
                if test_data is not None:
                    total_raw_accuracy += test_data["raw_accuracy"]
                    total_cpm += test_data["cpm"]
                    total_raw_wpm += test_data["raw_wpm"]
                    total_net_accuracy += test_data["net_accuracy"]
                    total_net_wpm += test_data["net_wpm"]
                    total_test += 1
    if total_test == 0:
        return None

    avg_raw_acc = total_raw_accuracy / total_test
    avg["avg_raw_acc"] = avg_raw_acc
    avg_cpm = total_cpm / total_test
    avg["avg_cpm"] = avg_cpm
    avg_raw_wpm = total_raw_wpm / total_test
    avg["avg_raw_wpm"] = avg_raw_wpm
    avg_net_accuracy = total_net_accuracy / total_test
    avg["avg_net_accuracy"] = avg_net_accuracy
    avg_net_wpm = total_net_wpm / total_test
    avg["avg_net_wpm"] = avg_net_wpm
    avg["total_test"] = total_test

    return avg
