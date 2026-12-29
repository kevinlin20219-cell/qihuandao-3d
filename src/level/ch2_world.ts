// 第二章「河谷」的环境配置。引擎在 env_world.ts（三章共用），地形和布点由 tools/envart/ch2/ 生成。
import { addGround } from './hero_ground';
import { addFoam } from './hero_water';
import { LEAF_AIRY, LEAF_PINE, LEAF_SHRUB } from './hero_leaf';
import { addGrass } from './hero_grass';
import { addWillow } from './hero_willow';
import { addWild } from './hero_wild';
import { addSakura } from './hero_sakura';
import * as THREE from 'three';
import { Ch2Animals } from './ch2_animals';
import { Ch2Camp } from './ch2_camp';
import { EnvWorld, type EnvCfg, type WorldOpts } from './env_world';

const CFG: EnvCfg = {
  id: 'ch2', cliff: true, far2: true, leaf: 'leaf2', models: true, map: { x0: -100, z0: -104, span: 224 }, level: -.35,
  water: { lane: { from: 18 }, stones: { z: -8, half: 3, n: 12, restFrom: 18 }, boil: { z: -45, at: [2, -55.4] }, rings: [[5.94, -46.38, .155], [5.455, -46.34, .116]], pools: [{ x: 39, y: -.12, z: 56, w: 11.6, d: 9.6 }], upstream: true, probes: [[0, .1, -19], [0, .1, 3], [10.5, .1, 35.5], [28, .1, 45], [2, .1, -47]] }, // 池 = 石龟池
  butterflies: [[-16, 16], [-18, 11], [-10, 22], [-15, 2], [-18, -8], [-10, -13], [14, 8], [18, -2], [12, -12], [33, 63], [46, 63], [47, 50], [38, 70], [-20, -30]],
  fish: [[-2.5, -.33, 1, 5], [2.5, -.33, 12, 5], [1, -.33, -15, 4], [0, -.33, 21, 4], [29, -.33, 43.5, 5], [36.5, -.10, 54.5, 3], [41, -.10, 57.8, 3]],
  ducks: { x: 1.3, z: -1.2, rx: 2.1, rz: 3.0 }, smoke: [-12.5, 0, 26.5],
  earth: '(1. - smoothstep(20., 23., lp.y) * smoothstep(52., 49., lp.y) * smoothstep(60., 52., lp.x)) * smoothstep(-43., -40., lp.y)',
  turf: '(smoothstep(31., 35., lp.x) * smoothstep(54., 48., lp.x) * smoothstep(20., 23., lp.y) * smoothstep(36., 33., lp.y))',
  hero: { // 第二章的天光又亮又蓝：叶子的颜色压深、往黄绿走，不然整片发白、偏薄荷色。每棵树有深、中、浅三种，不是一片同样的亮黄绿
    leaf: { ...LEAF_AIRY, dark: [.024, .074, .020], mid: [.050, .126, .026], light: [.106, .188, .040], vary: [.30, .08, -.05], lift: 1.12, tones: [[.78, .88, 1.04], [.92, .97, 1.0], [1.12, 1.04, .80]] },
    pine: { ...LEAF_PINE, dark: [.022, .058, .016], mid: [.046, .100, .020], light: [.104, .164, .032], lift: .98 },
    shrub: { ...LEAF_SHRUB, dark: [.026, .076, .012], mid: [.047, .108, .019], light: [.082, .148, .032], vary: [.36, .20, .06], lift: .92, tones: [[.56, .70, .94], [.90, .95, 1.0], [1.06, 1.03, .84]] },
  },
  lod: {   // 树、石头、灌木、蕨、藤、草、柳树、睡莲是通用精修的（tools/envart/ch2/hero2.py 换上）；动物还是本章自己的
    grass: { near: ['grass', 'grass_b'], far: ['grassF', 'grass_bF'], lod: 9, max: 44, r: .4, kind: 'grass' }, grassT: { near: ['grassT'], far: ['grassTF'], lod: 11, max: 52, r: .8, kind: 'grass' },
    willow: { near: ['willowA', 'willowB'], far: ['willowAF', 'willowBF'], lod: 30, max: 170, shadow: true, r: 5.5, kind: 'hshr' }, lily: { near: ['lilyA', 'lilyB'], max: 70, r: 1, kind: 'hlow' },
    birch: { near: ['birchA', 'birchB'], far: ['birchAF', 'birchBF'], lod: 26, max: 190, shadow: true, r: 5.5, kind: 'hleaf' }, ...Object.fromEntries((['flW', 'flY', 'flP', 'flB'] as const).map((k) => [k, { near: [k], far: [k + 'F'], lod: 9, max: 46, r: .5, kind: 'hlow' as const }])),
    isle: { near: ['isleA'], max: 900, r: 1.3, kind: 'hero' }, isleV: { near: ['grassTF'], max: .01, r: .1, kind: 'grass' }, // 白桦、小花、浮空岛也是通用精修的；岛上旧的垂草不画
    oak: { near: ['treeA', 'treeA_b', 'treeA_c'], far: ['treeAF', 'treeA_bF', 'treeA_cF'], lod: 40, max: 400, shadow: true, r: 6.5, kind: 'hleaf' }, oakF: { near: ['treeAF', 'treeA_bF', 'treeA_cF'], max: 400, r: 7, kind: 'hleaf' },
    pine: { near: ['firA', 'firA_b', 'firA'], far: ['firAF', 'firA_bF', 'firAF'], lod: 30, max: 400, shadow: true, r: 6, kind: 'hpine' }, pineF: { near: ['firAF', 'firA_bF'], max: 400, r: 7, kind: 'hpine' },
    ...Object.fromEntries((['rockB', 'rockC', 'rockD', 'rockG', 'rockE', 'rockF', 'pebA', 'pebB', 'pebC'] as const).map((k) => [k, { near: [k], far: [k + '_f'], lod: 13, max: 260, shadow: true, r: 1.5, kind: 'hero' as const }])),
    reef: { near: ['rockF', 'rockD'], far: ['rockF_f', 'rockD_f'], lod: 14, max: 160, shadow: true, r: 1.5, kind: 'hreef' },
    bushA: { near: ['shrA', 'shrA_b', 'shrC'], far: ['shrAF', 'shrA_bF', 'shrCF'], lod: 20, max: 95, shadow: true, r: 1.4, kind: 'hshr' }, bushB: { near: ['shrBf', 'shrB'], far: ['shrBfF', 'shrBF'], lod: 18, max: 95, shadow: true, r: 1.2, kind: 'hlow' },
    fern: { near: ['fernA', 'fernA_b'], far: ['fernAF', 'fernA_bF'], lod: 13, max: 48, r: 1, kind: 'hlow' }, vine: { near: ['vineA', 'vineB', 'vineA', 'vineC'], far: ['vineAF', 'vineBF', 'vineAF', 'vineCF'], lod: 24, max: 90, r: 2.2, kind: 'hlow' },
    cherry: { near: ['cherry'], max: 220, shadow: true, r: 6.5, kind: 'leaf' }, fpost: { near: ['fpost'], max: 60, shadow: false, r: .8, kind: 'wood' },
  },
  focus: [[-9.5, 4, 9], [0, -24, 9], [-12.5, 25, 7], [39, 57, 12], [40, 76, 8], [2.5, -53, 11], [12, 37, 8], [14, -4, 8]],
  look: { soil: [[.110, .070, .040], [.345, .236, .142], [.560, .425, .275]] },
  birds: { x: 4, y: 0, z: -14 }, hills: { x: 12, z: 8, dense: .8 },
};
export class Ch2World extends EnvWorld { constructor(private url: string, o: WorldOpts) { super(CFG, url, o); } async load() { const ok = await super.load(); if (ok) { addGrass(this); await addWillow(this); await addWild(this, { birch: [1.04, 1.02, .94] }); await addSakura(this, { kinds: ['E', 'A', 'F', 'D', 'B'], tint: [.80, .72, .75] }); await addGround(this); await addFoam(this); const bt = await new THREE.TextureLoader().loadAsync(this.url + 'beast.webp').catch(() => null); if (this.gone) { bt?.dispose(); return false; } if (bt) this.animals = new Ch2Animals(this, bt); await this.camp.load(this, this.url + 'camp.webp'); } return ok; }
  private animals: Ch2Animals | null = null; private camp = new Ch2Camp(); private gone = false; /** 领队在本章坐标里的位置，每帧由 chapter2_play 写进来 */ who: { x: number; z: number } | null = null;
  update(dt: number, sun: THREE.Vector3 | null, waterY: number) { super.update(dt, sun, waterY); this.animals?.update(dt, this.who); }
  dispose() { this.gone = true; this.camp.dispose(); this.animals?.dispose(); this.animals = null; super.dispose(); } } // 樱花、手绘地面、白沫：通用精修。樱花压一点：这一章太阳强，不压花团顶上会冲成一片白、带光晕。瀑布不接 addFall：ch2_side.ts 要照旧瀑布的算法拉开
