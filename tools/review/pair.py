#!/usr/bin/env python3
"""给固定裁判准备新旧对比图，再把两位的分合起来算。规则：项目文档 claude/评审标准_v2.md。
  pair.py make 旧图目录 新图目录 输出目录      同名图两两配对，随机放成 名字_x.jpg / 名字_y.jpg；答案写在 输出目录.key.json（不给裁判看）
  pair.py score 输出目录.key.json 甲.json 乙.json   甲.json、乙.json 形如 {"01_path_x": 7.4, "01_path_y": 7.6, ...}；打印每张和总分，新 - 旧 = 进步
平时只放有变化的机位，没变的自动跳过。整章评审（要用户先同意，用户 12-27 12:43 定）在最后加 all：没变的也放一张 名字_x.jpg，分数新旧两边都算。
新一章第一次打分、没有旧图：旧图目录写 - ，只出 名字_x.jpg。

底图和换算（用户 12-27 21:41 定，评审标准第 2.2 节）：旧图目录一直用这一章的底图 tools/envart/chN/base/，不换。
  pair.py make 底图目录 新图目录 输出目录 last=上一轮的图目录     只放上一轮以来改过的机位
  pair.py score 输出目录.key.json 甲.json 乙.json 成绩.json       换算以后记进 成绩.json（tools/envart/chN/score.json），并打印给用户看的几行
  pair.py show 改之前目录 改之后目录 输出.jpg 机位 [机位…]        并排对比图：左边改之前，右边改之后
换算分 = 底图的定分 +（这一轮新图的分 − 这一轮底图的分）。裁判手松手紧、中途重开，都不影响它。"""
import sys, os, json, random, shutil
from PIL import Image, ImageChops, ImageStat
E = ('.png', '.jpg', '.jpeg', '.webp'); ls = lambda d: {os.path.splitext(f)[0]: os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(E)}
same = lambda a, b: max(ImageStat.Stat(ImageChops.difference(*(Image.open(p).convert('RGB').resize((240, 150), Image.BOX) for p in (a, b)))).mean) < 1.2  # 花草随风动的那点差别不算
if sys.argv[1] == 'make':
    old, new, out = sys.argv[2:5]; N = ls(new); O = {} if old == '-' else ls(old); shutil.rmtree(out, ignore_errors=True); os.makedirs(out); key = {}; skip = []
    last = next((ls(a[5:]) for a in sys.argv[5:] if a.startswith('last=')), {})
    for n in N:
        if n in last and 'all' not in sys.argv[5:] and same(N[n], last[n]): skip.append(n); continue
        v = [('new', N[n])] + ([('old', O[n])] if n in O else []); random.shuffle(v)
        if len(v) == 2 and same(N[n], O[n]): 
            if 'all' not in sys.argv[5:]: skip.append(n); continue
            v = [('both', N[n])]
        for s, (w, p) in zip('xy', v): Image.open(p).convert('RGB').save(f'{out}/{n}_{s}.jpg', quality=92); key[f'{n}_{s}'] = w
    json.dump(key, open(out.rstrip('/') + '.key.json', 'w'), ensure_ascii=False, indent=0); print(len(N), '个机位，给裁判', len(key), '张；没变的', skip + [k[:-2] for k, w in key.items() if w == 'both'], '没有旧图的', [n for n in N if O and n not in O], '新图缺的', [n for n in O if n not in N])
elif sys.argv[1] == 'show':
    from PIL import ImageDraw, ImageFont
    A, B = ls(sys.argv[2]), ls(sys.argv[3]); C = sys.argv[5:]; W, H = 960, 600; o = Image.new('RGB', (W * 2 + 8, (H + 8) * len(C) - 8), 'white'); d = ImageDraw.Draw(o)
    try: f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/ui2/round-700.woff2'), 34); t = ('改之前', '改之后')
    except OSError: f = ImageFont.load_default(34); t = ('1', '2')
    for i, n in enumerate(C):
        for j, L in enumerate((A, B)):
            im = Image.open(L[n]).convert('RGB'); im.thumbnail((W, H)); x, y = j * (W + 8), i * (H + 8); o.paste(im, (x, y)); d.rectangle((x, y, x + 130, y + 50), fill='white'); d.text((x + 12, y + 5), t[j], font=f, fill='black')
    o.save(sys.argv[4], quality=88); print('存好了', sys.argv[4])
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
    if len(sys.argv) > 5:  # 换算成接得上以前的分，记进成绩册
        bk = sys.argv[5]; S = json.load(open(bk)) if os.path.exists(bk) else {}; avg = lambda L: sum(L) / len(L); was = avg([c['now'] for c in S.values()]) if S else None; ch = []; add = []
        for n, r in R.items():
            v = {w: sum(q) / 2 for w, q in r.items()}
            if n not in S: S[n] = {'base': round(v.get('old', v['new']), 3), 'now': round(v.get('old', v['new']), 3)}; add += [n] if 'old' not in v else []
            if 'old' in v: b = S[n]['now']; S[n]['now'] = round(S[n]['base'] + v['new'] - v['old'], 3); ch.append((S[n]['now'] - b, n))
            elif n not in add: print('注意：', n, '有定分，但这一轮没有放底图，没有换算')
        json.dump(S, open(bk, 'w'), ensure_ascii=False, indent=1); now = avg([c['now'] for c in S.values()]); low = min(S, key=lambda n: S[n]['now'])
        say = lambda d: '变好了' if d >= .1 else '退步了' if d <= -.1 else '基本没变'
        print('\n—— 给用户看的 ——'); print(f'现在 {now:.2f} 分，' + ('到 8 了' if now >= 8 else f'离 8 还差 {8 - now:.2f}'))
        if was is not None: print(f'上次 {was:.2f} → 这次 {now:.2f}')
        if ch: d = avg([c[0] for c in ch]); print(f'这次改的 {len(ch)} 个画面：{say(d)}（{d:+.2f}）')
        bad = [n for d, n in ch if d <= -.1]; print('退步的画面：', '、'.join(bad) or '没有'); print(f'最低的画面：{low}（{S[low]["now"]:.2f}）'); print('再写一句最该改什么，附 1–3 组并排对比图（pair.py show）')
        if add: print('第一次出现的机位，把这一轮的图拷进底图目录：', add)
