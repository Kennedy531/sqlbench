import sqlite3

def run_query(db_path, sql):
    con = sqlite3.connect(db_path)
    try:
        rows = con.execute(sql).fetchall()
        return rows, None
    except Exception as e:
        return None, str(e)
    finally:
        con.close()