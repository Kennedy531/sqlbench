from fastapi import FastAPI, HTTPException
from datasets import load_dataset
from schema import get_schema
from generate import generate_sql
from execute import run_query
import json
import time 
from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace

configure_azure_monitor()
tracer = trace.get_tracer(__name__)

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/run-benchmark")
def run_benchmark(n: int = 5):
    if n < 1 or n > 50:
        raise HTTPException(status_code=400, detail="n must be between 1 and 50")
    ds = load_dataset("xlangai/spider", split="validation")

    results = []
    for i in range(n):
        example = ds[i]
        db_id = example["db_id"]
        question = example["question"]
        gold_sql = example["query"]
        db_path = f"data/spider/database/{db_id}/{db_id}.sqlite"

        schema = get_schema(db_path)

        with tracer.start_as_current_span("generate_sql") as span:
            span.set_attribute("db_id", db_id)
            pred_sql = generate_sql(schema, question)

        with tracer.start_as_current_span("execute_queries"):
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

        print(f"[{i+1}/{n}] match={match}")

    with open("results.jsonl", "a") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")

    correct = sum(r["match"] for r in results)
    accuracy = correct / n if n else 0
    print(f"\nAccuracy: {correct}/{n} ({accuracy*100:.1f}%)")

    return {
        "n": n,
        "correct": correct,
        "accuracy": round(accuracy, 3),
        "results": results,
    }