#!/bin/bash
# one picture of the scene, linear (EXR):  sh job.sh OUT NAME
P="python3 $(dirname $0)/macro.py $1 100"; O=$1; mkdir -p $O
case $2 in
  base_*) i=${2#base_}; $P 230 base 0 $((i*160-(i>0)*24)) 1500 $((160+24+(i>0)*24-(i==5)*24)) $2 ;;
  knobs_*) $P 170 knobs:${2#knobs_} 0 600 1500 200 $2 ;;
  bent) $P 110 bent 0 0 1500 700 bent ;;
  light_*) $P 56 light:${2#light_} 0 0 1500 960 $2 ;;
  gong_*) $P 170 gong:${2#gong_} 440 0 624 330 $2 && ONLY=GONG $P 60 gong:${2#gong_} 440 0 624 330 glow_${2#gong_} ;;
  rattle) for a in -9 -4 0 4 9; do $P 220 rattle:$a 1340 330 160 330 rattle_$a || exit 1; done ;;
esac
