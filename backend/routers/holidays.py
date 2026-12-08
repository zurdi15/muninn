from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ..config import Settings, get_settings
from ..database import get_session
from ..models import Holiday, HolidayCreate, HolidayUpdate
from ..services.holiday_service import sync_holidays

router = APIRouter(prefix="/holidays", tags=["holidays"])


@router.get("", response_model=list[Holiday])
def list_holidays(year: int | None = None, session: Session = Depends(get_session)) -> list[Holiday]:
    statement = select(Holiday).order_by(Holiday.date)
    if year:
        statement = statement.where(Holiday.date >= date(year, 1, 1), Holiday.date < date(year + 1, 1, 1))
    return list(session.exec(statement).all())


@router.post("", response_model=Holiday, status_code=201)
def create_holiday(payload: HolidayCreate, session: Session = Depends(get_session)) -> Holiday:
    holiday = Holiday.model_validate(payload)
    session.add(holiday)
    session.commit()
    session.refresh(holiday)
    return holiday


@router.get("/{holiday_id}", response_model=Holiday)
def get_holiday(holiday_id: int, session: Session = Depends(get_session)) -> Holiday:
    holiday = session.get(Holiday, holiday_id)
    if holiday is None:
        raise HTTPException(404, "Holiday not found")
    return holiday


@router.post("/sync")
async def sync(settings: Settings = Depends(get_settings), session: Session = Depends(get_session)) -> dict[str, int]:
    return {"added": await sync_holidays(session, settings)}


@router.patch("/{holiday_id}", response_model=Holiday)
def update_holiday(holiday_id: int, payload: HolidayUpdate, session: Session = Depends(get_session)) -> Holiday:
    holiday = session.get(Holiday, holiday_id)
    if holiday is None:
        raise HTTPException(404, "Holiday not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(holiday, key, value)
    session.add(holiday)
    session.commit()
    session.refresh(holiday)
    return holiday


@router.delete("/{holiday_id}", status_code=204)
def delete_holiday(holiday_id: int, session: Session = Depends(get_session)) -> None:
    holiday = session.get(Holiday, holiday_id)
    if holiday is None:
        raise HTTPException(404, "Holiday not found")
    session.delete(holiday)
    session.commit()
