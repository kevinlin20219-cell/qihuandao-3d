"""岛、桥、草、灯花、云海、远山：第七章天上和地面都要用的大件。"""
from kit7 import *
from scipy.spatial import cKDTree
from tree7 import spline
TREE = np.array([0, -30.]); DECK_R, TRUNK_R, ISLE_R, BRIDGE_W = 11, 3.2, 7.5, 2.2
ISLE = dict(glass=(-20, -12), wheel=(-20, -48), cherry=(20, -12), gear=(20, -48)); ISLES = list(ISLE); GRP = dict(plat=0, glass=1, wheel=2, cherry=3, gear=4)
DIR = {k: unit(np.array(ISLE[k], float) - TREE).astype(float) for k in ISLES}; P0 = {k: TREE + DIR[k] * DECK_R for k in ISLES}; Q0 = {k: np.array(ISLE[k]) - DIR[k] * ISLE_R for k in ISLES}
def dseg(p, a, b): a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab + 1e-9), 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1)
def body(R, seed, depth, tris, base=(1, 1, 1), snow=False, cell=None):
    """岛的下半截：一圈大石块挤在一起，往下收成尖，有主裂、有崩掉的角"""
    r = np.random.default_rng(seed); S = Sculpt(.05, .55, 3); S.hull((0, -depth * .30, 0), (R * .86, depth * .42, R * .86), rockplanes(r, 7, 12, .8), bev=.25, k=.2)
    n = int(R * 1.5) + 2
    for i in range(n): a = (i + r.random() * .5) / n * 6.283; h = .8 + 1.5 * r.random(); w = R * (.25 + .08 * r.random()); S.hull((np.sin(a) * R * .80, -h * .72, np.cos(a) * R * .80), (w, h, w), rockplanes(r), bev=.12, k=.10, q=euler(r.normal() * .1, r.random() * 6, r.normal() * .1))
    for i in range(int(n * .75)): a = r.random() * 6.283; y = -depth * (.28 + .22 * r.random()); w = R * (.22 + .1 * r.random()); S.hull((np.sin(a) * R * .56, y, np.cos(a) * R * .56), (w, w * 1.15, w), rockplanes(r), bev=.14, k=.12)
    for i in range(6): a = r.random() * 6.283; k = r.random(); w = R * (.26 - .12 * k); S.hull((np.sin(a) * R * .24 * (1 - k * .5), -depth * (.55 + .36 * k), np.cos(a) * R * .24 * (1 - k * .5)), (w, w * 1.7, w), rockplanes(r, 5, 6), bev=.14, k=.14)
    for i in range(5): a = r.random() * 3.14; S.box((np.sin(a + 1.57) * R * .3 * r.normal(), -depth * .3, np.cos(a + 1.57) * R * .3 * r.normal()), (R * 1.3, depth, .05 + .04 * r.random()), .002, .22, euler(r.normal() * .16, a, r.normal() * .16), op=1)
    S.box((0, 5 - .32, 0), (R * 2, 5, R * 2), .001, .05, op=1); v, t = S.mesh(cell or R / 52, tris); m = paint_rock(S, v, t, base, .85 if not snow else 1., .28, seed, top='snow' if snow else 'moss', scale=2.4); y = v[:, 1]
    if not snow: dw = np.clip((y + .85 + noise(v, .6, 3) * .75) * 1.5, 0, 1); e = dw > m.w; m.B[e] = TI['dirt']; mw = m.w * (y > -4); m.w = f32(np.maximum(mw, dw)); m.c = m.c * (1 - .15 * dw[:, None]); seamB(m)
    return m
def top(R, seed, paths, layer='turf', under='dirt', tint=(1, 1, 1), step=.17, clear=(), hole=0., droop=.30, bare=.0, edge=.0):
    """岛面：草皮（或雪、花瓣地），踩出来的小路露出土；边上往下卷"""
    n = int(R / step); a_n = int(6.283 * R / step); m = disc(1, 0, n, a_n, layer, hole=hole / R); p = m.p; rr = np.hypot(p[:, 0], p[:, 2]); a = np.arctan2(p[:, 0], p[:, 2]); wob = 1 + .02 * np.sin(a * 5 + seed) + .016 * np.sin(a * 11 + seed * 2) + .01 * np.sin(a * 23); rad = rr * (R + .2 + edge) * (1 + (wob - 1) * np.clip((rr - .7) / .3, 0, 1)); x, z = np.sin(a) * rad, np.cos(a) * rad; q = np.stack([x, z], 1); d = np.min([dseg(q, A, B) - w for A, B, w in paths], 0) if len(paths) else np.full(len(q), 9.); P3 = np.stack([x, 0 * x + seed, z], 1); nz = noise(P3, .8, 3); nf = noise(P3, 2.6, 2); path = np.clip(.5 - (d + nz * .28 + nf * .1) * 1.7, 0, 1); lip = np.clip((rr - .93) / .07, 0, 1)
    y = nz * .022 * (1 - lip) + .012 + .012 - path * .006 - lip ** 2 * droop; m.p = f32(np.stack([x, y, z], 1)); m.n = normals(m.p, m.t); m.n[m.n[:, 1] < 0] *= -1; m.flag[:] = 1; m.B[:] = TI[under]; patch = np.clip((noise(P3, .33, 3) + nf * .2 - .42 + bare) * 2.2, 0, 1) * .7; m.w = f32(np.clip(np.maximum(path, patch), 0, 1)); m.rg = (n + 1, a_n + 1); W = m.w.reshape(n + 1, a_n + 1); i0 = int(n * .90); W[i0:] = W[i0]; m.w = f32(W.reshape(-1)); hue = noise(P3 + 30, .25, 3); m.c = f32(tint) * (1 + hue[:, None] * f32([.16, .05, -.10])) * (1 + nz[:, None] * .07); m.q = q; m.d = d; m.path = path; return m
def gtint(x, z, seed, tint): P3 = np.stack([x, 0 * x + seed, z], 1); hue = noise(P3 + 30, .25, 3); return f32(tint) * (1 + hue[:, None] * f32([.16, .05, -.10]))
def scatter(r, R, n, ok, gap=0.): 
    a = r.random(n) * 6.283; q = np.stack([np.sin(a), np.cos(a)], 1) * (R * np.sqrt(r.random(n)))[:, None]; q = q[ok(q)]
    if gap: keep = []; tr = []; 
    if gap:
        for p in q:
            if not tr or np.min(np.hypot(*(np.array(tr) - p).T)) > gap: tr.append(p); keep.append(p)
        q = np.array(keep).reshape(-1, 2)
    return q
def patchy(q, seed, f=.42, th=.02, soft=.25):
    """草成片长：一片密、一片空，不要等距撒开"""
    if not len(q): return q
    r = np.random.default_rng(seed + 5); v = np.clip((noise(np.stack([q[:, 0], 0 * q[:, 0] + seed, q[:, 1]], 1), f, 3) - th) / soft + .06, 0, 1); k = r.random(len(q)) < v; return np.c_[q[k], .50 + .62 * v[k]]    # 第三列：片中间高、边上矮
def tufts(r, q, h=(.2, .36), cell=8, tint=(1, 1, 1), seed=0, y=-.015, asp=1., planes=2, lean=.1):
    """一丛一丛的草：两片交叉，颜色跟着地面走"""
    if not len(q): return None
    n = len(q); s = h[0] + (h[1] - h[0]) * r.random(n); s = s * (q[:, 2] if q.shape[1] > 2 else 1); a = r.random(n) * 3.14; c = np.stack([q[:, 0], np.full(n, y), q[:, 1]], 1); L = []; col = gtint(q[:, 0], q[:, 1], seed, tint) * (.9 + .2 * r.random(n))[:, None] * f32([[1, 1, 1], [1.28, 1.14, .92], [.80, .92, 1.02]])[np.clip((noise(np.stack([q[:, 0], 0 * q[:, 0] + seed + 40, q[:, 1]], 1), .5, 2) * 2.2 + r.normal(size=n) * .5 + 1.2).astype(int), 0, 2)]
    for k in range(planes): b = a + k * 3.1416 / planes; L.append(cards(c, np.stack([np.sin(b), 0 * b, np.cos(b)], 1), s, cell, 0, np.stack([np.sin(b) * .25, 0 * b + 1, np.cos(b) * .25], 1), col, pivot=0, asp=asp))
    m = join(L); m.flag[:] = 4; m.p0 = m.p.copy(); m.p[:, 1] = np.maximum(m.p[:, 1], 0) * .35 + .07; m.n[:] = [0, 1, 0]; return m
def skirt(r, R, tint=(1, 1, 1), gaps=(), n=130, paths=()):
    """岛边垂下来的草、藤和露出来的根：盖住草皮和土崖的接缝；路口（paths）不长草"""
    Le, So = [], []; a = r.random(n) * 6.283; k = np.array([all(abs(np.arctan2(np.sin(x - g), np.cos(x - g))) * R > .8 for g in gaps) for x in a]); a = a[k]; off = lambda b, w=.28: np.min([dseg(np.stack([np.sin(b), np.cos(b)], 1) * (R - .35), A, B) - v for A, B, v in paths], 0) > w if len(paths) else np.ones(len(b), bool); a = a[off(a)]; m = len(a); o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); d = R - .10 + .16 * r.random(m); y = .02 - .05 * r.random(m); hang = unit(o * .75 + np.array([0, -.9, 0]) + r.normal(size=(m, 3)) * .12); nn = unit(o + [0, .45, 0])
    nn = unit(o * .55 + [0, .85, 0] + r.normal(size=(m, 3)) * .10); g1 = cards(o * d[:, None] + np.stack([0 * a, y, 0 * a], 1), nn, .46 + .36 * r.random(m), 8, 3.1416 + r.normal(size=m) * .35, unit(o * .4 + [0, 1, 0]), f32(tint) * (.95 + .3 * r.random((m, 1))), pivot=0); Le.append(g1)
    kk = noise(np.stack([np.sin(a) * R, 0 * a + 7, np.cos(a) * R], 1), .45, 2) > -.12; g1.t = g1.t.reshape(-1, 2, 3)[kk].reshape(-1, 3)    # 有疏有密，不要一圈排满
    a5 = r.random(int(20 * R)) * 6.283; R5 = R - .02 - .34 * r.random(len(a5)) ** 1.4; q5 = np.stack([np.sin(a5) * R5, np.cos(a5) * R5], 1); ok5 = off(a5, .35); a5, R5, q5 = a5[ok5], R5[ok5], q5[ok5]; k5 = np.array([all(abs(np.arctan2(np.sin(x - g), np.cos(x - g))) * R > .9 for g in gaps) for x in a5]); Le.append(tufts(r, q5[k5], (.12, .27), 8, f32(tint) * 1.05, 77))
    a2 = r.random(34) * 6.283; o2 = np.stack([np.sin(a2), 0 * a2, np.cos(a2)], 1); L = 1.25 + .8 * r.random(34); Le.append(cards(o2 * (R + .20) + np.stack([0 * a2, -.12 - L / 2, 0 * a2], 1), unit(o2 + [0, .1, 0]), L, r.choice([11, 13], 34), r.normal(size=34) * .15, unit(o2 * .6 + [0, .8, 0]), f32(tint) * 1.1, asp=.55))
    for i in range(20):
        b = r.random() * 6.283; o3 = np.array([np.sin(b), 0, np.cos(b)]); t = np.array([np.cos(b), 0, -np.sin(b)]) * r.normal() * .35; l = .5 + 1.0 * r.random(); w = .035 + .05 * r.random(); So.append(tube(spline([o3 * (R - .3) + [0, -.28, 0], o3 * (R + .22) + [0, -.34 - .1 * l, 0] + t * .4, o3 * (R + .16) + [0, -.34 - l * .6, 0] + t, o3 * (R + .02) + [0, -.34 - l, 0] + t * 1.5], 9)[0], np.linspace(w, w * .2, 9), 'bark', 6, (1, .7), (1.15, 1.0, .85)))
    return So, Le
def stone(r, s, sides=9, rings=4):
    """路边圆圆的小石头：压扁的球，随便鼓一鼓"""
    t = np.linspace(-.35, np.pi / 2, rings + 1); m = lathe([(max(np.cos(b), .001), np.sin(b)) for b in t], 'paint', sides, flag=1, col=f32([.60, .59, .56]) * (.82 + .36 * r.random())); a = np.arctan2(m.p[:, 0], m.p[:, 2]); ph = r.random(3) * 6.28; k = 1 + .14 * np.sin(a * 2 + ph[0]) + .09 * np.sin(a * 3 + ph[1] + m.p[:, 1] * 3); m.p = f32(m.p * np.stack([k * s * 1.25, np.full(len(k), s * .72), k * s * .95], 1)); m.n = normals(m.p, m.t); u = np.round(m.p / (s * .02)).astype(int); _, iv = np.unique(u, axis=0, return_inverse=True); iv = iv.ravel(); q = np.zeros((iv.max() + 1, 3)); np.add.at(q, iv, m.n); m.n = f32(unit(q[iv])); 
    if (m.n * unit(m.p + [0, s * .2, 0])).sum(1).mean() < 0: m.n = -m.n; m.t = m.t[:, ::-1]
    return m
def pebbles(r, q):
    """一小堆石子：一大几小"""
    So = []
    for x, z in q:
        w = r.random() * 6.28
        for sz, d in ((.13, 0), (.075, .21), (.05, .28), (.036, .17)): t = w + r.random() * 6.28; So.append(stone(r, sz * (.7 + .7 * r.random()), 9 if d == 0 else 6, 4 if d == 0 else 2).move((x + np.sin(t) * d, -sz * .18, z + np.cos(t) * d), quat([0, 1, 0], t)))
    return So
def edgeq(r, paths, R, n):
    """路边线上的点"""
    q = scatter(r, R - .3, 5000, lambda q: np.abs(np.min([dseg(q, A, B) - w for A, B, w in paths], 0) - .12) < .10); r.shuffle(q); out = []
    for p in q:
        if len(out) >= n: break
        if not out or np.min(np.hypot(*(np.array(out) - p).T)) > .8: out.append(p)
    return np.array(out).reshape(-1, 2)
def sit(m):
    """草算完光以后放回原来的高低；草根暗一点"""
    if m is None: return m
    m.p = m.p0; hi = np.clip((m.p[:, 1] - m.p[:, 1].min()) / .12, 0, 1); m.lit = m.lit * np.where(hi[:, None] < .5, f32([[.72, .8, .72, 1]]), f32([[1.12, 1, 1.1, 1]])); return m
def bush(r, c, s, cell=6, tint=(1, 1, 1), n=None, dense=1.):
    """灌木：几个球叠起来，叶片朝外"""
    c = np.asarray(c, float); L = []; k = 2 + int(r.integers(3))
    for i in range(k): o = c + np.array([r.normal() * s * .45, s * (.30 + .22 * r.random()), r.normal() * s * .45]) * (i > 0) + [0, s * .34 * (i == 0), 0]; R0 = s * (.62 if i == 0 else .36 + .2 * r.random()); m = n or int(26 * dense * (R0 / .4) ** .6); u = unit(r.normal(size=(m, 3))); u[:, 1] = np.abs(u[:, 1]) * .95 - .12; u = unit(u); q = o + u * R0 * np.array([1, .82, 1]) * (.82 + .24 * r.random((m, 1))); L.append(cards(q, unit(u + r.normal(size=(m, 3)) * .4), R0 * (1.05 + .4 * r.random(m)), cell, r.random(m) * 6.28, unit(u + [0, .5, 0]), f32(tint) * (.85 + .3 * r.random((m, 1)))))
    return join(L)
def bell(r, x, z, y0=0., h=.95, grp=0, yaw=0., s=1.):
    """灯花：弯弯的茎，垂着一朵会发光的铃铛花"""
    d = np.array([np.sin(yaw), 0, np.cos(yaw)]); o = np.array([x, y0 - .04, z]); P = np.array([o, o + [0, h * .5, 0] - d * .03, o + [0, h * .92, 0] + d * .04, o + [0, h * 1.06, 0] + d * .17, o + [0, h * .97, 0] + d * .30, o + [0, h * .86, 0] + d * .33]) * 1.; from tree7 import spline; p, t = spline(P, 14); stem = tube(p, np.linspace(.028, .014, 14) * s, 'moss', 6, col=(.8, .9, .75)); tip = p[-1]; a = lathe([(.02, .0), (.055, -.015), (.085, -.06), (.095, -.12), (.135, -.19)], 'paint', 10, col=(1.75, 1.35, .8), flag=2, both=True); a.move(k=s).move(tip); b = lathe([(.001, -.17), (.035, -.155), (.045, -.12), (.03, -.08), (.001, -.07)], 'paint', 8, col=(1.9, 1.7, 1.2), flag=2).move(k=s).move(tip); lf = []
    for k in (-1, 1): w = yaw + k * 1.3; q = o + [0, .05, 0]; lf.append(tube([q, q + np.array([np.sin(w) * .1, .16, np.cos(w) * .1]), q + np.array([np.sin(w) * .26, .2, np.cos(w) * .26])], [.02, .05, .004], 'moss', 6, flat=.22, col=(.9, 1, .8)))
    m = join([stem, a, b, *lf]); g = np.zeros((len(m.p), 4), np.float32); return m, (tip[0], tip[1] - .13 * s, tip[2], 1.25 * s, .07, grp)
def setgrp(m, g): m.grp = g; return m
def bridge(k, seed):
    """树根桥：左右各一股粗根托着，木板压在上面，扶手也是细根拧的。局部坐标：z 从 -L/2（平台那头）到 L/2"""
    r = np.random.default_rng(seed); Ln = float(np.linalg.norm(Q0[k] - P0[k])); W = BRIDGE_W; from tree7 import spline; L = []; B = []; n = 17; stp = (Ln + .9) / n
    for i in range(n): L.append(rbox(W + .1 + r.normal() * .07, .10, stp - .05 - .03 * r.random(), .025, 'wood', f32([1.0, .95, .85]) * (.82 + .3 * r.random()), i + seed * 50, .012, .55, seg=2).move((r.normal() * .02, -.045 + r.normal() * .006, -Ln / 2 - .45 + (i + .5) * stp), euler(r.normal() * .012, r.normal() * .02, r.normal() * .012)))
    S = Sculpt(.014, 2.2, 2); paths = []
    for s in (-1, 1):
        for j, (y, rad, amp) in enumerate([(-.17, .17, .05), (-.06, .11, .10), (.66, .065, .05), (.72, .05, .06)]):
            z = np.linspace(-Ln / 2 - .9, Ln / 2 + .9, 26); ph = r.random() * 6; tw = 1.1 + j * .35; end = np.clip((np.abs(z) - Ln / 2 - .1) / .8, 0, 1); x = s * (W / 2 + .10 + np.cos(z * tw + ph) * amp * .8 + end * .12); yy = y + np.sin(z * tw + ph) * amp - end ** 1.5 * (y + .30 if j > 1 else .16); p = np.stack([x, yy, z], 1); rr = rad * (1 + .18 * np.sin(z * 2.3 + ph)) * (1 + end * .3); paths.append((p, rr)); [S.cap(p[q], p[q + 1], rr[q], rr[q + 1], .03, 0, len(paths) - 1) for q in range(25)]
        for i in range(5): z = -Ln / 2 + .4 + i * (Ln - .8) / 4; p = np.array([[s * (W / 2 + .06), -.18, z], [s * (W / 2 + .13), .25, z + .03], [s * (W / 2 + .10), .74, z]]); paths.append((spline(p, 8)[0], np.linspace(.07, .05, 8))); q = paths[-1]; [S.cap(q[0][e], q[0][e + 1], q[1][e], q[1][e + 1], .05, 0, len(paths) - 1) for e in range(7)]
    v, t = S.mesh(.035, 11000); from tree7 import bark_uv; V, T, uv, w = bark_uv(v, t, S, paths, .8); nn, _ = S.grad(V, .006); cx = S.convex(V, nn, .05); m = Mesh(V, T, nn, uv, 'bark', 'moss', col=(1.15, 1.02, .88)); m.c *= (1 + np.clip(cx * .8, -.4, .35) + noise(V, 1.5, 2) * .12)[:, None]; m.w = f32(np.clip((nn[:, 1] + noise(V, 2., 3) * .8 - .55) * 1.5, 0, 1) * .8); L.append(m); lamps = []; gid = 5 + ISLES.index(k)
    for i in range(10): z = -Ln / 2 + .4 + (i // 2) * (Ln - .8) / 4; s = 1 if i % 2 else -1; b, l = bell(r, s * (W / 2 + .12), z, .62, .42, gid, -s * 1.57 + r.normal() * .3, .85); b.gid = gid; B.append(b); lamps.append(l)
    c = r.random((60, 2)); q = np.stack([(np.where(c[:, 0] < .5, -1, 1) * (W / 2 + .02 + .06 * r.random(60))), (c[:, 1] - .5) * Ln], 1); g = tufts(r, q, (.12, .26), 6, (.85, .95, .85), seed, -.03); yaw = float(np.arctan2(DIR[k][0], DIR[k][1])); ctr = (P0[k] + Q0[k]) / 2; return dict(solid=join(L + B), leaf=g, lamps=lamps, yaw=yaw, c=ctr, L=Ln)
def place(m, c, yaw): 
    q = quat([0, 1, 0], yaw); return m.move((c[0], 0, c[1]), q)
def lamps_at(l, c, yaw): 
    q = quat([0, 1, 0], yaw); return [(*(rotq(q, np.array(x[:3])[None])[0] + [c[0], 0, c[1]]), *x[3:]) for x in l]

# ---------- 云海、远山 ----------
def domes(x, z, cell, seed, h):
    """一堆圆鼓鼓的包，取最高的"""
    gx, gz = np.floor(x / cell), np.floor(z / cell); best = np.zeros_like(x)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            cx, cz = gx + i, gz + j; f = lambda a, b: np.modf(np.abs(np.sin(cx * a + cz * b + seed) * 43758.5453))[0]; px = (cx + .5 + .8 * (f(127.1, 311.7) - .5)) * cell; pz = (cz + .5 + .8 * (f(269.5, 183.3) - .5)) * cell; R = cell * (.5 + .38 * f(419.2, 371.9)); d2 = ((x - px) ** 2 + (z - pz) ** 2) / R ** 2; e = np.sqrt(np.clip(1 - d2, 0, 1)) * h * (.45 + .55 * f(91.7, 57.3)); best = np.log(np.exp(best * 3 / h) + np.exp(e * 3 / h)) * h / 3 if True else np.maximum(best, e)
    return best
def clouds(c, r0=1, r1=430, nr=80, na=196, y=-24., seed=1, amp=1., keep=None):
    u = np.linspace(0, 1, nr); R = r0 + (r1 - r0) * u ** 1.9; a = np.linspace(0, 6.283185, na + 1); X = c[0] + np.sin(a)[None] * R[:, None]; Z = c[1] + np.cos(a)[None] * R[:, None]; x, z = X.ravel(), Z.ravel(); far = np.clip((np.hypot(x - c[0], z - c[1]) - 60) / 150, 0, 1); H = domes(x, z, 46, seed, 19) * (.8 + .5 * far) + domes(x, z, 21, seed + 5, 12) + domes(x, z, 9.5, seed + 9, 5.2) * (1 - far * .7); H = H * amp; H = H - H.mean(); p = np.stack([x, y + H, z], 1); m = Mesh(p, grid(nr, na + 1), None, None, 'snow'); m.n[m.n[:, 1] < 0] *= -1; return m
def cumulus(r, c, s, n=26):
    S = Sculpt(s * .035, 5 / s, 3)
    for i in range(n): u = r.random() ** .7; a = r.random() * 6.283; R = s * (1 - u) * .95; S.ell((np.sin(a) * R * 1.25, s * u * 1.05, np.cos(a) * R * .8), np.array([1, .92, 1]) * s * (.36 - .16 * u) * (.8 + .5 * r.random()), s * .05)
    v, t = S.mesh(s / 15, 1500); n2, _ = S.grad(v, s * .01); m = Mesh(v, t, n2, None, 'snow'); return m.move(c)
def mountains(y, zoff=0., seed=3):
    """雪山：几座缓坡大山 → 水流冲出山脊山沟 → 陡的地方露石头，其余盖雪。细节进贴图，网格只要大形"""
    import cv2
    x0, x1, z0, z1 = -250, 250, -255, -92; W, H = 2048, 768; w, h2 = 1024, 384; X, Z = np.meshgrid(np.linspace(x0, x1, w), np.linspace(z0, z1, h2)); x, z = X.ravel(), Z.ravel(); P3 = f32(np.stack([x, 0 * x + seed, z], 1))
    pk = [(-134, -180, 48, 104), (-80, -192, 66, 112), (-22, -206, 84, 124), (36, -200, 60, 100), (88, -188, 74, 116), (140, -176, 46, 100), (-188, -160, 38, 90), (190, -156, 40, 90), (-232, -180, 48, 90), (234, -186, 50, 90), (-54, -146, 20, 60), (58, -142, 16, 56), (4, -152, 14, 54)]
    wx = noise(P3, .012, 4) * 22; wz = noise(P3 + 90, .012, 4) * 22; h = np.zeros_like(x) - 30
    for px, pz, hh, ww in pk:
        dx, dz = x + wx - px, z + wz - pz; d = np.hypot(dx, dz) / ww; a = np.arctan2(dx, dz); rg = np.abs(np.sin(a * 2 + px + d * 1.2 + noise(P3 + px, .02, 2) * .8)); f = (hh + 26) * np.clip(1 - d, 0, 1) ** 1.05 * (1 - .36 * (1 - rg) * np.clip(d * 2.6, 0, 1)) - 26; h = np.maximum(h, f)
    m = np.clip((h + 20) / 40, 0, 1); h = h + noise(P3 + 7, .035, 5) * 9 * m; g = f32(h.reshape(h2, w)); s = (x1 - x0) / (w - 1); g = np.ascontiguousarray(g / s)
    E = lambda q, W, H, n, sd, *a: L.erode(fp(q), W, H, n, sd, *[CF(v) for v in a[:5]], a[5], a[6])
    E(g, w, h2, 150000, 1, .10, 4., .22, .25, .014, 60, 6)
    hm = np.ascontiguousarray(cv2.resize(g * s, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)); X, Z = np.meshgrid(np.linspace(x0, x1, W), np.linspace(z0, z1, H)); Q = f32(np.stack([X.ravel(), hm.ravel(), Z.ravel()], 1)); m = np.clip((hm + 20) / 40, 0, 1)
    hm += noise(Q + 60, .12, 4).reshape(H, W) * 1.4 * m; s2 = (x1 - x0) / (W - 1); q = np.ascontiguousarray(hm / s2); E(q, W, H, 240000, 2, .10, 3., .16, .25, .02, 40, 5); hm = np.ascontiguousarray(q * s2); lo = cv2.GaussianBlur(hm, (0, 0), 3.2); k = np.clip((lo - hm) * 1.2 + .75, 0, 1); hm = hm * (1 - k) + lo * k
    sx, sz = (x1 - x0) / (W - 1), (z1 - z0) / (H - 1); gx = cv2.Sobel(hm, cv2.CV_32F, 1, 0, ksize=3) / 8 / sx; gz = cv2.Sobel(hm, cv2.CV_32F, 0, 1, ksize=3) / 8 / sz; n = np.stack([-gx, np.ones_like(gx), -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r); b = G(hm, 10); bx = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3) / 8 / sx; bz = cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) / 8 / sz; nb = 1 / np.sqrt(1 + bx * bx + bz * bz)
    cav = (hm - G(hm, 4)) * .22 + (hm - G(hm, 14)) * .07 + (hm - G(hm, 40)) * .022; ao = np.clip(.66 + cav, 0, 1); X, Z = np.meshgrid(np.linspace(x0, x1, W), np.linspace(z0, z1, H)); fine = noise(f32(np.stack([X.ravel(), hm.ravel() * .6, Z.ravel()], 1)), .11, 5).reshape(H, W)
    b2 = G(hm, 22); bx2 = cv2.Sobel(b2, cv2.CV_32F, 1, 0, ksize=3) / 8 / sx; bz2 = cv2.Sobel(b2, cv2.CV_32F, 0, 1, ksize=3) / 8 / sz; nb2 = 1 / np.sqrt(1 + bx2 * bx2 + bz2 * bz2)
    sn = np.clip((nb2 * .35 + nb * .45 + G(n[..., 1], 1.5) * .20 - .55) * 2.0 + np.clip(hm - 10, -40, 80) / 260 + np.clip(G(-cav, 2), -.35, .5) * .55 + fine * .34 + .385, 0, 1)
    cv2.imwrite(OUT + '/mtn.png', np.stack([sn, n[..., 2] * .5 + .5, n[..., 0] * .5 + .5], -1) * 255 + .5); cv2.imwrite(OUT + '/mtn_a.png', ao * 255 + .5)
    nu, nv = 166, 64; iu, iv = np.meshgrid(np.linspace(0, W - 1, nu), np.linspace(0, H - 1, nv), indexing='ij'); hs = cv2.remap(cv2.GaussianBlur(hm, (0, 0), 1.6), iu.astype(np.float32), iv.astype(np.float32), cv2.INTER_LINEAR); xx = x0 + iu / (W - 1) * (x1 - x0); zz = z0 + iv / (H - 1) * (z1 - z0); p = np.stack([xx.ravel(), y + hs.ravel() - 4, zz.ravel() + zoff], 1); m = Mesh(p, grid(nu, nv)[:, ::-1], None, np.stack([iu.ravel() / (W - 1), iv.ravel() / (H - 1)], 1), 'snow')
    if m.n[:, 1].mean() < 0: m.t = m.t[:, ::-1]; m.n = -m.n
    m.t = m.t[(hs.ravel()[m.t].max(1) > -14)]; return m
def beam(a, b, w=.12, h=None, layer='wood', col=(1, 1, 1), seed=0, r=.018, **kw):
    """从 a 到 b 的一根方木"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; ln = np.linalg.norm(d); m = rbox(w, ln, h or w, r, layer, col, seed, w * .05, .6, along=1, seg=2, **kw); u = d / ln; ax = np.cross([0, 1, 0], u); s = np.linalg.norm(ax); q = quat(ax if s > 1e-5 else [1, 0, 0], np.arctan2(s, u[1])); return m.move(q=q).move((a + b) / 2)
def lash(p, ax, rad, seed=0):
    """绑木头的绳子"""
    return join([tube([np.array(p) + np.array([np.cos(t) * rad, 0, np.sin(t) * rad]) * 1. + np.array([0, (k - 1) * .035, 0]) for t in np.linspace(0, 6.283, 13)], .018, 'rope', 5, (1, 3), cap=False).move((0, 0, 0)) for k in range(3)])
def pot(r, p, s=.2, cell=6, col=(1.25, .62, .42)):
    """一盆小植物"""
    a = lathe([(.001, 0), (.62, 0), (.66, .02), (.86, .92), (.98, .94), (1., 1.08), (.86, 1.08), (.8, .98), (.001, .94)], 'paint', 14, col=col).move(k=s).move(p); return a, bush(r, (p[0], p[1] + s * .8, p[2]), s * 1.35, cell, dense=.55)
def lighthouse(c, y):
    L = [lathe([(4.6, -3), (4.2, 0), (3.2, 1), (3.0, 1)], 'rock', 14, col=(.55, .55, .6))]; R = [2.7, 2.5, 2.3, 2.1, 1.95, 1.8]; 
    for i in range(5): L.append(lathe([(R[i], 1 + i * 5), (R[i + 1], 6 + i * 5)], 'paint', 16, col=(.78, .3, .26) if i % 2 else (.95, .95, .92)))
    L += [lathe([(1.8, 26), (2.6, 26), (2.6, 26.5), (1.5, 26.5), (1.5, 26.5), (1.5, 29.4), (2.1, 29.4), (0.1, 31.6)], 'paint', 16, col=(.5, .28, .26))]; b = lathe([(1.52, 26.7), (1.52, 29.2)], 'paint', 16, col=(1.6, 1.5, 1.2)); L.append(b); m = join(L); m.p = m.p + f32([c[0], y, c[1]]); return m
def bakefar(ms, kinds, rays=64):
    bake(ms, (), (), (), 1., .42, rays, 1, .16); 
    for m, k in zip(ms, kinds): m.lit[:, 3] = k
    return ms
