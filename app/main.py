import json
import logging
import uuid
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import config, guardrails
from app.llm import get_llm
from app.rag import Chunk, load_chunks, search

logging.basicConfig(level=logging.INFO)
audit_logger = logging.getLogger("audit")

BASE_DIR = Path(__file__).parent
PROMPT_FILE = BASE_DIR / "prompts" / f"system_{config.PROMPT_VERSION}.txt"
SYSTEM_PROMPT = PROMPT_FILE.read_text(encoding="utf-8").strip()
CHUNKS = load_chunks()

app = FastAPI(title="Asystent ulotek", version="0.1.0")


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Source(BaseModel):
    leaflet: str
    section: str


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
    refused: bool
    request_id: str


def build_prompt(question: str, chunks: list[Chunk]) -> str:
    context = "\n\n".join(f"[{c.leaflet} / {c.section}]\n{c.text}" for c in chunks)
    return f"{SYSTEM_PROMPT}\n\nKONTEKST:\n{context}\n\nPYTANIE: {question}\n\nODPOWIEDŹ:"


def refusal(message: str, request_id: str) -> AskResponse:
    return AskResponse(answer=message, sources=[], refused=True, request_id=request_id)


def answer_question(question: str, request_id: str) -> AskResponse:
    problem = guardrails.check_input(question)
    if problem:
        return refusal(problem, request_id)

    chunks = search(question, CHUNKS)
    if not chunks:
        return refusal(guardrails.REFUSAL_NO_INFO, request_id)

    answer = get_llm().generate(build_prompt(question, chunks)).strip()
    sources = [Source(leaflet=c.leaflet, section=c.section) for c in chunks]
    problem = guardrails.check_output(answer, sources)
    if problem:
        return refusal(problem, request_id)

    return AskResponse(answer=answer, sources=sources, refused=False, request_id=request_id)


def log_audit(question: str, response: AskResponse) -> None:
    record = {
        "request_id": response.request_id,
        "prompt_version": config.PROMPT_VERSION,
        "llm_mode": config.LLM_MODE,
        "model": config.MODEL_NAME if config.LLM_MODE == "ollama" else "stub",
        "question": question,
        "refused": response.refused,
        "sources": [s.model_dump() for s in response.sources],
    }
    audit_logger.info(json.dumps(record, ensure_ascii=False))


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest) -> AskResponse:
    request_id = str(uuid.uuid4())
    response = answer_question(body.question, request_id)
    log_audit(body.question, response)
    return response


STATIC_DIR = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
