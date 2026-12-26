#!/bin/bash
# 装推送锁：bash tools/cloud/pushlock.sh 自己的分支名
# 手头这条分支里还没有本文件时：git show origin/dev:tools/cloud/pushlock.sh | bash -s 自己的分支名
[ -z "$1" ] && { echo "用法：pushlock.sh 分支名（多条用引号括起来）"; exit 1; }
H=$(git rev-parse --git-path hooks)/pre-push
{ echo '#!/bin/bash'; echo '# 推送锁：这个窗口只能推 MY 里的分支；谁都不能覆盖别人的提交'; echo "MY=\"$1\""; cat <<'E'
while read -r lref lsha rref rsha; do
  b=${rref#refs/heads/}
  case " $MY " in *" $b "*) ;; *)
    # 只有主对话能替别的窗口开新分支：NEW_OK=1，而且远端还没有这条分支
    case "$rsha" in *[!0]*) new=0;; *) new=1;; esac
    case " $MY " in *" dev "*) main=1;; *) main=0;; esac
    if [ "$NEW_OK" = 1 ] && [ $new = 1 ] && [ $main = 1 ] && [ "$b" != main ]; then continue; fi
    echo "拦下：这个窗口只能推 [$MY]，不能推 [$b]。请到主对话说。" >&2; exit 1;; esac
  if [ "$b" = main ] && [ "$PUBLIC_OK" != 1 ]; then echo "拦下：推 main 就是上公网，要用户在主对话明确同意。" >&2; exit 1; fi
  case "$lsha" in *[!0]*) ;; *) echo "拦下：不删除远端分支。" >&2; exit 1;; esac
  case "$rsha" in *[!0]*) git merge-base --is-ancestor "$rsha" "$lsha" 2>/dev/null || { echo "拦下：[$b] 上有这边没有的提交，推上去会盖掉。先 git fetch 再 git merge。" >&2; exit 1; };; esac
done
exit 0
E
} > "$H"; chmod +x "$H"; echo "推送锁装好：只能推 [$1]"
