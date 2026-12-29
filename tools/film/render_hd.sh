#!/bin/bash
# 高清版（12-29）：只渲成片用到的帧，存 $FW/frames_hd，断了重跑会接着渲。用法 render_hd.sh；清单 $FW/used_all.json
cd "$(dirname "$0")"; export FW=${FW:-/home/claude/fw} OUTD=frames_hd LIST=/home/claude/fw/used_all.json; L=$FW/render_hd.log
r(){ n=$1; shift; for k in 1 2 3 4; do env "$@" && break; sleep 3; done >> $FW/render_hd_$n.txt 2>&1; echo "$(date +%m-%d\ %H:%M) $n 完成" >> $L; }
r wood SHUT=.4 python3 sc_wood.py all 1600 6
r snow SHUT=.32 python3 sc_snow.py all 1600 5
r cherry SHUT=.32 python3 sc_cherry.py all 1600 5
r river SHUT=.45 python3 sc_river.py all 1600 5
r green SHUT=.4 FSK=1.7 python3 sc_green.py all 1600 6
r leaf SHUT=.5 python3 sc_leaf.py all 1920 6
r hillD SHOT=D SHUT=.6 python3 sc_hill.py all 1920 5
r hillB SHOT=B SHUT=.6 python3 sc_hill.py all 1920 5
r hillC SHOT=C SHUT=.6 python3 sc_hill.py all 1920 5
r hillE SHOT=E LKEY=hillE SHUT=.6 python3 sc_hill.py all 1920 5 669-767
r hillA FEET=1 LKEY=hillA SHUT=.5 python3 sc_hill.py all 1920 5 558-585
r uw UNDER=1 SHUT=.5 python3 sc_night.py all 1600 9
r night SHUT=.5 python3 sc_night.py all 1600 6
r sky python3 sc_sky.py all 1600 6
echo ALL >> $L
