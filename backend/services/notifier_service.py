from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
import logging

from sqlmodel import Session, select

from ..config import Settings
from ..models import Holiday, Item, ItemStatus, NotificationLog
from .bifrost import send_notification

logger = logging.getLogger(__name__)

# Days before a holiday or an expiry when Muninn speaks up.
LEAD_DAYS = {60, 45, 30, 15, 7}


@dataclass
class Notice:
    title: str
    body: str
    status: str  # info: the day's summary · warn: something is running out of time

    @property
    def text(self) -> str:
        return f"{self.title}\n{self.body}"


def build_daily_message(session: Session, target: date | None = None) -> Notice | None:
    """The day's holidays and tasks; None when the day has neither."""
    target = target or date.today()
    items = session.exec(
        select(Item).where(Item.status != ItemStatus.done, Item.due_date == target).order_by(Item.priority.desc())
    ).all()
    holidays = session.exec(select(Holiday).where(Holiday.date == target)).all()
    lines: list[str] = []
    if holidays:
        lines.append("Festivo: " + ", ".join(h.name for h in holidays))
    if items:
        lines.append("Tareas de hoy:")
        lines.extend(f"- {item.title}" for item in items)
    if not lines:
        return None
    return Notice(f"Muninn · {target:%d/%m/%Y}", "\n".join(lines), "info")


def build_deadline_notice(session: Session, today: date | None = None) -> Notice | None:
    """Empty holidays and expiring items exactly LEAD_DAYS away; None when there are none."""
    today = today or date.today()
    lines: list[str] = []
    holidays = session.exec(
        select(Holiday).where(Holiday.date >= today, Holiday.date <= today + timedelta(days=max(LEAD_DAYS)))
    ).all()
    for holiday in holidays:
        days = (holiday.date - today).days
        if days in LEAD_DAYS:
            assigned = session.exec(
                select(Item).where(Item.holiday_id == holiday.id, Item.status != ItemStatus.done)
            ).first()
            if assigned is None:
                lines.append(f"Faltan {days} días para {holiday.name} ({holiday.bridge_days} días libres) y sigue vacío.")
    items = session.exec(select(Item).where(Item.status != ItemStatus.done, Item.expiration_date.is_not(None))).all()
    for item in items:
        days = (item.expiration_date - today).days if item.expiration_date else -1
        if days in LEAD_DAYS:
            lines.append(f"«{item.title}» caduca en {days} días.")
    if not lines:
        return None
    title = lines[0].rstrip(".") if len(lines) == 1 else f"{len(lines)} plazos se acercan"
    return Notice(title, "\n".join(lines), "warn")


async def send_daily_notification(session: Session, settings: Settings, *, force: bool = False) -> bool:
    """Deadlines first, else the day's summary. A quiet day sends nothing, unless `force`
    (the test button), which sends the summary even when it is empty."""
    if not settings.notify_enabled:
        return False
    today = date.today()
    notice = build_deadline_notice(session, today) or build_daily_message(session, today)
    if notice is None:
        if not force:
            return False
        notice = Notice(f"Muninn · {today:%d/%m/%Y}", "No tienes tareas para hoy.", "info")
    day_key = datetime.now(timezone.utc).date()
    already_sent = session.exec(
        select(NotificationLog).where(
            NotificationLog.sent_at >= datetime.combine(day_key, time.min, tzinfo=timezone.utc),
            NotificationLog.message == notice.text,
            NotificationLog.success.is_(True),
        )
    ).first()
    if already_sent:
        return True
    success, error = await send_notification(
        settings, notice.title, notice.body, status=notice.status, tag=f"muninn:{today.isoformat()}"
    )
    session.add(NotificationLog(message=notice.text, success=success, error=error))
    session.commit()
    return success


def upcoming_holidays(session: Session, days: int = 14) -> list[Holiday]:
    today = date.today()
    return list(
        session.exec(
            select(Holiday).where(Holiday.date >= today, Holiday.date <= today + timedelta(days=days)).order_by(Holiday.date)
        ).all()
    )
