"""远处的石峰：一根根直着拔起来，顶上长松树，壁上一层层石纹。每张图是一小组山，正面算好颜色、受光、透气，游戏里当远景立牌用。
山形是自己定的，看的是张家界、黄山这类真山。
用法：python3 peak7.py            全部算好，拼成 peak.png（半大：颜色、自己亮）和 peak_l.png（受光、透气、朝上、轮廓）
      python3 peak7.py test 名字  只算一张小样"""
import sys, ctypes, json, cv2, numpy as np
from scipy.spatial import Voronoi
from kit7 import OUT, SUN, noise, f32, i32, fp, ip, CF
K = ctypes.CDLL(OUT + '/peaks7.so')
# 名字: (朝哪边看过去 dx dz, 左右各多宽, 顶高, 每米几像素, 种子, [每座：x z 半径x 半径z 高 斜 台阶]…)
CARDS = {   # 每座：x z 半径x 半径z 高 顶上斜 四周台阶 尖不尖 | 往哪歪 脚宽 腰细 头宽
    'a': ((.55, -.83), 82, 142, 5., 5, [(-12, -4, 17, 15, 122, .55, .35, .12, .05, .5, .16, .10), (27, -8, 12, 12, 92, -.7, .3, .25, -.05, .5, .12, .06), (-46, 2, 10, 10, 66, .6, .4, 0, .04, .6, .14, .12), (52, 2, 8.5, 9, 46, -.4, .4, .3, 0, .6, .1, 0), (8, 24, 9, 8, 34, .5, .5, .2, .03, .8, 0, .05), (-27, 20, 7, 7, 22, .3, .4, .3, 0, .8, 0, 0)]),
    'b': ((-.72, -.69), 62, 94, 4.8, 11, [(-20, 0, 13, 12, 78, -.6, .3, .1, -.06, .5, .15, .12), (14, -6, 10, 10, 56, .5, .4, .5, .03, .6, .1, 0), (38, 4, 8, 8, 34, -.4, .4, .2, 0, .7, .1, .06), (-44, 8, 7, 7, 28, .4, .4, .4, 0, .8, 0, 0)]),
    'c': ((.95, .3), 70, 120, 5., 23, [(10, 0, 14, 13, 104, .5, .3, .55, .03, .6, .05, 0), (-24, -6, 13, 12, 76, -.6, .35, .1, -.05, .5, .16, .12), (42, 6, 9, 9, 50, .5, .4, .1, .06, .6, .14, .14), (-50, 6, 7, 7, 30, .2, .4, .4, 0, .8, 0, 0), (28, 22, 7, 7, 24, .3, .4, .3, 0, .9, 0, 0)]),
    'd': ((-.25, .97), 74, 112, 4.6, 37, [(22, 0, 15, 13, 94, -.5, .35, .15, -.05, .5, .18, .14), (-14, -4, 11, 11, 70, .6, .3, .45, .02, .6, .08, 0), (-42, 4, 9, 9, 42, .4, .4, .15, .05, .6, .12, .10), (48, 8, 7, 7, 30, -.3, .4, .4, 0, .8, 0, 0)]),
    'e': ((.1, -1.), 110, 84, 3.6, 41, [(-60, 0, 16, 13, 52, .3, .4, .5, 0, .7, .05, 0), (-24, -4, 12, 12, 66, -.5, .3, .1, .04, .6, .14, .10), (6, 2, 10, 10, 38, .4, .4, .5, 0, .8, .05, 0), (40, -2, 14, 12, 58, .5, .35, .3, -.03, .6, .10, .05), (72, 4, 11, 10, 34, -.3, .4, .4, 0, .8, .0, 0), (-88, 4, 9, 9, 28, .2, .4, .5, 0, .8, 0, 0)]),
    'f': ((-1., .05), 66, 108, 4.6, 53, [(-6, 0, 16, 14, 90, .4, .4, .7, .02, .7, .0, 0), (-40, 2, 10, 10, 58, .6, .3, .1, .05, .6, .14, .12), (30, 4, 11, 10, 64, -.7, .3, .1, -.06, .6, .15, .12), (48, 8, 6, 6, 26, 0, .4, .4, 0, .8, 0, 0)]),
    'g': ((.55, -.83), 27, 136, 5., 61, [(0, 0, 11, 11, 118, .6, .3, .2, .03, .5, .20, .16), (13, 8, 6.5, 6.5, 40, -.4, .4, .3, 0, .8, 0, 0)]),
    'i': ((.64, .77), 40, 104, 5., 83, [(0, 0, 13, 12, 56, .1, .2, 0, .02, .6, .14, .16), (-20, -4, 8, 8, 38, .4, .4, .2, .05, .7, .1, .1), (21, 4, 7, 7, 24, -.3, .4, .4, 0, .8, 0, 0)]),
    'j': ((.05, -1.), 118, 136, 3.4, 97, None),   # 第六章的雪山（另外算，见 Snow）
    **{f'k{i}': (v, hw, top, 1.9, 200 + i * 17, ('far', n, kind)) for i, (v, hw, top, n, kind) in enumerate((((.8, .6), 92, 92, 7, 0), ((-.4, .92), 120, 74, 9, 1), ((.3, -.95), 78, 104, 5, 0), ((-.9, -.42), 130, 62, 11, 2), ((1., .1), 96, 86, 7, 1), ((-.6, .8), 84, 98, 6, 0), ((.2, .98), 124, 68, 10, 2), ((-.98, .2), 70, 90, 4, 1)))},
    'm': ((-.3, -.95), 70, 96, 3.6, 131, [(-30, 0, 12, 11, 70, .5, .3, .2, .05, .5, .14, .10), (2, -4, 9, 9, 82, -.6, .3, .1, -.04, .5, .18, .14), (22, 4, 12, 11, 48, .5, .4, .5, .02, .7, .06, 0), (46, 2, 8, 8, 60, -.5, .3, .15, .06, .6, .15, .12), (-52, 6, 7, 7, 34, .3, .4, .3, 0, .8, 0, 0), (60, 8, 6, 6, 26, .2, .4, .4, 0, .8, 0, 0)]),
    'h': ((.55, -.83), 50, 46, 5.4, 71, [(-18, 0, 9, 9, 32, .4, .4, .2, .04, .7, .1, .10), (10, 2, 10, 9, 20, -.4, .5, .3, 0, .8, .05, .05), (32, -2, 6, 6, 27, .5, .3, .2, -.05, .7, .12, .10)]),
}
def farset(n, kind, hw, top, seed):
    """远处的一片山：几座高的错开站，矮的填在中间。kind 0 一座独高、1 两头高、2 一排差不多高"""
    r = np.random.default_rng(seed); X = np.linspace(-hw * .80, hw * .80, n) + r.normal(size=n) * hw * .07; e = X / hw; h = {0: 1.05 - 1.1 * np.abs(e - r.uniform(-.35, .35)), 1: .42 + .75 * np.abs(e + r.uniform(-.2, .2)), 2: .40 + .55 * r.random(n) ** 1.3 + .12 * np.cos(e * 4 + r.random() * 6)}[kind]; h = np.clip(h * (.66 + .44 * r.random(n)), .22, .92) * (top - 14); out = []
    for x, y in zip(X, h): w = (6.5 + 7 * r.random()) * (.8 + .35 * y / top); x = float(np.clip(x, -hw + w * 1.7 + 4, hw - w * 1.7 - 4)); out.append((x, r.uniform(-8, 10), w, w * .92, y, r.uniform(-.7, .7), .3 + .2 * r.random(), r.choice([.1, .2, .45, .7]), r.uniform(-.06, .06), .5 + .3 * r.random(), r.uniform(0, .2), r.uniform(0, .14)))
    return out
def tint(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
class Peak:
    def __init__(s, name, q=1.):
        (dx, dz), s.hw, s.top, ppm, seed, P = CARDS[name]; P = farset(P[1], P[2], s.hw, s.top, seed) if P[0] == 'far' else P; s.ppm = ppm * q; s.name = name; r = s.r = np.random.default_rng(seed); d = np.array([dx, 0, dz]) / np.hypot(dx, dz); R = np.array([-d[2], 0, d[0]]); s.L = f32([SUN @ R, SUN[1], -SUN @ d]); s.y0 = -36.
        g = 7.6; xs = np.arange(-s.hw - 6, s.hw + 6, g); zs = np.arange(min(p[1] - p[3] for p in P) - 12, max(p[1] + p[3] for p in P) + 12, g); X, Z = np.meshgrid(xs, zs); X = X + (np.arange(len(zs)) % 2)[:, None] * g * .5; c = np.c_[X.ravel(), Z.ravel()] + (r.random((X.size, 2)) - .5) * g * .95; n = len(c); H = np.full(n, -999.); who = np.zeros(n)
        for pi, (cx, cz, rx, rz, h, sl, st, spk, *_) in enumerate(P):
            q2 = c - [cx, cz]; e = np.sqrt((q2[:, 0] / rx) ** 2 + (q2[:, 1] / rz) ** 2) + (r.random(n) - .5) * .22; k = r.random(n); drop = np.where(e < .5, k * .04, np.where(e < .85, .02 + .16 * k * st * 1.6, .05 + .60 * k ** 2 * (.4 + st))) + spk * .75 * np.clip(e, 0, 1); hh = h * (1 - drop) + sl * q2[:, 0] + (r.random(n) - .5) * 2.5; m = (e < 1.02) & (hh > H); H = np.where(m, hh, H); who = np.where(m, pi, who)
        on = H > -900; V = Voronoi(np.r_[c, [[-900, -900], [900, -900], [900, 900], [-900, 900]]]); nb = [[] for _ in range(n + 4)]; [(nb[a].append(b), nb[b].append(a)) for a, b in V.ridge_points]; I = np.where(on)[0]; pl = np.zeros((len(I), 16, 3), np.float32); cn = np.zeros(len(I), np.int32); pts = V.points
        for j, i in enumerate(I):
            L2 = sorted(nb[i], key=lambda b: np.hypot(*(pts[b] - pts[i])))[:16]; cn[j] = len(L2)
            for a, b in enumerate(L2): v = pts[b] - pts[i]; l = np.hypot(*v); v = v / l; pl[j, a] = [*v, v @ (pts[i] + pts[b]) / 2]
        y = 0; ST = np.zeros(2200, np.float32); a = 0.   # 一层层的石纹：厚薄不一，硬的那层突出来
        while y < 2200:
            hard = r.random() < .22; w = int((r.random() * 1.1 + 1. if hard else r.random() * 11 + 4) * 8); v = (.35 + .55 * r.random()) if hard else (r.random() - .6) * .95; k = np.arange(min(w, 2200 - y)); ST[y:y + len(k)] = v - (.0 if hard else .35 * (1 - k / max(w, 1))); y += w
        ST = cv2.GaussianBlur(ST[:, None], (1, 5), 1.0)[:, 0]; s.C = f32(np.c_[c[I], H[I], .6 + .6 * r.random(len(I)), r.random(len(I)), who[I]]); w = f32(r.random(3) * 6.28); s.P = P; s.sy = r.random(len(P)) * 40; PI = f32([[p[0], p[1], p[8], 0, p[9], p[10], p[11], p[4], y1] for p, y1 in zip(P, s.sy)]); K.pk_init(fp(s.C), ip(cn), fp(f32(pl)), len(I), fp(f32(ST)), len(ST), fp(w), fp(PI), len(P)); s.ST = ST; s.zr = (max(p[1] + p[3] for p in P) + 14, min(p[1] - p[3] for p in P) - 14)
        s.W = int(2 * s.hw * s.ppm); s.H = int((s.top - s.y0) * s.ppm); s.G = np.zeros((s.H, s.W, 10), np.float32); K.pk_render(s.W, s.H, CF(-s.hw), CF(s.top), CF(s.ppm), CF(s.zr[0]), CF(s.zr[1]), fp(s.L), fp(s.G))
    def trees(s):
        r = s.r; S = []; C = s.C; m = 70 * len(C); i = r.integers(0, len(C), m); PX = f32([[p[0], p[1], p[8]] for p in s.P])[C[i, 5].astype(int)]; xz = f32(C[i, :2] + r.normal(size=(m, 2)) * 3.0 + np.c_[PX[:, 2] * C[i, 2], 0 * PX[:, 2]]); y = np.zeros(m, np.float32); sh = np.zeros(m, np.float32); K.pk_drop(fp(xz), m, CF(s.top + 5), CF(-20.), fp(s.L), fp(y), fp(sh)); ok = y > -15; xz, y, sh = xz[ok], y[ok], sh[ok]; used = []
        def clump(c, rad, n, r0, r1, sunv, ao, kind, tn, up=.55):
            u = r.normal(size=(n, 3)); u[:, 1] = np.abs(u[:, 1]) * .9 - .25; u /= np.linalg.norm(u, axis=1)[:, None]; p = c + u * rad * (.72 + .28 * r.random((n, 1))); nn = u * [.7, 1, .7] + [0, up, 0]; nn /= np.linalg.norm(nn, axis=1)[:, None]; S.append(np.c_[p, r0 + (r1 - r0) * r.random(n), nn * .75, np.full(n, sunv), np.clip(ao * (.55 + .45 * (u[:, 1] * .5 + .5)) * (.85 + .3 * r.random(n)), 0, 1), np.full(n, kind), np.clip(tn + (r.random(n) - .5) * .35, 0, 1)])
        grid = {}
        for (x, z), h, sv in zip(xz, y, sh):
            k = r.random(); big = k < .5; rad = 2.6 if big else 1.2; key = (int(x // 3), int(z // 3)); 
            if any((x - a) ** 2 + (z - b) ** 2 < (.62 * (rad + c)) ** 2 for i2 in (-1, 0, 1) for j2 in (-1, 0, 1) for a, b, c in grid.get((key[0] + i2, key[1] + j2), ())): continue
            grid.setdefault(key, []).append((x, z, rad)); tn = r.random(); b = np.array([x, h, z])
            if not big: clump(b + [0, .3, 0], np.array([1.3, .9, 1.3]) * (.7 + .6 * r.random()), 12, .30, .62, sv, .8, 1, tn); continue
            t = 5.2 + 4.6 * r.random(); q = r.random(); 
            if q < .52:      # 松树：弯一点的干，几片平平的叶层往外伸
                a = r.random() * 6.28; ln = np.array([np.cos(a), 0, np.sin(a)]) * t * .16; 
                for j in range(12): f = j / 12; S.append(np.r_[b + ln * f * f + [0, t * f * .9, 0], .20, 0, .2, .3, sv * .5, .5, 3, .5][None])
                m2 = r.integers(4, 7)
                for j in range(m2): f = .42 + .58 * j / (m2 - 1); a2 = a + j * 2.4 + r.normal() * .4; w = (1.25 - .75 * f) * t * .40; clump(b + ln * f * f + [np.cos(a2) * w * .62 * (f < .95), t * f, np.sin(a2) * w * .62 * (f < .95)], np.array([w, w * .24, w]), 30, .28, .55, sv, .55 + .45 * f, 0, tn * .5, .8)
            elif q < .78:    # 尖尖的杉
                m2 = 7
                for j in range(m2): f = j / (m2 - 1); w = (1 - f * .88) * t * .24; clump(b + [0, t * (.22 + .80 * f), 0], np.array([w, w * .42 + .2, w]), 20, .25, .48, sv, .5 + .5 * f, 0, .2 + tn * .4, .5)
            else:            # 圆圆的阔叶树，有的已经黄了
                kd = 2 if r.random() < .45 else 1; w = t * .30
                for j in range(4): clump(b + [r.normal() * w * .6, t * (.42 + .16 * j), r.normal() * w * .6], np.array([w, w * .8, w]) * (1 - .12 * j), 34, .32, .62, sv, .6 + .12 * j, kd, tn, .5)
        # 石壁上零零星星的小丛
        g = s.G; ys, xs = np.where((g[..., 0] == 1) & (g[..., 3] > .30)); 
        if len(ys):
            k = r.choice(len(ys), min(len(ys), int(2 * s.hw * 9)), replace=False); ys, xs = ys[k], xs[k]
            for a, b2 in zip(ys, xs): w = .5 + .9 * r.random(); clump(np.array([-s.hw + (b2 + .5) / s.ppm, s.top - (a + .5) / s.ppm, g[a, b2, 1]]), np.array([w, w * .7, w * .6]), 9, .22, .46, .35 + .65 * min(1., g[a, b2, 5] * 1.6 + .2), .8, 1, r.random(), .5)
        S = f32(np.concatenate(S)); S = S[np.argsort(S[:, 2])]; S = np.ascontiguousarray(S); K.pk_splat(s.W, s.H, CF(-s.hw), CF(s.top), CF(s.ppm), fp(S), len(S), fp(s.L), fp(s.G)); return len(S)
    def paint(s):
        g = s.G; H, W = s.H, s.W; X, Y = np.meshgrid(-s.hw + (np.arange(W) + .5) / s.ppm, s.top - (np.arange(H) + .5) / s.ppm); k = g[..., 0]; rock = k == 1; al = np.zeros((H, W, 3), np.float32); p = np.stack([X, Y, g[..., 1]], -1)[rock]; n = g[..., 2:5][rock]; cv, tp, tn = g[..., 7][rock], g[..., 8][rock], g[..., 9][rock]
        ty = p[:, 1] + .055 * p[:, 0] + .035 * p[:, 2] + 3 * (noise(p * [.035, 0, .035] + [0, 3.3, 0], 1, 1) * .5); st = s.ST[np.clip(((ty + 40) * 8).astype(int), 0, 2199)]; ly = np.floor(ty / 5.3 + noise(p * [.02, 0, .02], 1, 1)); hsh = np.modf(np.abs(np.sin(ly * 12.9898 + 4.1) * 43758.5))[0]
        a, b, c = tint('bb9e78'), tint('8f7a64'), tint('b0805c'); m = np.clip(.5 + noise(p, .07, 3) * 1.1 + (hsh - .5) * .6 + (tn - .5) * .5, 0, 1)[:, None]; col = b + (a - b) * m; w = np.clip(noise(p + 50, .045, 2) * 2.2 - .1, 0, .7)[:, None]; col = col * (1 - w) + c * w
        col = col * (1 + np.clip(st, -.6, 1.)[:, None] * .16); sk = np.clip(noise(p * [1, .11, 1], .85, 3) * 2.4 + .05, 0, 1) * np.clip(1.1 - np.abs(n[:, 1]) * 1.2, 0, 1) * np.clip(.55 + 1.8 * noise(p + 60, .16, 2), 0, 1); col = col * (1 - .24 * sk[:, None]) ; lt = np.clip(noise(p * [1, .07, 1] + 90, .55, 3) * 2.2 - .35, 0, 1); col = col * (1 + .16 * lt[:, None])
        col = col * (1 + np.clip(cv * 1.5, -.45, .42))[:, None]; col = col * (1 + .10 * noise(p, 1.9, 2))[:, None]
        g1, g2, g3 = tint('5f7a3e'), tint('8a9548'), tint('46603a'); gm = np.clip(.5 + noise(p + 20, .13, 3) * 1.3, 0, 1)[:, None]; gr = g3 + (g1 - g3) * np.clip(gm * 2, 0, 1) + (g2 - g1) * np.clip(gm * 2 - 1, 0, 1); hang = 1.2 + 6 * np.clip(noise(p * [1, .12, 1] + 7, .5, 3) + .12, 0, 1); veg = np.clip((n[:, 1] - .42 + noise(p, .45, 2) * .35) * 3.6, 0, 1); veg = np.maximum(veg, np.clip((hang - tp) * .9, 0, 1) * np.clip(1.05 + n[:, 1], 0, 1)); ledge = np.clip((np.roll(s.ST, 0)[np.clip(((ty + 40) * 8 + 9).astype(int), 0, 2199)] - st) * .9, 0, 1) * np.clip(noise(p + 33, .11, 2) * 3 + .25, 0, 1); veg = np.maximum(veg, ledge * .9)[:, None]; col = col * (1 - veg) + gr * (1 + np.clip(cv, -.4, .3))[:, None] * veg; al[rock] = col
        for kind, cs in ((2, ('3c5a3a', '5d7a40', '7d9250')), (3, ('55713a', '7c9145', '9aa552')), (4, ('b07a34', 'cf9a3e', 'dcb45a')), (5, ('5a4a40', '5a4a40', '6a584a'))):
            m = k == kind; t = np.clip(g[..., 9][m], 0, 1)[:, None] * 2; u, v, w = map(tint, cs); al[m] = u + (v - u) * np.clip(t, 0, 1) + (w - v) * np.clip(t - 1, 0, 1)
        A = (k > 0).astype(np.float32); z = np.where(k > 0, g[..., 1], -99); blob = ((k >= 2) & (k < 6)).astype(np.float32); M = np.float32([[1, 0, -s.L[0] * 2.2 * s.ppm], [0, 1, 1.9 * s.ppm]]); sd = cv2.GaussianBlur(cv2.warpAffine(blob, M, (W, H)), (0, 0), .7 * s.ppm); con = cv2.GaussianBlur(cv2.warpAffine(blob, np.float32([[1, 0, 0], [0, 1, 1.3 * s.ppm]]), (W, H)), (0, 0), 1.0 * s.ppm); sun, ao = g[..., 5].copy(), g[..., 6].copy(); sun[rock] *= (1 - .55 * sd[rock]); ao[rock] *= (1 - .35 * con[rock]); ao = np.clip(ao, 0, 1) ** 1.15
        s.al, s.sun, s.ao, s.ny, s.A, s.z = np.clip(al, 0, 1), np.clip(sun, 0, 1), ao, np.clip(g[..., 3] * .5 + .5, 0, 1), A, z; s.em = np.zeros_like(s.A); s.lamp = (0., 0.); return s
    def tower(s, x0=-1., z0=0.):
        """第三章点亮的那座灯塔：红白条、环廊、亮着的灯室、红顶，旁边一间守塔小屋。立在山顶上"""
        X, Y = np.meshgrid(-s.hw + (np.arange(s.W) + .5) / s.ppm, s.top - (np.arange(s.H) + .5) / s.ppm); y = np.zeros(1, np.float32); K.pk_drop(fp(f32([[x0, z0]])), 1, CF(s.top), CF(-20.), fp(s.L), fp(y), fp(np.zeros(1, np.float32))); yb = float(y[0]) - .8; s.lamp = (x0, yb + 26.2); L = s.L
        def put(m, z, n, al, em=0., ao=1.):
            m = m & ((z > s.z - 2.5) | (Y > yb + 2.5)); s.al[m] = np.broadcast_to(al, s.al.shape)[m]; nl = np.clip(n @ L, 0, 1); s.sun[m] = nl[m]; s.ao[m] = np.broadcast_to(ao, m.shape)[m]; s.ny[m] = (n[..., 1] * .5 + .5)[m]; s.A[m] = 1; s.em[m] = np.broadcast_to(em, m.shape)[m]
        def rev(y0, y1, r0, r1, al, em=0., ao=1.):
            t = (Y - yb - y0) / (y1 - y0); r = r0 + (r1 - r0) * t; q = (X - x0) / np.maximum(r, 1e-3); m = (t >= 0) & (t < 1) & (np.abs(q) < 1); w = np.sqrt(np.clip(1 - q * q, 0, 1)); sl = -(r1 - r0) / (y1 - y0); n = np.stack([q, np.full_like(q, sl), w], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); put(m, z0 + w * r, n, al, em, ao)
        R_, W_, G_ = tint('b8433a'), tint('efe6d6'), tint('6a6460'); h = Y - yb
        bx = lambda x1, w, y0, y1: (np.abs(X - x1) < w) & (h >= y0) & (h < y1); fr = np.zeros((*X.shape, 3), np.float32); fr[..., 2] = 1; put(bx(x0 + 7.2, 3.3, -1.5, 3.6), np.full_like(X, z0 + 4), fr, W_ * .95, 0., .8); rt = (h - 3.4) / 2.8; n2 = fr.copy(); n2[..., 1] = .8; n2 /= np.linalg.norm(n2, axis=-1, keepdims=True); put((rt >= 0) & (rt < 1) & (np.abs(X - x0 - 7.2) < 4.1 - 1.6 * rt), np.full_like(X, z0 + 4), n2, R_); put(bx(x0 + 6.2, .55, .9, 2.4), np.full_like(X, z0 + 5), fr, tint('ffd08a'), .45); put(bx(x0 + 8.4, .6, -1.5, 1.9), np.full_like(X, z0 + 5), fr, tint('5a4030'))
        rev(-2, .9, 4.6, 4.2, G_ * 1.1)
        for k in range(5): rev(.9 + k * 4.4, .9 + (k + 1) * 4.4, 3.7 - k * .27, 3.7 - (k + 1) * .27, (W_, R_)[k % 2])
        for k in range(4): put(bx(x0 + (-.5, .5)[k % 2], .42, 3.6 + k * 5, 5.1 + k * 5), np.full_like(X, z0 + 6), fr, tint('ffd08a'), .45)
        rev(22.6, 23.5, 2.6, 3.7, G_); rev(23.5, 24.4, 3.6, 3.6, G_ * .8, 0., .8); rev(24.4, 28., 2.0, 2.0, tint('ffe2a8'), 1.); 
        for a in np.arange(-3, 4) / 3.4 * 1.45: put(bx(x0 + 2.0 * np.sin(a), .10, 24.4, 28.), np.full_like(X, z0 + 6), fr, G_ * .6)
        rev(28., 28.6, 2.9, 2.8, R_ * .8); rev(28.6, 31.8, 2.7, .25, R_); rev(31.8, 33.4, .12, .10, G_)
    def small(s, k=2):
        """缩小一半（边上就平滑了），没有山的地方把颜色铺出去"""
        q = lambda a: cv2.resize(a, (s.W // k, s.H // k), interpolation=cv2.INTER_AREA); A = q(s.A); f = lambda a: q(a * (s.A if a.ndim == 2 else s.A[..., None])) / np.maximum(A, 1e-3)[(...,) + (None,) * (a.ndim - 2)]; out = [f(s.al), f(s.sun), f(s.ao), f(s.ny), q(s.em)]; 
        for j, a in enumerate(out[:4]):
            w = (A > .02).astype(np.float32); acc = a * w[(...,) + (None,) * (a.ndim - 2)]; 
            for sg in (2, 6, 20, 60): b = cv2.GaussianBlur(acc, (0, 0), sg); bw = cv2.GaussianBlur(w, (0, 0), sg); fill = b / np.maximum(bw, 1e-4)[(...,) + (None,) * (a.ndim - 2)]; m = (w == 0) & (bw > .01); acc[m] = fill[m]; w = np.where(m, 1, w).astype(np.float32)
            out[j] = acc
        return (*out, A)
class Snow(Peak):
    """雪山：缓坡大山 → 水流冲出山脊山沟 → 陡的地方露石头，其余盖雪；再从正面一层层看过去"""
    def __init__(s, name, q=1.):
        from kit7 import L as K7
        (dx, dz), s.hw, s.top, ppm, seed, _ = CARDS[name]; s.ppm = ppm * q; s.name = name; d = np.array([dx, 0, dz]) / np.hypot(dx, dz); R = np.array([-d[2], 0, d[0]]); s.L = f32([SUN @ R, SUN[1], -SUN @ d]); s.y0 = -36.; st = .25; x = np.arange(-s.hw, s.hw, st); z = np.arange(-60, 150, st); X, Z = np.meshgrid(x, z); P = f32(np.stack([X.ravel(), 0 * X.ravel() + seed, Z.ravel()], 1)); wx, wz = noise(P, .014, 4) * 20, noise(P + 90, .014, 4) * 20; h = np.zeros(X.size) - 34.
        for px, pz, hh, ww in ((-8, -8, 122, 112), (-70, 6, 62, 74), (62, 2, 78, 84), (-36, 26, 44, 52), (28, 30, 36, 50), (100, 8, 40, 60), (-108, 14, 34, 50)):
            ax, az = X.ravel() + wx - px, Z.ravel() + wz - pz; e = np.hypot(ax, az) / ww; a = np.arctan2(ax, az); rg = np.abs(np.sin(a * 2.5 + px + e * 1.3 + noise(P + px, .02, 2) * .9)); h = np.maximum(h, (hh + 30) * np.clip(1 - e, 0, 1) ** 1.18 * (1 - .34 * (1 - rg) * np.clip(e * 2.6, 0, 1)) - 30)
        h = h + noise(P + 7, .035, 5) * 8 * np.clip((h + 20) / 40, 0, 1); w = np.clip((s.hw - 4 - np.abs(X.ravel())) / 34, 0, 1); h = h * (w * w * (3 - 2 * w)) - 34 * (1 - w * w * (3 - 2 * w)); H, W = X.shape; g = np.ascontiguousarray(f32(h.reshape(H, W)) / st); K7.erode(fp(g), W, H, 170000, 1, CF(.10), CF(4.), CF(.22), CF(.25), CF(.014), 60, 6); hm = cv2.GaussianBlur(np.ascontiguousarray(g * st), (0, 0), .8); G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r)
        gx, gz = cv2.Sobel(hm, cv2.CV_32F, 1, 0, ksize=3) / 8 / st, cv2.Sobel(hm, cv2.CV_32F, 0, 1, ksize=3) / 8 / st; n = np.stack([-gx, np.ones_like(gx), -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); sh = np.ones_like(hm); t = 1.5
        while t < 120: f2 = cv2.warpAffine(hm, np.float32([[1, 0, s.L[0] * t / st], [0, 1, s.L[2] * t / st]]), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=-40.); sh = np.minimum(sh, np.clip((hm + s.L[1] * t - f2) * 7 / t + .4, 0, 1)); t *= 1.09
        cav = (hm - G(hm, 5)) * .14 + (hm - G(hm, 18)) * .05 + (hm - G(hm, 50)) * .014; ao = np.clip(.70 + cav, .18, 1); fine = noise(f32(np.stack([X.ravel(), hm.ravel() * .6, Z.ravel()], 1)), .13, 5).reshape(H, W); sn = np.clip((G(n[..., 1], 1.2) * .6 + G(n[..., 1], 5) * .4 - .50) * 3.0 + np.clip(hm - 20, -60, 80) / 200 + np.clip(G(-cav, 2), -.3, .4) * .6 + fine * .55 + .10, 0, 1)
        s.W, s.H = int(2 * s.hw * s.ppm), int((s.top - s.y0) * s.ppm); ix = np.clip(((np.arange(s.W) + .5) / s.ppm / st).astype(int), 0, W - 1); top = np.full(s.W, s.H); zi = np.full((s.H, s.W), -1)
        for k in range(H - 1, -1, -1):
            r = np.clip(((s.top - hm[k, ix]) * s.ppm).astype(int), 0, s.H); 
            for c in np.where(r < top)[0]: zi[r[c]:top[c], c] = k
            top = np.minimum(top, r)
        m = zi >= 0; jx = np.broadcast_to(ix, zi.shape); pick = lambda a: np.where(m[(...,) + (None,) * (a.ndim - 2)], a[np.maximum(zi, 0), jx], 0).astype(np.float32); q2 = sn[..., None]; al = (tint('5f667a') * (.85 + .5 * np.clip(fine[..., None] + .3, 0, 1))) * (1 - q2) + tint('f5f7fc') * q2; s.al = np.clip(pick(al), 0, 1); s.sun = pick(np.clip(n @ s.L, 0, 1) * sh); s.ao = pick(ao); s.ny = pick(n[..., 1] * .5 + .5); s.A = m.astype(np.float32); s.em = np.zeros_like(s.A); s.lamp = (0., -2.); s.z = pick(np.broadcast_to(z[:, None], (H, W)).copy())
def one7(n, q):
    """算好一组"""
    if CARDS[n][5] is None: return Snow(n, q)
    p = Peak(n, q); p.trees(); p.paint(); n == 'i' and p.tower(); return p
def preview(al, sun, ao, ny, em, A, sky=((.16, .30, .62), (.62, .70, .82)), sunc=(.42, .55, .95), up=(.10, .16, .36), dn=(.40, .36, .44), haze=(.40, .50, .72), hz=.42, sk=1.):
    lin = lambda c: np.asarray(c, np.float32) ** 2.2; a = lin(al); c = a * ((lin(dn) + (lin(up) * 1.6 - lin(dn)) * ny[..., None]) * 1.5 * ao[..., None] + lin(sunc) * 1.7 * sk * sun[..., None]); y = np.linspace(0, 1, al.shape[0])[:, None, None]; bg = lin(sky[0]) * (1 - y) + lin(sky[1]) * y; h = np.clip(hz + .5 * np.clip((y - .55) * 1.6, 0, 1), 0, 1); c = c * (1 - h) + lin(haze) * h; c = c + em[..., None] * lin((1.2, .9, .5)); c = c * A[..., None] + bg * (1 - A[..., None]); return (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
if __name__ == '__main__' and sys.argv[1:2] == ['test']:
    import time; ims = []
    for n in sys.argv[2:]: t = time.time(); p = one7(n, 1.); o = p.small(1); print(n, p.W, p.H, round(time.time() - t, 1)); im = preview(*o); im2 = preview(*o, sky=((.30, .55, .85), (1., .85, .66)), sunc=(1., .78, .46), up=(.60, .72, .95), dn=(.8, .72, .62), haze=(.86, .80, .74), hz=.30, sk=1.6); ims.append(np.concatenate([im, im2], 1))
    H = max(i.shape[0] for i in ims); cv2.imwrite('/tmp/x.jpg', np.concatenate([np.pad(i, ((H - i.shape[0], 0), (0, 0), (0, 0))) for i in ims], 1)[..., ::-1])
if __name__ == '__main__' and len(sys.argv) == 1:
    R = {}; ims = {}; LP = {}
    for n in CARDS: p = one7(n, 2.); ims[n] = p.small(2); LP[n] = p.lamp; print(n, ims[n][5].shape, flush=True)
    W = 2048; g = 6; best = None; rr = np.random.default_rng(1); S = {n: ims[n][5].shape for n in ims}   # 试几百种摆法，挑最省地方的
    for _ in range(2500):
        sky = np.zeros(W, int); Q0 = {}
        for n in rr.permutation(list(S)):
            ih, iw = S[n]; c = [(sky[x:x + iw + g].max(), x) for x in range(0, W - iw - g, 8)]; y, x = min(c); Q0[n] = (int(x), int(y), iw, ih); sky[x:x + iw + g] = y + ih + g
        if best is None or sky.max() < best: best = sky.max(); R = Q0
    y, h = int(best), 0
    H = int(np.ceil((y + h) / 64) * 64); C3 = np.zeros((H, W, 3), np.float32); Q = np.zeros((5, H, W), np.float32)
    for n, (x, y, iw, ih) in R.items(): al, sun, ao, ny, em, a = ims[n]; C3[y:y + ih, x:x + iw] = al; [Q[k].__setitem__((slice(y, y + ih), slice(x, x + iw)), v) for k, v in enumerate((sun, ao, ny, a, em))]
    hf = lambda a: cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA); cv2.imwrite(OUT + '/peak.png', (np.clip(np.concatenate([hf(C3)[..., ::-1], np.repeat(hf(Q[4])[..., None], 3, 2)], 1), 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(OUT + '/peak_l.png', (np.clip(np.concatenate(Q[:4], 1), 0, 1) * 255 + .5).astype(np.uint8)); T = f32([[R[n][0] / W, R[n][1] / H, (R[n][0] + R[n][2]) / W, (R[n][1] + R[n][3]) / H, CARDS[n][1], -36., CARDS[n][2], *LP[n]] for n in CARDS]); np.save(OUT + '/peak.npy', T); print('atlas', W, H)
