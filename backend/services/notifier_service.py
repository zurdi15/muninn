from datetime import date, datetime, time, timedelta, timezone
import logging

from sqlmodel import Session, select

from ..config import Settings
from ..models import Holiday, Item, ItemStatus, NotificationLog

logger = logging.getLogger(__name__)


def build_daily_message(session: Session, target: date | None = None) -> str:
    target = target or date.today()
    items = session.exec(
        select(Item).where(Item.status != ItemStatus.done, Item.due_date == target).order_by(Item.priority.desc())
    ).all()
    holidays = session.exec(select(Holiday).where(Holiday.date == target)).all()
    lines = [f"📅 Munnin · {target:%d/%m/%Y}"]
    if holidays:
        lines.append("🎉 Festivo: " + ", ".join(h.name for h in holidays))
    lines.append("✅ Tareas de hoy:" if items else "✅ No tienes tareas para hoy.")
    lines.extend(f"• {item.title}" for item in items)
    return "\n".join(lines)


async def send_daily_notification(session: Session, settings: Settings) -> bool:
    from ..bot.telegram_bot import send_message

    if settings.telegram_allowed_chat_id is None:
        return False
    today = date.today()
    targets = {60, 45, 30, 15, 7}
    lines: list[str] = []
    holidays = session.exec(select(Holiday).where(Holiday.date >= today, Holiday.date <= today + timedelta(days=60))).all()
    for holiday in holidays:
        days = (holiday.date - today).days
        if days in targets:
            assigned = session.exec(select(Item).where(Item.holiday_id == holiday.id, Item.status != ItemStatus.done)).first()
            if assigned is None:
                lines.append(f"⏳ Faltan {days} días para {holiday.name} ({holiday.bridge_days} días libres) y sigue vacío.")
    items = session.exec(select(Item).where(Item.status != ItemStatus.done, Item.expiration_date.is_not(None))).all()
    for item in items:
        days = (item.expiration_date - today).days if item.expiration_date else -1
        if days in targets:
            lines.append(f"⚠️ «{item.title}» caduca en {days} días.")
    message = "\n".join(lines) if lines else build_daily_message(session)
    day_key = datetime.now(timezone.utc).date()
    already_sent = session.exec(
        select(NotificationLog).where(
            NotificationLog.sent_at >= datetime.combine(day_key, time.min, tzinfo=timezone.utc),
            NotificationLog.message == message,
            NotificationLog.success.is_(True),
        )
    ).first()
    if already_sent:
        return already_sent.success
    success, error = await send_message(settings.telegram_allowed_chat_id, message)
    session.add(NotificationLog(message=message, success=success, error=error))
    session.commit()
    return success


def upcoming_holidays(session: Session, days: int = 14) -> list[Holiday]:
    today = date.today()
    return list(
        session.exec(
            select(Holiday).where(Holiday.date >= today, Holiday.date <= today + timedelta(days=days)).order_by(Holiday.date)
        ).all()
    )
