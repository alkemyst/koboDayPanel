#!/bin/bash
PIDFILE=/tmp/kobomersi_ssh.pid
HOST=root@kobomersi.cern.ch
PORT=2222
if [ -f "$PIDFILE" ]; then
  PID=$(cat "$PIDFILE")
  if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null && ps -p "$PID" -o args= | grep -q "$HOST"; then
    exit 0
  fi
fi
ssh -fN -p"$PORT" "$HOST"
sleep 0.2
PID=$(pgrep -f "ssh .* -p${PORT} .*${HOST}" | head -n1)
echo "$PID" > "$PIDFILE"
