#!/bin/bash
# 压缩成游戏用的模型：pack.sh <id...>  → site/models/v2/<id>.wasm（和旧模型并存，不覆盖）
cd "$(dirname "$0")/../.."; mkdir -p site/models/v2; O=/home/claude/chars_out
for k in "$@"; do i=$O/$k.glb
  # 北北：旧衣服那张贴图现在只剩裙摆和鞋在用，缩小一半
  if [ $k = beibei ]; then node tools/chars/shrink.mjs $i $O/$k.s.glb original_clothing 1024 512 && i=$O/$k.s.glb; fi
  node tools/ktx2_compress.mjs $i $O/$k.k.glb --etc1s --meshopt --lin1k | tr -d '\n' | grep -o '"fileMB": *\[[^]]*\]'; mv $O/$k.k.glb site/models/v2/$k.wasm; done; ls -la site/models/v2
