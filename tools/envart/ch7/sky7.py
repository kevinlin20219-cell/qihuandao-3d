"""第七章天上：平台、四座岛、桥、云海。每一块单独烘光，存成 z_*.pkl；pack7.py 再合到一起。
用法：python3 sky7.py plat cherry glass wheel gear（不写就全部）"""
import sys, pickle, os
from isle7 import *
import tree7
from tree7 import spline
def tree():
    f = OUT + '/tree.pkl'
    if not os.path.exists(f): pickle.dump(tree7.make(), open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
def save(n, d): pickle.dump(d, open(f'{OUT}/z_{n}.pkl', 'wb')); print('存好', n, flush=True)
def at(m, c): return m.move((c[0], 0, c[1]))
def LEAFY(ms):
    ms = [m for m in ms if m is not None]; return join([m for m in ms if not hasattr(m, 'p0')])
def GRASS(ms):
    ms = [m for m in ms if m is not None and hasattr(m, 'p0')]; g = join(ms); g.p0 = np.concatenate([m.p0 for m in ms]); return g
def rimdecor(r, R, gaps, grp, tint=(1, 1, 1), nlamp=12, stones=True, cell=6, rockcol=(1, 1, 1), moss=.8, seed=0, bushes=1., keep=lambda a: True, flowers=.5, snow=False):
    """岛边一圈：石头、灌木、蕨、灯花；桥口留空"""
    So, Le, La = [], [], []; free = lambda a, w=1.75: all(tree7.ang(a, g) * R > w for g in gaps)
    n = int(R * 3.4)
    for i in range(n):
        a = (i + r.random() * .8) / n * 6.283; k = r.random(); 
        if not free(a) or not keep(a): continue
        d = R + .02 + r.normal() * .1; x, z = np.sin(a) * d, np.cos(a) * d
        if stones and k < .46: s = .2 + .32 * r.random() ** 1.5; m = rock(int(seed * 100 + i), (s * 1.2, s * .9, s), moss, tris=420, base=rockcol, cracks=0, top='snow' if snow else 'moss'); So.append(m.move((x, -.06 + s * .1, z), euler(r.normal() * .15, r.random() * 6.28, r.normal() * .15)))
        elif k < .46 + .34 * bushes: Le.append(bush(r, (x, -.1, z), .34 + .3 * r.random(), cell, tint))
        elif k < .92: q = np.array([[x, z]]) + r.normal(size=(2, 2)) * .16; Le.append(tufts(r, q, (.45, .7), 7, f32(tint) * .95, seed, -.06, planes=3))
    for i in range(int(nlamp * .7)):
        a = (i + .30 * r.normal()) / int(nlamp * .7) * 6.283 + .2; b = a; hh = .55 + .75 * r.random() ** 1.4
        if not free(b, 1.35): b = a + (.24 if free(a + .24, 1.35) else -.24)
        if not snow and i % 3 == 1: m, l = glowcap(r, np.sin(b) * (R - .3), np.cos(b) * (R - .3), 0, grp, .9 + .5 * r.random()); So.append(m); La.append(l); continue   # 三处里换一处发光蘑菇
        m, l = bell(r, np.sin(b) * (R - .12), np.cos(b) * (R - .12), 0, hh, grp, b + 3.14 + r.normal() * .5, .75 + .5 * (hh - .55)); So.append(m); La.append((*l[:3], l[3] * 1.35, *l[4:]))
    return So, Le, La
def gtop(m, lm): return m

# ======================= 平台 =======================
def plat():
    r = np.random.default_rng(100); T = tree(); g = [float(np.arctan2(DIR[k][0], DIR[k][1])) for k in ISLES]; bed = np.array([0, 7.4])
    paths = [(DIR[k] * 4.9, DIR[k] * 11.3, .75) for k in ISLES] + [(np.array([np.sin(a), np.cos(a)]) * 5., np.array([np.sin(a + .4), np.cos(a + .4)]) * 5., .7) for a in np.arange(0, 6.28, .4)] + [(bed - [0, 2], bed + [0, 2.4], 1.7)]; to = top(DECK_R, 11, paths, tint=(.92, .98, .92), hole=1.2); dig(to, .010, -.014); bo = body(DECK_R, 12, 11.5, 42000)
    So, Le, La = rimdecor(r, DECK_R, g, 0, nlamp=14, seed=1, tint=(.95, 1, .95)); ok = lambda q: (np.min([dseg(q, A, B) - w for A, B, w in paths], 0) > .12) & (np.hypot(*q.T) > 3.5)
    q = scatter(r, DECK_R - .1, 7600, ok); Le.append(tufts(r, q, (.13, .27), 8, (1.3, 1.24, 1.2), 11)); q = scatter(r, DECK_R - .3, 760, lambda q: ok(q) & (noise(np.c_[q[:, 0], 0 * q[:, 0], q[:, 1]], .5, 2) > .12)); Le.append(meadow(r, q, 11, f=.32)); a = r.random(46) * 6.283; d = 3.0 + .5 * r.random(46); q = np.stack([np.sin(a) * d, np.cos(a) * d], 1); q = q[tree7.ang(np.arctan2(q[:, 0], q[:, 1]), 0) > .5]; Le.append(tufts(r, q, (.45, .8), 7, (.8, .95, .85), 11, -.05, planes=3))
    bs = disc(1.16, .045, 6, 34, 'dirt', flag=1, col=(.72, .64, .56)); bs.p[:, 1] += noise(bs.p, 3, 2) * .03; bs.p = bs.p + f32([bed[0], 0, bed[1]]); So.append(bs); So += [rock(720 + i, (.19 + .05 * (i % 3), .15 + .03 * (i % 2), .18), .5, tris=300, cracks=0).move((bed[0] + np.sin(i / 14 * 6.283) * 1.2, -.105, bed[1] + np.cos(i / 14 * 6.283) * 1.2), quat([0, 1, 0], i * 2.2)) for i in range(14)]
    for i in range(7):   # 崖边垂下来的根
        a = r.random() * 6.283; p = np.array([[np.sin(a) * d, y, np.cos(a) * d] for d, y in ((9.8, -1.25), (10.75, -1.45), (11.05, -2.6), (10.6 + r.normal() * .3, -4.7 - 2 * r.random()))]); So.append(tube(spline(p, 12)[0], np.linspace(.2, .04, 12), 'bark', 7, (1, .5), (.95, .85, .75)))
    sk_, lk_ = skirt(r, DECK_R, (1.2, 1.12, .95), g, 420, paths); So += sk_ + pebbles(r, edgeq(r, paths, DECK_R, 30)); Le += lk_ + list(verge(r, paths, DECK_R, 1300, (1.2, 1.18, 1.05), 11)); 
    S = [to, bo, *So]; tr = T['trunk'].copy(); cr = T['crown'].copy(); L = LEAFY(Le); G = GRASS(Le); fr = T['fruit'].copy(); bake([*S, tr, L, cr, fr], [*La, *T['lamps']], free=[G], rays=96); L = join([L, sit(G)]); from scipy.spatial import cKDTree; lo = tr.p[:, 1] < .13; hi = (tr.p[:, 1] > .13) & (tr.p[:, 1] < .7); _, ix = cKDTree(tr.p[hi][:, [0, 2]]).query(tr.p[lo][:, [0, 2]], k=4); q = tr.lit[hi][ix].mean(1); tr.lit[lo, :3] = np.maximum(tr.lit[lo, :3], q[:, :3] * .85); c = TREE; sp = join([beam((0, -.15, 0), (.02, 1.95, 0), .15, .14, 'wood', (.9, .82, .72), 3), rbox(1.62, .86, .10, .03, 'wood', (.82, .7, .56), 4, .01, .55).move((0, 1.52, 0)), *[beam((-.86, y, 0), (.86, y + .01, 0), .11, .15, 'wood', (.72, .62, .5), 5 + i) for i, y in enumerate((1.08, 1.96))], rock(701, (.3, .2, .28), .9, tris=300, cracks=0, base=(2.0, 1.75, 1.45)).move((.03, -.09, 0)), heap(np.random.default_rng(5), .03, 0, .44, .07)])
    for s1 in (-1, 1): sp = join([sp, beam((s1 * .82, .98, 0), (s1 * .82, 2.06, 0), .10, .13, 'wood', (.74, .64, .52), 9)])
    bake([sp], (), (), rays=64); sp.lit[:, 1] = np.maximum(sp.lit[:, 1], .24 * np.clip(.7 + .4 * sp.n[:, 1], 0, 1)); sp.lit[:, 3] = 0; pt = join([lathe([(.001, 0), (.095, 0), (.10, .01), (.118, .145), (.135, .148), (.136, .175), (.118, .175), (.11, .16), (.001, .155)], 'paint', 18, flag=1, col=(1.05, .42, .24))]); bake([pt], (), (), rays=48); SLD = np.array([3.9, -20.4]); pp = [(SLD[0] + .5 + np.sin(i * .9) * .9 + i * .25, .5 - i * i * .32, SLD[1] + 1.2 + i * 1.1) for i in range(9)]; pc, _ = spline(pp, 46); ZS = Sculpt(.02, 1.5, 2); ZP = [(pc, np.linspace(.44, .34, 46))]; [ZS.cap(pc[i], pc[i + 1], ZP[0][1][i], ZP[0][1][i + 1], .05, 0, 0) for i in range(45)]
    for j in range(3): q2 = pc + np.stack([np.cos(np.linspace(0, 9, 46) + j * 2.1) * .33, np.sin(np.linspace(0, 9, 46) + j * 2.1) * .30 - .12, 0 * pc[:, 0]], 1); rr2 = np.full(46, .13); ZP.append((q2, rr2)); [ZS.cap(q2[i], q2[i + 1], .13, .13, .05, 0, j + 1) for i in range(45)]
    v, t = ZS.mesh(.07, 9000); V, T2, uv, w = tree7.bark_uv(v, t, ZS, ZP, .5); nn, _ = ZS.grad(V); sl = Mesh(V, T2, nn, uv, 'bark', 'moss', col=(1.15, 1.05, .92)); sl.w = f32(np.clip((nn[:, 1] + noise(V, 1.2, 3) * .8 - .5) * 1.4, 0, 1) * .8); bake([sl], (), (), rays=64); md = Sculpt(.03, 4, 3); md.ell((0, -.02, 0), (.56, .32, .56), .05); md.box((0, -.5, 0), (2, .5, 2), .001, .01, op=1); v, t = md.mesh(.04, 1800); nn, _ = md.grad(v); mo = Mesh(v, t, nn, None, 'dirt', 'dirt', flag=1, col=(.85, .75, .66)); wp = join([lathe([(.001, 0), (.15, 0), (.16, .02), (.135, .22), (.125, .24), (.115, .22), (.001, .21)], 'metal', 14, col=(.62, .95, 1.1)), tube(spline([(.12, .07, 0), (.24, .14, 0), (.33, .28, 0)], 8)[0], np.linspace(.03, .018, 8), 'metal', 7, col=(.62, .95, 1.1)), tube(spline([(-.09, .24, 0), (0, .36, 0), (.09, .24, 0)], 9)[0], .012, 'metal', 6, col=(.6, .9, 1.05))]); bake([mo, wp], (), (), rays=48); save('plat', dict(items=dict(signpost=sp, pot7=pt, slide=sl, mound=mo, waterpot=wp), fruit=fr, solid=at(join([bo, *So]), c), ground=at(to, c), leaf=at(L, c), trunk=tr, crown=cr, lamps=La))
def bridges():
    T = tree()
    for i, k in enumerate(ISLES):
        b = bridge(k, 200 + i); inv = -b['yaw']; occ = []; e = disc(DECK_R, -.1, 3, 40).move((0, 0, -b['L'] / 2 - DECK_R)); e2 = disc(ISLE_R, -.1, 3, 30).move((0, 0, b['L'] / 2 + ISLE_R)); s = rotq(quat([0, 1, 0], inv), SUN); cr = T['crown'].copy(); cr = cr.move((TREE[0] - b['c'][0], 0, TREE[1] - b['c'][1])).move(q=quat([0, 1, 0], inv)); tk = T['trunk'].copy().move((TREE[0] - b['c'][0], 0, TREE[1] - b['c'][1])).move(q=quat([0, 1, 0], inv)); bake([b['solid'], b['leaf']], b['lamps'], [e, e2, cr, tk], rays=80, sun=s); save('bridge_' + k, dict(solid=b['solid'], leaf=b['leaf']))
# ======================= 雾之心 =======================
def mist():
    """一整朵抱着大树的云（原点在树脚，脸朝 +z），和派派帽子上的小云。脸在着色器里画，长在云面上，侧过去自然就看不见"""
    r = np.random.default_rng(640); S = Sculpt(.05, .8, 3); S.ell((0, 1.95, 3.70), (2.20, 1.62, 1.60), .1)
    for s in (-1, 1):
        for a, R0, y, z in ((.60, 3.60, 1.62, 1.34), (.98, 3.62, 1.38, 1.20), (1.42, 3.55, 1.22, 1.10), (1.88, 3.50, 1.12, 1.02), (2.36, 3.45, 1.02, .95), (2.82, 3.40, .95, .88)): S.ell((np.sin(a) * R0 * s, y + r.normal() * .06, np.cos(a) * R0), (z * 1.16, z * .94, z * 1.06), .45)
    for c, q in (((.25, 3.38, 3.25), (.74, .50, .62)), ((-.52, 3.22, 3.30), (.62, .46, .55)), ((1.0, 2.98, 3.2), (.58, .44, .52)), ((-1.2, 2.88, 3.2), (.52, .40, .5))): S.ell(c, q, .20)
    for _ in range(46):
        a = r.random() * 6.283; R1 = 4.35 + .55 * r.random(); y = .45 + 1.75 * r.random(); p = np.array([np.sin(a) * R1, y, np.cos(a) * R1]); q = .34 + .42 * r.random()
        if abs(p[0]) < 2.35 and p[2] > 2.5: continue
        S.ell(p * [.93, 1, .93], (q * 1.12, q * .92, q), .20)
    S.box((0, -1.02, 0), (9, 1.06, 9), .05, .30, op=1); v, t = S.mesh(.10, 11000); nn, _ = S.grad(v, .03); m = Mesh(v, t, nn, None, 'snow', flag=1); d = __import__('pickle').load(open(OUT + '/z_plat.pkl', 'rb')); bake([m], d['lamps'], [tree()['trunk'].copy(), disc(DECK_R, 0, 3, 40)], rays=140)
    S = Sculpt(.006, 6, 2); [S.ell(c, q, .05) for c, q in (((0, 0, 0), (.205, .150, .165)), ((-.185, -.025, -.01), (.135, .105, .120)), ((.185, -.025, .0), (.140, .110, .122)), ((-.075, .110, -.02), (.125, .095, .105)), ((.085, .095, -.03), (.108, .085, .095)), ((.02, -.02, -.12), (.15, .11, .10)))]; v, t = S.mesh(.014, 1500); nn, _ = S.grad(v, .004); m2 = Mesh(v, t, nn, None, 'snow', flag=1); bake([m2], (), (), rays=96); save('mist', dict(items=dict(mistbody=m, mistlet=m2)))
# ======================= 樱花石琴 =======================
def poly(pts, z0, z1, col, layer='paint', flag=16):
    import mapbox_earcut as ec; p = np.asarray(pts, np.float32); 
    if ((p[:, 0] * np.roll(p[:, 1], -1)) - (np.roll(p[:, 0], -1) * p[:, 1])).sum() < 0: p = p[::-1]
    t = ec.triangulate_float32(p, np.array([len(p)], np.uint32)).reshape(-1, 3).astype(np.int32); n = len(p); V = np.r_[np.c_[p, np.full(n, z1)]]; m = Mesh(V, t, np.tile([0, 0, 1], (n, 1)), p, layer, col=col, flag=flag); a = np.arange(n); b = (a + 1) % n; e = unit(np.c_[p[b] - p[a], np.zeros(n)]); nn = np.c_[e[:, 1], -e[:, 0], np.zeros(n)]; V2 = np.r_[np.c_[p, np.full(n, z0)], np.c_[p[b], np.full(n, z0)], np.c_[p[b], np.full(n, z1)], np.c_[p, np.full(n, z1)]]; T2 = np.r_[np.c_[a, a + n, a + 2 * n], np.c_[a, a + 2 * n, a + 3 * n]]; return join([m, Mesh(V2, T2, np.tile(nn, (4, 1)), None, layer, col=np.array(col) * .7, flag=flag)])
def sym(k, R):
    """0 叶子 1 月亮 2 星星：和界面上的图一样"""
    if k == 0: t = np.linspace(0, 1, 12); w = np.sin(np.pi * t ** .85) * .42; a = np.array([.62, .78]) / np.hypot(.62, .78); n = np.array([-a[1], a[0]]); ax = (t[:, None] * 2 - 1) * a * R; return np.r_[ax + n * w[:, None] * R, (ax - n * w[:, None] * R)[::-1][1:-1]]
    if k == 1: a = np.linspace(.62, 5.66, 24); o = np.c_[np.cos(a), np.sin(a)] * R * .92; b = np.linspace(5.2, 1.08, 18); i = np.c_[np.cos(b) * .74 + .42, np.sin(b) * .74] * R * .95; return np.r_[o, i]
    a = np.arange(10) * np.pi / 5 + np.pi / 2; return np.c_[np.cos(a), np.sin(a)] * R * np.where(np.arange(10) % 2, .45, 1.)[:, None]
SYMC = [(.55, 1.5, .5), (1.9, 1.35, .35), (.5, 1.05, 2.)]
def stone_slab(seed, w, h, d, base=(1, 1, 1), moss=.7, rec=None):
    r = np.random.default_rng(seed); S = Sculpt(.012, 2.5, 3); pl = [[0, 0, 1, .92], [0, 0, -1, .92], [1, .06, 0, .92], [-1, .05, 0, .92], [0, 1, .05, .95], [0, -1, 0, 1]] + [[*unit(np.array([s * (.75 + .2 * r.random()), .55 + .2 * r.random(), 0])), .98 + .06 * r.random()] for s in (-1, 1)] + [[*unit(np.array([s, .2 * r.normal(), .9])), 1.18] for s in (-1, 1)] + [[*unit(np.array([.1 * r.normal(), 1, .8])), 1.16]]; S.hull((0, h / 2, 0), (w / 2, h / 2, d / 2), pl, bev=.03); 
    for _ in range(4): S.hull((r.choice([-1, 1]) * w * .5, h * r.random(), d * .4 * r.choice([-1, 1])), (.09, .09, .09), rockplanes(r), bev=.01, k=.02, op=1)
    if rec: S.box((0, rec[0], d * .46 + .05), (rec[1], rec[1], .076), .035, .012, op=1)
    v, t = S.mesh(max(w, h) / (52 if rec else 34), 2300 if rec else 1500); return paint_rock(S, v, t, base, moss, .05, seed, scale=.6)
def cherry():
    c = np.array(ISLE['cherry']); r = np.random.default_rng(300); g = [float(np.arctan2(-DIR['cherry'][0], -DIR['cherry'][1]))]; loc = lambda p: np.array(p, float) - c; SK, HP, PU, PE, WT = map(loc, ((24.2, -14.8), (17, -9.4), (21.6, -7.4), (20, -16.6), (21.2, -11.6))); en = loc(Q0['cherry']); paths = [(en, HP + [0, 1.6], .8), (HP + [0, 1.7], WT, .7), (WT, PE + [0, 1.7], .75), (WT, PU + [0, -.9], .6)]
    to = top(ISLE_R, 31, paths, 'petal', tint=(1.0, .97, .98), under='dirt', step=.15); dig(to, .008, -.014); bo = body(ISLE_R, 32, 8.6, 24000, (1.06, .97, .98)); So, Le, La = rimdecor(r, ISLE_R, g, 3, seed=3, tint=(1, 1, .92), nlamp=12, bushes=.7)
    # 樱花树：老树，斜着长，树干有扭
    S = Sculpt(.03, 1.6, 3); P = []; 
    def limb(pts, rad, n=18, k=.12): p, _ = spline(pts, n); rr = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad); P.append((p, rr)); [S.cap(p[i], p[i + 1], rr[i], rr[i + 1], k, 0, len(P) - 1) for i in range(n - 1)]; return p
    main = limb([(0, -.3, 0), (.06, .5, 0), (.22, 1.4, -.12), (.05, 2.3, -.2), (-.25, 3.1, 0)], [.62, .44, .36, .33, .27], 22); E = []
    for a in np.arange(7) / 7 * 6.283: limb([(np.sin(a) * .25, .45, np.cos(a) * .25), (np.sin(a + .2) * .62, .1, np.cos(a + .2) * .62), (np.sin(a + .3) * 1.25, -.16, np.cos(a + .3) * 1.25)], [.2, .15, .05], 9)
    for i, (a, ro, y1, st) in enumerate([(-1.75, 3.1, 4.3, 2.5), (-.7, 2.5, 5.4, 2.9), (.55, 2.7, 5.0, 2.7), (1.7, 2.6, 4.4, 2.3), (2.8, 2.8, 5.1, 2.8), (-2.7, 2.4, 5.7, 3.0)]):
        o = main[np.argmin(np.abs(main[:, 1] - st))]; d = np.array([np.sin(a), 0, np.cos(a)]); p = limb([o, o + d * ro * .4 + [0, (y1 - st) * .62, 0], o + d * ro * .75 + [0, (y1 - st) * .82, 0], o + d * ro + [0, (y1 - st), 0]], [.24, .16, .1, .04]); E.append(p[-1])
        for j, u in enumerate((8, 12, 15)): b = a + (.9 if j % 2 else -.9); q = p[u]; e = q + np.array([np.sin(b) * 1.15, .45 + .3 * r.random(), np.cos(b) * 1.15]); limb([q, (q + e) / 2 + [0, .12, 0], e], [.09, .06, .025], 8, .06); E.append(e)
    v, t = S.mesh(.055, 15000); V, T, uv, w = tree7.bark_uv(v, t, S, P, .55); nn, _ = S.grad(V, .008); cx = S.convex(V, nn, .08); tr = Mesh(V, T, nn, uv, 'cbark', 'moss', col=(1.12, 1, .98)); tr.c *= (1 + np.clip(cx * .9, -.45, .4) + noise(V, 1.2, 2) * .1)[:, None]; tr.w = f32(np.clip((nn[:, 1] + noise(V, 1.4, 3) * .7 - .45) * 1.4, 0, 1) * np.clip(1.6 - V[:, 1] * .5, 0, 1) * .8); at3 = lambda m, p: m.move((p[0], 0, p[1])); tr = at3(tr, SK); C, N, Z, U, ce = [], [], [], [], []
    for e in E: 
        s = np.array([1.35, .8, 1.35]) * (.9 + .4 * r.random()); n = 58; u = unit(r.normal(size=(n, 3))); q = e + [0, .12, 0] + u * s * (.55 + .5 * r.random((n, 1))); C.append(q); N.append(unit(u + r.normal(size=(n, 3)) * .5)); Z.append(.8 + .45 * r.random(n)); U.append(unit(u * .8 + unit(q - [0, 3.6, 0]) * .5 + [0, .35, 0])); ce.append(2 + (r.random(n) < .55))
    C = np.concatenate(C); cr = cards(C, np.concatenate(N), np.concatenate(Z), np.concatenate(ce), r.random(len(C)) * 6.28, np.concatenate(U), f32([1.28, 1.12, 1.12]) * (.88 + .2 * r.random((len(C), 1)))); n2 = 520; ii = r.integers(len(C), size=n2); u2 = np.concatenate(U)[ii]; q2 = C[ii] + u2 * (.22 + .2 * r.random((n2, 1))); cr2 = cards(q2, unit(u2 + r.normal(size=(n2, 3)) * .7), .34 + .22 * r.random(n2), 3, r.random(n2) * 6.28, u2, f32([1.42, 1.22, 1.2]) * (.9 + .2 * r.random((n2, 1)))); cr = join([cr, cr2])
    cr.flag[:] = 9; cr = at3(cr, SK); Le.append(cr)
    # 四块花瓣石（矮石头，牌子立在上面）
    for i in range(4): px, pz = PE[0] - 1.35 + i * .9, PE[1] - abs(i - 1.5) * .12; So.append(rock(330 + i, (.36, .30, .30), .8, tris=700, cracks=0).move((px, .0, pz), quat([0, 1, 0], i * 1.7)))
    # 散落的小石头、花
    ok = lambda q: (np.min([dseg(q, A, B) - w for A, B, w in paths], 0) > .1) & (np.hypot(*(q - SK).T) > .8) & (np.hypot(*(q - HP).T) > 1.2) & (np.abs(q[:, 0] - PE[0]) + np.abs(q[:, 1] - PE[1]) * 2 > 2); q = patchy(scatter(r, ISLE_R - .1, 7400, ok), 31, .30, .12); Le.append(tufts(r, q, (.12, .34), 8, (1.3, 1.12, 1.1), 31)); q = scatter(r, ISLE_R - .3, 160, ok, .35); Le.append(meadow(r, q, 31, (18, 16, 21, 10), .35))
    harp = []
    for i in range(3): m = stone_slab(340 + i, .74, 1.0 + i * .17, .44, (.98, 1, 1.05), rec=((1.0 + i * .17) * .60, .265)); s = poly(sym(i, .215), .165, .1915, SYMC[i]); s.p[:, 1] += (1.0 + i * .17) * .60; s.flag[:] = 2; m2 = join([m, s]); m2.gid = 20 + i; harp.append(m2)
    H = []; HL = []
    for i, m in enumerate(harp): a = (i - 1) * .85; h = m.copy().move((HP[0] + a, 0, HP[1] + .1 - abs(i - 1) * .12), quat([0, 1, 0], -(i - 1) * .3)); H.append(h)
    # 会跳的树根
    pr = Sculpt(.012, 2.5, 2); PP = []
    for j in range(3): p, _ = spline([(-.95, -.12, .05 * j), (-.55, .42 - j * .05, -.08 + .08 * j), (.05, .62 - .06 * j, .07 - .06 * j), (.6, .36, -.06 + .05 * j), (1.0, -.14, .02)], 18); rr = np.full(18, .15 - .03 * j) * (1 + .15 * np.sin(np.arange(18) + j)); PP.append((p, rr)); [pr.cap(p[i], p[i + 1], rr[i], rr[i + 1], .04, 0, j) for i in range(17)]
    v, t = pr.mesh(.028, 2600); V, T, uv, w = tree7.bark_uv(v, t, pr, PP, .8); nn, _ = pr.grad(V, .006); pul = Mesh(V, T, nn, uv, 'bark', 'moss', col=(1.25, 1.02, .85)); pul.w = f32(np.clip(nn[:, 1] - .6, 0, 1)); sk_, lk_ = skirt(r, ISLE_R, (1.25, 1.15, .95), g, paths=paths); So += sk_ + pebbles(r, edgeq(r, paths, ISLE_R, 22)); Le += lk_ + [verge(r, paths, ISLE_R, 700, (1.2, 1.08, 1.05), 31)[0]]; L = LEAFY(Le); G = GRASS(Le); pu2 = pul.copy().move((PU[0], 0, PU[1])); bake([to, bo, tr, *So, *H, L, pu2], La, free=[G], rays=128); L = bill(join([L, sit(G)]))
    for i, (m, h) in enumerate(zip(harp, H)): m.lit = h.lit; m.p += f32([[0, 0, 0], [1.13, .47, 2.2], [2.41, 1.31, .9]][i])
    pul.lit = pu2.lit; tw = []
    for i in range(3):
        d = np.array([(-1.9, .35, .9), (-.55, .55, 1.7), (.95, .35, 1.7)][i]); p, _ = spline([(0, 0, 0), d * .5 + [0, .16, 0], d], 9); b = tube(p, np.r_[.27, .17, .13, np.linspace(.105, .03, 6)], 'cbark', 9, (1, .6), (.82, .76, .78)); n = 46; u = unit(r.normal(size=(n, 3))); q = d * (.72 + .36 * r.random((n, 1))) + [0, .12, 0] + u * np.array([.42, .3, .42]); f = cards(q, unit(u + r.normal(size=(n, 3)) * .5), .5 + .25 * r.random(n), 2 + (r.random(n) < .4), r.random(n) * 6.28, unit(u + [0, .5, 0]), (1.3, 1.12, 1.12)); f.flag[:] = 9; bake([b, f], (), [tr.copy().move((-SK[0] + .2, -2.5 - (.35 if i == 1 else 0), -SK[1] - .2))], rays=64); b.lit[:, 0] = np.maximum(b.lit[:, 0], .50); b.lit[:, 2] = np.maximum(b.lit[:, 2], .30); b.lit[:, 1] = np.minimum(b.lit[:, 1], .16); b.lit[:, 3] = 3; tw.append((b, bill(f)))
    save('cherry', dict(solid=at(join([bo, tr, *So]), c), ground=at(to, c), leaf=at(L, c), harp=harp, pulse=pul, twigs=tw, lamps=La))
def leafgeo(kind, s):
    """一片叶子：0 心形、1 三片圆叶、2 五角星形；中间一道折，叶脉颜色浅一点"""
    a = np.linspace(-np.pi, np.pi, [16, 21, 20][kind] + 1)[:-1]
    if kind == 0: R = np.interp(np.abs(a), [0, .35, .8, 1.5, 2.2, 2.75, np.pi], [1.12, .86, .78, .74, .72, .62, .22])
    elif kind == 1: R = .30 + .66 * np.maximum.reduce([np.clip(np.cos((np.arctan2(np.sin(a - c), np.cos(a - c))) * 1.45), 0, 1) ** .55 for c in (0, 2.094, -2.094)])
    else: d = np.min([np.abs(np.arctan2(np.sin(a - c), np.cos(a - c))) for c in (0, 1.05, -1.05, 2.15, -2.15)], 0); R = np.interp(d, [0, .28, .52], [1.08, .62, .46]) * np.interp(np.abs(a), [0, 1.6, 2.6, np.pi], [1.05, .95, .62, .34])
    x = np.sin(a) * R; y = -np.cos(a) * R; m = len(a); P = np.concatenate([[[0, 0, .07]], np.stack([x, y, .02 - np.abs(x) * .24 - np.clip(-y, 0, 2) ** 2 * .10], 1)]) * s; q = np.arange(m); b = (q + 1) % m; t = np.stack([0 * q, 1 + q, 1 + b], 1); nn = normals(f32(P), i32(t))
    if nn[0, 2] < 0: t = t[:, ::-1]; nn = -nn
    col = f32([(.26, .56, .13), (.40, .68, .12), (.09, .36, .17)][kind]) * np.r_[1.40, np.full(m, .92)][:, None]; f = Mesh(P, t, nn, None, 'paint', col=col, flag=1, gloss=.15); bk = Mesh(P, t[:, ::-1], -nn, None, 'paint', col=col * .72, flag=1); return join([f, bk])
# ======================= 小温室 =======================
def glass():
    c = np.array(ISLE['glass']); r = np.random.default_rng(400); loc = lambda p: np.array(p, float) - c; HO, RK, KI, T1, SP, PO = map(loc, ((-23.4, -14.6), (-20.6, -17.4), (-18.6, -14.8), (-16.6, -10.2), (-25.4, -10.4), (-20.4, -7.6))); en = loc(Q0['glass']); g = [float(np.arctan2(-DIR['glass'][0], -DIR['glass'][1]))]
    paths = [(en, KI + [.2, .8], .75), (KI + [0, .6], RK + [0, 1.3], .7), (KI, HO + [1.9, .4], .6), (T1 + [-.3, 1.2], KI, .6), (PO + [.5, -.6], T1 + [-.8, .6], .6), (SP + [1.2, .4], PO + [-.6, -.9], .55)]; to = top(ISLE_R, 41, paths, tint=(1.02, 1., .86)); dig(to, .010, -.014); bo = body(ISLE_R, 42, 8.2, 24000, (1.02, 1, .96)); So, Le, La = rimdecor(r, ISLE_R, g, 1, seed=4, tint=(1.05, 1.05, .9), bushes=1.25); Gl = []
    W = (1.0, 1.02, .98); x, z = HO; X, Zz, H = 1.55, 1.35, 2.15; ridge = 3.35; FR = []; wd = lambda a, b, w=.09, s=0: FR.append(beam(np.array(a) + [x, 0, z], np.array(b) + [x, 0, z], w, layer='paint', col=W, seed=s))
    So.append(rbox(3.42, .34, 3.02, .05, 'block', (1, .98, .95), 3, .01, .45).move((x, .12, z)))
    for sx in (-1, 1):
        for sz in (-1, 1): wd((sx * X, .28, sz * Zz), (sx * X, H, sz * Zz), .13, 5)
    for sz in (-1, 1): 
        for q in (-.52, .52): wd((q, .28, sz * Zz), (q, H, sz * Zz), .08, 7)
        for y in (.32, 1.05, H): 
            if not (sz > 0 and y == 1.05): wd((-X, y, sz * Zz), (X, y, sz * Zz), .10 if y != 1.05 else .065, 9)
            else: [wd((s * X, y, Zz), (s * .52, y, Zz), .065, 9) for s in (-1, 1)]
    for sx in (-1, 1): 
        for q in (-.45, .45): wd((sx * X, .28, q), (sx * X, H, q), .075, 11)
        for y in (.32, 1.05, H): wd((sx * X, y, -Zz), (sx * X, y, Zz), .10 if y != 1.05 else .065, 13)
        for q in (-1.55, -.52, .52, 1.55): wd((sx * 1.72, H - .08, q * .93) if False else (q, H - .02, sx * (Zz + .12)), (q, ridge, 0), .07, 15)
        wd((-X - .1, H * .5 + ridge * .5, sx * Zz * .5), (X + .1, H * .5 + ridge * .5, sx * Zz * .5), .05, 17); wd((sx * X, H, 0), (sx * X, ridge - .05, 0), .07, 18)
    wd((-X - .16, ridge, 0), (X + .16, ridge, 0), .13, 19); [So.append(lathe([(.001, 0), (.06, 0), (.045, .08), (.085, .16), (.05, .25), (.001, .34)], 'paint', 10, col=W).move((x + s * (X + .1), ridge + .05, z))) for s in (-1, 1)]
    # 拱门
    a = np.linspace(0, np.pi, 11); arc = np.stack([np.cos(a) * .52, 1.55 + np.sin(a) * .5, 0 * a + Zz + .03], 1); So.append(tube(arc + [x, 0, z], .05, 'paint', 7, col=W)); [So.append(tube(np.array([[x + s * .52, .28, z + Zz + .03], [x + s * .52, 1.55, z + Zz + .03]]), .05, 'paint', 7, col=W)) for s in (-1, 1)]
    def pane(q): q = f32(q) + f32([x, 0, z]); n = unit(np.cross(q[1] - q[0], q[2] - q[0])); Gl.append(Mesh(q, [[0, 1, 2], [0, 2, 3]], np.tile(n, (4, 1)), [[0, 0], [1, 0], [1, 1], [0, 1]], 'paint'))
    for s in (-1, 1): pane([(-X, .3, s * Zz), (X, .3, s * Zz), (X, H, s * Zz), (-X, H, s * Zz)]) if s < 0 else [pane([(q * X, .3, Zz), (q * .52, .3, Zz), (q * .52, H, Zz), (q * X, H, Zz)]) for q in (-1, 1)]; pane([(s * X, .3, -Zz), (s * X, .3, Zz), (s * X, H, Zz), (s * X, H, -Zz)]); pane([(-X - .1, H, s * (Zz + .1)), (X + .1, H, s * (Zz + .1)), (X + .1, ridge, 0), (-X - .1, ridge, 0)])
    # 里面：两层花架、花盆、一盏吊灯
    for y in (.55, 1.05): So.append(rbox(2.7, .05, .42, .015, 'wood', (.95, .9, .8), 21, .003).move((x, y, z - .95)))
    for i in range(9): q = (x - 1.15 + (i % 5) * .57 + (.25 if i > 4 else 0), .575 if i < 5 else 1.075, z - .95 + r.normal() * .04); p1, p2 = pot(r, q, .13 + .05 * r.random(), [6, 7, 10, 6, 7][i % 5], [(1.25, .62, .42), (.55, .85, 1.0), (1.2, 1.15, .95)][i % 3]); So.append(p1); Le.append(p2)
    for s in (-1, 1): Le.append(bush(r, (x + s * 1.05, .28, z + .25), .5, [6, 7][s > 0], (1.05, 1.1, .9))); p1, p2 = pot(r, (x + s * .95, .28, z + .85), .2, 10); So.append(p1); Le.append(p2)
    b, l = bell(r, x, z, 1.9, .01, 14, 0, 1.6); lm = lathe([(.02, .16), (.12, .12), (.15, .0), (.12, -.12), (.02, -.15)], 'paint', 12, col=(1.8, 1.4, .8), flag=2).move((x, 2.25, z)); lm.fg = 14; So.append(lm); So.append(tube([(x, 2.38, z), (x, 3.3, z)], .015, 'metal', 5)); La.append((x, 2.1, z, 3.6, .16, 14))
    # 藤架
    for i, a in enumerate((-2.55, -.82, .82, 2.55)): So += [beam((RK[0] + a, -.1, RK[1]), (RK[0] + a + r.normal() * .02, 2.72, RK[1]), .15, .14, 'wood', (.92, .84, .74), 30 + i), rock(431 + i, (.24, .16, .22), .8, tris=260, cracks=0).move((RK[0] + a, -.05, RK[1] + .02))]
    for j, (y, w) in enumerate(((2.58, .14), (1.92, .09))): So.append(beam((RK[0] - 2.85, y, RK[1] + .02), (RK[0] + 2.85, y + .02, RK[1] + .02), w, layer='wood', col=(1., .9, .78), seed=40 + j))
    for a in np.arange(-2.6, 2.7, .87): So.append(beam((RK[0] + a, 2.68, RK[1] - .5), (RK[0] + a, 2.70, RK[1] + .55), .07, layer='wood', col=(.9, .8, .7), seed=int(a * 10) + 60))
    # 三种藤各挂一块圆木牌，叶子的画贴在牌上
    for i, a in enumerate((-1.6, 0, 1.6)): So += [lathe([(.001, -.05), (.265, -.05), (.290, -.02), (.290, .028), (.262, .042), (.246, .022), (.001, .022)], 'wood', 20, (4, .5), col=(1.0, .86, .70)).move(q=quat([1, 0, 0], np.pi / 2)).move((RK[0] + a, 2.92, RK[1] + .42)), beam((RK[0] + a, 2.55, RK[1] + .10), (RK[0] + a, 2.80, RK[1] + .36), .06, layer='wood', col=(.82, .72, .58), seed=80 + i)]
    # 老树根做的水槽口、石台、实验桌
    So.append(lathe([(.62, -.1), (.60, .3), (.50, .55), (.60, .82), (.62, .9), (.50, .92), (.44, .86), (.40, .8), (.001, .8)], 'block', 14, (3, .6), col=(.95, .98, 1.02)).move((SP[0], 0, SP[1]))); st = lathe([(.56, -.1), (.50, .06), (.40, .16), (.36, .42), (.44, .60), (.50, .68), (.48, .72), (.001, .72)], 'rock', 16, (3, .7), col=(1.1, 1.08, 1.0)).move((PO[0], 0, PO[1])); So.append(st)
    tb = lambda q, y, seed: [rbox(1.8, .08, .86, .02, 'wood', (1.05, .95, .82), seed, .004, .7, seg=2).move((q[0], y, q[1]))] + [beam((q[0] + sx * .74, -.05, q[1] + sz * .3), (q[0] + sx * .72, y - .03, q[1] + sz * .3), .085, layer='wood', col=(.85, .76, .66), seed=seed + 1) for sx in (-1, 1) for sz in (-1, 1)] + [beam((q[0] - .72, .28, q[1]), (q[0] + .72, .28, q[1]), .06, layer='wood', col=(.8, .72, .62), seed=seed + 7)]; So += tb(T1, .72, 70); tl = quat([1, 0, 0], .32)
    for s in (-1, 1): 
        q = (T1[0] + s * .44, .93, T1[1]); So.append(join([rbox(.70, .05, .62, .012, 'wood', (.8, .7, .6), 80), *[rbox(.70, .15, .045, .012, 'wood', (.95, .84, .7), 81 + k).move((0, .05, k * .3)) for k in (-1, 1)], *[rbox(.045, .15, .62, .012, 'wood', (.95, .84, .7), 84 + k).move((k * .34, .05, 0)) for k in (-1, 1)], rbox(.62, .11, .54, .03, 'dirt', (.95, .85, .75), 88, .02, .8).move((0, .045, 0))]).move(q=tl).move(q))
        if s < 0: 
            for _ in range(34): u, v = (r.random(2) - .5) * [.56, .48]; w = rotq(tl, np.array([[u, .1, v]]))[0]; a = r.random() * 3; Le.append(cards([w + q], [[np.sin(a), 0, np.cos(a)]], .22, 8, 0, [[0, 1, .2]], (1.35, 1.3, 1.1), pivot=0))
    # 园子里的小东西：浇水壶、铲子、花圃、蘑菇
    for i, (px, pz) in enumerate(((-6.0, -1.2), (-5.9, 4.0), (2.7, 5.9), (5.9, -2.6), (4.9, 4.4))): Le.append(bush(r, (px, -.02, pz), .5 + .2 * r.random(), [6, 7, 6, 7, 6][i], (1.05, 1.05, .9))); q = np.array([[px, pz]]) + r.normal(size=(9, 2)) * .5; q = q[np.hypot(*q.T) < 7.3]; Le.append(meadow(r, q, 41, f=.35))
    can = join([lathe([(.001, 0), (.17, 0), (.18, .02), (.15, .28), (.14, .30), (.13, .28), (.001, .27)], 'metal', 14, col=(.62, .95, 1.1)), tube(spline([(.14, .08, 0), (.28, .16, 0), (.40, .33, 0)], 8)[0], np.linspace(.035, .022, 8), 'metal', 7, col=(.62, .95, 1.1)), tube(spline([(-.13, .26, 0), (-.27, .27, 0), (-.27, .1, 0), (-.17, .06, 0)], 10)[0], .014, 'metal', 6, col=(.6, .9, 1.05))]); So.append(can.move((T1[0] + 1.25, 0, T1[1] + .35), quat([0, 1, 0], .7)))
    ok = lambda q: (np.min([dseg(q, A, B) - w for A, B, w in paths], 0) > .1) & ((np.abs(q[:, 0] - HO[0]) > 1.8) | (np.abs(q[:, 1] - HO[1]) > 1.6)) & (np.hypot(*(q - SP).T) > .75) & (np.hypot(*(q - PO).T) > .6); q = scatter(r, ISLE_R - .1, 4200, ok); Le.append(tufts(r, q, (.13, .28), 8, (1.36, 1.28, 1.05), 41)); q = scatter(r, ISLE_R - .3, 170, ok, .4); Le.append(meadow(r, q, 42, f=.35))
    # 三种藤：每一把单独能动
    V = []
    for i, ce in enumerate((12, 14, 13)):
        ms = []; n = [3, 3, 4][i]; W = [.34, .36, .26][i]
        for k in range(n):
            x0 = (k - (n - 1) / 2) * W; ph = r.random() * 6; p = np.array([[x0 + .06 * np.sin(y * 3.2 + ph), -y, .04 + .05 * np.cos(y * 2.6 + ph)] for y in np.linspace(0, 2.02 + .1 * r.normal(), 16)]); ms += [tube(p, np.linspace(.030, .012, 16), 'bark', 6, (1, 1), col=(1.15, .95, .62)), tube(p + np.stack([.035 * np.cos(np.linspace(0, 16, 16)), 0 * p[:, 0], .035 * np.sin(np.linspace(0, 16, 16))], 1), np.linspace(.018, .008, 16), 'bark', 5, (1, 1), col=(.95, 1.05, .55))]
            for iy, y in enumerate(np.arange(.06, 2.05, [.088, .096, .078][i])): j = min(15, int(y / 2.05 * 15)); s0 = 1 if iy % 2 else -1; ms.append(leafgeo(i, ([.21, .21, .18][i] if iy % 5 == 2 else [.135, .135, .12][i]) * (.82 + .36 * r.random())).move(q=quat([0, 0, 1], -s0 * (.55 + .5 * r.random()) + r.normal() * .15)).move(q=quat([1, 0, 0], -.30 + .25 * r.normal())).move(q=quat([0, 1, 0], s0 * (.15 + .35 * r.random()))).move(p[j] + [s0 * (.05 + .09 * r.random()), 0, .03 + .08 * r.random()]).tint(.80 + .42 * r.random()))
        if i == 0:
            for _ in range(7): y = .2 + 1.7 * r.random(); f = lathe([(.018, 0), (.03, .05), (.055, .10), (.105, .135), (.10, .145), (.03, .07), (.001, .05)], 'paint', 12, flag=1, col=(.62, .58, 1.35)); f2 = lathe([(.03, .078), (.001, .058)], 'paint', 8, flag=1, col=(1.5, 1.45, 1.1), up=True); ms += [q.move(q=quat([1, 0, 0], 1.35 + .3 * r.normal())).move(((r.random() - .5) * .8, -y, .16)) for q in (f, f2)]
        V.append(join(ms))
    VP = [v.copy().move((RK[0] + d, 2.5, RK[1] + .12)) for v, d in zip(V, (-1.6, 0, 1.6))]; sk_, lk_ = skirt(r, ISLE_R, (1.25, 1.15, .95), g, paths=paths); So += sk_ + pebbles(r, edgeq(r, paths, ISLE_R, 22)); Le += lk_ + list(verge(r, paths, ISLE_R, 900, (1.26, 1.2, 1.0), 41)); L = LEAFY(Le); G = GRASS(Le); gl = join(Gl); bake([to, bo, *So, L, *VP, gl], La, FR, free=[G], rays=110); bake([], La, [to, bo], free=FR, rays=110); So += FR; L = join([L, sit(G)]); [setattr(v, 'lit', p.lit) for v, p in zip(V, VP)]
    for m in So: m.lit[m.flag == 2, 3] = 14 if hasattr(m, 'fg') else 1
    save('glass', dict(solid=at(join([bo, *So]), c), ground=at(to, c), leaf=at(L, c), lamps=La, items={'vine0.leaf_': V[0]} and {'gvine0': V[0], 'gvine1': V[1], 'gvine2': V[2], 'sky.glass_house': at(gl, c)}))
def rootpipe():
    """雪地水车到小温室的空心老树根：上面敞着口，水从里面流"""
    a, b = np.array([-22.6, -41.4]), np.array([-25.6, -17.6]); L0 = np.linalg.norm(b - a); r = np.random.default_rng(450); S = Sculpt(.05, .9, 3); z = np.linspace(-L0 / 2 - .4, L0 / 2 + .3, 30); P = []; x = np.sin(z * .26) * .42; p = np.stack([x, -.50 + np.sin(z * .4 + 1) * .05, z], 1); rr = .60 + .07 * np.sin(z * .9) + .05 * r.normal(size=30); P.append((p, rr)); [S.cap(p[i], p[i + 1], rr[i], rr[i + 1], .1, 0, 0) for i in range(29)]
    for j in range(4): ph = j * 1.57; q = np.stack([x + np.cos(z * .55 + ph) * .52, -.55 + np.sin(z * .55 + ph) * .46, z], 1); q[:, 1] = np.minimum(q[:, 1], -.12); w = np.full(30, .13); P.append((q, w)); [S.cap(q[i], q[i + 1], w[i], w[i + 1], .06, 0, j + 1) for i in range(29)]
    [S.box(((p1[0] + p2[0]) / 2, .22, (p1[2] + p2[2]) / 2), (.27, .30, np.hypot(*(p2 - p1)[[0, 2]]) / 2 + .12), .08, .05, quat([0, 1, 0], float(np.arctan2(p2[0] - p1[0], p2[2] - p1[2]))), op=1) for p1, p2 in zip(p[:-1], p[1:])]
    v, t = S.mesh(.07, 13000); V, T, uv, w = tree7.bark_uv(v, t, S, P, .5); nn, _ = S.grad(V); cx = S.convex(V, nn, .08); m = Mesh(V, T, nn, uv, 'bark', 'moss', col=(1.1, 1.02, .9)); m.c *= (1 + np.clip(cx * .8, -.4, .35))[:, None]; m.w = f32(np.clip((nn[:, 1] + noise(V, 1.1, 3) * .7 - .4) * 1.5, 0, 1) * .85); yaw = float(np.arctan2(b[0] - a[0], b[1] - a[1])); r2 = []
    for i in range(9): zz = -L0 / 2 + 1.5 + i * (L0 - 3) / 8; r2.append(bush(r, (np.sin(zz * .26) * .42 + (.5 if i % 2 else -.5), -.25, zz), .3, [6, 7][i % 3 == 0]))
    m.move(q=quat([0, 1, 0], yaw)).move(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)); lf = join(r2).move(q=quat([0, 1, 0], yaw)).move(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)); T0 = tree(); bake([m, lf], (), [T0['crown'].copy().move((0, 0, -30))], rays=80); save('pipe', dict(solid=m, leaf=lf))
# ======================= 雪地水车 =======================
def shrink(P, d):
    """把一圈轮廓往里收一点"""
    P = np.asarray(P, float); a = np.roll(P, 1, 0); b = np.roll(P, -1, 0); area = (P[:, 0] * b[:, 1] - b[:, 0] * P[:, 1]).sum(); e1 = unit(P - a); e2 = unit(b - P); n1 = np.stack([e1[:, 1], -e1[:, 0]], 1); n2 = np.stack([e2[:, 1], -e2[:, 0]], 1); n = n1 + n2; n = n / np.maximum((n * n1).sum(1, keepdims=True), .35) * (1 if area > 0 else -1); return P - n * d
def slabpoly(P, y0, y1, bev, layer, col):
    """一块按轮廓切出来的石板，上沿倒角"""
    import mapbox_earcut as ec
    P = np.asarray(P, float); b = np.roll(P, -1, 0)
    if (P[:, 0] * b[:, 1] - b[:, 0] * P[:, 1]).sum() < 0: P = P[::-1]
    n = len(P); Q = shrink(P, bev); b = np.roll(P, -1, 0); e = unit(b - P); N = np.stack([e[:, 1], -e[:, 0]], 1); Np = np.roll(N, 1, 0); Nn = np.roll(N, -1, 0); sm = lambda x, y: np.where((x * y).sum(1, keepdims=True) > .8, unit(x + y), x); nA, nB = sm(N, Np), sm(N, Nn); qb = np.roll(Q, -1, 0); V, NN, T = [], [], []; z = lambda p, y: np.c_[p[:, 0], np.full(n, y), p[:, 1]]; up = lambda q, k: unit(np.c_[q[:, 0], np.full(n, k), q[:, 1]])
    for p0, p1, r0, r1, u0, u1, k0, k1 in ((P, b, P, b, y0, y1 - bev, 0, .25), (P, b, Q, qb, y1 - bev, y1, .4, 2.2)): o = sum(len(v) for v in V); V += [z(p0, u0), z(p1, u0), z(r1, u1), z(r0, u1)]; NN += [up(nA, k0), up(nB, k0), up(nB, k1), up(nA, k1)]; i = np.arange(n) + o; T += [np.stack([i, i + 2 * n, i + n], 1), np.stack([i, i + 3 * n, i + 2 * n], 1)]
    o = sum(len(v) for v in V); t = ec.triangulate_float32(Q.astype(np.float32), np.array([n], np.uint32)).reshape(-1, 3).astype(np.int64); V.append(z(Q, y1)); NN.append(np.tile([0., 1, 0], (n, 1))); T.append(t + o); V, NN, T = map(np.concatenate, (V, NN, T)); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fl = (f * NN[T[:, 0]]).sum(1) < 0; T[fl] = T[fl][:, ::-1]; return Mesh(V, T, NN, None, layer, col=col, flag=1)
def mound(r, w, h, q):
    """圆圆的一小堆雪，边上贴着地面化开"""
    m = lathe([(1.32, -.12), (1.16, -.01), (1.04, .06), (.94, .15), (.82, .27), (.70, .41), (.56, .56), (.42, .69), (.28, .80), (.14, .865), (.001, .88)], 'snow', 40, flag=1, col=(1.0, 1.01, 1.03)); a = np.arctan2(m.p[:, 0], m.p[:, 2]); k = 1 + .16 * np.sin(a * 2 + r.random() * 6) + .08 * np.sin(a * 5 + r.random() * 6); m.p = m.p * np.stack([k * w, np.full(len(k), h), k * w * .8], 1).astype(np.float32); rr = np.hypot(m.p[:, 0], m.p[:, 2]) / w; m.n = f32(unit(np.stack([m.p[:, 0] / w * h * 1.6, 0 * a + w * .55, m.p[:, 2] / w * h * 1.6], 1))); return m.move(q=quat([0, 1, 0], r.random() * 6)).move((q[0], q[2] if len(q) > 2 else 0, q[1]))
def bough(br, r, ky, y0, h, q=None):
    """枝上盖的雪：顺着枝的屋顶形铺一条，中间厚、边上薄，尖上收住"""
    C, N, K, X, Z = br; m = len(C); t = np.linspace(0, 1, 6); u = np.array([-1, -.6, 0, .6, 1.]); w = .74 * np.sin(np.pi * np.clip(t * .88 + .10, 0, 1)) ** .7; a = u[None] * w[:, None]; b = np.repeat((-.72 + 1.62 * t)[:, None], 5, 1); up = .035 + .085 * np.sqrt(1 - u ** 2)[None] * np.sin(np.pi * np.clip(t * .9 + .06, 0, 1))[:, None] ** .5 - .05 * (np.abs(u) == 1)[None]
    Zz = Z[:, None, None, None]; jit = 1 + .22 * r.normal(size=(m, 1, 1)); P = C[:, None, None] + X[:, None, None] * Zz * (a[None] * .40 * jit)[..., None] + K[:, None, None] * Zz * (b * .5)[None, ..., None] + N[:, None, None] * Zz * (up[None] - .24 * np.abs(a[None] * jit))[..., None]; g = grid(6, 5); T = (np.arange(m)[:, None, None] * 30 + g[None]).reshape(-1, 3); keep = np.repeat(r.random(m) < .84, len(g)); P = P.reshape(-1, 3); sn = Mesh(P, T[keep], None, None, 'snow', flag=1, col=(1.30, 1.24, 1.14))
    if (sn.n * np.repeat(N, 30, 0)).sum(1).mean() < 0: sn.t = sn.t[:, ::-1]; sn.n = -sn.n
    if q is not None: sn.move(q=q)
    sn.p[:, 1] = sn.p[:, 1] * ky + h * y0; return sn
def snowpine(r, h):
    """雪松：枝往下垂，一层压一层，每根枝上面盖着一条雪"""
    a, b = pine(r, h, 6, 0, (.86, 1.0, 1.02), .30); c, d = pine(r, h * .985, 5, 0, (.72, .88, .92), .27); q = quat([0, 1, 0], .5); sn = [bough(b.br, r, .93, .06, h), bough(d.br, r, .90, .05, h, q)]; d.move(q=q); b.p[:, 1] = b.p[:, 1] * .93 + h * .06; d.p[:, 1] = d.p[:, 1] * .90 + h * .05
    sn += [lathe([(.001, -.012), (.020, -.008), (.022, .002), (.012, .014), (.001, .018)], 'snow', 7, col=(1.25, 1.22, 1.15)).move(k=h * k).move((h * .012 * np.sin(j * 2.4), h * y, h * .012 * np.cos(j * 2.4))) for j, (y, k) in enumerate(((.955, 1.25), (.995, .95), (1.03, .6)))]; return a, join([b, d]), join(sn)
def heap(r, x, z, R, h, layer='dirt', col=(.80, .72, .64)):
    """柱脚、石头脚下堆的一圈土：把底边盖住，看着是埋进去的"""
    m = lathe([(1.35, -.6), (1.12, .10), (.86, .55), (.55, .92), (.001, 1.)], layer, 12, flag=1, col=col); a = np.arctan2(m.p[:, 0], m.p[:, 2]); k = 1 + .16 * np.sin(a * 2 + r.random() * 6) + .10 * np.sin(a * 3 + r.random() * 6); m.p = f32(m.p * np.stack([k * R, np.full(len(k), h), k * R], 1)); m.n = f32(unit(np.stack([m.p[:, 0] / R * h * 1.4, 0 * a + R * .6, m.p[:, 2] / R * h * 1.4], 1))); return m.move((x, 0, z))
def snowcap(r, w, d, y, h=.12, c=(0, 0), step=.09):
    """盖在东西顶上的一层雪：边上圆、往下垂一点"""
    n1, n2 = max(4, int(w / step)), max(4, int(d / step)); X, Z = np.meshgrid(np.linspace(-1, 1, n1), np.linspace(-1, 1, n2), indexing='ij'); x, z = X.ravel(), Z.ravel(); e = (np.abs(x) ** 3.2 + np.abs(z) ** 3.2) ** (1 / 3.2); k = np.clip((1 - e) / .45, 0, 1); x = x / np.maximum(1, (np.abs(x) ** 3.2 + np.abs(z) ** 3.2) ** (1 / 3.2)); z = z / np.maximum(1, (np.abs(X.ravel()) ** 3.2 + np.abs(z) ** 3.2) ** (1 / 3.2)); p = np.stack([x * w / 2 * 1.06, h * (np.sqrt(k) * .9 + .1) - .06 * (k < .01), z * d / 2 * 1.06], 1); s = r.random() * 90; p[:, 1] += noise(p + s, 2.5, 2) * h * .22 * (k > 0); m = Mesh(p, grid(n1, n2)[:, ::-1], None, None, 'snow', flag=1); 
    if m.n[:, 1].mean() < 0: m.t = m.t[:, ::-1]; m.n = -m.n
    return m.move((c[0], y, c[1]))
def arch(a, b, w, h):
    """架在两座小石拱上的水槽"""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); m = [rbox(L, .10, w, .03, 'rock', (1.12, 1.10, 1.06), 1, .006, .6).move((0, h - .19, 0)), *[rbox(L, .17, .10, .028, 'rock', (1.16, 1.14, 1.1), 2 + s, .006, .6).move((0, h - .075, s * (w / 2 - .05))) for s in (-1, 1)]]
    for x in (-L / 2 + .13, L / 2 - .13): m += [rbox(.24, h - .20, w - .06, .04, 'block', (1.05, 1.05, 1.06), 7, .008, .6).move((x, (h - .24) / 2, 0)), rbox(.34, .10, w + .06, .03, 'rock', (1.0, .99, .96), 8, .006, .6).move((x, .03, 0))]
    n = 9
    for k in range(n): t = (k + .5) / n * np.pi; R = L / 2 - .25; m.append(rbox(np.pi * R / n * 1.02 + .02, .13, w - .08, .02, 'rock', f32([1.1, 1.07, 1.02]) * (.9 + .02 * (k % 3) * 3), 20 + k, .004, .6).move(q=quat([0, 0, 1], np.pi / 2 - t + np.pi)).move((-np.cos(t) * (R + .04), h - .32 - R + np.sin(t) * (R + .04), 0)))
    y = float(np.arctan2(-(b - a)[1], (b - a)[0])); return [q.move(q=quat([0, 1, 0], y)).move(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)) for q in m]
def spout(p, HGT=1.155):
    """最后一座石台外面接水的石嘴：下面一根石柱托着"""
    c = (1.14, 1.12, 1.08); z = p[1] + .84; return [rbox(.42, .07, .18, .022, 'rock', c, 31, .004, .6).move((p[0], HGT - .15, z)), *[rbox(.075, .15, .18, .022, 'rock', c, 32 + s, .004, .6).move((p[0] + s * .165, HGT - .085, z)) for s in (-1, 1)]]
def trough(a, b, w=.5, h=1.1, layer='block', col=(.95, 1, 1.08)):
    """石水槽：两边高、中间有沟"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; ln = np.linalg.norm(d); yaw = float(np.arctan2(d[0], d[1])); m = join([rbox(w, h - .12, ln, .03, layer, col, 1, .008, .55, along=2, seg=3).move((0, (h - .12) / 2 - .02, 0)), *[rbox(.13, .16, ln, .025, layer, np.array(col) * 1.06, 2 + s, .008, .55, along=2, seg=3).move((s * (w / 2 - .065), h - .07, 0)) for s in (-1, 1)]]); return m.move(q=quat([0, 1, 0], yaw)).move(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2))
PDR = lambda u: -.80 + .42 * u       # 枝往下垂多少：下面的垂得多
PR = lambda h, w, u: h * w * (1 - u) ** .92 + h * .045
def pine(r, h, layers=6, snow=0., tint=(1, 1, 1), w=.36):
    """针叶树：一层层往下垂的枝，像屋顶一样对折，从侧面看也是满的；顶上一根竖着的尖"""
    So = [tube(np.array([[0, -.2, 0], [.02 * h * .1, h * .5, 0], [0, h * .97, 0]]), [h * .038, h * .024, .01], 'bark', 7, (1, .5), (.8, .74, .68))]; C, N, Z, U, K = [], [], [], [], []; layers = int(layers * 1.25 + 1)
    for l in range(layers):
        u = l / (layers - 1); y = h * (.20 + .77 * u ** .94); R = PR(h, w, u); n = int(8.4 - 3 * u)
        for i in range(n):
            a = (i + l * .5 + r.random() * .35) / n * 6.283; out = np.array([np.sin(a), 0, np.cos(a)]); dr = PDR(u) + r.normal() * .07; d = unit(out + [0, dr, 0]); s = R * (1.20 + .20 * r.random()); nn = unit(np.cross(np.cross(d, [0, 1, 0]), d)); nn = nn if nn[1] > 0 else -nn; C.append(np.array([0, y, 0]) + d * s * .5); N.append(nn); Z.append(s); K.append(d); U.append(unit(out * .75 + [0, .65, 0]))
    C, N, K, U = map(np.array, (C, N, K, U)); Z = np.array(Z); X = unit(np.cross(K, N)); V = np.stack([C + X * Z[:, None] * a * .40 + K * Z[:, None] * b * .5 + N * (-.24 * Z[:, None] * (abs(a))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1); m = len(C); P = np.concatenate([V, (C - K * Z[:, None] * .5)[:, None], (C + K * Z[:, None] * .5)[:, None]], 1).reshape(-1, 3); T = (np.arange(m)[:, None] * 6 + np.array([[0, 4, 5, 0, 5, 3, 4, 1, 2, 4, 2, 5]])).reshape(-1, 3); u0, v0 = 0., .25; e = .004; q = np.array([[u0 + e, v0 + .25 - e], [u0 + .25 - e, v0 + .25 - e], [u0 + .25 - e, v0 + e], [u0 + e, v0 + e], [u0 + .125, v0 + .25 - e], [u0 + .125, v0 + e]]); lf = Mesh(P, T, np.repeat(U, 6, 0), np.tile(q, (m, 1)), 0, flag=12); lf.op = .6; lf.c = f32(np.repeat(f32(tint) * (.86 + .28 * r.random((m, 1))), 6, 0)); 
    if snow: lf.c = lf.c * (1 + snow * np.repeat((r.random((m, 1)) * .5 + .5), 6, 0) * np.array([2.2, 1.6, 1.9]) * np.tile([[.2], [.2], [1], [1], [.1], [1.]], (m, 1)))
    P2, N2 = [], []; t = h * .17   # 树尖：三片竖着交叉的枝
    for k in range(3): a = k * 1.047 + r.random() * .4; x = np.array([np.cos(a), 0, -np.sin(a)]); b = np.array([0, h * .885, 0]); P2 += [b - x * t * .42, b + x * t * .42, b + x * t * .42 + [0, t, 0], b - x * t * .42 + [0, t, 0]]; N2 += [unit(np.array([np.sin(a), 1., np.cos(a)]))] * 4
    tp = Mesh(P2, np.concatenate([np.array([[0, 1, 2], [0, 2, 3]]) + 4 * k for k in range(3)]), N2, np.tile([[u0 + .25 + e, v0 + .25 - e], [u0 + .5 - e, v0 + .25 - e], [u0 + .5 - e, v0 + e], [u0 + .25 + e, v0 + e]], (3, 1)), 0, flag=12); tp.c = f32(np.tile(f32(tint) * .72, (12, 1))); lf = join([lf, tp]); lf.op = .6; lf.br = (C, N, K, X, Z)
    return join(So), lf
def wheel():
    c = np.array(ISLE['wheel']); r = np.random.default_rng(500); loc = lambda p: np.array(p, float) - c; WH, SL, TW, T2, SK, RP = map(loc, ((-24.2, -50.4), (-18.6, -51.2), (-14.8, -49.2), (-16.4, -45.2), (-21, -42.6), (-24.6, -46.6))); en = loc(Q0['wheel']); g = [float(np.arctan2(-DIR['wheel'][0], -DIR['wheel'][1]))]; SP = 1.6; slab = lambda i, j: SL + np.array([(j - 1) * SP, (i - 1) * SP])
    paths = [(en, SL + [.6, 2.9], .7), (SL + [0, 2.9], RP + [.4, .3], .6), (RP + [.6, .4], SK + [0, -.9], .55), (T2 + [0, .8], en, .5), (TW + [0, .9], en, .5)]; to = top(ISLE_R, 51, paths, 'snow', 'dirt', (1.02, 1.02, 1.02), step=.15); to.w = f32(to.w * .62 * np.clip((to.path - .02) / .22, 0, 1)); to.w[:] = np.clip(to.w * 1.15, 0, 1); dig(to, .042, -.014); d2 = np.hypot(*(to.q - WH).T); bo = body(ISLE_R, 52, 8.8, 24000, (.98, 1.03, 1.12), snow=True); So, Le, La = rimdecor(r, ISLE_R, g, 2, seed=5, tint=(.8, .95, .95), bushes=.12, rockcol=(.98, 1.03, 1.12), moss=1., snow=True); HGT = 1.155
    # 踩出来的雪沟边上堆起来的雪
    for _ in range(26): a = r.random() * 6.28; d = 7.1 * np.sqrt(r.random()); q = np.array([np.sin(a) * d, np.cos(a) * d]); s = .3 + .5 * r.random(); k = np.min([dseg(q[None], A, B)[0] - w for A, B, w in paths]); clear = min(np.hypot(*(q - WH)) - 2.0, np.max(np.abs(q - SL)) - 2.9, np.hypot(*(q - TW)) - 1.3, np.hypot(*(q - T2)) - 1.3, np.hypot(*(q - SK)) - .8, np.max(np.abs(q - (RP + [0, -.7])) - [2.2, .9])); k > .75 and .2 < clear < .75 and So.append(mound(r, s * 1.05, .10 + .10 * s, q))
    # 水车架子和轮子
    x, z = WH; wd = (.92, .84, .76)
    for s in (-1, 1): So += [beam((x - .75, -.1, z + s * .66), (x, 1.92, z + s * .60), .17, layer='wood', col=wd, seed=1), beam((x + .75, -.1, z + s * .66), (x, 1.92, z + s * .60), .17, layer='wood', col=wd, seed=2), beam((x - .5, .62, z + s * .64), (x + .5, .62, z + s * .64), .10, layer='wood', col=wd, seed=3), rbox(.36, .24, .24, .03, 'metal', (.55, .55, .6), 4).move((x, 1.80, z + s * .62)), snowcap(r, .4, .28, 1.92, .1, (x, z + s * .62))]
    ri = []; Rr = 1.5
    for s in (-1, 1):
        for k in range(10): a0, a1 = k / 10 * 6.283, (k + 1.04) / 10 * 6.283; ri.append(beam((np.cos(a0) * Rr, np.sin(a0) * Rr, s * .34), (np.cos(a1) * Rr, np.sin(a1) * Rr, s * .34), .17, .07, 'wood', (.98, .9, .78), k)); 
        for k in range(5): a = k / 5 * 3.1416; ri.append(beam((np.cos(a) * Rr, np.sin(a) * Rr, s * .30), (-np.cos(a) * Rr, -np.sin(a) * Rr, s * .30), .09, .06, 'wood', (.86, .78, .68), 20 + k))
    for k in range(10): a = (k + .5) / 10 * 6.283; ri.append(rbox(.44, .045, .76, .01, 'wood', (1.02, .92, .8), 30 + k, .004).move((Rr * 1.0, 0, 0), None).move(q=quat([0, 0, 1], a)))
    ri.append(lathe([(.001, -.6), (.10, -.6), (.10, -.42), (.24, -.42), (.24, .42), (.10, .42), (.10, .6), (.001, .6)], 'metal', 14, col=(.7, .66, .62)).move(q=quat([1, 0, 0], np.pi / 2))); rim = join(ri)
    x, z = WH; bz = z + .86; So += [beam((x - .98, 2.24, bz), (x + .20, 2.24, bz), .10, layer='wood', col=wd, seed=11), beam((x, 1.80, z + .62), (x + .06, 2.30, bz), .09, layer='wood', col=wd, seed=12), beam((x - .30, 1.62, z + .66), (x - .88, 2.22, bz), .08, layer='wood', col=wd, seed=13), *[lathe([(.036, -.03), (.044, 0), (.036, .03)], 'rope', 7, col=(1., .92, .76)).move(q=quat([0, 0, 1], np.pi / 2)).move((x - .4 + (i - 3.5) * .12, 2.24, bz)) for i in range(8)]]
    # 磨坊小木屋：在岛的外沿，屋顶压着雪
    hx0, hz0 = -6.9, -5.4; ho = []; 
    for i in range(7): y = .12 + i * .24; ho += [beam((-1.15, y, .9), (1.15, y, .9), .24, layer='wood', col=np.array([.86, .78, .7]) * (.9 + .15 * r.random()), seed=60 + i), beam((-1.15, y, -.9), (1.15, y, -.9), .24, layer='wood', col=(.8, .72, .64), seed=70 + i), beam((-1.0, y + .1, -1.05), (-1.0, y + .1, 1.05), .24, layer='wood', col=(.84, .76, .68), seed=80 + i), beam((1.0, y + .1, -1.05), (1.0, y + .1, 1.05), .24, layer='wood', col=(.84, .76, .68), seed=90 + i)]
    gb = Mesh([[-1.0, 1.75, .92], [1.0, 1.75, .92], [0, 2.85, .92], [-1.0, 1.75, -.92], [1.0, 1.75, -.92], [0, 2.85, -.92]], [[0, 1, 2], [4, 3, 5]], [[0, 0, 1]] * 3 + [[0, 0, -1]] * 3, [[0, 0], [1, 0], [.5, .6]] * 2, 'wood', col=(.8, .72, .64)); ho.append(gb)
    for s in (-1, 1): q = quat([0, 0, 1], -s * .80); ho += [rbox(1.75, .09, 2.5, .02, 'shingle', (.9, .85, .85), 5, 0, .5, along=2).move((s * .62, 2.30, 0), q), snowcap(r, 1.72, 2.55, 0, .2).move((0, 0, 0)).move((0, .05, 0)).move((s * .62, 2.32, 0), q)]
    ho += [rbox(.52, .52, .05, .01, 'paint', (1.9, 1.45, .8), 6, flag=2).move((0, 1.15, 1.03)), *[beam((sx * .30, .84, 1.05), (sx * .30, 1.46, 1.05), .07, layer='wood', col=(1, .92, .8), seed=7) for sx in (-1, 0, 1)], *[beam((-.33, y, 1.05), (.33, y, 1.05), .07, layer='wood', col=(1, .92, .8), seed=8) for y in (.84, 1.15, 1.46)]]; yaw = float(np.arctan2(-hx0, -hz0)); qh = quat([0, 1, 0], yaw); So += [m.move(q=qh).move((hx0, 0, hz0)) for m in ho]; w = rotq(qh, np.array([[0, 1.15, 1.3]]))[0] + [hx0, 0, hz0]; La.append((*w, 2.6, .2, 2)); So.append(rock(560, (1.9, 1.3, 1.7), 1., tris=1500, base=(.98, 1.03, 1.12), top='snow').move((hx0, -2.0, hz0)))
    # 看台、绳架、实验架、木桩
    x, z = TW; So += [beam((x + a * .52, -.1, z + b * .52), (x + a * .52, 1.34, z + b * .52), .13, layer='wood', col=wd, seed=100 + a * 3 + b) for a in (-1, 1) for b in (-1, 1)] + [rbox(1.28, .09, .24, .02, 'wood', np.array([1., .9, .78]) * (.9 + .2 * r.random()), 110 + i, .004).move((x, 1.355, z - .5 + i * .25)) for i in range(5)] + [beam((x - .52, .35, z + s * .52), (x + .52, 1.05, z + s * .52), .07, layer='wood', col=(.8, .72, .62), seed=120) for s in (-1, 1)] + [beam((x - .70 - i * 0, .2 + i * .28, z - .26), (x - .70, .2 + i * .28, z + .26), .06, layer='wood', col=(1, .9, .78), seed=130 + i) for i in range(4)] + [beam((x - .70, -.1, z + s * .28), (x - .70, 1.4, z + s * .28), .06, layer='wood', col=wd, seed=140) for s in (-1, 1)]
    zz = -47.3 - c[1]; So += [beam((-24.6 - c[0] - 1.85, .56, zz), (-24.6 - c[0] + 1.85, .58, zz), .15, layer='wood', col=wd, seed=150), *[beam((s - c[0], -.1, zz), (s - c[0], .72, zz), .16, layer='wood', col=wd, seed=151) for s in (-26.35, -22.85)], *[snowcap(r, .22, .22, .72, .07, (s - c[0], zz)) for s in (-26.35, -22.85)]]
    x, z = T2; So += [*[beam((x + s * .82, -.1, z), (x + s * .78, 1.66, z), .12, layer='wood', col=wd, seed=160) for s in (-1, 1)], beam((x - 1.0, 1.62, z), (x + 1.0, 1.62, z), .13, layer='wood', col=(1, .9, .78), seed=161), snowcap(r, 1.9, .17, 1.68, .07, (x, z))]
    for i in range(3): px = x - .5 + i * .5; So += [*[tube(spline([(px + (k - 1) * .035, 1.6, z), (px + (k - 1) * .05 * (1 if i != 1 else 2.2), 1.2, z), (px, .86, z)], 6)[0], .011, 'rope', 5) for k in range([1, 3, 3][i])], rock(570 + i, (.15, .13, .14), 0, tris=260, cracks=0, base=(.95, 1, 1.08)).move((px, .62, z))]
    x, z = SK; So += [beam((x, -.15, z), (x, 1.38, z), .24, layer='wood', col=wd, seed=170), mound(r, .27, .17, (x, z, 1.36)), rock(580, (.4, .22, .36), 1., tris=380, cracks=0, base=(.98, 1.03, 1.12), top='snow').move((x + .1, -.08, z - .1))]
    # 进水、出水的石槽；水往哪流用一块木头箭头指
    a0, b2 = slab(0, 0), slab(2, 2); ar = np.array([[-.36, -.062], [.07, -.062], [.07, -.16], [.38, 0], [.07, .16], [.07, .062], [-.36, .062]]); q0 = (a0[0] - 1.42, 1.62, a0[1] - .30); So += [poly(ar * [1.18, 1.42] + [-.01, 0], -.025, .025, (.86, .72, .56), 'wood', 1).move(q0), poly(ar, .025, .040, (.20, .62, 1.05), 'paint', 1).move(q0), beam((q0[0] - .16, .85, q0[2] - .04), (q0[0] - .16, 1.66, q0[2] - .04), .075, layer='wood', col=wd, seed=14)]; So += [*arch(a0 + [-2.05, 0], a0 + [-.70, 0], .50, 1.18), *spout(b2), trough(b2 + [0, .52], b2 + [0, 2.2], .52, .44), trough(b2 + [.2, 2.05], b2 + [-3.45, 2.05], .52, .44)]
    wl = b2 + [-3.80, 2.05]; So += [rbox(.27, .24, .17, .035, 'block', f32([.98, 1.02, 1.08]) * (.88 + .24 * r.random()), 900 + i, .012, .55).move((0, 0, .335)).move(q=quat([0, 1, 0], i / 9 * 6.283 + .35)).move((wl[0], .10 + .012 * r.normal(), wl[1])) for i in range(9)] + [lathe([(.001, .035), (.27, .035)], 'paint', 16, flag=1, col=(.045, .07, .10), up=True).move((wl[0], 0, wl[1])), *[mound(r, .24, .10, (wl[0] + np.sin(b) * .52, wl[1] + np.cos(b) * .52)) for b in (.4, 1.5, 2.6, 5.4)]]
    # 柱子脚下堆着雪；水车下面一条石水槽，桨叶浸在水里
    for px, pz, R0, h0 in [(WH[0] + a, WH[1] + b, .26, .15) for a in (-.75, .75) for b in (-.66, .66)] + [(TW[0] + a * .52, TW[1] + b * .52, .20, .11) for a in (-1, 1) for b in (-1, 1)] + [(T2[0] + s * .82, T2[1], .19, .10) for s in (-1, 1)] + [(-26.35 - c[0], -47.3 - c[1], .22, .12), (-22.85 - c[0], -47.3 - c[1], .22, .12), (SK[0], SK[1], .36, .17)]: So.append(mound(r, R0, h0, (px, pz)))
    So += [trough(WH + [-1.95, 0], WH + [1.95, 0], 1.02, .44), *[rbox(.14, .46, 1.02, .03, 'block', (1, 1.05, 1.12), 77 + s, .008, .55).move((WH[0] + s * 1.93, .20, WH[1])) for s in (-1, 1)]]
    # 松树、冰柱
    for i, (a, d, h) in enumerate(((2.55, 7.7, 3.6), (2.95, 8.1, 2.7), (-.35, 7.8, 3.1), (.05, 8.0, 2.2), (-1.35, 7.9, 2.6))): t1, t2, t3 = snowpine(r, h * 1.12); q = (np.sin(a) * d, -.35, np.cos(a) * d); t3.sn = 1; So += [t1.move(q), t3.move(q)]; Le.append(t2.move(q)); So.append(rock(590 + i, (.8, .7, .75), 1., tris=500, base=(.98, 1.03, 1.12), top='snow').move((q[0], -1.0, q[2])))
    for i in range(34): a = r.random() * 6.283; h = .25 + .6 * r.random(); So.append(lathe([(.001, -h), (.035, -h * .5), (.06, 0)], 'ice', 6, col=(1.1, 1.15, 1.2), gloss=.5).move((np.sin(a) * 7.5, -.38 - .1 * r.random(), np.cos(a) * 7.5)))
    ok = lambda q: (np.min([dseg(q, A, B) - w for A, B, w in paths], 0) > .2) & (np.max(np.abs(q - SL), 1) > 2.6) & (np.hypot(*(q - WH).T) > 1.8); q = patchy(scatter(r, ISLE_R - .3, 1100, ok, .12), 51, .5, .28, .12); Le.append(tufts(r, q, (.14, .36), 9, (1.25, 1.2, 1.15), 51))
    # 石水槽方块：直的、弯的
    def block(kind, sd):
        """能转的石转台：圆底座、收腰、四根木把手，上面一只刻了水沟的石盘；开口处有一小截出水嘴"""
        rb = np.random.default_rng(3300 + sd); R1, gh, y1, y0 = .615, .13, HGT + .01, HGT - .17; col = f32([1.16, 1.14, 1.10]) * [.80, 1.16, .94, 1.24, .74, 1.06, 1.20, .84, 1.0][sd % 9] * f32([[1.10, 1.0, .88], [.94, 1.0, 1.08], [1.0, 1.0, 1.0]][(sd * 5 + 1) % 3]); ws, bs_ = .375 + .035 * rb.normal(), .56 + .025 * rb.normal(); arc = lambda a, b, n: np.stack([np.cos(np.linspace(a, b, n)) * R1, np.sin(np.linspace(a, b, n)) * R1], 1); e = float(np.arcsin(gh / R1)); pc = []
        if kind == 0: pc = [arc(e, np.pi - e, 15), arc(np.pi + e, 2 * np.pi - e, 15)]
        else: pc = [np.r_[arc(e, 1.5 * np.pi - e, 26), [[-gh, gh]]], np.r_[arc(-np.pi / 2 + e, -e, 9), [[gh, -gh]]]]
        def chip(p):
            p = np.array(p, float); a = np.arctan2(p[:, 1], p[:, 0]); on = np.hypot(*p.T) > R1 * .97
            for _ in range(rb.integers(2, 5)): b = rb.random() * 6.283; w = .10 + .16 * rb.random(); k = np.clip(1 - np.abs(np.arctan2(np.sin(a - b), np.cos(a - b))) / w, 0, 1); p = np.where(on[:, None], p * (1 - (.05 + .09 * rb.random()) * k ** .6)[:, None], p)
            return p
        pc = [chip(p) for p in pc]; dy = .05 * rb.normal(); ms = [lathe([(bs_, -.06), (bs_ + .01 * rb.normal(), .07), (bs_ - .06, .11), (ws + .055, .17), (ws + .01, .34), (ws, .56), (ws + .025, .76), (.50, .90), (.60, y0 - .02), (.60, y0 + .03), (.001, y0 + .03)], 'rock', 16, flag=1, col=col * .92)]; ms[0].p += f32(noise(ms[0].p + sd * 9.1, 2.2, 2)[:, None] * ms[0].n * .045 * (ms[0].p[:, 1] < y0 - .06)[:, None])
        for r_, y in ((ws + .07, .20 + dy * .4), (ws + .05, .74 + dy)): ms.append(lathe([(r_ - .03, y - .035), (r_, y - .02), (r_, y + .02), (r_ - .03, y + .035)], 'metal', 16, (6, .5), col=(.62, .60, .54), gloss=.35))
        for q in range(4): b = q * np.pi / 2 + .785 + .10 * rb.normal(); d = np.array([np.sin(b), 0, np.cos(b)]); ms += [tube([d * .34 + [0, .49, 0], d * .60 + [0, .50, 0]], np.array([.034, .030]), 'wood', 7, (1, 2), (1.0, .88, .74)), lathe([(.001, -.055), (.050, -.036), (.058, 0), (.050, .036), (.001, .055)], 'paint', 7, flag=1, col=(1.05, .40, .20), gloss=.3).move(d * .60 + [0, .50, 0])]
        for p in pc: ms += [slabpoly(p, y0, y1, .028, 'rock', col), slabpoly(shrink(p, .050 + .035 * rb.random()), y1 - .012, y1 + .022 + .026 * rb.random(), .03, 'snow', (1.02, 1.03, 1.06))]
        for dx, dz in (((1, 0), (-1, 0)) if kind == 0 else ((0, -1), (1, 0))):
            flat = lambda u, v, y, su, sh, sv, sd: rbox(*((su, sh, sv) if dx else (sv, sh, su)), .022, 'rock', col, sd, .003, .6).move((dx * u + dz * v, y, dz * u + dx * v)); ms += [flat(.665, 0, y0 + .02, .22, .07, 2 * gh + .15, 21), flat(.665, gh + .035, HGT - .085, .22, .15, .075, 22), flat(.665, -gh - .035, HGT - .085, .22, .15, .075, 23)]
        return join(ms)
    KS = [block(0 if k == 'I' else 1, i) for i, k in enumerate('LILLLIILL')]; OC = [KS[i].copy().move((*np.insert(slab(i // 3, i % 3), 1, 0),)) for i in range(9)]; RM = rim.copy().move((WH[0], 1.75, WH[1])); L = LEAFY(Le); G = GRASS(Le); bake([to, bo, *So, L, RM, *OC], La, free=[G], rays=110); L = join([L, sit(G)]); rim.lit = RM.lit; [m.lit.__setitem__((slice(None), slice(0, 2)), m.lit[:, :2] * f32([.4, .06]) + f32([.86, 0])) for m in So if hasattr(m, 'sn')]; cp = [np.array([np.cos(q) * (.30 + .05 * np.sin(k * 2)), np.sin(q) * (.33 + .04 * np.cos(k * 3)), .05 * np.sin(k * 1.7) + .02 * k - .05]) for k, q in enumerate(np.linspace(0, 6.283 * 4, 60))]; coil = tube(cp, .045, 'bark', 7, (1, 1.2), (1.1, 1, .8)); cu = r.random(9) * 6.283; cl = cards(np.stack([np.cos(cu) * .34, np.sin(cu) * .36, .12 + 0 * cu], 1), np.stack([np.cos(cu) * .4, .2 + 0 * cu, 1 + 0 * cu], 1), .5, 14, cu, np.tile([0, .6, .7], (9, 1)), (1.2, 1.2, 1.05)); bake([coil, cl], (), (), rays=48); [bake([m], (), (), rays=110) for m in KS]; [m.p.__setitem__((slice(None), 0), m.p[:, 0] + i * 1.37) for i, m in enumerate(KS)]; save('wheel', dict(solid=at(join([bo, *So]), c), ground=at(to, c), leaf=at(L, c), lamps=La, items=dict(coil=coil, coil_leaf=cl, wheelrim=rim, **{f'slab_{i}': m for i, m in enumerate(KS)})))
# ======================= 齿轮小门 =======================
def cavelit(ms):
    """墙角、地脚柔和地压暗"""
    for m in ms:
        x, y, z = m.p.T; x0, x1, z0 = (300, 317, -1.1) if x.mean() < 322 else (330, 337, -1.4); k = .42 + .58 * np.clip(np.minimum(x - x0 + .55, x1 + .55 - x) / 1.1, 0, 1); k = k * np.where(y > .02, .55 + .45 * np.clip(y / .7, 0, 1), .50 + .50 * np.clip((z - z0 + .25) / .8, 0, 1)) * np.clip(1.25 - y * .10, .6, 1); m.lit[:, 0] = np.clip(.62 * k, .1, 1); m.lit[:, 1] *= .55 + .45 * k; m.lit[:, 2] = 0
def cog(R, teeth, th, layer='metal', col=(1, 1, 1), hub=.22, spokes=5, bev=.02):
    """齿轮：外圈带齿，中间几根辐条"""
    a = np.arange(teeth * 8) / (teeth * 8) * 6.283; k = np.arange(teeth * 8) % 8; ro = np.where((k >= 1) & (k <= 4), R, R * .84); ro = np.where((k == 1) | (k == 4), R * .985, ro); ri = R * .62; ms = []
    def ringm(r0, r1, z0, z1):
        n = len(a); b = (np.arange(n) + 1) % n; q = np.arange(n); P = lambda r, z: np.stack([np.sin(a) * r, np.cos(a) * r, np.full(n, z)], 1); V = [P(r1, z1 - bev), P(r0, z1 - bev), P(r1 - bev, z1), P(r0 + bev, z1), P(r1, z0), P(r0, z0)]; O = np.stack([np.sin(a), np.cos(a), 0 * a], 1); Z = np.array([0, 0, 1.]); out = []
        for i, j, want in ((3, 2, Z), (2, 0, O + Z), (0, 4, O), (1, 3, Z - O), (5, 1, -O), (4, 5, -Z)):
            A, B, C, E = V[i][q], V[i][b], V[j][b], V[j][q]; w = np.broadcast_to(want, (n, 3)); fl = (np.cross(B - A, C - A) * w).sum(1) + (np.cross(C - A, E - A) * w).sum(1) < 0; t1 = np.where(fl[:, None, None], np.stack([A, C, B], 1), np.stack([A, B, C], 1)); t2 = np.where(fl[:, None, None], np.stack([A, E, C], 1), np.stack([A, C, E], 1)); out += [t1, t2]
        p = np.concatenate(out).reshape(-1, 3); return Mesh(p, np.arange(len(p)).reshape(-1, 3), None, p[:, :2] * .6 + p[:, 2:] * .3, layer, col=col, gloss=.35)
    ms.append(ringm(ri, ro, -th / 2, th / 2)); ms.append(ringm(R * .07, np.full(len(a), hub * R / .5 * .5), -th * .7, th * .7))
    for i in range(spokes):
        b = i / spokes * 6.283; d = np.array([np.sin(b), np.cos(b), 0]); ms.append(tube([d * R * .14, d * R * .40, d * R * .66], np.array([R * .085, R * .055, R * .080]), layer, 7, (1, .4), np.array(col) * .86, gloss=.4)); b += np.pi / spokes; d = np.array([np.sin(b), np.cos(b), 0]); ms.append(lathe([(R * .050, 0), (R * .046, R * .025), (R * .026, R * .044), (.001, R * .050)], layer, 7, flag=1, col=np.array(col) * 1.25, gloss=.6).move(q=quat([1, 0, 0], np.pi / 2)).move(d * R * .73 + [0, 0, th / 2]))
    a8 = np.linspace(0, 6.283, 25); ms.append(tube(np.stack([np.sin(a8) * R * .73, np.cos(a8) * R * .73, 0 * a8 + th / 2], 1), R * .020, layer, 5, (1, .4), np.array(col) * 1.12, gloss=.5, cap=False))
    return join(ms)
def stonebox(sx, sy, sz, p, seed, col=(1, 1, 1), layer='block', q=None): return rbox(sx, sy, sz, .04, layer, col, seed, .012, .5, seg=3).move(p, q)
def gear():
    c = np.array(ISLE['gear']); r = np.random.default_rng(600); loc = lambda p: np.array(p, float) - c; HU, DO, DR, LM, HN = map(loc, ((23.4, -51), (21.2, -48.6), (16.4, -46.6), (20.4, -42.8), (15.6, -50.6))); en = loc(Q0['gear']); g = [float(np.arctan2(-DIR['gear'][0], -DIR['gear'][1]))]; paths = [(en, DO + [-.8, .8], .8), (DO + [-.7, .7], DR + [.9, .5], .7), (DR + [1, .6], LM + [-.3, -1.2], .65), (en, HN + [.7, .5], .5)]; to = top(ISLE_R, 61, paths, 'turf', 'block', (1.12, 1.0, .74), step=.15, bare=.05); to.w = np.where(to.B == TI['block'], np.clip(to.w * 1.1, 0, 1), to.w); dig(to, .012, -.010); bo = body(ISLE_R, 62, 8.4, 24000, (1.12, 1.03, .9)); So, Le, La = rimdecor(r, ISLE_R, g, 4, seed=6, tint=(1.12, 1.02, .78), bushes=.9, rockcol=(1.12, 1.03, .9))
    x, z = HU; h0 = []; face = float(np.arctan2(DO[0] - x, DO[1] - z)); WL = 1.95
    # 圆石屋：一圈圈砌起来的石块，石块之间真的有缝
    for j in range(7):
        n = 15; y = .14 + j * .275; R0 = 2.12 - .012 * j
        for i in range(n):
            a = (i + (j % 2) * .5 + r.normal() * .04) / n * 6.283; da = np.arctan2(np.sin(a - face), np.cos(a - face)); 
            wb = 6.283 * R0 / n - .035
            if y < 1.5 and abs(da) * R0 - wb / 2 < .76:
                e1 = abs(da) * R0 + wb / 2
                if e1 < .90: continue
                wb = e1 - .76; a = face + np.sign(da) * (.76 + wb / 2) / R0
            h0.append(rbox(wb, .255, .42, .045, 'rock', f32([1.12, 1.02, .86]) * (.82 + .34 * r.random()), int(r.integers(1e6)), .014, .5).move((0, 0, R0 - .2)).move((0, y + r.normal() * .006, 0), quat([0, 1, 0], a)))
    dome = Sculpt(.03, 1.3, 3); dome.ell((0, 1.98, 0), (2.28, 1.72, 2.28), .1); dome.box((0, .9, 0), (3, 1.05, 3), .001, .04, op=1); v, t = dome.mesh(.10, 5200); nn, _ = dome.grad(v); a = np.arctan2(v[:, 0], v[:, 2]); dm = Mesh(v, t, nn, np.stack([a / 6.283 * 6, v[:, 1] * .62], 1), 'shingle', 'moss', col=(1.0, .92, .86)); dm.w = f32(np.clip((nn[:, 1] * .6 + noise(v, .9, 3) * .9 - .45) * 1.6, 0, 1)); bad = (np.ptp(a[t], axis=1) > 3); dm.t = np.r_[dm.t]; 
    # 瓦顶在背面有一道接缝：把跨缝的三角形单独拿出来
    k = t[bad]; nv = len(v); ex = Mesh(v[k].reshape(-1, 3), np.arange(len(k) * 3).reshape(-1, 3), nn[k].reshape(-1, 3), None, 'shingle', 'moss', col=(1.0, .92, .86)); a2 = a[k]; a2 = np.where(a2 < 0, a2 + 6.283, a2).reshape(-1); ex.uv = f32(np.stack([a2 / 6.283 * 6, v[k].reshape(-1, 3)[:, 1] * .62], 1)); ex.w = f32(dm.w[k].reshape(-1)); dm.t = t[~bad]; h0 += [dm, ex, lathe([(2.36, 1.90), (2.40, 1.95), (2.40, 2.05), (2.30, 2.09)], 'wood', 30, (8, .5), col=(.8, .72, .62))]
    h0 += [lathe([(2.02, 0), (2.02, 1.95)], 'rock', 30, (4, .4), col=(.5, .46, .4))]
    # 门框：两边立石、上面拱石
    fr = []; 
    for s in (-1, 1): fr += [rbox(.24, .42, .46, .04, 'rock', (1.2, 1.1, .94), 10 + j + s, .012).move((s * .66, .2 + j * .40, 2.05)) for j in range(3)]
    for j in range(7): b = -1.15 + j * 2.3 / 6; fr.append(rbox(.27, .34, .5, .04, 'rock', f32([1.22, 1.12, .95]) * (.92 + .16 * r.random()), 20 + j, .01).move((0, .74, 0)).move(q=quat([0, 0, 1], -b)).move((0, .86, 2.06)))
    h0 += [m.move(q=quat([0, 1, 0], face)) for m in fr]
    # 门旁边立一根木桩，招牌挂在上面，不挡门拱
    h0 += [m.move((-1.62, 0, 2.16)).move(q=quat([0, 1, 0], face)) for m in (beam((0, -.15, -.10), (.01, 1.74, -.10), .13, .12, 'wood', (.74, .64, .52), 71), rbox(.20, .05, .20, .015, 'wood', (.68, .58, .46), 72).move((0, 1.76, -.10)), rock(705, (.26, .17, .24), .6, tris=260, cracks=0, base=(1.12, 1.03, .9)).move((.05, -.06, -.08)), heap(np.random.default_rng(6), 0, -.1, .36, .06, 'dirt', (.86, .78, .66)))]
    # 圆窗、烟囱、屋侧的大齿轮
    for d in (1.25, -1.35): w = lathe([(.001, 0), (.24, 0)], 'paint', 16, col=(1.9, 1.45, .8), flag=2, up=True).move(q=quat([1, 0, 0], np.pi / 2)); rr = lathe([(.23, -.04), (.23, .08), (.33, .08), (.33, -.04)], 'metal', 18, col=(.9, .85, .8), gloss=.3).move(q=quat([1, 0, 0], np.pi / 2)); bars = [rbox(.03, .48, .04, .008, 'metal', (.8, .75, .7), 1).move((0, 0, .03)), rbox(.48, .03, .04, .008, 'metal', (.8, .75, .7), 1).move((0, 0, .03))]; q = quat([0, 1, 0], face + d); h0 += [m.move((0, 1.12, 2.13)).move(q=q) for m in (w, rr, *bars)]; p = rotq(q, np.array([[0, 1.12, 2.4]]))[0]; La.append((p[0] + x, p[1], p[2] + z, 1.6, .15, 4))
    h0 += [lathe([(.26, 2.9), (.24, 4.1), (.33, 4.12), (.33, 4.26), (.2, 4.26), (.2, 4.1)], 'block', 12, (2, .6), col=(1.05, .95, .82)).move((-.9, 0, -.7)), cog(1.05, 13, .14, col=(1.05, .95, .85)).move((0, 2.42, 2.66)).move(q=quat([0, 1, 0], face + .86)), cog(.55, 9, .12, col=(.75, .8, .85)).move((0, 0, 0), quat([0, 0, 1], .2)).move((0, 2.1, 2.62)).move(q=quat([0, 1, 0], face + 1.48)), *[lathe([(rr, 1.6), (rr, 2.74), (rr * 1.7, 2.74), (rr * 1.7, 2.82), (.001, 2.84)], 'metal', 12, col=(.62, .58, .52), gloss=.3).move(q=quat([1, 0, 0], np.pi / 2)).move((0, yy, 0)).move(q=quat([0, 1, 0], face + w)) for rr, yy, w in ((.09, 2.42, .86), (.06, 2.1, 1.48))]]; So += [m.move((x, 0, z)) for m in h0]
    # 大鼓：红漆鼓身、两圈铜钉，架在木架上
    x, z = DR; dr = [lathe([(.60, .10), (.66, .16), (.74, .42), (.66, .70), (.62, .76)], 'snow', 24, (5, .8), col=(.86, .16, .11), gloss=.3), lathe([(.61, .10), (.68, .10), (.68, .17), (.63, .17)], 'metal', 24, col=(1, .9, .75), gloss=.4), lathe([(.64, .69), (.70, .69), (.70, .77), (.62, .78)], 'metal', 24, col=(1, .9, .75), gloss=.4)]
    for k in range(18): b = k / 18 * 6.283; dr += [lathe([(.001, .03), (.022, .018), (.028, 0)], 'metal', 7, col=(1.3, 1.15, .9), gloss=.5, up=True).move(q=quat([1, 0, 0], np.pi / 2)).move((0, yy, rd)).move(q=quat([0, 1, 0], b)) for yy, rd in ((.24, .685), (.62, .69))]
    dr += [beam((s1 * .62, -.05, s2 * .62), (s1 * .42, .26, s2 * .42), .12, layer='wood', col=(.7, .6, .5), seed=3) for s1 in (-1, 1) for s2 in (-1, 1)]; So += [m.move((x, 0, z)) for m in dr]; skin = lathe([(.001, .028), (.55, .028), (.64, .018), (.66, -.02)], 'paint', 24, flag=1, col=(1.12, .92, .68), up=True)
    # 大灯：石座、铜灯罩
    x, z = LM; So += [lathe([(.52, -.1), (.48, .12), (.36, .22), (.32, .95), (.42, 1.1), (.42, 1.2), (.001, 1.2)], 'block', 14, (3, .6), col=(1.05, .97, .84)).move((x, 0, z))]; body0 = join([lathe([(.001, -.52), (.20, -.52), (.36, -.40), (.44, -.2), (.60, .22), (.66, .40), (.70, .42), (.70, .50), (.60, .50), (.58, .42)], 'metal', 22, (3, .5), col=(1.02, .92, .8), gloss=.4), *[rbox(.05, .5, .05, .01, 'metal', (.7, .66, .6), k).move((np.sin(b) * .5, .0, np.cos(b) * .5)) for k, b in enumerate(np.arange(6) * 1.047)]]).move(q=quat([1, 0, 0], np.pi / 2)); lens = lathe([(.001, .06), (.3, .045), (.57, .0)], 'paint', 22, col=(1.9, 1.6, 1.05), flag=2, up=True).move(q=quat([1, 0, 0], np.pi / 2)).move((0, 0, .44)); lens.fg = 15; So += [body0.move((x, 1.75, z)), lens.move((x, 1.75, z)), *[beam((x + s * .72, 1.1, z), (x + s * .74, 1.85, z), .09, layer='metal', col=(.8, .75, .68), seed=4) for s in (-1, 1)], beam((x - .74, 1.12, z), (x + .74, 1.12, z), .1, layer='metal', col=(.8, .75, .68), seed=5)]; La.append((x, 1.75, z + .9, 3.4, .3, 15))
    # 铜喇叭
    x, z = HN; So += [beam((x, -.1, z), (x, 1.28, z), .13, layer='wood', col=(.9, .82, .72), seed=6), rock(620, (.3, .2, .28), .8, tris=300, cracks=0, base=(1.12, 1.03, .9)).move((x + .05, -.06, z)), join([lathe([(.035, -.5), (.045, -.2), (.09, .05), (.20, .24), (.38, .36), (.42, .37), (.42, .39)], 'metal', 20, (3, .8), col=(1.2, 1.02, .85), gloss=.5, both=True)]).move(q=quat([1, 0, 0], 1.25)).move((x, 1.45, z))]
    # 散落的齿轮、零件、草
    for i, (px, pz, R0, tl) in enumerate(((-6.2, 1.8, .55, 1.2), (5.6, 2.8, .7, 1.35), (6.4, .8, .4, 1.1), (-2.2, -6.5, .6, 1.25), (-1.2, -6.9, .36, 1.45))): So.append(cog(R0, 10 + i % 3, .12, col=[(1, .9, .8), (.7, .75, .8), (1.05, .8, .62)][i % 3]).move(q=euler(-tl + 1.57 - .0, r.random() * 6, r.normal() * .2)).move((px, .12 + R0 * .25 * (i % 2), pz)))
    for i, (px, pz) in enumerate(((6.3, -.9), (-5.9, -4.0), (3.6, 6.0), (-3.4, 6.0))): Le.append(bush(r, (px, -.02, pz), .5 + .2 * r.random(), [6, 7][i % 2], (1.1, 1.02, .8)))
    ok = lambda q: (np.min([dseg(q, A, B) - w for A, B, w in paths], 0) > .1) & (np.hypot(*(q - HU).T) > 2.5) & (np.hypot(*(q - DR).T) > .9) & (np.hypot(*(q - LM).T) > .6); q = patchy(scatter(r, ISLE_R - .1, 4300, ok), 61, .34, -.05); Le.append(tufts(r, q, (.12, .36), 8, (1.42, 1.22, .92), 61)); q = scatter(r, ISLE_R - .2, 260, ok, .3); Le.append(tufts(r, q, (.32, .56), 9, (1.35, 1.25, 1.05), 61)); sk_, lk_ = skirt(r, ISLE_R, (1.25, 1.15, .95), g, paths=paths); So += sk_ + pebbles(r, edgeq(r, paths, ISLE_R, 22)); Le += lk_ + list(verge(r, paths, ISLE_R, 900, (1.3, 1.16, .92), 61)); L = LEAFY(Le); G = GRASS(Le); sk = skin.copy().move((DR[0], .81, DR[1])); door = join([*[rbox(.245, 1.2 - abs(i - 1.5) * .05, .075, .012, 'wood', f32([.98, .84, .7]) * (.86 + .28 * r.random()), 40 + i, .004, .8, along=1, seg=2).move((-.375 + i * .25, .62, .1)) for i in range(4)], *[rbox(.92, .07, .03, .01, 'metal', (.75, .7, .65), 50).move((0, y, .15)) for y in (.3, .95)], lathe([(.03, 0), (.06, .02), (.06, .05), (.03, .06)], 'metal', 10, col=(1.2, 1.05, .8), gloss=.5).move(q=quat([1, 0, 0], np.pi / 2)).move((.3, .62, .15))]); dp = door.copy().move(q=quat([0, 1, 0], face)).move((HU[0] + np.sin(face) * 2.05, 0, HU[1] + np.cos(face) * 2.05)); bake([to, bo, *So, L, sk, dp], La, free=[G], rays=110); L = join([L, sit(G)]); skin.lit = sk.lit; door.lit = dp.lit
    for m in So: m.lit[m.flag == 2, 3] = 15 if hasattr(m, 'fg') else 4
    # ---- 齿轮房、小间（放在远处，从侧面看） ----
    R1 = []; LR = []; LV = []; CV, DN = (300, 317, -1.1, 1.1), (330, 337, -1.4, 1.4)
    for q0, (x0, x1, z0, z1) in enumerate((CV, DN)):
        n = int((x1 - x0 + 1.2) / .62)
        zz = [z0 - .35, z0 + (z1 - z0 + .7) * .36 - .35, z0 + (z1 - z0 + .7) * .70 - .35, z1 + .35]
        for k in range(3):    # 大石板一排压一排，石板缝里是土
            xx = x0 - .7 - (k % 2) * .55
            while xx < x1 + .7: w = 1.0 + .7 * r.random(); xl, xr = max(xx, x0 - .65), min(xx + w, x1 + .65); xx += w; (xr - xl > .2) and R1.append(rbox(xr - xl - .035, .3, zz[k + 1] - zz[k] - .035, .035, 'rock', f32([1.02, .96, .86]) * (.84 + .26 * r.random()), int(r.integers(1e6)), .010, .38, seg=2).move(((xl + xr) / 2, -.165 + r.normal() * .005, (zz[k] + zz[k + 1]) / 2)))
        for j in range(9):
            y = .2 + j * .42; k = 0; xx = x0 - .7
            while xx < x1 + .7: w = .55 + .55 * r.random(); R1.append(rbox(min(w, x1 + .75 - xx) - .03, .39, .4 + .10 * r.random(), .05, 'rock', f32([.80, .82, .86]) * (.54 + .12 * r.random() if 0 < j < 6 else .72 + .20 * r.random()), int(r.integers(1e6)), .02, .30).move((xx + w / 2, y, z0 - .55))); xx += w
        for s, xx in ((-1, x0 - .45), (1, x1 + .45)): 
            for j in range(9): R1 += [rbox(.45, .39, .72, .05, 'rock', f32([.80, .82, .86]) * (.60 + .24 * r.random()), int(r.integers(1e6)), .02, .30).move((xx, .2 + j * .42, z0 + .1 + b * .75)) for b in range(int((z1 - z0) / .75) + 1)]
        R1 += [rbox(x1 - x0 + 2.4, 4.6, .3, .02, 'rock', (.22, .2, .18), 1).move(((x0 + x1) / 2, 1.9, z0 - .92)), rbox(x1 - x0 + 2.2, .3, z1 - z0 + 1.0, .02, 'rock', (.22, .2, .18), 2).move(((x0 + x1) / 2, -.40, (z0 + z1) / 2 - .05)), rbox(x1 - x0 + 9, 9, .5, .02, 'dirt', (.46, .40, .38), 3, flag=1).move(((x0 + x1) / 2, -4.8, z1 + .1)), *[rbox(.24, 5, z1 - z0 + 1.6, .02, 'rock', (.3, .27, .24), 4).move((xx, 1.9, (z0 + z1) / 2)) for xx in (x0 - .80, x1 + .80)]]
        for i in range(46): sz = .10 + .26 * r.random() ** 1.6; xx, yy = x0 - .5 + (x1 - x0 + 1) * r.random(), -.62 - 2.2 * r.random(); R1.append(rock(9100 + i + q0 * 60, (sz * 1.35, sz * .85, sz), 0, tris=220, cracks=0, base=f32([.80, .72, .64]) * (.7 + .5 * r.random())).move((xx, yy, z1 + .36)))
        for i in range(15): xx = x0 + (x1 - x0) * r.random(); L1 = .5 + 1.1 * r.random(); R1.append(tube(spline([(xx, -.42, z1 + .38), (xx + r.normal() * .12, -.42 - L1 * .5, z1 + .42), (xx + r.normal() * .35, -.42 - L1, z1 + .37)], 7)[0], np.linspace(.035, .008, 7), 'bark', 5, (1, .6), (.9, .8, .7))); R1.append(rbox(x1 - x0 + 2, .35, z1 - z0 + 1.2, .05, 'wood', (.6, .52, .44), 9, 0, .4).move((0, 3.95, 0)).move(((x0 + x1) / 2, 0, (z0 + z1) / 2 - .3))); 
        for xx in np.arange(x0 + .2, x1, 2.6): R1 += [beam((xx, 3.70, z0 - .4), (xx, 3.70, z1 + .55), .22, layer='wood', col=(.8, .7, .6), seed=int(xx)), beam((xx, 3.05, z0 - .30), (xx, 3.62, z0 + .34), .13, layer='wood', col=(.74, .64, .54), seed=int(xx) + 1), rbox(.34, .24, .30, .04, 'rock', (.92, .86, .76), int(xx), .01, .4).move((xx, 3.0, z0 - .28))]
        for i, xx in enumerate(np.arange(x0 + 1.0, x1, 3.3)): l1 = lathe([(.001, .14), (.07, .12), (.10, 0), (.07, -.12), (.001, -.14)], 'paint', 10, col=(1.15, .86, .46), flag=2); R1 += [l1.move((xx, 2.75, z0 - .05)), tube([(xx, 2.88, z0 - .05), (xx, 3.1, z0 - .05), (xx, 3.1, z0 - .4)], .02, 'metal', 6), rbox(.22, .03, .03, .01, 'metal', (1, 1, 1), 1).move((xx, 2.92, z0 - .05))]; LR.append((xx, 2.7, z0 + .12, 1.5, .12, 16 + q0))
    nW = len(R1)
    def crate(p, s, yaw, sd): c = f32([.92, .78, .60]) * (.85 + .2 * r.random()); m = [rbox(s * .94, s * .94, s * .94, .01, 'wood', c * .72, sd, .003, .6)] + [rbox(*((s, s * .15, s * .15) if ax == 0 else (s * .15, s, s * .15) if ax == 1 else (s * .15, s * .15, s)), .012, 'wood', c, sd + 1 + ax, .003, .6, along=ax).move([0 if k == ax else (u if k == [q for q in range(3) if q != ax][0] else v) * s * .43 for k in range(3)]) for ax in range(3) for u in (-1, 1) for v in (-1, 1)]; return [q.move(q=quat([0, 1, 0], yaw)).move((p[0], p[1] + s / 2, p[2])) for q in m]
    def barrel(p, h): c = (.86, .70, .52); return [lathe([(.001, 0), (h * .33, 0), (h * .40, h * .28), (h * .42, h * .5), (h * .40, h * .72), (h * .33, h), (h * .30, h), (h * .30, h * .95), (.001, h * .95)], 'wood', 14, (4, .6), col=c).move(p), *[lathe([(h * rr, h * y - .02), (h * rr + .012, h * y - .012), (h * rr + .012, h * y + .012), (h * rr, h * y + .02)], 'metal', 14, (5, .5), col=(.42, .42, .42), gloss=.4).move(p) for rr, y in ((.375, .2), (.375, .8))]]
    def coilr(p, R): t = np.linspace(0, 6.283 * 4, 60); return [tube(np.stack([np.cos(t) * (R + .02 * np.sin(t * .5)) + p[0], p[1] + .035 + t / 6.283 * .055, np.sin(t) * R + p[2]], 1), .034, 'rope', 6, (1, 3), (1, .92, .78))]
    zb = -.86
    R1 += crate((300.35, 0, zb), .52, .12, 200) + crate((300.36, .52, zb), .38, -.3, 210) + barrel((302.35, 0, zb - .05), .62) + crate((305.72, 0, zb), .46, -.2, 220) + coilr((306.35, 0, zb + .02), .19) + barrel((309.75, 0, zb), .66) + barrel((310.25, 0, zb + .12), .46) + crate((313.75, 0, zb), .50, .25, 230) + crate((331.0, 0, -1.15), .5, .2, 240) + barrel((336.4, 0, -1.1), .62)
    for xx in (301.3, 305.9, 310.0): R1 += [rbox(1.15, .05, .24, .012, 'wood', (.82, .68, .52), 250, .003, .6).move((xx, 1.62, -1.36)), *[rbox(.05, .22, .20, .012, 'wood', (.72, .60, .46), 251).move((xx + s * .45, 1.50, -1.36)) for s in (-1, 1)], *[lathe([(.001, 0), (.05, 0), (.062, .03), (.055, .12), (.03, .15), (.03, .18), (.001, .18)], 'paint', 9, flag=1, col=[(.55, .72, .80), (.95, .66, .36), (.62, .74, .44)][k]).move((xx - .34 + k * .22, 1.645, -1.36)) for k in range(3)], cog(.12, 8, .05, col=(.6, .5, .4)).move((xx + .38, 1.78, -1.34))]
    R1 += [tube([(300.05, 0, -1.2), (300.05, 3.6, -1.2)], .06, 'metal', 8, col=(.46, .50, .48), gloss=.3), *[lathe([(.06, -.05), (.095, -.04), (.095, .04), (.06, .05)], 'metal', 9, col=(.40, .42, .40), gloss=.3).move((300.05, y, -1.2)) for y in (.5, 1.7, 2.9)]]
    for _ in range(46): xx = (300 + 17 * r.random()) if r.random() < .8 else (330 + 7 * r.random()); LV.append(cards([[xx, .0 + .02 * r.random(), -1.30 + .05 * r.random()]], [[.2 * r.normal(), .1, 1]], .20 + .22 * r.random(), int(r.choice([7, 8, 13])), r.normal() * .2, [[0, .6, .8]], (1.0, 1.05, .9), pivot=0))
    for i, (xx, yy, R0) in enumerate(((302.0, 2.9, .50), (306.55, 2.9, .74), (309.35, 2.95, .66), (314.95, 2.75, .72), (315.75, 1.85, .45), (331.85, 2.9, .5), (333.55, 2.75, .58), (336.3, 2.5, .6))   # 都放在两道梁中间，不和托架撞上
   ): R1.append(cog(R0, 9 + int(R0 * 6), .12, col=[(.52, .50, .44), (.42, .47, .52), (.56, .42, .34)][i % 3]).move((xx, yy, -1.38 if xx < 320 else -1.68)))
    for xx in (302.66, 306.66, 310.66): R1 += [lathe([(.001, .05), (.12, .05), (.15, .03), (.15, -.02)], 'metal', 14, (3, .4), col=(.80, .62, .46), gloss=.35).move(q=quat([1, 0, 0], np.pi / 2)).move((xx + 2.21, 2.135, -1.42)), lathe([(.07, .0), (.14, .0), (.14, .05), (.07, .07)], 'metal', 12, (3, .4), col=(.80, .62, .46), gloss=.35).move((xx, .0, -1.3)), *[lathe([(.07, -.05), (.11, -.04), (.11, .04), (.07, .05)], 'metal', 12, (3, .4), col=(.82, .64, .48), gloss=.35).move((xx, y_, -1.3)) for y_ in (.78, 1.42)], tube([(xx, 1.10, -1.3), (xx, 1.10, -1.12)], .022, 'metal', 6, col=(.7, .66, .6)), tube(np.stack([xx + np.cos(np.linspace(0, 6.283, 17)) * .12, 1.10 + np.sin(np.linspace(0, 6.283, 17)) * .12, np.full(17, -1.12)], 1), .020, 'paint', 7, col=(.95, .24, .14), gloss=.4), *[tube([(xx - np.cos(b) * .11, 1.10 - np.sin(b) * .11, -1.12), (xx + np.cos(b) * .11, 1.10 + np.sin(b) * .11, -1.12)], .013, 'paint', 5, col=(.95, .24, .14)) for b in (0, 1.047, 2.094)]]; R1.append(tube([(xx, 0, -1.3), (xx, 1.9, -1.3), (xx + .3, 2.1, -1.3), (xx + 1.9, 2.1, -1.3), (xx + 2.15, 2.12, -1.36), (xx + 2.25, 2.14, -1.75)], .07, 'metal', 8, col=(.95, .72, .55), gloss=.3))
    CG = [cog(1.0, 10, .24, col=q) for q in ((1.10, 1.00, .70), (.80, .92, 1.04), (1.08, .78, .56))]; cgp = [m.copy().move((xx, 1.05, -1.15)) for m, xx in zip(CG, (304, 308, 312))]; lv = join([rbox(.36, .16, .3, .03, 'metal', (.8, .75, .7), 1).move((0, -.02, 0)), tube([(0, 0, 0), (0, .78, 0)], .035, 'metal', 8, col=(.9, .85, .8)), lathe([(.001, .98), (.10, .94), (.13, .86), (.10, .77), (.001, .74)], 'paint', 12, col=(1.0, .28, .16), gloss=.4)]); lvp = lv.copy().move((315.8, .3, -.9)); dlr = lathe([(.80, -.06), (.80, .05), (.96, .06), (.98, .0), (.96, -.06)], 'metal', 28, (6, .8), col=(1.1, .95, .72), gloss=.4).move(q=quat([1, 0, 0], np.pi / 2)); dlp = [dlr.copy().move((xx, 1.15, -1.25)) for xx in (332, 335)]
    bake([], LR, [disc(.1, -400.)], free=R1[:nW], rays=64, up=.55, dn=.2); cavelit(R1[:nW]); lv_ = join(LV); bake([*R1[nW:], *cgp, lvp, *dlp, lv_], LR, rays=90, up=.55, dn=.2); [m.lit.__setitem__((slice(None), 2), 0) for m in [*R1[nW:], *cgp, lvp, *dlp, lv_]]; [setattr(m, 'lit', p.lit) for m, p in zip(CG, cgp)]; 
    from scipy.spatial import cKDTree
    for m in CG:   # 齿轮的面是一片片拼的：同一个朝向、挨着的地方把光抹匀，不然一条条像木纹
        L0 = m.lit.copy(); I = cKDTree(m.p).query_ball_point(m.p, .26); [m.lit.__setitem__((i, slice(0, 3)), L0[j][:, :3].mean(0)) for i, q in enumerate(I) for j in [np.array(q)[(m.n[q] @ m.n[i]) > .85]] if len(j)]
    lv.lit = lvp.lit; dlr.lit = dlp[0].lit
    ds = join([rbox(1.84, .98, .06, .02, 'wood', (.80, .68, .54), 5, .004, .5, along=0, seg=3).move((0, 0, -.055)), *[beam((-.95, y, -.03), (.95, y, -.03), .09, layer='wood', col=(.70, .58, .46), seed=61) for y in (-.49, .49)], *[beam((x_, -.52, -.03), (x_, .52, -.03), .09, layer='wood', col=(.70, .58, .46), seed=62) for x_ in (-.94, .94)], *[lathe([(.034, 0), (.03, .014), (.001, .022)], 'metal', 8, col=(.5, .48, .44), gloss=.5).move(q=quat([1, 0, 0], np.pi / 2)).move((x_, y_, .012)) for x_ in (-.94, .94) for y_ in (-.49, .49)]]); bake([ds], (), (), rays=48)
    room = join(R1); room.lit[room.flag == 2, 3] = np.where(room.p[room.flag == 2, 0] < 320, 16, 17)
    save('gear', dict(solid=at(join([bo, *So]), c), ground=at(to, c), leaf=at(L, c), lamps=La, items=dict(doorsign=ds, drumskin=skin, gdoor=door, cog0=CG[0], cog1=CG[1], cog2=CG[2], lever=lv, dialring=dlr, **{'sky.solid_room': room, 'sky.leaf_room': lv_})))
if __name__ == '__main__':
    for n in sys.argv[1:] or ['plat', 'bridges', 'cherry', 'glass', 'rootpipe', 'wheel', 'gear']: globals()[n]()
