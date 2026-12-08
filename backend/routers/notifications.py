from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from ..config import Settings, get_settings
from ..database import get_session
from ..services.notifier_service import send_daily_notification
from ..models import NotificationLog

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("/test")
async def test_notification(
    settings: Settings = Depends(get_settings), session: Session = Depends(get_session)
) -> dict[str, bool | str]:
    sent = await send_daily_notification(session, settings)
    latest = session.exec(select(NotificationLog).order_by(NotificationLog.sent_at.desc())).first()
    if sent:
        message = "Alerta enviada a Telegram."
    elif latest and latest.error:
        message = f"Telegram rechazó el envío: {latest.error}"
    else:
        message = "Telegram no está configurado o el bot aún no está disponible."
    return {"sent": sent, "message": message}
