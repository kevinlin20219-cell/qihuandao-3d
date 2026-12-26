#!/bin/bash
D=/home/claude/qihuandao-3d/tools/envart/ch1/dev
# go.sh 输出目录 [机位]：新开浏览器再拍（不吃旧缓存）
curl -sI http://localhost:8812/ >/dev/null || (cd /tmp/b1 && setsid nohup python3 -m http.server 8812 >/dev/null 2>&1 &); sleep 1
cd /home/claude/qihuandao-3d; python3 tools/envart/ch1/shot1.py stop >/dev/null 2>&1; timeout 200 python3 tools/envart/ch1/shot1.py start "http://localhost:8812/?intro=0&quality=high&warm=0&music=0&voice=0" 1280 800 > $1.log 2>&1; NST=1 python3 tools/envart/ch1/shot1.py shots tools/envart/ch1/cams_review.json $1 $2 >> $1.log 2>&1; echo 拍完 >> $1.log
