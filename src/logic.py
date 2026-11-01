"""Pure comparator: given the pressed key and the expected character, decide correct/incorrect. Holds no state, computes no metrics."""


def correctness(typed_char, expected_char):
    if typed_char == expected_char:
        return 1
    else:
        return 0


def compute(facts):
    metrics = {}
    metrics["session_id"] = facts["session_id"]
    if facts["mode"] == "timed":
        if facts["end_reason"] != "limit":
            return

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
    metrics["net_wpm"] = net_wpm

    return metrics
