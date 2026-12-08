from datetime import date, timedelta
import logging

import httpx
from sqlmodel import Session, select

from ..config import Settings
from ..models import Holiday

logger = logging.getLogger(__name__)


def _bridge_details(holiday_date: date) -> tuple[int, str | None]:
    if holiday_date.weekday() == 1:
        return 4, "Posible puente de 4 días pidiendo 1 día libre"
    if holiday_date.weekday() == 3:
        return 4, "Posible puente de 4 días pidiendo 1 día libre"
    if holiday_date.weekday() in (0, 4):
        return 3, "Fin de semana largo"
    return 1, None


async def sync_holidays(session: Session, settings: Settings, years: list[int] | None = None) -> int:
    years = years or [date.today().year, date.today().year + 1]
    added = 0
    async with httpx.AsyncClient(timeout=15) as client:
        for year in years:
            url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{settings.holiday_country_code}"
            try:
                response = await client.get(url)
                response.raise_for_status()
                holidays = response.json()
            except (httpx.HTTPError, ValueError) as exc:
                logger.warning("Could not sync holidays for %s: %s", year, exc)
                continue
            for entry in holidays:
                counties = entry.get("counties") or []
                if not entry.get("global", False) and "ES-MD" not in counties:
                    continue
                holiday_date = date.fromisoformat(entry["date"])
                exists = session.exec(
                    select(Holiday).where(
                        Holiday.date == holiday_date,
                        Holiday.name == entry["localName"],
                        Holiday.country_code == settings.holiday_country_code,
                    )
                ).first()
                if exists:
                    continue
                region = counties
                bridge_days, bridge_label = _bridge_details(holiday_date)
                session.add(
                    Holiday(
                        name=entry.get("localName") or entry["name"],
                        date=holiday_date,
                        country_code=settings.holiday_country_code,
                        region_code=",".join(region) if region else None,
                        global_holiday=bool(entry.get("global", True)),
                        is_local=False,
                        bridge_days=bridge_days,
                        bridge_label=bridge_label,
                    )
                )
                added += 1
    for year in years:
        for month, day, name in ((5, 15, "San Isidro"), (11, 9, "La Almudena")):
            local_date = date(year, month, day)
            exists = session.exec(
                select(Holiday).where(Holiday.date == local_date, Holiday.name == name)
            ).first()
            if exists:
                continue
            bridge_days, bridge_label = _bridge_details(local_date)
            session.add(
                Holiday(
                    name=name,
                    date=local_date,
                    country_code=settings.holiday_country_code,
                    region_code="ES-MD",
                    global_holiday=False,
                    source="madrid-capital",
                    is_local=True,
                    bridge_days=bridge_days,
                    bridge_label=bridge_label,
                )
            )
            added += 1
    session.commit()
    return added
