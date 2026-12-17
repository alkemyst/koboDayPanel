#!/bin/bash

# Sostituisce cron nel container: lancia minute_update.sh a ogni minuto.

cd "$(dirname "$(realpath "$0")")"

while true; do
  sleep $((60 - 10#$(date +%S)))
  # Un giro bloccato (rete, Kobo in sleep) non deve fermare i successivi
  timeout 300 ./minute_update.sh || echo "$(date '+%F %T') aggiornamento fallito ($?)" >&2
done
