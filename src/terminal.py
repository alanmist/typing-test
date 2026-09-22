"""Render a typing-test passage and update its characters per keystroke.

This module is a stateless renderer. It does not track typing position, evaluate correctness, or manage the passage.
"""


def text_render(passage: str) -> None:
    """Render the passage in grey and return the cursor to its beginning by a carriage return."""
    print(f"\x1b[90m{passage}\x1b[0m\r", end="", flush=True)


def char_painter(expected_char: str, event_type: str, correct: int | None) -> None:
    """Render the expected character according to the typing event.

    event_type char->correct 1->green no move

    event_type char->correct 0->red no move

    event_type edit->correct none->move left paint grey move left

    anything else-> raise ValueError"""
