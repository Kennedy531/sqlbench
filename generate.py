import os
import re
import requests
from anthropic import Anthropic

LLM_BACKEND = os.environ.get("LLM_BACKEND", "ollama")
ANTHROPIC_CLIENT = Anthropic() if LLM_BACKEND == "anthropic" else None


def generate_sql(schema, question):
    prompt = f"""Given this database schema:
{schema}

Write a SQLite query to answer this question. Return ONLY the SQL, no explanation, no markdown formatting.

Question: {question}
SQL:"""

    if LLM_BACKEND == "anthropic":
        response = ANTHROPIC_CLIENT.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text
    else:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "qwen2.5:7b", "prompt": prompt, "stream": False},
            timeout=30,
        )
        response.raise_for_status()
        raw = response.json()["response"]

    return clean_sql(raw)


def clean_sql(raw):
    text = raw.strip()
    text = re.sub(r"```sql", "", text, flags=re.IGNORECASE)
    text = text.replace("```", "")
    text = re.sub(r"^\s*SQL:\s*", "", text, flags=re.IGNORECASE)
    return text.strip()