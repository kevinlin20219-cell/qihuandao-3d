"""第七章支线的台词：从代码里抽出来，排成清单（给裁判看、给配音用）。python3 side_list.py 清单.md lines.json
动态拼的句子（几勺、几格、哪张纸片）在 DYN 里一句句列出来。"""
import re, json, sys, pathlib
D = pathlib.Path(__file__).resolve().parents[3] / 'src/level'; N = dict(hanhan='涵涵', tangtuan='汤团', paipai='派派', youyou='佑佑', beibei='北北', oudi='欧弟', jiaxun='甲寻', jiashuo='甲溯'); I = '|'.join(N); out = []; ui = []
def seg(name, s):
    L = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(rf"P\.(?:now|then)\('({I})', '([^']+)'", s)] + [(m.start(), m.group(1), m.group(2)) for m in re.finditer(rf"\['({I})', '([^']+)', [\d.]+\]", s)] + [(m.start(), m.group(2), m.group(1)) for m in re.finditer(rf"who: '(?:{I})', say: '([^']+)'", s) if 0] + [(m.start(), m.group(1), m.group(2)) for m in re.finditer(rf"who: '({I})', say: '([^']+)'", s)] + [(m.start(), m.group(1), m.group(2)) for m in re.finditer(rf"\['({I})', 'c7\w+', '([^']+)'\]", s)]
    out.append((name, [(w, t) for _, w, t in sorted(L)]))
S = (D / 'ch7_side.ts').read_text(); Q = (D / 'ch7_side_isles.ts').read_text(); C = (D / 'ch7_crown.ts').read_text(); H = (D / 'ch7_hints.ts').read_text(); PH = (D / 'ch7_photo.ts').read_text()
cut = [Q.index('// ============ ' + x) for x in ('一、', '二、', '三、', '四、')] + [len(Q)]
seg('总的、投影灯', S)
for n, a, b in zip(('一 四勺水', '二 转水车', '三 花瓣下的地图', '四 影子一样大'), cut, cut[1:]): seg(n, Q[a:b])
seg('五 树冠观景台', C + ''.join(re.findall(r"if \(this\.spot === 'crown'\) P\.now\([^)]*\)|P\.then\('paipai', '木台[^;]*;|P\.then\('jiashuo', '投影灯[^;]*;", PH)))
def seg_map(s, name): return [(m.group(1), m.group(2)) for m in re.finditer(rf"({I}): '([^']+)'", s[s.index(name):s.index('};', s.index(name)) if name != 'MORE' else s.index('HOLE')])]
G = [(w, f'转了{n}格，水还够拉{c}次。') for w, n in (('tangtuan', '三'), ('beibei', '两')) for c in '一两三']
DYN = {'二 转水车': G + [('tangtuan', f'水用完了，还差{x}格。') for x in '一两三四'] + [('tangtuan', '水用完了，转多了一点。'), ('beibei', '水又满了。要是多绕一圈呢？'), ('beibei', '没关系，水又满了，再来。'), ('beibei', '大把手太重，让汤团来拉。'), ('tangtuan', '小把手要轻轻的，让北北来。')],
       '三 花瓣下的地图': [('paipai', '地图和小岛，我来比一比。'), ('oudi', '星星在这里！旁边是什么？'), *[('oudi', t) for t in re.findall(r"\['v_\w+', '([^']+)'\]", Q) if re.search('[\u4e00-\u9fff]', t)], ('paipai', '等等，地图是歪的！'), ('paipai', '地图还没对上，再转转看。')],
       '四 影子一样大': [('jiashuo', f'把{x}拿下来了。') for x in ('叶子', '星星', '月亮')] + [('jiashuo', f'这次放{x}。') for x in ('叶子', '星星', '月亮')] + [('jiaxun', f'{x}{y}') for x in ('叶子', '星星', '月亮') for y in ('对上了，一样大！', '的影子太大了。', '的影子太小了。')] + [('jiaxun', '我在看墙，走不开。')],
       '五 树冠观景台': seg_map(C, 'MORE') + seg_map(C, 'HOLE'), '总的、投影灯': seg_map(S, 'const LATER')}
hint = [(m.group(1), m.group(2), [m.group(3), m.group(4), m.group(5)]) for m in re.finditer(rf"(v_\w+): h\('({I})', '([^']+)', '([^']+)', '([^']+)'\)", H)]
seen = set(); lines = []; md = ['# 第七章支线台词清单（12-27）\n', '从代码里抽出来的，和游戏里一字不差。主线的台词不在这里。\n']
for n, L in out:
    md.append(f'\n## {n}\n\n| 谁 | 说什么 |\n|---|---|')
    for w, t in L + DYN.get(n, []):
        if (w, t) in seen: continue
        seen.add((w, t)); lines.append((w, t)); md.append(f'| {N[w]} | {t} |')
md.append('\n## 三级提示\n\n| 谁 | 一级（问一句） | 二级 | 三级（直接说） |\n|---|---|---|---|')
for _, w, L in hint: md.append(f'| {N[w]} | ' + ' | '.join(L) + ' |'); lines += [(w, t) for t in L if (w, t) not in seen]; seen |= {(w, t) for t in L}
T = []; 
for s in (S, Q, C): T += re.findall(r"title: '([^']+)'", s) + re.findall(r"tip: '([^']+)'", s) + re.findall(r"[?:] '([^'\n]*[\u4e00-\u9fff][^'\n]*\[\w\][^'\n]*)'", s) + re.findall(r"P\.panel\('([^']+)'", s) + re.findall(r"k\.push\(\['[^']+', '([^']+)'", s) + re.findall(r"toast\([`']([^`']+)", s) + re.findall(r"name = '([^']+)'; go = '([^']+)'", s)
md.append('\n## 屏幕上的字（不配音）\n'); md += sorted({'- ' + (' / '.join(x) if isinstance(x, tuple) else x) for x in T})
open(sys.argv[1], 'w').write('\n'.join(md) + '\n'); json.dump(lines, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0); print(len(lines), '句要配音')
