# typing-test

[![CI](https://github.com/alanmist/typing-test/actions/workflows/ci.yml/badge.svg)](https://github.com/alanmist/typing-test/actions/workflows/ci.yml)

A typing test for the terminal. It gives you a random passage from
*Moby-Dick*, colours each key green or red as you type, and saves every
keystroke so you can look back at your results.

![A 15-second test: keys turn green or red as you type, then the results](docs/demo.gif)


I built this to learn how to take a Python project all the way from an empty
folder to something other people can install, with tests, type checks and CI.

It needs Python 3.10 or newer on Linux or macOS, and has no other
dependencies.
## Install

```
pipx install git+https://github.com/alanmist/typing-test
```

## Use

```
typing-test test              # 60-second test
typing-test test -d 30        # 30-second test
typing-test test -m page      # type a whole 200-word passage, no time limit
typing-test show              # your latest result
typing-test show --id 4       # one past result
typing-test stats             # your averages for timed tests
typing-test stats -m page     # your averages for page tests
```

Press Ctrl-C to stop a test early.

```
==============================
Session id 10
Raw Accuracy 87.2%
CPM 242.0
Raw WPM 48
Net Accuracy 98.1%
Net WPM 44
==============================
```

## What the numbers mean

| Metric | Meaning |
|---|---|
| Raw accuracy | Share of all key presses that were right, including ones you later fixed |
| CPM | Characters typed per minute |
| Raw WPM | CPM divided by 5 |
| Net accuracy | Share of the final text that is right, after your corrections |
| Net WPM | Raw WPM minus the mistakes left in the text per minute, never below 0 |

## Where your data goes

Results are stored in an SQLite database at
`~/.local/share/typing_test/database.db`, or under `$XDG_DATA_HOME` if you
set it. Nothing leaves your computer.

## Known limits

- Windows is not supported, because the program reads keys with `termios`.
- A timed test only counts if the time runs out. If you finish the 200-word
  passage first, it can't be scored.

## Development

The design and the decisions behind it are in [docs/DESIGN.md](docs/DESIGN.md).

```
git clone https://github.com/alanmist/typing-test
cd typing-test
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
mypy
```

Test coverage is 91% of the scoring, storage, argument, path and text code.
The code that needs a real terminal (`main`, `capture`, `terminal`) and the
logging setup are left out of that number. CI runs the checks on Python 3.10,
3.11 and 3.12.

## License

The code is under the MIT License. *Moby-Dick* is in the public domain.