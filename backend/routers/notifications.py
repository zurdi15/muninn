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
    if not settings.notify_enabled:
        return {"sent": False, "message": "Los avisos no están configurados: faltan BIFROST_URL y BIFROST_NOTIFY_TOKEN."}
    sent = await send_daily_notification(session, settings, force=True)
    latest = session.exec(select(NotificationLog).order_by(NotificationLog.sent_at.desc())).first()
    if sent:
        message = "Aviso enviado a Bifrost."
    elif latest and latest.error:
        message = f"Bifrost rechazó el aviso: {latest.error}"
    else:
        message = "No se pudo enviar el aviso."
    return {"sent": sent, "message": message}
