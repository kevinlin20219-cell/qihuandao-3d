#!/bin/bash
# 第一章环境一条龙：地形 → 自己的模型 → 布点 → 装进 site → 构建并在 8812 上服务。mk1.sh bake 跳过地形和模型；mk1.sh ts 只重新构建
set -e; cd "$(dirname "$0")"; export OUT=${OUT:-/home/claude/w_ch1}
[ -f $OUT/rocks.npz ] || (cd .. && python3 tiles.py >/dev/null && python3 veg.py >/dev/null)
[ "$1" = ts ] || { [ "$1" = bake ] || { python3 terrain.py; python3 veg1.py; }; python3 bake.py | cut -c1-300; (cd .. && python3 pack.py ch1); }
../../cloud/rs.sh
