#!/bin/bash
# one picture of the scene, linear (EXR):  sh job.sh OUT NAME
P="python3 $(dirname $0)/macro.py $1 100"; O=$1; mkdir -p $O
case $2 in
  base_*) i=${2#base_}; $P 230 base 0 $((i*160-(i>0)*24)) 1500 $((160+24+(i>0)*24-(i==5)*24)) $2 ;;
  knobs_*) $P 170 knobs:${2#knobs_} 0 600 1500 200 $2 ;;
  bent) $P 110 bent 0 0 1500 700 bent ;;
  light_*) n=${2#light_}      # only where it reaches; compose.py finds the place in the folder's name
    case $n in T0) r="0 250 640 500" ;; T1) r="160 40 640 560" ;; T2) r="480 300 660 420" ;; T3) r="800 90 600 560" ;; T4) r="1080 320 420 440" ;; CASSA) r="0 0 640 520" ;; TAIKO) r="960 0 540 520" ;; GIANT) r="0 590 1500 370" ;; GONG) r="380 0 760 440" ;; esac
    O=$O/PATCH_$(echo $r | tr ' ' _); mkdir -p $O; python3 $(dirname $0)/macro.py $O 100 56 light:$n $r $2 ;;
  gong_*) $P 170 gong:${2#gong_} 440 0 624 330 $2 && ONLY=GONG $P 60 gong:${2#gong_} 440 0 624 330 glow_${2#gong_} ;;
  rattle) for a in -9 -4 0 4 9; do $P 220 rattle:$a 1340 330 160 330 rattle_$a || exit 1; done ;;
esac
