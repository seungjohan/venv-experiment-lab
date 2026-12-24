#!/bin/sh
# Run or continue one Basilisk case: ./run.sh ANGLE LEVEL   (needs Basilisk in ~/basilisk)
cd "$(dirname "$0")/out" || exit 1
export BASILISK="$HOME/basilisk/src"
[ jet -nt ../jet.c ] || { cp ../jet.c . && "$BASILISK/qcc" -O3 -march=native -disable-dimensions jet.c -o jet -L"$BASILISK/gl" -lglutils -lfb_tiny -lm || exit 1; }
exec nice -n 10 ./jet "$1" "$2" >> "L$2-$1.csv" 2>> "L$2-$1.log"
