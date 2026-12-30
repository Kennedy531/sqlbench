"""Decide whether two query results give the same answer."""
from collections import Counter
from itertools import permutations

# Trying every column order grows factorially, so very wide results are compared as they are.
MAX_COLUMNS_TO_REORDER = 6


def same_result(expected, actual, ordered=False):
    """True when both queries returned the same rows.

    Column order never matters. Row order matters only when `ordered` is set, for questions
    whose reference query sorts. `None` means the query failed, which is never a match; an
    empty list is a valid answer and matches another empty list.
    """
    if expected is None or actual is None:
        return False
    if len(expected) != len(actual):
        return False
    if not expected:
        return True

    width = len(expected[0])
    if len(actual[0]) != width:
        return False

    orders = permutations(range(width)) if width <= MAX_COLUMNS_TO_REORDER else [tuple(range(width))]
    collect = list if ordered else Counter
    target = collect(expected)
    return any(collect(tuple(row[i] for i in order) for row in actual) == target for order in orders)


def is_ordered(sql):
    """True when the outermost query sorts its rows."""
    depth, outer = 0, []
    for char in sql.lower():
        depth += (char == "(") - (char == ")")
        outer.append(char if depth == 0 else " ")
    return "order by" in " ".join("".join(outer).split())
