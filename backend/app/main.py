"""FastAPI application for the Flutter AI client."""

from collections import defaultdict, deque
from time import monotonic

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .gateway import OpenRouterGateway, ProviderError
from .schemas import ChatRequest, ChatResponse, ImageRequest, ImageResponse

app = FastAPI(
    title="AI Chat & Image Generator API",
    version="1.0.0",
    description="Server-side proxy for chat and image generation through OpenRouter.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# Lightweight per-process guardrail. Use a shared store (e.g. Redis) for
# multiple workers/instances and add user authentication before public launch.
_REQUESTS: dict[str, deque[float]] = defaultdict(deque)
_RATE_LIMIT = 20
_RATE_WINDOW_SECONDS = 60


def enforce_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    now = monotonic()
    recent = _REQUESTS[client_ip]
    while recent and now - recent[0] >= _RATE_WINDOW_SECONDS:
        recent.popleft()
    if len(recent) >= _RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait and try again.")
    recent.append(now)


def get_gateway(request: Request) -> OpenRouterGateway:
    gateway = getattr(request.app.state, "gateway", None)
    return gateway or OpenRouterGateway()


def provider_http_error(error: ProviderError) -> HTTPException:
    return HTTPException(status_code=502, detail=str(error))


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse, dependencies=[Depends(enforce_rate_limit)])
async def chat(
    payload: ChatRequest,
    gateway: OpenRouterGateway = Depends(get_gateway),
) -> ChatResponse:
    try:
        reply = await gateway.chat(payload.history, payload.system_prompt)
        return ChatResponse(reply=reply)
    except ProviderError as error:
        raise provider_http_error(error) from error


@app.post("/api/images", response_model=ImageResponse, dependencies=[Depends(enforce_rate_limit)])
async def generate_image(
    payload: ImageRequest,
    gateway: OpenRouterGateway = Depends(get_gateway),
) -> ImageResponse:
    try:
        image_base64, media_type = await gateway.generate_image(
            payload.prompt, payload.size
        )
        return ImageResponse(image_base64=image_base64, media_type=media_type)
    except ProviderError as error:
        raise provider_http_error(error) from error
