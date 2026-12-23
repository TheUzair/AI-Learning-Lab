import logging
import os
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from web_chatbot.chatbot.controller import chatbot
from web_chatbot.chatbot.memory import load_history, save_history
from web_chatbot.logging_config import configure_logging

configure_logging(os.getenv("LOG_LEVEL", "INFO"))
logger = logging.getLogger("web_chatbot.api")

app = FastAPI(title="DevOps Chatbot API")

frontend_env = os.getenv("FRONTEND_URL", "")
frontend_urls = [
    url.strip().rstrip("/") for url in frontend_env.split(",") if url.strip()
]

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
] + frontend_urls

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    start = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        logger.exception(
            "Unhandled request error",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": 500,
                "duration_ms": duration_ms,
            },
        )
        raise

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "Request completed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    return response


class ChatMessage(BaseModel):
    message: str


@app.get("/")
async def read_root():
    return {"status": "ok", "message": "AI Chatbot API is operational"}


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/history")
async def get_chat_history():
    return {"history": load_history()}


@app.delete("/history")
async def clear_chat_history():
    save_history([])
    return {"status": "cleared", "history": []}


@app.post("/chat")
async def chat_endpoint(chat_message: ChatMessage):
    logger.info("Chat request received (chars=%d)", len(chat_message.message))
    bot_response = chatbot(chat_message.message)
    return {"response": bot_response}
