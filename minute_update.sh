#!/bin/bash

myDir=$(realpath `dirname $0`)
cd "$myDir"

minutes=`date +%M`
if [ "$minutes" == "00" ] ; then
  ./update_complete.sh
else
  ./update_clock.sh
fi
