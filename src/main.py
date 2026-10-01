"""Entry point+run-loop;calls parser, dispatches, runs/stats"""

import capture
import logic
import storage
import terminal
import parser
import text_generator
import os
import signal
import time

passage, start, length = text_generator.get_passage(50)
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
try:
    while position < len(passage):
        keystroke, key_event, timestamps = capture.key_press(0.001)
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
            row = (position // width) + 1
            col = (position % width) + 1
            correct = logic.correctness(keystroke, passage[position])
            terminal.char_painter(passage[position], row, col, correct)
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

finally:
    terminal.restore_screen()
    print(width)
    print(need_repaint)
