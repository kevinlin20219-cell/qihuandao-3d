#!/usr/bin/env python3
"""给固定裁判准备新旧对比图，再把两位的分合起来算。规则：项目文档 claude/评审标准_v2.md。
  pair.py make 旧图目录 新图目录 输出目录      同名图两两配对，随机放成 名字_x.jpg / 名字_y.jpg；答案写在 输出目录.key.json（不给裁判看）
  pair.py score 输出目录.key.json 甲.json 乙.json   甲.json、乙.json 形如 {"01_path_x": 7.4, "01_path_y": 7.6, ...}；打印每张和总分，新 - 旧 = 进步
新一章第一次打分、没有旧图：旧图目录写 - ，只出 名字_x.jpg。"""
import sys, os, json, random, shutil
from PIL import Image
E = ('.png', '.jpg', '.jpeg', '.webp'); ls = lambda d: {os.path.splitext(f)[0]: os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(E)}
if sys.argv[1] == 'make':
    old, new, out = sys.argv[2:5]; N = ls(new); O = {} if old == '-' else ls(old); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); key = {}
    for n in N:
        v = [('new', N[n])] + ([('old', O[n])] if n in O else []); random.shuffle(v)
        for s, (w, p) in zip('xy', v): Image.open(p).convert('RGB').save(f'{out}/{n}_{s}.jpg', quality=92); key[f'{n}_{s}'] = w
    json.dump(key, open(out.rstrip('/') + '.key.json', 'w'), ensure_ascii=False, indent=0); print(len(key), '张', '没有旧图的：', [n for n in N if O and n not in O])
else:
    key = json.load(open(sys.argv[2])); J = [json.load(open(p)) for p in sys.argv[3:5]]; T = {'old': [], 'new': []}; R = {}
    for k, w in key.items(): a, b = J[0][k], J[1][k]; R.setdefault(k[:-2], {})[w] = (a, b); T[w].append((a, b))
    m = lambda L: sum(map(sum, L)) / 2 / len(L)
    for n, r in R.items(): print(n, *(f"{w} 甲{r[w][0]} 乙{r[w][1]} 平均{sum(r[w]) / 2:.2f}" + ('  ← 两位差 0.5 以上' if abs(r[w][0] - r[w][1]) >= .5 else '') for w in ('old', 'new') if w in r), sep=' | ')
    print('总分 新 %.2f' % m(T['new']), ('旧 %.2f 进步 %+.2f（甲 %+.2f 乙 %+.2f）' % (m(T['old']), m(T['new']) - m(T['old']), *(sum(x[i] for x in T['new']) / len(T['new']) - sum(x[i] for x in T['old']) / len(T['old']) for i in (0, 1)))) if T['old'] else '')
