# AI Chat & Image Generator

<p align="center">
  <strong>Flutter desktop/mobile client + FastAPI backend + OpenRouter AI gateway</strong><br/>
  A full-stack learning project demonstrating AI chat and text-to-image generation with server-side provider credentials.
</p>

## Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Clone the Repository](#clone-the-repository)
- [Backend Setup](#backend-setup)
- [Backend Configuration](#backend-configuration)
- [Backend API](#backend-api)
- [Run Backend Tests](#run-backend-tests)
- [Flutter Client Setup](#flutter-client-setup)
- [Platform API URLs](#platform-api-urls)
- [Run the Flutter App](#run-the-flutter-app)
- [Quality Checks and Build](#quality-checks-and-build)
- [Security Model](#security-model)
- [Current Limitations](#current-limitations)
- [Troubleshooting](#troubleshooting)
- [Development Roadmap](#development-roadmap)
- [License](#license)

## Overview
**AI Chat & Image Generator** is a full-stack application with a Flutter client and a Python FastAPI backend. The client provides an interface for AI conversations and image generation. The backend validates requests and communicates with OpenRouter so the provider API key remains on the server instead of being embedded in the Flutter application.

The project is designed to demonstrate client/server separation, API integration, state management, local conversation persistence, backend request validation, and automated quality checks.

## Key Features

### AI Chat
- Send text prompts to a configurable chat model through the backend.
- Maintain conversation context by sending message history with requests.
- Persist chat history locally in the Flutter app.
- Show a typing/loading state while the backend is processing a response.
- Display user-friendly errors when a request fails.
- Clear the local conversation when needed.

### Image Generation
- Submit a text prompt to the backend image endpoint.
- Use a configurable image model through OpenRouter.
- Receive image data and render it in the Flutter interface.
- Display generated images in an in-app gallery.
- Select an image to view it more closely with its prompt.

Model availability and provider billing depend on the OpenRouter account and the selected model. Confirm current availability and pricing before enabling real image-generation requests.

### Application Experience
- Provider-based Flutter state management.
- Light and dark themes.
- Separate chat and image-generation screens.
- Windows desktop runner included.
- FastAPI health endpoint and interactive API documentation.
- Automated backend and Flutter quality checks in GitHub Actions.

## System Architecture

```text
┌──────────────────────────────────┐
│          Flutter Client          │
│                                  │
│  Chat UI       Image Gallery     │
│       Provider / State           │
│       HTTP Backend Client        │
└────────────────┬─────────────────┘
                 │ HTTP + JSON
                 ▼
┌──────────────────────────────────┐
│           FastAPI API            │
│                                  │
│  /health                         │
│  /api/chat                       │
│  /api/images                     │
│                                  │
│  Validation · Timeouts · Limits  │
└────────────────┬─────────────────┘
                 │ Server-side key
                 ▼
┌──────────────────────────────────┐
│            OpenRouter            │
│       Chat and Image Models      │
└──────────────────────────────────┘
```

The Flutter client knows only the backend base URL. The OpenRouter secret is read by the backend from its environment configuration.

## Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Client | Flutter / Dart | Cross-platform UI |
| State management | Provider | Chat and image state |
| Local persistence | SharedPreferences | Local chat history |
| Client networking | HTTP | Calls the FastAPI backend |
| Backend | Python / FastAPI | API routes and request handling |
| Validation | Pydantic | Request schema validation |
| AI provider | OpenRouter | Model access |
| Testing | pytest / Flutter test | Backend and client checks |
| CI | GitHub Actions | Automated quality workflow |
| Container support | Docker | Backend container build |

## Repository Structure

```text
AI_CHAT_IMAGE_APP/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application and routes
│   │   ├── settings.py       # Environment-based configuration
│   │   ├── schemas.py        # Request/response validation
│   │   └── ...               # Provider gateway and supporting modules
│   ├── tests/                # Backend API tests
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── lib/
│   ├── config/               # Client configuration (backend URL)
│   ├── models/               # Chat and image models
│   ├── providers/            # Flutter state management
│   ├── screens/              # Chat and image UI
│   ├── services/             # Flutter-to-backend HTTP client
│   ├── widgets/              # Reusable UI components
│   └── main.dart
├── test/                     # Flutter tests
├── windows/                  # Windows desktop runner
├── .github/workflows/        # CI quality checks
├── pubspec.yaml
└── README.md
```

## Prerequisites
- Flutter SDK matching the version configured in `.github/workflows/quality.yml`.
- Python 3.11 or newer (use a supported Python version for the backend dependencies).
- Git.
- An OpenRouter account and a key with access to the models you configure.
- Windows desktop development tools if building for Windows.

## Clone the Repository
```bash
git clone https://github.com/nurul-00/AI_CHAT_IMAGE_APP.git
cd AI_CHAT_IMAGE_APP
```

## Backend Setup

Create a virtual environment from the repository root.

### Windows PowerShell
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS / Linux
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` and set your OpenRouter key. Never share this file or commit it to Git.

Start the backend from the `backend/` directory:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Useful local endpoints:
- Health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## Backend Configuration

The backend reads configuration from environment variables. Review `.env.example` for the current supported names and defaults.

Common settings include:
- `OPENROUTER_API_KEY` — private provider credential; keep secret.
- `CHAT_MODEL` — model identifier for chat requests.
- `IMAGE_MODEL` — model identifier for image requests.
- `OPENROUTER_SITE_URL` — optional application attribution URL.
- `APP_TITLE` — application attribution title.
- `CORS_ORIGINS` — allowed browser origins.

Do not paste real API keys into issues, pull requests, screenshots, or chat messages. Use a local untracked `.env` file for development and a secret manager for deployment.

## Backend API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health response |
| POST | `/api/chat` | Submit a chat request and conversation context |
| POST | `/api/images` | Submit an image-generation prompt |

Open `/docs` while the backend is running to inspect the exact request schemas and response models. Request fields and constraints are defined by the backend code and should be treated as the source of truth.

## Run Backend Tests
From the `backend/` directory with the virtual environment active:
```bash
pytest -q
```

The automated tests use a mocked provider gateway. They validate backend behavior without requiring a live OpenRouter call or a paid API request.

## Flutter Client Setup
Open a second terminal at the repository root:

```bash
flutter pub get
```

The client receives the backend URL at build/run time using the `API_BASE_URL` Dart define. Do not put the OpenRouter key in Flutter configuration.

## Platform API URLs

| Target | Example backend URL |
|---|---|
| Windows / macOS / Linux desktop on the same computer | `http://127.0.0.1:8000` |
| Android emulator | `http://10.0.2.2:8000` |
| iOS simulator | `http://127.0.0.1:8000` |
| Physical phone | `http://YOUR_COMPUTER_LAN_IP:8000` |
| Production | Your HTTPS backend domain |

For a physical phone, both devices must be able to reach each other over the network. Configure the backend host and firewall appropriately. Do not use a localhost URL from a physical phone to refer to the development computer.

## Run the Flutter App

Windows desktop:
```powershell
flutter run -d windows --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

Android emulator:
```bash
flutter run -d <device-id> --dart-define=API_BASE_URL=http://10.0.2.2:8000
```

Replace the device ID and URL with values appropriate to the selected target.

## Quality Checks and Build

From the repository root:
```bash
flutter analyze
flutter test
python -m pytest backend/tests -v
```

Build a Windows release:
```bash
flutter build windows --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

The GitHub Actions workflow also runs the configured backend and Flutter quality checks. A green CI run validates the checks in that workflow; it does not establish production security or live provider billing availability.

## Security Model

- The Flutter client contains only the backend URL, not the OpenRouter API key.
- The provider key is stored in the backend environment.
- Backend request schemas validate incoming payloads.
- Provider calls use server-side timeouts and sanitized error handling.
- CORS should be restricted to trusted browser origins when deployed.
- The current rate limiter is process-local and is not a distributed limiter.
- Authentication and per-user authorization are not implemented.
- Local chat history is stored on the client device.

Before public deployment, add authentication, per-user quotas, a shared/distributed rate limiter, abuse monitoring, HTTPS, managed secrets, and an operational logging strategy. Never expose the development server directly to untrusted users.

## Current Limitations
- No authentication or persistent server-side user accounts.
- Chat history is local to the client device.
- Rate limiting is basic and process-local.
- Production deployment requires HTTPS, managed secrets, stronger abuse prevention, monitoring, and access control.
- Image model availability and billing depend on the configured provider account.
- A local development URL is not suitable for a public production build.

## Troubleshooting

| Problem | What to check |
|---|---|
| Flutter cannot connect | Confirm the backend is running and the client URL matches the target device |
| Backend returns configuration error | Check the backend environment variable names and restart the server |
| Provider authentication fails | Verify the key privately in the backend environment; never paste it into source |
| Request is rejected | Inspect the request schema in `/docs` and backend logs |
| Android emulator cannot reach localhost | Use `10.0.2.2` to reach the host machine |
| Image generation fails | Confirm model availability, provider support, and account billing settings |

## Development Roadmap
1. Add authentication and per-user authorization.
2. Replace process-local rate limiting with a shared store for multi-worker deployment.
3. Add request quotas and abuse monitoring.
4. Pin all dependency versions and keep lockfiles current.
5. Add integration tests for the complete client/backend workflow.
6. Add a deployment guide with HTTPS and managed secrets.
7. Add screenshots or a short demo video from the current app.
8. Document model selection and provider-specific behavior.

## License
No explicit open-source license is currently specified. Unless a license is added, the source remains subject to the repository owner's rights. Contact the owner before reuse or redistribution.
