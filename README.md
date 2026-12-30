# sqlbench

Ask a database a question in plain English, let a language model write the SQL, then run it and check the answer against a known correct one.

The interesting part isn't generating SQL. It's knowing how often the SQL is right. sqlbench runs questions from the [Spider](https://huggingface.co/datasets/xlangai/spider) benchmark and compares the rows that come back, not the text of the query.

## How it works

1. `schema.py` reads the table definitions from the SQLite database.
2. `generate.py` sends the schema and the question to a model: Claude Haiku through the Anthropic API, or Qwen 2.5 7B running locally in Ollama.
3. `execute.py` runs both the model's query and the reference query.
4. The result counts as correct when both return the same rows, in any order.

`app.py` puts this behind a small FastAPI service, built as a Docker image and deployed to Azure Container Apps, with OpenTelemetry timings for the model call and the queries.

## Results

The saved run in [`results.jsonl`](results.jsonl) gets **41 of the first 50 validation questions right (82%)**. Those 50 questions cover only two databases, so read it as a smoke test and not as a Spider score. (The file also holds six repeated questions from later test calls.)

`ci_benchmark.py` is the fairer check: 50 questions sampled across the whole validation set with a fixed seed. GitHub Actions runs it on every push and fails the build below 70%.

What the nine misses look like:

- **Really wrong:** `UNION` where the question needed `INTERSECT`, an average calculated where the table already had an `average` column, and an alias with a dot in it that SQLite rejects.
- **Debatable:** a `LEFT JOIN` that also lists stadiums with no concerts, or `DISTINCT` where the reference keeps duplicates.
- **The scorer's fault:** the right columns in a different order, and two cases where both queries correctly return nothing. The scorer counts an empty result as a miss.

So the scorer is stricter than it should be, and that is the next thing to fix.

## Run it

Needs Python 3.11.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python download.py                 # about 100 MB of Spider databases

export LLM_BACKEND=anthropic       # leave out to use Ollama on localhost
export ANTHROPIC_API_KEY=...
python run.py                      # first 50 questions, writes results.jsonl
python analyze.py                  # prints the misses
python ci_benchmark.py             # 50 sampled questions
```

## Build log

[`docs/logs.md`](docs/logs.md) has what broke on the way to Azure and how I found each cause, including a container that crashed 883 times without printing a single line.
