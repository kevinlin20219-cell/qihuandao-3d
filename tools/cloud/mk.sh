#!/bin/bash
# 用法：mk.sh OUT  —— vite 构建 + 以 site/ 为底（模型、配音等）组装完整站点
set -e; G=/home/claude/qihuandao-3d; OUT=$1
cd $G && npx vite build >/tmp/vb.log 2>&1 || { tail -20 /tmp/vb.log; exit 1; }
rm -rf $OUT && cp -al $G/site $OUT && rm -rf $OUT/assets $OUT/index.html $OUT/viewer.html && cp -r $G/dist/assets $OUT/assets && cp $G/dist/viewer.html $OUT/ 2>/dev/null || true
python3 - $G $OUT <<'P'
import re,sys
G,OUT=sys.argv[1:]; s=open(G+'/site/index.html').read(); d=open(G+'/dist/index.html').read()
m=re.search(r'<script>window\.__DEFAULT_MODELS=.*?</script>',s,re.S); assert m
assert s[m.end():].startswith('</head>')
j=d.index('</head>'); d=d[:j]+m.group(0)+d[j:]
open(OUT+'/index.html','w').write(d)
P
grep -c "__DEFAULT_MODELS" $OUT/index.html
