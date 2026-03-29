def choose_model(complexity: str) -> str:
    if complexity == "simple":
        return "llama-3.1-8b-instant"

    elif complexity == "moderate":
        return "openai/gpt-oss-20b"

    elif complexity == "advanced":
        return "llama-3.3-70b-versatile"

    else:  # complex
        return "openai/gpt-oss-120b"