"""SQLite: connection, schema creation, CRUD, and two tables summary and events"""

import sqlite3
from contextlib import closing
import logging
from typing_test import filepath
from typing import Any

logger = logging.getLogger(__name__)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(filepath.DB_PATH)
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def db_init() -> None:
    sql_statement = """ CREATE TABLE IF NOT EXISTS summary(
    session_id INTEGER PRIMARY KEY,
    started_at TEXT NOT NULL,
    mode TEXT NOT NULL,
    duration INTEGER NOT NULL,
    passage_start INTEGER NOT NULL,
    passage_length INTEGER NOT NULL,
    end_reason TEXT);
    CREATE TABLE IF NOT EXISTS events(
    event_id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    position INTEGER NOT NULL,
    key_pressed TEXT NOT NULL,
    event_type TEXT NOT NULL,
    correct INTEGER,
    timestamp INTEGER NOT NULL,
    FOREIGN KEY(session_id) REFERENCES summary(session_id)
    );"""
    try:

        with closing(get_connection()) as conn:
            cursor = conn.cursor()

            cursor.executescript(sql_statement)

            conn.commit()
    except sqlite3.Error:
        logger.exception("db_init: creating tables failed")
        raise


def insert_summary(
    started_at: str,
    mode: str,
    duration: int,
    passage_start: int,
    passage_length: int,
    end_reason: str | None = None,
) -> int | None:
    try:
        with closing(get_connection()) as conn:
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO summary(started_at,mode,duration,passage_start,passage_length,end_reason) VALUES(?,?,?,?,?,?)",
                (started_at, mode, duration, passage_start, passage_length, end_reason),
            )
            summary_session_id = cursor.lastrowid

            conn.commit()

            return summary_session_id

    except sqlite3.Error:
        logger.exception("insert_summary: didn't insert anything")
        raise


def insert_event(
    session_id: int,
    position: int,
    key_pressed: str,
    event_type: str,
    correct: int | None,
    timestamp: int,
) -> None:
    try:
        with closing(get_connection()) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO events(session_id,position,key_pressed,event_type,correct,timestamp) VALUES(?,?,?,?,?,?)",
                (session_id, position, key_pressed, event_type, correct, timestamp),
            )
            conn.commit()

    except sqlite3.Error:
        logger.exception("insert_event: didn't insert anything")
        raise


def update_duration(session_id: int, duration: int) -> bool:
    try:

        with closing(get_connection()) as conn:
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE summary SET duration=? WHERE session_id=?",
                (duration, session_id),
            )
            if cursor.rowcount == 0:
                conn.rollback()
                return False
            else:
                conn.commit()
                return True
    except sqlite3.Error:
        logger.exception("update_duration: didn't able to update")
        raise


def update_end_reason(session_id: int, end_reason: str | None) -> bool:

    try:

        with closing(get_connection()) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE summary SET end_reason=? WHERE session_id=?",
                (end_reason, session_id),
            )

            if cursor.rowcount == 0:
                conn.rollback()
                return False
            else:
                conn.commit()
                return True
    except sqlite3.Error:
        logger.exception("update_end_reason: didn't able to update")
        raise


def facts(
    session_id: int | None = None,
) -> dict[str, Any] | None:
    """Return the raw counts for one session, or None if there is no data.

    With no session_id, the latest session is used.

    Only the last character typed at each position counts, so a mistake
    that was corrected is not an error. Positions that were backspaced and
    never retyped are skipped, because they are no longer on screen.
    """
    try:
        with closing(get_connection()) as conn:
            cur = conn.cursor()
            data = {}
            data["session_id"] = session_id
            if session_id is None:
                cur.execute("SELECT MAX(session_id) FROM summary")
                session_id = cur.fetchone()[0]
                data["session_id"] = session_id

            if session_id is None:
                return None

            cur.execute(
                "SELECT mode,end_reason,duration FROM summary WHERE session_id=?",
                (session_id,),
            )
            summary_data = cur.fetchone()
            if summary_data is None:
                return None
            data["mode"], data["end_reason"], data["summary_duration"] = summary_data

            cur.execute(
                "SELECT MAX(timestamp) FROM events WHERE session_id=?", (session_id,)
            )
            duration_ms = cur.fetchone()[0]
            data["duration_ms"] = duration_ms

            if duration_ms is None:
                return None

            cur.execute(
                "SELECT COUNT(*) FROM events WHERE session_id=? AND event_type=?",
                (session_id, "char"),
            )

            total_keystroke = cur.fetchone()[0]
            data["total_keystroke"] = total_keystroke

            cur.execute(
                "SELECT position,MAX(event_id) FROM events WHERE session_id=? AND event_type=? GROUP BY position",
                (session_id, "char"),
            )
            positional_row = cur.fetchall()

            cur.execute(
                "SELECT position,event_type FROM events WHERE session_id=?  ORDER BY event_id DESC LIMIT 1 ",
                (session_id,),
            )

            position_data = cur.fetchone()

            position_reach, event_type = position_data
            if event_type == "char":
                position_reach += 1
            data["position_reach"] = position_reach

            total_correct_key = 0
            incorrect_key = 0
            for position, row in positional_row:

                cur.execute(
                    "SELECT  correct FROM events WHERE session_id=? AND position=? AND event_id=?",
                    (session_id, position, row),
                )
                correct = cur.fetchone()[0]
                if position < position_reach:
                    if correct == 1:
                        total_correct_key += 1

                    elif correct == 0:
                        incorrect_key += 1

            data["total_correct_key"] = total_correct_key
            data["incorrect_key"] = incorrect_key
            cur.execute(
                "SELECT COUNT(*) FROM events WHERE session_id=? AND correct=?",
                (session_id, 1),
            )

            correct_keystroke = cur.fetchone()[0]
            data["correct_keystroke"] = correct_keystroke

        return data

    except sqlite3.Error:
        logger.exception("facts: didn't give anything")
        raise


def get_session_ids() -> list[int]:
    try:

        with closing(get_connection()) as conn:
            cur = conn.cursor()
            cur.execute("SELECT session_id FROM summary ORDER BY session_id")

            sids = cur.fetchall()
            session_ids = [row[0] for row in sids]

        return session_ids
    except sqlite3.Error:
        logger.exception("get_session_ids:didn't get any sid")
        raise
