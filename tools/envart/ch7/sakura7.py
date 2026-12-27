"""第七章樱花岛那棵老樱花树：长法用第五章的（ch5/tree6.py、sak_trees.py：枝条去抢树冠里的空位，没有断头；花沿细枝一把一把挂；
明暗按头顶压着多少花算）。花是 Blender 拍的（bl/bl_sakura.py sb0 sb1 sb2 sb3，拼进叶子图集第 2、3 格，见 leaf7.py）。
第 2 格 = 四把不同的花，各占四分之一；第 3 格 = 厚厚一大团，垫在里头。"""
import os, sys, numpy as np
from kit7 import *
import tree7
from tree7 import spline
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../ch5'))
from tree6 import Skel, Dens, ss
from sak_trees import crown, limb, droop, bunches, clumps
def quarter(m, q):
    """第 2 格里的四把花：每张卡片只用其中一把"""
    U = m.uv.reshape(-1, 4, 2); u0, v0 = 2 / 4., 0.; k = (U - [u0, v0]) / .25; k = np.clip(k, .0, 1.) * .488 + .006; U[:] = [u0, v0] + (k + np.stack([q % 2, q // 2], 1)[:, None] * .5) * .25; m.uv = f32(U.reshape(-1, 2)); return m
def tone(a, r):
    """压在里头、底下的偏玫红偏暗，顶上见天的发白"""
    a = np.clip(a, 0, 1)[:, None]; lo, md, hi = f32([1.06, .70, .72]), f32([1.30, 1.02, .98]), f32([1.44, 1.30, 1.18]); c = np.where(a < .5, lo + (md - lo) * a * 2, md + (hi - md) * (a - .5) * 2); return c * (.92 + .16 * r.random((len(a), 1)))
def flowers(r, C, Z, D, cen, kind=2, lo=.10, hi=.70, k=1.):
    a = np.clip((D.sky(C) - lo) / (hi - lo), 0, 1); n = D.normal(C, cen); m = cards(C, unit(n + r.normal(size=n.shape) * .35), Z, kind, r.random(len(C)) * 6.28, unit(n + [0, .25, 0]), tone(a ** .85 * k, r)); m.flag[:] = 9; return quarter(m, r.integers(4, size=len(C))) if kind == 2 else m
def old_tree(seed=41):
    """斜着长的老树：粗干、几根大枝先往上窜再往外平，外圈的梢往下垂"""
    r = np.random.default_rng(seed); S = Skel(.24); S.rng = r; R, H = 4.25, 6.7; tr = S.path([[0, -.6, 0], [.05, .35, .02], [.20, 1.1, -.08], [.10, 1.95, -.16], [-.06, 2.45, -.14]]); nt = len(tr); f = S.P[tr[-1]]
    for i, (a, L, h) in enumerate([(-3.25, .84, 4.3), (-2.2, .72, 5.2), (-1.05, .86, 4.5), (.1, .74, 5.4), (1.2, .84, 4.4), (2.2, .70, 5.2)]): limb(S, tr[-1 - i % 3], a, L * R, h, r, .46, .82)
    S.path([f, f + [.1, 1.3, .05], f + [-.05, 2.9, .1]], tr[-1])
    A = crown(r, 2900, R, lambda q: H - 2.1 * q ** 2.2, lambda q: 3.55 - 1.0 * q ** 1.6 + (1 - ss(.0, .35, q)) * .9, lobes=.15, void=9)
    S.grow(A, lambda i: i >= nt and np.linalg.norm(S.P[i] - f) > .85, 1.5, .52, droop(R), r); S.finish(.0075, .47); return S, r
def build(seed=41):
    S, r = old_tree(seed); cut = .042; Sc = Sculpt(.03, 1.6, 3); P = []; Th = []
    for c, br in S.chains(.0):
        q, w = S.P[c], S.r[c].copy()
        if br: w[0] = min(w[0], w[1] * 1.35)
        k = w > cut * .85; n = int(np.argmin(k)) if not k.all() else len(k)
        if n >= 2: P.append((q[:n], w[:n])); [Sc.cap(q[i], q[i + 1], w[i], w[i + 1], min(.12, w[i]), 0, len(P) - 1) for i in range(n - 1)]
        q, w = q[max(n - 1, 0):], w[max(n - 1, 0):]
        if len(q) >= 2 and (w[0] > .011 or len(q) > 3): j = np.unique(np.r_[np.arange(0, len(q), 2), len(q) - 1]); q, w = q[j], w[j]; Th.append(tube(q, np.r_[w[:-1], w[-1] * .5], 'cbark', 5 if w[0] > .026 else 3, (1, .7), (1.15, .95, .92), cap=False))
    for i, a in enumerate(np.arange(8) / 8 * 6.283 + r.normal(size=8) * .12):    # 板根：贴着地往外爬
        L = 1.15 + .45 * r.random(); t = np.linspace(0, 1, 10); b = a + .35 * np.sin(t * 3 + i) * t; q = np.stack([np.sin(b) * (.24 + L * t), .62 * (1 - t) ** 2.4 - .16 * t, np.cos(b) * (.24 + L * t)], 1); w = np.linspace(.21, .045, 10) * (1 + .12 * np.sin(t * 9 + i)); P.append((q, w)); [Sc.cap(q[j], q[j + 1], w[j], w[j + 1], .14, 0, len(P) - 1) for j in range(9)]
    for a, y, d, s in ((.7, .95, .36, .15), (3.3, 1.55, .27, .12), (5.0, .7, .40, .13)): c = np.array([np.sin(a) * d + .1, y, np.cos(a) * d]); Sc.ell(tuple(c), (s, s * .9, s), .08)    # 树瘤
    v, t = Sc.mesh(.045, 13500); V, T, uv, _ = tree7.bark_uv(v, t, Sc, P, .55); nn, _ = Sc.grad(V, .008); cx = Sc.convex(V, nn, .08); tr = Mesh(V, T, nn, uv, 'cbark', 'moss', col=(1.75, 1.42, 1.34)); tr.c = f32(tr.c * (1 + np.clip(cx * 1.1, -.5, .4) + noise(V, 1.2, 2) * .1)[:, None]); tr.w = f32(np.clip((nn[:, 1] + noise(V, 1.4, 3) * .7 - .45) * 1.4, 0, 1) * np.clip(1.6 - V[:, 1] * .5, 0, 1) * .8)
    C, Z, X, K = bunches(S, r, .028, .115, (.32, .45), .08); D = Dens(C, Z); cen = C.mean(0) * [1, .84, 1]
    Ci, Zi, *_ = clumps(C, Z, X, K, r, .62, .92, np.median(Z ** 2) * 6.); b = D.at(D.B, Ci); Ci, Zi = Ci[b > np.quantile(b, .52)], Zi[b > np.quantile(b, .52)]; Ci = Ci - D.normal(Ci, cen) * .16
    fl = join([flowers(r, Ci, Zi, D, cen, 3, k=.86), flowers(r, C, Z, D, cen)]); wood = join([tr, *Th]); print('樱花树：树干', len(tr.t), '细枝', sum(len(q.t) for q in Th), '花', len(C), '垫底', len(Ci), '范围', fl.p.min(0).round(1), fl.p.max(0).round(1)); return wood, fl
def soft(m, sky=1., sun=1.):
    """花瓣透光：里头和底下也有天光，灯只染一点点暖色；整棵树和三根亮起来的枝用同一套，不会一块白一块黑"""
    k = m.flag == 9; m.lit[k, 0] = (.54 + .46 * m.lit[k, 0]) * sky; m.lit[k, 1] *= .20; m.lit[k, 2] *= sun; return m
def twig(r, d):
    """拉绳时亮起来的三根枝：一根弯枝带几根短枝，花沿着枝开"""
    d = np.array(d, float); p, _ = spline([(0, 0, 0), d * .5 + [0, .16, 0], d], 9); W = [tube(p, np.r_[.27, .17, .13, np.linspace(.105, .03, 6)], 'cbark', 9, (1, .6), (1.2, 1.0, .96))]; C = []; ax = unit(d); sd = unit(np.cross(ax, [0, 1, 0]))
    for j in range(9):
        o = p[3 + j % 6] + (p[min(8, 4 + j % 6)] - p[3 + j % 6]) * r.random(); e = o + ax * r.uniform(.15, .45) + sd * (1 if j % 2 else -1) * r.uniform(.22, .5) + [0, r.uniform(-.18, .30), 0]; q, _ = spline([o, (o + e) / 2 + [0, .05, 0], e], 5); W.append(tube(q, np.linspace(.03, .010, 5), 'cbark', 5, (1, .7), (1.2, 1.0, .96))); C += [q[i] + r.normal(size=3) * .05 for i in (1, 2, 3, 4, 4)]
    C += [p[i] + r.normal(size=3) * .10 for i in (4, 5, 6, 7, 8, 8)]; C = np.array(C); Z = r.uniform(.30, .42, len(C)); D = Dens(C, Z, h=.10, sig=.22); return join(W), flowers(r, C, Z, D, C.mean(0), lo=.25, hi=.85)
