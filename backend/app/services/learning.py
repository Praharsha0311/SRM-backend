import os
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)

PROMPT_FILE = os.path.join(BASE_DIR, "..", "prompts", "classifier_prompt.txt")
HISTORY_FILE = os.path.join(BASE_DIR, "..", "prompts", "prompt_history.txt")


def update_prompt_from_feedback(data: dict):
    """
    Simple learning logic:
    - If dislike → adjust classification rule
    """

    feedback = data.get("feedback")
    query = data.get("query", "").lower()
    complexity = data.get("complexity")

    # Only learn from negative feedback
    if feedback != "dislike":
        return

    new_rule = None

    # 🔥 RULE GENERATION LOGIC
    if "why" in query or "how" in query:
        new_rule = "Treat 'why' and 'how' queries as moderate unless very complex."

    elif len(query.split()) < 5:
        new_rule = "Short queries (<5 words) should be classified as simple."

    elif "compare" in query:
        new_rule = "Comparison queries should be classified as advanced."

    elif "design" in query or "architecture" in query:
        new_rule = "System design queries should be classified as complex."
    elif "vs" in query or "compare" in query:
        new_rule = {
    "query": query,
    "suggested_complexity": "simple" if "simple" in data.get("comment", "").lower() else "moderate"
}

    if not new_rule:
        return

    # 🔥 APPEND TO PROMPT
    try:
        with open(PROMPT_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n# Learned Rule:\n{new_rule}\n")

        # 🔥 LOG HISTORY
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n--- {datetime.now()} ---\n")
            f.write(f"Query: {query}\n")
            f.write(f"Old Complexity: {complexity}\n")
            f.write(f"New Rule: {new_rule}\n")

        print("✅ Prompt updated with new rule")

    except Exception as e:
        print("❌ Prompt update error:", e)