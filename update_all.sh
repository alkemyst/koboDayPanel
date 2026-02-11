#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"
source setup.sh

./render_panel.py
[ -f panel.png ] && {

  if [ "$KOBO_ROTATE" == 1 ]; then
    convert panel.png -rotate 180 output.png
    mv output.png panel.png
  fi


  # Copia sul Kobo
  scp -q -P$KOBO_PORT panel.png $KOBO_USER@$KOBO_HOST:/tmp/

  # Un bel nero per antialias e poi l'immagine che ho creato
  ssh -p$KOBO_PORT $KOBO_USER@$KOBO_HOST \
    "ioctl /dev/ntx_io 241 -v 5 && " \
    "dd if=/dev/zero of=/dev/fb0 bs=1M count=4 2>/dev/null && " \
    "/mnt/onboard/.adds/koreader/fbink -q -s && " \
    "usleep 100000 && " \
    "fbink -q -i /tmp/panel.png"
}

rm -f panel.png

# Black
# ssh -p$KOBO_PORT $KOBO_USER@$KOBO_HOST "dd if=/dev/zero of=/dev/fb0 bs=1M count=4 && /mnt/onboard/.adds/koreader/fbink -q -s"
