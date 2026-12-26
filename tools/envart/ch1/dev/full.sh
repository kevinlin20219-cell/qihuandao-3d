#!/bin/bash
D=/home/claude/qihuandao-3d/tools/envart/ch1/dev
# full.sh 输出目录 [机位]：石头→模型→布点→动物→构建→拍图，哪步错就停
cd /home/claude/qihuandao-3d; export OUT=/home/claude/w_ch1; set -o pipefail
cp tools/envart/ch1/blender/common_base.wasm site/models/ch1_env/common.wasm
npx tsc --noEmit -p . | head -3 | grep . && exit 1
python3 tools/envart/ch1/blender/rocks.py > /tmp/rk.log 2>&1 || { tail -3 /tmp/rk.log; exit 1; }
$D/regen.sh veg > /tmp/rg.log 2>&1; grep -q "✓ built" /tmp/rg.log || { tail -5 /tmp/rg.log; exit 1; }; grep -B3 "Error" /tmp/bake.log | head -8 | grep . && exit 1
python3 tools/envart/ch1/animals.py > /tmp/an.log 2>&1 || { tail -3 /tmp/an.log; exit 1; }
$D/regen.sh ts | tail -1; timeout 250 python3 $D/err.py > /tmp/errq.log 2>&1; { grep -q "ERROR" /tmp/errq.log || ! grep -q 检查完 /tmp/errq.log; } && { echo 着色报错或检查没跑成; head -3 /tmp/errq.log | cut -c1-600; echo 完成; exit 1; }; [ -n "$1" ] && $D/go.sh $1 $2; echo 完成
