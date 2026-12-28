#!/bin/bash
D=/home/claude/qihuandao-3d/tools/envart/ch1/dev
export OUT=/home/claude/w_ch1; cd /home/claude/qihuandao-3d
[ "$1" = veg ] && { python3 tools/envart/ch1/veg1.py > /tmp/veg.log || exit 1; }
[ "$1" != ts ] && { python3 tools/envart/ch1/bake.py > /tmp/bake.log 2>&1 || { tail -5 /tmp/bake.log; exit 1; }; (cd tools/envart && python3 pack.py ch1 | tail -1 | cut -c1-100); python3 tools/envart/ch1/placefix.py; }
npx tsc --noEmit -p . | head -5; tools/cloud/mk.sh /tmp/b1 >/dev/null 2>&1; R=$(tail -1 /tmp/vb.log)
curl -sI http://localhost:8812/ | grep -q 200 || { (cd /tmp/b1 && setsid nohup python3 -m http.server 8812 >/dev/null 2>&1 &); sleep 1; }   # 后面的检查和拍图都要这个服务
echo "$R"
