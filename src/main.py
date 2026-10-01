"""Entry point+run-loop;calls parser, dispatches, runs/stats"""

import capture
import logic
import storage
import terminal
import parser
import text_generator
import os
import signal

current_size = os.get_terminal_size().columns
resize = False
width = current_size


def handel_resize(signum, frame):
    global current_size, resize
    current_size = os.get_terminal_size().columns
    resize = True


signal.signal(signal.SIGWINCH, handel_resize)


passage, start, length = text_generator.get_passage(50)
position = 0
terminal.setup_screen()
terminal.text_render(passage)
verdicts = []
try:
    while position < len(passage):
        if resize:

            width = current_size
            terminal.setup_screen()
            terminal.text_render(passage)
            resize = False
        keystroke, key_event, timestamps = capture.key_press()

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

        elif key_event == "edit":
            if position > 0:
                position -= 1
                row = (position // width) + 1
                col = (position % width) + 1

            else:
                row = 1
                col = 1

            terminal.char_painter(passage[position], row, col, None)

            terminal.move_cursor(row, col)
            verdicts.pop()
        elif key_event == "quit":
            break
        else:
            continue
finally:
    terminal.restore_screen()
    print("exited")
