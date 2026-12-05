"""FastAPI application entry point for multimodal analysis."""

from __future__ import annotations

import json
import os
from collections.abc import AsyncIterator

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
from openai import AsyncOpenAI

from .media_processor import prepare_image
from .multimodal_engine import stream_analysis, transcribe_audio

load_dotenv()

app = FastAPI(title="Multimodal Grounding API", version="0.1.0")
MAX_IMAGE_UPLOAD_BYTES = 20 * 1024 * 1024
MAX_AUDIO_UPLOAD_BYTES = 15 * 1024 * 1024
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)) -> dict[str, str]:
    """Transcribe a recording as soon as the user stops recording."""

    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is not configured")
    audio_bytes = await audio.read(MAX_AUDIO_UPLOAD_BYTES + 1)
    if len(audio_bytes) > MAX_AUDIO_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Audio upload is larger than 15 MB")
    text = await transcribe_audio(AsyncOpenAI(), audio.filename or "audio.webm", audio_bytes)
    return {"text": text}


@app.post("/api/analyze")
async def analyze(
    image: UploadFile = File(...),
    query: str = Form(default=""),
    audio: UploadFile | None = File(default=None),
) -> EventSourceResponse:
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY is not configured")
    if image.content_type not in {"image/png", "image/jpeg", "image/webp"}:
        raise HTTPException(status_code=415, detail="Use a PNG, JPEG, or WebP image")

    image_bytes = await image.read(MAX_IMAGE_UPLOAD_BYTES + 1)
    if len(image_bytes) > MAX_IMAGE_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image upload is larger than 20 MB")
    try:
        prepared_image = prepare_image(image_bytes)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not process image: {exc}") from exc

    audio_payload: tuple[str, bytes] | None = None
    if audio:
        audio_bytes = await audio.read(MAX_AUDIO_UPLOAD_BYTES + 1)
        if len(audio_bytes) > MAX_AUDIO_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Audio upload is larger than 15 MB")
        audio_payload = (audio.filename or "audio.webm", audio_bytes)

    client = AsyncOpenAI()

    async def events() -> AsyncIterator[dict[str, str]]:
        async for payload in stream_analysis(client, prepared_image, query, audio_payload):
            event_json = payload["event"]
            event_type = json.loads(event_json).get("type", "message")
            yield {"event": event_type, "data": event_json}

    return EventSourceResponse(events())

