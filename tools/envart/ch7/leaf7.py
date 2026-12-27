"""第七章叶子贴图：4×6 格，每格 512。一片一片画出来的叶子、花、草（带透明），里层暗外层亮。
0 1 大树叶团 | 2 3 樱花团 | 4 松枝 5 松枝尖 | 6 灌木 7 蕨 | 8 草 9 高草 | 10 小花 11 垂藤 | 12 牵牛花叶 13 常春藤叶 14 葛藤叶 | 15 散花瓣
16 雏菊 17 毛茛和蒲公英 18 勿忘我 19 虞美人 20 羽扇豆 21 红车轴草 | 22 23 大树的细叶团"""
import os, numpy as np, cv2
OUT = os.environ.get('OUT', '/home/claude/w7'); hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255; C = 512; S = 3; M = C * S
class Cell:
    def __init__(s, seed): s.c = np.zeros((M, M, 3), np.uint8); s.a = np.zeros((M, M), np.uint8); s.r = np.random.default_rng(seed)
    def poly(s, p, col): q = np.round(np.asarray(p) * S * 16).astype(np.int32); cv2.fillPoly(s.c, [q], tuple(float(v) for v in np.clip(col, 0, 1) * 255), cv2.LINE_AA, 4); cv2.fillPoly(s.a, [q], 255, cv2.LINE_AA, 4)
    def line(s, p, col, w): q = np.round(np.asarray(p) * S * 16).astype(np.int32); cv2.polylines(s.c, [q], False, tuple(float(v) for v in np.clip(col, 0, 1) * 255), max(1, int(w * S)), cv2.LINE_AA, 4); cv2.polylines(s.a, [q], False, 255, max(1, int(w * S)), cv2.LINE_AA, 4)
    def leaf(s, x, y, a, L, W, col, tip=1.6, fold=.16, notch=0., vein=True):
        """一片叶：左右两半深浅不同，一条中脉"""
        t = np.linspace(0, 1, 13); w = np.sin(np.pi * t ** .8) ** (.9 if notch == 0 else .7) * (1 - t ** 6) * W * (1 - .25 * (t > .6) * (t - .6) * tip); d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]]); bend = s.r.normal() * .10 * L; ax = np.array([x, y]) + d * (t[:, None] * L) + n * (np.sin(t * np.pi) * bend)[:, None]; up = ax + n * w[:, None]; lo = ax - n * w[:, None]
        if notch: up[0] = up[0] - d * notch * L + n * W * .3; lo[0] = lo[0] - d * notch * L - n * W * .3
        side = 1 if n[1] < 0 else -1; s.poly(np.r_[up, ax[::-1]], col * (1 + fold * side)); s.poly(np.r_[lo, ax[::-1]], col * (1 - fold * side)); 
        if vein: s.line(ax[:11], col * 1.28 + .03, max(.5, W * .05))
    def done(s):
        a = cv2.resize(s.a, (C, C), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; c = s.c.astype(np.float32) / 255; m = (s.a > 0).astype(np.float32); 
        for k in (3, 9, 27, 81, 201): b = cv2.blur(c * m[..., None], (k, k)); w = cv2.blur(m, (k, k)); f = (m < .5) & (w > 1e-4); c[f] = (b / np.maximum(w, 1e-5)[..., None])[f]; m[f] = 1        # 边上往外补颜色，免得有黑边
        return cv2.resize(c, (C, C), interpolation=cv2.INTER_AREA), a
def mix(cols, t): t = np.clip(t, 0, 1) * (len(cols) - 1); i = min(int(t), len(cols) - 2); return cols[i] * (1 - t + i) + cols[i + 1] * (t - i)
def cluster(seed, n, L, W, cols, rad=205, stem='5b4630', flower=None, tip=1.6):
    s = Cell(seed); r = s.r; q = []
    for i in range(7): a = r.random() * 6.283; e = np.array([256, 256]) + np.array([np.cos(a), np.sin(a)]) * rad * (.6 + .3 * r.random()); s.line([[256, 256], (np.array([256, 256]) + e) / 2 + r.normal(size=2) * 14, e], hx(stem), 3.2)
    for i in range(n): t = i / n; R = rad * np.sqrt(r.random()) * (1.02 - .25 * t); b = r.random() * 6.283; x, y = 256 + np.cos(b) * R, 256 + np.sin(b) * R; a = b + r.normal() * .75 if r.random() < .75 else r.random() * 6.283; l = L * (.75 + .5 * r.random()); s.leaf(x - np.cos(a) * l * .4, y - np.sin(a) * l * .4, a, l, W * (.8 + .4 * r.random()), mix(cols, t * .8 + r.random() * .2 + .06 * r.normal()) * (1 + r.normal() * .05), tip)
    return s
def bloom(s, x, y, R, a, col, sq=1., k=1.):
    """一朵五瓣花：花瓣尖上有个小缺口"""
    ca, sa = np.cos(a), np.sin(a); tr = lambda p: np.array([x, y]) + np.stack([p[:, 0] * ca - p[:, 1] * sa * sq, p[:, 0] * sa + p[:, 1] * ca * sq], 1)
    for j in range(5): b = j * 1.2566; u = np.array([np.cos(b), np.sin(b)]); n = np.array([-u[1], u[0]]); P = np.array([[0, .02], [.3, .27], [.62, .37], [.88, .27], [1, .12], [.9, 0], [1, -.12], [.88, -.27], [.62, -.37], [.3, -.27]]) * R; s.poly(tr(P[:, :1] * u + P[:, 1:] * n), col * (1.02 if j % 2 else .955)); s.poly(tr(P[[0, 1, 9]][:, :1] * .8 * u + P[[0, 1, 9]][:, 1:] * .7 * n), col * f3(.93, .68, .76))
    for j in range(6): b = j * 1.05 + .3; s.line(tr(np.array([[0, 0], [np.cos(b), np.sin(b)]]) * R * .34), hx('d9587d') * k, .8)
f3 = lambda *a: np.array(a, np.float32)
def sakura(seed, n, dense):
    s = Cell(seed); r = s.r; cols = [hx('b9698a'), hx('dd94ae'), hx('f2bccd'), hx('fbdbe4'), hx('fff0f3')]
    for i in range(5): a = r.random() * 6.283; s.line([[256, 256], 256 + np.array([np.cos(a), np.sin(a)]) * 170], hx('5a3d3a'), 3)
    for i in range(n): t = i / n; R = 200 * np.sqrt(r.random()) * (1.03 - .3 * t); b = r.random() * 6.283; bloom(s, 256 + np.cos(b) * R, 256 + np.sin(b) * R, (27 + 13 * r.random()) * (.85 + .2 * t), r.random() * 6.283, mix(cols, t * .85 + .15 * r.random()), .65 + .35 * r.random())
    for i in range(6): a = r.random() * 6.283; s.leaf(256 + np.cos(a) * 160, 256 + np.sin(a) * 160, a, 46, 9, mix([hx('8d5a44'), hx('b98352')], r.random()))
    return s
def conifer(seed, tip=False):
    """一根松枝：主枝两边分出十几根小枝，小枝上长针叶；小枝之间留空"""
    s = Cell(seed); r = s.r; cols = [hx('14302a'), hx('22503f'), hx('367354'), hx('5b9a66'), hx('92c081')]; ax = lambda u: np.array([256 + np.sin(u * 2.4 + seed) * 12, 503 - u * 488]); K = 15; tw = []
    for k in range(K):
        for sg in (-1, 1): u = .03 + .93 * (k + .5 * (sg > 0) + .25 * r.random()) / K; Lb = (178 * (1 - u) ** .75 * min(1, .45 + u * 3.2) + 20) * (.80 + .32 * r.random()) * (.72 if tip else 1); tw.append((u, sg, Lb))
    for lay in (0, 1):
        for u, sg, Lb in tw:
            o = ax(u); a = -np.pi / 2 + sg * (1.12 - .42 * u + r.normal() * .06); P = [o]; b = a
            for q in range(6): b += -sg * .055; P.append(P[-1] + np.array([np.cos(b), np.sin(b)]) * Lb / 6)
            P = np.array(P); s.line(P, hx('3c2f24'), 2.2 if lay == 0 else 1.2); m = int(Lb / 3.4)
            for i in range(m):
                v = i / m; j = min(5, int(v * 6)); p = P[j] + (P[j + 1] - P[j]) * (v * 6 - j); d = P[j + 1] - P[j]; e = np.arctan2(d[1], d[0]) + (1 if i % 2 else -1) * (.72 - .25 * v + r.normal() * .10); nl = (27 - 11 * v) * (.8 + .4 * r.random()) * (1 if lay == 0 else .82); q = p + np.array([np.cos(e), np.sin(e)]) * nl; w = np.array([-np.sin(e), np.cos(e)]) * 1.9; up = -np.sin(e) * .10; s.poly([p - w * .6, p + (q - p) * .45 - w, q, p + (q - p) * .45 + w, p + w * .6], mix(cols, .10 + lay * .36 + v * .32 + up + r.random() * .14))
    for i in range(46): u = i / 46; o = ax(u); e = -np.pi / 2 + (1 if i % 2 else -1) * (.5 + r.normal() * .12); q = o + np.array([np.cos(e), np.sin(e)]) * 20; w = np.array([-np.sin(e), np.cos(e)]) * 1.8; s.poly([o - w, q, o + w], mix(cols, .55 + .3 * r.random()))
    return s
def fern():
    s = Cell(70); r = s.r; cols = [hx('2d5227'), hx('4b7d34'), hx('79a94a'), hx('a8cb69')]
    for f, (a0, L) in enumerate([(-2.35, 330), (-.8, 330), (-1.95, 400), (-1.2, 400), (-1.57, 440)]):
        P = [np.array([256., 500.])]; a = a0
        for k in range(30): a += (.028 if a0 > -1.57 else -.028) * (1.1 if f < 4 else .25); P.append(P[-1] + np.array([np.cos(a), np.sin(a)]) * L / 30)
        P = np.array(P); s.line(P, cols[0], 2.6)
        for k in range(3, 30):
            d = P[k + 1] - P[k]; b = np.arctan2(d[1], d[0]); l = 74 * np.sin(np.pi * min(1, (k / 30) * .85 + .14)) ** .8
            for sg in (-1, 1): s.leaf(P[k][0], P[k][1], b + sg * 1.12, l, l * .135, mix(cols, .2 + f * .13 + k / 30 * .3), vein=False)
    return s
def grass(seed, n, h, cols, seedh=False, wd=7.5):
    s = Cell(seed); r = s.r
    for i in range(n):
        t = i / n; x = 256 + (r.random() - .5) * 250 * (1 - .25 * t); a = -np.pi / 2 + (x - 256) / 300 * .9 + r.normal() * .16; L = h * (.6 + .5 * r.random()) * (1 - abs(x - 256) / 420); bend = (x - 256) / 256 * .9 + r.normal() * .35; P = []; p = np.array([x, 511.]); w = wd * (.7 + .6 * r.random())
        for k in range(9): u = k / 8; P.append((p.copy(), w * (1 - u) ** .75)); b = a + bend * u; p = p + np.array([np.cos(b), np.sin(b)]) * L / 8
        c = mix(cols, t * .7 + .3 * r.random()); A = np.array([q for q, _ in P]); W = np.array([v for _, v in P])[:, None]; nn = np.array([1., 0]); 
        for k in range(8): u = k / 8; s.poly([A[k] - nn * W[k], A[k + 1] - nn * W[k + 1], A[k + 1], A[k]], c * (.82 + .4 * u)); s.poly([A[k] + nn * W[k], A[k + 1] + nn * W[k + 1], A[k + 1], A[k]], c * (.72 + .36 * u))
        if seedh and r.random() < .3:
            for k in range(9): q = A[8] + (A[7] - A[8]) * k * .16; s.leaf(q[0], q[1], -1.57 + (1 if k % 2 else -1) * .6, 13, 3, hx('cdb77a') * (.9 + .2 * r.random()), vein=False)
    return s
def flowers():
    s = grass(101, 26, 210, [hx('2f5a26'), hx('4f8135'), hx('78a84a')]); r = s.r
    for i in range(13): x = 256 + (r.random() - .5) * 330; y = 330 - r.random() * 200 + abs(x - 256) * .35; s.line([[256 + (x - 256) * .45, 505], [256 + (x - 256) * .8, (y + 505) / 2], [x, y]], hx('5b8a3c'), 2.4); bloom(s, x, y, 21 + 9 * r.random(), r.random() * 6, [hx('f4f1ff'), hx('c9d4ff'), hx('a7b6f7'), hx('ffe9b0')][i % 4], .6 + .3 * r.random())
    return s
def vine():
    s = Cell(111); r = s.r; cols = [hx('27492a'), hx('3f6e38'), hx('659447'), hx('94b862')]
    for j, x0 in enumerate((150, 262, 370)):
        L = [470, 505, 400][j]; P = np.array([[x0 + np.sin(k * .5 + j) * 13, k / 24 * L] for k in range(25)]); s.line(P, hx('4a3b2a'), 3)
        for k in range(1, 25):
            for sg in (-1, 1): a = np.pi / 2 + sg * (.95 + r.normal() * .25); l = (44 - 16 * k / 24) * (.8 + .4 * r.random()); s.leaf(P[k][0], P[k][1], a, l, l * .3, mix(cols, r.random() * .75 + .2 * (sg < 0)))
    return s
def lobed(s, x, y, a, R, shape, col):
    t = np.asarray(shape, np.float32) * R; ca, sa = np.cos(a), np.sin(a); f = lambda p: np.array([x, y]) + np.stack([p[:, 0] * ca - p[:, 1] * sa, p[:, 0] * sa + p[:, 1] * ca], 1); n = len(t); s.poly(f(t), col * .9); h = t.copy(); h[:, 1] = np.minimum(h[:, 1], 0); s.poly(f(h), col * 1.1); return f
HEART = [(-.12, 0), (-.34, .2), (-.36, .5), (-.12, .72), (.2, .66), (.55, .4), (.85, .14), (1.05, 0), (.85, -.14), (.55, -.4), (.2, -.66), (-.12, -.72), (-.36, -.5), (-.34, -.2)]
IVY = [(-.1, 0), (-.3, .3), (-.22, .78), (.08, .45), (.22, .95), (.5, .34), (1.1, 0), (.5, -.34), (.22, -.95), (.08, -.45), (-.22, -.78), (-.3, -.3)]
def big(seed, kind):
    """藤架上那三种藤：叶子要一眼分得开"""
    s = Cell(seed); r = s.r; P = np.array([[256 + np.sin(k * .42 + seed) * 46, k / 20 * 511] for k in range(21)]); s.line(P, hx({'h': '5d7a3c', 'i': '5a4632', 'k': '6b4f30'}[kind]), {'h': 4, 'i': 6, 'k': 11}[kind]); cols = {'h': [hx('4f8a3c'), hx('86bd55')], 'i': [hx('1f4d33'), hx('3f7a4b')], 'k': [hx('3f7a2c'), hx('78ab40')]}[kind]
    for k in range(1, 20, 2 if kind == 'k' else 1):
        sg = 1 if (k // (2 if kind == 'k' else 1)) % 2 else -1; a = np.pi / 2 - sg * (1.05 + r.normal() * .15); st = {'h': 62, 'i': 50, 'k': 74}[kind]; q = P[k] + np.array([np.cos(a), np.sin(a)]) * st; s.line([P[k], q], cols[0], 3.5); c = mix(cols, r.random())
        if kind == 'h': f = lobed(s, q[0], q[1], a + .35 * sg, 56, HEART, c); s.line(f(np.array([[0, 0], [50, 0]])), c * 1.3, 2)
        elif kind == 'i':
            f = lobed(s, q[0], q[1], a + .3 * sg, 52, IVY, c); [s.line(f(np.array([[-5, 0], e])), c * 1.55 + .04, 2.2) for e in ([48, 0], [9, 38], [9, -38])]
        else:
            for e in (-1.15, 1.15, 0): L = 104 if e == 0 else 86; s.leaf(q[0], q[1], a + e, L, L * .36, c * (1.08 if e == 0 else .94), tip=.6, fold=.12)
    if kind == 'h':
        for k in (3, 9, 15): x, y = P[k] + [r.normal() * 40, 0]; [s.poly(np.array([x, y]) + np.stack([np.cos(u), np.sin(u)], 1) * R, cc) for R, cc, u in ((34, hx('7f7fe0'), np.linspace(0, 6.283, 22)), (25, hx('a9a6f3'), np.linspace(0, 6.283, 20)), (11, hx('fff7e0'), np.linspace(0, 6.283, 14)))]
    return s
def stem(s, x0, x1, y, col='5b8a3c', w=2.4):
    """从根上弯着伸到花头的梗"""
    t = np.linspace(0, 1, 9); P = np.stack([x0 + (x1 - x0) * t ** 1.7, 507 + (y - 507) * t], 1); s.line(P, hx(col), w); return P
def disc_(s, x, y, a, b, col, n=18): u = np.linspace(0, 6.283, n); s.poly(np.stack([x + np.cos(u) * a, y + np.sin(u) * b], 1), col)
def ray(s, x, y, R, n, W, cols, sq, a0=0., notch=False):
    """一圈花瓣：sq = 压扁多少（斜着看）；后面的先画、暗一点"""
    o = sorted(range(n), key=lambda j: np.sin(a0 + j * 6.283 / n))
    for j in o:
        b = a0 + j * 6.283 / n + s.r.normal() * .05; L = R * (.92 + .16 * s.r.random()); t = np.array([[.12, .16], [.45, .8], [.78, 1.], [.96, .62], [1.0, .12]] if not notch else [[.10, .2], [.45, .85], [.8, 1.05], [1.0, .7], [.93, .1]]); u = np.array([np.cos(b), np.sin(b)]); m = np.array([-u[1], u[0]]); up = t[:, :1] * L * u + t[:, 1:] * W * m; lo = t[:, :1] * L * u - t[:, 1:] * W * m; f = lambda p: np.array([x, y]) + p * [1, sq]; k = .86 + .16 * (np.sin(b) * .5 + .5); c = mix(cols, s.r.random()); s.poly(f(np.r_[up, lo[::-1]]), c * k); s.poly(f(np.r_[up, (t[:, :1] * L * u)[::-1]]), c * k * 1.05); s.line(f(np.stack([u * L * .2, u * L * .8])), c * k * .88, .7)
def low(seed, n, h, cols): return grass(seed, n, h, [hx(c) for c in cols])
def daisy():
    s = low(161, 18, 190, ('2f5a26', '4f8135', '78a84a')); r = s.r
    for i in range(9): x = 256 + (i - 4) * 46 + r.normal() * 24; y = 70 + 290 * ((i * .618) % 1) + r.normal() * 14; stem(s, 256 + (x - 256) * .4, x, y); R = 40 + 11 * r.random(); sq = .55 + .35 * r.random(); ray(s, x, y, R, 15, 6.6, [hx('e9ecf4'), hx('ffffff')], sq, r.random()); disc_(s, x, y + 1.5, R * .30, R * .30 * sq, hx('c98a1e')); disc_(s, x - 1, y - 1, R * .25, R * .24 * sq, hx('f7c637'))
    return s
def butter():
    s = low(171, 20, 210, ('35602a', '568a38', '86b44e')); r = s.r
    for i in range(12): x = 256 + (i - 5.5) * 36 + r.normal() * 20; y = 90 + 270 * ((i * .618) % 1) + r.normal() * 14; stem(s, 256 + (x - 256) * .4, x, y, '6b963f', 2.); R = 23 + 6 * r.random(); sq = .62 + .3 * r.random(); ray(s, x, y, R, 5, R * .42, [hx('f3b71c'), hx('ffd93f')], sq, r.random() * 6); disc_(s, x, y, R * .26, R * .24 * sq, hx('d98f12'))
    for x, y, R in ((120, 80, 44), (372, 58, 47), (268, 30, 28)):   # 蒲公英的绒球
        y += R; stem(s, 256 + (x - 256) * .3, x, y, '8a9a5c', 3); disc_(s, x, y, R * .16, R * .16, hx('8d7a55'))
        for k in range(46): a = r.random() * 6.283; q = R * (.72 + .28 * r.random()); e = np.array([x + np.cos(a) * q, y + np.sin(a) * q]); s.line([[x, y], e], hx('cfd3cf'), .8); [s.line([e, e + 7 * np.array([np.cos(a + b), np.sin(a + b)])], hx('f8faf6'), 1.1) for b in (-.9, -.3, .3, .9)]
    return s
def forget():
    s = low(181, 30, 170, ('2c5a2e', '4b8040', '74a657')); r = s.r
    for i in range(9):
        x = 256 + (i - 4) * 46 + r.normal() * 20; y = 130 + 230 * ((i * .618) % 1) + r.normal() * 12; stem(s, 256 + (x - 256) * .45, x, y)
        for k in range(9): a = r.random() * 6.283; d = 34 * np.sqrt(r.random()); u, v = x + np.cos(a) * d, y + np.sin(a) * d * .7; ray(s, u, v, 13, 5, 5.6, [hx('5f8fe6'), hx('92b8fb'), hx('b9a4f0')], .8, r.random() * 6); disc_(s, u, v, 3.4, 3., hx('fff3b0'))
    return s
def poppy():
    s = low(191, 14, 230, ('3a6232', '5d8c42', '8bb45c')); r = s.r
    for i in range(6):
        x = 256 + (i - 2.5) * 66 + r.normal() * 22; y = 75 + 260 * ((i * .618 + .3) % 1) + r.normal() * 14; stem(s, 256 + (x - 256) * .4, x, y, '6d8f4a', 2.6); R = 50 + 12 * r.random(); C = [[hx('e2502f'), hx('ff8551')], [hx('ee6f86'), hx('ffa9b0')], [hx('f08a2c'), hx('ffc06a')]][i % 3]; sq = .62 + .2 * r.random(); ray(s, x, y, R, 4, R * .62, C, sq, .4 + r.random(), True); ray(s, x, y + 3, R * .74, 4, R * .44, [C[1], C[1] * 1.05], sq, 1.2 + r.random(), True); disc_(s, x, y + 2, R * .20, R * .17, hx('4b4a2c')); [disc_(s, x + np.cos(b) * R * .26, y + 2 + np.sin(b) * R * .20, 2.2, 2.2, hx('f5d873'), 8) for b in np.arange(9) * .7]
    stem(s, 230, 196, 150, '6d8f4a', 2.2); disc_(s, 190, 158, 11, 17, hx('7c9a55')); return s
def lupin():
    s = low(201, 16, 180, ('2d5a36', '4d8248', '77a75c')); r = s.r
    for i in range(5):
        x = 256 + (i - 2) * 78 + r.normal() * 10; y = 40 + 90 * r.random() + abs(x - 256) * .35; P = stem(s, 256 + (x - 256) * .5, x, y, '5c8745', 3); C = [[hx('6b4fc0'), hx('a98af0'), hx('d9c8ff')], [hx('c0508f'), hx('ee8fc0'), hx('ffd3e6')], [hx('4a63cc'), hx('86a3f5'), hx('d3e0ff')]][i % 3]; L = 235
        for k in range(17):
            u = k / 16; q = np.array([np.interp(y + u * L, P[::-1, 1], P[::-1, 0]), y + u * L]); w = 5 + 19 * u ** .7
            for e in (-1, -.35, .35, 1): c = mix(C, 1 - u * .8 + .1 * r.normal()); disc_(s, q[0] + e * w, q[1] + abs(e) * 4 + r.normal() * 2, 4 + 5.4 * u, 5 + 5.2 * u, c * (1.05 - .14 * abs(e)), 10); disc_(s, q[0] + e * w, q[1] + abs(e) * 4 - 3 * u, 2 + 2 * u, 2 + 2 * u, c * .4 + .6, 8)
    for x in (120, 200, 310, 400): [s.leaf(x, 430, a, 62, 8, hx('5b9150') * (.9 + .2 * r.random())) for a in np.linspace(-3.0, -.14, 7)]
    return s
def clover():
    s = Cell(211); r = s.r
    for i in range(26): x = 256 + (r.random() - .5) * 420; y = 290 + 170 * r.random(); s.line([[256 + (x - 256) * .7, 510], [x, y]], hx('4f7d3a'), 2.); [lobed(s, x, y, a + r.normal() * .1, 25, [(0, 0), (.35, .42), (.85, .46), (1.05, .2), (.92, 0), (1.05, -.2), (.85, -.46), (.35, -.42)], mix([hx('3f7436'), hx('6da24d')], r.random())) for a in (-1.57, .55, 2.6)]; [s.line([[x + np.cos(a - .45) * 14, y + np.sin(a - .45) * 14], [x + np.cos(a) * 17, y + np.sin(a) * 17], [x + np.cos(a + .45) * 14, y + np.sin(a + .45) * 14]], hx('a9cf8c'), 1.3) for a in (-1.57, .55, 2.6)]
    for i in range(7):
        x = 256 + (i - 3) * 60 + r.normal() * 12; y = 150 + 130 * r.random() + abs(x - 256) * .3; stem(s, 256 + (x - 256) * .5, x, y); C = [hx('c04f8c'), hx('ea86b4'), hx('ffd0e2')] if i % 3 else [hx('c9cbb8'), hx('f2f1e2'), hx('ffffff')]
        for k in range(70): a = r.random() * 6.283; d = 29 * np.sqrt(1 - k / 78); p = np.array([x + np.cos(a) * d, y + np.sin(a) * d * .92]); s.leaf(p[0] - np.cos(a) * 7, p[1] - np.sin(a) * 7, a, 15, 2.8, mix(C, k / 70 * .8 + .2 * r.random()), vein=False)
    return s
def fine(seed, G):
    """大树的细叶团：叶子小、多，里头暗外头亮，边上零零碎碎"""
    s = Cell(seed); r = s.r
    for i in range(13): a = i / 13 * 6.283 + r.normal() * .2; e = 256 + np.array([np.cos(a), np.sin(a)]) * 225 * (.65 + .35 * r.random()); s.line([[256, 256], (256 + e) / 2 + r.normal(size=2) * 18, e], hx('4d3c2a'), 2.6)
    n = 250
    for i in range(n): t = i / n; R = 226 * np.sqrt(r.random()) * (1.03 - .34 * t); b = r.random() * 6.283; R *= 1 + .10 * np.sin(b * 5 + seed) + .06 * np.sin(b * 9); x, y = 256 + np.cos(b) * min(R, 226), 256 + np.sin(b) * min(R, 226); a = b + r.normal() * .7; l = 46 * (.75 + .5 * r.random()); s.leaf(x - np.cos(a) * l * .5, y - np.sin(a) * l * .5, a, l, 11.5 * (.8 + .4 * r.random()), mix(G, t * .82 + .16 * r.random() + .05 * r.normal()) * (1 + r.normal() * .05), 1.2)
    return s
def shotcell(L, dim=0.):
    """把 Blender 拍好的几张花贴进一格：L = [(哪张, 左上角 x, y, 多大, 转几度, 明暗)]，先贴的在后面"""
    A = np.zeros((C, C, 4), np.float32)
    for n, x, y, w, an, k in L:
        q = cv2.imread(f'{OUT}/bl6/{n}.png', -1).astype(np.float32) / 255; q[..., :3] *= q[..., 3:]; q = cv2.resize(q, (w, w), interpolation=cv2.INTER_AREA)
        if an: q = cv2.warpAffine(q, cv2.getRotationMatrix2D((w / 2, w / 2), an, 1), (w, w))
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, C), min(y + w, C); q = q[y0 - y:y1 - y, x0 - x:x1 - x]; q[..., :3] *= np.array(k) if np.ndim(k) else k; A[y0:y1, x0:x1] = q + A[y0:y1, x0:x1] * (1 - q[..., 3:])
    a = A[..., 3]; return A[..., 2::-1] / np.maximum(a, 1e-3)[..., None], a
def sak4(): return shotcell([(f'sb{i}', i % 2 * 256 + 3, i // 2 * 256 + 3, 250, 0, 1.) for i in range(4)])
def sakpad():
    r = np.random.default_rng(9); L = []
    for lay, (n, R, k) in enumerate(((9, 165, .70), (8, 140, .86), (5, 80, 1.))):
        for i in range(n): b = i / n * 6.283 + lay * .5 + r.normal() * .15; d = R * (.75 + .3 * r.random()); L.append((f'sb{r.integers(4)}', int(256 + np.cos(b) * d - 90), int(256 + np.sin(b) * d - 90), 180, r.random() * 360, (k * .96, k * .93, k)))
    return shotcell(L)
def petals():
    s = Cell(150); r = s.r
    for i in range(70): R = 235 * np.sqrt(r.random()); b = r.random() * 6.283; s.leaf(256 + np.cos(b) * R, 256 + np.sin(b) * R, r.random() * 6.283, 25 + 8 * r.random(), 8.5, mix([hx('ec9fb8'), hx('f9cfdb'), hx('fff0f4')], r.random()), vein=False, fold=.05)
    return s
def build():
    G = [hx('1f3f2c'), hx('33603a'), hx('4f8245'), hx('79a955'), hx('a9cc72')]; B = [hx('24452a'), hx('3b6a37'), hx('5c8c43'), hx('86b055')]
    return [cluster(1, 74, 98, 24, G), cluster(2, 62, 104, 26, G, 200), sakura(3, 92, 1), sakura(4, 66, 0), conifer(5), conifer(6, True), cluster(7, 96, 66, 19, B, 215), fern(), grass(8, 46, 430, [hx('2c5527'), hx('477a33'), hx('6f9f45'), hx('a3c566')]), grass(9, 34, 500, [hx('49602f'), hx('738444'), hx('a5a65c'), hx('cfc483')], True, 5), flowers(), vine(), big(12, 'h'), big(13, 'i'), big(14, 'k'), petals(), daisy(), butter(), forget(), poppy(), lupin(), clover(), fine(22, G), fine(23, G)]
def spill(c, a):
    """把叶子的颜色铺进透明的地方：不然远处缩小时会把黑底混进来，叶子发黑"""
    L = [(c * a[..., None], a)]
    while min(L[-1][1].shape) > 1: q, w = L[-1]; h, k = w.shape[0] // 2, w.shape[1] // 2; L.append((cv2.resize(q, (k, h), interpolation=cv2.INTER_AREA), cv2.resize(w, (k, h), interpolation=cv2.INTER_AREA)))
    o = L[-1][0].reshape(1, 1, 3) / max(float(np.sum(L[-1][1])), 1e-4)
    for q, w in L[-2::-1]: u = cv2.resize(o, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(*w.shape, 3); k = np.clip(w * 4, 0, 1)[..., None]; o = q / np.maximum(w, 1e-4)[..., None] * k + u * (1 - k)
    return np.where(a[..., None] > .9, c, o).astype(np.float32)
if __name__ == '__main__':
    A = np.zeros((3072, 2048, 4), np.float32)
    SHOT = {11: 't7v', 22: 't7a', 23: 't7b'}      # 这三格用 Blender 拍的真叶子（bl/bl_tree7.py）
    for i, s in enumerate(build()):
        c, a = s.done()
        if i in SHOT: q = cv2.resize(cv2.imread(f'{OUT}/bl6/{SHOT[i]}.png', -1), (C, C), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; c, a = q[..., 2::-1], q[..., 3]
        if i in (2, 3): c, a = (sak4 if i == 2 else sakpad)()      # 樱花：Blender 拍的（bl/bl_sakura.py）
        y, x = i // 4 * C, i % 4 * C; a[:2] = a[:, :2] = a[:, -2:] = 0; A[y:y + C, x:x + C, :3] = spill(np.asarray(c, np.float32), np.asarray(a, np.float32)); A[y:y + C, x:x + C, 3] = a
    cv2.imwrite(OUT + '/leaf.png', (A[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8)); bg = np.array([.42, .5, .62]); p = A[..., :3] * A[..., 3:] + bg * (1 - A[..., 3:]); cv2.imwrite('/tmp/leaf.jpg', cv2.resize((p[..., ::-1] * 255).astype(np.uint8), (1200, 1800), interpolation=cv2.INTER_AREA))
