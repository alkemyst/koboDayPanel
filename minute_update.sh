#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"
source setup.sh

if ping -c1 -W1 "$KOBO_HOST" >/dev/null 2>&1; then 

  ./keepAlive.sh
  minutes=`date +%M`
  if [ "$minutes" == "00" ] ; then
    ./update_all.sh
  else
    ./update_clock.sh
  fi
fi

