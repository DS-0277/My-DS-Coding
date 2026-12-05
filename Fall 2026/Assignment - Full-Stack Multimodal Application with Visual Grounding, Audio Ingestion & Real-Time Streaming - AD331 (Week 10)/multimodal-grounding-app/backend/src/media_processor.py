"""Image and audio preprocessing helpers."""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass

from PIL import Image, ImageOps

MAX_IMAGE_LONG_EDGE = 2048


@dataclass(frozen=True)
class PreparedImage:
    data_url: str
    width: int
    height: int
    media_type: str = "image/jpeg"


def prepare_image(contents: bytes) -> PreparedImage:
    """Normalize orientation, resize large images, and return a VLM data URL."""

    with Image.open(io.BytesIO(contents)) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((MAX_IMAGE_LONG_EDGE, MAX_IMAGE_LONG_EDGE), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=88, optimize=True)

    encoded = base64.b64encode(output.getvalue()).decode("ascii")
    return PreparedImage(
        data_url=f"data:image/jpeg;base64,{encoded}",
        width=image.width,
        height=image.height,
    )


def audio_upload_tuple(filename: str, contents: bytes) -> tuple[str, bytes, str]:
    """Prepare browser MediaRecorder bytes for the transcription API."""

    safe_name = filename or "audio.webm"
    if "." not in safe_name:
        safe_name = f"{safe_name}.webm"
    extension = safe_name.rsplit(".", 1)[-1].lower()
    mime_types = {
        "webm": "audio/webm",
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "m4a": "audio/mp4",
    }
    return safe_name, contents, mime_types.get(extension, "application/octet-stream")

