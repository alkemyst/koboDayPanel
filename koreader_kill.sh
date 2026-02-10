#!/bin/bash

source setup.sh
ssh -p$KOBO_PORT $KOBO_USER@$KOBO_HOST "killall koreader.sh 2> /dev/null ; killall reader.lua 2> /dev/null"

