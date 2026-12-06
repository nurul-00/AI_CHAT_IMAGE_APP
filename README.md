# AI Chat & Image Generator

A Flutter application for AI chat and image generation, backed by a **FastAPI server** that securely calls **OpenRouter**. The OpenRouter API key stays on the server and is never bundled into the Flutter application.

## Features

- AI chat with locally persisted conversation history
- Text-to-image generation with an in-app gallery
- Light and dark themes
- Provider-based Flutter state management
- FastAPI request validation, request timeouts, and sanitized provider errors
- Configurable chat and image models through backend environment variables
- Automated backend tests and Flutter quality checks through GitHub Actions

## Architecture

```text
Flutter App (Provider)
        |
        | HTTP / JSON
        v
FastAPI Backend
  |-- GET  /health
  |-- POST /api/chat
  |-- POST /api/images
        |
        | server-side API key
        v
OpenRouter API
```

## Repository structure

```text
backend/
  app/                 FastAPI app, settings, schemas, provider gateway
  tests/               API tests
  requirements.txt
  Dockerfile
  .env.example
lib/
  config/              Public client configuration (backend URL only)
  models/
  providers/
  screens/
  services/             Flutter-to-backend HTTP client
  widgets/
windows/                Windows desktop runner
.github/workflows/      CI quality checks
```

## Requirements

- Flutter SDK (use the version configured in the GitHub Actions workflow)
- Python 3.11 or newer
- An OpenRouter account and access to a compatible model

## 1. Clone the repository

```bash
git clone https://github.com/nurul-00/AI_CHAT_IMAGE_APP.git
cd AI_CHAT_IMAGE_APP
```

## 2. Configure and run the backend

Create and activate a virtual environment from the repository root:

**Windows PowerShell**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux**
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your real `OPENROUTER_API_KEY`. Keep this file private; it is intended for local configuration and must never be committed.

Load the environment variables and start the API from the `backend/` directory:

**Windows PowerShell**
```powershell
Get-Content .env | ForEach-Object {
  if ($_ -match '^([^#][^=]*)=(.*)$') {
    [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
  }
}
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**macOS / Linux**
```bash
set -a
source .env
set +a
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API documentation: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## 3. Run backend tests

From the `backend/` directory with the virtual environment active:

```bash
pytest -q
```

The tests use a mocked provider gateway; they do not require a live OpenRouter request or paid API call.

## 4. Run the Flutter application

Open a second terminal at the repository root:

```bash
flutter pub get
flutter run -d windows --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

Use a backend address reachable from the device or emulator:

| Environment | API base URL |
|---|---|
| Windows / macOS / Linux desktop on the same computer | `http://127.0.0.1:8000` |
| Android emulator | `http://10.0.2.2:8000` |
| iOS simulator | `http://127.0.0.1:8000` |
| Physical phone | `http://YOUR_COMPUTER_LAN_IP:8000` |
| Production | Your HTTPS backend domain |

For a physical phone, the computer and phone must be able to reach each other over the network, and the backend host firewall must allow the connection.

## 5. Quality checks and Windows build

From the repository root:

```bash
flutter analyze
flutter test
python -m pytest backend/tests -v
flutter build windows --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

## Security notes

- The Flutter client contains only the backend URL; it does not contain an OpenRouter API key.
- Store `OPENROUTER_API_KEY` in the backend environment or a hosting provider's secret manager.
- Never commit `backend/.env`.
- Use HTTPS in production and restrict `CORS_ORIGINS` to trusted web origins.
- The current rate limiter is process-local; it is not a distributed rate limiter.
- Authentication and per-user authorization are not implemented. Add authentication, quotas, monitoring, and abuse protection before exposing the service publicly.
- If a real provider key was ever committed or included in a client build, revoke it and create a replacement.
- Confirm model availability and provider billing before enabling image generation.

## Current limitations

- No authentication or persistent server-side user accounts.
- Chat history is stored locally on the device.
- The backend rate limit is basic and process-local.
- Production deployment requires HTTPS, managed secrets, authentication, monitoring, and stronger abuse protection.

## License

No explicit open-source license is currently specified. Unless a license is added, all rights remain with the repository owner.
