"""Validated request and response models."""

from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12_000)


class ChatRequest(BaseModel):
    history: list[ChatMessage] = Field(min_length=1, max_length=40)
    system_prompt: str = Field(
        default="You are a helpful, friendly, and concise AI assistant.",
        min_length=1,
        max_length=2_000,
    )


class ChatResponse(BaseModel):
    reply: str


class ImageRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2_000)
    size: Literal["1024x1024", "1792x1024", "1024x1792", "1K", "2K", "4K"] = "1024x1024"


class ImageResponse(BaseModel):
    image_base64: str
    media_type: str = "image/png"
