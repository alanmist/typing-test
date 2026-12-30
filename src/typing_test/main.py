"""entry point, run loop, routes between capture, logic, terminal, storage"""

from typing_test import (
    capture,
    logic,
    storage,
    terminal,
    text_generator,
    parser,
    logging_setup,
)
from datetime import datetime
from types import FrameType
import logging
import os
import time
import signal

logger = logging.getLogger(__name__)


def print_session_reading(session_id: int | None) -> None:

    facts = storage.facts(session_id)
    if facts is None:
        print("No data for this test")
    else:
        metrics = logic.compute(facts)
        if metrics is None:
            print("This Test can't be scored")
        else:
            print("\n" + "=" * 30)
            print(f"Session id {metrics['session_id']}")
            print(f"Raw Accuracy {(metrics['raw_accuracy']):.1f}% ")
            print(f"CPM {metrics['cpm']:.1f}")
            print(f"Raw WPM {round(metrics['raw_wpm'])}")
            print(f"Net Accuracy {(metrics['net_accuracy']):.1f}%")
            print(f"Net WPM {round(metrics['net_wpm'])}")
            print("=" * 30 + "\n")


def main() -> None:
    logging_setup.setup_logging()

    parser_command = parser.run()

    storage.db_init()

    if parser_command.command == "test":

        passage_length = 200
        passage, start, length = text_generator.get_passage(passage_length)

        started_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        set_test_duration = parser_command.duration
        set_test_mode = parser_command.mode
        end_reason = None
        if set_test_mode == "timed":
            duration = set_test_duration
            session_id = storage.insert_summary(
                started_at, set_test_mode, set_test_duration, start, length, end_reason
            )
            logger.info(
                f"Test Starting session_id {session_id} with mode {set_test_mode} duration {set_test_duration}"
            )
        else:
            duration = -1
            session_id = storage.insert_summary(
                started_at, set_test_mode, duration, start, length, end_reason
            )  # -1 as place holder.
            logger.info(
                f"Test Starting session_id {session_id} with mode {set_test_mode} duration {duration}"
            )

        assert session_id is not None

        position = 0
        terminal.setup_screen()
        terminal.text_render(passage)
        verdicts = []

        width = os.get_terminal_size().columns
        resize = False
        need_repaint = False
        last_signal_time = time.time()

        def handel_resize(signum: int, frame: FrameType | None) -> None:
            nonlocal last_signal_time, resize
            resize = True
            last_signal_time = time.time()

        signal.signal(signal.SIGWINCH, handel_resize)

        start_time = None

        try:

            while position < len(passage):

                keystroke, key_event, timestamps_value = capture.key_press(0.05)
                if start_time is None and key_event == "char":
                    start_time = timestamps_value

                if (
                    set_test_mode == "timed"
                    and start_time is not None
                    and (time.perf_counter() - start_time) >= set_test_duration
                ):
                    end_reason = "limit"
                    break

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
                    assert start_time is not None
                    assert keystroke is not None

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
                    assert keystroke is not None
                    timestamps = int((timestamps_value - start_time) * 1000)

                    storage.insert_event(
                        session_id, position, keystroke, key_event, None, timestamps
                    )
                    if len(verdicts) > 0:
                        verdicts.pop()

                elif key_event == "quit":
                    end_reason = "quit"
                    break

                elif key_event == "timeout" and need_repaint:
                    logger.info("terminal size has change")

                    for i, verdict in enumerate(verdicts):
                        row = (i // width) + 1
                        col = (i % width) + 1
                        terminal.char_painter(passage[i], row, col, verdict)

                    row = (position // width) + 1
                    col = (position % width) + 1
                    terminal.move_cursor(row, col)
                    need_repaint = False

                    continue
            else:
                end_reason = "completed"
            if set_test_mode == "timed":
                duration = set_test_duration
            elif start_time is not None:
                duration = int(time.perf_counter() - start_time)
            else:
                duration = 0
        finally:
            terminal.restore_screen()
            update = storage.update_duration(session_id, duration)
            if update is False:

                logger.error(f"duration not updated: no summary row for {session_id}")
            update_reason = storage.update_end_reason(session_id, end_reason)
            if update_reason is False:

                logger.error(
                    f"end_reason is not update: no summary row for {session_id}"
                )
            if start_time is None:
                logger.info(f"Test {session_id} end before the test began")
            else:
                elapsed = int(time.perf_counter() - start_time)
                logger.info(
                    f"Test {session_id} end because of {end_reason} at {elapsed} second"
                )
        print_session_reading(session_id)
        # -----------------------------------------------------------------------------------

    if parser_command.command == "show":
        logger.info(f"test result checking ")
        print_session_reading(parser_command.id)

    # ----------------------------------------------------------------------------------------
    if parser_command.command == "stats":
        logger.info(f"test stats checking {parser_command.mode}")
        test_reading = {}

        ids = storage.get_session_ids()
        for i in ids:
            test_data = storage.facts(i)
            if test_data is not None:

                test_reading[f"{i}"] = test_data
        test_mode = parser_command.mode
        avg = logic.average(ids, test_reading, test_mode)
        if avg is None:
            print(f"There is no {test_mode} test yet")
        else:
            print(f"Test Mode {test_mode}")
            print(f"Total Test Taken {avg['total_test']}")
            print(f"Average Raw Accuracy {avg['avg_raw_acc']:.1f}%")
            print(f"Average CPM {avg['avg_cpm']:.1f}")
            print(f"Average Raw WPM {round(avg['avg_raw_wpm'])}")
            print(f"Average Net Accuracy {avg['avg_net_accuracy']:.1f}%")
            print(f"Average Net WPM {round(avg['avg_net_wpm'])}")


if __name__ == "__main__":
    main()
