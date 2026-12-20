# 🚀 Deployment Guide: Dockerized FastAPI on Render & Next.js on Vercel

This guide covers deploying **`08-devops-chatbot`**:
- **Backend**: FastAPI container (`Dockerfile`, non-root `appuser`, `uv`, JSON structured logs, `/health`) on **Render** — Live: [`https://web-chatbot-api-rgdu.onrender.com`](https://web-chatbot-api-rgdu.onrender.com)
- **Frontend**: Next.js 16 on **Vercel** — Live: [`https://ai-learning-lab-delta.vercel.app`](https://ai-learning-lab-delta.vercel.app/)
- **Local stack**: Full `docker-compose.yml` + Nginx reverse proxy + `mkcert` HTTPS (see [`README.md`](README.md))

---

## 📋 Prerequisites

1. Repository pushed to GitHub (`TheUzair/AI-Learning-Lab`) with `08-devops-chatbot/` merged to `main`.
2. A free [Render](https://render.com/) account.
3. A free [Vercel](https://vercel.com/) account.
4. Your [Groq Cloud API Key](https://console.groq.com/keys).

---

## Part 1: Deploy FastAPI Backend (Docker) on Render

### Option A: Switch an Existing Render Service (`web-chatbot-api`)

1. Open your [Render Dashboard](https://dashboard.render.com/) → select **`web-chatbot-api`** → **Settings**.
2. First check **Source** → **Edit** to see if your workspace allows changing **Runtime / Language** from `Python 3` to **`Docker`** (with Dockerfile path `./Dockerfile`).
3. Set **Root Directory** to `08-devops-chatbot` and **Health Check Path** to `/health`.
4. Confirm **Environment Variables** include:
   - `GROQ_API_KEY` = `gsk_...` *(secret)*
   - `GROQ_MODEL` = `openai/gpt-oss-120b`
   - `FRONTEND_URL` = *(optional, for custom domains outside `*.vercel.app`)*
   - You can remove `PYTHON_VERSION` (Python `3.11-slim` is now pinned in `Dockerfile`).
5. **Save & Deploy**.

> **Can't edit Runtime in Settings?**
> Render's UI doesn't always expose a Runtime dropdown on existing services not managed by a Blueprint. Either:
> - **Sync via Blueprint**: Connect [`render.yaml`](render.yaml) (which specifies `runtime: docker`, `rootDir: 08-devops-chatbot`, `dockerfilePath: ./Dockerfile`, `healthCheckPath: /health`), **or**
> - **Create a new Web Service** with **Runtime: `Docker`** from the start, copy over the env vars, verify it works, and delete the old service (you'll get a new `*.onrender.com` URL — update `NEXT_PUBLIC_API_URL` on Vercel if you do this).

### Option B: Create a New Docker Web Service

| Field | Value | Notes |
| :--- | :--- | :--- |
| **Name** | `web-chatbot-api` | Or any unique name |
| **Region** | `Singapore` (or closest to you) | |
| **Branch** | `main` | Ensure PR is merged to `main` first |
| **Root Directory** | `08-devops-chatbot` | Monorepo subfolder |
| **Language / Runtime** | **`Docker`** | Uses `./Dockerfile` automatically |
| **Dockerfile Path** | `./Dockerfile` | Relative to Root Directory |
| **Health Check Path** | `/health` | Returns `{"status":"ok"}` |
| **Instance Type** | **Free** | |

### Verify Render Deployment

1. Open [`https://web-chatbot-api-rgdu.onrender.com/health`](https://web-chatbot-api-rgdu.onrender.com/health) → `{"status":"ok"}`.
2. Open [`https://web-chatbot-api-rgdu.onrender.com/docs`](https://web-chatbot-api-rgdu.onrender.com/docs) → interactive Swagger UI.
3. Open **Logs** in Render → confirm structured JSON lines containing `timestamp`, `level`, `request_id`, `method`, `path`, `status_code`, and `duration_ms`.

> **Note on persistent memory:** Render Free tier uses an ephemeral filesystem — `chat_history.json` resets on redeploys/restarts. Production persistence requires a managed database or persistent disk.

---

## Part 2: Deploy Next.js Frontend on Vercel

1. Go to your [Vercel Dashboard](https://vercel.com/dashboard) → select your existing chatbot project (or **Add New... → Project** → `TheUzair/AI-Learning-Lab`).
2. **Settings → General → Root Directory**: set to **`08-devops-chatbot/frontend`**.
3. **Settings → Environment Variables**:
   - `NEXT_PUBLIC_API_URL` = `https://web-chatbot-api-rgdu.onrender.com` *(no trailing slash, and **no** `/api` — Vercel talks directly to Render, not through your local Nginx proxy).*
4. Trigger a **Redeploy** (`NEXT_PUBLIC_*` variables are baked in at build time).
5. Open [`https://ai-learning-lab-delta.vercel.app/`](https://ai-learning-lab-delta.vercel.app/) and verify the green **FastAPI Online** badge and chat responses.

---

## Part 3: Dynamic CORS

In [`08-devops-chatbot/src/web_chatbot/main.py`](src/web_chatbot/main.py), CORS dynamically allows:
- `http://localhost:3000` and `http://127.0.0.1:3000`
- All `https://*.vercel.app` deployments (`allow_origin_regex`)
- Any comma-separated custom domains set via `FRONTEND_URL`

*(When running locally with `docker-compose.yml` + Nginx, `NEXT_PUBLIC_API_URL=/api` keeps frontend and backend on the same origin `https://localhost`, avoiding CORS completely.)*

---

## 🛠️ Troubleshooting

1. **Render deploy fails right after changing Root Directory to `08-devops-chatbot`:**
   Make sure the PR adding `08-devops-chatbot/` is **merged to `main`** before deploying from `main`.
2. **Render cold starts (~30–50s):**
   Free-tier services spin down after 15 minutes of inactivity; the frontend status badge shows `Connecting...` until the container wakes up.
3. **Vercel 404 on API calls:**
   Verify `NEXT_PUBLIC_API_URL` has no trailing `/` or `/api`, then click **Redeploy** on Vercel.
4. **CORS errors on a custom domain:**
   Add `FRONTEND_URL=https://your-custom-domain.com` in Render environment variables.
