import os

PROMPT_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "prompts",
    "classifier_prompt.txt"
)
HISTORY_FILE="D:\OpenRouter\backend\app\prompts\prompt_history.txt"

def get_classifier_prompt():
    with open(PROMPT_FILE, "r", encoding="utf-8") as f:
        base = f.read()

    # load learned rules
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            learned = f.read()
    except:
        learned = ""

    return base.replace("[LEARNED_RULES]", learned)