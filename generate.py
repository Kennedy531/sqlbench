import re

import requests

def generate_sql(schema, question):
    prompt = f"""Given this database schema:
{schema}

Write a SQLite query to answer this question. Return ONLY the SQL, no explanation, no markdown formatting.

Question: {question}
SQL:"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:7b",
            "prompt": prompt,
            "stream": False,
        },
    )
    raw = response.json()["response"]
    return clean_sql(raw)

def clean_sql(raw):
    text = raw.strip()
    text = re.sub(r"```sql", "", text, flags=re.IGNORECASE)
    text = text.replace("```", "")
    text = re.sub(r"^\s*SQL:\s*", "", text, flags=re.IGNORECASE)
    return text.strip()