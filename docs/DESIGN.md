# Typing-Test CLI — Design Handoff

> Written before the code, as the plan to build from. The Decision Log at the
> end records what changed. Where the two disagree, the log is right.

**Deliverable #1** of Term 1 (three production-quality CLI tools). Language: Python. Target: Ubuntu, terminal.
Status: **design complete** (5 sessions). Next step: `src/` skeleton = first code.

This document is the spec to build against. Everything below was decided and stress-tested during design; where a decision has a *reason*, the reason is kept, because the reasons are what stop the design from being knifed mid-build.

---

## 1. What it is

A terminal typing test. You type against generated target text; it measures your speed and accuracy per test, captures every keystroke as an event stream, and persists everything to SQLite so history can be queried later.

Two ways to invoke it (two subcommands over one database):

- `run` — take a test (the live engine).
- `stats` — query your history (read the DB, print analysis). No typing, no raw mode.

Two test modes inside `run`:

- **timed** — fixed *time*, measured *text*. You set a duration; type until the clock stops.
- **page** — fixed *text*, measured *time*. A bounded passage (word-capped); type it to completion.

They are duals. The timer starts on the **first keystroke** in *both* modes (so reaction/settling time never pollutes the score). The only structural difference is the **stop condition**: timed stops on `clock = 0`, page stops when the word cap is consumed.

No AFK detection — any "away" threshold is arbitrary and fake. Every pause counts as slow typing. That's the honest raw measure.

---

## 2. The metric model (the spine)

**Input is captured in raw mode** — character-at-a-time, not line-buffered. This is the keystone: it's what makes live color, per-keystroke timing, and backspace detection possible. Everything else hangs off it.

### Two rulers, split by *what a unit is*

- **Raw = event-space.** The unit is a **keystroke**. No fixed ceiling — the count grows as long as you type. Every physical key press is one event, judged right/wrong at the instant it's pressed.
- **Net = position-space.** The unit is a **passage position**. Fixed ceiling = passage length. Measured at the **end** — how many positions hold the correct character in the final text.

These are never averaged. They answer different questions and are reported separately.

**Worked example** — target `abcdef`, you type `a`, `v` (meant b), `c`, `d`, `e`, then backspace all the way back and retype `b`, `c`, `d`, `e`, `f`:

- Raw accuracy = correct keystrokes / total keystrokes = **9 / 10** (10 keys pressed, only the `v` was wrong; the retyped chars count on *both* sides — effort in the denominator, clean in the numerator).
- Net accuracy = correct final positions / passage length = **6 / 6** (all fixed). If you'd left the `v` unfixed: **5 / 6**.

**Critical:** the raw numerator is **correct-at-press**, NOT "correct-first-try". The deep-backspace case splits them (retyped-correct keys are correct presses even if the position's first attempt failed). "Correct-first-try" survives only as an *optional diagnostic counter*, never as the raw-accuracy numerator.

### Speed

- **Word = 5 characters** (a constant, standardized unit — not a real word). This keeps the divisor **constant** so only *your* speed varies, not the text's vocabulary. A variable divisor (e.g. the text's real average word length) would make WPM measure the text, not you.
- **raw WPM** = (total characters ÷ 5) ÷ minutes.
- **net WPM** = raw WPM − (uncorrected errors ÷ minutes). Rate minus rate (dimensionally sound). Penalized on **uncorrected** errors — same axis as net accuracy.
- **CPM** = character keystrokes ÷ minutes. Both correct and wrong keystrokes counted (it's pure finger speed); **backspaces excluded**. This is the distortion-free raw-speed number.

### The 2×2

```
              speed        accuracy
   raw    raw_wpm         raw_acc
   net    net_wpm         net_acc     (+ cpm as distortion-free speed)
```

`raw` always means "all errors count"; `net` always means "only uncorrected errors count". Same meaning across both rows.

### The four counters (DERIVED, not stored)

`total keystrokes`, `correct-at-press`, `corrections`, `uncorrected errors`.

These are **derived from the event table**, not stored in a column. One source of truth (the events); recompute is cheap at single-user scale; no cache to drift. The event table is authoritative — every summary number must be re-derivable from it.

---

## 3. Timing model

### Two clocks — different jobs, different clocks

- **Events → monotonic clock** (`time.perf_counter()`). Call it **once per keystroke**, store that single number as the event's timestamp (as **ms-since-test-start**). Latency is **derived** by subtracting consecutive rows at query time — NOT stored as its own column, and NOT paired start/end at capture. First keystroke has no predecessor → latency is null.
  - *Why monotonic:* latency is `this_stamp − previous_stamp`. A wall clock can jump (NTP sync, DST) between two reads, producing **negative or spiked garbage** latencies. A monotonic clock only ever moves forward, so the interval is always a real positive number.
- **Summary → one wall-clock timestamp** (`datetime`, `started_at`). This answers "*when* did this test happen" for history/date queries. Wall-clock is correct here because it's a label, not an interval.

**Precision: milliseconds.** A fast typist's inter-key gap is ~120 ms; ms resolution distinguishes what matters. Microsecond precision exists but HW/OS jitter (USB polling, input queue, terminal buffering) is a ms-floor, so the extra digits would be noise.

---

## 4. Text generator

- **Source = a novel in a `.txt` file** — NOT SQL. Match the store to the access verb: a novel is *read in chunks* (file access); session data is *queried* (database access). Storing prose in SQL either dumps it in one TEXT cell (gaining nothing over a file) or shreds it into rows (ceremony to rebuild a string).
- **Random-access corpus.** Timed mode: random start point, yield forward, **wrap** to the beginning at the end (effectively infinite). Page mode: same yield-with-wrap, **capped at a word count**.
- **Interface: one method, dumb producer.** The generator yields text from the corpus, picks a random start, and wraps. It knows **nothing** about modes, caps, or which test is running. Stop conditions live in the **consumer** (the engine), not the producer — the word cap is enforced by the engine, keeping the generator swappable.
  - Random *start* IS the generator's job. Mode/cap is NOT.
- This interface is why difficulty and the future LLM generator (see §10) plug in for free — they're just different back-ends behind the same "yield text" contract.

---

## 5. Text layout / view

- **On-top overlay.** The target is displayed; correctness is painted onto it in place (green correct, red wrong), cursor at the current position. Not a separate "your text" echo line. Reasons: one line of real estate, no eye-bounce, the untyped tail of the target *is* the preview, and raw/net become visible (red on fumble → green on fix).
- **Fixed multi-line window.** Both modes share it (timed *needs* a window — its text is effectively infinite).
- **Treadmill scroll.** Cursor is **pinned to a screen position**; text scrolls beneath it.
- **Threshold-triggered, not continuous.** Screen stays still while you type through it, then jumps once you cross a **character halfway mark**. *Reason:* continuous scroll makes typed text slide away before your eye can check it (you'd miss your own reds); the threshold keeps the screen stable, then advances.
- **Cursor advances on error** (paint red, don't block). *Forced:* a blocking cursor makes "uncorrected errors" always 0 → net accuracy always 100% → the net ruler dies. Keeping net alive *requires* advance-on-error.
- **Deep backspace allowed.** You can backspace to any earlier position; retyped characters count in both the raw numerator and denominator.
- **Preview lookahead + exact cursor rendering: deferred to run-and-tune.** These are empirical/aesthetic (2 lines vs 3, block vs underline cursor) — decide by *seeing* them. Keep them as config constants so tuning is a one-line change, never surgery.

---

## 6. The unit rule (cross-cutting principle)

**Use word units where a boundary is load-bearing (a cut, an endpoint, content); use character units where it's just internal mechanics (position, motion, counting).**

- **Page cap → words.** The cap *cuts content*; a character cap would slice a word mid-fragment (`hippopot|amus`, `tea|cher`). Content must respect word boundaries because you type words.
- **Scroll trigger → characters.** The scroll *cuts nothing* — it only moves pixels. Boundaries don't matter, so use the cheaper unit (characters, already tracked for the cursor).

Consequence: a page's character-length is unpredictable, so the net-accuracy denominator for a page test is only known **once the passage is generated** — derive it from the actual text, never hardcode "250 words = X characters".

---

## 7. SQL schema (SQLite)

Two tables, one grain each, linked by a foreign key.

### `summary` — one row per test

| column         | notes                                                                                   |
| -------------- | --------------------------------------------------------------------------------------- |
| `session_id`   | PRIMARY KEY. Stable unique **identity** — this is what the FK trusts. NOT a test count. |
| `started_at`   | Wall-clock `datetime` — when the test happened.                                         |
| `mode`         | `timed` / `page`.                                                                       |
| `duration`     | Seconds. Input in timed mode, measured result in page mode.                             |
| passage_start' | the book mark saying where the passage start in the .txt file                           |
| passage_length | how far it ran from the passage start                                                   |

The four counters are **absent by decision** — derived from `events`.

### `events` — one row per keystroke

| column        | notes |
|---------------|-------|
| `event_id`    | PRIMARY KEY (this row's identity). |
| `session_id`  | FOREIGN KEY → `summary.session_id`. |
| `position`    | Position in the passage. |
| `key_pressed` | The actual key (enables per-key stats, per-pair latency, and key-*substitution* analysis — what you hit instead of the target). |
| `event_type`  | `keystroke` / `backspace`. **Load-bearing** — see below. |
| `correct`     | true/false for keystrokes; **NULL** for backspaces. |
| `timestamp`   | ms-since-start (monotonic). Latency = consecutive-row subtraction at query time. |

### The `event_type` column is the keystone

A backspace is a **third kind of thing** — an edit action, not a character attempt. It is:

- **stored** (gets a row) — because `corrections` and `uncorrected errors` can only be derived if backspaces leave a trace in the stream;
- **excluded from accuracy** — via `WHERE event_type = 'keystroke'`, because it's not a character attempt (not because it's "correct");
- **`correct = NULL`** — not true, not false, *not applicable*. Marking it correct would inflate accuracy (more backspacing → higher score, backwards).

Detection happens at **capture** (check the key's byte — `0x7f`/`0x08` — and tag the row). Exclusion happens at **query** (`WHERE`). `event_type` is the bridge carrying the capture-time fact to query-time filters.

Removing `event_type` breaks all three of: deriving the four counters, reconstructing corrections, and keeping accuracy clean. That's the proof it's load-bearing.

### Derivations (all from `events`, via filters + `GROUP BY`)

- total keystrokes = count `WHERE event_type='keystroke'`
- correct-at-press = count `WHERE event_type='keystroke' AND correct=true`
- corrections = count `WHERE event_type='backspace'` (or backspace→retype sequences)
- uncorrected errors = wrong keystrokes with no correcting backspace+retype after
- latency (any granularity, incl. per-pair `a→c`) = consecutive `timestamp` deltas
- backspace rate, per-key accuracy, key-substitution patterns = `GROUP BY` on the same table

### Schema anti-pattern — do NOT do this

No column-per-key-pair. No table-per-key. **The tell:** *when a new instance shows up (new key, new pair, new user), does storing it need a new column/table, or just a new row?* New structure = wrong (data masquerading as schema). New row = right (the thing is a **value** in a column you `GROUP BY`).

### Scale / bloat

Not a concern. 100 full page-tests ≈ 150,000 event rows; SQLite handles millions without noticing. The real performance lever is **indexes on queried columns**, not row count. If this ever goes public/multi-user, add a `user_id` **column** (not a database-per-user) — same anti-pattern rule one level up. SQLite's real ceiling for a public app is *concurrent writers* (file lock), not data volume — that's the signal to move to Postgres, and it's far away.

---

## 8. Module breakup (`src/` layout)

```
pyproject.toml                (outside src/)
src/
  main.py            entry point + run-loop; calls parser, dispatches run/stats,
                     conducts capture → logic → terminal
  parser.py          argparse; defines & parses `run`/`stats` into a decision. ONLY parses.
  capture.py         raw-mode input: read one keystroke, detect backspace,
                     perf_counter stamp, build & return an event
  logic.py           ALL computation: live metrics (raw/net WPM, accuracy, CPM),
                     cross-session stats, and owns the test STATE (position, cursor,
                     correctness truth)
  text_generator.py  yields text from the .txt corpus, random start, wrap. Dumb producer.
  storage.py         SQLite: connection, schema creation, write/read events + summaries
  terminal.py        dumb renderer: on-top overlay, colors, treadmill scroll (live test).
                     Stats output is simple print (not here).
```

### Data flow — one direction, nobody imports sideways

```
parser  →  main  →  (workers)  →  output
```

The run-loop inside `main` for a test:

```
key   = capture.read_key()          # capture: reads ONE keystroke → event. Knows nothing about display.
state = logic.apply(event, state)   # logic: updates state (position, correctness, cursor). Owns the truth.
terminal.render(state)              # terminal: draws whatever state says. Knows nothing about keystrokes.
repeat
```

### The three interface seams (keep these clean)

- **generator** — yields text (dumb producer).
- **capture** — returns *events*.
- **terminal** — receives *state to render*.

`capture` and `terminal` **never import each other** — that would weld input and output together and kill swappability. `main`'s run-loop connects them. `logic` computes the cursor/state; `main` routes that state to `terminal`; `terminal` just draws it. `main` routes, it does not compute; `parser` parses, it does not fetch or output.

This is what makes ANSI↔curses (and, someday, a browser view) a cheap swap: the engine is platform-agnostic; only `capture` and `terminal` are platform-specific, and both are event/state boundaries.

---

## 9. Deferred / parked — decisions, not gaps

None of these are conceptual holes; each is correctly waiting for its stage.

- **ANSI vs curses** — decided when the input layer starts. Leaning curses (treadmill + per-keystroke redraw is its wheelhouse; it also handles raw input). The **live test must** use ANSI/curses (plain `print` can't do in-place color/cursor/scroll). **Stats output** = simple `print` (just a table of numbers).
- **Difficulty setting** — NOT v1. A static `.txt` has no difficulty knob; difficulty is a property of the *generator*, not the text. It rides a word-list or LLM back-end later (the second reason the generator is an interface, after weakness-targeting). For v1: no difficulty setting, or drop it — don't fake it.
- **LLM generator (weakness-targeting)** — Term 2+. Feasible *because* of decisions already made: swappable generator interface + the event stream (`GROUP BY` weakest keys/pairs) + grouping queries. The loop is events → analysis → prompt → LLM generator → new test → more events. Caveat: local models produce typos (poison for a typing test) and there's a natural-vs-targeted tension.
- **End-of-test view** — floor locked (raw/net WPM, raw/net accuracy, CPM). Richer views (per-key breakdown, slowest pairs, backspace rate, graphs) deferred — all free to add later because the events table already captures everything. Graphs are possible (terminal charts or export) but a v2 concern.
- **Config** (durations, page word count) — timed duration is a free-entry integer prompt. Minor.
- **Browser port** — the engine is platform-agnostic; input and view are event boundaries, so a browser view is a cheap future add. Not v1. (After-hours idea, not a design input.)

---

## 10. Production rubric (rides along from commit one)

`src/` layout · `pyproject.toml` packaging · `pytest` ≥85% coverage · `mypy` · why-comments · docs · CI. This is a real deliverable, not a warmup — built packageable from the first commit (unlike the calorie-tracker warmup, whose flat layout was the tell it was never meant to ship).

---

## Decision Log

Append-only. Each entry is dated. When a decision changes, add a new entry that says
what it **supersedes**. Never edit old entries.

### 2026-10-04
- **event_type vocabulary = `char` / `edit`.** Supersedes `keystroke` / `backspace` in §2 and §6.
  Reason: running code (capture, main) already used `char`/`edit`; nothing depended on the doc.
- **Test data = delete-and-recreate `database.db`.** Valid only until the first real typing run.

### 2026-10-05
- **Clock starts at the first keystroke**, not when the passage appears. Reading time excluded.
- **Backspace `key_pressed` = `"backspace"`** (a label, not the raw byte). Column is NOT NULL.
- **Capture timeout = 0.05 s.** `select` returns immediately on a key; timeout only sets idle wake-up rate.

### 2026-10-06
- **`started_at` includes time** (`%Y-%m-%d %H:%M`). Supersedes date-only.

### 2026-10-07
- **Units:** `summary.duration` in **seconds**; `events.timestamp` in **integer ms since first keystroke**.
- **Zero for timestamps = capture's timestamp of the first keystroke** (not a fresh `perf_counter()`),
  so row 1 is exactly 0.
- **`duration` starts as the value `insert_summary` stored** → a crash leaves the row unchanged.
- **Page placeholder = `-1`** (impossible duration = "never reached `finally`").
  Page test with no keys pressed = `0` (ran, nothing typed).
- **Mode is decided by `test_mode`** (`"timed"` / `"page"`), never by truthiness of a duration.
- **Timed mode:** hardcoded until parser exists; time check runs every iteration, outside the event
  chain, before any key is judged or stored; uses `>=`.

### 2026-10-08 — metric definitions
- **Positions reached** = last event's `position` **+ 1** if it is a `char`, **its `position`** if it is
  an `edit`. "Last" = highest `event_id` within the session.
- **Order column = `event_id`**, never `timestamp` (integer ms ties under paste / key-repeat).
- **Net accuracy** = replay the session's events in `event_id` order, one slot per position, each
  `char` overwrites its slot; count slots **below positions reached** holding `1`, ÷ positions reached.
  Supersedes "÷ passage length" (a timed test never reaches the end of the passage).
- **Minutes:** timed → `summary.duration` (the limit; idle time counts, §1 "every pause counts");
  page → `MAX(timestamp)` ÷ 60000 (first key → last key).
- **`passage_length`** = bookmark only (with `passage_start`), not used by metrics.
  Must be stored in **characters**.
- **Open:** where computation lives — storage returns rows/counters, logic computes rates? (decide
  before first metrics code)

### 2026-12-30 — what v1.0 became
- **Commands are `test`, `stats` and `show`.** Supersedes `run` / `stats` in §1.
- **The whole passage is on screen, with no scrolling.** Supersedes the treadmill in §5.
  It repaints when the window is resized. Drawn with ANSI codes, not curses.
- **Both modes use one 200-word passage, without wrapping.** Supersedes §4. A timed test
  that reaches the end of the passage early can't be scored.
- **`main` holds the test state.** Supersedes §8, where `logic` owned it. Closes the open
  question from 10-08: `storage` returns facts, `logic` turns them into metrics.
- **The modules live in a package, `src/typing_test/`.** Supersedes the loose files in §8.
- **`summary` has an `end_reason` column:** `limit`, `completed` or `quit`.
- **Abandoned page tests** are scored by `show` but left out of the averages in `stats`.
- **`passage_start` and `passage_length` are counted in words.** Supersedes "characters" (10-08).
- **Net WPM stops at 0.**
- **Data lives in the user's data folder** (`$XDG_DATA_HOME` or `~/.local/share`), not the project.
- **Coverage leaves out `main`, `capture`, `terminal` and `logging_setup`:** the first three
  need a real terminal, the last is only configuration.

### Planned for v2
- Score a timed test that finishes the passage early.
- Throw away keys pressed after the time runs out.
- Wrap lines at spaces instead of in the middle of words.

### Parked (with gates)
- **Paste & key-repeat flooding** poison timing data (held key → 143 events in 10 s). Gate: before metrics display.
- **Abandoned page tests** (Ctrl-C partway) — show in metrics or not? Gate: metrics display.
- **Batched inserts** (one connection, one commit, flushed in `finally`); decide keep-partial vs
  discard on crash. Gate: v2, or if input lags.
- **`passage_length` stored in words, not characters.** Gate: next `text_generator` touch.
- **Rename `timestamps` / `timestamps_value`** (one ms offset, one raw reading). Gate: next touch.
- **CHECK constraints** on `event_type` and `mode`. Gate: next schema change.