#!/bin/bash
# 全片渲染，可中断续渲：render_all.sh [场景…]。飞得快、本来就有动态模糊的场景用 1024 宽，其余 1280
cd "$(dirname "$0")"; FW=${FW:-/home/claude/fw}
declare -A SPP=([leaf]=9 [river]=5 [night]=8 [green]=5 [cherry]=4 [snow]=5 [sky]=8 [hill]=4) WD=([river]=1024 [cherry]=1024 [snow]=1024)
for n in ${@:-sky hill night leaf green cherry snow river}; do for k in 1 2 3; do python3 sc_$n.py all ${WD[$n]:-1280} ${SPP[$n]} >> $FW/render_$n.log 2>&1 && break; done; echo "$(date +%H:%M) $n 完成 $(ls $FW/frames/$n/*.png | wc -l)" >> $FW/render.log; done; echo ALL >> $FW/render.log
