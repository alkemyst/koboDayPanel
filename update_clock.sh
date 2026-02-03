#!/bin/bash

cd ~/Personale/DIY/homePanel/kobo_koreader/mainPage

# Genera overlay trasparente con patch bianca + ora
python render_clock_overlay.py

[ -f clock_overlay.png ] && {

  # Copia sul Kobo
  scp -P2222 clock_overlay.png root@kobomersi.cern.ch:/tmp/

  # Scrivi direttamente sul framebuffer (NO full clear)
  ssh -p2222 root@kobomersi.cern.ch \
    "fbink -q -i /tmp/clock_overlay.png"

}

# rm -f clock_overlay.png
