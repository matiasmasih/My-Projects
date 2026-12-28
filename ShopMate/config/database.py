"""
ShopMate - Database Connection Layer
Uses MariaDB Connector/Python with parameterized queries.
"""
import mariadb
from flask import current_app, g


def get_db():
    """
    Get (or create) a database connection for the current request.
    Stored on Flask's 'g' object so it is reused within one request.
    """
    if "db" not in g:
        cfg = current_app.config
        try:
            g.db = mariadb.connect(
                host=cfg["DB_HOST"],
                port=cfg["DB_PORT"],
                user=cfg["DB_USER"],
                password=cfg["DB_PASSWORD"],
                database=cfg["DB_NAME"],
                autocommit=False,
            )
        except mariadb.Error as e:
            current_app.logger.error(f"DB connection failed: {e}")
            raise
    return g.db


def close_db(exception=None):
    """Close the DB connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        try:
            db.close()
        except mariadb.Error:
            pass


def query_one(sql, params=()):
    """Run a SELECT and return the first row as a dict, or None."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchone()
    finally:
        cur.close()


def query_all(sql, params=()):
    """Run a SELECT and return all rows as a list of dicts."""
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close()


def execute(sql, params=()):
    """Run INSERT/UPDATE/DELETE. Returns lastrowid (or 0)."""
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    except mariadb.Error:
        conn.rollback()
        raise
    finally:
        cur.close()


def init_app(app):
    """Register teardown handler with the Flask app."""
    app.teardown_appcontext(close_db)
