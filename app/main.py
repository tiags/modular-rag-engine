"""Web API for asking the engine questions."""

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from engine.answer import answer_question

app = FastAPI(title="Modular RAG Engine")


class QuestionRequest(BaseModel):
    question: str
    library: str = "law"


@app.post("/ask")
def ask(question_request: QuestionRequest):
    """Answer a question, with its sources and trust score."""
    return answer_question(question_request.question, question_request.library)

@app.get("/")
def home_page():
    """Serve the chatbot page."""
    return FileResponse("app/index.html")