#!/bin/bash
# 换了机器先跑这个：从仓库里把第七章模型的中间文件全部做出来，再打包。用法：OUT=/home/claude/w7 bash tools/envart/ch7/prep7.sh
# 贴图（tiles、leaf、sea、peak 的图）不重做，直接用 site/models/ch7_env/ 里现成的；要改贴图再单独跑 tex7.py、leaf7.py、sea7.py。
# 做完以后改哪块就只重跑哪块，例如 python3 land7.py pit && python3 pack7.py。
set -e; cd "$(dirname "$0")"; export OUT=${OUT:-/home/claude/w7}; mkdir -p "$OUT/bl6" "$OUT/tiles"; cp bl/out/*.png "$OUT/bl6/"
for c in core7 peaks7; do gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC $c.c -o "$OUT/$c.so" -lm; done
[ -f "$OUT/peak.npy" ] || python3 peak7.py
python3 sky7.py; python3 sky7.py mist; python3 land7.py; python3 side7.py; python3 pack7.py
