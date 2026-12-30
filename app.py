import os

from fastapi import FastAPI, Query
from opentelemetry import trace

import benchmark

# Telemetry is optional, so the service also starts on a laptop without Azure.
if os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING"):
    from azure.monitor.opentelemetry import configure_azure_monitor
    configure_azure_monitor()

tracer = trace.get_tracer(__name__)
app = FastAPI(title="sqlbench")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/run-benchmark")
def run_benchmark(n: int = Query(5, ge=1, le=50)):
    """Score the first n questions. Capped at 50 because every question is a paid model call."""
    questions = benchmark.load_questions()
    results = benchmark.run([questions[i] for i in range(n)], span=tracer.start_as_current_span)
    return {
        "n": n,
        "correct": sum(r["match"] for r in results),
        "accuracy": round(benchmark.accuracy(results), 3),
        "results": results,
    }
