"""FastAPI app: POST /chat streams an answer as Server-Sent Events.

Events, in order:
  event: sources  data: [{"title","heading","url","score"}, ...]
  event: token    data: {"t": "<text>"}      (many)
  event: done     data: {}
"""
import json

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import config, rag

app = FastAPI(title="Docs RAG API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[Message] = []


def sse(event: str, data) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@app.get("/health")
def health():
    return {"ok": True, "sections_indexed": rag._collection().count()}


@app.get("/search")
def search(q: str, k: int = 8):
    """Plain semantic search, handy for a search box or for debugging retrieval."""
    return rag.unique_sources(rag.retrieve(q, k))


@app.post("/chat")
def chat(req: ChatRequest):
    hits = rag.retrieve(req.question)
    history = [m.model_dump() for m in req.history]

    def stream():
        yield sse("sources", rag.unique_sources(hits))
        try:
            for text in rag.generate(req.question, history, hits):
                yield sse("token", {"t": text})
        except Exception as e:  # surface LLM errors to the widget instead of a dead stream
            yield sse("token", {"t": f"\n\n_Error from the model: {e}_"})
        yield sse("done", {})

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
