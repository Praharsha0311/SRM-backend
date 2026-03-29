import json
import os
from xml.parsers.expat import model

FEEDBACK_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "prompts",
    "feedback_log.txt"
)

# 🔥 MODEL COST MAP (approx)
MODEL_COST = {
    "llama-3.1-8b-instant": 0.05,
    "openai/gpt-oss-20b": 0.075,
    "llama-3.3-70b-versatile": 0.59,
    "openai/gpt-oss-120b": 0.15
}


def load_logs():
    try:
        with open(FEEDBACK_FILE, "r", encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    except:
        return []


# 🧠 SUMMARY
def get_summary():
    logs = load_logs()

    total_queries = len(logs)
    total_cost = 0
    baseline_cost = 0  # assume all used 70B

    for log in logs:
        model = log.get("model")

        cost = MODEL_COST.get(model, 0.1)
        total_cost += cost

        baseline_cost += MODEL_COST["llama-3.3-70b-versatile"]

    saved = baseline_cost - total_cost

    return {
        "total_queries": total_queries,
        "total_cost": round(total_cost, 3),
        "baseline_cost": round(baseline_cost, 3),
        "saved": round(saved, 3),
        "saved_percent": round((saved / baseline_cost) * 100, 2) if baseline_cost else 0
    }


# 📊 MODEL USAGE
def get_model_usage():
    logs = load_logs()
    usage = {}

    for log in logs:
        model = log.get("model")

        # 🔥 IGNORE ERRORS
        if not model or model == "error":
            continue

        usage[model] = usage.get(model, 0) + 1

    return [{"model": k, "count": v} for k, v in usage.items()]


# 👍 FEEDBACK
def get_feedback_stats():
    logs = load_logs()

    like = 0
    dislike = 0

    for log in logs:
        if log.get("feedback") == "like":
            like += 1
        elif log.get("feedback") == "dislike":
            dislike += 1

    return {
        "like": like,
        "dislike": dislike
    }


# 🧠 COMPLEXITY DISTRIBUTION
def get_complexity_stats():
    logs = load_logs()

    stats = {}

    for log in logs:
        c = log.get("complexity")

        # 🔥 IGNORE ERRORS
        if not c or c == "error":
            continue

        stats[c] = stats.get(c, 0) + 1

    return [{"complexity": k, "count": v} for k, v in stats.items()]

def get_model_performance():
    logs = load_logs()

    data = {}

    for log in logs:
        if not model or model == "error":
            continue
        latency = log.get("latency", 1000)

        if model not in data:
            data[model] = {
                "count": 0,
                "total_latency": 0,
                "total_cost": 0
            }

        data[model]["count"] += 1
        data[model]["total_latency"] += latency
        data[model]["total_cost"] += MODEL_COST.get(model, 0.1)

    result = []

    for model, v in data.items():
        avg_latency = v["total_latency"] / v["count"]
        avg_cost = v["total_cost"] / v["count"]

        # 🔥 simple efficiency logic
        efficiency = max(0, 100 - (avg_cost * 50 + avg_latency / 50))

        result.append({
            "model": model,
            "cost": round(avg_cost, 3),
            "latency": int(avg_latency),
            "efficiency": int(efficiency)
        })

    return result