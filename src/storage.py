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


if __name__ == "__main__":
    db_init()
