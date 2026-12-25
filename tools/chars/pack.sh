#!/bin/bash
# 压缩成游戏用的模型：pack.sh <id...>  → site/models/v2/<id>.wasm（和旧模型并存，不覆盖）
cd "$(dirname "$0")/../.."; mkdir -p site/models/v2
for k in "$@"; do node tools/ktx2_compress.mjs /home/claude/chars_out/$k.glb /home/claude/chars_out/$k.k.glb --etc1s --meshopt --lin1k | tr -d '\n' | grep -o '"fileMB": *\[[^]]*\]'; mv /home/claude/chars_out/$k.k.glb site/models/v2/$k.wasm; done; ls -la site/models/v2
