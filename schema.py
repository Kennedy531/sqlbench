import sqlite3
from pathlib import Path


def get_schema(db_path):
    """The CREATE TABLE statements of a database, as one string."""
    con = sqlite3.connect(f"{Path(db_path).resolve().as_uri()}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
    finally:
        con.close()
    return "\n".join(sql for (sql,) in rows if sql)
