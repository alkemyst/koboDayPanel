#!/bin/bash

# ==== KOBO ====
export KOBO_HOST="192.168.1.100"
export KOBO_PORT="2222"
export KOBO_USER="root"
export KOBO_PIDFILE="/tmp/kobo_${KOBO_HOST}_ssh.pid"

# ==== WEATHER ====
export OPENWEATHER_API_KEY=xxxxxxxxxxxx
export OPENWEATHER_API_TOWN_CODE=99999 # Your town code

# ==== TIME AND CALENDAR ====
export TIMEZONE="Europe/Berlin" # Your time zone
export GOOGLE_CALENDAR_ICAL="https://calendar.google.com/calendar/ical/xxxxxxxxx/basic.ics"

