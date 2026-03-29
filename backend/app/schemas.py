from pydantic import BaseModel

class QueryRequest(BaseModel):
    query: str
    model: str = "auto"

class QueryResponse(BaseModel):
    answer: str
    model: str
    complexity: str
    latency: int
    cost: float
    efficiency: int

# class FeedbackRequest(BaseModel):
#     query: str
#     model: str
#     complexity: str
#     feedback: str  # "like" or "dislike"
#     comment: str = ""

class FeedbackRequest(BaseModel):
    query: str
    model: str
    complexity: str
    feedback: str
    comment: str = ""
    forced_complexity: str | None = None  # 🔥 ADD THIS