// 第五章「听见旋律的森林」的环境配置（春天上午）。引擎是 ch5_envbase.ts（env_world.ts 的本章一份），樱花在 ch5_sakura.ts，地形和布点由 tools/envart/ch5/ 生成。
import * as THREE from 'three';
import { addGround } from './hero_ground';
import { addFoam } from './hero_water';
import { EnvWorld, type EnvCfg, type WorldOpts } from './ch5_envbase';

type LD = NonNullable<EnvCfg['lod']>;
const LOD: LD = {
  // 通用精修的灌木、蕨、石头、树（12-28 换上，模型和布点见 tools/envart/ch5/hero5.py）；杜鹃、玉簪、竹子、樱花是这一章自己的
  bushA: { near: ['shrA', 'shrA_b', 'shrD', 'shrD_b'], far: ['shrAF', 'shrA_bF', 'shrDF', 'shrD_bF'], lod: 11, max: 95, r: 1.2, kind: 'hshr' },
  bushB: { near: ['shrBf', 'shrB'], far: ['shrBfF', 'shrBF'], lod: 11, max: 95, r: 1.2, kind: 'hlow' }, bushC: { near: ['shrC'], far: ['shrCF'], lod: 12, max: 60, r: 1, kind: 'hshr' },
  /* rockD 顶上是一条尖棱，小块像碎瓷片，这一章不用 */ ...Object.fromEntries([['B'], ['C'], ['E', 'C'], ['E'], ['F']].map((c, i) => ['rock' + i, { near: c.map((k) => 'rock' + k), far: c.map((k) => 'rock' + k + '_f'), lod: 9, max: 260, shadow: true, r: 1.5, kind: 'hero' as const }])), peb: { near: ['pebA', 'pebB', 'pebC'], far: ['pebA_f', 'pebB_f', 'pebC_f'], lod: 6, max: 120, r: 1.7, kind: 'hero' }, grL: { near: ['grL'], max: 30, r: 1, kind: 'grass' },
  grass: { near: ['gr5', 'gr5_b'], far: ['grass', 'grass_b'], lod: 6, max: 26, r: .4, kind: 'grass' }, grassT: { near: ['grT5'], far: ['grassT'], lod: 11, max: 50, r: .8, kind: 'grass' }, fern: { near: ['host5', 'host5_b'], far: ['host5f'], lod: 7, max: 34, r: .8, kind: 'leaf' },
  fernA: { near: ['fernA', 'fernA_b'], far: ['fernAF', 'fernA_bF'], lod: 12, max: 42, r: 1, kind: 'hlow' },
  oak: { near: ['treeA_b', 'treeA_c', 'treeA', 'treeD', 'treeD_b'], far: ['treeA_bF', 'treeA_cF', 'treeAF', 'treeDF', 'treeD_bF'], lod: 19, max: 400, shadow: true, r: 6.5, kind: 'hleaf' },
  pine: { near: ['firA', 'firA_b', 'pinA'], far: ['firAF', 'firA_bF', 'pinAF'], lod: 19, max: 400, shadow: true, r: 6, kind: 'hpine' }, pineF: { near: ['firAF', 'firA_bF', 'pinAF'], max: 400, r: 7, kind: 'hpine' },
  bamboo: { near: ['bam0', 'bam1', 'bam2'], far: ['bamF0', 'bamF1'], lod: 21, max: 200, shadow: true, r: 4.8, kind: 'leaf' }, bamboo_b: { near: ['bam3', 'bam4', 'bam1'], far: ['bamF1', 'bamF0'], lod: 21, max: 200, shadow: true, r: 4.2, kind: 'leaf' }, bambF: { near: ['bamF0', 'bamF1'], max: 260, r: 4.6, kind: 'leaf' },
  azal: { near: ['azal'], max: 110, r: 1.2, kind: 'leaf' }, azal_b: { near: ['azal_b'], max: 110, r: 1.2, kind: 'leaf' },
  bigT: { near: ['bigT'], far: ['bigTF'], lod: 46, max: 400, shadow: true, r: 13, kind: 'bark' }, bigC: { near: ['bigC'], far: ['bigCF'], lod: 46, max: 400, shadow: true, r: 14, kind: 'sak' },
};
for (const k of ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']) { LOD['sk' + k] = { near: ['sk' + k], mid: ['sk' + k + 'M'], midAt: 6.8, far: ['sk' + k + 'F'], lod: 36, max: 260, shadow: true, r: 4.8, kind: 'sak' }; LOD['skt' + k] = { near: ['skt' + k], mid: ['skt' + k + 'M'], midAt: 6.8, far: ['skt' + k + 'F'], lod: 36, max: 160, shadow: true, r: 4.8, kind: 'bark' }; }

const CFG: EnvCfg = {
  id: 'ch5', map: { x0: -112, z0: -128, span: 224 }, level: -.28, models: true, leaf: 'leaf5', far2: true, hills: { x: 0, z: -20, dense: 99 },
  water: { probes: [[0, .1, -29], [-1, .1, -40], [9, .1, -52]] },
  butterflies: [[-3, 45], [4, 47], [-2, 3], [3, -3], [-12, 3], [-15, -4], [12, 4], [16, -3], [-4, -12], [5, -15], [-6, -66], [6, -67], [10, -72], [-10, -74]],
  fish: [[-2, -.62, -30, 5], [4, -.62, -42, 5], [-14, -.62, -38, 4], [2, -.62, -54, 5], [16, -.62, -48, 4]],
  turf: '1.',   // 陡坡也长草，不露一大片糊的岩面
  birds: { x: 6, y: 4, z: -50 },
  focus: [[0, 44, 9], [0, 0, 9], [-18, 1, 7], [17, 1, 7], [-1, -14, 7], [10, -34, 7], [-8, -46, 7], [0, -72, 13]],
  lod: LOD,
  // 春天上午：太阳偏暖，影子里带一点花映出来的粉紫
  look: {
    sun: [1.22, 1.02, .77], ambSky: [.505, .520, .700], ambGround: [.335, .270, .285],
    grass: [[.080, .123, .042], [.222, .308, .088], [.44, .515, .175]], soil: [[.110, .078, .055], [.330, .245, .170], [.62, .49, .36]], gravel: [[.25, .225, .19], [.44, .405, .345], [.66, .62, .545]], rock: [[.105, .100, .098], [.35, .335, .315], [.63, .605, .56]],
    waterShallow: [.115, .215, .185], waterDeep: [.030, .082, .092], reflect: [[.90, .82, .82], [.42, .60, .80]],
    sky: [[.86, .84, .88], [.42, .66, .92], [.11, .36, .74]], cloud: [[.52, .60, .86], [1.07, 1.035, 1.0]], cloudAmount: .95,
    haze: [.84, .82, .87],
  },
};
export class Ch5World extends EnvWorld { constructor(base: string, o: WorldOpts) { super(CFG, base, o); }
  /** 手绘地面、水面白沫：通用精修（参数照 tools/envart/hero/README.md） */
  async load() { const ok = await super.load(); if (ok) { await addFoam(this, { shore: .6 }); await addGround(this); this.calm(); } return ok; }
  /** 接上以后再调两处（共用文件不改）：花湖静一点，倒影不打散；沙圈里不铺碎石子，一圈圈的砂纹看得清 */
  private calm() {
    const after = (m: THREE.Material | null, key: string, L: [string, string][]) => { if (!m) return; const f = m.onBeforeCompile, k = m.customProgramCacheKey.call(m); m.customProgramCacheKey = () => k + key; m.needsUpdate = true;
      m.onBeforeCompile = (s, r) => { f.call(m, s, r); for (const [a, b] of L) { if (s.fragmentShader.split(a).length !== 2) console.warn('第五章接不上：' + a); s.fragmentShader = s.fragmentShader.replace(a, b); } }; };
    after(this.waterMat, 'calm5', [['sl *= mix(.34, 1.30, cm);', 'sl *= mix(.30, .95, cm);'], ['* mix(.35, 1.0, cm); }', '* mix(.05, .22, cm); }']]);
    const M = new Set<THREE.Material>(); this.group.traverse((o) => { if (/terrain$/.test(o.name)) M.add((o as THREE.Mesh).material as THREE.Material); });
    for (const m of M) after(m, 'sand5', [['wS = max(wS, hW * wP * .62 * hN);', 'float zn5 = smoothstep(.45, .80, sp.b) * smoothstep(4.1, 3.7, length(lp - vec2(0., -1.))); hG = mix(hG, vec4(.25, .25, .25, .42), zn5 * .88); wS = max(wS, hW * wP * .62 * hN);'], ['if (hS > .02) hn +=', 'if (hS * (1. - zn5) > .02) hn += (1. - zn5) *']]);
  }
}
