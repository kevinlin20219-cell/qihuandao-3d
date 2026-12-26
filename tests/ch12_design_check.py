#!/usr/bin/env python3
"""第一、二章加内容：坐标和谜题核对（设计阶段用，改了坐标或题目要重跑）。
先跑一次 tools/envart/ch1/reach.py（会写 /tmp/reach.json：第一章真的能走到的格子），再跑本文件。
查：新东西都在能走的地方；彼此和旧东西隔开，按 E 不会串；滚石路线不撞树和石头；四根漂木只有一种先后能拿光，而且单看一岸猜不出来。"""
import json, math, struct, itertools, sys, os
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
STAND1 = {  # 孩子站着按键的地方
    '望远镜': (-25.1, -9.3), '花田碎片': (-12.5, 6.0), '小小鸟': (18.2, -5.4), '鸟窝下': (20.4, -2.9), '木料堆': (-4.7, -35.6), '实验台': (6.4, -38.6),
    '配重石起点': (9.9, -42.1), '绞盘': (-5.0, -46.0), '松鼠露面': (-8.4, -44.6), '树洞': (-6.8, -39.6)}
OLD1 = {'铁钩': (-24.2, -7.2), '藤条': (1.2, -16.2), '木盒站位': (-3.70, -41.41), '绳扣': (2.6, -48.6), '配重石架': (5.0, -46.0), '绞盘圈': (-5.0, -46.0)}
SQ = [(-8.4, -44.6), (-10.4, -45.4), (-9.6, -41.6), (-8.6, -39.8), (-6.8, -39.6)]
ROLL = [(9.9, -42.1), (5.7, -41.9), (5.05, -46.6)]
print('第一章')
for k, p in STAND1.items(): ok(walk1(p), f'{k} {p} 走得到，地面 {H.get((round(p[0]), round(p[1])), -9):.2f}')
for (a, p), (c, q) in itertools.combinations(STAND1.items(), 2):
    if D(p, q) < 2.6: ok(False, f'{a} 和 {c} 只隔 {D(p, q):.1f} 米')
for a, p in STAND1.items():
    for c, q in OLD1.items():
        if a == '绞盘' and c == '绞盘圈': continue
        if D(p, q) < 2.0: ok(False, f'{a} 离旧的「{c}」只有 {D(p, q):.1f} 米')
for p in SQ: ok(walk1(p), f'松鼠落脚点 {p} 走得到')
L = 0; clear = 9
for p, q in zip(ROLL, ROLL[1:]):
    m = int(D(p, q) / .1)
    for i in range(m + 1):
        x, z = p[0] + (q[0] - p[0]) * i / m, p[1] + (q[1] - p[1]) * i / m
        clear = min(clear, min(math.hypot(x - c[0], z - c[2]) - c[3] for c in CYL if c[1] + c[4] > 1.7))
        for ix in range(-1, 2):
            for iz in range(-1, 2):
                h = H.get((round(x) + ix, round(z) + iz))
                if (h is None or h > 1.66) and math.hypot(round(x) + ix - x, round(z) + iz - z) < .85 and z > -46: clear = min(clear, math.hypot(round(x) + ix - x, round(z) + iz - z))
    L += D(p, q)
ok(clear > .75, f'滚石路线长 {L:.1f} 米，离最近的树或石头 {clear:.2f} 米（石头半宽 0.45）')

# ---------------- 第二章 ----------------
print('第二章')
W2 = [(-22, -6, 18, 30), (-22, -6, -20, 18), (-24, -6, -40, -20), (6, 22, -20, 14), (6, 24, -40, -20), (28, 50, 46, 52), (28, 50, 60, 68), (36, 44, 68, 76)]
walk2 = lambda p, m=.45: any(x0 + m <= p[0] <= x1 - m and z0 + m <= p[1] <= z1 - m for x0, x1, z0, z1 in W2)
BOX2 = [(-7.75, -23.0, 2.7, 5.4), (7.75, -24.2, 2.7, 3.0), (-19, -14, 4.3, 4.3), (17.2, -8.2, 3.3, .6), (14.6, -9.8, .7, .7), (-8.55, 11, .45, 2.3), (-7.6, 11, 1.3, 2.6), (-12, 7, 1, 1), (-11.9, -5, .2, .2), (-11.9, -20.4, .2, .2), (37.6, 74, .4, .4), (42.4, 74, .4, .4)]
def box2(p): return min(math.hypot(max(0, abs(p[0] - x) - w / 2), max(0, abs(p[1] - z) - d / 2)) for x, z, w, d in BOX2)
STAND2 = {'红皮木桩': (-7.0, -29.8), '大枯木桩（这边）': (-7.0, -27.0), '青苔木桩': (7.0, -32.6), '白桦木桩': (7.0, -29.6), '大枯木桩（对岸）': (7.0, -26.8), '古碑': (10.5, -33.0),
          '石钮（这边）': (-7.0, -38.2), '石钮（对岸）': (7.0, -38.2), '空心石板': (-17.0, -31.0), '樱花树下': (20.2, -17.4), '红皮木上岸': (-10.4, -36.4), '笔记石': (37.4, 70.4)}
OLD2 = {'撑杆': (-7, -16), '拉杆': (7, -16), '船屋门': (-16.6, -14), '干浮木1': (16, 4), '干浮木2': (11, -13), '泡水木': (-15.5, -18)}
for k, p in STAND2.items(): ok(walk2(p) and box2(p) > .5, f'{k} {p} 走得到，离最近的大件 {box2(p):.1f} 米')
for (a, p), (c, q) in itertools.combinations(list(STAND2.items()) + list(OLD2.items()), 2):
    if D(p, q) < 2.6: ok(False, f'{a} 和 {c} 只隔 {D(p, q):.1f} 米')
# 四根漂木：[拉的那一头, 另一头]，都浮在闸门（z=-24）上游
LOG = {'青苔木': ((5.6, -32.6), (-4.6, -28.4)), '红皮木': ((-5.7, -29.6), (4.4, -28.3)), '白桦木': ((5.6, -29.8), (-4.4, -25.3)), '大枯木': ((-5.2, -25.9), (5.2, -26.3))}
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
