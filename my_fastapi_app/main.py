import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.api import api_router
from api.v1.endpoints.privacy import privacy_router
from core.secure_logger import setup_secure_logging
from db.session import engine, Base
from models import users
import logging

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Currency Converter API",
    description="Конвертація валют і модуль приватності (GDPR)",
    version="1.0.0"
)

# CORS: дозволяє «Try it out» із сайту документації (mkdocs serve на порту 8001).
CORS_ALLOW_ORIGINS = os.getenv("CORS_ALLOW_ORIGINS", "http://localhost:8001,http://127.0.0.1:8001")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS.split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-User-Id"],
)


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
    """Необроблені помилки віддаються у спільній схемі Error контракту."""
    return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})


app.include_router(api_router, prefix="/api/v1")
app.include_router(privacy_router, prefix="/api/v1")

logger = logging.getLogger("api")

setup_secure_logging()

@app.post("/api/v1/auth/test-login-log")
async def demo_login_log(data: dict):
    logger.info(f"User login attempt: email={data.get('email')}, phone={data.get('phone')}, token={data.get('token')}")
    return {"status": "ok"}