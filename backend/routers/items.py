from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ..database import get_session
from ..models import Holiday, Item, ItemCreate, ItemStatus, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


@router.get("", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    due_date: date | None = Query(default=None),
    session: Session = Depends(get_session),
) -> list[Item]:
    statement = select(Item).order_by(Item.priority.desc(), Item.created_at.desc())
    if status:
        statement = statement.where(Item.status == status)
    if due_date:
        statement = statement.where(Item.due_date == due_date)
    return list(session.exec(statement).all())


@router.post("", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, session: Session = Depends(get_session)) -> Item:
    item = Item.model_validate(payload)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.post("/{item_id}/assign", response_model=Item)
def assign_item(item_id: int, payload: dict[str, date], session: Session = Depends(get_session)) -> Item:
    item = get_item(item_id, session)
    target = payload.get("due_date")
    if target is None:
        raise HTTPException(422, "due_date is required")
    holiday = session.exec(select(Holiday).where(Holiday.date == target)).first()
    item.due_date = target
    item.holiday_id = holiday.id if holiday else None
    item.updated_at = datetime.now(timezone.utc)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.get("/{item_id}", response_model=Item)
def get_item(item_id: int, session: Session = Depends(get_session)) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(404, "Item not found")
    return item


@router.patch("/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate, session: Session = Depends(get_session)) -> Item:
    item = get_item(item_id, session)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    item.updated_at = datetime.now(timezone.utc)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, session: Session = Depends(get_session)) -> None:
    item = get_item(item_id, session)
    session.delete(item)
    session.commit()
