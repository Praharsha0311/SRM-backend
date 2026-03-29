import requests
from app.config import GROQ_API_KEY
from app.services.prompt_manager import get_classifier_prompt

URL = "https://api.groq.com/openai/v1/chat/completions"


def override_rules(query: str):
    q = query.lower()

    if "vs" in q and len(q.split()) <= 4:
        return "moderate"

    return None


import json

def dynamic_override(query: str):
    try:
        with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()

        q = query.lower().strip()

        for line in reversed(lines):
            try:
                data = json.loads(line)

                logged_query = data.get("query", "").lower().strip()

                # ✅ EXACT MATCH
                if q == logged_query:

                    # 🔥 THIS IS THE REAL FIX
                    forced = data.get("forced_complexity")

                    if forced:
                        print("🔥 FORCED COMPLEXITY:", forced)
                        return forced

            except:
                continue

    except Exception as e:
        print("Override error:", e)

    return None

def classify_query(query: str) -> str:
    dynamic = dynamic_override(query)
    if dynamic:
        print("🧠 Learned override:", dynamic)
        return dynamic

    # THEN static rules
    override = override_rules(query)
    if override:
        return override
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    base_prompt = get_classifier_prompt()

    final_prompt = f"""
{base_prompt}

Query: {query}
"""

    data = {
        "model": "llama-3.1-8b-instant",  # cheap classifier
        "messages": [
            {"role": "user", "content": final_prompt}
        ],
        "temperature": 0
    }

    res = requests.post(URL, headers=headers, json=data)

    if res.status_code != 200:
        return "moderate"

    output = res.json()["choices"][0]["message"]["content"].strip().lower()

    if output not in ["simple", "moderate", "advanced", "complex"]:
        return "moderate"

    return output

import os
import json

FEEDBACK_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "prompts",
    "feedback_log.txt"
)
