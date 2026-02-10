#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"

source setup.sh
./render_panel.py
[ -f panel.png ] && {

  convert panel.png -rotate 180 output.png
  mv output.png panel.png


  # Copia sul Kobo
  scp -q -P2222 panel.png root@kobomersi.cern.ch:/tmp/

  # Un bel nero per antialias e poi l'immagine che ho creato
  ssh -p2222 root@kobomersi.cern.ch \
    "dd if=/dev/zero of=/dev/fb0 bs=1M count=4 2>/dev/null && " \
    "/mnt/onboard/.adds/koreader/fbink -q -s && " \
    "usleep 100000 && " \
    "fbink -q -i /tmp/panel.png"
}

rm -f panel.png

# Black
# ssh -p2222 root@kobomersi.cern.ch "dd if=/dev/zero of=/dev/fb0 bs=1M count=4 && /mnt/onboard/.adds/koreader/fbink -q -s"
