"""Run the first N validation questions and save the results: python run.py [N]"""
import sys

import benchmark

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    questions = benchmark.load_questions()
    results = benchmark.run([questions[i] for i in range(min(n, len(questions)))])
    benchmark.save(results)
    benchmark.report(results)
