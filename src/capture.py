"""raw-mode input: read one keystroke, detect key type, timestamp, build and return an event"""

import sys
import termios
import tty
import time
import select
import logging

logger = logging.getLogger(__name__)


def key_press(timeout):
    """Wait up to timeout seconds for one keystroke and return its event.

    Returns (keystroke, event_type, timestamp):

    Backspace: ("backspace", "edit", time)

    Ctrl-C: (None, "quit", time)

    Printable character: (char, "char", time)

    Any other input: (None, "unknown", time)

    No input before timeout: (None, "timeout",time )

    A timeout is a normal result, not an error. It signals the caller to check
    its own state and wait for input again if appropriate.
    """
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:
        tty.setraw(fd)
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        if not ready:
            return None, "timeout", time.perf_counter()
        key = sys.stdin.buffer.read(1)
        key_byte = key[0]
        timestamps = time.perf_counter()

        if key == b"\x7f":
            keystroke = "backspace"
            key_event = "edit"
            return keystroke, key_event, timestamps
        elif key == b"\x03":
            keystroke = None
            key_event = "quit"
            return keystroke, key_event, timestamps
        elif 0x20 <= key_byte <= 0x7F:
            keystroke = key.decode("utf-8")
            key_event = "char"
            return keystroke, key_event, timestamps
        else:
            keystroke = None
            key_event = "unknown"
            return keystroke, key_event, timestamps

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


if __name__ == "__main__":

    print("press any key")

    key = key_press(0.2)
    print(f"You press {key}")
