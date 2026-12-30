import sqlite3

import pytest

import benchmark
from execute import run_query
from generate import clean_sql
from schema import get_schema
from scoring import is_ordered, same_result


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "shop #1.sqlite"
    con = sqlite3.connect(path)
    con.executescript("CREATE TABLE item (name TEXT, price INT); INSERT INTO item VALUES ('pen', 2), ('mug', 9);")
    con.close()
    return path


@pytest.mark.parametrize("expected, actual, ordered, match", [
    ([(1,), (2,)], [(2,), (1,)], False, True),        # row order is free
    ([(1,), (2,)], [(2,), (1,)], True, False),        # unless the question asks for an order
    ([("a", 1)], [(1, "a")], False, True),            # column order is free
    ([(1, 2), (3, 4)], [(2, 1), (3, 4)], False, False),  # but the same for every row
    ([], [], False, True),                            # nothing is a valid answer
    ([], None, False, False),                         # a failed query is not
    ([(1,)], [(1,), (1,)], False, False),             # duplicates count
    ([(None,), (1,)], [(1,), (None,)], False, True),  # NULLs don't break the comparison
    ([(1,)], [(1, 2)], False, False),                 # extra column
])
def test_same_result(expected, actual, ordered, match):
    assert same_result(expected, actual, ordered) is match


def test_is_ordered_looks_at_the_outer_query_only():
    assert is_ordered("SELECT name FROM t ORDER  BY name")
    assert not is_ordered("SELECT * FROM (SELECT name FROM t ORDER BY name)")


def test_run_query_cannot_change_the_database(db):
    rows, error = run_query(db, "DELETE FROM item")
    assert rows is None and "readonly" in error
    assert run_query(db, "SELECT count(*) FROM item") == ([(2,)], None)


def test_run_query_stops_a_runaway_query(db):
    endless = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT count(*) FROM n"
    rows, error = run_query(db, endless, max_seconds=0.1)
    assert rows is None and "interrupted" in error


def test_run_query_reports_bad_sql_and_missing_files(db, tmp_path):
    assert run_query(db, "SELEC 1")[1]
    assert run_query(tmp_path / "nope.sqlite", "SELECT 1")[1]


@pytest.mark.parametrize("raw", [
    "SELECT 1", "SQL: SELECT 1", "```sql\nSELECT 1\n```", "Here you go:\n```\nSELECT 1\n```\nHope that helps",
])
def test_clean_sql(raw):
    assert clean_sql(raw) == "SELECT 1"


def test_evaluate_scores_a_question(db, monkeypatch):
    monkeypatch.setattr(benchmark, "database_path", lambda db_id: db)
    monkeypatch.setattr(benchmark, "generate_sql", lambda schema, question: "SELECT price, name FROM item")
    assert "CREATE TABLE item" in get_schema(db)
    result = benchmark.evaluate({"db_id": "shop", "question": "What is for sale?", "query": "SELECT name, price FROM item"})
    assert result["match"] and result["pred_error"] is None
