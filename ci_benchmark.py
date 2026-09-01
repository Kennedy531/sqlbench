import os
import random
import sys

from datasets import load_dataset

from schema import get_schema
from generate import generate_sql
from execute import run_query

SAMPLE_SIZE = 50
SEED = 42
THRESHOLD = float(os.environ.get("ACCURACY_THRESHOLD", "0.0"))

ds = load_dataset("xlangai/spider", split="validation")

random.seed(SEED)
indices = random.sample(range(len(ds)), SAMPLE_SIZE)

correct = 0
for count, i in enumerate(indices, start=1):
    example = ds[i]
    db_id = example["db_id"]
    db_path = f"data/spider/database/{db_id}/{db_id}.sqlite"

    schema = get_schema(db_path)
    pred_sql = generate_sql(schema, example["question"])

    gold_rows, _ = run_query(db_path, example["query"])
    pred_rows, pred_err = run_query(db_path, pred_sql)

    match = bool(gold_rows) and bool(pred_rows) and sorted(gold_rows) == sorted(pred_rows)
    correct += match
    print(f"[{count}/{SAMPLE_SIZE}] {db_id} match={match}")

accuracy = correct / SAMPLE_SIZE
print(f"\nAccuracy: {correct}/{SAMPLE_SIZE} ({accuracy*100:.1f}%)")

if accuracy < THRESHOLD:
    print(f"FAIL: below threshold {THRESHOLD*100:.1f}%")
    sys.exit(1)

print("PASS")