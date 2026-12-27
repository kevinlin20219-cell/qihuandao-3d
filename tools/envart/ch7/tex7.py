"""第七章贴图：一套可平铺的手绘感贴图（每层 1024，亮度在透明度里存高度），全部用代码画，没有外来素材。
用法：python3 tex7.py            → $OUT/tiles/*.png、$OUT/tiles.webp（竖着排成一条）、$OUT/tiles_h.webp（高度）
思路：先做高度图（石面、木纹、草叶笔触），再按「凸的地方亮、缝里暗而偏冷」上色，最后用笔触滤镜抹成一块一块的颜色。"""
import os, sys, numpy as np, cv2
OUT = os.environ.get('OUT', '/home/claude/w7'); os.makedirs(OUT + '/tiles', exist_ok=True)
N = 1024
NAMES = ['turf', 'dirt', 'rock', 'bark', 'wood', 'moss', 'snow', 'block', 'petal', 'metal', 'cbark', 'shingle', 'litter', 'rope', 'paint', 'ice']
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def rng(s): return np.random.default_rng(s)
def noise(seed, f, oct=4, gain=.5, ax=1., ay=1.):
    """可平铺的柔和噪声，-1..1；ax、ay 拉长方向"""
    r = rng(seed); fy = np.fft.fftfreq(N)[:, None] * N; fx = np.fft.rfftfreq(N)[None] * N; out = np.zeros((N, N), np.float32); a = 1
    for o in range(oct):
        k = np.sqrt((fx / ax) ** 2 + (fy / ay) ** 2); F = f * 2 ** o; S = np.exp(-((k - F) / (F * .45)) ** 2); W = (r.normal(size=S.shape) + 1j * r.normal(size=S.shape)) * S; n = np.fft.irfft2(W, (N, N)); out += a * n / (n.std() + 1e-9); a *= gain
    return (out / out.std() / 2.2).astype(np.float32)
def blur(h, s): return cv2.GaussianBlur(np.pad(h, [(64, 64), (64, 64)] + [(0, 0)] * (h.ndim - 2), 'wrap'), (0, 0), s)[64:-64, 64:-64]
def cells(seed, n, jitter=1., ax=1., ay=1., warp=None):
    """可平铺的格子：返回 最近距离、到边的距离、格子编号"""
    r = rng(seed); g = int(round(n ** .5)); P = np.array([[(i + .5 + jitter * (r.random() - .5)) / g, (j + .5 + jitter * (r.random() - .5)) / g] for i in range(g) for j in range(g)]); Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N
    if warp is not None: X = X + warp[0]; Y = Y + warp[1]
    d1 = np.full((N, N), 9., np.float32); d2 = d1.copy(); idx = np.zeros((N, N), np.int32)
    for k, (px, py) in enumerate(P):
        dx = (X - px + .5) % 1 - .5; dy = (Y - py + .5) % 1 - .5; d = np.sqrt((dx * ax) ** 2 + (dy * ay) ** 2); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx[m] = k; d1 = np.minimum(d1, d)
    return d1, d2 - d1, idx
def ramp(t, stops):
    t = np.clip(t, 0, 1); xs = [s[0] for s in stops]; cs = np.stack([hx(s[1]) for s in stops]); return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], -1).astype(np.float32)
def nz(h): a, b = np.percentile(h, [1, 99]); return np.clip((h - a) / (b - a + 1e-9), 0, 1).astype(np.float32)
def kuwahara(c, r=5, q=6):
    """笔触滤镜：把颜色抹成一小块一小块，边缘还是利落的"""
    p = 16; C = np.pad(c, ((p, p), (p, p), (0, 0)), 'wrap').astype(np.float32); L = C @ np.array([.3, .59, .11], np.float32); num = 0; den = 0; ks = 2 * r + 1; Y, X = np.mgrid[-r:r + 1, -r:r + 1]
    for i in range(8):
        a = i * np.pi / 4; w = np.exp(-(X * X + Y * Y) / (2 * (r * .55) ** 2)) * np.clip((X * np.cos(a) + Y * np.sin(a)) / (np.hypot(X, Y) + .5), 0, 1) ** 1.5; w[r, r] += .3; w = (w / w.sum()).astype(np.float32); m = cv2.filter2D(C, -1, w); m1 = cv2.filter2D(L, -1, w); v = np.maximum(cv2.filter2D(L * L, -1, w) - m1 * m1, 0); W = 1 / (1 + (v * 255 * 255) ** (q / 2) * .02); num = num + m * W[..., None]; den = den + W
    return (num / den[..., None])[p:-p, p:-p]
def shade(h, k, s=1.5):
    """从左上来的一点光，让高低看得出来"""
    b = blur(h, s); gx = np.roll(b, -1, 1) - np.roll(b, 1, 1); gy = np.roll(b, -1, 0) - np.roll(b, 1, 0); return np.clip(-(gx * .6 + gy * .8) * k, -.5, .5)
def cavity(h, s): return h - blur(h, s)
def tone(c, hue, k):
    """大片的冷暖变化"""
    return c * (1 + k * hue[..., None] * np.array([1., .35, -.8], np.float32))
def out(name, c, h, paint=4):
    c = np.clip(c, 0, 1).astype(np.float32); c = kuwahara(c, paint) if paint else c; c = np.clip(c, 0, 1); cv2.imwrite(f'{OUT}/tiles/{name}.png', (c[..., ::-1] * 255 + .5).astype(np.uint8)); cv2.imwrite(f'{OUT}/tiles/{name}_h.png', (nz(h) * 255 + .5).astype(np.uint8)); print(name, c.mean((0, 1)).round(3), flush=True)

def strokes(seed, n, ln, wd, cols, dirn, spread, base, order=None, tip=.35, seg=4):
    """一笔一笔画草叶：从暗到亮盖上去"""
    r = rng(seed); S = 2; M = N * S; img = (np.clip(base, 0, 1) * 255).astype(np.uint8); img = cv2.resize(img, (M, M), interpolation=cv2.INTER_LINEAR); H = np.zeros((M, M), np.uint8); hue = noise(seed + 5, 3, 3)
    for i in range(n):
        t = i / n; x, y = r.random(2) * M; a = dirn + r.normal() * spread; L = ln * S * (.6 + .8 * r.random()); w = wd * S * (.6 + .7 * r.random()); bend = r.normal() * .5; pts = []
        for k in range(seg + 1): u = k / seg; b = a + bend * u; pts.append((x + np.cos(a + bend * u * .5) * L * u, y + np.sin(a + bend * u * .5) * L * u, w * (1 - u) ** .7 * (.5 + 1.2 * min(u * 3, 1) * .6)))
        A = [(px - np.sin(a) * pw, py + np.cos(a) * pw) for px, py, pw in pts]; B = [(px + np.sin(a) * pw, py - np.cos(a) * pw) for px, py, pw in pts][::-1]; c = cols(t * .75 + r.random() * .25, hue[int(y / S) % N, int(x / S) % N], r); poly = np.array(A + B)
        x0, y0 = poly.min(0); x1, y1 = poly.max(0)
        for ox in ([0] + ([M] if x0 < 0 else []) + ([-M] if x1 >= M else [])):
            for oy in ([0] + ([M] if y0 < 0 else []) + ([-M] if y1 >= M else [])):
                q = np.round((poly + [ox, oy]) * 16).astype(np.int32); cv2.fillPoly(img, [q], tuple(float(v) for v in np.clip(c, 0, 1) * 255), cv2.LINE_AA, 4); cv2.fillPoly(H, [q], float(60 + 190 * t), cv2.LINE_AA, 4)
    return cv2.resize(img, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.resize(H, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def turf():
    b = ramp(nz(noise(1, 5)), [(0, '27431f'), (1, '3a5c28')]); g = [hx('35591f'), hx('4c7a2b'), hx('6a9a3a'), hx('8db54d')]
    def cols(t, h, r): x = np.clip(t * 3, 0, 2.99); i = int(x); c = g[i] * (1 - x + i) + g[i + 1] * (x - i); return c * (1 + h * np.array([.16, .02, -.12])) * (.93 + .14 * r.random())
    c, h = strokes(3, 15000, 40, 3.1, cols, -np.pi / 2, .75, b); out('turf', c, h, 3)
def litter():
    b = ramp(nz(noise(11, 6)), [(0, '2c2a1f'), (1, '46402b')]); g = [hx('3b3a24'), hx('57522f'), hx('6f6338'), hx('8b7443')]
    def cols(t, h, r): x = np.clip(t * 3, 0, 2.99); i = int(x); c = g[i] * (1 - x + i) + g[i + 1] * (x - i); c = c * (.55 if r.random() < .25 else 1) + (hx('4f6b30') * .45 if r.random() < .22 else 0); return c * (1 + h * np.array([.12, .02, -.1]))
    c, h = strokes(13, 9000, 34, 1.9, cols, 0, 2.2, b); c2, h2 = strokes(14, 420, 26, 8, lambda t, h, r: [hx('8a6a35'), hx('9b7a3a'), hx('6d5a2c'), hx('7c7a3a')][r.integers(4)] * (.8 + .4 * r.random()), 0, 3, c, seg=5); out('litter', c2, np.maximum(h * .7, h2), 3)
def dirt():
    h = noise(21, 4, 5, .55) * .6; d, e, i = cells(22, 700, 1.); r = rng(23); on = r.random(900)[i]; size = r.random(900)[i]; peb = np.clip(1 - d / (.008 + .011 * size), 0, 1) ** .5 * (on < .05) * np.clip(noise(29, 4, 2) * 5 - .6, 0, 1); H = nz(h) * .6 + peb * .45; c = ramp(nz(h * .5 + noise(24, 14, 3) * .10 + noise(26, 2, 2) * .5), [(0, '6c5f4c'), (.5, '7d7059'), (1, '8f8168')]); c = tone(c, noise(25, 2, 2), .07); c = c + (noise(27, 120, 3, .7)[..., None] * .035 + np.clip(noise(28, 60, 2) - .55, 0, 1)[..., None] * .10); pc = np.stack([hx('84745a'), hx('75674f'), hx('8d7a5a'), hx('7b6d57')])[(on * 97).astype(int) % 4]; m = np.clip(peb * 3, 0, 1)[..., None]; c = c * (1 - m) + pc * m; c = c * (1 + cavity(H, 5)[..., None] * 1.1) + shade(H + noise(27, 120, 3, .7) * .03, 2.6, .8)[..., None] * .6; out('dirt', c, H, 2)
def facet(seed, n, tilt, wob=.012):
    w = (noise(seed + 1, 5, 3) * wob, noise(seed + 2, 5, 3) * wob); d, e, i = cells(seed, n, 1., warp=w); r = rng(seed + 3); a = r.random(4000) * 6.28; k = r.random(4000); g = r.random(4000); g1 = int(round(n ** .5)); Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N; return (g[i] * .8 + tilt * d * g1 * np.cos(np.arctan2(noise(seed + 7, 2, 1), noise(seed + 8, 2, 1)) + a[i]) * (.5 + k[i])), e * g1
def rock():
    a, e = facet(31, 26, .9); b, f = facet(41, 170, .7); H = nz(a) * .66 + nz(b) * .26 + nz(noise(45, 30, 3, .6)) * .08; crack = np.clip(1 - e / .045, 0, 1) ** 1.6 * np.clip(noise(46, 3, 2) * 2 + .45, 0, 1); H = H - crack * .5; c = ramp(nz(H * .75 + noise(47, 3, 3) * .12), [(0, '4b4f55'), (.35, '6d7073'), (.7, '90908c'), (1, 'b3afa3')]); c = tone(c, noise(48, 2, 3), .06); c = c * (1 + np.clip(cavity(H, 7), -.5, .5)[..., None] * 1.5) + shade(H, 3.2, 1.2)[..., None] * .5; c = c * (1 - crack[..., None] * .55 * np.array([1, .95, .85])); out('rock', c, H, 5)
def bark():
    """大树皮（顺着 v 往上长）：几条宽脊互相分开又并拢，脊面上有竖纹和横裂；缝里暗红褐，脊背暖灰褐，边上磨亮。对比收着，远看是一整片，不是毛"""
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N; w = noise(51, 2, 3, .5, 1, .45) * .050 + noise(52, 7, 2, .5, 1, .35) * .010
    f = 7; ph = (X + w) * f; k = np.abs((ph % 1) - .5) * 2; split = noise(53, 5, 2, .5, 1, .30); k2 = np.abs(((X + w * 1.5 + .013 * split) * f * 2 % 1) - .5) * 2      # k=0 在脊中间，1 在缝里
    g1 = np.clip((k - .70) / .30, 0, 1) ** 1.3; g2 = np.clip((k2 - .82) / .18, 0, 1) * np.clip(split * 2.2 + .1, 0, 1)
    d, e, i = cells(54, 100, 1., 1., .22, warp=(w, noise(55, 6, 2) * .012)); crk = np.clip(1 - e / .009, 0, 1) ** .8 * np.clip(1 - g1 * 2, 0, 1) * np.clip(noise(61, 6, 2) * 1.6 + .35, 0, 1); r = rng(56); lift = r.random(200)[i]
    grain = noise(57, 30, 3, .6, 1, .12); H = (1 - g1) ** .6 * (.78 + .12 * lift) - g2 * .34 - crk * .24 + grain * .085 + noise(58, 60, 2, .5, 1, .14) * .02
    c = ramp(nz(H), [(0, '2f211d'), (.34, '523f33'), (.68, '735d49'), (1, '9a8266')]); c = tone(c, noise(59, 2, 2) + (lift - .5) * .5, .08); c = c * (1 + np.clip(cavity(H, 9), -.35, .30)[..., None] * .8) + shade(H, 1.9, 1.8)[..., None] * .35
    g = np.clip(noise(60, 4, 3) * 1.5 - .7, 0, 1)[..., None] * np.clip(1 - g1 * 2, 0, 1)[..., None]; c = c * (1 - g * .4) + hx('7c8a52') * g * .4; out('bark', c, H, 5)
def wood():
    """木板：木纹顺着 u；一张里 4 条，深浅不一"""
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N; r = rng(61); H = np.zeros((N, N), np.float32); C = np.zeros((N, N, 3), np.float32); g = noise(62, 3, 3, .5, .3, 1); 
    for k in range(4):
        m = (Y * 4).astype(int) == k; cy = r.random() * .1 + .06; kx = r.random(); ky = (k + .3 + .4 * r.random()) / 4; dx = (X - kx + .5) % 1 - .5; dy = Y - ky; knot = np.exp(-((dx / .035) ** 2 + (dy / .022) ** 2)); f = (Y + g * .012 + knot * .03 * np.sign(dy)) * (22 + 8 * r.random()) + noise(63 + k, 2, 2, .5, .25, 1) * .8; ln = .5 + .5 * np.sin(f * 6.283); fine = noise(70 + k, 70, 2, .5, .05, 1); h = ln * .26 + fine * .04 + .5 - knot * .25; v = .86 + .28 * r.random(); c = ramp(nz(h + noise(75 + k, 3, 2, .5, .4, 1) * .25), [(0, '6b4a2d'), (.4, '8f6840'), (1, 'b98f5f')]) * v; c = c * (1 - knot[..., None] * .45); H[m] = h[m]; C[m] = c[m]
    C = C + shade(H, 1.4, 1)[..., None] * .12; out('wood', tone(C, noise(79, 2, 2), .05), H, 3)
def moss():
    b = ramp(nz(noise(81, 6)), [(0, '34491f'), (1, '4c6528')]); g = [hx('435d24'), hx('5f7d2f'), hx('7f9c3d'), hx('a3b956')]
    def cols(t, h, r): x = np.clip(t * 3, 0, 2.99); i = int(x); c = g[i] * (1 - x + i) + g[i + 1] * (x - i); return c * (1 + h * np.array([.18, .03, -.1]))
    c, h = strokes(83, 26000, 9, 5.2, cols, 0, 3, b, seg=2); H = h * .35 + nz(noise(84, 9, 3)) * .65; c = c * (1 + cavity(H, 14)[..., None] * .9) + shade(H, 4, 5)[..., None] * .35; out('moss', c, H, 3)
def snow():
    H = nz(noise(91, 3, 4, .5)); f = noise(92, 90, 2); c = ramp(H * .85 + .1 + f * .02, [(0, 'a9bfdd'), (.5, 'd3e0f0'), (1, 'f7faff')]); c = c + shade(H, 7, 3)[..., None] * np.array([.32, .28, .2]); out('snow', c, H + f * .05, 4)
def block():
    """砌石：大小不一的石块，每块有自己的深浅，边上磕掉一点"""
    r = rng(101); H = np.zeros((N, N), np.float32); K = np.zeros((N, N), np.float32); rows = [0, 150, 330, 470, 640, 800, 1024]; hw = (noise(102, 12, 3) * 5).astype(np.int32); Y, X = np.mgrid[0:N, 0:N]; X = (X + hw) % N; Yw = (Y + np.roll(hw, 200, 1)) % N
    for j in range(6):
        y0, y1 = rows[j], rows[j + 1]; xs = [0]; 
        while xs[-1] < N - 130: xs.append(min(N, xs[-1] + int(r.integers(130, 300))))
        xs[-1] = N; off = int(r.integers(N))
        for a, b in zip(xs[:-1], xs[1:]):
            x = (X + off) % N; ins = np.minimum(np.minimum(x - a, b - x), np.minimum(Yw - y0, y1 - Yw)); m = ins >= 0; ex = np.clip(ins / 15., 0, 1) ** .6; H[m] = (ex * (.7 + .3 * r.random()))[m]; K[m] = r.random()
    f, _ = facet(103, 90, .8); H2 = H + nz(f) * .2 * (H > .3) + noise(104, 30, 3) * .05; c = ramp(nz(H2 * .8 + K * .16), [(0, '4a4846'), (.3, '7b766c'), (.65, '979080'), (1, 'b2a994')]); c = tone(c, (K - .5) * 1.0, .07); c = c * (1 + np.clip(cavity(H2, 9), -.5, .4)[..., None] * 1.0) + shade(H2, 2.6, 1.5)[..., None] * .45; g = np.clip(1 - H * 2.2, 0, 1)[..., None] * np.clip(noise(105, 4, 2) + .6, 0, 1)[..., None]; c = c * (1 - g * .5) + hx('4d5a34') * g * .5; out('block', c, H2, 4)
def petal():
    t = cv2.imread(f'{OUT}/tiles/turf.png')[..., ::-1].astype(np.float32) / 255; h0 = cv2.imread(f'{OUT}/tiles/turf_h.png', 0).astype(np.float32) / 255; g = [hx('e07a9e'), hx('f09ab5'), hx('f7b9cb'), hx('fddbe4')]; D = noise(111, 3, 3); t = t * .86 + hx('c98a93') * .14
    def cols(q, h, r): return g[min(3, int(q * 3 + r.random()))] * (.92 + .1 * r.random())
    c, h = strokes(112, 6400, 19, 7.6, cols, 0, 3.1, t, seg=4); out('petal', c, h0 * .4 + h * .6, 2)
def metal():
    f = noise(121, 14, 3, .5); p = noise(122, 3, 3, .5); H = f * .10 + p * .3; c = ramp(nz(H), [(0, '86602a'), (.5, 'ad8238'), (1, 'cfa355')]); v = np.clip(noise(123, 5, 4) * 1.7 - 1.05, 0, 1)[..., None]; c = c * (1 - v * .6) + hx('4f8f7c') * v * .6; out('metal', c, H, 4)
def cbark():
    """樱花树皮：横着的皮孔"""
    H = noise(131, 5, 4, .5, .35, 1) * .35; r = rng(132); L = np.zeros((N, N), np.float32)
    for _ in range(420): x, y = r.integers(0, N, 2); l = int(r.integers(12, 60)); w = int(r.integers(2, 6)); [cv2.ellipse(L, (int(x + ox), int(y + oy)), (l, w), r.normal() * 5, 0, 360, float(.5 + .5 * r.random()), -1, cv2.LINE_AA) for ox in (-N, 0, N) for oy in (-N, 0, N) if -70 < x + ox < N + 70 and -9 < y + oy < N + 9]
    c = ramp(nz(H), [(0, '4a3433'), (.5, '6f5350'), (1, '94746c')]); c = c * (1 - L[..., None] * .22) + hx('b08f80') * np.clip(blur(L, 1.2) - .35, 0, 1)[..., None] * .7; out('cbark', c + shade(H + L * .3, 2)[..., None] * .4, H + L * .3, 4)
def shingle():
    """木瓦：一排压一排"""
    r = rng(141); H = np.zeros((N, N), np.float32); C = np.zeros((N, N, 3), np.float32); Y, X = np.mgrid[0:N, 0:N].astype(np.float32); g = noise(142, 40, 3, .5, 1, .06); R = 8; rh = N / R; wob = noise(143, 8, 2) * 6
    for j in range(R):
        n = 7; off = r.random() * N; ed = np.sort((np.arange(n) + .7 * r.random(n)) / n * N)
        for k in range(n):
            a = ed[k]; b = ed[(k + 1) % n] + (N if k == n - 1 else 0); x = (X + off - a + wob * .3) % N; drop = r.random() * 14; y = Y - j * rh; m = (x < b - a) & (y >= 0) & (y < rh); u = np.minimum(x, b - a - x); h = np.clip(u / 7, 0, 1) * (.35 + .65 * np.clip((y + drop) / rh, 0, 1)); h = np.where(y > rh - 4 - drop * .4, .05, h); v = .75 + .5 * r.random(); H[m] = h[m]; C[m] = (ramp(nz(g * .5 + h * .6), [(0, '4a3b34'), (.5, '7a6352'), (1, 'a68c72')]) * v)[m]
    c = C * (1 + np.clip(cavity(H, 8), -.6, .4)[..., None] * 1.2); out('shingle', tone(c, noise(149, 2, 2), .07), H, 3)
def rope():
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N; f = (X * 8 + Y * 8) % 1; H = np.sin(f * np.pi) ** .7 + noise(151, 60, 2, .5, 1, 1) * .06; g = np.sin((X * 40 - Y * 24) * 6.283) * .06; c = ramp(nz(H + g), [(0, '59412a'), (.5, '9b7b4e'), (1, 'd0b27d')]); out('rope', c, H, 3)
def paint():
    """刷了漆的木头：近白，刷痕、边上磨掉一点"""
    f = noise(161, 7, 3, .5); p = noise(162, 3, 3); c = ramp(nz(f * .4 + p * .6), [(0, 'c4c3b8'), (.5, 'dedccf'), (1, 'f3f0e4')]); w = np.clip(noise(163, 9, 3, .6, .4, 1) * 2 - 1.75, 0, 1)[..., None]; c = c * (1 - w * .4) + hx('b59a78') * w * .4; out('paint', c, f * .4 + p * .3, 4)
def ice():
    d, e, i = cells(171, 30, 1.); p = noise(172, 4, 4); c = ramp(nz(p + e * 2), [(0, '5f9cc4'), (.5, '8fc4e0'), (1, 'd6f0fa')]); out('ice', c + np.clip(1 - e / .02, 0, 1)[..., None] * .25, p, 5)
if __name__ == '__main__':
    pick = sys.argv[1:] or NAMES
    for n in pick: globals()[n]()
    S = np.concatenate([cv2.imread(f'{OUT}/tiles/{n}.png') for n in NAMES]); H = np.concatenate([cv2.imread(f'{OUT}/tiles/{n}_h.png', 0) for n in NAMES])
    cv2.imwrite(f'{OUT}/tiles_col.png', S); cv2.imwrite(f'{OUT}/tiles_h.png', H)
    cv2.imwrite('/tmp/tiles.jpg', cv2.vconcat([cv2.hconcat([cv2.resize(cv2.imread(f'{OUT}/tiles/{n}.png'), (400, 400), interpolation=cv2.INTER_AREA) for n in NAMES[k:k + 4]]) for k in range(0, 16, 4)]))
