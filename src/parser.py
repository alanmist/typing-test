"""argparse; defines and parses 'test'/stats' into a decision."""

import argparse
from collections.abc import Sequence


def positive_value(value: str) -> int:
    duration = int(value)

    if duration < 1:
        raise argparse.ArgumentTypeError("The value can't be smaller than 1")
    return duration


def run(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="Typing-Test",
        description="A terminal typing test that records every keystroke. "
        "Use 'test' to take a test (timed or page mode), "
        "'stats' to see your average speed and accuracy for one mode, "
        "and 'show' to see the results of a single past test.",
    )
    subparsers = parser.add_subparsers(
        title="subcommand", dest="command", required=True
    )

    subparsers_run_test = subparsers.add_parser("test", help="Take a typing test")

    subparsers_run_test.add_argument(
        "-m", "--mode", type=str, choices=["timed", "page"], default="timed"
    )
    subparsers_run_test.add_argument(
        "-d", "--duration", type=positive_value, default=60
    )

    subparsers_get_stats = subparsers.add_parser(
        "stats", help="View your average stats for one mode"
    )
    subparsers_get_stats.add_argument(
        "-m", "--mode", type=str, choices=["timed", "page"], default="timed"
    )

    subparsers_show = subparsers.add_parser(
        "show", help="View previous test (latest if no --id)"
    )

    subparsers_show.add_argument("--id", type=positive_value, default=None)

    args = parser.parse_args(argv)

    return args
