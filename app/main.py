import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .rag_engine import PolicyRAG

ROOT = Path(__file__).resolve().parent.parent
POLICY_DIR = Path(os.getenv("POLICY_DIR", ROOT / "documents" / "policies"))
rag = PolicyRAG(POLICY_DIR)

app = FastAPI(title="Company Policy Q&A Assistant", version="1.0.0")


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"error": "question must be a string between 1 and 1000 characters"})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(payload: AskRequest):
    try:
        return rag.ask(payload.question)
    except Exception:
        # An internal failure must be an error status, never a successful refusal.
        return JSONResponse(
            status_code=500,
            content={"error": "Internal policy assistant failure"},
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
