#!/bin/bash
# 重新构建并在 8812 上服务 /tmp/b1
python3 /home/claude/qihuandao-3d/tools/cloud/lint_comment.py || exit 1; /home/claude/qihuandao-3d/tools/cloud/mk.sh /tmp/b2 >/dev/null || exit 1; pkill -f "http.server 8812"; rm -rf /tmp/b1; mv /tmp/b2 /tmp/b1; cd /tmp/b1 && (nohup python3 -m http.server 8812 >/dev/null 2>&1 &); sleep 1
