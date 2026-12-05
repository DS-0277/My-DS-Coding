"""OpenAI transcription, visual grounding, and streaming orchestration."""

from __future__ import annotations

import json
import os
import re
from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from .media_processor import PreparedImage, audio_upload_tuple
from .schemas import GroundedBox, StatusEvent, TextEvent, TranscriptionEvent

BOX_TAG_RE = re.compile(
    r"<box\s+label=['\"](?P<label>[^'\"]+)['\"]\s+"
    r"ymin=['\"](?P<ymin>\d+(?:\.\d+)?)['\"]\s+"
    r"xmin=['\"](?P<xmin>\d+(?:\.\d+)?)['\"]\s+"
    r"ymax=['\"](?P<ymax>\d+(?:\.\d+)?)['\"]\s+"
    r"xmax=['\"](?P<xmax>\d+(?:\.\d+)?)['\"]\s+"
    r"severity=['\"](?P<severity>LOW|MED|HIGH)['\"]\s*/>",
    re.IGNORECASE,
)


def sse_payload(model: object) -> dict[str, str]:
    """Convert a typed event into the wire payload used by the route."""

    return {"event": model.model_dump_json()}


async def transcribe_audio(
    client: AsyncOpenAI, filename: str, contents: bytes
) -> str:
    upload = audio_upload_tuple(filename, contents)
    response = await client.audio.transcriptions.create(
        model=os.getenv("OPENAI_TRANSCRIPTION_MODEL", "gpt-4o-mini-transcribe"),
        file=upload,
    )
    return response.text


async def stream_analysis(
    client: AsyncOpenAI,
    image: PreparedImage,
    query: str,
    audio: tuple[str, bytes] | None = None,
) -> AsyncIterator[dict[str, str]]:
    """Yield status, transcription, text, and box events from one analysis."""

    effective_query = query.strip()
    yield sse_payload(StatusEvent(message="Preparing multimodal analysis"))

    if audio:
        transcript = await transcribe_audio(client, audio[0], audio[1])
        effective_query = f"{effective_query}\nVoice query: {transcript}".strip()
        yield sse_payload(TranscriptionEvent(text=transcript))

    prompt = (
        "Analyze the uploaded image using the user's request. Explain your findings "
        "in concise markdown. For every important region, emit exactly one tag in "
        "this format: <box label='...' ymin='...' xmin='...' ymax='...' "
        "xmax='...' severity='LOW|MED|HIGH' />. Coordinates must be normalized "
        "from 0 to 1000 and ordered as ymin, xmin, ymax, xmax.\n\n"
        f"User request: {effective_query or 'Describe notable regions in this image.'}"
    )
    response = await client.chat.completions.create(
        model=os.getenv("OPENAI_VISION_MODEL", "gpt-4o"),
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image.data_url}},
                ],
            }
        ],
        stream=True,
        temperature=0.2,
    )

    buffer = ""
    async for chunk in response:
        delta = chunk.choices[0].delta.content if chunk.choices else None
        if not delta:
            continue
        buffer += delta
        yield sse_payload(TextEvent(delta=delta))

        cursor = 0
        for match in BOX_TAG_RE.finditer(buffer):
            if match.start() < cursor:
                continue
            try:
                box = GroundedBox(
                    label=match.group("label"),
                    box_2d=[
                        float(match.group("ymin")),
                        float(match.group("xmin")),
                        float(match.group("ymax")),
                        float(match.group("xmax")),
                    ],
                    severity=match.group("severity").upper(),
                )
            except ValueError:
                cursor = match.end()
                continue
            yield {"event": json.dumps(box.model_dump())}
            cursor = match.end()
        if cursor:
            buffer = buffer[cursor:]

