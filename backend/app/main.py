from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.users import router as users_router
from app.core.config import SECRET_KEY_PLACEHOLDER, settings


def validate_secret_key(app_env: str, secret_key: str) -> None:
    if app_env.lower() != "development" and (
        secret_key == SECRET_KEY_PLACEHOLDER or len(secret_key) < 32
    ):
        raise RuntimeError("SECRET_KEY must be at least 32 characters and not the placeholder outside development")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    validate_secret_key(settings.app_env, settings.secret_key)
    yield

app = FastAPI(title="RA Artwork Approval Portal", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(users_router, prefix="/api/users", tags=["users"])
