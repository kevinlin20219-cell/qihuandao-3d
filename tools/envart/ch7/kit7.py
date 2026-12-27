"""第七章建模工具箱：雕刻、零件、上色、烘焙、打包。坐标和 src/level/ch7_layout.ts 一样（米，Y 向上）。
每个顶点带：位置、法线、贴图坐标、两层贴图和混合多少、颜色、烘好的光（天光、灯光、太阳、灯的组号）。"""
import os, json, gzip, ctypes, numpy as np
OUT = os.environ.get('OUT', '/home/claude/w7'); L = ctypes.CDLL(OUT + '/core7.so'); fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); ip = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); f32 = lambda a: np.ascontiguousarray(a, np.float32); i32 = lambda a: np.ascontiguousarray(a, np.int32); CF = ctypes.c_float
TILES = ['turf', 'dirt', 'rock', 'bark', 'wood', 'moss', 'snow', 'block', 'petal', 'metal', 'cbark', 'shingle', 'litter', 'rope', 'paint', 'ice']; TI = {n: i for i, n in enumerate(TILES)}
SUN = np.array([-.62, .60, .36]); SUN /= np.linalg.norm(SUN)        # 月亮和朝阳在同一边：玩家左后方偏侧面，正面有光、右侧有暗部
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def unit(v): v = np.asarray(v, np.float32); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def noise(p, f, o=3): p = f32(p); r = np.zeros(len(p), np.float32); L.noise3(fp(p), len(p), CF(f), o, fp(r)); return r
def quat(ax, a): ax = unit(ax); return np.r_[ax * np.sin(a / 2), np.cos(a / 2)]
def qmul(a, b): x, y, z, w = a; X, Y, Z, W = b; return np.array([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z])
def euler(x=0, y=0, z=0): return qmul(quat([0, 1, 0], y), qmul(quat([1, 0, 0], x), quat([0, 0, 1], z)))
def rotq(q, v): u = np.asarray(q[:3]); s = q[3]; v = np.asarray(v, np.float32); t = 2 * np.cross(u, v); return v + s * t + np.cross(u, t)

class Mesh:
    """一堆三角形。a：两层贴图、混合、标记（1=三面投影 2=发光 4=风里晃）"""
    def __init__(s, p, t, n=None, uv=None, A=0, B=0, w=0., col=(1, 1, 1), flag=0, gloss=0.):
        s.p = f32(p).reshape(-1, 3); s.t = i32(t).reshape(-1, 3); m = len(s.p); s.n = f32(n) if n is not None else normals(s.p, s.t); s.uv = f32(uv) if uv is not None else np.zeros((m, 2), np.float32); s.A = np.full(m, TI.get(A, A), np.uint8); s.B = np.full(m, TI.get(B, B) if B else TI.get(A, A), np.uint8); s.w = np.full(m, w, np.float32) if np.isscalar(w) else f32(w); s.c = np.broadcast_to(f32(col), (m, 3)).copy(); s.flag = np.full(m, flag, np.uint8); s.g = np.full(m, gloss, np.float32); s.lit = None; s.op = 1.
    K = ('p', 'n', 'uv', 'A', 'B', 'w', 'c', 'flag', 'g')
    def move(s, t=(0, 0, 0), q=None, k=1.):
        s.p = s.p * np.float32(k); 
        if q is not None:
            s.p = f32(rotq(q, s.p)); s.n = f32(rotq(q, s.n)); k20 = s.flag == 20
            if k20.any(): s.w[k20] = (s.w[k20] + 2 * np.arctan2(q[1], q[3]) / (2 * np.pi)) % 1.      # 通用石头：法线贴图跟着转
        if not np.isscalar(k): s.n = unit(s.n / np.float32(k))
        s.p = s.p + f32(t); return s
    def copy(s): m = object.__new__(Mesh); m.__dict__ = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in s.__dict__.items()}; return m
    def tint(s, c): s.c = s.c * f32(c); return s
def bill(m, flag=9):
    """烘完光以后：把这种标记的方片收成一个点，游戏里永远朝着镜头张开（花团）。半径存光泽那一栏，角的编号存第二层贴图，转角存混合"""
    k = np.where(m.flag == flag)[0]; q = m.p[k].reshape(-1, 4, 3); c = q.mean(1); s = np.linalg.norm(q[:, 1] - q[:, 0], axis=1) / 2; m.p[k] = np.repeat(c, 4, 0); m.g[k] = np.repeat(np.clip(s, 0, 1), 4); m.B[k] = np.tile(np.arange(4), len(c)); m.w[k] = np.repeat(np.random.default_rng(3).random(len(c)), 4); return m
def normals(p, t): 
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); n = np.zeros_like(p); [np.add.at(n, t[:, k], f) for k in range(3)]; return unit(n)
def join(ms):
    ms = [m for m in ms if m is not None and len(m.p)]; r = object.__new__(Mesh); o = np.cumsum([0] + [len(m.p) for m in ms]); r.t = np.concatenate([m.t + o[i] for i, m in enumerate(ms)])
    for k in Mesh.K: setattr(r, k, np.concatenate([getattr(m, k) for m in ms]))
    r.lit = np.concatenate([m.lit for m in ms]) if all(m.lit is not None for m in ms) else None; r.op = 1.; return r

class Sculpt:
    """一件一件黏起来、挖下去，最后变成一整块"""
    def __init__(s, namp=0., nf=1., noct=3, ramp=0., rf=1.): s.P = []; s.pl = [[0, 1, 0, 1]]; s.nz = f32([namp, nf, noct, ramp, rf]); s.strand = []
    def _a(s, t, op, k, a, b, r=0, e=0, m=0, q=(0, 0, 0, 1), who=-1): s.P.append([t, op, k, *a, *b, r, e, m, *q, who] + [0] * 7); return s
    def cap(s, a, b, ra, rb, k=.1, op=0, who=-1): return s._a(0, op, k, a, b, ra, rb, 0, (0, 0, 0, 1), who)
    def ell(s, c, r, k=.1, q=(0, 0, 0, 1), op=0, who=-1): return s._a(1, op, k, c, r, 0, 0, 0, q, who)
    def box(s, c, h, r=.03, k=.02, q=(0, 0, 0, 1), op=0, who=-1): return s._a(2, op, k, c, h, r, 0, 0, q, who)
    def hull(s, c, r, planes, bev=.04, k=.03, q=(0, 0, 0, 1), op=0, who=-1): o = len(s.pl); s.pl += [list(x) for x in planes]; return s._a(3, op, k, c, r, bev, o, len(planes), q, who)
    def path(s, pts, rad, k=.1, who=-1, op=0):
        for i in range(len(pts) - 1): s.cap(pts[i], pts[i + 1], rad[i], rad[i + 1], k, op, who)
        return s
    def arr(s): return f32(s.P), f32(s.pl)
    def d(s, x):
        P, pl = s.arr(); x = f32(x); o = np.zeros(len(x), np.float32); w = np.zeros(len(x), np.float32); L.sdf(fp(P), len(P), fp(pl), fp(s.nz), fp(x), len(x), fp(o), fp(w)); return o, w
    def mesh(s, cell, tris=None, lo=None, hi=None):
        P, pl = s.arr(); b = []
        for p in P[P[:, 1] == 0]:
            if p[0] == 0: r = max(p[9], p[10]); b += [np.minimum(p[3:6], p[6:9]) - r, np.maximum(p[3:6], p[6:9]) + r]
            else: r = np.linalg.norm(p[6:9]) if p[0] < 3 else p[6:9].max() * 1.5; b += [p[3:6] - r, p[3:6] + r]
        b = np.array(b); l = b.min(0) - 3 * cell - s.nz[0] * 2; h = b.max(0) + 3 * cell + s.nz[0] * 2
        if lo is not None: l = np.maximum(l, lo)
        if hi is not None: h = np.minimum(h, hi)
        dim = i32(np.ceil((h - l) / cell) + 1); o = i32([0, 0]); l = f32(l); L.sculpt(fp(P), len(P), fp(pl), fp(s.nz), fp(l), ip(dim), CF(cell), ip(o)); v = np.zeros((o[0], 3), np.float32); t = np.zeros((o[1], 3), np.int32); L.give(fp(v), ip(t))
        if tris and len(t) > tris:
            import fast_simplification as fs; v, t = fs.simplify(v, t, 1 - tris / len(t)); v = f32(v); t = i32(t)
        for _ in range(2): v = v - s.grad(v)[1][:, None] * s.g     # 顶点拉回真正的表面
        return v, t
    def grad(s, v, e=.012):
        q = np.concatenate([v + np.eye(3, dtype=np.float32)[k] * sg * e for k in range(3) for sg in (1, -1)] + [v]); d, _ = s.d(q); d = d.reshape(7, -1); g = np.stack([(d[2 * k] - d[2 * k + 1]) for k in range(3)], 1); s.g = unit(g); return s.g, d[6]
    def convex(s, v, n, r):
        """>0 凸出来的棱，<0 凹进去的缝"""
        t = unit(np.cross(n, np.where(np.abs(n[:, :1]) > .7, [[0, 1, 0]], [[1, 0, 0]]))); b = np.cross(n, t); q = np.concatenate([v + r * d for d in (t, -t, b, -b)]); d, _ = s.d(q); return d.reshape(4, -1).mean(0) / r

def rockplanes(r, big=5, small=9, flat=.72):
    """石头：几个大切面定形状，再磕掉几个小角"""
    P = []; 
    for i in range(big): v = unit(r.normal(size=3) + [0, 0, 0]); P.append([*v, flat + .2 * r.random()])
    for v in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]): v = unit(np.array(v) + r.normal(size=3) * .28); P.append([*v, .86 + .16 * r.random()])
    for i in range(small): v = unit(r.normal(size=3)); P.append([*v, .95 + .13 * r.random()])
    return P
def paint_rock(sc, v, t, base=(1, 1, 1), moss=.5, r=.12, seed=0, layer='rock', top='moss', dirt=0., scale=1.):
    n, _ = sc.grad(v); cx = sc.convex(v, n, r); cx2 = sc.convex(v, n, r * 2.8); m = Mesh(v, t, n, None, layer, top, flag=1); br = noise(v, .7 / scale, 3); k = 1 + np.clip(cx * 1.5, -.42, .42) + np.clip(cx2 * .5, -.25, .2) + br * .1; hue = noise(v + 40, .35 / scale, 2); m.c = f32(base) * k[:, None] * (1 + hue[:, None] * f32([.07, .015, -.07])); up = n[:, 1]; w = np.clip((up - .55 + noise(v, 1.7 / scale, 3) * .45 - cx * .6) * 2.6, 0, 1) * moss; m.w = f32(w); m.cx = cx
    return m
def rock(seed, size, moss=.5, cell=None, tris=1400, base=(1, 1, 1), cracks=1, sink=.18, **kw):
    r = np.random.default_rng(seed); size = np.broadcast_to(f32(size), 3); S = Sculpt(size.min() * .035, 2.2 / size.max(), 3); S.hull((0, 0, 0), size, rockplanes(r), bev=size.min() * .07)
    if r.random() < .7: o = unit(r.normal(size=3) * [1, .2, 1]) * size * .62; S.hull(o - [0, size[1] * .3, 0], size * (.45 + .2 * r.random()), rockplanes(r), bev=size.min() * .05, k=size.min() * .04)
    for _ in range(cracks): a = r.random() * 3.14; S.box(unit(r.normal(size=3)) * size * .5, (size.max() * 1.3, size.max() * 1.2, size.min() * .018), .001, size.min() * .05, euler(r.normal() * .35, a, r.normal() * .3), op=1)
    v, t = S.mesh(cell or size.max() / 26, tris); m = paint_rock(S, v, t, base, moss, size.min() * .16, seed, scale=max(size.max(), .5), **kw); m.p = m.p + f32([0, size[1] * (1 - 2 * sink) , 0]) ; return m

# ---------- 零件 ----------
def grid(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); a = (i * nv + j).ravel(); return i32(np.stack([a, a + nv, a + nv + 1, a, a + nv + 1, a + 1], 1).reshape(-1, 3))
def rbox(sx, sy, sz, r=.02, layer='wood', col=(1, 1, 1), seed=0, wob=0., uv=.5, along=None, seg=1, **kw):
    """圆角木料：六个面加一圈倒角，稍微歪一点；木纹顺着最长的方向"""
    R = np.random.default_rng(seed + 991); h = np.array([sx, sy, sz]) / 2; r = min(r, h.min() * .9); ew = []; ax = int(np.argmax(h)) if along is None else along; P = []; N = []; T = []; U = []; ou = R.random(2) * 7
    for a in range(3):
        for s in (1, -1):
            b, c = (a + 1) % 3, (a + 2) % 3; u = np.array([-h[b], -h[b] + r, h[b] - r, h[b]]); w = np.array([-h[c], -h[c] + r, h[c] - r, h[c]]); 
            if seg > 1:
                lin = lambda q, H: np.r_[-H, np.linspace(-H + r, H - r, seg + 1), H]
                if b == ax: u = lin(u, h[b])
                if c == ax: w = lin(w, h[c])
            o = len(P)
            for i, x in enumerate(u):
                for j, y in enumerate(w):
                    ei = i in (0, len(u) - 1); ej = j in (0, len(w) - 1); p = np.zeros(3); p[b] = x; p[c] = y; p[a] = s * (h[a] - (r * .42 if ei or ej else 0) - (r * .25 if ei and ej else 0)); n = np.zeros(3); n[a] = s; n[b] = np.sign(x) * .75 * ei; n[c] = np.sign(y) * .75 * ej; P.append(p); N.append(n); ew.append(float(ei or ej)); U.append(((p[ax] if ax in (b, c) else p[b]) * uv + ou[0], (p[c if b == ax else b] if ax in (b, c) else p[c]) * uv + ou[1] + a * .37))
            g = grid(len(u), len(w)) + o; T.append(g if s > 0 else g[:, ::-1])
    P = np.array(P); 
    if wob: P = P + np.stack([noise(P * [1, 1, 1] + seed * 3.1 + k * 9, 1.1 / max(h.min() * 4, .2), 2) for k in range(3)], 1) * wob
    m = Mesh(P, np.concatenate(T), unit(N), U, layer, col=col, **kw); m.c = m.c * (1 + (.34 if layer in ('wood', 'metal') else .16) * f32(ew)[:, None] - .04); return m    # 棱边磨亮一点
def tube(pts, rad, layer='bark', sides=8, uvs=(1., .5), col=(1, 1, 1), cap=True, twist=0., flat=1., **kw):
    """沿着一条线拉出来的圆管（树枝、绳子、藤、栏杆）"""
    P = f32(pts); n = len(P); rad = np.broadcast_to(f32(rad), n); T = np.gradient(P, axis=0); T = unit(T); u = unit(np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0])); V = []; Nn = []; U = []; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i in range(n):
        u = unit(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); a = np.arange(sides + 1) / sides * 6.283185 + twist * ln[i]; d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w * flat; V.append(P[i] + d * rad[i]); Nn.append(d); U.append(np.stack([np.arange(sides + 1) / sides * uvs[0], np.full(sides + 1, ln[i] * uvs[1])], 1))
    V = np.concatenate(V); g = grid(n, sides + 1)[:, ::-1]; Nn = np.concatenate(Nn); U = np.concatenate(U)
    if cap:
        for e, s in ((0, -1), (n - 1, 1)): o = len(V); V = np.r_[V, V[e * (sides + 1):(e + 1) * (sides + 1)], [P[e] + T[e] * s * rad[e] * .25]]; Nn = np.r_[Nn, np.tile(T[e] * s, (sides + 2, 1))]; U = np.r_[U, U[e * (sides + 1):(e + 1) * (sides + 1)] * .3, [[0, 0]]]; f = np.stack([np.arange(sides) + o, np.arange(sides) + o + 1, np.full(sides, o + sides + 1)], 1); g = np.r_[g, f if s > 0 else f[:, ::-1]]
    return Mesh(V, g, unit(Nn), U, layer, col=col, **kw)
def lathe(prof, layer='block', sides=24, uvs=(3., .5), col=(1, 1, 1), a0=0., a1=6.283185, up=False, both=False, **kw):
    """转出来的形状：prof = [(半径, 高)…] 从下到上；同一点写两遍就是硬边"""
    pr = f32(prof); e0 = ((pr[1:, 0] + pr[:-1, 0]) * np.diff(pr[:, 1])).sum(); pr = pr[::-1].copy() if e0 < -1e-6 or (up and pr[0, 0] < pr[-1, 0]) else pr
    if both: q = dict(layer=layer, sides=sides, uvs=uvs, col=col, a0=a0, a1=a1, **kw); m = lathe(prof, **q); k = m.copy(); k.t = k.t[:, ::-1].copy(); k.n = -k.n; return join([m, k])
    n = len(pr); d = np.gradient(pr, axis=0); a = np.linspace(a0, a1, sides + 1); V = []; Nn = []; U = []; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    for i in range(n):
        e = pr[min(i + 1, n - 1)] - pr[i] if i == 0 or np.allclose(pr[i], pr[i - 1]) else pr[i] - pr[i - 1] if i == n - 1 or np.allclose(pr[i], pr[i + 1]) else pr[i + 1] - pr[i - 1]; e = e / (np.linalg.norm(e) + 1e-9); V.append(np.stack([np.sin(a) * pr[i, 0], np.full(sides + 1, pr[i, 1]), np.cos(a) * pr[i, 0]], 1)); Nn.append(np.stack([np.sin(a) * e[1], np.full(sides + 1, -e[0]), np.cos(a) * e[1]], 1)); U.append(np.stack([a / 6.283185 * uvs[0], np.full(sides + 1, ln[i] * uvs[1])], 1))
    return Mesh(np.concatenate(V), grid(n, sides + 1)[:, ::-1], unit(np.concatenate(Nn)), np.concatenate(U), layer, col=col, **kw)
def disc(r, y=0., rings=6, sides=36, layer='turf', uv=.4, hole=0., **kw):
    R = np.linspace(hole, r, rings + 1); a = np.linspace(0, 6.283185, sides + 1); V = np.stack([(np.sin(a)[None] * R[:, None]), np.full((rings + 1, sides + 1), y), np.cos(a)[None] * R[:, None]], -1).reshape(-1, 3); return Mesh(V, grid(rings + 1, sides + 1), np.tile([0, 1, 0], (len(V), 1)), V[:, [0, 2]] * uv, layer, **kw)
def cards(c, n, size, cell, roll, up=None, col=None, bend=.0, asp=1., pivot=.5):
    """叶团：一片片方片，正面朝 n；法线另外给（像一整团），贴图格子 cell（0–15）"""
    c = f32(c); n = unit(n); m = len(c); size = np.broadcast_to(f32(size), m); r = np.broadcast_to(f32(roll), m); ref = np.where(np.abs(n[:, 1:2]) > .95, [[1, 0, 0]], [[0, 1, 0]]); x = unit(np.cross(ref, n)); y = np.cross(n, x); X = x * np.cos(r)[:, None] + y * np.sin(r)[:, None]; Y = -x * np.sin(r)[:, None] + y * np.cos(r)[:, None]; h = size[:, None] / 2; q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; V = np.stack([c + X * h * a * asp + Y * h * (b + 1 - 2 * pivot) for a, b in q], 1).reshape(-1, 3); T = (np.arange(m)[:, None] * 4 + np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3); cell = np.broadcast_to(np.asarray(cell), m); u0 = (cell % 4) / 4.; v0 = (cell // 4) / 4.; e = .004; U = np.stack([np.stack([u0 + (e if a < 0 else .25 - e), v0 + (.25 - e if b < 0 else e)], 1) for a, b in q], 1).reshape(-1, 2); ms = Mesh(V, T, np.repeat(n if up is None else unit(up), 4, 0), U, 0, flag=12); ms.op = .5
    if col is not None: ms.c = f32(np.repeat(np.broadcast_to(f32(col), (m, 3)), 4, 0))
    return ms

# ---------- 烘焙 ----------
def bake(ms, lamps=(), occ=(), free=(), up=1., dn=.38, rays=96, bounces=2, sr=.05, sun=SUN):
    """ms：要算光的；occ：只挡光不算的；free：只算光、不挡别人（草）。灯：[(x, y, z, 亮度, 灯泡半径, 组号)]"""
    ms = [m for m in ms if m is not None and len(m.p)]; free = [m for m in free if m is not None and len(m.p)]; al = [*ms, *occ]; ms = [*ms, *free]; o = np.cumsum([0] + [len(m.p) for m in al]); V = f32(np.concatenate([m.p for m in al])); T = i32(np.concatenate([m.t + o[i] for i, m in enumerate(al)])); op = f32(np.concatenate([np.full(len(m.t), m.op) for m in al])); AL = np.array([.38, .3, .42, .25, .3, .3, .85, .42, .5, .4, .25, .3, .2, .45, .75, .6]); lum = np.concatenate([np.clip(AL[np.minimum(m.A[m.t[:, 0]], 15)] * m.c[m.t[:, 0]].mean(1), .04, .9) * (1 if m.op >= 1 else .8) for m in al]); L.scene(fp(V), ip(T), len(T), fp(op), fp(f32(lum)))
    lm = f32(lamps if len(lamps) else [[0, -999, 0, 0, .1, 0]]).reshape(-1, 6); P = f32(np.concatenate([m.p for m in ms])); N = f32(np.concatenate([m.n for m in ms])); out = np.zeros((len(P), 4), np.float32); L.bake(fp(P), fp(N), len(P), fp(f32(sun)), CF(sr), fp(lm), len(lm), CF(up), CF(dn), rays, bounces, fp(out)); k = 0
    out[:, 0] = .07 + .93 * out[:, 0]        # 最暗的地方也留一点天光，不要死黑
    for m in ms: m.lit = out[k:k + len(m.p)].copy(); k += len(m.p); lampgrp(m); liplit(m)
    return ms
def liplit(m):
    """岛面最外一圈往下翻的边：被垂草挡成黑边，改成跟着里面一圈的亮度"""
    if hasattr(m, 'rg'): n, a = m.rg; q = m.lit.reshape(n, a, 4); i0 = int(n * .90); f = np.linspace(1, .72, n - i0)[:, None, None]; q[i0:, :, :3] = np.maximum(q[i0:, :, :3], q[i0] [None, :, :3] * f); q[i0:, :, 3] = q[i0, :, 3]
def lampgrp(m):
    """灯的编号：照不到灯的点跟着旁边亮的点走，一个三角形里不要混着两个编号"""
    y = m.lit[:, 1].copy(); g = m.lit[:, 3].copy(); e = np.concatenate([m.t[:, [0, 1]], m.t[:, [1, 2]], m.t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    for _ in range(5): s, d = e.T; k = (y[d] < .10) & (y[s] * .6 > y[d]); s, d = s[k], d[k]; o = np.argsort(y[s]); g[d[o]] = g[s[o]]; y[d[o]] = np.maximum(y[d[o]], y[s[o]] * .6)
    m.lit[:, 3] = g
def seamB(m):
    """第二层贴图换种类的三角形上，混合量收到 0，不露硬边"""
    b = m.B[m.t]; k = (b != b[:, :1]).any(1); m.w = m.w.copy(); m.w[m.t[k].ravel()] = 0; return m
def drop(xz, y0=50.): xz = f32(xz); o = np.zeros(len(xz), np.float32); n = np.zeros((len(xz), 3), np.float32); L.drop(fp(xz), len(xz), CF(y0), fp(o), fp(n)); return o, n

# ---------- 打包 ----------
class Pack:
    def __init__(s): s.toc = {'meshes': {}, 'inst': {}, 'data': {}}; s.b = []; s.o = 0
    def put(s, a): a = np.ascontiguousarray(a); raw = a.tobytes(); raw += b'\0' * (-len(raw) % 4); r = [s.o, a.size, {'int8': 'i1', 'uint8': 'u1', 'int16': 'i2', 'uint16': 'u2', 'uint32': 'u4', 'float32': 'f4'}[a.dtype.name]]; s.b.append(raw); s.o += len(raw); return r
    def mesh(s, name, m):
        # 三角形按位置排一排，压得更小；坐标压成 16 位
        used = np.unique(m.t); mp = np.zeros(len(m.p), np.int64); lo, hi = m.p[used].min(0), m.p[used].max(0); c = (lo + hi) / 2; q = float((hi - lo).max() / 2 + 1e-6); g = ((m.p - lo) / (q * 2) * 63).astype(int); key = g[:, 0] + g[:, 1] * 64 + g[:, 2] * 4096; t = m.t[np.argsort(key[m.t[:, 0]], kind='stable')]; u, ix = np.unique(t.ravel(), return_index=True); order = u[np.argsort(ix)]; mp[order] = np.arange(len(order)); t = mp[t]; m2 = {k: getattr(m, k)[order] for k in Mesh.K}; lit = m.lit[order] if m.lit is not None else np.tile(f32([.9, 0, .6, 0]), (len(order), 1)); enc = lambda x, k: np.clip(np.sqrt(np.clip(x, 0, None) / k) * 255 + .5, 0, 255).astype(np.uint8)
        us = float(np.abs(m2['uv']).max() + 1e-6); d = t.ravel().astype(np.int64); dd = np.diff(d, prepend=0) & 0xffffffff; s.toc['meshes'][name] = {'c': [round(float(x), 4) for x in c], 'q': round(q, 5), 'n': len(order), 'p': s.put(np.c_[np.round((m2['p'] - c) / q * 32767), np.zeros(len(order))].astype(np.int16)), 'nr': s.put(np.c_[np.round(m2['n'] * 127), np.zeros(len(order))].astype(np.int8)), 'us': round(us, 6), 'uv': s.put(np.round(m2['uv'] / us * 32767).astype(np.int16)), 'm': s.put(np.c_[m2['A'], m2['B'], np.clip(m2['w'] * 255, 0, 255), m2['flag']].astype(np.uint8)), 'col': s.put(np.c_[np.clip(m2['c'] * 127.5, 0, 255), np.clip(m2['g'] * 255, 0, 255)].astype(np.uint8)), 'l': s.put(np.c_[enc(lit[:, 0], 1.25), enc(lit[:, 1], 4.), enc(lit[:, 2], 1.25), lit[:, 3].astype(np.uint8)]), 'i': s.put(dd.astype(np.uint32))}; print(f'  {name}: {len(order)} 点 {len(t)} 面', flush=True)
    def data(s, name, a): s.toc['data'][name] = s.put(a)
    def save(s, path): j = json.dumps(s.toc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); raw = np.array([0x37484351, len(j)], np.uint32).tobytes() + j + b''.join(s.b); open(path, 'wb').write(gzip.compress(raw, 9, mtime=0)); print(path, len(raw) // 1024, 'KB →', os.path.getsize(path) // 1024, 'KB')
