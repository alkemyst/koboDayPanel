#!/bin/bash

# Aggiorna il codice dal repository e poi ridisegna il pannello.

myDir=$(realpath `dirname $0`)
cd "$myDir"

git pull --ff-only || {
  echo "git pull fallito: il pannello non viene aggiornato." >&2
  exit 1
}

exec ./update_all.sh
