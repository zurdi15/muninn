from collections.abc import Awaitable, Callable
import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from sqlmodel import Session, select

from ..config import Settings
from ..database import engine
from ..models import Item, ItemKind, ItemStatus
from ..services.notifier_service import build_daily_message, upcoming_holidays

logger = logging.getLogger(__name__)
_application: Application | None = None


def _authorized(update: Update, settings: Settings) -> bool:
    return bool(
        settings.telegram_allowed_chat_id is not None
        and update.effective_chat
        and update.effective_chat.id == settings.telegram_allowed_chat_id
    )


async def send_message(chat_id: int, text: str) -> tuple[bool, str | None]:
    if _application is None:
        return False, "Telegram bot is not running"
    try:
        await _application.bot.send_message(chat_id=chat_id, text=text)
        return True, None
    except Exception as exc:  # Telegram errors are logged and persisted, not propagated to scheduler.
        logger.exception("Telegram send failed")
        return False, str(exc)


def create_application(settings: Settings) -> Application | None:
    if not settings.telegram_bot_token or settings.telegram_allowed_chat_id is None:
        return None
    application = Application.builder().token(settings.telegram_bot_token).build()

    async def command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not _authorized(update, settings):
            return
        command_name = update.message.text.split()[0].lower() if update.message else ""
        if command_name == "/start":
            await update.message.reply_text("✅ Muninn conectado. Ya puedes enviarme ideas o usar /hoy, /puentes, /pendientes e /ideas.")
            return
        with Session(engine) as session:
            if command_name == "/hoy":
                text = build_daily_message(session)
            elif command_name == "/puentes":
                holidays = upcoming_holidays(session, days=90)
                text = "\n".join(f"🎉 {holiday.date:%d/%m}: {holiday.name}" for holiday in holidays)
                text = text or "No hay festivos próximos."
            elif command_name == "/pendientes":
                items = session.exec(select(Item).where(Item.status != ItemStatus.done).order_by(Item.priority.desc())).all()
                text = "\n".join([f"📌 {item.title}" for item in items]) or "No hay pendientes."
            elif command_name == "/ideas":
                items = session.exec(select(Item).where(Item.kind == ItemKind.idea, Item.status != ItemStatus.done)).all()
                text = "\n".join([f"💡 {item.title}" for item in items]) or "No hay ideas."
            else:
                text = "Usa /hoy, /pendientes o /ideas."
        await update.message.reply_text(text)

    async def inbox(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not _authorized(update, settings) or not update.message or not update.message.text:
            return
        with Session(engine) as session:
            session.add(Item(title=update.message.text.strip(), kind=ItemKind.pending, status=ItemStatus.inbox))
            session.commit()
        await update.message.reply_text(f"✅ Guardado en Inbox: {update.message.text.strip()}")

    application.add_handler(CommandHandler(["start", "hoy", "pendientes", "ideas", "puentes"], command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, inbox))
    return application


async def start_bot(settings: Settings) -> Application | None:
    global _application
    _application = create_application(settings)
    if _application is None:
        return None
    await _application.initialize()
    await _application.start()
    if _application.updater:
        await _application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    return _application


async def stop_bot() -> None:
    global _application
    if _application is None:
        return
    if _application.updater and _application.updater.running:
        await _application.updater.stop()
    await _application.stop()
    await _application.shutdown()
    _application = None
