"""SQLite storage for parsed records and the monthly summary query."""
import os
import sqlite3

DB_PATH = os.getenv("KHARVO_DB", "kharvo.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, amount TEXT, direction TEXT, merchant TEXT,
            category TEXT, payment_method TEXT, source TEXT, needs_review INTEGER)"""
    )
    return conn


def save(records):
    with connect() as conn:
        conn.executemany(
            "INSERT INTO records (date, amount, direction, merchant, category, payment_method, source, needs_review)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (r.date.isoformat() if r.date else None, str(r.amount), r.direction.value, r.merchant,
                 r.category.value, r.payment_method.value, r.source.value, int(r.needs_review))
                for r in records if r.is_transaction
            ],
        )


def summary(month):
    """Totals per category and direction for one month (YYYY-MM). Flagged records are excluded."""
    with connect() as conn:
        rows = conn.execute(
            "SELECT category, direction, SUM(CAST(amount AS REAL)), COUNT(*) FROM records"
            " WHERE date LIKE ? AND needs_review = 0 GROUP BY category, direction ORDER BY category",
            (month + "-%",),
        ).fetchall()
    return [
        {"category": c, "direction": d, "total": round(t, 2), "count": n} for c, d, t, n in rows
    ]
