import os
import requests
from datetime import datetime, date
from zoneinfo import ZoneInfo
from ics import Calendar

TZ = ZoneInfo("Europe/Zurich")

def get_today_events():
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

    today = datetime.now(TZ).date()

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
            if start.date() == today:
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
            if start_date == today or (end is not None and start_date <= today <= end.date()):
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
