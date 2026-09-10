#!/bin/bash

# ==== KOBO ====
export KOBO_HOST="192.168.1.100"
export KOBO_PORT="2222"
export KOBO_USER="root"
export KOBO_PIDFILE="/tmp/kobo_${KOBO_HOST}_ssh.pid"
export KOBO_ROTATE=1

# ==== WEATHER ====
# 1000 calls per day are free according to
# https://home.openweathermap.org/subscriptions
# Remember to check this!
export OPENWEATHER_USE_ONECALL=0
export OPENWEATHER_API_KEY=xxxxxxxxxxxx
export OPENWEATHER_LAT="0.00" # Latitude
export OPENWEATEHR_LON="0.00" # Longitude

# ==== TIME AND CALENDAR ====
export TIMEZONE="Europe/Berlin" # Your time zone
# Uno o piu' calendari, separati da virgola: gli eventi vengono uniti
export GOOGLE_CALENDAR_ICAL="https://calendar.google.com/calendar/ical/xxxxxxxxx/basic.ics,https://calendar.google.com/calendar/ical/yyyyyyyyy/basic.ics"

source .venv/bin/activate

