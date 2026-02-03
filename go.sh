#!/bin/bash
cd ~/Personale/DIY/homePanel/kobo_koreader/mainPage

ssh -p2222 root@kobomersi.cern.ch "killall koreader.sh 2> /dev/null ; killall reader.lua 2> /dev/null"

source setup.sh
python render_panel.py
[ -f panel.png ] && {
  convert panel.png -resize 1088x1440\! -rotate 0 -colorspace Gray -depth 8 gray:dashboard.raw
  scp -P2222 dashboard.raw root@kobomersi.cern.ch:/tmp/
  ssh -p2222 root@kobomersi.cern.ch "dd if=/dev/zero of=/dev/fb0 bs=1M count=4 && /mnt/onboard/.adds/koreader/fbink -q -s"
  ssh -p2222 root@kobomersi.cern.ch "dd if=/tmp/dashboard.raw of=/dev/fb0 && /mnt/onboard/.adds/koreader/fbink -q -s"
  ssh -p2222 root@kobomersi.cern.ch "killall reader.lua 2> /dev/null"
}

rm -f panel.png dashboard.raw

# Black
# ssh -p2222 root@kobomersi.cern.ch "dd if=/dev/zero of=/dev/fb0 bs=1M count=4 && /mnt/onboard/.adds/koreader/fbink -q -s"
