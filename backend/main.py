from contextlib import asynccontextmanager
from datetime import date
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session
from starlette.middleware.sessions import SessionMiddleware

from . import auth
from .bot.telegram_bot import start_bot, stop_bot
from .config import get_settings
from .database import engine, init_db, seed_if_empty
from .routers import dashboard, holidays, items, notifications
from .services.holiday_service import sync_holidays
from .services.notifier_service import send_daily_notification

logging.basicConfig(level=logging.INFO)
settings = get_settings()
scheduler = AsyncIOScheduler(timezone=settings.timezone)


async def scheduled_holiday_sync() -> None:
    with Session(engine) as session:
        await sync_holidays(session, settings, [date.today().year, date.today().year + 1])


async def scheduled_notification() -> None:
    with Session(engine) as session:
        await send_daily_notification(session, settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_if_empty()
    with Session(engine) as session:
        await sync_holidays(session, settings)
    scheduler.add_job(scheduled_holiday_sync, "cron", day=1, hour=2, minute=0, id="holiday-sync", replace_existing=True)
    scheduler.add_job(
        scheduled_notification,
        "cron",
        hour=settings.notification_hour_value,
        minute=settings.notification_minute,
        id="daily-notification",
        replace_existing=True,
    )
    scheduler.start()
    await start_bot(settings)
    yield
    await stop_bot()
    scheduler.shutdown(wait=False)


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None if settings.auth_enabled else "/docs",
    redoc_url=None if settings.auth_enabled else "/redoc",
    openapi_url=None if settings.auth_enabled else "/openapi.json",
)
if settings.auth_enabled:
    auth.register_provider(settings)
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.session_secret,
        session_cookie="munnin_session",
        max_age=60 * 60 * 24 * 30,
        same_site="lax",
        https_only=settings.public_url.startswith("https://"),
    )
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
for module in (dashboard, items, holidays, notifications):
    app.include_router(module.router, dependencies=[Depends(auth.require_user)])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
