"""Typed data models shared by the multimodal API and stream."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class GroundedBox(BaseModel):
    """A bounding box on the normalized 0-1000 coordinate scale."""

    type: Literal["box"] = "box"
    label: str
    box_2d: list[float] = Field(min_length=4, max_length=4)
    severity: Literal["LOW", "MED", "HIGH"] = "MED"

    @field_validator("box_2d")
    @classmethod
    def validate_coordinates(cls, value: list[float]) -> list[float]:
        ymin, xmin, ymax, xmax = value
        if not (0 <= ymin < ymax <= 1000 and 0 <= xmin < xmax <= 1000):
            raise ValueError("box_2d must contain ordered coordinates from 0 to 1000")
        return value


class TextEvent(BaseModel):
    type: Literal["text"] = "text"
    delta: str


class TranscriptionEvent(BaseModel):
    type: Literal["transcription"] = "transcription"
    text: str


class StatusEvent(BaseModel):
    type: Literal["status"] = "status"
    message: str


