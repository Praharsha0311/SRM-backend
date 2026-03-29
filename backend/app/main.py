from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import time
import PyPDF2
import docx

from app.schemas import QueryRequest, FeedbackRequest
from app.services.classifier import classify_query
from app.services.router import choose_model
from app.services.llm import call_model
from app.services.metrics import calculate_cost, efficiency_score
from app.services.feedback import log_feedback
from app.services.learning import update_prompt_from_feedback
from app.services.analytics import (
    get_summary,
    get_model_usage,
    get_feedback_stats,
    get_complexity_stats,
    get_model_performance
)
from app.services.rag import store_document, retrieve
from app.services.math_solver import is_math_query, solve_math

app = FastAPI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "AI Router Backend Running 🚀"}


# @app.post("/ask")
# def ask_ai(req: QueryRequest):
#     start = time.time()
#     query = req.query

#     try:
#         # 🔥 0. LOCAL MATH (ONLY AUTO MODE)
#         if req.model == "auto" and is_math_query(query):
#             result = solve_math(query)

#             if result:
#                 latency = int((time.time() - start) * 1000)

#                 return {
#                     "answer": f"🧮 Computed locally:\n\n{result}",
#                     "model": "local-math",
#                     "complexity": "simple",
#                     "latency": latency,
#                     "cost": 0,
#                     "efficiency": 100
#                 }

#         # 🔥 1. CONTEXT MEMORY
#         history = getattr(req, "history", [])

#         conversation = ""
#         for msg in history[-5:]:
#             role = "User" if msg["role"] == "user" else "Assistant"
#             conversation += f"{role}: {msg['content']}\n"

#         conversation += f"User: {query}\n"

#         # 🔥 2. MODEL SELECTION
#         if req.model != "auto":
#             model = req.model
#             complexity = "manual"
#         else:
#             complexity = classify_query(query)
#             model = choose_model(complexity)

#         # 🔥 3. RAG
#         # 🔥 3. RAG (AUTO — ALWAYS USE IF DOCUMENT EXISTS)
#             context_chunks = []

#             try:
#                 print("🔥 Attempting RAG retrieval...")

#                 # smarter search query
#                 search_query = query

#                 # improve generic questions
#                 if "document" in query.lower() or "file" in query.lower():
#                     search_query = "summary of the document"

#                 # retrieve chunks
#                 context_chunks = retrieve(search_query)

#                 # fallback if nothing found
#                 if not context_chunks:
#                     print("⚠️ No relevant chunks → fallback to general summary")
#                     context_chunks = retrieve("summary of the document")

#                 if context_chunks:
#                     print("✅ RAG SUCCESS — chunks:", len(context_chunks))
#                 else:
#                     print("❌ RAG FAILED — no chunks found")

#             except Exception as e:
#                 print("⚠️ RAG ERROR:", e)
#                 context_chunks = []

#         # 🔥 4. PROMPT
#         if context_chunks:
#             context = "\n\n".join(context_chunks)

#             final_prompt = f"""
# You are an intelligent assistant.

# Conversation so far:
# {conversation}

# Document context:
# {context}

# IMPORTANT:
# - You MUST answer using the document context above
# - DO NOT say you cannot access files
# - DO NOT ignore the document
# - If answer exists in document, use it directly

# Guidelines:
# - Combine conversation + document context
# - Respond clearly and naturally
# - Suggest helpful follow-ups if relevant

# Now answer:

# {query}
# """
#         else:
#             final_prompt = f"""
# You are an intelligent assistant.

# Conversation so far:
# {conversation}

# Guidelines:
# - Understand previous context
# - Respond naturally
# - Maintain conversation continuity
# - Suggest helpful next steps when relevant

# Now answer:

# {query}
# """

#         # 🔥 5. CALL MODEL
#         answer = call_model(model, final_prompt, complexity)

#         # 🔥 6. UX PREFIX
#         prefix = ""

#         if complexity == "simple":
#             prefix = "⚡ Fast response (simple query)\n\n"
#         elif complexity == "moderate":
#             prefix = "📘 Balanced explanation\n\n"
#         elif complexity == "advanced":
#             prefix = "🧠 Advanced reasoning applied\n\n"
#         elif complexity == "complex":
#             prefix = "🚀 Deep analysis using powerful model\n\n"
#         elif complexity == "manual":
#             prefix = f"🎯 Using user-selected model ({model})\n\n"

#         if context_chunks:
#             prefix += "📄 Answer based on uploaded document\n\n"

#         final_answer = prefix + answer

#         # 🔥 7. METRICS
#         latency = int((time.time() - start) * 1000)
#         cost = calculate_cost(model)
#         efficiency = efficiency_score(complexity, model)

#         return {
#             "answer": final_answer,
#             "model": model,
#             "complexity": complexity,
#             "latency": latency,
#             "cost": cost,
#             "efficiency": efficiency
#         }

#     except Exception as e:
#         print("❌ ERROR:", e)

#         return {
#             "answer": "Something went wrong while processing your request.",
#             "model": "error",
#             "complexity": "error",
#             "latency": 0,
#             "cost": 0,
#             "efficiency": 0
#         }
# 

@app.post("/ask")
def ask_ai(req: QueryRequest):
    start = time.time()
    query = req.query

    try:
        # 🔥 0. LOCAL MATH (ONLY AUTO MODE)
        if req.model == "auto" and is_math_query(query):
            result = solve_math(query)

            if result:
                latency = int((time.time() - start) * 1000)

                return {
                    "answer": f"🧮 Computed locally:\n\n{result}",
                    "model": "local-math",
                    "complexity": "simple",
                    "latency": latency,
                    "cost": 0,
                    "efficiency": 100
                }

        # 🔥 1. CONTEXT MEMORY
        history = getattr(req, "history", [])

        conversation = ""
        for msg in history[-5:]:
            role = "User" if msg["role"] == "user" else "Assistant"
            conversation += f"{role}: {msg['content']}\n"

        conversation += f"User: {query}\n"

        # 🔥 2. MODEL SELECTION
        if req.model != "auto":
            model = req.model
            complexity = "manual"
        else:
            complexity = classify_query(query)
            model = choose_model(complexity)

        # 🔥 3. RAG (ONLY IF DOCUMENT EXISTS)
        from app.services.rag import rag_active

        context_chunks = []

        if rag_active:
            try:
                print("🔥 RAG ACTIVE")

                search_query = query

                if "document" in query.lower() or "file" in query.lower():
                    search_query = "summary of the document"

                context_chunks = retrieve(search_query)

                if not context_chunks:
                    print("⚠️ No match → fallback")
                    context_chunks = retrieve("summary of the document")

                print("✅ RAG chunks:", len(context_chunks))

            except Exception as e:
                print("⚠️ RAG ERROR:", e)
                context_chunks = []
        else:
            print("🚫 No document uploaded → skipping RAG")

        # 🔥 4. PROMPT BUILDING
        if context_chunks:
            context = "\n\n".join(context_chunks)

            final_prompt = f"""
You are an intelligent assistant.

Conversation so far:
{conversation}

Document context:
{context}

IMPORTANT:
- You MUST answer using the document context above
- DO NOT say you cannot access files
- DO NOT ignore the document

Guidelines:
- Combine conversation + document context
- Respond clearly and naturally

Now answer:

{query}
"""
        else:
            final_prompt = f"""
You are an intelligent assistant.

Conversation so far:
{conversation}

Guidelines:
- Understand previous context
- Respond naturally
- Maintain conversation continuity

Now answer:

{query}
"""

        # 🔥 5. CALL MODEL
        answer = call_model(model, final_prompt, complexity)

        # 🔥 6. UX PREFIX
        prefix = ""

        if complexity == "simple":
            prefix = "⚡ Fast response (simple query)\n\n"
        elif complexity == "moderate":
            prefix = "📘 Balanced explanation\n\n"
        elif complexity == "advanced":
            prefix = "🧠 Advanced reasoning applied\n\n"
        elif complexity == "complex":
            prefix = "🚀 Deep analysis using powerful model\n\n"
        elif complexity == "manual":
            prefix = f"🎯 Using user-selected model ({model})\n\n"

        if context_chunks:
            prefix += "📄 Answer based on uploaded document\n\n"

        final_answer = prefix + answer

        # 🔥 7. METRICS
        latency = int((time.time() - start) * 1000)
        cost = calculate_cost(model)
        efficiency = efficiency_score(complexity, model)

        return {
            "answer": final_answer,
            "model": model,
            "complexity": complexity,
            "latency": latency,
            "cost": cost,
            "efficiency": efficiency
        }

    except Exception as e:
        print("❌ ERROR:", e)

        return {
            "answer": "Something went wrong while processing your request.",
            "model": "error",
            "complexity": "error",
            "latency": 0,
            "cost": 0,
            "efficiency": 0
        }

@app.post("/feedback")
def feedback(req: FeedbackRequest):
    try:
        data = req.dict()

        log_feedback(data)
        update_prompt_from_feedback(data)

        return {
            "status": "success",
            "message": "Feedback recorded & learning applied"
        }

    except Exception as e:
        print("❌ Feedback error:", e)

        return {
            "status": "error",
            "message": "Failed"
        }


@app.get("/analytics/summary")
def analytics_summary():
    return get_summary()


@app.get("/analytics/model-usage")
def analytics_model_usage():
    return get_model_usage()


@app.get("/analytics/feedback")
def analytics_feedback():
    return get_feedback_stats()


@app.get("/analytics/complexity")
def analytics_complexity():
    return get_complexity_stats()


@app.get("/analytics/performance")
def performance():
    return get_model_performance()


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    filename = file.filename.lower()

    try:
        if filename.endswith(".txt"):
            text = content.decode("utf-8")

        elif filename.endswith(".pdf"):
            from io import BytesIO
            pdf = PyPDF2.PdfReader(BytesIO(content))
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""

        elif filename.endswith(".docx"):
            from io import BytesIO
            doc = docx.Document(BytesIO(content))
            text = "\n".join([para.text for para in doc.paragraphs])

        else:
            return {"error": "Unsupported file type"}

        chunks = store_document(text)

        return {
            "message": f"✅ Document indexed ({chunks} chunks)"
        }

    except Exception as e:
        print("UPLOAD ERROR:", e)
        return {"error": "Failed to process file"}