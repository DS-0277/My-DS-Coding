"""Tests for image and audio preparation."""

import io

from PIL import Image

from src.media_processor import audio_upload_tuple, prepare_image


def make_image_bytes(width: int, height: int, mode: str = "RGBA") -> bytes:
    image = Image.new(mode, (width, height), (20, 100, 180, 255) if mode == "RGBA" else (20, 100, 180))
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_image_downsampling_preserves_orientation_and_rgb() -> None:
    prepared = prepare_image(make_image_bytes(4000, 3000))

    assert prepared.width == 2048
    assert prepared.height == 1536
    assert prepared.media_type == "image/jpeg"
    assert prepared.data_url.startswith("data:image/jpeg;base64,")


def test_webm_audio_payload_has_correct_filename_and_mime_type() -> None:
    filename, contents, mime_type = audio_upload_tuple("audio.webm", b"simulated-webm")

    assert filename == "audio.webm"
    assert contents == b"simulated-webm"
    assert mime_type == "audio/webm"

