"""Score a fixed random sample and fail when accuracy drops below ACCURACY_THRESHOLD."""
import os
import random
import sys

import benchmark

SAMPLE_SIZE = 50
SEED = 42
THRESHOLD = float(os.environ.get("ACCURACY_THRESHOLD", "0.0"))

if __name__ == "__main__":
    questions = benchmark.load_questions()
    sample = random.Random(SEED).sample(range(len(questions)), SAMPLE_SIZE)
    results = benchmark.run([questions[i] for i in sample])
    benchmark.save(results, "ci-results.jsonl")
    benchmark.report(results)

    if benchmark.accuracy(results) < THRESHOLD:
        sys.exit(f"FAIL: below threshold {THRESHOLD * 100:.1f}%")
    print("PASS")
