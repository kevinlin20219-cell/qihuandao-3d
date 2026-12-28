#!/bin/bash
# 第一章环境一条龙：地形 → 自己的模型 → 布点 → 装进 site → 构建并在 8812 上服务。mk1.sh bake 跳过地形和模型；mk1.sh ts 只重新构建
set -e; cd "$(dirname "$0")"; export OUT=${OUT:-/home/claude/w_ch1}
[ -f $OUT/rocks.npz ] || (cd v1 && python3 tiles.py >/dev/null && python3 veg.py >/dev/null)
[ "$1" = ts ] || { [ "$1" = bake ] || { python3 terrain.py; python3 veg1.py; }; python3 bake.py | cut -c1-900; (cd .. && python3 pack.py ch1); python3 placefix.py; python3 animals.py | tail -1; python3 chick.py | tail -1; python3 tiles1.py; [ -f $OUT/det01.png ] || python3 det1.py; python3 -c "import cv2,os; o=os.environ['OUT']; cv2.imwrite('../../../site/models/ch1_env/leaf1.webp',cv2.imread(o+'/leaf1.png',-1),[cv2.IMWRITE_WEBP_QUALITY,88]); cv2.imwrite('../../../site/models/ch1_env/det01.webp',cv2.imread(o+'/det01.png'),[cv2.IMWRITE_WEBP_QUALITY,82])"; }
../../cloud/rs.sh || { echo '构建失败，网页没有更新'; exit 1; }
