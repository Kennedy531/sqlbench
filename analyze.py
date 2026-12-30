"""Print the questions a run got wrong: python analyze.py [results.jsonl]"""
import json
import sys

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "results.jsonl"
    with open(path) as f:
        results = [json.loads(line) for line in f if line.strip()]
    misses = [r for r in results if not r["match"]]

    print(f"{len(misses)} misses out of {len(results)}\n")
    for r in misses:
        print("Q:   ", r["question"])
        print("GOLD:", r["gold_sql"])
        print("PRED:", r["pred_sql"])
        if r["pred_error"]:
            print("ERROR:", r["pred_error"])
        print("---")
