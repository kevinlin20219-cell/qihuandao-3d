# 重跑几步素材再构建：bash dev/regen.sh terrain plants5 sakura fit_trees bake props5 far5 pack5（写要跑的，不带 .py）；日志在 $OUT/<名>.log
set -u; HERE=$(cd "$(dirname "$0")/.." && pwd)
export OUT=${OUT:-/home/claude/e5}; cd "$HERE"
for f in "$@"; do python3 $f.py > $OUT/$f.log 2>&1 || { echo "$f 出错"; tail -4 $OUT/$f.log; exit 1; }; tail -1 $OUT/$f.log | cut -c1-160; done
cd ../../..; bash tools/cloud/rs.sh | tail -1
