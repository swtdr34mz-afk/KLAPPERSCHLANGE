#!/bin/bash
# one picture of the scene, linear (EXR):  sh job.sh OUT NAME
P="python3 $(dirname $0)/macro.py $1 100"; O=$1; mkdir -p $O
case $2 in
  b_*) export VIEW=bars; n=${2#b_}      # the second picture
    case $n in
      light_*) $P 64 light:${n#light_} 0 0 1500 720 $2 ;;
      sway_*) $P 150 sway:${n#sway_} 740 0 760 330 $2 ;;
      disc) for a in 0 22.5 45 67.5 90 112.5 135 157.5; do $P 200 disc:$a 1110 240 130 110 b_disc_$a || exit 1; done ;;
      rattle) for a in -9 -4 0 4 9; do $P 220 rattle:$a 1340 330 160 330 b_rattle_$a || exit 1; done ;;
      bent) $P 170 bent 0 0 1500 700 $2 ;;
      base_*) i=${n#base_}; $P 230 base 0 $((i*160-(i>0)*24)) 1500 $((160+24+(i>0)*24-(i==5)*24)) $2 ;;
      knobs_*) $P 170 knobs:${n#knobs_} 0 600 1500 200 $2 ;;
    esac ;;
  base_*) i=${2#base_}; $P 230 base 0 $((i*160-(i>0)*24)) 1500 $((160+24+(i>0)*24-(i==5)*24)) $2 ;;
  knobs_*) $P 170 knobs:${2#knobs_} 0 600 1500 200 $2 ;;
  bent) $P 110 bent 0 0 1500 700 bent ;;
  light_*) n=${2#light_}      # only where it reaches; compose.py finds the place in the folder's name
    case $n in T0) r="0 250 640 500" ;; T1) r="160 40 640 560" ;; T2) r="480 300 660 420" ;; T3) r="800 90 600 560" ;; T4) r="1080 320 420 440" ;; CASSA) r="0 0 640 520" ;; TAIKO) r="960 0 540 520" ;; GIANT) r="0 590 1500 370" ;; GONG) r="380 0 760 440" ;; esac
    O=$O/PATCH_$(echo $r | tr ' ' _); mkdir -p $O; python3 $(dirname $0)/macro.py $O 100 56 light:$n $r $2 ;;
  gong_*) $P 170 gong:${2#gong_} 440 0 624 330 $2 && ONLY=GONG $P 60 gong:${2#gong_} 440 0 624 330 glow_${2#gong_} ;;
  rattle) for a in -9 -4 0 4 9; do $P 220 rattle:$a 1340 330 160 330 rattle_$a || exit 1; done ;;
esac
