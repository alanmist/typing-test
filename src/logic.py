"""Pure comparator: given the pressed key and the expected character, decide correct/incorrect. Holds no state, computes no metrics."""


def correctness(typed_char, expected_char):
    if typed_char == expected_char:
        return 1
    else:
        return 0
