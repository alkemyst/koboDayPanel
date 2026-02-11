#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"
source setup.sh

# Genera overlay trasparente con patch bianca + ora
python render_clock_overlay.py

[ -f clock_overlay.png ] && {

  if [ "$KOBO_ROTATE" == 1 ]; then
    convert clock_overlay.png -rotate 180 output.png
    mv output.png clock_overlay.png
  fi

  # Copia sul Kobo
  scp -q -P$KOBO_PORT clock_overlay.png $KOBO_USER@$KOBO_HOST:/tmp/

  # Scrivi direttamente sul framebuffer (NO full clear)
  ssh -p$KOBO_PORT $KOBO_USER@$KOBO_HOST \
    "fbink -q -i /tmp/clock_overlay.png"

}

rm -f clock_overlay.png

# rm -f clock_overlay.png
