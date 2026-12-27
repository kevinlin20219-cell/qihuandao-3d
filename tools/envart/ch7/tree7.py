"""大树：树干雕成一整块（十股粗枝拧在一起，往下变成根，往上分成枝），树冠一层一层，留出空看得见枝干。原点在树脚。"""
from kit7 import *
import pickle, sys
R = np.random.default_rng(7)
def spline(pts, n):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return CubicSpline(t, p)(np.linspace(0, t[-1], n)), np.linspace(0, 1, n)
FREE = [np.arctan2(x, z) for x, z in ((-20, 18), (-20, -18), (20, 18), (20, -18))]      # 四座桥的方向
def ang(a, b): return np.abs(np.arctan2(np.sin(a - b), np.cos(a - b)))
def sway(y):
    """树干不是笔直的：慢慢扭两道弯"""
    k = np.clip(y / 3, 0, 1); return .42 * np.sin(y * .42) * k, .34 * np.sin(y * .36 + 1.4) * k
def strands():
    """每一股：根 → 树干 → 大枝。返回 (点, 半径)"""
    L = []; n = 11
    for i in range(n):
        a = i / n * 6.283 + .15 + R.normal() * .07; tw = .85 + R.normal() * .12; big = .72 + .52 * R.random(); front = ang(a, 0) < .75; near = min(ang(a, f) for f in FREE) < .3; ln = 4.7 if front else 5.6 if near else 7.0 + R.random() * 1.2
        arch = i in (2, 5, 9); at = lambda r, y, w: (np.sin(a + w) * r + sway(y)[0], y, np.cos(a + w) * r + sway(y)[1]); wob = R.normal() * .22
        rs = 2.95 + (ln - 2.95) * .30; pts = [at(ln, -.16, wob * 1.8), at(2.95 + (ln - 2.95) * .66, -.01, wob * .7), at(rs, .13 if not arch else .30, wob * 1.1), at(2.62, .62 if not arch else 1.12, .02), at(1.86, 1.75 if not arch else 2.1, .16 * tw), at(1.36, 3.7, .55 * tw), at(1.13, 6, 1.1 * tw), at(1.22, 8.3, 1.65 * tw)]; rad = [.05, .15, .26, .42, .50, .47, .43, .42]
        ro = 8.6 + 3.4 * R.random(); y1 = [13.6, 17.8, 21.6][i % 3] + R.normal() * .6; ro *= [1.18, .82, .42][i % 3]; b = a + 1.65 * tw + .3 + R.normal() * .1; q = lambda r, y, w=0: (np.sin(b + w) * r, y, np.cos(b + w) * r)
        pts += [q(1.6, 10.3, -.15), q(ro * .40, 10.3 + (y1 - 10.3) * .60, .13), q(ro * .72, 10.3 + (y1 - 10.3) * .74, -.10), q(ro, y1, .16)]; rad += [.44, .40, .29, .12]
        p, t = spline(pts, 64); r = np.interp(np.linspace(0, 1, 64), np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(pts), axis=0), axis=1))] / np.linalg.norm(np.diff(np.array(pts), axis=0), axis=1).sum(), rad) * big; L.append((p, r, b, ro, y1))
    return L
def bark_uv(v, t, S, paths, k=.24):
    """树皮顺着每一股往上长：每个三角形归离它最近的那一股"""
    P = np.concatenate([p for p, *_ in paths]); W = np.concatenate([np.full(len(p), i) for i, (p, *_) in enumerate(paths)]); rr = np.concatenate([q[1] for q in paths]); ln = np.concatenate([np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[0], axis=0), axis=1))] for q in paths]); T = np.concatenate([unit(np.gradient(q[0], axis=0)) for q in paths])
    from scipy.spatial import cKDTree
    c = v[t].mean(1); tr = cKDTree(P); d, ix = tr.query(c, k=10); s = d - rr[ix]; own = W[ix[np.arange(len(c)), s.argmin(1)]]; key = t.astype(np.int64) + own[:, None].astype(np.int64) * len(v); u, inv = np.unique(key, return_inverse=True); vi = u % len(v); wi = u // len(v); V = v[vi]; uv = np.zeros((len(u), 2), np.float32); inv = inv.reshape(-1, 3); A = np.zeros(len(u)); C = np.zeros(len(u))
    for w in range(len(paths)):
        m = wi == w; 
        if not m.any(): continue
        p = paths[w][0]; tt = cKDTree(p); d, j = tt.query(V[m]); tan = unit(np.gradient(p, axis=0))[j]; ref = unit(np.cross(tan, [0.31, .05, .95])); bi = np.cross(tan, ref); q = V[m] - p[j]; A[m] = np.arctan2((q * bi).sum(1), (q * ref).sum(1)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))][j] + (q * tan).sum(1); C[m] = np.maximum(1, np.round(paths[w][1].mean() * 6.283 * k * 1.1)); uv[m, 1] = -l * k
    # 接缝：同一个三角形里角度差太多，就把小的那边加一圈
    a3 = A[inv]; mx = a3.max(1); bad = (mx - a3.min(1)) > 3.1416; ex = (a3 < 0) & bad[:, None]; k2 = inv + ex * len(u); u2, inv2 = np.unique(k2, return_inverse=True); b = u2 % len(u); up = u2 // len(u); uv2 = uv[b].copy(); uv2[:, 0] = (A[b] + up * 6.28319) / 6.28319 * C[b]
    return V[b], inv2.reshape(-1, 3), uv2, wi[b]
def trunk():
    L = strands(); S = Sculpt(.03, 1.1, 3); 
    S.cap((0, -.4, 0), (*[sway(3.4)[0], 3.4], sway(3.4)[1]), 1.95, .92, .16); S.cap((sway(3.4)[0], 3.4, sway(3.4)[1]), (sway(6.6)[0], 6.6, sway(6.6)[1]), .90, .82, .10); S.cap((sway(6.6)[0], 6.6, sway(6.6)[1]), (sway(10.2)[0], 10.2, sway(10.2)[1]), .84, .84, .10)
    paths = [(p, r) for p, r, *_ in L]; nm = len(paths)
    for i, (p, r) in enumerate(paths): 
        for j in range(len(p) - 1): S.cap(p[j], p[j + 1], r[j], r[j + 1], .045 if j > 6 else .10, 0, i)
    # 根上再分叉：每条根左右各岔出一两条细根，弯弯地爬一段再钻进土里
    q9 = np.random.default_rng(71)
    for i in range(nm):
        p, rr = paths[i]
        for e, (u, sg) in enumerate(((.62, 1), (.40, -1), (.20, 1))):
            if e == 2 and q9.random() < .4: continue
            hd = np.hypot(p[:, 0], p[:, 2]); far = hd[0]; j = int(np.argmin(np.abs(hd[:22] - (2.7 + (far - 2.7) * (1 - u))))); o = p[j]; b = np.arctan2(o[0], o[2]) + sg * (.62 + .25 * q9.random()); l = (1.5 - .35 * e) * (.8 + .5 * q9.random()); d = np.array([np.sin(b), 0, np.cos(b)]); n = np.array([d[2], 0, -d[0]]); w = q9.random() * 6; m = 11; t = np.linspace(0, 1, m); y = o[1] * (1 - t) ** 2 + .055 * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) - .16 * t ** 3; pp = np.stack([o + d * l * k + n * .16 * np.sin(k * 5 + w) * k for k in t]); pp[:, 1] = y; r2 = np.linspace(rr[j] * .66, .028, m); paths.append((pp, r2)); [S.cap(pp[k], pp[k + 1], r2[k], r2[k + 1], .10, 0, len(paths) - 1) for k in range(m - 1)]
    # 树干上一条条拧着的筋：每一股外面再贴三条细的
    for i in range(nm):
        p, rr = paths[i]; tan = unit(np.gradient(p, axis=0)); out = unit(p * [1, 0, 1]); si = unit(np.cross(tan, out)); up = np.cross(si, tan)
        for e in range(3):
            j = np.arange(5 + e * 2, 40 - e * 4); a = (e - 1) * .95 + q9.normal() * .15 + np.linspace(0, .7 * (1 if e % 2 else -1), len(j)); r1 = rr[j]; c = p[j] + (up[j] * np.cos(a)[:, None] + si[j] * np.sin(a)[:, None]) * (r1 * .93)[:, None]; r2 = r1 * (.20 + .07 * q9.random()) * np.sin(np.pi * np.linspace(.06, .95, len(j))) ** .5 + .02; [S.cap(c[k], c[k + 1], r2[k], r2[k + 1], .06, 0, i) for k in range(len(j) - 1)]
    # 小枝：从大枝上分出去，每一根都通到一团叶子里
    tips = []
    for i, (p, r, b, ro, y1) in enumerate(L):
        for e in range(3):
            j = [40, 48, 55][e]; o = p[j]; a = b + (.75 if e % 2 else -.75) * (1 - .15 * e) + R.normal() * .1; ln = 3.4 - .5 * e; q = o + np.array([np.sin(a) * ln, 1.5 + R.random() * .8, np.cos(a) * ln]); m = (o + q) / 2 + [0, -.25, 0]; pp, _ = spline([o, m, q], 12); rr = np.linspace(r[j] * .72, .06, 12); paths.append((pp, rr)); [S.cap(pp[k], pp[k + 1], rr[k], rr[k + 1], .1, 0, len(paths) - 1) for k in range(11)]; tips.append(q)
        tips.append(p[-1])
    # 一个亮着暖光的树洞（洞口一圈厚边）、一个小洞、几个树瘤
    def hole(a, y, w, h, dep):
        sx, sz = sway(y); d = np.array([np.sin(a), 0, np.cos(a)]); sd = np.array([d[2], 0, -d[0]]); o = np.array([sx, y, sz]); lo, hi = 0., 4.
        for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if S.d(f32([o + d * m]))[0][0] < 0 else (lo, m)
        c = o + d * lo; ring = [c + sd * np.cos(b) * w * 1.12 + np.array([0, np.sin(b) * h * 1.12, 0]) + d * .02 for b in np.linspace(0, 6.283, 13)]; return c, d, ring
    H1 = hole(-.42, 4.75, .40, .62, .8); H2 = hole(1.05, 2.9, .22, .32, .4); BL = [(H1[0], 1.25), (H2[0], .75)]
    for (c, d, ring), w in ((H1, .13), (H2, .08)): [S.cap(ring[k], ring[k + 1], w * (1 + .25 * np.sin(k * 2.1)), w * (1 + .25 * np.sin(k * 2.1 + 2.1)), .12) for k in range(12)]
    for a, y, z in ((.55, 6.6, .42), (2.4, 4.2, .5), (-1.7, 7.4, .38), (3.6, 2.6, .42)): c, d, _ = hole(a, y, .1, .1, .1); S.ell(c - d * .08, (z, z * 1.15, z), .22); BL.append((c, z * 1.9))
    for (c, d, ring), e in ((H1, (.40, .62, 1.15)), (H2, (.21, .31, .55))): S.ell(c, e, .10, quat([0, 1, 0], float(np.arctan2(d[0], d[2]))), op=1)
    v, t = S.mesh(.078, 66000); V, T, uv, w = bark_uv(v, t, S, paths, .33); n, _ = S.grad(V); cx = S.convex(V, n, .2); m = Mesh(V, T, n, uv, 'bark', 'moss', col=(1, 1, 1)); hi = np.clip(V[:, 1] / 9, 0, 1); cx2 = S.convex(V, n, .5); k = 1 + np.clip(cx * .9, -.42, .34) + np.clip(cx2 * .8, -.36, .26) + noise(V, .5, 3) * .10; m.c = (f32([.96, .98, .94]) * (1 - hi[:, None]) + f32([1.12, 1.1, 1.0]) * hi[:, None]) * k[:, None]; up = n[:, 1]; m.w = f32(np.clip((up * .8 + noise(V, .9, 3) * .7 - .35 - cx * .8) * 1.6, 0, 1) * np.clip(1.25 - V[:, 1] / 16, .25, 1) * .9); from scipy.spatial import cKDTree; PA = np.concatenate([p for p, _ in paths]); RA = np.concatenate([q for _, q in paths]); dd, jx = cKDTree(PA).query(V, k=6); gap = (dd - RA[jx]).min(1); cr = np.clip((gap - .10) * 5, 0, 1) * (V[:, 1] < 6); nb = np.min([np.linalg.norm(V - c, axis=1) / z for c, z in BL], 0); cr = cr * np.clip((nb - .8) * 4, 0, 1); m.w = f32(m.w * np.clip((nb - .5) * 2.5, .15, 1)); m.w = f32(np.maximum(m.w, cr * np.clip(.75 + noise(V, 1.6, 2), .4, .95))); m.c = f32(m.c * (1 - .55 * cr[:, None])); dp = np.linalg.norm((V - H1[0]) / [.5, .75, .5], axis=1); inn = ((V - H1[0]) @ H1[1]) < -.10; m.c = f32(m.c * np.where((dp < 1.9) & inn & (np.linalg.norm(np.cross(V - H1[0], H1[1]), axis=1) < .62), .42, 1.)[:, None]); m.hole = H1[0] - H1[1] * .62, H1[1]; return m, L, np.array(tips), S, paths
def aim(c, n, D):
    """方片的上边朝 D（和 n 垂直）时要转多少"""
    n = unit(n); ref = np.where(np.abs(n[:, 1:2]) > .95, [[1, 0, 0]], [[0, 1, 0]]); x = unit(np.cross(ref, n)); y = np.cross(n, x); return np.arctan2(-(D * x).sum(1), (D * y).sum(1))
DK, MD, LT = f32([.24, .46, .62]), f32([.74, .92, .82]), f32([1.80, 1.66, .80])       # 三档：暗处偏冷、中间、受光处偏黄
def tone3(k): k = np.clip(k, 0, 1)[:, None]; return np.where(k < .5, DK + (MD - DK) * k * 2, MD + (LT - MD) * (k * 2 - 1))
def crown(L, tips):
    """树冠：每根枝头一大朵叶子云（中间一块、周围几团），云和云之间留空看得见枝干。明暗按「在云的哪个位置」定：顶上亮、底下和夹缝里暗，不让每张叶片各亮各的"""
    r = np.random.default_rng(17); pads = []
    for i, (p, rr, b, ro, y1) in enumerate(L): k = [1.12, .96, .92][i % 3]; pads.append((p[-1] + [0, .5, 0], np.array([3.5, 1.55, 3.5]) * k * (.86 + .34 * r.random()), i % 3))
    for q in tips[[i for i in range(len(tips)) if i % 4 in (0, 2)]]: pads.append((q + [0, .25, 0], np.array([1.9, .95, 1.9]) * (.75 + .5 * r.random()), 1))
    pads += [(np.array([.6, 23.6, -.2]), np.array([3.1, 1.9, 3.1]), 2), (np.array([-2.6, 22.0, 1.7]), np.array([2.4, 1.4, 2.4]), 2), (np.array([2.9, 21.6, -2.1]), np.array([2.4, 1.3, 2.4]), 2)]
    sub = []
    for c, s, lv in pads:
        sub.append((c, s * [.70, .78, .70], .55)); m = int(5 + s[0] * 1.0)
        for k in range(m): a = k / m * 6.283 + r.normal() * .22; f = .60 + .20 * r.random(); h = r.normal() * .16 - .02; sub.append((c + s * [np.sin(a) * f, h, np.cos(a) * f], s * [.40, .60, .40] * (.75 + .6 * r.random()) + [.12, .10, .12], 1.))
        for k in range(3): a = r.random() * 6.283; sub.append((c + s * [np.sin(a) * .32, .55, np.cos(a) * .32], s * [.36, .52, .36] * (.8 + .5 * r.random()) + [.1, .1, .1], .9))
    for i, (p, rr, b, ro, y1) in enumerate(L):
        for j in (47, 55): a = r.random() * 6.283; sub.append((p[j] + [np.sin(a) * .5, .3 + .3 * r.random(), np.cos(a) * .5], np.array([.95, .6, .95]) * (.7 + .5 * r.random()), 1.))
    BC = np.array([c for c, *_ in sub]); BS = np.array([s for _, s, _ in sub])
    inside = lambda q: (np.sqrt((((q[:, None] - BC[None]) / BS[None]) ** 2).sum(2)) < .92).sum(1)
    A = [[], [], [], []]; B = [[], [], [], [], []]; ctr = np.array([0, 15, 0])
    for si, (c, s, dn) in enumerate(sub):
        area = s[0] * s[2] ** .5 * dn; n = int(13.5 * area) + 3; u = unit(r.normal(size=(n, 3)) + [0, .18, 0]); u[:, 1] = np.where(u[:, 1] < -.35, u[:, 1] * .4, u[:, 1]); u = unit(u); q = c + u * s * (.84 + .14 * r.random((n, 1))); keep = inside(q + u * .12) <= 1; q, u = q[keep], u[keep]; nn = unit(unit(u / s) + r.normal(size=q.shape) * .20); A[0].append(q); A[1].append(nn); A[2].append((1.15 + .85 * r.random(len(q)) ** 1.5) * np.clip(.65 + .3 * s[0], .8, 1.12)); A[3].append(np.full(len(q), si))
        m = int(13 * area) + 4; u = unit(r.normal(size=(m, 3)) * [1, .62, 1] + [0, .10, 0]); q = c + u * s * .80; keep = inside(c + u * s * 1.12) <= (np.arange(m) % 4 == 0); q, u = q[keep], u[keep]; D = unit(unit(u / s ** .6) + r.normal(size=q.shape) * .22 + [0, -.10, 0]); nn = unit(np.cross(D, unit(r.normal(size=q.shape)))); nn = unit(nn + unit(q - ctr) * .55 + [0, .35, 0]); nn = unit(nn - D * (nn * D).sum(1)[:, None]); B[0].append(q); B[1].append(nn); B[2].append(1.0 + .75 * r.random(len(q))); B[3].append(np.full(len(q), si)); B[4].append(D)
    out = []
    for g, (X, cell, pv) in enumerate(((A, 22, .5), (B, 23, .04))):
        q, nn, z, si = map(np.concatenate, X[:4]); rel = (q - BC[si]) / BS[si]; up = unit(unit(rel / BS[si]) * 1.15 + unit(q - ctr) * .30 + [0, .22, 0]); occ = sum(np.minimum(inside(q + f32([0, h, 0]) + unit(rel) * .25), 2) * w for h, w in ((.7, .5), (1.6, .32), (3.0, .22))); top = np.clip(rel[:, 1] * .55 + .50, 0, 1); hue = noise(q, .16, 2); k = .02 + .84 * top ** 1.25 * np.exp(-occ * .62) + .18 * np.clip((q[:, 1] - 11) / 13, 0, 1) + hue * .07 + r.normal(size=len(q)) * .035; roll = r.random(len(q)) * 6.283 if g == 0 else aim(q, nn, np.concatenate(X[4])); col = tone3(k) * (1 + hue[:, None] * f32([.12, .02, -.10])); out.append(cards(q, nn, z, cell, roll, up, col, pivot=pv)); print('叶片', cell, len(q))
    m = join(out); m.flag[:] = 8; return m, pads
def vines(pads, paths):
    """垂藤：几串挤在一起、长短不一，挂在叶云的边沿下面；树干上爬着几条常春藤，树杈和根旁边长着蕨"""
    r = np.random.default_rng(27); P = []; N = []; Z = []; C = []; O = []
    for c, s, lv in pads:
        if lv == 2 or c[1] > 18.5: continue
        for _ in range(2 if s[0] > 2.4 else 1):
            a = r.random() * 6.283; q = c + np.array([np.sin(a) * s[0] * .72, -s[1] * .32, np.cos(a) * s[2] * .72]); big = 1.5 + 1.9 * r.random()
            for k in range(3): b = a + 1.57 + (k - 1) * .9 + r.normal() * .2; P.append(q + [np.sin(a + 1.57) * (k - 1) * .55 + r.normal() * .1, r.random() * .2, np.cos(a + 1.57) * (k - 1) * .55]); N.append([np.sin(b + 1.57), 0, np.cos(b + 1.57)]); Z.append(big * (1. if k == 1 else .55 + .3 * r.random())); C.append(tone3(np.array([.34 + .16 * r.random()]))[0])
    P, N, Z = np.array(P), np.array(N), np.array(Z); m = cards(P, N, Z, 11, 0, unit(N * .8 + [0, .35, 0]), np.array(C), pivot=1., asp=.62); O.append(m)
    q = []; nn = []; z = []; dd = []
    for i, j0, j1 in ((1, 9, 30), (4, 12, 34), (7, 8, 24)):
        p, rr = paths[i]
        for j in range(j0, j1): 
            for e in range(2): o = unit(p[j] * [1, 0, 1] - np.r_[sway(p[j][1])[0], 0, sway(p[j][1])[1]]); t = unit(p[min(j + 1, 63)] - p[j - 1]); sd = np.cross(t, o); q.append(p[j] + o * (rr[j] + .07) + sd * (r.normal() * .16 + (e - .5) * .2)); nn.append(unit(o + sd * r.normal() * .3)); z.append(.50 + .32 * r.random()); dd.append(t)
    q, nn, dd = np.array(q), np.array(nn), np.array(dd); dd = unit(dd - nn * (dd * nn).sum(1)[:, None]); O.append(cards(q, nn, z, 14, aim(q, nn, dd), nn, tone3(.30 + .26 * r.random(len(q))), asp=.8))
    q = []; nn = []; z = []; dd = []
    for i in range(11):
        p, rr = paths[i]
        for j in ([15 + int(3 * r.random())] if i % 2 else []) + ([37] if i % 3 != 1 else []):
            o = unit(p[j] * [1, 0, 1]); b0 = p[j] + o * rr[j] * .8
            for k in range(4): a = np.arctan2(o[0], o[2]) + (k - 1.5) * .7; D = unit(np.array([np.sin(a), 1.0 + .5 * r.random(), np.cos(a)])); n = unit(np.cross(np.cross(D, [0, 1, 0]), D)); q.append(b0); nn.append(n); dd.append(D); z.append(.75 + .4 * r.random())
    q, nn, dd = np.array(q), np.array(nn), np.array(dd); O.append(cards(q, nn, z, 7, aim(q, nn, dd), unit(nn * .4 + [0, .8, 0]), tone3(.28 + .26 * r.random(len(q))), pivot=0.)); O[0].flag[:] = 8; return join(O)
def fruits(L, pads, hole):
    """灯果：从树枝上垂下来，高高低低，藤是弯的；叶云底下星星点点的小花苞；树洞里一盏；树干上几层小蘑菇"""
    r = np.random.default_rng(37); O = []; La = []; got = []; cand = []
    for i, (p, rr, b, ro, y1) in enumerate(L): cand += [(p[j] - [0, rr[j] * .8, 0]) for j in ((46, 51, 56, 60) if i % 3 == 0 else (45, 50) if i % 3 == 1 else ())]
    for c, s, lv in pads:
        if lv != 2 and c[1] < 17: a = r.random() * 6.283; cand.append(c + np.array([np.sin(a) * s[0] * .45, -s[1] * .5, np.cos(a) * s[2] * .45]))
    r.shuffle(cand)
    for o in cand:
        if len(got) >= 17 or np.hypot(o[0], o[2]) < 2.7 or o[1] > 15.5: continue
        y = float(np.clip(o[1] - (1.5 + 3.4 * r.random() ** 1.3), 5.4, 12)); e = np.array([o[0] + r.normal() * .12, y, o[2] + r.normal() * .12])
        if any(np.linalg.norm((e - g) * [1, .6, 1]) < 2.15 for g in got): continue
        got.append(e); w = r.random() * 6.283; n = 11; t = np.linspace(0, 1, n)[:, None]; P = o + (e - o) * t + np.array([np.sin(w), 0, np.cos(w)]) * np.sin(t * 6.283) * .10 * (1 - t); O.append(tube(P, np.linspace(.030, .014, n), 'moss', 5, col=(.62, .66, .46))); s = .85 + .55 * r.random()
        f = lathe([(.001, .0), (.10, -.05), (.19, -.18), (.20, -.30), (.13, -.42), (.001, -.47)], 'paint', 12, col=(1.8, 1.3, .7), flag=2).move(k=s); cp = lathe([(.018, .10), (.030, .05), (.10, .015), (.175, -.06), (.215, -.15), (.205, -.24)], 'moss', 20, col=(.8, .95, .6), both=True); aa = np.arctan2(cp.p[:, 0], cp.p[:, 2]); hh = np.clip((-.02 - cp.p[:, 1]) / .2, 0, 1) * (.5 - .5 * np.cos(aa * 5)); cp.p[:, 1] += f32(hh * .17); cp.p[:, [0, 2]] *= f32(1 - hh * .10)[:, None]; cp.move(k=s); O += [f.move(e), cp.move(e)]; La.append((e[0], y - .25 * s, e[2], 4.2 * s, .2, 0))
    print('灯', len(got)); c, d = hole; O.append(lathe([(.001, -.17), (.10, -.13), (.15, 0), (.10, .13), (.001, .17)], 'paint', 10, col=(1.7, 1.15, .5), flag=2).move(c - [0, .12, 0])); La.append((*(c + d * .30), .55, .12, 0))
    for c, s, lv in pads:      # 小花苞
        if lv == 2: continue
        for _ in range(7 if s[0] > 2.4 else 4): a = r.random() * 6.283; f = .35 + .6 * r.random() ** .5; O.append(lathe([(.001, -.062), (.042, -.02), (.030, .03), (.001, .06)], 'paint', 5, col=(1.5, 1.15, .75), flag=2).move(c + np.array([np.sin(a) * s[0] * f, -s[1] * (.42 + .25 * r.random()) * (1.15 - f * .5), np.cos(a) * s[2] * f]), k=.8 + .7 * r.random()))
    return join(O), La
def make():
    t, L, tips, S, paths = trunk(); hole = t.hole; c, pads = crown(L, tips); v = vines(pads, paths); print('树干', len(t.t), '树冠', len(c.t), '藤蕨', len(v.t), '叶云', len(pads), flush=True); f, La = fruits(L, pads, hole); print('灯果', len(f.t)); return dict(trunk=t, crown=join([c, v]), pads=pads, tips=tips, fruit=f, lamps=La)
if __name__ == '__main__': d = make(); pickle.dump(d, open(OUT + '/tree.pkl', 'wb'))
