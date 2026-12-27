#!/usr/bin/env python3
"""给固定裁判准备新旧对比图，再把两位的分合起来算。规则：项目文档 claude/评审标准_v2.md。
  pair.py make 旧图目录 新图目录 输出目录      同名图两两配对，随机放成 名字_x.jpg / 名字_y.jpg；答案写在 输出目录.key.json（不给裁判看）
  pair.py score 输出目录.key.json 甲.json 乙.json   甲.json、乙.json 形如 {"01_path_x": 7.4, "01_path_y": 7.6, ...}；打印每张和总分，新 - 旧 = 进步
平时只放有变化的机位，没变的自动跳过。整章评审（要用户先同意，用户 12-27 12:43 定）在最后加 all：没变的也放一张 名字_x.jpg，分数新旧两边都算。
新一章第一次打分、没有旧图：旧图目录写 - ，只出 名字_x.jpg。"""
import sys, os, json, random, shutil
from PIL import Image, ImageChops, ImageStat
E = ('.png', '.jpg', '.jpeg', '.webp'); ls = lambda d: {os.path.splitext(f)[0]: os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(E)}
same = lambda a, b: max(ImageStat.Stat(ImageChops.difference(*(Image.open(p).convert('RGB').resize((240, 150), Image.BOX) for p in (a, b)))).mean) < 1.2  # 花草随风动的那点差别不算
if sys.argv[1] == 'make':
    old, new, out = sys.argv[2:5]; N = ls(new); O = {} if old == '-' else ls(old); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); key = {}; skip = []
    for n in N:
        v = [('new', N[n])] + ([('old', O[n])] if n in O else []); random.shuffle(v)
        if len(v) == 2 and same(N[n], O[n]): 
            if 'all' not in sys.argv[5:]: skip.append(n); continue
            v = [('both', N[n])]
        for s, (w, p) in zip('xy', v): Image.open(p).convert('RGB').save(f'{out}/{n}_{s}.jpg', quality=92); key[f'{n}_{s}'] = w
    json.dump(key, open(out.rstrip('/') + '.key.json', 'w'), ensure_ascii=False, indent=0); print(len(N), '个机位，给裁判', len(key), '张；没变的', skip + [k[:-2] for k, w in key.items() if w == 'both'], '没有旧图的', [n for n in N if O and n not in O], '新图缺的', [n for n in O if n not in N])
else:
    key = json.load(open(sys.argv[2])); J = [json.load(open(p)) for p in sys.argv[3:5]]; T = {'old': [], 'new': []}; R = {}
    for k, w in key.items():
        a, b = J[0][k], J[1][k]
        for q in (('old', 'new') if w == 'both' else (w,)): R.setdefault(k[:-2], {})[q] = (a, b); T[q].append((a, b))
    m = lambda L: sum(map(sum, L)) / 2 / len(L)
    for n, r in R.items(): print(n, *(f"{w} 甲{r[w][0]} 乙{r[w][1]} 平均{sum(r[w]) / 2:.2f}" + ('  ← 两位差 0.5 以上' if abs(r[w][0] - r[w][1]) >= .5 else '') for w in ('old', 'new') if w in r), sep=' | ')
    P = [r for r in R.values() if len(r) == 2]; av = lambda w, i: sum(r[w][i] for r in P) / len(P)
    print('这一轮看的 %d 个机位 新版' % len(R), '%.2f' % m(T['new']), ('｜新旧都有的 %d 个机位：旧 %.2f 新 %.2f 进步 %+.2f（甲 %+.2f 乙 %+.2f）' % (len(P), m([r['old'] for r in P]), m([r['new'] for r in P]), m([r['new'] for r in P]) - m([r['old'] for r in P]), av('new', 0) - av('old', 0), av('new', 1) - av('old', 1))) if P else '')
    print('退步的：', [n for n, r in R.items() if len(r) == 2 and sum(r['new']) < sum(r['old']) - .19] or '没有')
