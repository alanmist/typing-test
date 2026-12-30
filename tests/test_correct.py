import pytest
from typing_test.logic import correctness


def test_correctness_right():
    result = correctness("j", "j")
    assert result == 1


def test_correctness_wrong():
    result = correctness("l", "k")
    assert result == 0


def test_correctness_wrong_capital():
    result = correctness("l", "L")
    assert result == 0
