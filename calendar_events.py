import os
import re
import sys
import requests
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
from icalendar import Calendar
import recurring_ical_events


timeZone=os.getenv("TIMEZONE")
TZ = ZoneInfo(timeZone)

def _dedup(events):
    """Toglie i doppioni (stesso titolo e stessi orari), mantenendo l'ordine."""
    seen = set()
    unique = []
    for e in events:
        key = (e["summary"], e["start"], e["end"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(e)
    return unique


def get_day_events(offset_days: int = 0):

    # Uno o piu' calendari, separati da virgola / punto e virgola / spazio
    ical_urls = [u for u in re.split(r"[,;\s]+", os.getenv("GOOGLE_CALENDAR_ICAL", "")) if u]
    if not ical_urls:
        raise RuntimeError("GOOGLE_CALENDAR_ICAL non è impostata.")

    day = datetime.now(TZ).date() + timedelta(days=offset_days)

    day_start = datetime.combine(day, datetime.min.time(), TZ)
    day_end = datetime.combine(day, datetime.max.time(), TZ)

    all_day_events = []
    timed_events = []

    events = []
    failed = 0
    for ical_url in ical_urls:
        # Un calendario irraggiungibile o malformato non deve far fallire
        # tutto il pannello: lo salto e uso quelli che rispondono.
        try:
            resp = requests.get(ical_url, timeout=20)
            resp.raise_for_status()

            cal = Calendar.from_ical(resp.text)

            # This expands RRULEs properly
            events += recurring_ical_events.of(cal).between(day_start, day_end)
        except Exception as e:
            failed += 1
            print(f"Calendario non disponibile ({ical_url}): {e}", file=sys.stderr)

    # Se nessun calendario risponde meglio fallire che mostrare un giorno
    # vuoto, che sarebbe indistinguibile da un giorno senza impegni.
    if failed == len(ical_urls):
        raise RuntimeError("Nessun calendario raggiungibile.")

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


    # Lo stesso evento condiviso fra piu' calendari va mostrato una volta sola
    all_day_events = _dedup(all_day_events)
    timed_events = _dedup(timed_events)

    all_day_events.sort(key=lambda e: e["summary"].lower())
    timed_events.sort(key=lambda e: e["start"])

    return all_day_events + timed_events

