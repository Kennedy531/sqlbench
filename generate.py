import os
import re
from functools import lru_cache

import requests
from anthropic import Anthropic

LLM_BACKEND = os.environ.get("LLM_BACKEND", "ollama")
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")

PROMPT = """Given this database schema:
{schema}

Write a SQLite query to answer this question. Return ONLY the SQL, no explanation, no markdown formatting.

Question: {question}
SQL:"""


@lru_cache(maxsize=1)
def anthropic_client():
    return Anthropic()


def generate_sql(schema, question):
    prompt = PROMPT.format(schema=schema, question=question)
    ask = ask_anthropic if LLM_BACKEND == "anthropic" else ask_ollama
    return clean_sql(ask(prompt))


def ask_anthropic(prompt):
    response = anthropic_client().messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    # Newer models can put a thinking block before the text, so pick blocks by type.
    return "".join(block.text for block in response.content if block.type == "text")


def ask_ollama(prompt):
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["response"]


def clean_sql(raw):
    """Take the SQL out of a reply that may wrap it in a code fence or a label."""
    fenced = re.search(r"```(?:sql|sqlite)?\s*(.*?)```", raw, flags=re.IGNORECASE | re.DOTALL)
    text = fenced.group(1) if fenced else raw
    return re.sub(r"^\s*SQL:\s*", "", text, flags=re.IGNORECASE).strip()
