# sqlbench

[![Tests](https://github.com/Kennedy531/sqlbench/actions/workflows/tests.yml/badge.svg)](https://github.com/Kennedy531/sqlbench/actions/workflows/tests.yml)

Ask a database a question in plain English, let a language model write the SQL, then run it and check the answer against a known correct one.

The interesting part isn't generating SQL. It's knowing how often the SQL is right. sqlbench runs questions from the [Spider](https://huggingface.co/datasets/xlangai/spider) benchmark and compares the rows that come back, not the text of the query.

## How it works

1. `schema.py` reads the table definitions from the SQLite database.
2. `generate.py` sends the schema and the question to a model: Claude Haiku through the Anthropic API, or Qwen 2.5 7B running locally in Ollama.
3. `execute.py` runs both the model's query and the reference query. The database is opened read-only and a query that takes longer than 10 seconds is stopped, because the SQL was written by a model.
4. `scoring.py` compares the rows. Column order never matters, and row order only matters when the reference query sorts.

`benchmark.py` ties these together. `app.py` puts it behind a small FastAPI service, built as a Docker image for Azure Container Apps, with OpenTelemetry timings for the model call and the queries.

## Results

The saved run in [`results.jsonl`](results.jsonl) gets **44 of the first 50 validation questions right (88%)**. Those 50 questions cover only two databases, so read it as a smoke test and not as a Spider score.

`ci_benchmark.py` is the fairer check: 50 questions sampled across the whole validation set with a fixed seed. It runs as a manual GitHub Actions job, because every run is 50 paid model calls, and it fails below 70%.

The six misses:

- **Clearly wrong (3):** `UNION` where the question needed `INTERSECT`, an average calculated where the table already had an `average` column, and an alias with a dot in it that SQLite rejects.
- **Debatable (3):** a `LEFT JOIN` that also lists stadiums with no concerts, and two uses of `DISTINCT` where the reference keeps duplicates.

The first version of the scorer said 41. It marked an answer wrong when the columns came back in another order, and when both queries correctly returned nothing. Three good answers were lost that way, which is why the scoring now has its own tests.

## Run it

Needs Python 3.11.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python download.py                 # about 100 MB of Spider databases

export LLM_BACKEND=anthropic       # leave out to use Ollama on localhost
                                   # ANTHROPIC_MODEL or OLLAMA_MODEL picks another model
export ANTHROPIC_API_KEY=...
python run.py                      # first 50 questions, overwrites results.jsonl
python analyze.py                  # prints the misses
python ci_benchmark.py             # 50 sampled questions
```

The tests need no database download and no API key:

```bash
pip install -r requirements-dev.txt
pytest
```

## Build log

[`docs/logs.md`](docs/logs.md) has what broke on the way to Azure and how I found each cause, including a container that crashed 883 times without printing a single line.
