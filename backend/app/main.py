"""FastAPI application for the Flutter AI client."""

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


def get_gateway(request: Request) -> OpenRouterGateway:
    gateway = getattr(request.app.state, "gateway", None)
    return gateway or OpenRouterGateway()


def provider_http_error(error: ProviderError) -> HTTPException:
    return HTTPException(status_code=502, detail=str(error))


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    gateway: OpenRouterGateway = Depends(get_gateway),
) -> ChatResponse:
    try:
        reply = await gateway.chat(payload.history, payload.system_prompt)
        return ChatResponse(reply=reply)
    except ProviderError as error:
        raise provider_http_error(error) from error


@app.post("/api/images", response_model=ImageResponse)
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
