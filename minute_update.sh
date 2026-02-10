#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"

./keepAlive.sh

minutes=`date +%M`
if [ "$minutes" == "00" ] ; then
  ./update_all.sh
else
  ./update_clock.sh
fi
