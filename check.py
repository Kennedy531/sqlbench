from datasets import load_dataset
import sqlite3, os

ds = load_dataset("xlangai/spider", split="validation")
example = ds[0]
print("question:", example["question"])
print("gold SQL:", example["query"])
print("db_id:", example["db_id"])

# adjust this path once you see the real layout from `find`
db_path = f"data/spider/database/{example['db_id']}/{example['db_id']}.sqlite"
print("looking for:", db_path, "-- exists:", os.path.exists(db_path))

if os.path.exists(db_path):
    con = sqlite3.connect(db_path)
    rows = con.execute(example["query"]).fetchall()
    print("result:", rows)