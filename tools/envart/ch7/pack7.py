"""把各块合成一个包：site/models/ch7_env/{ch7.wasm,tiles.webp,tiles_h.webp,leaf.webp}"""
import os, pickle, glob, cv2, numpy as np
from kit7 import *
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../site/models/ch7_env'); os.makedirs(D, exist_ok=True)
z = lambda n: pickle.load(open(f'{OUT}/z_{n}.pkl', 'rb')); have = lambda n: os.path.exists(f'{OUT}/z_{n}.pkl'); P = Pack()
mesh0 = P.mesh
def split_mesh(name, m):
    """flag 20、21 是通用石头和树，材质不一样，挑出来放进 hrock_…、hleaf_…"""
    f = m.flag[m.t[:, 0]]
    for fl, pre in ((20, 'hrock_'), (21, 'hleaf_')):
        k = f == fl
        if not k.any(): continue
        z_, _, rest = name.partition('.'); assert rest, name; q = m.copy(); q.t = m.t[k]; HP.setdefault((z_, pre + rest.split('_', 1)[-1] if '_' in rest else pre + 'main'), []).append(q)
    k = f < 20
    if k.any(): q = m.copy(); q.t = m.t[k]; mesh0(name, q)
HP = {}; P.mesh = split_mesh
def gid(m, g): m.lit = m.lit.copy() if m.lit is not None else None; m.lit[m.flag == 2, 3] = g; return m
def gidx(m, g):
    """路灯按最近的一盏分组，别的小灯都归 g"""
    lp = np.array([[-10.9, 130.1], [3.4, 112.4], [-6.9, 93.6]]); f = np.where(m.flag == 2)[0]; d = np.hypot(m.p[f][:, None, 0] - lp[:, 0], m.p[f][:, None, 2] - lp[:, 1]); m.lit[f, 3] = np.where(d.min(1) < .35, 9 + d.argmin(1), g); return m
def clearing(m, L):
    """支线摆东西的地方，把草和小花拿掉。L = [(x, z, 半径)…]，m 已经在章节坐标里"""
    c = m.p[m.t].mean(1); w = m.flag[m.t[:, 0]]; k = np.ones(len(m.t), bool)
    for x, zz, r in L: k &= ~((np.hypot(c[:, 0] - x, c[:, 2] - zz) < r) & (c[:, 1] < 1.0))
    q = m.copy(); q.t = m.t[k]; print('让开', len(m.t) - k.sum()); return q
CLEAR = dict(glass=[(-22.7, -8.6, .95), (-19.6, -13.4, .75), (-18.2, -12.6, .6)], cherry=[(18.2, -13.2, 1.2), *[(x, zz, .42) for x, zz in ((13.9, -10.9), (21.1, -5.9), (26.1, -13.1), (18.9, -18.1), (26.1, -10.9))]], gear=[(17.6, -52.6, .55)], wheel=[(-24.6, -46.6, .45), (-22, -46.2, .4)])
if have('plat'): d = z('plat'); P.mesh('sky.ground', d['ground']); P.mesh('sky.solid', gid(d['solid'], 0)); P.mesh('sky.leaf', d['leaf']); P.mesh('trunk', d['trunk']); P.mesh('fruit', gid(d['fruit'], 0)); [P.mesh(n, m) for n, m in d['items'].items()]; P.mesh('crown', d['crown'])
for i, k in enumerate(('glass', 'wheel', 'cherry', 'gear')):
    if have('bridge_' + k): d = z('bridge_' + k); P.mesh('bridge_' + k, gid(d['solid'], 5 + i)); P.mesh('bridge_' + k + '_leaf', d['leaf'])
    if have(k):
        d = z(k); P.mesh(f'sky.ground_{k}', d['ground']); P.mesh(f'sky.solid_{k}', d['solid'] if k in ('glass', 'gear') else gid(d['solid'], i + 1)); P.mesh(f'sky.leaf_{k}', clearing(d['leaf'], CLEAR[k]))
        for n, m in d.get('items', {}).items(): P.mesh(n, m)
        if k == 'cherry':
            for j, m in enumerate(d['harp']): P.mesh(f'harp{j}', gid(m, 20 + j))
            P.mesh('pulse', d['pulse']); [(P.mesh(f'twig{j}', a), P.mesh(f'twig{j}_leaf', b)) for j, (a, b) in enumerate(d['twigs'])]
if have('side'): [P.mesh(n, m) for n, m in z('side')['items'].items()]
if have('mist'): [P.mesh(n, m) for n, m in z('mist')['items'].items()]
if have('pipe'): d = z('pipe'); P.mesh('sky.solid_pipe', d['solid']); P.mesh('sky.leaf_pipe', d['leaf'])
def cutz(m, z0, ax=2):
    """按 z 切成两半：离大圆坑近的、林子深处的"""
    c = m.p[m.t].mean(1)[:, ax]; out = []
    for k in (c < z0, c >= z0):    # 用不到的点一起扔掉，不然包围球还是整块那么大，转过身去也照样画
        q = m.copy(); t = m.t[k]; u, inv = np.unique(t.ravel(), return_inverse=True); n = len(m.p); q.__dict__ = {a: (v[u] if isinstance(v, np.ndarray) and len(v) == n and a != 't' else v) for a, v in q.__dict__.items()}; q.t = inv.reshape(-1, 3).astype(m.t.dtype); out.append(q)
    return out
if have('path'):
    d = z('path'); gidx(d['solid'], 13)
    for n in ('ground', 'solid', 'leaf'): a, b = cutz(d[n], 104); P.mesh(f'land.{n}_path', a); P.mesh(f'land.{n}_path_deep', b)
if have('pit'): d = z('pit'); P.mesh('land.ground_pit', d['ground']); P.mesh('land.solid_pit', d['solid']); P.mesh('land.solid_pit_seats', d['seats']); P.mesh('land.leaf_pit', d['leaf']); [P.mesh(n, m) for n, m in d['items'].items()]
if have('landfar'):    # 分成前后两半：看这边时那边不用画
    d = z('landfar'); P.mesh('land.river_far', d['river'])
    for n in ('solid', 'leaf'): a, b = cutz(d[n], 14); P.mesh(f'land.{n}_far', b); aw, ae = cutz(a, 0, 0); P.mesh(f'land.{n}_far_nw', aw); P.mesh(f'land.{n}_far_ne', ae)
LAMP = []; C0 = dict(plat=(0, -30), glass=(-20, -12), wheel=(-20, -48), cherry=(20, -12), gear=(20, -48), path=(0, 0), pit=(0, 0))
for k, c in C0.items():
    if have(k): LAMP += [(l[0] + c[0], l[1], l[2] + c[1], l[3], l[5]) for l in z(k).get('lamps', [])]
import pickle as _p
if have('plat'): LAMP += [(l[0], l[1], l[2] - 30, l[3], l[5]) for l in _p.load(open(OUT + '/tree.pkl', 'rb'))['lamps']]
P.data('peaks', np.load(OUT + '/peak.npy').ravel()); P.data('lamps', np.array(LAMP, np.float32)); print('灯', len(LAMP))
for (z_, n), L_ in HP.items(): mesh0(f'{z_}.{n}', join(L_))
P.save(D + '/ch7.wasm')
for f, q in (('tiles_col.png', 88), ('tiles_h.png', 82)) if os.path.exists(OUT + '/tiles_col.png') else (): cv2.imwrite(f"{D}/{'tiles' if 'col' in f else 'tiles_h'}.webp", (lambda im: np.concatenate([np.concatenate([np.pad(t, ((16, 16), (16, 16)) + ((0, 0),) * (t.ndim - 2), mode='wrap') for t in np.split(q4, 4)], 1) for q4 in np.split(im, 4)]))(cv2.imread(f'{OUT}/{f}', -1)), [cv2.IMWRITE_WEBP_QUALITY, q])
for f, q in (('peak', 86), ('peak_l', 78)) if os.path.exists(OUT + '/peak.png') else (): cv2.imwrite(f'{D}/{f}.webp', cv2.imread(f'{OUT}/{f}.png', -1), [cv2.IMWRITE_WEBP_QUALITY, q])
if os.path.exists(OUT + '/sea.png'): cv2.imwrite(f'{D}/sea.webp', cv2.imread(OUT + '/sea.png', 0), [cv2.IMWRITE_WEBP_QUALITY, 90])
from PIL import Image
if os.path.exists(OUT + '/leaf.png'): Image.open(OUT + '/leaf.png').save(D + '/leaf.webp', quality=90, exact=True, method=5)
print({f: os.path.getsize(D + '/' + f) // 1024 for f in os.listdir(D)})
