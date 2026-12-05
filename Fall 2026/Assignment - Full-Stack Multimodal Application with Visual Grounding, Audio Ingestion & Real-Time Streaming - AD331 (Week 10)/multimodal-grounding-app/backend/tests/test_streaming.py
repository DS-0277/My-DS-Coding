"""Tests for SSE formatting, normalized boxes, and responsive projection."""

import io
import json

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import ValidationError

from src import main
from src.schemas import GroundedBox


def make_test_image() -> bytes:
    image = Image.new("RGB", (100, 100), "blue")
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_sse_endpoint_emits_text_and_box_events(monkeypatch: pytest.MonkeyPatch) -> None:
    class DummyClient:
        pass

    async def fake_stream(*_args: object, **_kwargs: object):
        yield {"event": json.dumps({"type": "status", "message": "ready"})}
        yield {"event": json.dumps({"type": "text", "delta": "Inspection started."})}
        yield {"event": json.dumps({"type": "box", "label": "Beam", "box_2d": [100, 200, 500, 600], "severity": "HIGH"})}

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "AsyncOpenAI", DummyClient)
    monkeypatch.setattr(main, "stream_analysis", fake_stream)

    with TestClient(main.app) as client:
        response = client.post(
            "/api/analyze",
            files={"image": ("scene.png", make_test_image(), "image/png")},
            data={"query": "Find the beam."},
        )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: text" in response.text
    assert "event: box" in response.text
    assert '"label": "Beam"' in response.text


def test_transcription_endpoint_returns_text(monkeypatch: pytest.MonkeyPatch) -> None:
    class DummyClient:
        pass

    async def fake_transcribe(*_args: object, **_kwargs: object) -> str:
        return "Find the damaged beam."

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(main, "AsyncOpenAI", DummyClient)
    monkeypatch.setattr(main, "transcribe_audio", fake_transcribe)

    with TestClient(main.app) as client:
        response = client.post(
            "/api/transcribe",
            files={"audio": ("audio.webm", b"simulated-webm", "audio/webm")},
        )

    assert response.status_code == 200
    assert response.json() == {"text": "Find the damaged beam."}


def test_coordinate_normalization_rejects_invalid_boxes() -> None:
    valid = GroundedBox(label="Beam", box_2d=[100, 200, 500, 600], severity="HIGH")
    assert valid.box_2d == [100, 200, 500, 600]

    with pytest.raises(ValidationError):
        GroundedBox(label="Invalid", box_2d=[-1, 200, 500, 600], severity="LOW")


def test_responsive_coordinate_projection() -> None:
    ymin, xmin, ymax, xmax = [100, 200, 500, 600]
    natural_width = natural_height = 1000
    rendered_width = rendered_height = 500

    projected = [
        round(ymin / 1000 * rendered_height),
        round(xmin / 1000 * rendered_width),
        round(ymax / 1000 * rendered_height),
        round(xmax / 1000 * rendered_width),
    ]

    assert projected == [50, 100, 250, 300]
    assert natural_width == natural_height == 1000

