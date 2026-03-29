import os
from datetime import datetime

FEEDBACK_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "prompts",
    "feedback_log.txt"
)

import json

def log_feedback(data: dict):
    try:
        with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(data) + "\n")
    except Exception as e:
        print("Feedback logging error:", e)