"""云海贴图：一层小团云，四边能接上。输出 sea.png（左高度、中受光、右透气），pack7 再压成 webp。
用法：python3 sea7.py"""
from kit7 import *
import cv2
N = 1024; M = 150.   # 一张贴图铺 150 米
def tnoise(f, seed, o=4):
    """四边接得上的噪声（0–1）"""
    a = np.arange(N) / N * 6.283185; X, Y = np.meshgrid(a, a); s = np.zeros((N, N)); w = 1.; r = np.random.default_rng(seed)
    for i in range(o):
        for _ in range(7): kx, ky = r.integers(-f, f + 1), r.integers(-f, f + 1); s += w * np.sin(X * kx + Y * ky + r.random() * 6.28) * (0 if kx == ky == 0 else 1)
        w *= .58; f *= 2
    s -= s.min(); return s / s.max()
def make():
    r = np.random.default_rng(12); px = N / M; cov = tnoise(3, 5, 4); cov = np.clip((cov - .20) / .34, 0, 1); P = []
    def at(c): return cov[(c[:, 1].astype(int)) % N, (c[:, 0].astype(int)) % N]
    c = r.random((1750, 2)) * N; k = at(c); c = c[r.random(len(c)) < k ** 1.1]; k = at(c); R0 = (1.8 + 4.6 * r.random(len(c)) ** 1.7) * (.5 + .6 * k) * px; z0 = (-.6 + 3.4 * k * r.random(len(c)) ** 1.2) * px; P.append(np.c_[c, z0, R0, np.full(len(c), .62)])
    for gen, (m, s0, s1, fl) in enumerate(((7, .30, .58, .74), (5, .26, .50, .80))):
        b = P[-1]; i = np.repeat(np.arange(len(b)), m); a = r.random(len(i)) * 6.283; e = np.sqrt(r.random(len(i))) * .92; R = b[i, 3] * (s0 + (s1 - s0) * r.random(len(i))); P.append(np.c_[b[i, 0] + np.cos(a) * e * b[i, 3], b[i, 1] + np.sin(a) * e * b[i, 3], b[i, 2] + b[i, 3] * b[i, 4] * np.sqrt(1 - e * e) - R * fl * .45, R, np.full(len(i), fl)])
    h = f32(np.full((N, N), 0.)); base = f32(np.clip(cov, 0, 1) ** .8 * 1.1 * px); h[:] = base
    for q in P: q = f32(q); L.seaputs(fp(h), N, fp(q), len(q), CF(.7 * px))
    h = f32(cv2.GaussianBlur(np.tile(h, (3, 3))[N - 32:2 * N + 32, N - 32:2 * N + 32], (0, 0), 1.7)[32:-32, 32:-32]); h = np.ascontiguousarray(h); sun, occ = np.zeros_like(h), np.zeros_like(h); l = unit(np.array([[SUN[0], SUN[1] * .72, SUN[2]]]))[0]; L.sealight(fp(h), N, CF(l[0]), CF(l[2]), CF(l[1]), CF(.020), 46, fp(sun), fp(occ))
    B = lambda q, s: cv2.GaussianBlur(np.tile(q, (3, 3))[N - 99:2 * N + 99, N - 99:2 * N + 99], (0, 0), s)[99:-99, 99:-99]
    gx = cv2.Sobel(np.tile(h, (3, 3))[N - 9:2 * N + 9, N - 9:2 * N + 9], cv2.CV_32F, 1, 0, ksize=3)[9:-9, 9:-9] / 8; gz = cv2.Sobel(np.tile(h, (3, 3))[N - 9:2 * N + 9, N - 9:2 * N + 9], cv2.CV_32F, 0, 1, ksize=3)[9:-9, 9:-9] / 8; nl = (-gx * l[0] - gz * l[2] + l[1]) / np.sqrt(1 + gx * gx + gz * gz); lit = np.clip(nl * .62 + .38, 0, 1) * (.18 + .82 * (.65 * sun + .35 * B(sun, 7)))
    H = h.max(); print('puffs', sum(map(len, P)), 'max m', H / px, 'mean', h.mean() / px, 'lit', lit.mean(), 'occ', occ.mean()); lit = B(lit, 1.2) * .55 + B(lit, 4.5) * .45; im = np.concatenate([h / H, np.clip(lit, 0, 1), np.clip(occ * .7 + B(occ, 5) * .3, 0, 1)], 1); cv2.imwrite(OUT + '/sea.png', (im * 255 + .5).astype(np.uint8)); return H / px
if __name__ == '__main__': make()
