"""entry point, run loop, routes between capture, logic, terminal, storage"""

import capture
import logic
import storage
import terminal
from datetime import datetime
import text_generator
import os
import signal
import time

storage.db_init()
passage, start, length = text_generator.get_passage(50)
started_at = datetime.now().strftime("%Y-%m-%d %H:%M")
session_id = storage.insert_summary(
    started_at, "page", -1, start, length
)  # -1 as place holder.

position = 0
terminal.setup_screen()
terminal.text_render(passage)
verdicts = []


width = os.get_terminal_size().columns
resize = False
need_repaint = False
last_signal_time = time.time()


def handel_resize(signum, frame):
    global last_signal_time, resize
    resize = True
    last_signal_time = time.time()


signal.signal(signal.SIGWINCH, handel_resize)

start_time = None

duration = 0
try:

    while position < len(passage):

        keystroke, key_event, timestamps_value = capture.key_press(0.05)

        if resize:

            if time.time() - last_signal_time > 0.2:
                new_width = os.get_terminal_size().columns

                if new_width != width:
                    width = new_width
                    terminal.clear_screen()
                    terminal.text_render(passage)
                    need_repaint = True
                    resize = False

        if key_event == "char":
            if start_time is None:
                start_time = timestamps_value

            row = (position // width) + 1
            col = (position % width) + 1
            correct = logic.correctness(keystroke, passage[position])
            terminal.char_painter(passage[position], row, col, correct)

            timestamps = int((timestamps_value - start_time) * 1000)

            storage.insert_event(
                session_id, position, keystroke, key_event, correct, timestamps
            )
            position += 1
            row = (position // width) + 1
            col = (position % width) + 1
            terminal.move_cursor(row, col)

            verdicts.append(correct)

        elif key_event == "edit" and position > 0:

            position -= 1
            row = (position // width) + 1
            col = (position % width) + 1
            terminal.char_painter(passage[position], row, col, None)
            terminal.move_cursor(row, col)
            assert (
                start_time is not None
            )  # already be set by the time an edit is stored.
            timestamps = int((timestamps_value - start_time) * 1000)

            storage.insert_event(
                session_id, position, keystroke, key_event, None, timestamps
            )
            if len(verdicts) > 0:
                verdicts.pop()

        elif key_event == "quit":
            break
        elif key_event == "timeout" and need_repaint:

            for i, verdict in enumerate(verdicts):
                row = (i // width) + 1
                col = (i % width) + 1
                terminal.char_painter(passage[i], row, col, verdict)

            row = (position // width) + 1
            col = (position % width) + 1
            terminal.move_cursor(row, col)
            need_repaint = False
        else:
            continue
    if start_time is not None:
        duration = int(time.perf_counter() - start_time)
    else:
        duration = 0


finally:
    terminal.restore_screen()
    storage.update_duration(session_id, duration)
