"""第七章地面：林间小路（path）、大圆坑（pit）、远处（landfar）。大树落下来以后草地上的树影另外烘一份，存在颜色的透明度里。"""
import sys, pickle
from sky7 import *
from hero7 import hrock, htree, hfern, EMPTY
TRAIL = [((0, 152), 4), ((0, 140), 3.1), ((-9, 131), 3.3), ((8.5, 132.5), 2.4), ((-8, 119.5), 3.1), ((1.5, 111.5), 3.3), ((-16, 112.5), 2.4), ((3, 101), 3.8), ((-5, 93), 3.3), ((4.6, 89.8), 2.2), ((13, 96.4), 2.4)]; ED = [(0, 1), (1, 2), (1, 3), (2, 4), (4, 5), (4, 6), (5, 7), (7, 8), (7, 9), (7, 10), (8, -1)]; END = lambda i: np.array((0, 84.1) if i < 0 else TRAIL[i][0], float); LEGL = [2, 5, 8]; LOFF = [(-1.9, -.9), (1.9, .9), (-1.9, .6)]
PIT = np.array([0, 62.]); PIT_R, RING_R = 6, 9.2; GX = (-18, 18, 42, 84)
def droom(q):
    """离小路（空地和路）多远；负的就是在路上"""
    q = np.asarray(q, float).reshape(-1, 2); return np.min([np.hypot(*(q - np.array(c)).T) - r for c, r in TRAIL] + [dseg(q, END(a), END(b)) - 1.2 for a, b in ED], 0)
def gridmesh(x0, x1, z0, z1, s, keep, layer, under, tint, seed):
    X, Z = np.meshgrid(np.arange(x0, x1 + s, s), np.arange(z0, z1 + s, s), indexing='ij'); q = np.stack([X.ravel(), Z.ravel()], 1); g = grid(*X.shape); m = Mesh(np.c_[q[:, 0], 0 * q[:, 0], q[:, 1]], g, np.tile([0, 1, 0], (len(q), 1)), None, layer, under, col=tint, flag=1)
    if np.cross(m.p[g[0, 1]] - m.p[g[0, 0]], m.p[g[0, 2]] - m.p[g[0, 0]])[1] < 0: m.t = m.t[:, ::-1]
    k = keep(q); m.t = m.t[k[m.t].all(1)]; m.q = q; P3 = np.stack([q[:, 0], 0 * q[:, 0] + seed, q[:, 1]], 1); hue = noise(P3 + 30, .25, 3); m.c = f32(tint) * (1 + hue[:, None] * f32([.16, .05, -.10])); m.P3 = P3; return m
def groundy(x, z):
    """大圆坑外面的地有多高（树要种在地里，取脚下一圈最低的）"""
    a = np.arange(5) * 1.2566; q = np.stack([x + np.r_[0, np.cos(a) * .7], z + np.r_[0, np.sin(a) * .7]], 1); X, Z = q.T
    o = np.maximum(np.abs(X) - 18, np.maximum(42 - Z, Z - 84)); y1 = np.clip(o - 1.2, 0, 30) ** 1.25 * .13 * (.7 + .5 * noise(np.c_[X, 0 * X + 81, Z], .12, 2))
    o = np.maximum(np.abs(X) - 26, np.maximum(28 - Z, Z - 164)); P = np.c_[X, 0 * X + 9, Z]; y2 = -.9 + np.clip(o - 2, 0, 60) * .17 * (1 + .6 * noise(P, .03, 3)) + noise(P, .05, 2) * np.clip(o / 20, 0, 1) * 3
    return float(np.where((np.abs(X) < 33.5) & (Z > 28.5) & (Z < 87.5), y1, y2).min()) - .10
def trim(m):
    u, inv = np.unique(m.t, return_inverse=True); 
    for k in Mesh.K: setattr(m, k, getattr(m, k)[u])
    if m.lit is not None: m.lit = m.lit[u]
    m.t = inv.reshape(-1, 3).astype(np.int32); return m
def tallpine(r, h, base=.3, tint=(1, 1, 1)):
    a, b = pine(r, h, int(6 + h * .35), 0, tint, .23); k = base; b.p[:, 1] = b.p[:, 1] * (1 - k) + h * k * (1 - b.p[:, 1] / h * .0) ; b.p[:, 1] = np.minimum(b.p[:, 1], h * 1.02); return a, b
def oak(r, h, tint=(1, 1, 1), cell=(0, 1), dens=1., sz=1.):
    """阔叶树：树干分三四根大枝，枝头各顶一团扁云"""
    So = []; Le = []; ln = np.array([r.normal() * .25, 0, r.normal() * .25]) * h * .1; tk = np.array([[0, -.3, 0], ln * .4 + [0, h * .2, 0], ln + [0, h * .42, 0]]); So.append(tube(spline(tk, 9)[0], np.linspace(h * .052, h * .032, 9), 'bark', 9, (2, .35), (.98, .93, .86))); 
    for a in np.arange(5) * 1.257 + r.random(): So.append(tube(spline([(np.sin(a) * h * .03, h * .07, np.cos(a) * h * .03), (np.sin(a) * h * .065, h * .012, np.cos(a) * h * .065), (np.sin(a) * h * .13, -.12, np.cos(a) * h * .13)], 6)[0], np.linspace(h * .03, h * .008, 6), 'bark', 6, (1, .4), (.92, .88, .8)))
    n = 4 + int(r.integers(2)); T = []
    for i in range(n): a = i / n * 6.283 + r.normal() * .25; ro = h * (.20 + .10 * r.random()); y = h * (.58 + .22 * r.random()); e = ln + [np.sin(a) * ro, y, np.cos(a) * ro]; s0 = tk[-1] - [0, h * .04, 0]; So.append(tube(spline([s0, (s0 + e) / 2 + [np.sin(a) * h * .03, -h * .02, np.cos(a) * h * .03], e], 8)[0], np.linspace(h * .026, h * .007, 8), 'bark', 7, (1, .4), (.95, .9, .82))); T.append((e, np.array([.21, .115, .21]) * h * (.9 + .3 * r.random())))
    T.append((ln * 1.1 + [0, h * .88, 0], np.array([.2, .12, .2]) * h)); ctr = np.array([0, h * .66, 0])
    for c, s in T: m = int(34 * dens); u = unit(r.normal(size=(m, 3))); u[:, 1] = np.where(u[:, 1] < -.3, -u[:, 1], u[:, 1]); q = c + u * s * (.78 + .3 * r.random((m, 1))); Le.append(cards(q, unit(unit(u / s) + r.normal(size=(m, 3)) * .36), h * .135 * sz * (.85 + .4 * r.random(m)), np.array(cell)[r.integers(len(cell), size=m)], r.random(m) * 6.28, unit(unit(u / s) + unit(q - ctr) * .4 + [0, .25, 0]), f32(tint) * (.86 + .26 * r.random((m, 1)))))
    return join(So), join(Le)
def mush(r, p, s, col=(1.15, .32, .24)):
    """红伞白点的蘑菇"""
    a = lathe([(.30, 0), (.20, .25), (.17, .7), (.20, .9)], 'paint', 9, col=(1.05, 1, .88)); b = lathe([(.20, .78), (.62, .80), (.66, .90), (.55, 1.12), (.30, 1.30), (.001, 1.36)], 'paint', 12, col=col, gloss=.2); d = [lathe([(.09, 0), (.06, .035), (.001, .05)], 'paint', 6, col=(1.2, 1.15, 1.05)).move(q=quat([np.cos(t), 0, -np.sin(t)], e)).move((np.sin(t) * .62 * np.sin(e) * .92, .80 + .50 * np.cos(e) ** .8, np.cos(t) * .62 * np.sin(e) * .92)) for t, e in zip(np.arange(6) * 1.05 + r.random(), (.55, .95, .6, 1.0, .5, .9))]; return join([a, b, *d]).move(k=s).move(q=euler(r.normal() * .1, r.random() * 6, r.normal() * .1)).move(p)
def lamppost(p, grp):
    """路灯：石座、铁杆、挂着一盏玻璃灯"""
    x, z = p; M = [lathe([(.26, -.1), (.25, .10), (.19, .16), (.17, .34), (.12, .40), (.001, .40)], 'block', 10, (2, .7), col=(1, 1, 1.02)), lathe([(.075, .38), (.06, .6), (.05, 1.2), (.075, 1.24), (.05, 1.28), (.045, 2.12), (.10, 2.18), (.12, 2.24), (.001, 2.25)], 'metal', 10, (1, .6), col=(.42, .46, .5), gloss=.3)]
    M += [lathe([(.13, 2.25), (.20, 2.62)], 'paint', 6, col=(1.9, 1.5, .85), flag=2), lathe([(.30, 2.60), (.27, 2.66), (.10, 2.82), (.04, 2.86), (.05, 2.92), (.001, 2.97)], 'metal', 6, (2, .8), col=(.42, .46, .5), gloss=.3)]; M += [tube([(np.sin(a) * .135, 2.24, np.cos(a) * .135), (np.sin(a) * .21, 2.63, np.cos(a) * .21)], .014, 'metal', 5, col=(.4, .44, .48)) for a in np.arange(6) * 1.0472]; return join(M).move((x, 0, z)), (x, 2.45, z, 6.5, .16, grp)
def hedgehog(p):
    """睡着的刺猬"""
    r = np.random.default_rng(8); b = Sculpt(.006, 8); b.ell((0, .17, 0), (.30, .22, .24), .05); b.ell((.27, .10, 0), (.14, .10, .11), .06); b.cap((.34, .09, 0), (.43, .075, 0), .05, .022, .03); v, t = b.mesh(.022, 1500); n, _ = b.grad(v, .004); fc = v[:, 0] > .17; m = Mesh(v, t, n, None, 'cbark', 'cbark', flag=1, col=(1, 1, 1)); m.c = f32(np.where(fc[:, None], [[2.3, 1.95, 1.7]], [[1.0, .9, .8]])); L = [m, lathe([(.001, .02), (.018, .01), (.02, 0)], 'paint', 7, col=(.1, .1, .1), up=True).move(q=quat([0, 0, 1], -1.4)).move((.45, .08, 0))]
    for i in range(170): u = unit(r.normal(size=3)); u[1] = abs(u[1]); q = u * [.30, .22, .24] + [0, .17, 0]; 
    for i in range(190):
        u = unit(r.normal(size=3)); u[1] = abs(u[1]) * .9 + .05; u = unit(u)
        if u[0] > .62: continue
        q = u * [.29, .21, .23] + [0, .16, 0]; d = unit(u + [-.55, .1, 0]); L.append(tube([q, q + d * .06, q + d * .13], [.014, .010, .001], 'cbark', 4, col=np.array([1.7, 1.45, 1.2]) * (.7 + .6 * r.random()), cap=False))
    for s in (-1, 1): L.append(lathe([(.05, 0), (.045, .02), (.001, .035)], 'cbark', 8, col=(1.9, 1.5, 1.3)).move(q=euler(0, 0, -.9)).move((.20, .20, s * .09))); L.append(tube([(.33, .115, s * .062), (.36, .108, s * .058), (.385, .115, s * .048)], .006, 'paint', 4, col=(.12, .1, .1)))
    return join(L).move((p[0], 0, p[1]))
def path():
    r = np.random.default_rng(700); to = gridmesh(-27, 25, 83.2, 160, .27, lambda q: droom(q) < 7.5, 'litter', 'dirt', (1.10, 1.08, 1.0), 71); d = droom(to.q); n1 = noise(to.P3, .8, 3); n2 = noise(to.P3, 2.6, 2); raw = .52 - (d + .70 + n1 * .55 + n2 * .28 + noise(to.P3 + 31, 1.5, 2) * .30) * .80; to.w = f32(np.clip(raw, 0, 1)); mo = (d > .05) & (to.w < .02); mw = np.clip((noise(to.P3 + 9, .45, 3) - .02) * 2.6, 0, .9) * np.clip(-(.62 - (d + .25 + n1 * .30 + n2 * .1) * 1.6) * 1.8 - .1, 0, 1) * np.clip(-raw * 2.2 - .15, 0, 1); to.B[mo] = TI['moss']; to.w = np.where(mo, f32(mw), to.w); seamB(to); to.p[:, 1] = f32(n1 * .03 * np.clip(d, 0, 1) + np.clip(d - 1.2, 0, 4) * .10 + np.clip(d - .2, 0, 1.2) * .04 + noise(to.P3, .35, 2) * .25 * np.clip((d - 1.5) / 3, 0, 1) + .014); to.n = normals(to.p, to.t); to.n[to.n[:, 1] < 0] *= -1; to.c *= (1 + n1 * .08)[:, None]
    dc = np.min([dseg(q := to.q, END(a), END(b)) for a, b in ED], 0); rut = np.exp(-((dc - .46 - n1 * .10) / .17) ** 2) * np.clip(-d * 1.6, 0, 1) * np.clip(.75 + n2 * .8, .3, 1); to.p[:, 1] -= f32(rut * .035); to.c *= f32(1 - .34 * rut)[:, None]      # 路中间两道踩出来、压出来的浅沟，看得出路往哪走
    H = lambda x, z: float(np.clip(droom([[x, z]])[0] - 1.2, 0, 4) * .10) - .04; So, Le, La = [], [], []; T = []
    for i in range(9000):
        x, z = -27 + 52 * r.random(), 85 + 75 * r.random(); e = droom([[x, z]])[0]
        if e < 1.45 or e > 8.5 or len(T) > 175 or any((x - a) ** 2 + (z - b) ** 2 < (1.75 if e < 4 else 2.3) ** 2 for a, b in T): continue
        T.append((x, z)); h = 9 + 5 * r.random(); k = r.random()
        if e < 3.2 or k < .75: a, b = tallpine(r, h, .30 if e < 4.5 else .12, f32([1, 1, 1]) * (.85 + .3 * r.random()))
        else: a, b = oak(r, h * .8, (.7, .85, .8), dens=.8)
        rh = np.random.default_rng(int(abs(x * 97 + z * 31) * 10)); a, b = (htree(rh, h * 1.12, 'pin', near=e < 2.05) if e < 6.6 else htree(rh, h * (1.15 if k < .75 else .85), 'fir' if k < .75 else 'oak')), EMPTY()    # 通用树：路边用下半截光杆的松树，不挡镜头
        q = quat([0, 1, 0], r.random() * 6); So.append(a.move(q=q).move((x, H(x, z), z))); Le.append(b.move(q=q).move((x, H(x, z), z)))
        if False:   # 树脚的根（通用树自带板根）
            w0 = r.random(); rq = np.random.default_rng(int(abs(x * 97 + z * 31)))
            for j in range(6):
                w = w0 + j * 1.047 + rq.normal() * .16; k = .8 + .5 * rq.random(); b = w + rq.choice([-1, 1]) * (.2 + .3 * rq.random()); y0 = H(x, z); g_ = lambda a_, d_: (x + np.sin(a_) * h * d_, z + np.cos(a_) * h * d_); p0, p1, p2, p3 = g_(w, .012), g_(w, .036), g_(w, .062 * k), g_(b, .125 * k)
                So.append(tube(spline([(p0[0], y0 + h * .15 * k, p0[1]), (p1[0], y0 + h * .045, p1[1]), (p2[0], y0 + h * .010, p2[1]), (p3[0], y0 - .14, p3[1])], 10)[0], np.r_[h * .020, np.linspace(h * .027, h * .007, 9)], 'bark', 7, (1, .5), (.78, .72, .66)))
    print('树', len(T)); free = lambda x, z, g: all((x - a) ** 2 + (z - b) ** 2 > g * g for a, b in T); lp = [np.array(TRAIL[n][0]) + LOFF[i] for i, n in enumerate(LEGL)]; n = 0
    for i in range(6000):
        x, z = -25 + 48 * r.random(), 85 + 74 * r.random(); e = droom([[x, z]])[0]
        if e < .32 or e > 3.2 or not free(x, z, .55) or n > 300 or min(np.hypot(x - a, z - b) for a, b in lp) < .7: continue
        n += 1; k = r.random(); y = H(x, z) if e > 1.2 else -.02
        if k < .30: Le.append(bush(r, (x, y, z), .32 + .34 * r.random() * min(1, e), 6, (.82, .95, .9), dense=.8))
        elif k < .62: q = np.array([[x, z]]) + r.normal(size=(2, 2)) * .2; Le.append(tufts(r, q, (.45, .75), 7, (.95, 1.08, .95), 71, y - .02, planes=3))
        elif k < .80: s = .22 + .42 * r.random() ** 1.6; So.append(hrock(7000 + n, (s * 1.25, s * .85, s)).move((x, y - .08 + s * .08, z), quat([0, 1, 0], r.random() * 6)))
        elif k < .90: So += [mush(r, (x + r.normal() * .12, y, z + r.normal() * .12), .10 + .09 * r.random(), [(1.15, .32, .24), (1.2, .85, .5)][int(r.random() < .5)]) for _ in range(3)]
        else: b, l = bell(r, x, z, y, .6 + .3 * r.random(), 13, r.random() * 6, .9); So.append(b); La.append((*l[:3], .9, .07, 13))
    q = np.stack([-25 + 48 * r.random(16000), 85 + 74 * r.random(16000)], 1); e = droom(q); q = q[(e > .06) & (e < 3.2) & (r.random(len(q)) < np.clip(1.15 - e * .3, .2, 1))]; q = q[noise(np.c_[q[:, 0], 0 * q[:, 0], q[:, 1]], .5, 2) > -.35]; Le.append(tufts(r, q, (.14, .30), 8, (1.0, 1.1, 1.05), 71))
    n = 0
    for i in range(6000):    # 路边一堆堆的石子：大中小三档，路中间不放
        x, z = -20 + 40 * r.random(), 88 + 70 * r.random(); e = droom([[x, z]])[0]
        if n > 74 or abs(e - .12) > .22 or r.random() < .5: continue
        n += 1; w = r.random() * 6.28
        So += pebbles(r, [(x, z)])
    # 路两边中景：倒下的老树干（长着青苔和蘑菇）、树桩、大蕨丛，雾里也有东西看
    rw = np.random.default_rng(731); put = []
    for i in range(9000):
        x, z = -22 + 44 * rw.random(), 87 + 70 * rw.random(); e = droom([[x, z]])[0]
        if len(put) > 46 or e < .75 or e > 2.7 or not free(x, z, .95) or any((x - a) ** 2 + (z - b) ** 2 < 2.6 ** 2 for a, b in put) or min(np.hypot(x - a, z - b) for a, b in lp) < 1.5: continue
        put.append((x, z)); k = len(put) % 4; y = H(x, z)
        if k == 0:   # 倒木
            L1 = 2.0 + 1.4 * rw.random(); w = rw.random() * 6.28; d = np.array([np.sin(w), 0, np.cos(w)]) * L1 / 2; R1 = .20 + .10 * rw.random(); c = np.array([x, y + R1 * .62, z]); lg = tube(spline([c - d, c + [0, .05, 0], c + d], 9)[0], R1 * (1 + .10 * np.sin(np.arange(9) * 1.7)), 'bark', 12, (3, .5), (1.0, .92, .82)); lg.B[:] = TI['moss']; lg.w = f32(np.clip(lg.n[:, 1] * 1.5 + noise(lg.p, 1.8, 2) * .8 - .35, 0, 1)); So += [lg, *[lathe([(.001, .004), (R1 * .55, .004), (R1 * .62, .0), (R1 * .92, -.01)], 'wood', 12, col=(1.35, 1.12, .82)).move(q=quat([1, 0, 0], np.pi / 2)).move(q=quat([0, 1, 0], w + (0 if s > 0 else np.pi))).move(c + d * s * 1.005) for s in (-1, 1)]]
            So += [mush(rw, tuple(c + d * (.3 + .3 * j) * rw.choice([-1, 1]) + [0, R1 * .92, 0]), .09 + .05 * rw.random(), (1.2, .85, .5)) for j in range(3)]
        elif k == 1:   # 树桩
            s = .30 + .14 * rw.random(); So += [lathe([(s * 1.5, -.12), (s * 1.12, .10), (s * .98, .30), (s, .48), (s * .93, .50)], 'bark', 14, (3, .6), col=(1.0, .92, .82)).move((x, y, z)), lathe([(s * .95, .495), (s * .5, .50), (.001, .50)], 'wood', 14, col=(1.4, 1.15, .84)).move((x, y, z))]; So += [mush(rw, (x + np.sin(a) * s * 1.35, y, z + np.cos(a) * s * 1.35), .11 + .06 * rw.random()) for a in (rw.random() * 6, 2 + rw.random() * 3)]
        else: Le += [hfern(rw, (x + rw.normal() * .3, y - .02, z + rw.normal() * .3), 1.0 + .5 * rw.random()) for _ in range(3)] + ([bush(rw, (x + .5, y, z + .3), .42, 6, (.9, 1.05, .95), dense=.9)] if k == 3 else [])
    rq = np.random.default_rng(771); nb = 0      # 小灯花：每一段路（岔路、死路也一样，不透露该走哪边）两侧轮着排，由近到远一串
    for a, b in ED:
        A_, B_ = END(a), END(b); ln = float(np.hypot(*(B_ - A_))); u_ = (B_ - A_) / ln; n_ = np.array([-u_[1], u_[0]])
        for k, t_ in enumerate(np.arange(.9, ln - .4, 2.2)):
            s_ = 1 if k % 2 else -1
            for off in (1.45, 1.8, 2.2, 2.7, 3.2, 3.7, 4.2):
                p = A_ + u_ * t_ + n_ * s_ * off; e = droom([p])[0]
                if .12 < e < .9 and free(p[0], p[1], .55) and min(np.hypot(*(p - c)) for c in lp) > .8: m, l = bell(rq, p[0], p[1], 0, .62 + .22 * rq.random(), 13, float(np.arctan2(-n_[0] * s_, -n_[1] * s_)), 1.0); So.append(m); La.append((l[0], l[1] + .06, l[2], 2.3, .09, 13)); nb += 1; break
    print('灯花', nb)
    for i, p in enumerate(lp): m, l = lamppost(p, 9 + i); So.append(m); La.append(l); So.append(hrock(7500 + i, (.4, .26, .34)).move((p[0] - .35, -.1, p[1] - .3)))
    # 死路上的小东西
    x, z = TRAIL[3][0]; So += [trough((x + .6, z - 2.9), (x + .6, z - .9), .62, .34, 'block', (.95, 1, 1.05)), trough((x + .75, z - .7), (x + 1.35, z - .15), .6, .22, 'block', (.95, 1, 1.05)), hrock(7601, (.4, .3, .35)).move((x + .2, -.05, z - .55)), hrock(7602, (.3, .22, .3)).move((x + 1.3, -.05, z + .3)), hrock(7603, (.6, .5, .5)).move((x + .7, -.1, z - 3.1))]
    x, z = TRAIL[6][0]; So.append(hedgehog((x - .5, z - .8))); Le.append(bush(r, (x - 1.25, 0, z - 1.4), .5, 7)); x, z = TRAIL[9][0]; So += [mush(r, (x + np.sin(a) * 1.15, 0, z + np.cos(a) * 1.15), .20 + .06 * r.random()) for a in np.arange(11) / 11 * 6.283]
    q = np.stack([-22 + 44 * r.random(9000), 86 + 72 * r.random(9000)], 1); e = droom(q); Le.append(litter(r, q[(e > -.6) & (e < .7) & (r.random(len(q)) < np.clip(.75 + e * 1.3, .06, .9))][:620], (.10, .24)))
    q = np.stack([-22 + 44 * r.random(16000), 86 + 72 * r.random(16000)], 1); e = droom(q); k = (e < -.1) & (noise(np.c_[q[:, 0], 0 * q[:, 0] + 3, q[:, 1]], .55, 3) + .25 * r.normal(size=len(q)) > .12) & (r.random(len(q)) < .5); Le.append(litter(r, q[k][:520], (.09, .20), .034)); n = 0
    for i in range(4000):   # 从路边拱过来的树根：一半埋在土里
        x, z = -20 + 40 * r.random(), 88 + 68 * r.random(); e = droom([[x, z]])[0]
        if n > 26 or abs(e - .1) > .15: continue
        h = 1e-2; gd = np.array([droom([[x + h, z]])[0] - e, droom([[x, z + h]])[0] - e]) / h; gd = -gd / (np.hypot(*gd) + 1e-6); sd = np.array([-gd[1], gd[0]]); L1 = 1.1 + 1.3 * r.random(); w = r.random() * 6; p = [np.array([x, z]) + gd * L1 * (t - .35) + sd * (.16 * np.sin(t * 5 + w) + .10 * r.normal()) for t in np.linspace(0, 1, 7)]; s = .035 + .035 * r.random(); n += 1
        So.append(tube(spline([(a, .004 + .018 * np.sin(j * 2.1 + w) - .05 * max(0, j - 4.5), b) for j, (a, b) in enumerate(p)], 14)[0], np.linspace(s, s * .25, 14), 'bark', 6, (1, .5), (1.0, .92, .80)))
        if r.random() < .7: j = 3; o = p[j]; d2 = gd * .7 + sd * r.choice([-1, 1]) * .8; So.append(tube(spline([(o[0], .0, o[1]), *(((o + d2 * L1 * t)[0], .012 - .03 * t, (o + d2 * L1 * t)[1]) for t in (.15, .32, .46))], 8)[0], np.linspace(s * .6, s * .15, 8), 'bark', 5, (1, .5), (1.0, .92, .80)))
    L = LEAFY(Le); G = GRASS(Le); LP = [(3.39, .77, 81.53, 1.6, .07, 31), (8.95, .70, 78.3, 1.6, .07, 31), (-9.29, .73, 78.64, 1.6, .07, 31), (-3.07, .58, 80.93, 1.6, .07, 31)]; bake([to, *So, L], [*La, *LP], free=[G], rays=72, up=1.15);      # LP：坑边靠北的四盏（位置见 pit），也要照到这一块地，不然接缝处一刀切暗
    L = join([L, sit(G)]); so = join(So); print('路', len(so.t), len(L.t)); save('path', dict(ground=trim(to), solid=so, leaf=L, lamps=La))
def leafseat(i):
    """叶子形的石座：一整块厚石板切成叶子的样子，叶脉嵌在面上，会亮"""
    r = np.random.default_rng(900 + i); S = Sculpt(.012, 2.4, 3); a = np.linspace(0, 6.283, 17)[:-1]; wd = lambda t: (np.sin(np.pi * np.clip(t * .97 + .015, 0, 1) ** .82) ** .85) * .74; t = (1 - np.cos(np.linspace(0, np.pi, 10))) / 2; z = -1.0 + 2.1 * t; O = np.r_[np.c_[wd(t), z], np.c_[-wd(t), z][::-1][1:-1]]; c = O.mean(0); A, B = O, np.roll(O, -1, 0); e = B - A; ln = np.hypot(*e.T); k = ln > .05; A, B, e, ln = A[k], B[k], e[k], ln[k]; n = np.stack([e[:, 1], -e[:, 0]], 1) / ln[:, None]; n *= np.sign(((A + B) / 2 - c) @ np.eye(2) * n).sum(1, keepdims=True).clip(-1, 1); of = ((A - c) * n).sum(1); pl = [[nx * .985, -.17, nz * .985, d] for (nx, nz), d in zip(n, of)] + [[r.normal() * .02, 1, r.normal() * .02, .20], [0, -1, 0, .5]]
    S.hull((c[0], .18, c[1]), (1, 1, 1), pl, bev=.045, k=.02)
    for _ in range(3): b = r.random() * 6.283; S.box((np.sin(b) * .8, .1, np.cos(b) * 1.0), (.5, .5, .012), .001, .03, euler(r.normal() * .2, b + r.normal() * .4, r.normal() * .2), op=1)
    def drop(x, z):
        """这一点石面多高：从上往下走到表面"""
        q = f32([[x, .8, z]])
        for _ in range(14): q[0, 1] -= S.d(q)[0][0] * .9
        return float(q[0, 1])
    bz = lambda a, m, b, n: np.array([(1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(m) + t * t * np.array(b) for t in np.linspace(0, 1, n)]); V2 = [(bz((0, -.88), (.03, 0), (0, .86), 13), .050, .030)]
    for k in range(4):
        for s in (-1, 1): z0 = -.62 + k * .33; V2.append((bz((s * .035, z0), (s * (.26 - .04 * k), z0 + .10), (s * (.48 - .075 * k), z0 + .33), 8), .036, .020))
    V2 = [(np.array([[x, drop(x, z), z] for x, z in p]), g0, g1) for p, g0, g1 in V2]
    for p, g0, g1 in V2: g = np.linspace(g0, g1, len(p)); [S.cap(p[q] + [0, .004, 0], p[q + 1] + [0, .004, 0], g[q], g[q + 1], .010, 1) for q in range(len(p) - 1)]
    v, t2 = S.mesh(.025, 6600); m = paint_rock(S, v, t2, f32([1.10, 1.10, 1.04]) * (.92 + .16 * r.random()), .0, .05, i, scale=.7); m.w = f32(np.clip(np.clip(noise(v + i * 5, 1.1, 3) * 1.1 - .10 + np.clip(np.abs(v[:, 0]) - .42, 0, 1) * 1.1, 0, 1) * (m.n[:, 1] > .5) * 1.5, 0, .95)); L = [m]
    for p, g0, g1 in V2: g = np.linspace(g0, g1, len(p)); L.append(tube(p - np.stack([0 * g, g * .58, 0 * g], 1), g * .92, 'paint', 7, flat=.34, col=(1.7, 1.25, .62), flag=2))
    return join(L)
def gshade(ms, nolit):
    """有树和没树两次烘焙的比值，存进光泽那一栏"""
    for m, a in zip(ms, nolit): m.g = np.where(m.flag >= 20, m.g, f32(np.clip((m.lit[:, 2] + .012) / (a[:, 2] + .012), 0, 1))); m.g2 = m.lit[:, 0] / np.maximum(a[:, 0], .02); m.lit = a
def pit():
    r = np.random.default_rng(800); T0 = tree(); at0 = np.array([PIT[0], 0, PIT[1]]); rp = lambda q: np.hypot(*(q - PIT).T); inb = lambda q: np.maximum(np.abs(q[:, 0]) - 18, np.maximum(42 - q[:, 1], q[:, 1] - 84))
    to = gridmesh(-34, 34, 28, 88, .30, lambda q: (rp(q) > 5.6) & ((droom(q) > .2) | (q[:, 1] < 84.6)), 'turf', 'dirt', (1.0, 1.0, .9), 81); q = to.q; d = rp(q); n1 = noise(to.P3, .8, 3); n2 = noise(to.P3, 2.6, 2); ringp = np.clip(1 - np.abs(d - 8.2 - n1 * .3) / 1.0, 0, 1) * .75; way = np.clip(.8 - dseg(q, (0, 85), (0, 70)) + n1 * .3, 0, 1); way2 = np.clip(.6 - dseg(q, (0, 54), (0, 47)) + n1 * .3, 0, 1); rim = np.clip(1 - (d - 6) / .75 - n1 * .3, 0, 1); to.w = f32(np.clip(np.maximum.reduce([ringp, way, way2, rim * 1.2, np.clip((noise(to.P3, .33, 3) - .5) * 2, 0, .6)]), 0, 1)); out = np.clip(inb(q), 0, None); to.p[:, 1] = f32(n1 * .024 * np.clip((d - 7) / 1, 0, 1) + .012 - .004 * to.w + rim * .10 * (d > 6.1) - np.clip(6.2 - d, 0, 1) * .5 + np.clip(out - 1.2, 0, 30) ** 1.25 * .13 * (.7 + .5 * noise(to.P3, .12, 2))); to.n = normals(to.p, to.t); to.n[to.n[:, 1] < 0] *= -1; HH = lambda x, z: groundy(x, z)
    So, Le, La = [], [], []; pr = [(6.35, .05), (6.05, -.02), (5.86, -.42), (5.52, -.58), (5.46, -1.42), (5.06, -1.62), (4.96, -2.55), (4.42, -2.78), (4.26, -3.7), (3.3, -4.0), (2.2, -4.5), (1.2, -4.75), (.01, -4.8)]; hb = []; ns, nn = 84, len(pr) * 3 - 2; u = np.linspace(0, len(pr) - 1, nn); PR = np.array(pr); R0 = np.interp(u, np.arange(len(pr)), PR[:, 0]); Y0 = np.interp(u, np.arange(len(pr)), PR[:, 1]); a = np.linspace(0, 6.283185, ns + 1); V = np.stack([np.sin(a)[None] * R0[:, None], np.repeat(Y0[:, None], ns + 1, 1), np.cos(a)[None] * R0[:, None]], -1).reshape(-1, 3); nz = noise(V, .9, 3); V2 = V.copy(); rr = np.hypot(V[:, 0], V[:, 2]); k = np.clip((6.0 - rr) / .5, 0, 1); V2[:, 0] += V[:, 0] / (rr + .1) * nz * .42 * k; V2[:, 2] += V[:, 2] / (rr + .1) * nz * .42 * k; V2[:, 1] += nz * .22 * k; bowl = Mesh(V2 + at0, grid(nn, ns + 1), None, None, 'dirt', 'rock', flag=1, col=(.86, .8, .74)); 
    if bowl.n[:, 1].mean() < 0: bowl.t = bowl.t[:, ::-1]; bowl.n = -bowl.n
    # 坑沿：一圈厚厚的草皮土卷，粗细高低不一，盖住薄边（原来看不出土层有多厚）
    rl = np.random.default_rng(4401); aw = np.linspace(0, 6.283185, 97); qn = np.stack([np.sin(aw) * 3, 0 * aw, np.cos(aw) * 3], 1); wv = noise(qn, .8, 3); wv[-1] = wv[0]; lr = f32(.15 + .08 * noise(qn + 7, 1.3, 2)); lr[-1] = lr[0]; lip = tube(np.stack([np.sin(aw) * (6.02 + wv * .26), -.10 + wv * .05, np.cos(aw) * (6.02 + wv * .26)], 1) + at0, lr, 'dirt', 9, (1, .5), (.92, .86, .80), cap=False)
    lip.B[:] = TI['turf']; lip.flag[:] = 1; lip.w = f32(np.clip(lip.n[:, 1] * 1.3 - .32 + noise(lip.p, 1.6, 3) * .7, 0, 1)); So.append(lip)
    bl_ = rl.random(90) * 6.283; bd_ = 6.12 + rl.normal(size=90) * .12; Le.append(tufts(rl, PIT + np.stack([np.sin(bl_) * bd_, np.cos(bl_) * bd_], 1), (.14, .34), 8, (1.3, 1.25, 1.05), 81, .06))
    bowl.w = f32(np.clip((noise(V, .7, 3) - .25) * 2. + 1.25 * np.clip(1 - np.abs(bowl.n[:, 1]) * 1.35, 0, 1), 0, 1)); So.append(bowl)
    for i in range(44):    # 扯断的根，从坑壁上支出来
        w = r.random() * 6.283; y = -.30 - 3.1 * r.random() ** 1.4; R1 = float(np.interp(y, PR[::-1, 1], PR[::-1, 0])); o = np.array([np.sin(w), 0, np.cos(w)]); p = [o * (R1 + .3) + [0, y, 0], o * (R1 - .5) + [0, y - .05 + r.normal() * .1, 0], o * (R1 - 1.1 - .6 * r.random()) + [r.normal() * .3, y - .3 - .5 * r.random(), r.normal() * .3]]; s = .06 + .17 * r.random() ** 1.6; So.append(tube(spline(p, 8)[0] + at0, np.linspace(s, s * .35, 8), 'bark', 7, (1, .5), (1.0, .9, .78)))
    for i in range(30): w = r.random() * 6.283; R1 = 3.0 + 2.6 * r.random(); y = np.interp(R1, PR[::-1, 0], PR[::-1, 1]); s = (.18 + .4 * r.random()) * (.45 if R1 > 4.7 else 1); So.append(hrock(8000 + i, (s * 1.2, s, s)).move(at0 + [np.sin(w) * R1, y - .1, np.cos(w) * R1], euler(r.normal() * .4, r.random() * 6, r.normal() * .4)))
    for i in range(30): w = (i + r.random() * .8) / 30 * 6.283 + .22 * np.sin(i * 2.3); s = (.13 + .52 * r.random() ** 2.2) * (1.15 if i % 5 == 0 else .82); fl_ = np.clip((s - .22) / .3, 0, 1); So.append(hrock(8100 + i, (s * (1.3 + .25 * fl_), s * (.8 - .36 * fl_), s * (1 + .1 * fl_))).move(at0 + [np.sin(w) * 6.12, .02 - s * .16, np.cos(w) * 6.12], quat([0, 1, 0], r.random() * 6)))
    for m in So[-60:]:      # 坑沿上高出来的石头一律压矮：从平时的镜头看过去，不许挡住坑口
        k_ = np.hypot(*(m.p[:, [0, 2]].mean(0) - PIT)); hi, lo = float(m.p[:, 1].max()), float(m.p[:, 1].min())
        if k_ > 4.6 and hi > .24: m.p[:, 1] = f32(lo + (m.p[:, 1] - lo) * (.24 - lo) / (hi - lo)); m.n = normals(m.p, m.t)
    rb_ = np.random.default_rng(4403)      # 两侧和后面（从平时的镜头看过去是远的那一边）压几块带苔的大石头，坑口才有厚度；朝镜头这一边照旧压矮、留空
    for w in np.radians([97, 124, 150, 176, 203, 230, 258]):
        s = .64 + .30 * rb_.random(); w += rb_.normal() * .06; m = hrock(8700 + int(w * 100), (s * 1.45, s * .8, s * 1.1), near=False).move(at0 + [np.sin(w) * 6.12, -.30 * s, np.cos(w) * 6.12], quat([0, 1, 0], rb_.random() * 6)); m.p[:, 1] = np.minimum(m.p[:, 1], at0[1] + .2) + np.maximum(m.p[:, 1] - at0[1] - .2, 0) * .72
        g_ = np.clip((m.n[:, 1] - .35) * 2.2, 0, 1)[:, None]; m.c[:, :3] = m.c[:, :3] * (f32([.74, .76, .78]) * (1 - g_) + f32([.56, .84, .42]) * g_); So.append(m)
    seats = []
    for i in range(8): w = np.radians(22.5 + 45 * i); p = PIT + RING_R * np.array([np.sin(w), np.cos(w)]); m = leafseat(i).move(q=quat([0, 1, 0], float(np.arctan2(PIT[0] - p[0], PIT[1] - p[1]) + np.pi))).move((p[0], 0, p[1])); seats.append(m)
    for i in (0, 3, 5): w = np.radians(30 + 45 * i); p = PIT + 9.15 * np.array([np.sin(w), np.cos(w)]); b, l = bell(rl, p[0], p[1], 0, .62, 31, w + 3.6, 1.0); So.append(b); La.append((*l[:3], 1.5, .10, 31))      # 石座旁边再长一株灯花，光落在石面的叶脉上
    # 石碑、笔记石、放掌机的石头
    st = join([stone_slab(820, 1.15, 1.85, .40, (1.05, 1.05, 1.0), .9, rec=(1.18, .32)), poly(sym(0, .26), .14, .172, (1.7, 1.45, .85)).move((0, 1.18, 0)), *[rbox(.62 - .1 * (k % 2), .035, .03, .008, 'rock', (.35, .35, .36), k).move((0, .84 - k * .12, .185)) for k in range(4)]]); st.flag[(st.flag == 16)] = 2; So.append(st.move(q=quat([0, 1, 0], -.5 + 0)).move((6.5, 0, 76))); So.append(rock(830, (.72, .52, .56), .8, tris=1300).move((0, -.02, 51.2))); So.append(lathe([(.72, -.1), (.68, .08), (.56, .16), (.52, .56), (.62, .66), (.60, .75), (.001, .75)], 'rock', 14, (3, .7), col=(1.08, 1.08, 1.02)).move((9.6, 0, 46.6)))
    # 水渠：从涵洞里出来，到坑边断了
    So += [trough((-6, 79.4), (-6, 87.4), 1.7, .36, 'block', (.95, 1, 1.05)), *[hrock(840 + i, s).move(p) for i, (s, p) in enumerate((((.5, .35, .4), (-6.6, -.05, 79.1)), ((.4, .28, .35), (-5.3, -.05, 79.0)), ((.9, .8, .7), (-7.2, -.1, 88.2)), ((.8, .7, .7), (-4.8, -.1, 88.3)), ((1.1, .6, .7), (-6.0, .55, 88.6))))]]
    # 四周的树：近处阔叶，后面一层层松树
    T = []
    for i in range(6000):
        x, z = -46 + 92 * r.random(), 14 + 82 * r.random(); o = max(abs(x) - 18, 42 - z, z - 84)
        if o < 1.6 or o > 24 or len(T) > 150 or (z > 80 and droom([[x, z]])[0] < 3) or (z < 42 and abs(x) < 7.5 and z > 26): continue
        if any((x - a) ** 2 + (z - b) ** 2 < (3.1 if o < 6 else 3.6) ** 2 for a, b in T): continue
        T.append((x, z)); h = (6.5 + 3.5 * r.random()) * (1 + o * .02)
        ok_ = r.random() < (.74 if o < 9 else .35)
        if ok_: a, b = oak(r, h, f32([1.0, 1.02, .92]) * (.86 + .26 * r.random()) * ([1.12, 1.05, .8] if r.random() < .3 else [1, 1, 1]), dens=1. if o < 9 else .6, sz=1. if o < 9 else 1.3)
        else: a, b = tallpine(r, h * 1.35, .08, f32([1, 1, 1]) * (.9 + .25 * r.random()))
        rh = np.random.default_rng(int(abs(x * 97 + z * 31) * 10)); a, b = htree(rh, h * (1.06 if ok_ else 1.38), 'oak' if ok_ else 'fir', near=o < 3.7), EMPTY()
        w = quat([0, 1, 0], r.random() * 6); So.append(a.move(q=w).move((x, HH(x, z), z))); Le.append(b.move(q=w).move((x, HH(x, z), z)))
    print('树', len(T)); n = 0
    for i in range(26): x, z = -7 + 14 * r.random(), 29 + 11 * r.random(); y = float(HH(x, z)); ((Le if i not in (5, 10, 15, 18, 22) else []).append(bush(r, (x, y - .05, z), .40 + .35 * r.random(), [6, 0, 7][i % 3], (1.05, 1.08, .92))) if i % 4 else So.append(hrock(8600 + i, (.5 + .3 * r.random(), .34, .42), .9, tris=420, cracks=1).move((x, y - .08, z), quat([0, 1, 0], r.random() * 6))))
    for i in range(3000):
        w = r.random(); x, z = [(-18 - r.random() * 2, 42 + 42 * r.random()), (18 + r.random() * 2, 42 + 42 * r.random()), (-18 + 36 * r.random(), 42 - r.random() * 2), (-18 + 36 * r.random(), 84 + r.random() * 1.4)][int(w * 4)]
        if n > 120 or (z > 83 and abs(x) < 2.6) or (z > 83 and -8 < x < -4) or any((x - a) ** 2 + (z - b) ** 2 < .5 for a, b in T): continue
        n += 1; k = r.random()
        if k < .55: Le.append(bush(r, (x, -.05, z), .42 + .4 * r.random(), [6, 6, 0][int(r.integers(3))], (1.05, 1.08, .92)))
        elif k < .78: Le.append(tufts(r, np.array([[x, z]]) + r.normal(size=(3, 2)) * .3, (.5, .8), 7, (1.1, 1.15, .95), 81, -.05, planes=3))
        else: s = .3 + .5 * r.random() ** 1.5; So.append(hrock(8300 + n, (s * 1.3, s * .8, s)).move((x, -.08, z), quat([0, 1, 0], r.random() * 6)))
    for i in range(16): w = i / 16 * 6.283 + .2; p = PIT + np.array([np.sin(w), np.cos(w)]) * [16.6, 19.6]; b, l = bell(r, p[0], p[1], 0, .85 + .3 * r.random(), 31, r.random() * 6, 1.05); So.append(b); La.append((*l[:3], 1.6, .07, 31))
    for i in range(8): w = np.radians(45 * i); p = PIT + (RING_R + 1.9) * np.array([np.sin(w), np.cos(w)]); b, l = bell(r, p[0], p[1], 0, .8 + .25 * r.random(), 31, w + 3.14 + r.normal() * .4, 1.0); So.append(b) if i not in (0, 4) else None; La.append((*l[:3], 1.7, .07, 31)) if i not in (0, 4) else None
    So += pebbles(r, [PIT + np.array([np.sin(b), np.cos(b)]) * (7.15 if k % 2 else 9.35) for k, b in enumerate(np.arange(15) * .419 + r.random(15) * .2)])
    ok = lambda q: (rp(q) > 6.7) & (np.min([np.hypot(*(q - (PIT + RING_R * np.array([np.sin(np.radians(22.5 + 45 * i)), np.cos(np.radians(22.5 + 45 * i))]))).T) for i in range(8)], 0) > 1.05) & (dseg(q, (0, 85), (0, 70)) > .75) & (np.abs(rp(q) - 8.2) > .55) & (dseg(q, (-6, 79.3), (-6, 90)) > 1.) & (inb(q) < 5); q = np.stack([-23 + 46 * r.random(31000), 37 + 49 * r.random(31000)], 1); q = patchy(q[ok(q)], 81, .30, -.42, .55); Le.append(tufts(r, q, (.15, .38), 8, (1.36, 1.3, 1.1), 81)); q = np.stack([-20 + 40 * r.random(3600), 40 + 45 * r.random(3600)], 1); q = q[ok(q) & (noise(np.c_[q[:, 0], 0 * q[:, 0], q[:, 1]], .3, 2) > .0)]; Le.append(meadow(r, q, 81, f=.13)); q = np.stack([-20 + 40 * r.random(700), 40 + 45 * r.random(700)], 1); q = q[ok(q) & (noise(np.c_[q[:, 0], 0 * q[:, 0] + 5, q[:, 1]], .25, 2) > .2)]; Le.append(tufts(r, q, (.45, .7), 9, (1.3, 1.25, 1.1), 81))
    q = np.stack([-20 + 40 * r.random(5200), 40 + 45 * r.random(5200)], 1); d = rp(q); e = np.maximum(np.abs(q[:, 0]) - 11, np.maximum(49 - q[:, 1], q[:, 1] - 76)); k = (d > 6.6) & (inb(q) < 2.5) & (r.random(len(q)) < np.clip(.10 + .5 * (np.abs(d - 8.2) < 1.3) * .5 + np.clip(e / 6, 0, .8), 0, 1)); Le.append(litter(r, q[k][:1500], (.10, .24)))
    sm = join(seats); L = LEAFY(Le); G = GRASS(Le); so = join(So); tk, cr = T0['trunk'].copy().move(at0), T0['crown'].copy().move(at0); bake([to, so, sm, L], La, free=[G], rays=72); n0 = [m.lit.copy() for m in (to, so, sm, L, G)]; bake([to, so, sm, L], La, [tk, cr], free=[G], rays=48); gshade([to, so, sm, L, G], n0); L = join([L, sit(G)]); k = 0
    for i in range(8): e = len(seats[i].p); s = np.arange(k, k + e); sm.lit[s, 3] = np.where(sm.flag[s] == 2, 23 + i, 31); k += e
    so.lit[so.flag == 2, 3] = 31
    # 大树底下的土坨和根（树在天上时看得见），垂下来的根（一米长一根，游戏里拉长）
    S = Sculpt(.14, .7, 3); S.hull((0, -1.0, 0), (5.3, 1.3, 5.3), rockplanes(r, 8, 14, .85), bev=.3, k=.3); S.hull((0, -2.4, 0), (3.6, 1.6, 3.6), rockplanes(r, 6, 10, .85), bev=.3, k=.4); [S.hull((np.sin(w) * 3.6, -1.5 - r.random(), np.cos(w) * 3.6), (1.2, 1.1, 1.2), rockplanes(r), bev=.12, k=.2) for w in np.arange(9) * .698]; S.box((0, 5, 0), (9, 5.02, 9), .001, .06, op=1); v, t = S.mesh(.14, 9000); cl = paint_rock(S, v, t, (.92, .84, .74), .5, .2, 5, 'dirt', 'rock', scale=2); cl.w = f32(np.clip((noise(v, .5, 3)) * 2, 0, .8)); gr = disc(6.25, .0, 22, 72, 'dirt', flag=1, col=(.80, .72, .62)); gr.B[:] = TI['turf']; gr.w = f32(np.clip((noise(gr.p, .6, 3) + .25) * 2, 0, 1)); gy = lambda x, z: -.03 + .11 * np.clip(1 - np.hypot(x, z) / 5.7, 0, 1) + noise(np.stack([x, 0 * x, z], 1), 1.1, 2) * .05 - np.clip(np.hypot(x, z) - 5.7, 0, 1) ** 1.5 * .55; gr.p[:, 1] = gy(gr.p[:, 0], gr.p[:, 2]); gr.n = normals(gr.p, gr.t); gr.n[gr.n[:, 1] < 0] *= -1; C = [cl, gr]
    for i in range(30): w = r.random() * 6.283; R1 = 1.2 + 3.4 * r.random(); y = -1.5 - 1.6 * (1 - R1 / 5); o = np.array([np.sin(w), 0, np.cos(w)]); L1 = 1.5 + 3 * r.random(); s = .10 + .14 * r.random(); C.append(tube(spline([o * R1 + [0, y + .6, 0], o * (R1 * 1.05) + [0, y - L1 * .4, 0], o * R1 * (.9 + .3 * r.random()) + [r.normal() * .4, y - L1, r.normal() * .4]], 10)[0], np.linspace(s, s * .15, 10), 'bark', 7, (1, .5), (1.05, .95, .85)))
    rg = np.random.default_rng(97); a = rg.random(5200) * 6.283; d = 2.7 + 3.1 * np.sqrt(rg.random(5200)); q = np.stack([np.sin(a) * d, np.cos(a) * d], 1); q = q[noise(np.c_[q[:, 0], 0 * q[:, 0], q[:, 1]], .6, 3) > -.12]; T1 = T0['trunk'].p; from scipy.spatial import cKDTree; low_ = T1[(T1[:, 1] > .10) & (T1[:, 1] < 1.0)]; dd, _ = cKDTree(low_[:, [0, 2]]).query(q); q = q[dd > .10]; dd = dd[dd > .10]
    TF = [tufts(rg, q[:1500], (.13, .30), 8, (1.36, 1.3, 1.1), 81), meadow(rg, q[1500:1730], 83, kinds=(16, 17, 18, 19, 21, 10), f=.5, mixed=.35, k=.78), tufts(rg, q[1840:][dd[1840:] < .32][:60], (.32, .52), 7, (1.05, 1.15, .95), 81, planes=3)]; TG = join([m for m in TF if m is not None]); TG.p0 = np.concatenate([m.p0 for m in TF if m is not None]); lift_ = f32(gy(TG.p0[:, 0], TG.p0[:, 2])); TG.p0[:, 1] += lift_ + .02; TG.p[:, 1] += np.maximum(lift_, 0)
    for x, z in q[1900:][dd[1900:] < .30][:7]: C += [mush(rg, (x + rg.normal() * .10, float(gy(np.array([x]), np.array([z]))[0]) - .02, z + rg.normal() * .10), .09 + .08 * rg.random(), [(1.15, .32, .24), (1.2, .85, .5)][int(rg.random() < .5)]) for _ in range(3)]
    for m in pebbles(rg, q[2100:2112]): m.p[:, 1] += f32(gy(m.p[:, 0], m.p[:, 2])); C.append(m)
    cl = join(C); bake([cl], (), [T0['trunk'].copy(), T0['crown'].copy()], free=[TG], rays=64); TG = sit(TG); hr = join([tube(np.stack([np.cos(np.linspace(0, 9, 24) + ph) * .055, np.linspace(-.5, .5, 24), np.sin(np.linspace(0, 9, 24) + ph) * .055], 1), np.r_[.004, .035, np.linspace(.055, .115, 22)] * k, 'bark', 7, (1, 36), (2.3, 2.05, 1.7)) for ph, k in ((0, 1), (2.1, .8), (4.2, .7))]); bake([hr], (), (), rays=48)
    # 垂到地面的大树根：几股拧在一起，旁边岔出细根，越往下越细（按 18 米做好，再压成 1 米高存起来，游戏里按长短拉）
    rr = np.random.default_rng(91); HL = 18.; ty = np.linspace(0, 1, 34); hs = []
    for ph, k, sp in ((0., 1., 5.), (2.1, .8, 6.), (4.2, .66, 4.4), (1.1, .42, 8.)): ra = (.25 * (1 - ty ** 1.6) + .022) * k; am = .10 + .05 * np.sin(ty * 7 + ph); hs.append(tube(np.stack([np.cos(ty * sp * 2 + ph) * am + .10 * np.sin(ty * 9 + 1), (.5 - ty) * HL, np.sin(ty * sp * 2 + ph) * am + .08 * np.cos(ty * 7)], 1), ra, 'bark', 7, (1, .8), (2.0, 1.8, 1.5)))
    for i in range(30): u = .12 + .86 * rr.random(); a = rr.random() * 6.28; L1 = .5 + 1.1 * rr.random(); c0 = np.array([.10 * np.sin(u * 9 + 1), (.5 - u) * HL, .08 * np.cos(u * 7)]); o = np.array([np.cos(a), 0, np.sin(a)]); hs.append(tube(spline([c0, c0 + o * .22 + [0, -.10 * L1, 0], c0 + o * .34 + [0, -.55 * L1, 0], c0 + o * (.30 + .1 * rr.normal()) + [0, -L1, 0]], 8)[0], np.linspace(.080, .010, 8), 'bark', 6, (1, .8), (1.7, 1.5, 1.25)))
    hr = join(hs); bake([hr], (), (), rays=48); hr.lit[:, 0] = 1.; hr.lit[:, 2] = np.maximum(hr.lit[:, 2], .55); hr.p[:, 1] /= HL
    items = dict(clod=cl, clod_leaf=TG, hangroot=hr); save('pit', dict(ground=trim(to), solid=so, seats=sm, leaf=L, lamps=La, items=items))
def landfar():
    r = np.random.default_rng(850); X, Z = np.meshgrid(np.arange(-150, 151, 4.), np.arange(-190, 215, 4.), indexing='ij'); x, z = X.ravel(), Z.ravel(); o = np.maximum(np.abs(x) - 26, np.maximum(28 - z, z - 164)); P3 = np.c_[x, 0 * x + 9, z]; y = -.9 + (np.clip(o - 2, 0, 60) * .17 + np.clip(o - 62, 0, 130) * .10) * (1 + .6 * noise(P3, .03, 3)) + noise(P3, .05, 2) * np.clip(o / 20, 0, 1) * 3
    for cx, cz, rx, rz, dy in ((68, -20, 9, 8, 0.), (32, -36, 13, 21, -1.)):      # 小温室、河岸：把地面推平一块，东西才不悬空
        d = np.hypot((x - cx) / rx, (z - cz) / rz); k = np.clip((1.7 - d) / .7, 0, 1); k = k * k * (3 - 2 * k); y = y * (1 - k) + (y[np.argmin(np.hypot(x - cx, z - cz))] + dy) * k
    hv = np.clip((noise(P3 + 40, .022, 3) - .5) * 3.2 + .5, 0, 1)[:, None]; hs = (.80 + .40 * np.clip((noise(P3 + 90, .055, 2) - .5) * 2.4 + .5, 0, 1))[:, None]      # 山坡草色：大片深浅、冷暖，不要光溜溜一个颜色
    hill = Mesh(np.c_[x, y, z], grid(*X.shape), None, None, 'litter', 'moss', flag=1, col=1.); hill.c = f32((f32([[.76, 1.00, .84]]) * (1 - hv) + f32([[1.05, 1.09, .74]]) * hv) * hs); fl = np.minimum(np.hypot((x - 32) / 26, (z + 36) / 34), np.hypot((x - 68) / 18, (z + 20) / 18)); hill.w = f32(np.clip(noise(P3, .06, 3) + .62 + .8 * np.clip(1.3 - fl, 0, 1) + np.clip((6 - z) / 20, 0, .7), 0, 1))      # 望远孔看得见的地方不要一块块的枯叶斑
    if hill.n[:, 1].mean() < 0: hill.t = hill.t[:, ::-1]; hill.n = -hill.n
    X_, Z_ = X, Z
    from scipy.interpolate import RegularGridInterpolator as RG; f = RG((X[:, 0], Z[0]), y.reshape(X.shape)); So, Le = [], []; cc = hill.p[hill.t].mean(1); hill.t = hill.t[~((np.abs(cc[:, 0]) < 30) & (cc[:, 2] > 32) & (cc[:, 2] < 85))]
    CH, GH = np.array([-59., -35.]), np.array([68., -20.]); La = []; BR, RV = np.array([-25., -30.]), np.array([32., -36.])      # 观景台上看得见：第一章的吊桥、第二章的河岸
    # 片尾「全都亮了」要看得见的：樱花林、小温室
    for i in range(3000):
        a, b = -130 + 260 * r.random(), -55 + 260 * r.random(); e = max(abs(a) - 26, 28 - b, b - 164)
        if np.hypot((a - BR[0]) / 1.5, b - BR[1]) < 8 or np.hypot(a - RV[0], (b - RV[1]) / 1.4) < 12 or np.hypot(a - CH[0], b - CH[1]) < 17 or np.hypot(a - GH[0], b - GH[1]) < 12 or (0 < b - GH[1] < 34 and abs(a - GH[0] * (1 - (b - GH[1]) / 123)) < 6): continue
        if e < 1 or len(So) > 308 or e > 70 or (abs(a - -9 * 0) < 14 and b < 28 and b > -20 and r.random() < .6): continue
        h = 8 + 6 * r.random(); m, l = tallpine(r, h, .06, f32([.9, 1, .95]) * (.85 + .3 * r.random())) if r.random() < .62 else oak(r, h * .95, f32([1, 1.03, .9]) * (.8 + .3 * r.random()), dens=.35, sz=1.75)
        rh = np.random.default_rng(int(abs(a * 97 + b * 31) * 10)); pk = m.p[:, 1].max(); kd = 'fir' if len(l.p) and (l.flag == 12).any() and (int(abs(a * 13 + b * 7)) % 10 > 3 or np.hypot(a - RV[0], b - RV[1]) < 19) else 'oak'; m, l = htree(rh, h * (1.05 if kd == 'fir' else .95), kd, near=np.hypot(a - RV[0], b - RV[1]) < 19), EMPTY(); yy = min(float(np.ravel(f((a + dx, b + dz)))[0]) for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) - .35; So.append(m.move((a, yy, b))); Le.append(l.move((a, yy, b)))
    li = []; gy = lambda p: float(np.ravel(f((p[0], p[1])))[0])
    for i in range(17):   # 樱花林：一小片粉色的树，树下有几盏灯
        a = i * 2.4; d = 3.4 * np.sqrt(i + .3) * (.9 + .2 * r.random()); p = CH + [np.sin(a) * d * 1.15, np.cos(a) * d * .85]; h = 7.5 + 3. * r.random(); m, l = oak(r, h, f32([1.16, 1.02, 1.08]) * (.92 + .16 * r.random()), cell=(2, 3), dens=.42, sz=1.75); So.append(m.move((p[0], gy(p) - .35, p[1]))); Le.append(l.move((p[0], gy(p) - .35, p[1])))
        if i % 3 == 0: q = p + r.normal(size=2) * 1.5; y = gy(q) + 2.6 + 2 * r.random(); li.append(lathe([(.001, .5), (.35, .35), (.5, 0), (.35, -.35), (.001, -.5)], 'paint', 7, col=(1.9, 1.35, 1.1), flag=2).move((q[0], y, q[1]))); La.append((q[0], y, q[1], 5., .5, 19))
    y0 = gy(GH) - .1; gh = [rbox(9.4, .5, 6.6, .05, 'block', (1.1, 1.05, 1.), 3).move((0, .1, 0)), rbox(8.8, 2.7, 5.8, .02, 'paint', (1.6, 1.3, .82), 4, flag=2).move((0, 1.6, 0))]    # 小温室：白框、暖黄的玻璃
    gh.append(Mesh([[-4.4, 2.95, 2.9], [4.4, 2.95, 2.9], [4.4, 5.3, 0], [-4.4, 5.3, 0], [4.4, 2.95, -2.9], [-4.4, 2.95, -2.9], [-4.4, 5.3, 0], [4.4, 5.3, 0], [-4.4, 2.95, -2.9], [-4.4, 2.95, 2.9], [-4.4, 5.3, 0], [4.4, 2.95, 2.9], [4.4, 2.95, -2.9], [4.4, 5.3, 0]], [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [8, 9, 10], [11, 12, 13]], None, None, 'paint', col=(1.6, 1.3, .82), flag=2))
    for x in np.linspace(-4.5, 4.5, 6): gh += [beam((x, .2, s1 * 3), (x, 3, s1 * 3), .22, .22, 'paint', (1.25, 1.22, 1.15)) for s1 in (-1, 1)] + [beam((x, 3, s1 * 3), (x, 5.45, 0), .2, .2, 'paint', (1.25, 1.22, 1.15)) for s1 in (-1, 1)]
    gh += [beam((-4.6, 5.45, 0), (4.6, 5.45, 0), .26, .26, 'paint', (1.25, 1.22, 1.15))] + [beam((-4.6, 3, s1 * 3), (4.6, 3, s1 * 3), .24, .24, 'paint', (1.25, 1.22, 1.15)) for s1 in (-1, 1)]; gh = join(gh); gh.move(q=quat([0, 1, 0], .5)).move((GH[0], y0, GH[1])); li.append(gh); La.append((GH[0], y0 + 4.2, GH[1] + 5, 7., .8, 18)); La.append((GH[0] - 6, y0 + 2.5, GH[1], 5., .8, 18))
    # 吊桥：两块崖石中间一座木板桥
    yb = max(gy(BR + [-9, 0]), gy(BR + [9, 0])) + 4.6; li += [rock(880 + i, (4.6, 7.5, 4.4), .7, tris=900, base=(1.05, 1.0, .95)).move((BR[0] + s1 * 9.4, yb - 7.3, BR[1])) for i, s1 in enumerate((-1, 1))]; X = np.linspace(-6.6, 6.6, 25); sag = lambda x: yb + .1 - 1.1 * (1 - (x / 6.6) ** 2)
    li += [rbox(.46, .12, 2.0, .02, 'wood', (1.25, .95, .68), i, .01, .5).move((BR[0] + x, sag(x), BR[1])) for i, x in enumerate(X)] + [tube(np.stack([BR[0] + X, sag(X) + 1.15, np.full(25, BR[1] + s1 * 1.0)], 1), .07, 'rope', 5, col=(1.3, 1.1, .8)) for s1 in (-1, 1)] + [beam((BR[0] + s2 * 6.7, yb - .3, BR[1] + s1), (BR[0] + s2 * 6.7, yb + 1.9, BR[1] + s1), .3, layer='wood', col=(1.1, .85, .6)) for s1 in (-1, 1) for s2 in (-1, 1)]
    # 河岸：一弯浅浅的河，两边圆石头，岸边停着小木筏
    t = np.linspace(-1, 1, 22); cx = RV[0] + 3.5 * np.sin(t * 2.4); cz = RV[1] + t * 21; hy = np.full(22, gy((cx[11], cz[11])) + .16); print('河：水面高', hy[0].round(3)); k = np.arange(21)      # 水面在游戏里用会流动的水（ch7_dress.ts 的 RIVER），这里只做沙岸、石头和水草
    wv = lambda s1: 4.7 + .9 * np.sin(t * 9 + s1) + .5 * np.sin(t * 23 + 2 * s1); V = np.r_[np.c_[cx - wv(-1), hy - .05, cz], np.c_[cx + wv(1), hy - .05, cz]]; li.append(Mesh(V, np.r_[np.c_[k, k + 22, k + 23], np.c_[k, k + 23, k + 1]][:, ::-1], np.tile([0, 1, 0], (44, 1)), V[:, [0, 2]] * .3, 'dirt', col=(1.45, 1.30, 1.05)))
    hc_ = [RG((X_[:, 0], Z_[0]), hill.c[:, q_].reshape(X_.shape), bounds_error=False, fill_value=None) for q_ in range(3)]; hcol = lambda V_: f32(np.stack([g_(np.asarray(V_)[:, [0, 2]]) for g_ in hc_], 1))      # 河岸的草和山坡同一个颜色，不留接缝
    BQ = np.array([3.5, 3.9, 4.3, 4.8, 5.4, 6.1, 7.0, 8.2, 9.6]); bm = lambda d: .52 * np.exp(-((np.asarray(d) - 5.9) / 1.15) ** 2); tb = np.linspace(-1, 1, 64)      # 河岸：水边低、外面拱起来，河才像嵌在地里
    for s1 in (-1, 1):
        bx = np.interp(tb, t, cx); bz = np.interp(tb, t, cz); by = float(hy[11]); QQ = BQ[None] + .30 * np.sin(tb * 17 + s1)[:, None] + .16 * np.sin(tb * 41 + 2 * s1)[:, None]; px = bx[:, None] + s1 * QQ; pz = np.repeat(bz[:, None], len(BQ), 1); gr = f(np.stack([px, pz], -1).reshape(-1, 2)).reshape(px.shape); m_ = np.clip((BQ - 4.3) / 1.3, 0, 1); m_ = m_ * m_ * (3 - 2 * m_); py = (by + np.interp(BQ, [3.5, 3.9, 4.3, 4.8, 5.4], [-.22, -.02, .15, .33, .42])) * (1 - m_) + (gr + bm(BQ)) * m_; py[:, -1] = gr[:, -1] - .12; V = np.stack([px, py, pz], -1).reshape(-1, 3); bk_ = Mesh(V, grid(64, len(BQ)), None, None, 'dirt', 'moss', flag=1, col=1.)
        if bk_.n[:, 1].mean() < 0: bk_.t = bk_.t[:, ::-1]; bk_.n = -bk_.n
        bq = np.tile(BQ, 64); bk_.w = f32(np.clip((bq - 4.45) / .45 + (noise(V, .8, 3) - .5) * 1.6, 0, 1)); bk_.c = f32(np.where(bk_.w[:, None] > .5, hcol(V), f32([[1.25, 1.08, .84]]) * np.where(bq < 4.1, .62, 1.)[:, None])); li.append(bk_)
    W_ = np.linspace(-1, 1, 9); hw_ = 3.75 + .30 * np.sin(t * 13); V = np.stack([np.stack([cx + hw_ * w_, hy, cz], 1) for w_ in W_], 1).reshape(-1, 3); U_ = np.stack([np.tile(W_, 22), np.repeat(t * 21, 9)], 1); wm = Mesh(V, grid(22, 9), np.tile([0, 1, 0], (len(V), 1)), U_, 'paint', col=1.); wm.t = wm.t if np.cross(*(V[wm.t[0][[1, 2]]] - V[wm.t[0][0]]))[1] > 0 else wm.t[:, ::-1]; RV_ = [wm]      # 河面：颜色、水花都在 ch7_mat.ts 的 river7 里画
    # 河的远端：越来越窄，弯进山坡后面，不要一刀切断
    te = np.linspace(0, 1, 30); ex = cx[0] + 11.8 * te * (1 - te) - 15 * te ** 2 + 2.2 * np.sin(te * 7.5) * te; ez = cz[0] - 40 * te; tw = np.stack([np.gradient(ex), np.gradient(ez)], 1); tw /= np.linalg.norm(tw, axis=1)[:, None]; sd = np.stack([-tw[:, 1], tw[:, 0]], 1); sd *= np.sign(sd[0, 0]); sm = te[:, None] ** .8; sd = sd * np.minimum(1, te[:, None] * 5) + np.array([[1., 0.]]) * (1 - np.minimum(1, te[:, None] * 5)); hw2 = (3.75 + .30 * np.sin(-13)) * (1 - te) ** .8 * .82 + .68
    ge = np.max([f(np.stack([ex + sd[:, 0] * o_, ez + sd[:, 1] * o_], 1)) for o_ in (-2, -1, 0, 1, 2)], 0) + .14; ey = np.maximum(hy[0], ge) * np.clip(te * 4, 0, 1) + hy[0] * (1 - np.clip(te * 4, 0, 1)); ey = np.maximum.accumulate(ey); k3 = np.linspace(-1, 1, 9); V = np.stack([np.stack([ex + sd[:, 0] * hw2 * w_, ey, ez + sd[:, 1] * hw2 * w_], 1) for w_ in k3], 1).reshape(-1, 3); U_ = np.stack([np.tile(k3, 30), np.repeat(-21 - 42 * te, 9)], 1)
    we = Mesh(V, grid(30, 9), np.tile([0, 1, 0], (len(V), 1)), U_, 'paint', col=1.); we.t = we.t if np.cross(*(V[we.t[0][[1, 2]]] - V[we.t[0][0]]))[1] > 0 else we.t[:, ::-1]; RV_.append(we)
    for s1 in (-1, 1):
        B2 = np.array([-.25, .25, .7, 1.2, 1.9, 2.8]); hh_ = np.array([-.16, .02, .14, .22, .16, -.25]); o_ = s1 * (hw2[:, None] + B2[None] + .22 * np.sin(te * 40 + s1)[:, None]); px, pz = ex[:, None] + sd[:, :1] * o_, ez[:, None] + sd[:, 1:] * o_; g_ = f(np.stack([px, pz], -1).reshape(-1, 2)).reshape(px.shape); mm = np.clip((B2 - 1.0) / 1.6, 0, 1)[None]; py = (ey[:, None] + hh_[None]) * (1 - mm) + (g_ + hh_[None]) * mm; V = np.stack([px, py, pz], -1).reshape(-1, 3); b3 = Mesh(V, grid(30, 6), None, None, 'dirt', 'moss', flag=1, col=1.)
        if b3.n[:, 1].mean() < 0: b3.t = b3.t[:, ::-1]; b3.n = -b3.n
        b3.w = f32(np.clip((np.tile(B2, 30) - .75) / .45 + (noise(V, .8, 3) - .5) * 1.6, 0, 1)); b3.c = f32(np.where(b3.w[:, None] > .5, hcol(V), f32([[1.25, 1.08, .84]]))); li.append(b3)
    onriv = lambda a_, b_, m_=3.5: float(np.min(np.hypot(ex - a_, ez - b_) - hw2)) < m_
    for i in range(30):      # 石头：大小悬殊，三三两两，一大半埋进沙里；有几块站在水里
        j = int(r.integers(21)); s1 = -1 if i % 2 else 1; a = (.35 + 1.5 * r.random() ** 2.4); q = 3.9 + 1.3 * r.random(); (q - 1.25 * a < 3.9) and RV_.append((cx[j] + s1 * q, hy[j], cz[j], a, i)); li.append(hrock(900 + i, (1.5 * a, .95 * a, 1.2 * a)).move((cx[j] + s1 * q, hy[j] - .42 * a, cz[j] + (zr := 2 * r.random())), quat([0, 1, 0], r.random() * 6)))
        if isinstance(RV_[-1], tuple): x_, y_, z_, a, _ = RV_[-1]; b_ = np.linspace(0, 6.2832, 25); rg_ = lambda k_, e_: np.stack([x_ + np.sin(b_) * (1.38 * a * k_ + e_), np.interp(z_ + zr + np.cos(b_) * (1.22 * a * k_ + e_), cz[np.argsort(cz)], hy[np.argsort(cz)]) + .09, z_ + zr + np.cos(b_) * (1.22 * a * k_ + e_)], 1); vv = np.r_[rg_(.80, 0), rg_(1.0, .42)]; k_ = np.arange(24); RV_[-1] = Mesh(vv, np.r_[np.c_[k_, k_ + 25, k_ + 26], np.c_[k_, k_ + 26, k_ + 1]], np.tile([0, 1, 0], (50, 1)), np.r_[np.c_[np.full(25, 2.), b_ * 2], np.c_[np.full(25, 3.), b_ * 2]], 'paint', col=1.); m_ = RV_[-1]; ce = m_.p[m_.t].mean(1); w_ = np.interp(ce[:, 2], cz, cx); m_.t = m_.t[np.abs(ce[:, 0] - w_) < 3.45]      # 水圈只画在水里
    for i in range(104):
        j = int(r.integers(21)); s1 = -1 if i % 2 else 1; q = 4.8 + (3.2 if i < 44 else 13) * r.random(); x_, z_ = cx[j] + s1 * q, cz[j] + 2 * r.random(); Le.append(bush(r, (x_, gy((x_, z_)) - .1, z_), .55 + .75 * r.random(), [6, 0, 7][i % 3], (1.05, 1.08, .9)) if i % 3 == 0 and i < 60 else tufts(r, np.array([[x_, z_]]) + r.normal(size=(4, 2)) * .5, (.8, 1.5), 7, (1.1, 1.15, .95), 82, gy((x_, z_)) - .1, planes=2))
    # 河两岸：一丛丛真的草和小花，近岸密、远处稀；水边一圈湿石头
    rg = np.random.default_rng(867); q = np.stack([RV[0] + 48 * (rg.random(9000) - .5), RV[1] + 58 * (rg.random(9000) - .5)], 1); jx = np.clip(np.searchsorted(cz, q[:, 1]), 0, 21); dd = np.abs(q[:, 0] - cx[jx]); q = q[(dd > 5.3) & (rg.random(len(q)) < np.clip(1.3 - dd / 26, .16, 1))]; q = patchy(q, 87, .16, -.30, .3); nq = int(len(q) * .82); print('河岸草', len(q)); gyv = lambda Q: f(np.asarray(Q))
    FR_ = []
    for m in (tufts(rg, q[:nq], (.60, 1.10), 8, (1.18, 1.16, .92), 87), meadow(rg, q[nq:], 88, kinds=(16, 17, 18, 19, 21, 10), f=.12, mixed=.3, k=2.1)):
        if m is not None: up = f32(gyv(m.p0[:, [0, 2]])) - .05; up += f32(bm(np.abs(m.p0[:, 0] - np.interp(m.p0[:, 2], cz, cx)))) * ((m.p0[:, 2] > cz[0]) & (m.p0[:, 2] < cz[-1])); m.p0[:, 1] += up; m.p[:, 1] += up; FR_.append(m)
    for m in li[-30:]: wet = np.clip(1 - (m.p[:, 1] - hy[0] - .10) / .16, 0, 1); m.c = f32(m.c * (1 - .50 * wet[:, None]))
    # 更远的山坡上一片片松树，把草坡和远山中间补满
    ro = np.random.default_rng(4410)
    for ca, cb, n_ in ((8, -58, 4), (52, -66, 4), (66, -48, 3), (-6, -74, 3), (34, -88, 4)):      # 中景空着的草坡：几丛圆冠树，三三两两
        for _ in range(n_):
            a_, b_ = ca + ro.normal() * 5, cb + ro.normal() * 4
            if onriv(a_, b_, 4.5): continue
            h = 7 + 4 * ro.random(); m, l = htree(ro, h, 'oak'), EMPTY(); y_ = gy((a_, b_)) - .4; So.append(m.move((a_, y_, b_))); Le.append(l.move((a_, y_, b_)))
    for i in range(4000):
        a_, b_ = -140 + 280 * rg.random(), -185 + 120 * rg.random()
        if onriv(a_, b_): continue
        if len(So) > 308 + 150: break
        if noise(np.array([[a_, 3., b_]]), .035, 2)[0] < -.05: continue
        h = 10 + 7 * rg.random(); m, l = htree(rg, h, 'fir'), EMPTY(); y_ = gy((a_, b_)) - .5; So.append(m.move((a_, y_, b_))); Le.append(l.move((a_, y_, b_)))
    li += [*[tube([(RV[0] - 1.1 + i * .5, hy[11] + .16, RV[1] - 1.7), (RV[0] - 1.1 + i * .5, hy[11] + .16, RV[1] + 1.7)], .25, 'wood', 7, col=(1.25, .95, .66)) for i in range(5)], beam((RV[0] - .1, hy[11], RV[1]), (RV[0] - .1, hy[11] + 3.4, RV[1]), .14, layer='wood', col=(1.1, .85, .6)), rbox(1.5, 1.0, .05, .01, 'paint', (1.7, .75, .45)).move((RV[0] + .7, hy[11] + 2.8, RV[1]))]
    La += [(BR[0], yb + 1.5, BR[1] + 3, 4., .5, 18), (RV[0], hy[11] + 3, RV[1] + 3, 4., .5, 18)]
    for (a, b, n, sp) in ((68, -12, 4, 6), (74, 60, 8, 9), (-80, 70, 7, 9)):
        for _ in range(n): p = np.array([a, b]) + r.normal(size=2) * sp; li.append(lathe([(.001, .5), (.35, .35), (.5, 0), (.35, -.35), (.001, -.5)], 'paint', 7, col=(1.9, 1.5, .85), flag=2).move((p[0], float(f(p)[0]) + 4 + 7 * r.random(), p[1])))
    so = join([hill, *So, *li]); L = join(Le); bake([so, L], La, (), free=FR_, rays=48)
    for m in FR_: g0 = m.p0[:, 1].copy(); m.lit[:, 0] = np.maximum(m.lit[:, 0], .75); m.p = m.p0.copy(); (m.flag == 10).any() and bill(m, 10)
    L = join([L, *FR_]); so.lit[so.flag == 2, 3] = np.where(np.hypot(so.p[so.flag == 2][:, 0] - CH[0], so.p[so.flag == 2][:, 2] - CH[1]) < 25, 19, 18); rv = join(RV_); rv.lit = np.ones((len(rv.p), 4), np.float32); save('landfar', dict(solid=so, leaf=L, river=rv))
if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a in ('path', 'pit', 'landfar')] or ['path', 'pit', 'landfar']: globals()[n]()
