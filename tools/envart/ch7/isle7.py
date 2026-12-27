"""岛、桥、草、灯花、云海、远山：第七章天上和地面都要用的大件。"""
from kit7 import *
from scipy.spatial import cKDTree
from tree7 import spline
TREE = np.array([0, -30.]); DECK_R, TRUNK_R, ISLE_R, BRIDGE_W = 11, 3.2, 7.5, 2.2
ISLE = dict(glass=(-20, -12), wheel=(-20, -48), cherry=(20, -12), gear=(20, -48)); ISLES = list(ISLE); GRP = dict(plat=0, glass=1, wheel=2, cherry=3, gear=4)
DIR = {k: unit(np.array(ISLE[k], float) - TREE).astype(float) for k in ISLES}; P0 = {k: TREE + DIR[k] * DECK_R for k in ISLES}; Q0 = {k: np.array(ISLE[k]) - DIR[k] * ISLE_R for k in ISLES}
def dseg(p, a, b): a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab + 1e-9), 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1)
LASTB = []
def calm(P, n):
    """过这几个点的平滑线，绝不甩出去（点挨得近、忽远忽近时用它，不用 spline）"""
    from scipy.interpolate import PchipInterpolator
    p = np.asarray(P, float); t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(p, axis=0), axis=1), .02))]; return PchipInterpolator(t, p)(np.linspace(0, t[-1], n))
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
    LASTB[:] = [m]; return m
def top(R, seed, paths, layer='turf', under='dirt', tint=(1, 1, 1), step=.17, clear=(), hole=0., droop=.30, bare=.0, edge=.0):
    """岛面：草皮（或雪、花瓣地），踩出来的小路露出土；边上往下卷"""
    n = int(R / step); a_n = int(6.283 * R / step) // 4 * 4; m = disc(1, 0, n, a_n, layer, hole=hole / R); p = m.p; rr = np.hypot(p[:, 0], p[:, 2]); a = np.arctan2(p[:, 0], p[:, 2]); wob = 1 + .02 * np.sin(a * 5 + seed) + .016 * np.sin(a * 11 + seed * 2) + .01 * np.sin(a * 23); rad = rr * (R + .2 + edge) * (1 + (wob - 1) * np.clip((rr - .7) / .3, 0, 1)); rad = rad + np.clip((rr - .82) / .18, 0, 1) ** 2 * np.clip(noise(np.stack([np.sin(a) * R, 0 * a + seed * 1.7, np.cos(a) * R], 1), .55, 4) * .95 + .16, -.04, .55); x, z = np.sin(a) * rad, np.cos(a) * rad; q = np.stack([x, z], 1); d = np.min([dseg(q, A, B) - w for A, B, w in paths], 0) if len(paths) else np.full(len(q), 9.); P3 = np.stack([x, 0 * x + seed, z], 1); nz = noise(P3, .8, 3); nf = noise(P3, 2.6, 2); path = np.clip(.5 - (d + nz * .28 + nf * .1) * 1.7, 0, 1); lip = np.clip((rr - .93) / .07, 0, 1)
    y = nz * .022 * (1 - lip) + .012 + .012 - path * .006 - lip ** 2 * droop; m.p = f32(np.stack([x, y, z], 1)); m.n = normals(m.p, m.t); m.n[m.n[:, 1] < 0] *= -1; m.flag[:] = 1; m.B[:] = TI[under]; patch = np.clip((noise(P3, .33, 3) + nf * .2 - .42 + bare) * 2.2, 0, 1) * .7; m.w = f32(np.clip(np.maximum(path, patch), 0, 1)); m.rg = (n + 1, a_n + 1); W = m.w.reshape(n + 1, a_n + 1); i0 = int(n * .90); W[i0:] = W[i0]; m.w = f32(W.reshape(-1)); hue = noise(P3 + 30, .25, 3); m.c = f32(tint) * (1 + hue[:, None] * f32([.16, .05, -.10])) * (1 + nz[:, None] * .07); m.q = q; m.d = d; m.path = path; return m
def thin(m):
    """圆盘越靠中心三角越密，外面看不出来：半径一半以内每两份并一份，四分之一以内再并一次。只改怎么连，点不动"""
    n1, a1 = m.rg; I = np.arange(n1 * a1).reshape(n1, a1); lv = lambda i: 4 if i < n1 * .26 and (a1 - 1) % 4 == 0 else 2 if i < n1 * .52 and (a1 - 1) % 2 == 0 else 1; T = []
    old = m.t; ref = np.sign(np.cross(m.p[old[:, 1]] - m.p[old[:, 0]], m.p[old[:, 2]] - m.p[old[:, 0]])[:, 1].sum())
    for i in range(n1 - 1):
        s, u = lv(i), lv(i + 1); j = np.arange(0, a1 - 1, s)
        if s == u: T += [np.stack([I[i, j], I[i, j + s], I[i + 1, j + s]], 1), np.stack([I[i, j], I[i + 1, j + s], I[i + 1, j]], 1)]
        else: k = j + u; T += [np.stack([I[i, j], I[i, j + s], I[i + 1, k]], 1), np.stack([I[i, j], I[i + 1, k], I[i + 1, j]], 1), np.stack([I[i, j + s], I[i + 1, j + s], I[i + 1, k]], 1)]
    T = np.concatenate(T); y = np.cross(m.p[T[:, 1]] - m.p[T[:, 0]], m.p[T[:, 2]] - m.p[T[:, 0]])[:, 1]; T[y * ref < 0] = T[y * ref < 0][:, ::-1]; m.t = T.astype(old.dtype); print('地面三角', len(old), '→', len(T)); return m
def dig(m, hi, lo):
    """按「露出土的多少」把地面压低：hi = 没踩过的地方多高，lo = 路面多高"""
    w = np.clip((m.w - .30) / .40, 0, 1); w = w * w * (3 - 2 * w); m.p[:, 1] += f32(hi + (lo - hi) * w); m.n = normals(m.p, m.t); m.n[m.n[:, 1] < 0] *= -1; return m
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
FL = {10: .34, 16: .36, 17: .38, 18: .25, 19: .46, 20: .40, 21: .27}      # 每种花多高
def meadow(r, q, seed, kinds=(16, 17, 18, 19, 20, 21, 10), f=.20, mixed=.16, k=1.):
    """野花：每一种自己长一片，边上互相掺一点"""
    if not len(q): return None
    P = np.stack([q[:, 0], 0 * q[:, 0], q[:, 1]], 1); v = np.stack([noise(P + [0, seed * 3.1 + i * 17.3, 0], f, 2) + mixed * r.random(len(q)) for i in range(len(kinds))], 1); c = np.array(kinds)[v.argmax(1)]; m = tufts(r, np.c_[q, k * np.array([FL[x] for x in c])], (.62, 1.28), c, (1, 1, 1), seed, planes=1); U_ = m.uv.reshape(-1, 4, 2); fl = r.random(len(U_)) < .5; U_[fl] = U_[fl][:, [1, 0, 3, 2]]; m.c = f32(m.c * .22 + .52); m.flag[:] = 10; m.w[:] = 0      # 10 = 一整丛始终转向镜头（见 sit 里的 bill）
    return m
def rockR(c, y, R):
    """岩壁在这个方向、这个高低往外伸到哪：露出来的根贴着它走"""
    if not LASTB: return R
    p = LASTB[-1].p; h = np.hypot(p[:, 0], p[:, 2]); k = (np.abs(p[:, 1] - y) < .16) & ((p[:, 0] * c[0] + p[:, 2] * c[2]) > h * .9994); return float(h[k].max()) + .02 if k.any() else R
def skirt(r, R, tint=(1, 1, 1), gaps=(), n=130, paths=()):
    """岛边垂下来的草、藤和露出来的根：盖住草皮和土崖的接缝；路口（paths）不长草"""
    Le, So = [], []; a = r.random(n) * 6.283; k = np.array([all(abs(np.arctan2(np.sin(x - g), np.cos(x - g))) * R > .8 for g in gaps) for x in a]); a = a[k]; off = lambda b, w=.28: np.min([dseg(np.stack([np.sin(b), np.cos(b)], 1) * (R - .35), A, B) - v for A, B, v in paths], 0) > w if len(paths) else np.ones(len(b), bool); a = a[off(a)]; m = len(a); o = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); d = R + .02 + .24 * r.random(m); y = -.30 * np.clip((d / (R + .2) - .93) / .07, 0, 1) ** 2 + .05 - .04 * r.random(m); hang = unit(o * .75 + np.array([0, -.9, 0]) + r.normal(size=(m, 3)) * .12); nn = unit(o + [0, .45, 0])
    nn = unit(o * .55 + [0, .85, 0] + r.normal(size=(m, 3)) * .10); g1 = cards(o * d[:, None] + np.stack([0 * a, y, 0 * a], 1), nn, .46 + .36 * r.random(m), 8, 3.1416 + r.normal(size=m) * .35, unit(o * .4 + [0, 1, 0]), f32(tint) * (.95 + .3 * r.random((m, 1))), pivot=0); Le.append(g1)
    kk = noise(np.stack([np.sin(a) * R, 0 * a + 7, np.cos(a) * R], 1), .45, 2) > -.12; g1.t = g1.t.reshape(-1, 2, 3)[kk].reshape(-1, 3)    # 有疏有密，不要一圈排满
    a5 = r.random(int(62 * R)) * 6.283; R5 = R + .30 - .95 * r.random(len(a5)); q5 = np.stack([np.sin(a5) * R5, np.cos(a5) * R5], 1); ok5 = off(a5, .35); a5, R5, q5 = a5[ok5], R5[ok5], q5[ok5]; k5 = np.array([all(abs(np.arctan2(np.sin(x - g), np.cos(x - g))) * R > .9 for g in gaps) for x in a5]); Le.append(tufts(r, q5[k5], (.16, .34), 8, f32(tint) * 1.05, 77, -.02 - .30 * np.clip((R5[k5] / (R + .2) - .93) / .07, 0, 1) ** 2))
    a2 = r.random(34) * 6.283; o2 = np.stack([np.sin(a2), 0 * a2, np.cos(a2)], 1); L = 1.25 + .8 * r.random(34); Le.append(cards(o2 * (R + .20) + np.stack([0 * a2, -.12 - L / 2, 0 * a2], 1), unit(o2 + [0, .1, 0]), L, r.choice([11, 13], 34), r.normal(size=34) * .15, unit(o2 * .6 + [0, .8, 0]), f32(tint) * 1.1, asp=.55))
    for i in range(20):
        b = r.random() * 6.283; o3 = np.array([np.sin(b), 0, np.cos(b)]); t = np.array([np.cos(b), 0, -np.sin(b)]) * r.normal() * .35; l = .5 + 1.0 * r.random(); w = .035 + .05 * r.random(); P = []
        for q, (y, e) in enumerate(((-.42, 0), (-.50 - .15 * l, .3), (-.50 - l * .6, .8), (-.50 - l, 1.3), (-.55 - l * 1.35, 1.6))): c = o3 * R + t * e; h = np.hypot(c[0], c[2]); c = c / h; P.append([c[0] * rockR(c, y, R), y, c[2] * rockR(c, y, R)])
        P[0] = [P[0][0] * .97, P[0][1] - .02, P[0][2] * .97]; So.append(tube(calm(P, 12), np.linspace(w, w * .2, 12), 'bark', 6, (1, .7), (1.15, 1.0, .85)))
    return So, Le
def stone(r, s, sides=9, rings=4):
    """路边圆圆的小石头：压扁的球，随便鼓一鼓"""
    t = np.linspace(-.35, np.pi / 2, rings + 1); m = lathe([(max(np.cos(b), .001), np.sin(b)) for b in t], 'paint', sides, flag=1, col=f32([.40, .385, .355]) * (.70 + .50 * r.random())); a = np.arctan2(m.p[:, 0], m.p[:, 2]); ph = r.random(3) * 6.28; k = 1 + .14 * np.sin(a * 2 + ph[0]) + .09 * np.sin(a * 3 + ph[1] + m.p[:, 1] * 3); m.p = f32(m.p * np.stack([k * s * 1.25, np.full(len(k), s * .72), k * s * .95], 1)); m.n = normals(m.p, m.t); u = np.round(m.p / (s * .02)).astype(int); _, iv = np.unique(u, axis=0, return_inverse=True); iv = iv.ravel(); q = np.zeros((iv.max() + 1, 3)); np.add.at(q, iv, m.n); m.n = f32(unit(q[iv])); 
    if (m.n * unit(m.p + [0, s * .2, 0])).sum(1).mean() < 0: m.n = -m.n; m.t = m.t[:, ::-1]
    return m
def pebbles(r, q):
    """一小堆石子：一大几小"""
    So = []
    for x, z in q:
        w = r.random() * 6.28
        for sz, d in ((.13, 0), (.075, .21), (.05, .28), (.036, .17)): t = w + r.random() * 6.28; So.append(stone(r, sz * (.7 + .7 * r.random()), 9 if d == 0 else 6, 4 if d == 0 else 2).move((x + np.sin(t) * d, -sz * .30, z + np.cos(t) * d), quat([0, 1, 0], t)))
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
    m.p = m.p0; hi = np.clip((m.p[:, 1] - m.p[:, 1].min()) / .12, 0, 1); m.lit = m.lit * np.where(hi[:, None] < .5, f32([[.72, .8, .72, 1]]), f32([[1.12, 1, 1.1, 1]]))
    if (m.flag == 10).any(): bill(m, 10); m.w[m.flag == 10] = 0
    return m
def bush(r, c, s, cell=6, tint=(1, 1, 1), n=None, dense=1.):
    """灌木：旧的照样算一遍（随机数的先后不变，别的东西不挪位），画出来的是通用灌木"""
    bush0(r, c, s, cell, tint, n, dense); import hero7; return hero7.hbush(np.random.default_rng(int(abs(c[0] * 131 + c[2] * 977) * 10) + 5), c, s)
def bush0(r, c, s, cell=6, tint=(1, 1, 1), n=None, dense=1.):
    """灌木：几个球叠起来，叶片朝外"""
    c = np.asarray(c, float); L = []; k = 2 + int(r.integers(3))
    for i in range(k): o = c + np.array([r.normal() * s * .45, s * (.30 + .22 * r.random()), r.normal() * s * .45]) * (i > 0) + [0, s * .34 * (i == 0), 0]; R0 = s * (.62 if i == 0 else .36 + .2 * r.random()); m = n or int(26 * dense * (R0 / .4) ** .6); u = unit(r.normal(size=(m, 3))); u[:, 1] = np.abs(u[:, 1]) * .95 - .12; u = unit(u); q = o + u * R0 * np.array([1, .82, 1]) * (.82 + .24 * r.random((m, 1))); L.append(cards(q, unit(u + r.normal(size=(m, 3)) * .4), R0 * (1.05 + .4 * r.random(m)), cell, r.random(m) * 6.28, unit(u + [0, .5, 0]), f32(tint) * (.85 + .3 * r.random((m, 1)))))
    return join(L)
def bell(r, x, z, y0=0., h=.95, grp=0, yaw=0., s=1.):
    """灯花：弯弯的茎，垂着一朵会发光的铃铛花"""
    d = np.array([np.sin(yaw), 0, np.cos(yaw)]); o = np.array([x, y0 - .04, z]); P = np.array([o, o + [0, h * .5, 0] - d * .03, o + [0, h * .92, 0] + d * .04, o + [0, h * 1.06, 0] + d * .17, o + [0, h * .97, 0] + d * .30, o + [0, h * .86, 0] + d * .33]) * 1.; from tree7 import spline; p, t = spline(P, 14); stem = tube(p, np.linspace(.028, .014, 14) * s, 'moss', 6, col=(.8, .9, .75)); tip = p[-1]; a = lathe([(.02, .0), (.055, -.015), (.085, -.06), (.095, -.12), (.135, -.19)], 'paint', 10, col=(1.75, 1.35, .8), flag=2, both=True); a.move(k=s).move(tip); b = lathe([(.001, -.17), (.035, -.155), (.045, -.12), (.03, -.08), (.001, -.07)], 'paint', 8, col=(1.9, 1.7, 1.2), flag=2).move(k=s).move(tip); lf = []
    for k in (-1, 1): w = yaw + k * 1.3; q = o + [0, .05, 0]; lf.append(tube([q, q + np.array([np.sin(w) * .1, .16, np.cos(w) * .1]), q + np.array([np.sin(w) * .26, .2, np.cos(w) * .26])], [.02, .05, .004], 'moss', 6, flat=.22, col=(.9, 1, .8)))
    m = join([stem, a, b, *lf]); g = np.zeros((len(m.p), 4), np.float32); return m, (tip[0], tip[1] - .13 * s, tip[2], 1.25 * s, .07, grp)
def glowcap(r, x, z, y0=0., grp=0, s=1.):
    """一小丛会发光的蘑菇：青绿色的伞，大小三四朵，和灯花换着用"""
    M = []; n = int(r.integers(3, 6)); w0 = r.random() * 6.28
    for i in range(n):
        w = w0 + i * 2.2 + r.normal() * .3; d = .0 if i == 0 else .10 + .10 * r.random(); k = s * (.30 if i == 0 else .13 + .11 * r.random()); o = np.array([x + np.sin(w) * d * s, y0 - .02, z + np.cos(w) * d * s]); q = euler(np.cos(w) * .22 * (i > 0), 0, -np.sin(w) * .22 * (i > 0))
        M += [lathe([(.16, 0), (.10, .30), (.085, .85)], 'paint', 7, flag=1, col=(.92, .95, .86)).move(k=k).move(q=q).move(o), lathe([(.10, .80), (.40, .74), (.50, .78), (.47, .95), (.32, 1.12), (.001, 1.20)], 'paint', 11, col=f32((.30, 1.25, 1.75)) * (.75 + .3 * r.random()), flag=2).move(k=k).move(q=q).move(o)]
    return join(M), (x, y0 + .22 * s, z, .34 * s, .06, grp)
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
    for i in (1, 2, 5, 6, 9): z = -Ln / 2 + .4 + (i // 2) * (Ln - .8) / 4 + r.normal() * .12; s = 1 if i % 2 else -1; h = .30 + .26 * r.random(); b, l = bell(r, s * (W / 2 + .12), z, .62, h, gid, -s * 1.57 + r.normal() * .5, .70 + .45 * r.random()); b.gid = gid; B.append(b); lamps.append((*l[:3], l[3] * 1.9, *l[4:]))
    c = r.random((60, 2)); q = np.stack([(np.where(c[:, 0] < .5, -1, 1) * (W / 2 + .02 + .06 * r.random(60))), (c[:, 1] - .5) * Ln], 1); g = tufts(r, q, (.12, .26), 6, (.85, .95, .85), seed, -.03); yaw = float(np.arctan2(DIR[k][0], DIR[k][1])); ctr = (P0[k] + Q0[k]) / 2; return dict(solid=join(L + B), leaf=g, lamps=lamps, yaw=yaw, c=ctr, L=Ln)
def place(m, c, yaw): 
    q = quat([0, 1, 0], yaw); return m.move((c[0], 0, c[1]), q)
def lamps_at(l, c, yaw): 
    q = quat([0, 1, 0], yaw); return [(*(rotq(q, np.array(x[:3])[None])[0] + [c[0], 0, c[1]]), *x[3:]) for x in l]

# ---------- 云海、远山 ----------
def beam(a, b, w=.12, h=None, layer='wood', col=(1, 1, 1), seed=0, r=.018, **kw):
    """从 a 到 b 的一根方木"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; ln = np.linalg.norm(d); m = rbox(w, ln, h or w, r, layer, col, seed, w * .05, .6, along=1, seg=2, **kw); u = d / ln; ax = np.cross([0, 1, 0], u); s = np.linalg.norm(ax); q = quat(ax if s > 1e-5 else [1, 0, 0], np.arctan2(s, u[1])); return m.move(q=q).move((a + b) / 2)
def lash(p, ax, rad, seed=0):
    """绑木头的绳子"""
    return join([tube([np.array(p) + np.array([np.cos(t) * rad, 0, np.sin(t) * rad]) * 1. + np.array([0, (k - 1) * .035, 0]) for t in np.linspace(0, 6.283, 13)], .018, 'rope', 5, (1, 3), cap=False).move((0, 0, 0)) for k in range(3)])
def pot(r, p, s=.2, cell=6, col=(1.25, .62, .42)):
    """一盆小植物"""
    a = lathe([(.001, 0), (.62, 0), (.66, .02), (.86, .92), (.98, .94), (1., 1.08), (.86, 1.08), (.8, .98), (.001, .94)], 'paint', 14, col=col).move(k=s).move(p); return a, bush0(r, (p[0], p[1] + s * .8, p[2]), s * 1.35, cell, dense=.55)
def litter(r, q, s=(.12, .25), y=.040):
    """落在地上的叶子：一小撮一小撮，黄的褐的，平躺着"""
    q = np.asarray(q); n = len(q)
    if not n: return None
    s = (s[0] * .8, s[1] * .8); a = r.random(n) * 6.283; nn = unit(np.stack([.22 * r.normal(size=n), np.ones(n), .22 * r.normal(size=n)], 1)); col = f32([(1.75, .86, .42), (1.45, 1.02, .50), (1.15, 1.02, .62), (1.9, .62, .36)])[r.choice(4, n, p=[.34, .30, .26, .10])] * (.62 + .30 * r.random((n, 1))); return cards(np.stack([q[:, 0], np.full(n, y) + .012 * r.random(n), q[:, 1]], 1), nn, s[0] + (s[1] - s[0]) * r.random(n), r.integers(0, 2, n), a, np.tile([0, 1., 0], (n, 1)), col)
def verge(r, paths, R, n, tint, seed):
    """路边：矮矮的草尖挨着泥地，夹几片落叶。返回两样"""
    d = lambda q: np.min([dseg(q, A, B) - w for A, B, w in paths], 0); q = scatter(r, R - .25, 9000, lambda q: (d(q) > -.10) & (d(q) < .34)); r.shuffle(q); return tufts(r, q[:n], (.07, .17), 8, tint, seed), litter(r, np.r_[q[n:n + n // 9], scatter(r, R - .3, n // 14, lambda q: d(q) < .1)])
