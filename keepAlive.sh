#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"
source setup.sh

if [ -f "$KOBO_PIDFILE" ]; then
  PID=$(cat "$KOBO_PIDFILE")
  if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null && ps -p "$PID" -o args= | grep -q "$KOBO_HOST"; then
    exit 0
  fi
fi
ssh -fN -p"$KOBO_PORT" "$KOBO_USER@$KOBO_HOST"
sleep 0.2
PID=$(pgrep -f "ssh .* -p${KOBO_PORT} .*${KOBO_HOST}" | head -n1)
echo "$PID" > "$KOBO_PIDFILE"
