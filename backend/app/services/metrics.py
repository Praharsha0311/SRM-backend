def calculate_cost(model: str, tokens: int = 500):
    pricing = {
        "llama-3.1-8b-instant": 0.00005,
        "openai/gpt-oss-20b": 0.0001,
        "llama-3.3-70b-versatile": 0.0006,
        "openai/gpt-oss-120b": 0.001
    }

    return round(pricing.get(model, 0.0001) * tokens, 4)


def efficiency_score(complexity: str, model: str):
    score_map = {
        "simple": 95 if "8b" in model else 70,
        "moderate": 90 if "20b" in model else 75,
        "advanced": 85 if "70b" in model else 70,
        "complex": 80 if "120b" in model else 65
    }

    return score_map.get(complexity, 75)