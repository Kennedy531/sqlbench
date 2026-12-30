"""The benchmark loop shared by the command line, the API and the GitHub Actions check."""
import json
from contextlib import nullcontext

from execute import run_query
from generate import generate_sql
from schema import get_schema
from scoring import is_ordered, same_result

DATASET = "xlangai/spider"


def load_questions():
    from datasets import load_dataset  # slow to import, and the unit tests don't need it
    return load_dataset(DATASET, split="validation")


def database_path(db_id):
    return f"data/spider/database/{db_id}/{db_id}.sqlite"


def evaluate(example, span=lambda name: nullcontext()):
    """Generate SQL for one question, run it next to the reference query and score it."""
    db_path = database_path(example["db_id"])
    gold_sql = example["query"]

    with span("generate_sql"):
        pred_sql = generate_sql(get_schema(db_path), example["question"])
    with span("execute_queries"):
        gold_rows, gold_error = run_query(db_path, gold_sql)
        pred_rows, pred_error = run_query(db_path, pred_sql)

    if gold_error:
        raise RuntimeError(f"Reference query failed on {example['db_id']}: {gold_error}")

    return {
        "question": example["question"],
        "db_id": example["db_id"],
        "gold_sql": gold_sql,
        "pred_sql": pred_sql,
        "match": same_result(gold_rows, pred_rows, ordered=is_ordered(gold_sql)),
        "pred_error": pred_error,
    }


def run(examples, span=lambda name: nullcontext()):
    results = []
    for number, example in enumerate(examples, start=1):
        result = evaluate(example, span)
        results.append(result)
        print(f"[{number}/{len(examples)}] {result['db_id']} match={result['match']}", flush=True)
    return results


def accuracy(results):
    return sum(r["match"] for r in results) / len(results) if results else 0.0


def report(results):
    correct = sum(r["match"] for r in results)
    print(f"\nAccuracy: {correct}/{len(results)} ({accuracy(results) * 100:.1f}%)")


def save(results, path="results.jsonl"):
    with open(path, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in results)
