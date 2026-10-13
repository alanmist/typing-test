"""SQLite: connection, schema creation, CRUD, and two tables summary and events"""

import sqlite3
from contextlib import closing


def get_connection():
    conn = sqlite3.connect("database.db")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def db_init():
    sql_statement = """ CREATE TABLE IF NOT EXISTS summary(
    session_id INTEGER PRIMARY KEY,
    started_at TEXT NOT NULL,
    mode TEXT NOT NULL,
    duration INTEGER NOT NULL,
    passage_start INTEGER NOT NULL,
    passage_length INTEGER NOT NULL);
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

    with closing(get_connection()) as conn:
        cursor = conn.cursor()

        cursor.executescript(sql_statement)

        conn.commit()


def insert_summary(started_at, mode, duration, passage_start, passage_length):
    try:
        with closing(get_connection()) as conn:
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO summary(started_at,mode,duration,passage_start,passage_length) VALUES(?,?,?,?,?)",
                (started_at, mode, duration, passage_start, passage_length),
            )
            summary_session_id = cursor.lastrowid

            conn.commit()

            return summary_session_id
    except sqlite3.IntegrityError:
        raise
    except sqlite3.OperationalError as e:
        # this is the logger part
        raise


def insert_event(session_id, position, key_pressed, event_type, correct, timestamp):
    try:
        with closing(get_connection()) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO events(session_id,position,key_pressed,event_type,correct,timestamp) VALUES(?,?,?,?,?,?)",
                (session_id, position, key_pressed, event_type, correct, timestamp),
            )
            conn.commit()

    except sqlite3.IntegrityError:
        raise
    except sqlite3.OperationalError as e:
        # this is the logger part
        raise


def update_duration(session_id, duration):

    with closing(get_connection()) as conn:
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE summary SET duration=? WHERE session_id=?", (duration, session_id)
        )
        if cursor.rowcount == 0:
            conn.rollback()
            return False
        else:
            conn.commit()
            return True


def test_reading(
    session_id=None,
) -> tuple[int, float, int, int, int, float] | None:
    try:
        with closing(get_connection()) as conn:
            cur = conn.cursor()
            if session_id is None:
                cur.execute("SELECT MAX(session_id) FROM summary")
                session_id = cur.fetchone()[0]

            if session_id is None:

                return
            cur.execute(
                "SELECT mode,duration FROM summary WHERE session_id=?",
                (session_id,),
            )
            mode, summary_duration = cur.fetchone()

            cur.execute(
                "SELECT MAX(timestamp) FROM events WHERE session_id=?", (session_id,)
            )
            duration = cur.fetchone()[0]

            if mode == "timed":
                minutes = summary_duration / 60
            elif duration is None:
                return
            elif duration == 0:
                return
            else:
                minutes = duration / 60000
            cur.execute(
                "SELECT COUNT(*) FROM events WHERE session_id=? AND event_type=?",
                (session_id, "char"),
            )

            total_keystroke = cur.fetchone()[0]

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
            if position_data is None:
                return
            position_reach, event_type = position_data

            if event_type == "char":
                position_reach += 1
            if position_reach == 0:
                return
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

            cur.execute(
                "SELECT COUNT(*) FROM events WHERE session_id=? AND correct=?",
                (session_id, 1),
            )

            correct_keystroke = cur.fetchone()[0]

        raw_accuracy = (correct_keystroke / total_keystroke) * 100
        cpm = round(total_keystroke / minutes)
        raw_wpm = (total_keystroke / 5) / minutes
        net_accuracy = (total_correct_key / position_reach) * 100
        net_wpm = raw_wpm - (incorrect_key / minutes)

        return session_id, raw_accuracy, raw_wpm, cpm, net_wpm, net_accuracy

    except sqlite3.OperationalError:
        raise


if __name__ == "__main__":
    db_init()
    test_reading()
