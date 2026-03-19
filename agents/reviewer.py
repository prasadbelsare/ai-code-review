import ollama
import json
from pydantic import BaseModel

# Define the shape of one issue
class Issue(BaseModel):
    severity: str       # "HIGH", "MEDIUM", or "LOW"
    filename: str       # e.g. "main.py"
    line: int           # line number
    message: str        # what the problem is
    suggestion: str     # how to fix it

# Define the shape of the full review
class ReviewResult(BaseModel):
    issues: list[Issue]
    summary: str

def review_code(code: str, filename: str = "main.py") -> ReviewResult:
    prompt = f"""
You are a code reviewer. Analyze the code below and return a JSON object only.
No explanation, no markdown, just raw JSON.

The JSON must follow this exact structure:
{{
  "issues": [
    {{
      "severity": "HIGH" or "MEDIUM" or "LOW",
      "filename": "{filename}",
      "line": <line number as integer>,
      "message": "<what the problem is>",
      "suggestion": "<how to fix it>",
    }}
  ],
  "summary": "<one sentence summary>"
}}

Code to review:
{code}
"""

    response = ollama.chat(
    model="llama3.2",
    messages=[{"role": "user", "content": prompt}],
    options={"num_predict": 1024})

    raw = response["message"]["content"]

    # Strip markdown code blocks if model wraps in ```json ... ```
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    raw = raw.strip()

    # Fix truncated JSON by closing any open braces
    open_braces = raw.count("{") - raw.count("}")
    open_brackets = raw.count("[") - raw.count("]")
    raw += "]" * open_brackets
    raw += "}" * open_braces

    data = json.loads(raw)
    return ReviewResult(**data)