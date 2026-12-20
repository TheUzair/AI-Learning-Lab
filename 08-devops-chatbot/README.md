# 🐳 DevOps Web Chatbot (`08-devops-chatbot`)

A production-shaped evolution of [**Project 02 — Web Chatbot (Nova AI)**](../02-web-chatbot/) built for the DevOps sprint deliverable. It wraps the FastAPI + Next.js 16 chatbot with **Docker**, **Docker Compose**, **Nginx reverse proxy**, **HTTPS**, **JSON structured logging**, **request tracing (`X-Request-ID`)**, **rate limiting**, **automated tests/linting**, and **GitHub Actions CI**.

---

## 📑 Table of Contents

- [What Changed From Project 02](#-what-changed-from-project-02)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Quick Start (Docker Compose + HTTPS)](#-quick-start-docker-compose--https)
- [Verification & Observability Commands](#-verification--observability-commands)
- [API Reference](#-api-reference)
- [Testing & Linting](#-testing--linting)
- [GitHub Actions CI](#-github-actions-ci)
- [Cloud Deployment (Render Docker & Vercel)](#-cloud-deployment-render-docker--vercel)
- [Author & License](#-author--license)

---

## ✨ What Changed From Project 02

| Area | Project 02 (`02-web-chatbot`) | Project 08 (`08-devops-chatbot`) |
| :--- | :--- | :--- |
| **Containers** | Local Python / Node dev servers | Non-root backend `Dockerfile` (`python:3.11-slim` + `uv`) & multi-stage Next.js `standalone` `Dockerfile` (`node:22-alpine` + `pnpm`) |
| **Orchestration** | Run two terminals manually | Single `docker-compose.yml` running `backend`, `frontend`, and `nginx` with health-gated startup & named volume `chat_data` |
| **Reverse Proxy** | Browser hits `:8000` directly (CORS) | Nginx routes `/` → Next.js `:3000` and `/api/` → FastAPI `:8000` on the same origin |
| **HTTPS** | Local HTTP only | HTTP `80` → HTTPS `443` `301` redirect via TLS 1.2/1.3 (`mkcert` locally; managed TLS on Render/Vercel) |
| **Security & Limits** | CORS only | Non-root containers, security headers (`nosniff`, `DENY`, `strict-origin-when-cross-origin`), `server_tokens off`, and `10r/m` rate limit on `/api/chat` |
| **Logging & Tracing** | Plain-text Uvicorn logs | Stdlib JSON formatter (`timestamp`, `level`, `logger`, `message`, `request_id`, `method`, `path`, `status_code`, `duration_ms`) + `X-Request-ID` header |
| **Health Checks** | `GET /` only | Dedicated `GET /health` + Docker `HEALTHCHECK` + Render `healthCheckPath: /health` |
| **Config Safety** | `GROQ_API_KEY` checked at import time | Lazy Groq client init so tests, imports, and health checks never crash without a key |
| **Testing & CI** | Manual checks | `pytest` + `ruff` + `eslint` + Next.js build + Docker build check via `.github/workflows/devops-chatbot-ci.yml` |
| **Render Deploy** | Python buildpack (`runtime: python`) | Docker runtime (`runtime: docker`, `dockerfilePath: ./Dockerfile`) |

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    Client["Browser / curl<br/>(https://localhost)"]

    subgraph Compose ["Docker Compose Stack"]
        Nginx["Nginx 1.27-alpine<br/>(:80 → 301 :443)<br/>TLS + Headers + Rate Limit"]
        FE["Next.js 16 Standalone<br/>(:3000, non-root nextjs)"]
        BE["FastAPI + Uvicorn<br/>(:8000, non-root appuser)<br/>JSON Logs + X-Request-ID"]
        Vol[("chat_data Volume<br/>chat_history.json")]

        Nginx -- "/" --> FE
        Nginx -- "/api/* → /*" --> BE
        BE <--> Vol
    end

    Groq["Groq LPU Cloud<br/>(openai/gpt-oss-120b)"]

    Client --> Nginx
    BE -- "Groq SDK" --> Groq
```

---

## 📂 Project Structure

```text
08-devops-chatbot/
├── .dockerignore                  # Excludes venv, frontend, nginx, docs, secrets
├── .env.example                   # Backend env template (copy to .env)
├── .python-version                # Pinned Python 3.11+
├── Dockerfile                     # Non-root FastAPI + uv image with HEALTHCHECK
├── docker-compose.yml             # backend + frontend + nginx + chat_data volume
├── pyproject.toml                 # Dependencies (dev: pytest, httpx, ruff)
├── uv.lock                        # Locked Python dependencies
├── requirements.txt               # Exported requirements reference
├── render.yaml                    # Render Docker Blueprint
├── README.md                      # This documentation
├── DEPLOYMENT.md                  # Cloud deployment notes
├── src/
│   └── web_chatbot/
│       ├── __init__.py
│       ├── logging_config.py      # Zero-dependency JSON log formatter
│       ├── main.py                # FastAPI app, /health, X-Request-ID middleware
│       └── chatbot/
│           ├── controller.py      # Load → LLM → trim → save orchestration
│           ├── llm_client.py      # Lazy-initialized Groq client
│           └── memory.py          # Sliding-window JSON memory store
├── tests/
│   └── test_api.py                # Mocked FastAPI endpoint tests
├── nginx/
│   ├── nginx.conf                 # Reverse proxy, TLS, security headers, rate limit
│   └── certs/                     # Local mkcert TLS certs (gitignored!)
└── frontend/
    ├── .dockerignore
    ├── Dockerfile                 # Multi-stage Next.js standalone image
    ├── next.config.ts             # output: "standalone"
    ├── package.json
    ├── pnpm-lock.yaml
    └── app/                       # Next.js 16 App Router UI
```

GitHub Actions workflow lives at the **repository root**:
- [`../.github/workflows/devops-chatbot-ci.yml`](../.github/workflows/devops-chatbot-ci.yml)

---

## 📋 Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (with Docker Compose v2 / WSL2 on Windows)
- [`mkcert`](https://github.com/FiloSottile/mkcert) (for locally trusted HTTPS certificates)
- [Groq Cloud API Key](https://console.groq.com/keys)
- Optional (for local tests/linting outside Docker): [`uv`](https://docs.astral.sh/uv/), [Node.js 22+](https://nodejs.org/), [`pnpm`](https://pnpm.io/)

---

## 🚀 Quick Start (Docker Compose + HTTPS)

1. **Enter the project directory and create `.env`**:

   ```powershell
   cd 08-devops-chatbot
   Copy-Item .env.example .env
   # Edit .env and set GROQ_API_KEY=gsk_...
   ```

2. **Generate local HTTPS certificates** (gitignored under `nginx/certs/`):

   ```powershell
   # One-time CA trust (run in a normal non-Admin terminal on Windows)
   mkcert -install

   New-Item -ItemType Directory -Force -Path nginx\certs
   mkcert -cert-file nginx\certs\localhost.pem -key-file nginx\certs\localhost-key.pem localhost 127.0.0.1
   ```

3. **Build and launch the full stack**:

   ```powershell
   docker compose up --build -d
   ```

4. **Open the app**: Visit **[https://localhost](https://localhost)** in your browser.
   - Check the top navbar for **FastAPI Online** in green.
   - Send a chat message — requests flow through `https://localhost/api/chat` with zero CORS issues.

5. **Stop the stack** when finished:

   ```powershell
   docker compose down
   # Add -v only if you also want to delete the chat_data volume
   ```

---

## 🔍 Verification & Observability Commands

```powershell
# Check container states (wait for backend "healthy")
docker compose ps

# Validate Nginx configuration syntax
docker compose exec nginx nginx -t

# Verify HTTP -> HTTPS 301 redirect
curl.exe -I http://localhost

# Verify HTTPS health endpoint + X-Request-ID + security headers
# (Windows curl needs --ssl-no-revoke for local mkcert certs)
curl.exe --ssl-no-revoke -i https://localhost/api/health

# Tail structured JSON logs from FastAPI
docker compose logs -f backend
```

Sample backend JSON log output:

```json
{"timestamp": "2026-12-20T16:04:44.342009+00:00", "level": "INFO", "logger": "web_chatbot.api", "message": "Chat request received (chars=95)"}
{"timestamp": "2026-12-20T16:04:47.924037+00:00", "level": "INFO", "logger": "web_chatbot.api", "message": "Request completed", "request_id": "133b308b89df599acb871c401a93554c", "method": "POST", "path": "/chat", "status_code": 200, "duration_ms": 3608.92}
```

> **Note:** Raw user prompt text and API keys are never logged — only request metadata and message character length.

---

## 🔌 API Reference

Accessible externally through Nginx at `https://localhost/api/...` (Nginx strips the `/api` prefix before proxying to FastAPI `:8000`):

| Method | External Path | Internal FastAPI Path | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/` | `/` | Root status check (`{"status": "ok", "message": "..."}`) |
| `GET` | `/api/health` | `/health` | Container & cloud liveness check (`{"status": "ok"}`) |
| `POST` | `/api/chat` | `/chat` | Sends a message (rate-limited by Nginx to `10r/m`, burst `5`) |
| `GET` | `/api/history` | `/history` | Returns saved conversation history |
| `DELETE` | `/api/history` | `/history` | Clears saved conversation history |

---

## 🧪 Testing & Linting

```powershell
# Backend (from 08-devops-chatbot/)
uv sync --frozen
uv run ruff check src tests
uv run pytest -v

# Frontend (from 08-devops-chatbot/frontend/)
pnpm install --frozen-lockfile
pnpm lint
```

---

## ⚙️ GitHub Actions CI

Defined in [`../.github/workflows/devops-chatbot-ci.yml`](../.github/workflows/devops-chatbot-ci.yml), running on pushes and pull requests to `main` touching `08-devops-chatbot/**` or the workflow file:

1. **`backend-ci`**: `uv sync --frozen` → `ruff check src tests` → `pytest -v` (with `GROQ_API_KEY: dummy-ci-key` and mocked LLM calls).
2. **`frontend-ci`**: `pnpm install --frozen-lockfile` → `pnpm lint` → `pnpm build` (with `NEXT_PUBLIC_API_URL: /api`).
3. **`docker-build`** (`needs: [backend-ci, frontend-ci]`): Validates both `Dockerfile`s build cleanly via Docker Buildx (`push: false`).

---

## 🌐 Cloud Deployment (Render Docker & Vercel)

- **Backend (Render)**: [`render.yaml`](render.yaml) is configured for `runtime: docker`, `rootDir: 08-devops-chatbot`, `dockerfilePath: ./Dockerfile`, and `healthCheckPath: /health`. Keep `GROQ_API_KEY` (secret), `GROQ_MODEL`, and optional `FRONTEND_URL` set in the Render dashboard.
- **Frontend (Vercel)**: Set **Root Directory** to `08-devops-chatbot/frontend` and keep `NEXT_PUBLIC_API_URL` set to your `https://<service>.onrender.com` URL (**without** trailing `/api`, since Render does not sit behind your local Nginx proxy).

---

## 👨‍💻 Author & License

- **Author**: Mohd Uzair ([@TheUzair](https://github.com/TheUzair))
- **Repository**: [TheUzair/AI-Learning-Lab](https://github.com/TheUzair/AI-Learning-Lab)
- **License**: MIT
