"""Server-side OpenRouter API client."""

import base64
import binascii

import httpx

from . import config
from .schemas import ChatMessage


class ProviderError(Exception):
    """A safe, user-facing provider error."""


class OpenRouterGateway:
    def __init__(self, timeout_seconds: float = 90.0) -> None:
        self.timeout = httpx.Timeout(timeout_seconds, connect=10.0)

    def _headers(self) -> dict[str, str]:
        if not config.OPENROUTER_API_KEY:
            raise ProviderError("The AI service is not configured on the server.")
        return {
            "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": config.OPENROUTER_SITE_URL,
            "X-Title": config.APP_TITLE,
        }

    async def chat(
        self, history: list[ChatMessage], system_prompt: str
    ) -> str:
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(message.model_dump() for message in history)
        payload = {
            "model": config.CHAT_MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 800,
        }
        data = await self._post("/chat/completions", payload)
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ProviderError("The AI provider returned an empty response.")
        message = choices[0].get("message", {})
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("The AI provider returned an invalid text response.")
        return content.strip()

    async def generate_image(self, prompt: str, size: str) -> tuple[str, str]:
        data = await self._post(
            "/images",
            {
                "model": config.IMAGE_MODEL,
                "prompt": prompt,
                "size": size,
                "n": 1,
            },
        )
        images = data.get("data")
        if not isinstance(images, list) or not images:
            raise ProviderError("The AI provider did not return an image.")
        image = images[0]
        encoded = image.get("b64_json") if isinstance(image, dict) else None
        if not isinstance(encoded, str) or not encoded:
            raise ProviderError("The AI provider returned invalid image data.")
        try:
            raw = base64.b64decode(encoded, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ProviderError("The AI provider returned corrupted image data.") from exc
        if len(raw) > 12 * 1024 * 1024:
            raise ProviderError("The generated image is larger than the allowed limit.")
        media_type = image.get("media_type", "image/png")
        if not isinstance(media_type, str) or not media_type.startswith("image/"):
            media_type = "image/png"
        return encoded, media_type

    async def _post(self, endpoint: str, payload: dict) -> dict:
        try:
            async with httpx.AsyncClient(
                base_url=config.OPENROUTER_BASE_URL,
                timeout=self.timeout,
            ) as client:
                response = await client.post(
                    endpoint, headers=self._headers(), json=payload
                )
            if response.status_code >= 400:
                # Do not pass provider internals or secrets to the mobile client.
                if response.status_code == 429:
                    raise ProviderError("The AI service is busy. Please try again shortly.")
                if response.status_code in (401, 403):
                    raise ProviderError("The AI service rejected its server credentials.")
                if response.status_code == 402:
                    raise ProviderError("The AI service has insufficient credits.")
                raise ProviderError("The AI provider could not complete the request.")
            result = response.json()
            if not isinstance(result, dict):
                raise ProviderError("The AI provider returned an invalid response.")
            return result
        except ProviderError:
            raise
        except httpx.TimeoutException as exc:
            raise ProviderError("The AI service timed out. Please try again.") from exc
        except httpx.HTTPError as exc:
            raise ProviderError("Could not connect to the AI service.") from exc
        except ValueError as exc:
            raise ProviderError("The AI provider returned invalid JSON.") from exc
