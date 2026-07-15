"""
backend/db.py
Database connection management using Flask's application context (g).
"""
import sqlite3
import os
from flask import g

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'papers.db')


def get_db():
    """Return the per-request SQLite connection, opening it if needed."""
    if 'db' not in g:
        g.db = sqlite3.connect(os.path.abspath(DB_PATH))
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(exc=None):
    """Tear down the per-request connection."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def query(sql: str, params: tuple = ()) -> list[dict]:
    """Execute a SELECT and return all rows as plain dicts."""
    rows = get_db().execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def query_one(sql: str, params: tuple = ()):
    """Execute a SELECT and return a single row as a dict, or None."""
    row = get_db().execute(sql, params).fetchone()
    return dict(row) if row else None


def scalar(sql: str, params: tuple = ()):
    """Execute a SELECT and return the first column of the first row."""
    row = get_db().execute(sql, params).fetchone()
    return row[0] if row else None
