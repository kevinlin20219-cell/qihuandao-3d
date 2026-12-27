#!/usr/bin/env python3
"""第一、二章加内容：坐标和谜题核对（设计阶段用，改了坐标或题目要重跑）。
先跑一次 tools/envart/ch1/reach.py（会写 /tmp/reach.json：第一章真的能走到的格子），再跑本文件。
查：新东西都在能走的地方；彼此和旧东西隔开，按 E 不会串；滚石路线不撞树和石头；四根漂木只有一种先后能拿光，而且单看一岸猜不出来。"""
import json, math, re, struct, itertools, sys, os
G = os.path.dirname(os.path.abspath(__file__)) + '/..'
bad = []
def ok(c, s):
    print(('  通过 ' if c else '★ 不过 ') + s)
    if not c: bad.append(s)
D = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])

# ---------------- 第一章 ----------------
R = json.load(open('/tmp/reach.json'))['4 桥升起']['R']; H = {tuple(map(int, k.split(','))): v for k, v in R.items() if v is not None}
b = open(G + '/site/models/ch1_env/col.wasm', 'rb').read(); n = struct.unpack('<I', b[:4])[0]; CYL = json.loads(b[4:4 + n])['cyl']
walk1 = lambda p: (round(p[0]), round(p[1])) in H
SRC = open(G + '/src/level/ch1_spots.ts').read() + open(G + '/src/level/ch1_side.ts').read()
def spot(n):  # 直接读代码里的坐标，改了代码不用再改这里
    m = re.search(r'\b' + n + r'(?:: ?[^=,]*(?:\[[^\]]*\])?)? = \[([-\d., ]+)\]', SRC); v = [float(t) for t in m.group(1).split(',')]; return (v[0], v[-1])
STAND1 = {  # 孩子站着按键的地方
    '望远镜': spot('SCOPE_AT'), '花田碎片': spot('FLOWER'), '小小鸟': spot('CHICK'), '鸟窝下': spot('NEST_AT'), '圆木堆旁': (-5.4, -34.2), '实验桌旁': (6.0, -39.7),
    '配重石旁': (6.6, -41.0), '绞盘': spot('WINCH'), '松鼠露面': (-7.5, -45.3), '树洞': spot('HOLE_AT'), '笔记石': spot('NOTE_AT')}
SQ = [(float(a), float(c)) for a, c in re.findall(r'\[(-?[\d.]+), GY, (-?[\d.]+)\]', re.search(r'const PATH.*?\]\]', SRC).group(0))]
def along(s, X0=7.7, Z0=-42.2, R=.75, XC=5.75):  # 和 ch1_spots.ts 的 along 一样
    L1, A, L2 = X0 - XC, R * math.pi / 2, 46.9 + Z0 - R
    if s < L1: return (X0 - s, Z0)
    if s < L1 + A: a = (s - L1) / R; return (XC - R * math.sin(a), Z0 - R + R * math.cos(a))
    return (XC - R, Z0 - R - (s - L1 - A))
TOTAL = 1.95 + .75 * math.pi / 2 + 3.95; ROLL = [along(TOTAL * i / 60) for i in range(61)]
print('第一章')
for k, p in STAND1.items(): ok(walk1(p), f'{k} {p} 走得到，地面 {H.get((round(p[0]), round(p[1])), -9):.2f}')
NEAR1 = {  # 按 E 的地方和半径；两处重叠就可能按串
    '望远镜': (spot('SCOPE_AT'), 1.35), '花田碎片': (spot('FLOWER'), 1.2), '小小鸟': (spot('CHICK'), 1.5), '鸟窝': (spot('NEST_AT'), 2.1), '圆木堆': (spot('ROUND'), 1.95), '方木堆': (spot('SQUARE'), 1.95),
    '实验桌': (spot('TABLE'), 1.75), '配重石': ((7.7, -42.2), 2.0), '绞盘': (spot('WINCH'), 1.9), '松鼠': ((-7.5, -45.3), 2.1), '树洞': (spot('HOLE_AT'), 1.2), '笔记石': (spot('NOTE_AT'), 1.7), '铁钩': ((-24.2, -7.2), 1.6), '藤条': ((1.2, -16.2), 1.6), '木盒': ((-3.7, -41.41), 1.8), '绳扣': ((2.6, -48.6), 2.0)}
FINE1 = {('圆木堆', '方木堆'): '取近的那一堆', ('小小鸟', '鸟窝'): '捧起来以后才轮到鸟窝', ('绞盘', '松鼠'): '松果取出来以后松鼠才来', ('望远镜', '铁钩'): '铁钩近就先捡铁钩', ('圆木堆', '树洞'): '走近就捡，不用按键', ('方木堆', '树洞'): '走近就捡，不用按键'}
for (a, (p, r)), (c, (q, t)) in itertools.combinations(NEAR1.items(), 2):
    if D(p, q) < r + t: ok((a, c) in FINE1, f'{a} 和 {c} 隔 {D(p, q):.1f} 米，范围有重叠' + (f'：{FINE1[(a, c)]}' if (a, c) in FINE1 else ''))
for p in SQ: ok(walk1(p), f'松鼠落脚点 {p} 走得到')
L = 0; clear = 9
for p, q in zip(ROLL, ROLL[1:]):
    m = max(1, int(D(p, q) / .1))
    for i in range(m + 1):
        x, z = p[0] + (q[0] - p[0]) * i / m, p[1] + (q[1] - p[1]) * i / m
        clear = min(clear, min(math.hypot(x - c[0], z - c[2]) - c[3] for c in CYL if c[1] + c[4] > 1.7))
        for ix in range(-1, 2):
            for iz in range(-1, 2):
                h = H.get((round(x) + ix, round(z) + iz))
                if (h is None or h > 1.66) and math.hypot(round(x) + ix - x, round(z) + iz - z) < .85 and z > -46 and D((round(x) + ix, round(z) + iz), ROLL[0]) > 1.1: clear = min(clear, math.hypot(round(x) + ix - x, round(z) + iz - z))
    L += D(p, q)
ok(clear > .75, f'滚石路线长 {L:.1f} 米，离最近的树或石头 {clear:.2f} 米（石头半宽 0.45）')

# ---------------- 第二章 ----------------
print('第二章')
W2 = [(-22, -6, 18, 30), (-22, -6, -20, 18), (-24, -6, -40, -20), (6, 22, -20, 14), (6, 24, -40, -20), (28, 50, 46, 52), (28, 50, 60, 68), (36, 44, 68, 76)]
walk2 = lambda p, m=.45: any(x0 + m <= p[0] <= x1 - m and z0 + m <= p[1] <= z1 - m for x0, x1, z0, z1 in W2)
BOX2 = [(-7.75, -23.0, 2.7, 5.4), (7.75, -24.2, 2.7, 3.0), (-19, -14, 4.3, 4.3), (17.2, -8.2, 3.3, .6), (14.6, -9.8, .7, .7), (-8.55, 11, .45, 2.3), (-7.6, 11, 1.3, 2.6), (-12, 7, 1, 1), (-11.9, -5, .2, .2), (-11.9, -20.4, .2, .2), (37.6, 74, .4, .4), (42.4, 74, .4, .4)]
def box2(p): return min(math.hypot(max(0, abs(p[0] - x) - w / 2), max(0, abs(p[1] - z) - d / 2)) for x, z, w, d in BOX2)
SRC2 = open(G + '/src/level/ch2_spots.ts').read()  # 第二章也直接读代码里的坐标
def s2(n): m = re.search(r'\b' + n + r': XZ = \[([-\d.]+), ([-\d.]+)\]', SRC2); return (float(m.group(1)), float(m.group(2)))
NAME2 = ['青苔木', '红皮木', '白桦木', '大枯木']; STK = [(int(a), (float(b), float(c)), d) for a, b, c, d in re.findall(r"\{ log: (\d), at: \[([-\d.]+), ([-\d.]+)\], side: '(\w+)' \}", SRC2)]
STAND2 = {f'{NAME2[i]}桩（{"这边" if d == "west" else "对岸"}）': p for i, p, d in STK}
STAND2.update({'古碑': s2('STELE'), '石钮（这边）': s2('BTN_W'), '石钮（对岸）': s2('BTN_E'), '蘑菇圈石板': s2('RING'), '樱花树下': s2('CHERRY'), '红皮木树洞': s2('RED'), '笔记石': s2('NOTE2')})
OLD2 = {'撑杆': (-7, -16), '拉杆': (7, -16), '船屋门': (-16.6, -14), '干浮木1': (16, 4), '干浮木2': (11, -13), '泡水木': (-15.5, -18)}
for k, p in STAND2.items(): ok(walk2(p) and box2(p) > .5, f'{k} {p} 走得到，离最近的大件 {box2(p):.1f} 米')
for (a, p), (c, q) in itertools.combinations(list(STAND2.items()) + list(OLD2.items()), 2):
    if D(p, q) < 2.6 and not a.endswith('桩（对岸）') and not a.endswith('桩（这边）'): ok(False, f'{a} 和 {c} 只隔 {D(p, q):.1f} 米')
# 四根漂木：[拉的那一头, 另一头]，都浮在闸门（z=-24）上游
LOG = {n: ((float(a), float(c)), (float(d), float(f))) for n, a, c, d, f in re.findall(r"name: '(\S+?)'.*? a: \[([-\d.]+), [-\d.]+, ([-\d.]+)\], b: \[([-\d.]+), [-\d.]+, ([-\d.]+)\]", SRC2)}
OVER = [('青苔木', '红皮木'), ('红皮木', '白桦木'), ('白桦木', '大枯木')]  # 前面的压在后面的上面
def cross(a, b):
    (x1, y1), (x2, y2) = LOG[a]; (x3, y3), (x4, y4) = LOG[b]; d = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
    if abs(d) < 1e-9: return None
    t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / d; u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / d
    return (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t) if 0 < t < 1 and 0 < u < 1 else None
X = {}
for a, c in itertools.combinations(LOG, 2):
    p = cross(a, c)
    if p: X[(a, c)] = p
ok(set(X) == set(OVER), '四根木头正好三处交叉：' + '；'.join(f'{a}压{c} 在 x {p[0]:.1f}（{"这边" if p[0] < 0 else "对岸"}看得清）' for (a, c), p in X.items()))
good = [o for o in itertools.permutations(LOG) if all(o.index(a) < o.index(c) for a, c in OVER)]
ok(len(good) == 1, f'能拿光的先后只有 {len(good)} 种：' + ' → '.join(good[0]))
for side, s in (('这边', -1), ('对岸', 1)):
    see = [r for r in OVER if X[r][0] * s > 0]; k = [o for o in itertools.permutations(LOG) if all(o.index(a) < o.index(c) for a, c in see)]
    ok(len(k) > 1, f'只看{side}（{len(see)} 条线索）还剩 {len(k)} 种可能，猜不出来')
for nme, (p, q) in LOG.items(): ok(abs(p[0]) < 6 and abs(q[0]) < 6 and max(p[1], q[1]) < -24.6, f'{nme} 长 {D(p, q):.1f} 米，全在水里、没穿进闸门')
print('\n全部通过' if not bad else f'\n{len(bad)} 处不过'); sys.exit(bool(bad))
