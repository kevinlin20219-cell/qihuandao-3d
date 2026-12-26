// 第二章「河谷」的环境配置。引擎在 env_world.ts（三章共用），地形和布点由 tools/envart/ch2/ 生成。
import { EnvWorld, type EnvCfg, type WorldOpts } from './env_world';

const CFG: EnvCfg = {
  id: 'ch2', cliff: true, far2: true, leaf: 'leaf2', models: true, map: { x0: -100, z0: -104, span: 224 }, level: -.35,
  water: { lane: { from: 18 }, stones: { z: -8, half: 3, n: 12, restFrom: 18 }, boil: { z: -45, at: [2, -55.4] }, rings: [[5.94, -46.38, .155], [5.455, -46.34, .116]], pools: [{ x: 39, y: -.12, z: 56, w: 11.6, d: 9.6 }], upstream: true, probes: [[0, .1, -19], [0, .1, 3], [10.5, .1, 35.5], [28, .1, 45], [2, .1, -47]] }, // 池 = 石龟池
  butterflies: [[-16, 16], [-18, 11], [-10, 22], [-15, 2], [-18, -8], [-10, -13], [14, 8], [18, -2], [12, -12], [33, 63], [46, 63], [47, 50], [38, 70], [-20, -30]],
  fish: [[-2.5, -.33, 1, 5], [2.5, -.33, 12, 5], [1, -.33, -15, 4], [0, -.33, 21, 4], [29, -.33, 43.5, 5], [36.5, -.10, 54.5, 3], [41, -.10, 57.8, 3]],
  ducks: { x: 1.3, z: -1.2, rx: 2.1, rz: 3.0 }, smoke: [-12.5, 0, 26.5],
  earth: '(1. - smoothstep(20., 23., lp.y) * smoothstep(52., 49., lp.y) * smoothstep(60., 52., lp.x)) * smoothstep(-43., -40., lp.y)',
  turf: '(smoothstep(31., 35., lp.x) * smoothstep(54., 48., lp.x) * smoothstep(20., 23., lp.y) * smoothstep(36., 33., lp.y))',
  lod: {   // tools/envart/ch2/veg2.py 做的树、藤、动物
    oak: { near: ['oak', 'oak_b', 'oak_c', 'oak_d'], far: ['oakF', 'oakF_b', 'oakF_c'], lod: 32, max: 400, shadow: true, r: 6.5, kind: 'leaf' }, oakF: { near: ['oakF', 'oakF_b', 'oakF_c'], max: 400, r: 7, kind: 'leaf' },
    pine: { near: ['pine', 'pine_b'], far: ['pineF', 'pineF_b'], lod: 25, max: 400, shadow: true, r: 6, kind: 'leaf' }, pineF: { near: ['pineF', 'pineF_b'], max: 400, r: 7, kind: 'leaf' },
    cherry: { near: ['cherry', 'cherry_b'], max: 220, shadow: true, r: 6.5, kind: 'leaf' }, fpost: { near: ['fpost'], max: 60, shadow: false, r: .8, kind: 'wood' }, vine: { near: ['vine', 'vine_b'], max: 90, r: 1.6, kind: 'leaf' },
  },
  focus: [[-9.5, 4, 9], [0, -24, 9], [-12.5, 25, 7], [39, 57, 12], [40, 76, 8], [2.5, -53, 11], [12, 37, 8], [14, -4, 8]],
  look: { soil: [[.110, .070, .040], [.345, .236, .142], [.560, .425, .275]] },
  birds: { x: 4, y: 0, z: -14 }, hills: { x: 12, z: 8, dense: .8 },
};
export class Ch2World extends EnvWorld { constructor(base: string, o: WorldOpts) { super(CFG, base, o); } }
