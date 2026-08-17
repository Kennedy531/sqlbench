from datasets import load_dataset
from schema import get_schema
from generate import generate_sql
from execute import run_query
import json

ds = load_dataset("xlangai/spider", split="validation")

results = []
for i in range(50):
    example = ds[i]
    db_id = example["db_id"]
    question = example["question"]
    gold_sql = example["query"]
    db_path = f"data/spider/database/{db_id}/{db_id}.sqlite"

    schema = get_schema(db_path)
    pred_sql = generate_sql(schema, question)

    gold_rows, gold_err = run_query(db_path, gold_sql)
    pred_rows, pred_err = run_query(db_path, pred_sql)

    match = bool(gold_rows) and bool(pred_rows) and sorted(gold_rows) == sorted(pred_rows)

    results.append({
        "question": question,
        "db_id": db_id,
        "gold_sql": gold_sql,
        "pred_sql": pred_sql,
        "match": match,
        "pred_error": pred_err,
    })

    print(f"[{i+1}/50] match={match}")

with open("results.jsonl", "w") as f:
    for r in results:
        f.write(json.dumps(r) + "\n")

correct = sum(r["match"] for r in results)
print(f"\nAccuracy: {correct}/50 ({correct/50*100:.1f}%)")