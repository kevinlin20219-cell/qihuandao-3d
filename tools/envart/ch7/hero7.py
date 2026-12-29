"""通用精修素材（site/models/hero_v1）接进第七章：读出模型，变成 kit7 的 Mesh，和别的东西一起烘光、打包。
flag 20 = 通用石头，21 = 通用树、灌木（B = 贴图：0 阔叶、1 针叶、2 蕨和圆叶灌木、3 灌木；g = 1 叶子、0 树干）。
c = (模型自带的遮蔽, 随机／青苔／石头种类, 每棵一个随机数；石头是 0 长苔、1 积雪)。石头的 w = 转了多少（一圈 = 1），法线贴图要跟着转，见 kit7 的 move。
材质是 ch7_hero.ts。pack7.py 会把这两种挑出来单独成一块（hrock_、hleaf_ 开头）。"""
import os, sys, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_ + '/../hero')
import heropack
from kit7 import Mesh, f32, quat
V = os.environ.get('HERO7', H_ + '/../../../site/models/hero_v1/'); S = {}      # 第七章的包是用第六次的树和石头（0bc46ed）做的：重跑某一块时把 HERO7 指到那一版，不然新旧树混着、面数超 150 万
for f in ('hero', 'trees', 'pines', 'low', 'shrub'): S.update(heropack.read(V + f + '.wasm'))
KIND = lambda n: 1 if n.startswith(('fir', 'pin')) else 3 if n.startswith(('shrA', 'shrD', 'shrB')) else 2 if n.startswith(('fern', 'vine', 'shrC')) else 0
EMPTY = lambda: Mesh(np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)))
def get(n, rnd=0.5, rock=False, snow=False):
    m = S[n]; c = m['c'] / 255.; k = Mesh(m['p'], m['i'], m['n'][:, :3] / 127., m['u'] / 65535., 'rock' if rock else 'moss', col=1., flag=20 if rock else 21); k.B[:] = 0 if rock else KIND(n)
    k.c = f32(np.stack([c[:, 0], c[:, 2], np.full(len(c), float(snow) if rock else rnd)], 1)); k.g = f32(c[:, 3]); k.w = np.zeros(len(c), np.float32); return k
ROCKS = ('rockB', 'rockC', 'rockD', 'rockE', 'rockF'); PEBS = ('pebA', 'pebB', 'pebC')
def hrock(seed, size, snow=False, near=None, **_):
    """和 kit7.rock 差不多大的通用石头。大的用细模，中的用远模（贴图一样细），小的用圆石子：方的岩块缩小了像砖头"""
    r = np.random.default_rng(int(seed) + 77); s = np.broadcast_to(f32(size), 3); big = float(s.max()); near = big > .92 if near is None else near
    j = int(r.integers(5)); n = PEBS[j % 3] if big < .62 else ROCKS[j] + ('' if near else '_f'); m = get(n, rock=True, snow=snow); e = m.p.max(0) - m.p.min(0); k = float((s[0] + s[2]) * 2.05 / (e[0] + e[2])); m.p = f32(m.p * k); return m.move((0, 0, 0), quat([0, 1, 0], r.random() * 6.283))
def htree(r, h, kind, near=False, base=None):
    """kind: pin 松树（下半截是光杆）、fir 云杉、oak 阔叶"""
    k = int(r.integers(3)); n = {'pin': ['pinA'] * 3, 'fir': ['firA', 'firA_b', 'firA'], 'oak': ['treeA', 'treeA_b', 'treeA_c']}[kind][k]; m = get(n if near else n + 'F', r.random()); m.p = f32(m.p * (h / float(m.p[:, 1].max()))); return m
def hbush(r, c, s, low=False):
    n = ('shrA', 'shrA_b', 'shrD', 'shrD_b', 'shrC')[int(r.integers(5))]; m = get(n, r.random()); e = m.p.max(0) - m.p.min(0); m.p = f32(m.p * float(s * 2.45 / max(e[0], e[2]))); return m.move(q=quat([0, 1, 0], r.random() * 6.28)).move(tuple(c))
def hfern(r, c, s): m = get(('fernA', 'fernA_b')[int(r.integers(2))], r.random()); m.p = f32(m.p * float(s)); return m.move(q=quat([0, 1, 0], r.random() * 6.28)).move(tuple(c))
