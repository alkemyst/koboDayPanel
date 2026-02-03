#!/bin/bash

KOBO_HOST="kobomersi.cern.ch"
KOBO_PORT=2222
KOBO_USER="root"

FILE="KoboRoot.tgz"

if [ ! -f "$FILE" ]; then
    echo "Errore: $FILE non trovato."
    exit 1
fi

echo ">>> Copio archivio su Kobo..."
scp -P${KOBO_PORT} "$FILE" ${KOBO_USER}@${KOBO_HOST}:/tmp/

if [ $? -ne 0 ]; then
    echo "Errore durante la copia."
    exit 1
fi

echo ">>> Estraggo in / (filesystem di sistema)..."
ssh -p${KOBO_PORT} ${KOBO_USER}@${KOBO_HOST} \
    "cd / && tar xzvf /tmp/KoboRoot.tgz"

echo ">>> Sync..."
ssh -p${KOBO_PORT} ${KOBO_USER}@${KOBO_HOST} "sync"

echo ">>> Installazione completata."
echo "Verifica con: ssh -p${KOBO_PORT} ${KOBO_USER}@${KOBO_HOST} 'which fbink'"
