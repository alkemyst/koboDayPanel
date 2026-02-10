import os
import requests
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from icalendar import Calendar
import recurring_ical_events


timeZone=os.getenv("TIMEZONE")
TZ = ZoneInfo(timeZone)

def get_day_events(offset_days: int = 0):

    ical_url = os.getenv("GOOGLE_CALENDAR_ICAL")
    if not ical_url:
        raise RuntimeError("GOOGLE_CALENDAR_ICAL non è impostata.")

    resp = requests.get(ical_url)
    resp.raise_for_status()

    cal = Calendar.from_ical(resp.text)

    day = datetime.now(TZ).date() + timedelta(days=offset_days)

    day_start = datetime.combine(day, datetime.min.time(), TZ)
    day_end = datetime.combine(day, datetime.max.time(), TZ)

    all_day_events = []
    timed_events = []

    # This expands RRULEs properly
    events = recurring_ical_events.of(cal).between(day_start, day_end)

    for component in events:
        summary = str(component.get("SUMMARY", "(senza titolo)"))
    
        dtstart = component.get("DTSTART").dt
        dtend = component.get("DTEND").dt if component.get("DTEND") else None
    
        # Normalize timezone
        if isinstance(dtstart, datetime):
            dtstart = dtstart.astimezone(TZ)
        if isinstance(dtend, datetime):
            dtend = dtend.astimezone(TZ)
    
        # All-day events are DATE, not DATETIME
        if not isinstance(dtstart, datetime):
            all_day_events.append({
                "summary": summary,
                "all_day": True,
                "start": dtstart,
                "end": None,
            })
        else:
            timed_events.append({
                "summary": summary,
                "all_day": False,
                "start": dtstart,
                "end": dtend,
            })


    all_day_events.sort(key=lambda e: e["summary"].lower())
    timed_events.sort(key=lambda e: e["start"])

    return all_day_events + timed_events

