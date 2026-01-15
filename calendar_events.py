import os
import requests
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from ics import Calendar

TZ = ZoneInfo("Europe/Zurich")

def get_day_events(offset_days: int = 0):
    """
    Ritorna gli eventi di oggi dal feed ICS.
    Usa la libreria ics (la migliore per parsing iCalendar).
    """

    ical_url = os.getenv("GOOGLE_CALENDAR_ICAL")
    if not ical_url:
        raise RuntimeError("GOOGLE_CALENDAR_ICAL non è impostata.")

    resp = requests.get(ical_url)
    resp.raise_for_status()

    cal = Calendar(resp.text)

    day = datetime.now(TZ).date() + timedelta(days=offset_days)

    all_day_events = []
    timed_events = []

    for event in cal.events:
        summary = event.name or "(senza titolo)"

        start = event.begin
        end = event.end

        # Normalizza timezone
        if start is not None:
            start = start.astimezone(TZ)
        if end is not None:
            end = end.astimezone(TZ)

        if event.all_day:
            # Evento all-day
            if start.date() == day:
                all_day_events.append({
                    "summary": summary,
                    "all_day": True,
                    "start": start.date(),
                    "end": None,
                })
        else:
            # Evento con orario
            start_date = start.date()

            # Evento che comincia o continua oggi
            if start_date == day or (end is not None and start_date <= day <= end.date()):
                timed_events.append({
                    "summary": summary,
                    "all_day": False,
                    "start": start,
                    "end": end,
                })

    # Ordina
    all_day_events.sort(key=lambda e: e["summary"].lower())
    timed_events.sort(key=lambda e: e["start"])

    return all_day_events + timed_events
