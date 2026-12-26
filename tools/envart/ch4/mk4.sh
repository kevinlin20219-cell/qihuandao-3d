#!/bin/bash
# 重新生成并装进网站： art.sh [a][t][m][b] ；a=图集和远山 t=地形 m=模型 b=布点
export OUT=${OUT:-/home/claude/w4n}; cd tools/envart/ch4; [[ "$*" == *a* ]] && { python3 tiles4.py; python3 tiles4b.py; python3 bl/paste.py; python3 far4.py; }; [[ "$*" == *t* ]] && python3 terrain.py | tail -1; [[ "$*" == *m* ]] && { python3 models4.py > /tmp/m4.log 2>&1 || { tail -3 /tmp/m4.log; exit 1; }; tail -1 /tmp/m4.log; }; [[ "$*" == *b* ]] && python3 bake.py 2>&1 | grep "terrain tris\|Error"
for q in det4:82 cloud4:90 hills4:90 soil4:90 turf4:80; do python3 -c "import cv2,sys;n,q=sys.argv[1].split(':');cv2.imwrite('../../../site/models/ch4_env/'+n+'.webp',cv2.imread('$OUT/'+n+'.png',-1),[64,int(q)])" $q; done
cp $OUT/leaf4.webp ../../../site/models/ch4_env/; cp bl/out/leafo4.webp ../../../site/models/ch4_env/; cd .. && python3 pack.py ch4 | tail -1; cp $OUT/extra.json ../../site/models/ch4_env/; cd ../..; bash tools/cloud/rs.sh
