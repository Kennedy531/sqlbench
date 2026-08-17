from datasets import load_dataset
from schema import get_schema
from generate import generate_sql
from execute import run_query

ds = load_dataset("xlangai/spider", split="validation")
example = ds[0]

db_id = example["db_id"]
question = example["question"]
gold_sql = example["query"]

db_path = f"data/spider/database/{db_id}/{db_id}.sqlite"
schema = get_schema(db_path)

pred_sql = generate_sql(schema, question)
print("question:", question)
print("gold SQL:", gold_sql)
print("predicted SQL:", pred_sql)

gold_rows, gold_err = run_query(db_path, gold_sql)
pred_rows, pred_err = run_query(db_path, pred_sql)

print("gold result:", gold_rows, "error:", gold_err)
print("predicted result:", pred_rows, "error:", pred_err)

print("MATCH:", sorted(gold_rows) == sorted(pred_rows) if gold_rows and pred_rows else False)