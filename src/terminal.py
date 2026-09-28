"""Render a typing-test passage and update its characters per keystroke.

This module is a stateless renderer. It does not track typing position, evaluate correctness, or manage the passage.
"""

import sys
import time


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


def char_painter(expected_char: str, event_type: str, correct: int | None) -> None:
    """Render the expected character according to the typing event.

    event_type char->correct 1->green no move

    event_type char->correct 0->red no move

    event_type edit->correct none->move left paint grey move left

    anything else-> raise ValueError"""

    if event_type == "char":
        if correct == 1:
            sys.stdout.write(f"\033[32m{expected_char}\033[0m")
            sys.stdout.flush()
        elif correct == 0:
            sys.stdout.write(f"\033[31m{expected_char}\033[0m")
            sys.stdout.flush()
        else:
            raise ValueError(
                f" event_type={event_type} correct={correct} doesn't have any function"
            )
    elif event_type == "edit":
        if correct is None:
            sys.stdout.write("\033[D")
            sys.stdout.write(f"\033[90m{expected_char}\033[0m")
            sys.stdout.write("\033[D")
            sys.stdout.flush()
        else:
            raise ValueError(
                f" event_type={event_type} correct={correct} doesn't have any function"
            )

    else:
        raise ValueError(
            f" event_type={event_type} correct={correct} doesn't have any function"
        )


def restore_screen():
    """Leave the alternate screen buffer and return to the normal terminal screen."""

    sys.stdout.write("\033[?1049l")
    sys.stdout.flush()


if __name__ == "__main__":

    passage = """brother died five years ago and left her alone in the world I adopted her, and have looked upon her ever since as my daughter. She is a sunbeam in my house—sweet, loving, beautiful, a wonderful manager and housekeeper, yet as tender and quiet and gentle as a woman could be. She is my right hand. I do not know what I could do without her. In only one matter has she ever gone against my wishes. Twice my boy has asked her to marry him, for he loves her devotedly, but each time she has refused him. I think that if anyone could have drawn him into the right path it would have been she, and that his marriage might have changed his whole life; but now, alas! it is too late—forever too late! “Now, Mr. Holmes, you know the people who live under my roof, and I shall continue with my miserable story. “When we were taking coffee in the drawing-room that night after dinner, I told Arthur and Mary my experience, and of the precious treasure which we had under our roof, suppressing only the name of my client. Lucy Parr, who had brought in the coffee, had, I am sure, left the room; but I cannot swear that the door was closed. Mary and Arthur were much interested and wished to see the famous coronet, but I thought it better not to disturb it. “‘Where have you put it?’ asked Arthur. “‘In my own bureau.’ “‘Well,"""
    setup_screen()
    text_render(passage)

    time.sleep(1)
    char_painter("b", "char", 1)
    time.sleep(2)
    char_painter("r", "char", 0)
    time.sleep(2)
    char_painter("r", "edit", None)
    time.sleep(2)
    char_painter("r", "char", 1)
    time.sleep(1)

    restore_screen()
