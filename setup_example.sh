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
export OPENWEATHER_API_LAT="0.00" # Latitude
export OPENWEATHER_API_LON="0.00" # Longitude

# ==== TIME AND CALENDAR ====
export TIMEZONE="Europe/Berlin" # Your time zone
# One or more calendars, comma separated: their events are merged
export GOOGLE_CALENDAR_ICAL="https://calendar.google.com/calendar/ical/xxxxxxxxx/basic.ics,https://calendar.google.com/calendar/ical/yyyyyyyyy/basic.ics"

# Show only the start time of appointments (1) instead of the full
# start-end range (0)
export CALENDAR_ONLY_START_TIME=0
# Write minutes as superscript, 10³² instead of 10:32 (1 = on, the default)
export CALENDAR_SUPERSCRIPT_MINUTES=1

# ==== PANEL HEADER ====
# Text in the top left and top right corners, in strftime format:
# %a/%A weekday, %b/%B month name, %^a/%^b the same in upper case
export PANEL_TOPLEFT_FORMAT="%d.%m.%Y"
export PANEL_TOPRIGHT_FORMAT="%H:%M"
# Language of weekday and month names (it_IT: lun, gen; en_GB: Mon, Jan)
export PANEL_LOCALE="it_IT"

source .venv/bin/activate

