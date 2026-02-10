#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"

# Genera overlay trasparente con patch bianca + ora
python render_clock_overlay.py

[ -f clock_overlay.png ] && {

  convert clock_overlay.png -rotate 180 output.png
  mv output.png clock_overlay.png

  # Copia sul Kobo
  scp -q -P2222 clock_overlay.png root@kobomersi.cern.ch:/tmp/

  # Scrivi direttamente sul framebuffer (NO full clear)
  ssh -p2222 root@kobomersi.cern.ch \
    "fbink -q -i /tmp/clock_overlay.png"

}

rm -f clock_overlay.png

# rm -f clock_overlay.png
