import json

failures = []
with open("results.jsonl") as f:
    for line in f:
        r = json.loads(line)
        if not r["match"]:
            failures.append(r)

print(f"{len(failures)} failures out of 50\n")

for r in failures:
    print("Q:", r["question"])
    print("GOLD:", r["gold_sql"])
    print("PRED:", r["pred_sql"])
    if r["pred_error"]:
        print("ERROR:", r["pred_error"])
    print("---")