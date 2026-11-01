"""Storage layer (SQLite)."""
import sqlite3, os, time

DB_PATH = os.environ.get("JOBOT_DB", "jobbot.db")

def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def init():
    c = conn()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        portal TEXT, job_url TEXT UNIQUE, title TEXT, company TEXT,
        status TEXT, applied_at REAL, notes TEXT
    );
    CREATE TABLE IF NOT EXISTS daily_counts (
        portal TEXT, day TEXT, count INTEGER, PRIMARY KEY(portal, day)
    );
    """)
    c.commit(); c.close()

def record(portal, job_url, title, company, status, notes=""):
    c = conn()
    c.execute("""INSERT INTO applications (portal,job_url,title,company,status,applied_at,notes)
        VALUES (?,?,?,?,?,?,?) ON CONFLICT(job_url) DO UPDATE SET status=excluded.status, notes=excluded.notes""",
        (portal, job_url, title, company, status, time.time(), notes))
    c.commit(); c.close()

def list_apps(limit=200):
    c = conn()
    rows = c.execute("SELECT * FROM applications ORDER BY applied_at DESC LIMIT ?", (limit,)).fetchall()
    c.close()
    return [dict(r) for r in rows]

def daily_count(portal):
    import datetime
    day = datetime.date.today().isoformat()
    c = conn()
    r = c.execute("SELECT count FROM daily_counts WHERE portal=? AND day=?", (portal, day)).fetchone()
    c.close()
    return r["count"] if r else 0

def bump_daily(portal):
    import datetime
    day = datetime.date.today().isoformat()
    c = conn()
    c.execute("""INSERT INTO daily_counts (portal,day,count) VALUES (?,?,1)
        ON CONFLICT(portal,day) DO UPDATE SET count=count+1""", (portal, day))
    c.commit(); c.close()
    return daily_count(portal)
