#!/bin/sh
# every picture of the scene, linear (about 45 minutes on two cores): sh all.sh OUTDIR
set -e; O=$1; P="python3 $(dirname $0)/desert.py $O 100"
r() { [ -s "$O/$1.exr" ] || $P $2 $3 $4 $5 $6 $7 $1 > "$O/$1.log" 2>&1; }
r base 70 base 0 0 1400 576
for n in T0 T1 T2 T3 T4 CASSA TAIKO; do r light_$n 16 light:$n 0 0 1400 576; done
for a in -6 -4 -2 0 2 4 6; do r gong_$a 48 gong:$a 552 20 852 372; done
r bent 44 bent 30 90 1250 480
for a in -9 -4 0 4 9; do r rattle_$a 96 rattle:$a 930 20 1020 140; done
echo done > $O/finished
# the gong's own light, in every place it swings to
for a in -6 -4 -2 2 4 6; do [ -s "$O/glow_$a.exr" ] || ONLY=GONG $P 28 gong:$a 552 20 852 372 glow_$a > $O/glow_$a.log 2>&1; done
[ -s "$O/light_GONG.exr" ] || $P 16 light:GONG 0 0 1400 576 light_GONG > $O/light_GONG.log 2>&1
echo done > $O/finished2
