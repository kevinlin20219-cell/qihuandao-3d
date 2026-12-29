#!/bin/bash
# 重新生成并装进网站： mk4.sh [a][t][m][b] ；a=图集和远山 t=地形 m=模型 b=布点。在仓库根目录跑
# 新机器先做一次（约 6 分钟，只写 $OUT，不碰仓库）：pip install --break-system-packages xatlas fast-simplification pydelatin
#   mkdir -p /home/claude/w4n && cd tools/envart && export OUT=/home/claude/w4n && python3 tiles.py && python3 rocks_hi.py && python3 veg.py ，再回仓库根目录跑一次 mk4.sh a t m b
# 不改脚本重新生成，应该和仓库里逐字节一样（12-26 验过）；不一样就是缺了上面的东西
# 改了房子（arch4.py）或清单里的道具（bl/ao.py 的 ARCH、SOLO）的形状，要重烘暗部：python3 -m venv /home/claude/bpyenv && /home/claude/bpyenv/bin/pip install bpy opencv-python-headless pillow scipy fast-simplification xatlas pydelatin，再 PYM=/home/claude/bpyenv/bin/python 跑 m；结果存进 bl/out/ao.npz，要一起提交
# 木板缝不在模型里：由 ch4_world.ts「木板缝」按板宽画，改 arch4.py 的 planks() 起点或板宽时两边一起改
export OUT=${OUT:-/home/claude/w4n}; mkdir -p $OUT; cd tools/envart/ch4; [[ "$*" == *a* ]] && { python3 tiles4.py; python3 tiles4b.py; python3 bl/paste.py; python3 far4.py; }; [[ "$*" == *t* ]] && python3 terrain.py | tail -1; [[ "$*" == *m* ]] && { ${PYM:-python3} models4.py > /tmp/m4.log 2>&1 || { tail -3 /tmp/m4.log; exit 1; }; tail -1 /tmp/m4.log; if grep "没有 bpy" /tmp/m4.log; then echo '！！停：房子或道具的形状改过，烘焙的暗部对不上号，会整层丢掉（栏杆、砖缝变平）。用装了 bpy 的 Python 重跑：PYM=/home/claude/bpyenv/bin/python bash tools/envart/ch4/mk4.sh m'; exit 1; fi; }; [[ "$*" == *b* ]] && python3 bake.py 2>&1 | grep "terrain tris\|Error"
for q in det4:82 cloud4:90 hills4:90 soil4:90 turf4:80; do python3 -c "import cv2,sys;n,q=sys.argv[1].split(':');cv2.imwrite('../../../site/models/ch4_env/'+n+'.webp',cv2.imread('$OUT/'+n+'.png',-1),[64,int(q)])" $q; done
cp $OUT/leaf4.webp ../../../site/models/ch4_env/; cp bl/out/leafo4.webp ../../../site/models/ch4_env/; cd .. && python3 pack.py ch4 | tail -1; python3 ch4/hero4.py; python3 ch4/fix4.py; cp $OUT/extra.json ../../site/models/ch4_env/; cd ../..; bash tools/cloud/rs.sh
