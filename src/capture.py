"""raw-mode input: read one keystroke, detect key type, timestamp, build and return an event"""

import sys
import termios
import tty
import time


def key_press():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:
        tty.setraw(fd)

        key = sys.stdin.buffer.read(1)
        key_byte = key[0]
        timestamps = time.perf_counter()

        if key == b"\x7f":
            keystroke = None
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
    key = key_press()
    print(f"You press {key}")
