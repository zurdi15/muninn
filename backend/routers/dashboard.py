from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlmodel import Session, func, select

from ..database import get_session
from ..models import Holiday, Item, ItemStatus

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
def dashboard(session: Session = Depends(get_session)) -> dict:
    today = date.today()
    items = list(session.exec(select(Item).where(Item.status != ItemStatus.done).order_by(Item.created_at.desc())).all())
    holidays = list(
        session.exec(
            select(Holiday).where(Holiday.date >= today, Holiday.date <= today + timedelta(days=183)).order_by(Holiday.date)
        ).all()
    )
    serialized_items = [item.model_dump(mode="json") for item in items]
    memory = []
    for holiday in holidays:
        assigned = [item for item in items if item.holiday_id == holiday.id or item.due_date == holiday.date]
        payload = holiday.model_dump(mode="json")
        payload["days_until"] = (holiday.date - today).days
        payload["assigned_items"] = [item.model_dump(mode="json") for item in assigned]
        memory.append(payload)
    return {
        "memory": memory,
        "pending": [item for item in serialized_items if item["kind"] == "pending"],
        "ideas": [item for item in serialized_items if item["kind"] == "idea"],
        "events": [item for item in serialized_items if item["kind"] == "event"],
    }
