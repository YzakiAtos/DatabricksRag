"""Chat UI for the insurance policy Knowledge Assistant (Agent Bricks).

FastAPI backend + a single static HTML page. The backend calls the Knowledge
Assistant serving endpoint with the app's service principal (resource
``serving-endpoint`` declared in the bundle, CAN_QUERY permission).
"""

import logging
import os
import re
from pathlib import Path

from databricks.sdk import WorkspaceClient
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("policy-chat")

ENDPOINT = os.getenv("SERVING_ENDPOINT_NAME", "")
STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Insurance Policy Assistant")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

_client: WorkspaceClient | None = None


def client() -> WorkspaceClient:
    global _client
    if _client is None:
        _client = WorkspaceClient()  # app service principal, injected by Databricks Apps
    return _client


class Message(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(min_length=1, max_length=8000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=40)


class Source(BaseModel):
    title: str
    url: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = []


def parse_response(resp: dict) -> ChatResponse:
    """Extract answer text + citations from a Responses-API style payload."""
    texts, sources, seen = [], [], set()
    for item in resp.get("output", []):
        if item.get("type") != "message":
            continue
        for part in item.get("content", []):
            if part.get("type") in ("output_text", "text") and part.get("text"):
                texts.append(part["text"])
            for ann in part.get("annotations", []) or []:
                title = ann.get("title") or ann.get("filename") or "source"
                url = ann.get("url")
                page = re.search(r"#page=(\d+)", url or "")
                if page:
                    title = f"{title} (p. {page.group(1)})"
                if title not in seen:  # one chip per document page
                    seen.add(title)
                    sources.append(Source(title=title, url=url))
    if not texts and resp.get("choices"):  # chat-completions fallback
        texts.append(resp["choices"][0]["message"]["content"])
    # The KA streams one answer as several output_text fragments: concatenate them as-is.
    return ChatResponse(answer="".join(texts).strip() or "(empty answer)", sources=sources)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "endpoint": ENDPOINT}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not ENDPOINT:
        raise HTTPException(500, "SERVING_ENDPOINT_NAME is not configured")
    payload = {"input": [m.model_dump() for m in req.messages]}
    try:
        resp = client().api_client.do("POST", f"/serving-endpoints/{ENDPOINT}/invocations", body=payload)
    except Exception as exc:  # surface endpoint errors to the UI
        log.exception("Endpoint call failed")
        raise HTTPException(502, f"Knowledge Assistant error: {exc}") from exc
    return parse_response(resp)
