"""大树：树干雕成一整块（十股粗枝拧在一起，往下变成根，往上分成枝），树冠一层一层，留出空看得见枝干。原点在树脚。"""
from kit7 import *
import pickle, sys
R = np.random.default_rng(7)
def spline(pts, n):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return CubicSpline(t, p)(np.linspace(0, t[-1], n)), np.linspace(0, 1, n)
FREE = [np.arctan2(x, z) for x, z in ((-20, 18), (-20, -18), (20, 18), (20, -18))]      # 四座桥的方向
def ang(a, b): return np.abs(np.arctan2(np.sin(a - b), np.cos(a - b)))
def strands():
    """每一股：根 → 树干 → 大枝。返回 (点, 半径)"""
    L = []; n = 11
    for i in range(n):
        a = i / n * 6.283 + .15 + R.normal() * .07; tw = .85 + R.normal() * .12; big = .8 + .35 * R.random(); front = ang(a, 0) < .75; near = min(ang(a, f) for f in FREE) < .3; ln = 4.7 if front else 5.6 if near else 7.0 + R.random() * 1.2
        at = lambda r, y, w: (np.sin(a + w) * r, y, np.cos(a + w) * r); wob = R.normal() * .22
        rs = 2.95 + (ln - 2.95) * .30; pts = [at(ln, -.16, wob * 1.8), at(2.95 + (ln - 2.95) * .66, -.01, wob * .7), at(rs, .13, wob * 1.1), at(2.62, .62, .02), at(2.05, 1.7, .16 * tw), at(1.5, 3.6, .55 * tw), at(1.22, 6, 1.1 * tw), at(1.2, 8.3, 1.65 * tw)]; rad = [.05, .15, .27, .47, .52, .45, .42, .41]
        ro = 8.6 + 3.4 * R.random(); y1 = [13.6, 17.8, 21.6][i % 3] + R.normal() * .6; ro *= [1.18, .82, .42][i % 3]; b = a + 1.65 * tw + .3 + R.normal() * .1; q = lambda r, y, w=0: (np.sin(b + w) * r, y, np.cos(b + w) * r)
        pts += [q(1.5, 10.3, -.15), q(ro * .42, 10.3 + (y1 - 10.3) * .52, 0), q(ro * .74, 10.3 + (y1 - 10.3) * .82, .08), q(ro, y1, .16)]; rad += [.44, .40, .29, .12]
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
    S.cap((0, -.4, 0), (0, 3.4, 0), 2.25, 1.05, .16); S.cap((0, 3.4, 0), (0, 10.2, 0), 1.0, .85, .12)
    paths = [(p, r) for p, r, *_ in L]; nm = len(paths)
    for i, (p, r) in enumerate(paths): 
        for j in range(len(p) - 1): S.cap(p[j], p[j + 1], r[j], r[j + 1], .07 if j > 6 else .14, 0, i)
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
    # 两个树洞、几道疤，让树干有得看
    S.ell((-1.05, 4.3, 1.55), (.34, .55, .5), .14, op=1); S.ell((1.35, 2.1, 1.5), (.22, .3, .4), .12, op=1)
    v, t = S.mesh(.088, 65000); V, T, uv, w = bark_uv(v, t, S, paths, .33); n, _ = S.grad(V); cx = S.convex(V, n, .2); m = Mesh(V, T, n, uv, 'bark', 'moss', col=(1, 1, 1)); hi = np.clip(V[:, 1] / 9, 0, 1); k = 1 + np.clip(cx * 1.1, -.5, .4) + noise(V, .5, 3) * .12; m.c = (f32([.96, .98, .94]) * (1 - hi[:, None]) + f32([1.12, 1.1, 1.0]) * hi[:, None]) * k[:, None]; up = n[:, 1]; m.w = f32(np.clip((up * .8 + noise(V, .9, 3) * .7 - .35 - cx * .8) * 1.6, 0, 1) * np.clip(1.25 - V[:, 1] / 16, .25, 1) * .9); from scipy.spatial import cKDTree; PA = np.concatenate([p for p, _ in paths]); RA = np.concatenate([q for _, q in paths]); dd, jx = cKDTree(PA).query(V, k=6); gap = (dd - RA[jx]).min(1); cr = np.clip((gap - .10) * 5, 0, 1) * (V[:, 1] < 6); m.w = f32(np.maximum(m.w, cr * np.clip(.75 + noise(V, 1.6, 2), .4, .95))); m.c = f32(m.c * (1 - .55 * cr[:, None])); return m, L, np.array(tips), S
def crown(L, tips):
    """树冠：每根枝头一团扁扁的叶子云，下层宽、上层小；叶片朝外，下面少、上面多"""
    r = np.random.default_rng(17); pads = []
    for i, (p, rr, b, ro, y1) in enumerate(L): k = [1.06, .98, .9][i % 3]; pads.append((p[-1] + [0, .4, 0], np.array([3.6, 1.35, 3.6]) * k * (.92 + .2 * r.random()), i % 3))
    for q in tips[np.arange(len(tips)) % 4 != 3]: 
        pads.append((q + [0, .2, 0], np.array([2.1, .85, 2.1]) * (.85 + .35 * r.random()), 1))
    for i, (p, rr, b, ro, y1) in enumerate(L):
        if i % 3 == 2: j = 47; o = p[j]; pads.append((o + np.array([np.sin(b), 0, np.cos(b)]) * .9 + [0, .1, 0], np.array([2.0, .85, 2.0]) * (.9 + .25 * r.random()), 1))
    pads += [(np.array([.4, 23.4, -.2]), np.array([3.2, 1.8, 3.2]), 2), (np.array([-2.2, 22.2, 1.6]), np.array([2.6, 1.4, 2.6]), 2), (np.array([2.4, 22.6, -1.9]), np.array([2.6, 1.4, 2.6]), 2)]
    C = []; N = []; Z = []; K = []; cell = []; ctr = np.array([0, 15.5, 0])
    sub = []; T_ = []
    for i, (p, rr, b, ro, y1) in enumerate(L):
        for j in range(41, 61, 3): a = r.random() * 6.283; sub.append((p[j] + [np.sin(a) * .5, .15 + .35 * r.random(), np.cos(a) * .5], np.array([.95, .55, .95]) * (.75 + .5 * r.random()), 1.15))
    for c, s, lv in pads:   # 大团 = 中间一块 + 周围几小团
        sub.append((c, s * [.74, .72, .74], .62)); m = int(5 + s[0] * 1.1)
        for k in range(m): a = k / m * 6.283 + r.normal() * .25; f = .62 + .16 * r.random(); h = r.normal() * .22 + .10; sub.append((c + s * [np.sin(a) * f, h, np.cos(a) * f], s * [.40, .62, .40] * (.8 + .45 * r.random()) + [.12, .10, .12], 1.))
    for c, s, dn in sub:
        n = int(16.5 * s[0] * s[2] ** .5 * dn) + 3; u = unit(r.normal(size=(n, 3))); u[:, 1] = np.where(u[:, 1] < -.15, -u[:, 1] * (r.random(n) < .6) + u[:, 1] * .55 * (1 - (r.random(n) < .6)), u[:, 1]); u = unit(u); q = c + u * s * (.8 + .25 * r.random((n, 1))); C.append(q); nn = unit(unit(u / s) * 1.0 + r.normal(size=(n, 3)) * .34); N.append(nn); Z.append(1.05 + 1.15 * r.random(n) ** 1.6); T_.append((.80 + .42 * r.random()) * (.62 + .50 * np.clip(u[:, 1] * .75 + .55, 0, 1))); up = unit(u / s * 1.1 + unit(q - ctr) * .35 + [0, .25, 0]); K.append(up); cell.append(22 + (r.random(n) < .5).astype(int))
    C, N, Z, K, cell = map(np.concatenate, (C, N, Z, K, cell)); hue = noise(C, .22, 2); br = (.92 + .14 * r.random(len(C)) + .05 * hue) * np.concatenate(T_) * 1.12; col = np.stack([.92 + .16 * hue, np.ones(len(C)), .95 - .14 * hue], 1) * br[:, None] * f32([.80, .92, 1.0]); m = cards(C, N, Z, cell, r.random(len(C)) * 6.283, K, col); m.flag[:] = 8; return m, pads
def vines(pads):
    """垂下来的几串藤，挂在低处的叶子云底下"""
    r = np.random.default_rng(27); C = []; 
    for c, s, lv in pads:
        if lv == 2 or c[1] > 18.5: continue
        for _ in range(3): a = r.random() * 6.283; q = c + np.array([np.sin(a) * s[0] * .7, -s[1] * .6, np.cos(a) * s[2] * .7]); C.append((q, a, 1.6 + 1.5 * r.random()))
    P = np.array([q for q, *_ in C]); a = np.array([x for _, x, _ in C]); n = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); m = cards(P - [0, .1, 0], n, [z for *_, z in C], 11, 0, np.stack([np.sin(a), 0 * a + .4, np.cos(a)], 1), (.8, .95, .9), pivot=0, asp=.8); m.p[:, 1] = m.p[:, 1]; 
    for k in range(0, len(m.p), 4): y = m.p[k:k + 4, 1]; top = y.max(); m.p[k:k + 4, 1] = P[k // 4][1] * 2 - y if False else y - (top - P[k // 4][1])
    m.flag[:] = 8; return m
def fruits(L, pads):
    """挂在树冠下面的灯果：一根细藤吊一颗暖暖的小灯，照亮树干和叶子里面"""
    r = np.random.default_rng(37); O = []; La = []
    for i in range(17):
        a = i * 2.4 + .3; d = 2.9 + 6.2 * np.sqrt((i + .5) / 17); hi = 12.6 - .10 * d + 1.6 * r.random(); y = 5.0 + 4.6 * r.random() + (1.6 if i % 4 == 0 else 0); # 绳子要挂在叶团里：头顶没有叶团就往里挪，绳顶伸到叶团中间
        for _ in range(40):
            x, z = np.sin(a) * d, np.cos(a) * d; o = [c0[1] for c0, r0, *_ in pads if ((x - c0[0]) / r0[0]) ** 2 + ((z - c0[2]) / r0[2]) ** 2 < .42 and c0[1] - r0[1] > y + .6]
            if o: break
            d -= .15
        hi = float(min(o)) if o else hi; p = np.array([[np.sin(a) * d, hi, np.cos(a) * d], [np.sin(a) * d + .06, (hi + y) / 2, np.cos(a) * d], [np.sin(a) * d, y, np.cos(a) * d]]); O.append(tube(spline(p, 8)[0], .017, 'moss', 5, col=(.62, .66, .46))); s = .8 + .5 * r.random(); f = lathe([(.001, .0), (.10, -.05), (.19, -.18), (.20, -.30), (.13, -.42), (.001, -.47)], 'paint', 12, col=(1.8, 1.3, .7), flag=2).move(k=s); cp = lathe([(.018, .10), (.030, .05), (.10, .015), (.175, -.06), (.215, -.15), (.205, -.24)], 'moss', 20, col=(.8, .95, .6), both=True); aa = np.arctan2(cp.p[:, 0], cp.p[:, 2]); hh = np.hypot(cp.p[:, 0], cp.p[:, 2]); cut = np.clip((-.02 - cp.p[:, 1]) / .2, 0, 1) * (.5 - .5 * np.cos(aa * 5)); cp.p[:, 1] += f32(cut * .17); cp.p[:, [0, 2]] *= f32(1 - cut * .10)[:, None]; cp.move(k=s); O += [f.move(p[-1]), cp.move(p[-1])]; La.append((p[-1][0], y - .25 * s, p[-1][2], 4.2 * s, .2, 0))
    return join(O), La
def make():
    t, L, tips, S = trunk(); c, pads = crown(L, tips); v = vines(pads); print('树干', len(t.t), '树冠', len(c.t), '叶云', len(pads), flush=True); f, La = fruits(L, pads); return dict(trunk=t, crown=join([c, v]), pads=pads, tips=tips, fruit=f, lamps=La)
if __name__ == '__main__': d = make(); pickle.dump(d, open(OUT + '/tree.pkl', 'wb'))
