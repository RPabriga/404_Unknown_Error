"""database.py - SQLite connection, schema and transaction handling."""
import sqlite3
from contextlib import contextmanager

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS authors (
    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    earnings  REAL    NOT NULL DEFAULT 0 CHECK (earnings >= 0)
);

CREATE TABLE IF NOT EXISTS works (
    work_id   INTEGER PRIMARY KEY AUTOINCREMENT,   -- AUTOINCREMENT: an ID is never reused
    author_id INTEGER NOT NULL REFERENCES authors(author_id),
    title     TEXT    NOT NULL CHECK (length(trim(title)) > 0),
    genre     TEXT    NOT NULL,
    format    TEXT    NOT NULL,
    featured  INTEGER NOT NULL DEFAULT 0 CHECK (featured IN (0, 1)),
    sold      INTEGER NOT NULL DEFAULT 0 CHECK (sold >= 0)
);

CREATE TABLE IF NOT EXISTS merch_items (
    merch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_id  INTEGER NOT NULL REFERENCES works(work_id) ON DELETE CASCADE,
    name     TEXT    NOT NULL,
    price    REAL    NOT NULL CHECK (price > 0)
);

CREATE TABLE IF NOT EXISTS receipts (
    receipt_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    receipt_type  TEXT NOT NULL,
    description   TEXT NOT NULL,
    total         REAL,
    cash_paid     REAL,
    change_amount REAL,
    discount      REAL,
    created_at    TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS revenue (
    category TEXT PRIMARY KEY
             CHECK (category IN ('publishing', 'merch_setup', 'commission', 'shipping')),
    amount   REAL NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO revenue (category) VALUES
    ('publishing'), ('merch_setup'), ('commission'), ('shipping');
"""


class DatabaseError(Exception):
    """A database problem, shown to the user as a message instead of a crash."""


class Database:
    def __init__(self, path=config.DB_FILE):
        try:
            self.conn = sqlite3.connect(path)
            self.conn.row_factory = sqlite3.Row          # columns can be read by name
            self.conn.execute("PRAGMA foreign_keys = ON")  # SQLite ignores foreign keys by default
            self.conn.executescript(SCHEMA)
        except sqlite3.Error as error:
            raise DatabaseError(f"Could not open the database: {error}") from error

    @contextmanager
    def transaction(self):
        """commit() when the block succeeds, rollback() when anything fails,
        so a half-finished sale or publish is never saved."""
        try:
            yield self.conn
            self.conn.commit()
        except sqlite3.Error as error:
            self.conn.rollback()
            raise DatabaseError(f"Database error, nothing was saved: {error}") from error
        except Exception:
            self.conn.rollback()
            raise

    def query(self, sql, params=()):
        try:
            return self.conn.execute(sql, params).fetchall()
        except sqlite3.Error as error:
            raise DatabaseError(f"Could not read the database: {error}") from error

    def close(self):
        self.conn.close()