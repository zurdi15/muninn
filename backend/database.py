from collections.abc import Generator
from datetime import date, timedelta

from sqlmodel import Session, SQLModel, create_engine, select

from .config import get_settings
from .models import Holiday, Item, ItemKind, ItemStatus

settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def seed_if_empty() -> None:
    with Session(engine) as session:
        if session.exec(select(Item)).first() is not None:
            return
        session.add_all(
            [
                Item(
                    title="Canjear bono Spa",
                    description="Reservar una tarde de descanso antes de que caduque.",
                    kind=ItemKind.pending,
                    status=ItemStatus.inbox,
                    expiration_date=date.today() + timedelta(days=60),
                ),
                Item(title="Escapada rural por la sierra", kind=ItemKind.idea, status=ItemStatus.inbox),
            ]
        )
        session.commit()
