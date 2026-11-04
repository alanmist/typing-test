"""Render a typing-test passage and update its characters per keystroke.

This module is a stateless renderer. It does not track typing position, evaluate correctness, or manage the passage.
"""

import sys
import logging

logger = logging.getLogger(__name__)

COLOURS = {None: "90", 1: "32", 0: "31"}


def text_render(passage: str) -> None:
    """Render the passage in grey and return the cursor to its beginning."""

    sys.stdout.write("\033[H")
    sys.stdout.write(f"\033[90m{passage}\033[0m")
    sys.stdout.write("\033[H")

    sys.stdout.flush()


def setup_screen():
    """Enter the alternate screen once."""

    sys.stdout.write("\033[?1049h")
    sys.stdout.flush()


def move_cursor(row: int, col: int) -> None:
    """Move the terminal cursor to the given 1-based row and column."""

    sys.stdout.write(f"\033[{row};{col}H")
    sys.stdout.flush()


def char_painter(expected_char: str, row: int, col: int, correct: int | None) -> None:
    """Render the expected character according to row and column position.

    correct == 1: print expected_char in green at row;column via move_cursor

    correct == 0: print expected_char in red at row;column via move_cursor

    correct is None: print expected_char in grey at row;column via move_cursor
    """
    move_cursor(row, col)
    sys.stdout.write(f"\033[{COLOURS[correct]}m{expected_char}\033[0m")
    sys.stdout.flush()


def restore_screen():
    """Leave the alternate screen buffer and return to the normal terminal screen."""

    sys.stdout.write("\033[?1049l")
    sys.stdout.flush()


def clear_screen():
    """Clear the screen"""
    sys.stdout.write("\033[2J")
    sys.stdout.flush()
