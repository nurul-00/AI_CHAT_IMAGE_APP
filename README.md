# AI Chat & Image Generator

A Flutter application for AI chat and image generation, backed by a **FastAPI server** that securely calls **OpenRouter**. The OpenRouter API key stays on the server and is never bundled into the mobile application.

## Features

- AI chat with locally persisted conversation history
- Text-to-image generation with an in-app gallery
- Light and dark themes
- Flutter Provider state management
- FastAPI request validation and sanitized provider errors
- Configurable chat/image models through server environment variables
- Automated backend tests and Flutter quality checks through GitHub Actions

## Architecture

```text
Flutter App (Provider)
        |
        | HTTPS / JSON
        v
FastAPI Backend
  |-- POST /api/chat
  |-- POST /api/images
  |-- GET  /health
        |
        | server-side API key
        v
OpenRouter API
```

## Repository structure

```text
backend/
  app/                 FastAPI app, config, schemas, OpenRouter gateway
  tests/               API tests
  requirements.txt
  Dockerfile
lib/
  config/              Public client configuration (backend URL only)
  models/
  providers/
  screens/
  services/            Flutter-to-backend HTTP client
  widgets/
.github/workflows/     CI quality checks
```

## Run the backend locally

Python 3.11+ is recommended (CI uses Python 3.12).

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your real `OPENROUTER_API_KEY`. Never commit this file. Then load the environment and start the server:

**Windows PowerShell**
```powershell
Get-Content .env | ForEach-Object { if ($_ -match '^([^#][^=]*)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process') } }
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**macOS/Linux**
```bash
set -a && source .env && set +a
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation: http://localhost:8000/docs
Health check: http://localhost:8000/health

## Run backend tests

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

The tests use a fake gateway and do not require a real OpenRouter key or paid API request.

## Run Flutter app

From the repository root:

```bash
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000
```

Use the correct backend address for your environment:

| Environment | API_BASE_URL |
|---|---|
| Android emulator | `http://10.0.2.2:8000` |
| iOS simulator | `http://127.0.0.1:8000` |
| Flutter web / desktop on same machine | `http://127.0.0.1:8000` |
| Physical phone | `http://YOUR_COMPUTER_LAN_IP:8000` |
| Production | Your HTTPS backend domain |

Then run Flutter checks:

```bash
flutter analyze
flutter test
```

## Security notes

- The Flutter client contains only the backend URL; it does not contain an OpenRouter API key.
- Store `OPENROUTER_API_KEY` in the backend environment or hosting provider's secret manager.
- Never add `backend/.env` to Git.
- Use HTTPS in production and restrict `CORS_ORIGINS` to the actual web origins you operate.
- The current backend includes input limits and safe error messages. Before public production launch, add user authentication, per-user rate limiting/quotas, monitoring, and abuse protection.
- If a real OpenRouter key was ever committed or shipped in an app build, revoke it and create a replacement.

## Current limitations / next milestones

- No authentication or persistent server-side user accounts yet.
- Chat history remains on the device; image gallery persistence is still local/in-memory.
- Configure production domain, HTTPS, authentication and rate limits before public release.

## License

Provided as-is for educational and portfolio purposes.
