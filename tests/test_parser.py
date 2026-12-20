from parser import run
import pytest


def test_defualt_arg():
    args = run(["test"])
    assert args.command == "test"
    assert args.mode == "timed"
    assert args.duration == 60


def test_page_args():
    args = run(["test", "--mode", "page"])
    assert args.command == "test"
    assert args.mode == "page"
    assert args.duration == 60


def test_duration_arg():
    args = run(["test", "-d", "30"])
    assert args.command == "test"
    assert args.mode == "timed"
    assert args.duration == 30


def test_show_arg():
    args = run(["show"])
    assert args.command == "show"


def test_show_id_arg():
    args = run(["show", "--id", "4"])
    assert args.command == "show"
    assert args.id == 4


def test_stat_args():
    args = run(["stats"])
    assert args.command == "stats"
    assert args.mode == "timed"


def test_stats_page_args():
    args = run(["stats", "-m", "page"])
    assert args.command == "stats"
    assert args.mode == "page"
