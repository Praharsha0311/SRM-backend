import requests
from app.config import GROQ_API_KEY

URL = "https://api.groq.com/openai/v1/chat/completions"


# 🔥 STEP 1: SYSTEM PROMPT (controls response style)
def build_system_prompt(complexity: str):
    return f"""
You are an AI assistant.

Answer based on complexity:

- simple → short answer
- moderate → brief explanation
- advanced → structured answer
- complex → detailed answer

IMPORTANT:
If the user asks for a table or comparison:
- ALWAYS return a proper markdown table
- Use this format:

| Column1 | Column2 |
|---------|---------|
| Data1   | Data2   |

Do NOT use || symbols.
"""


# 🔥 STEP 2: MODEL CALL
def call_model(model: str, query: str, complexity: str):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    system_prompt = build_system_prompt(complexity)

    data = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": query
            }
        ]
    }

    res = requests.post(URL, headers=headers, json=data)

    # 🔍 DEBUG (optional)
    print("STATUS:", res.status_code)
    print("RAW:", res.text)

    if res.status_code != 200:
        raise Exception(res.text)

    # ✅ THIS IS THE LINE YOU ASKED ABOUT
    return res.json()["choices"][0]["message"]["content"]