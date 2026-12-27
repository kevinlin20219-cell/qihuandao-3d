"""第七章支线设计核对：量水、水车、转地图、影子四道题的答案，和东西放得下放不下。python3 tests/ch7_side_check.py [俯视图.png]"""
import sys, math, itertools, re, pathlib
from collections import deque
src = (pathlib.Path(__file__).with_name('ch7_design_check.py')).read_text(); ns = {}; exec(src[src.index('PIT='):src.index('bad=[]')], ns); ISLES, OBJ, ISLE_R, TREE, PIT = (ns[k] for k in ('ISLES', 'OBJ', 'ISLE_R', 'TREE', 'PIT'))
bad = []
def ck(n, ok, i=''): print('通过' if ok else '不行', n, i); ok or bad.append(n)
# 一、量水：5 勺壶、3 勺壶，量出 4 勺
def nxt(s, A=5, B=3):
    a, b = s; p = min(a, B - b); q = min(b, A - a); return {(A, b): '装满大壶', (a, B): '装满小壶', (0, b): '倒空大壶', (a, 0): '倒空小壶', (a - p, b + p): '大壶倒进小壶', (a + q, b - q): '小壶倒进大壶'}
def solve(s0):
    Q = deque([(s0, [])]); seen = {s0}
    while Q:
        s, L = Q.popleft()
        if s[0] == 4: return L
        for t, w in nxt(s).items():
            if t not in seen: seen.add(t); Q.append((t, L + [w]))
best = solve((0, 0)); ck('量水：最少几步', len(best) == 6, best)
reach = {(0, 0)}; Q = [(0, 0)]
while Q: s = Q.pop(); [(reach.add(t), Q.append(t)) for t in nxt(s) if t not in reach]
ck('量水：随便倒到哪一步都还做得出来', all(solve(s) is not None for s in reach), f'{len(reach)} 种样子，最远还要 {max(len(solve(s)) for s in reach)} 步')
# 二、水车：大把手 3 格，小把手 2 格，一圈 8 格，水只够拉 N 次
for n, need in ((3, 7), (4, 3)):
    ok = [c for c in itertools.combinations_with_replacement((3, 2), n) if sum(c) % 8 == need]; ck(f'水车：拉 {n} 次，要停在往前第 {need} 格', len(ok) == 1, ok)
# 四、影子：灯到墙 12 格，纸片一样大，放在第 d 格，影子放大 12/d 倍
slots, want = (2, 3, 4, 6), (4, 3, 2); ok = [p for p in itertools.permutations(slots, 3) if tuple(12 / d for d in p) == want]; ck('影子：三张纸片放哪三格', len(ok) == 1, (ok, '四格的倍数', [12 / d for d in slots]))
# 三、转地图：石板上的图比真的小岛转了四分之一圈。三个看错的地方也都挖得到，但不一样
cx, cz = ISLES['cherry']; objs = [(x, z, r) for _, x, z, r in OBJ['cherry']]; clear = lambda p, gap=.9: math.dist(p, (cx, cz)) < ISLE_R - .9 and all(math.dist(p, (x, z)) - r > gap for x, z, r in objs)
SLABS = None; found = None
for R in [x / 10 for x in range(62, 34, -1)]:
    for a in range(0, 360, 5):
        q = [(R * math.sin(math.radians(a + k * 90)), R * math.cos(math.radians(a + k * 90))) for k in range(4)]; m = (-q[0][0], q[0][1]); P = [(cx + x, cz + z) for x, z in q] + [(cx + m[0], cz + m[1])]
        if all(clear(p, .55) for p in P[:4]) and min(math.dist(P[4], p) for p in P[:4]) > 1.0: found = P; break
    if found: break
if found: far = max(range(4), key=lambda i: min(math.dist(found[i], (x, z)) - r for x, z, r in objs)); found = [found[(far + k) % 4] for k in range(4)] + [(2 * cx - found[far][0], found[far][1])]      # 答案挑离现成东西最远的那个，免得一眼看出来
ck('转地图：答案和三个看错的地方都在空地上', bool(found), [tuple(round(v, 1) for v in p) for p in found or []])
for x in [v / 5 for v in range(int(cx * 5 - 30), int(cx * 5 + 31))]:
    for z in [v / 5 for v in range(int(cz * 5 - 30), int(cz * 5 + 31))]:
        if clear((x, z), 1.15) and all(math.dist((x, z), p) > 1.9 for p in found[:4]): SLABS = SLABS or []; SLABS.append((math.dist((x, z), (cx, cz)), x, z))
ck('转地图：石板放得下', bool(SLABS), f'{len(SLABS or [])} 个地方都行')
# 位置
NEW = dict(glass=[('量水的木桌', -22.6, -8.6, .7)], wheel=[('小把手', -22.0, -46.2, .4)], cherry=[('花瓣下的石板', 18.2, -13.2, 1.0)], gear=[('影子墙', 17.6, -52.6, .9)], ground=[('树洞门口', 0, 69.9, .5)])
for z, L in NEW.items():
    for n, x, y, r in L:
        g = min(math.dist((x, y), (a, b)) - q - r for _, a, b, q in OBJ[z]); inn = math.dist((x, y), ISLES[z]) + r < ISLE_R - .1 if z in ISLES else math.dist((x, y), PIT) - r > 6.0; ck(f'位置：{n}', g > .3 and inn, f'({x:.1f},{y:.1f})，离最近的东西 {g:.2f} 米')
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw, ImageFont
    F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc' % ('Bold' if b else 'Regular'), s, index=2); W = Image.new('RGB', (1800, 1560), '#f6efdc'); D = ImageDraw.Draw(W); K = 19; X = lambda x, z: (640 + x * K, 90 + (z + 60) * K); dot = lambda x, z, r, f, o=None: D.ellipse([X(x, z)[0] - r * K, X(x, z)[1] - r * K, X(x, z)[0] + r * K, X(x, z)[1] + r * K], fill=f, outline=o, width=3)
    D.text((40, 22), '第七章支线 · 俯视图（天亮以后，天上的五块岛）', font=F(34, True), fill='#4a3a22')
    for k, c in ISLES.items(): a = math.atan2(c[0] - TREE[0], c[1] - TREE[1]); D.line([X(TREE[0] + math.sin(a) * 10, TREE[1] + math.cos(a) * 10), X(c[0] - math.sin(a) * 7, c[1] - math.cos(a) * 7)], fill='#a9794a', width=34)
    dot(*TREE, 11, '#a8c686', '#6f9455'); dot(*TREE, 3.2, '#8a5a36'); D.text(X(-2.1, -31), '大树', font=F(30, True), fill='white')
    COL = dict(glass='#cfe3b4', wheel='#e9f0f7', cherry='#f6cfdc', gear='#d9cdb6'); PAIR = dict(glass='一 四勺水\n涵涵 + 佑佑', wheel='二 转水车\n汤团 + 北北', cherry='三 花瓣下的地图\n欧弟 + 派派', gear='四 影子一样大\n甲寻 + 甲溯')
    for k, c in ISLES.items():
        dot(*c, ISLE_R, COL[k], '#8c8064'); [(dot(x, z, max(r, .35), '#c9bfa6')) for _, x, z, r in OBJ[k]]; [(D.text((X(x, z)[0], X(x, z)[1] + 9), n.split('（')[0], font=F(15), fill='#6b6048', anchor='mm')) for n, x, z, r in OBJ[k]]
        for n, x, z, r in NEW[k]: dot(x, z, max(r, .55), '#e8862a', '#8a4208'); D.text((X(x, z)[0], X(x, z)[1] - max(r, .55) * K - 15), n, font=F(20, True), fill='#a24706', anchor='mm')
        lx = X(c[0], c[1])[0]; ly = X(c[0], c[1] - 7.5)[1] - 66 if c[1] < -30 else X(c[0], c[1] + 7.5)[1] + 8; D.multiline_text((lx - 130, ly), PAIR[k], font=F(25, True), fill='#4a3a22', spacing=4)
    for i, p in enumerate((found or [])[:4]): dot(*p, .42, '#d23c50' if i == 0 else '#f7f1e2', '#8a2030')
    y = 1262; D.rounded_rectangle([40, y, 1240, 1530], 18, fill='#fffaf0', outline='#c9a96a', width=3)
    for i, t in enumerate(('橙色 = 新加的东西；灰色 = 主线原有的。', '红点 = 地图题的答案；白点 = 没转图、转反了、转多了会挖到的地方。', '四块碎片找齐 → 大树根旁的树洞亮起来 → 树冠观景台。', '观景台在地面上那棵树的树顶，从树洞进去，黑一下屏到上面。')): D.text((66, y + 24 + i * 60), t, font=F(26), fill='#4a3a22')
    bx = 1300; D.rounded_rectangle([bx, 90, 1770, 1530], 18, fill='#fffaf0', outline='#c9a96a', width=3); D.text((bx + 26, 108), '四道题', font=F(30, True), fill='#4a3a22'); yy = 170
    def head(t): 
        global yy; D.text((bx + 26, yy), t, font=F(24, True), fill='#a24706'); yy += 42
    head('一 四勺水（最少 6 步）')
    for i, (a, b) in enumerate(((5, 0), (2, 3), (2, 0), (0, 2), (5, 2), (4, 3))):
        x0 = bx + 26 + i * 73
        for j, (v, cap) in enumerate(((a, 5), (b, 3))): X0 = x0 + j * 33; D.rectangle([X0, yy + (5 - cap) * 16, X0 + 26, yy + 80], outline='#6b5436', width=2); v and D.rectangle([X0 + 3, yy + 80 - v * 16, X0 + 23, yy + 78], fill='#6db4e0')
        D.text((x0 + 28, yy + 94), f'{a}·{b}', font=F(17), fill='#4a3a22', anchor='mm')
    yy += 135; head('二 转水车（一圈 8 格）')
    for g, (st, n, need) in enumerate(((0, 3, 7), (0, 4, 3))):
        ox, oy = bx + 120 + g * 225, yy + 95; D.ellipse([ox - 72, oy - 72, ox + 72, oy + 72], outline='#8a5a36', width=7)
        for k in range(8): a = math.radians(-90 + k * 45); px, py = ox + 72 * math.cos(a), oy + 72 * math.sin(a); f = '#e8862a' if k == 0 else '#58a45c' if k == need else '#e8dcc0'; D.ellipse([px - 15, py - 15, px + 15, py + 15], fill=f, outline='#6b5436', width=2)
        D.multiline_text((ox, oy), f'拉 {n} 次\n到绿格', font=F(19, True), fill='#4a3a22', anchor='mm', align='center')
    yy += 190; D.text((bx + 26, yy), '大把手 3 格，小把手 2 格，只往前转', font=F(19), fill='#4a3a22'); yy += 50; head('三 花瓣下的地图')
    for g, rot in enumerate((90, 0)):
        ox, oy = bx + 120 + g * 225, yy + 90; D.ellipse([ox - 80, oy - 80, ox + 80, oy + 80], fill='#f6cfdc' if g else '#d8d2c6', outline='#6b5436', width=3); q = 80 / ISLE_R
        def pt(x, z): u, v = (x - cx) * q, (z - cz) * q; t = math.radians(rot); return ox + u * math.cos(t) - v * math.sin(t), oy + u * math.sin(t) + v * math.cos(t)
        for (x, z), s, f in (((24.2, -14.8), 13, '#c65b86'), ((17, -9.4), 9, '#8d8d99'), ((21.6, -7.4), 9, '#8a5a36')): a, b = pt(x, z); D.ellipse([a - s, b - s, a + s, b + s], fill=f)
        a, b = pt(*found[0]); D.text((a, b), '★' if not g else '？', font=F(30, True), fill='#d23c50', anchor='mm'); D.text((ox, oy + 98), '石板上的图' if not g else '真的小岛', font=F(19), fill='#4a3a22', anchor='mm')
    yy += 225; head('四 影子一样大（灯到墙 12 格）'); ox, oy = bx + 40, yy + 110; D.ellipse([ox - 14, oy - 14, ox + 14, oy + 14], fill='#ffc84a', outline='#8a5a36', width=2); wl = ox + 12 * 32
    for d_, m in ((3, 4), (4, 3), (6, 2)): x0 = ox + d_ * 32; D.line([ox, oy, wl, oy - m * 24], fill='#e5cf9a', width=2); D.rectangle([x0 - 4, oy - 24, x0 + 4, oy], fill='#58a45c'); D.text((x0, oy + 18), str(d_), font=F(18), fill='#4a3a22', anchor='mm'); D.text((wl + 12, oy - m * 24), f'{m}倍', font=F(16), fill='#4a3a22', anchor='lm')
    D.line([wl, oy - 110, wl, oy + 8], fill='#6b5436', width=6); D.text((bx + 26, oy + 42), '一样大的纸片，离灯越近，影子越大', font=F(19), fill='#4a3a22'); W.save(sys.argv[1])
print('有问题：' + '、'.join(bad) if bad else '全部通过'); sys.exit(bool(bad))
