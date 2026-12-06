# AI Chat & Image Generator

A Flutter desktop/mobile client with a secure FastAPI backend for AI chat and image-generation requests through OpenRouter.

## Architecture
- **Flutter / Dart** — user interface, chat history, and client-side state
- **FastAPI** — backend API and provider gateway
- **OpenRouter** — model routing for supported chat and image models
- **HTTP** — communication between Flutter and the backend

## Features
- AI chat through the backend
- Conversation context and locally persisted chat history
- Backend health endpoint
- Server-side provider credentials (API keys are not embedded in Flutter)
- Input validation, request timeouts, sanitized provider errors, and basic per-process rate limiting
- Image endpoint with image-input validation and size limits

## Repository Layout
- `lib/` — Flutter application
- `backend/app/` — FastAPI application, configuration, schemas, and provider gateway
- `backend/tests/` — backend tests
- `backend/.env.example` — backend environment template
- `windows/` — Windows desktop runner
- `.github/workflows/` — CI quality checks

## Requirements
- Flutter SDK compatible with the workflow configuration
- Python 3.11+ (check backend dependency compatibility)
- OpenRouter API account and an appropriate model/provider entitlement

## Backend Setup
From the repository root:

```bash
cd backend
python -m venv .venv
```

Activate the environment:
- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies and configure environment:
```bash
pip install -r requirements.txt
Copy-Item .env.example .env   # Windows PowerShell
```

Add your OpenRouter key only to the local, ignored `backend/.env` file. Never commit it or paste it into issues, screenshots, or chat.

Run the API from the `backend/` directory:
```bash
python -m uvicorn app.main:app --reload
```

API documentation is available at `http://127.0.0.1:8000/docs` while the local server is running.

## Flutter Setup
From the repository root:
```bash
flutter pub get
flutter run -d windows --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

For another target platform, provide an API base URL reachable from that device. Do not use `127.0.0.1` from a physical phone to reach a computer-hosted backend.

## Tests and Build
```bash
flutter analyze
flutter test
python -m pytest backend/tests -v
flutter build windows --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

## Security and Production Notes
- Keep `OPENROUTER_API_KEY` on the backend only.
- Configure CORS for trusted origins.
- The current rate limiter is process-local and is not a substitute for a distributed production rate limiter.
- Authentication and multi-user authorization are not implemented; do not expose this backend publicly as a production service without adding them.
- Verify model availability and provider billing before enabling image generation.
- Use HTTPS, managed secrets, monitoring, and deployment-specific limits in production.

## License
No license is currently specified.
