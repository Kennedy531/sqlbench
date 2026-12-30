import sqlite3
import time
from pathlib import Path

MAX_SECONDS = 10


def run_query(db_path, sql, max_seconds=MAX_SECONDS):
    """Run one query and return (rows, error); exactly one of the two is None.

    The SQL comes from a model, so the database is opened read-only and a query that
    runs too long is stopped.
    """
    con = None
    try:
        con = sqlite3.connect(f"{Path(db_path).resolve().as_uri()}?mode=ro", uri=True)
        deadline = time.monotonic() + max_seconds
        con.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)
        return con.execute(sql).fetchall(), None
    except (sqlite3.Error, sqlite3.Warning) as error:
        return None, str(error)
    finally:
        if con is not None:
            con.close()
