// 第四章「种子温室的秘密」的环境配置（白天）。引擎在 env_world.ts（各章共用），地形、布点、房子和道具由 tools/envart/ch4/ 生成。
// 只在这一章成立的两处小改：草木图集换成自己的一份（多了龟背竹、芭蕉、砖墙……）；「被水泡湿」只算花圃和种子库里面，外面的草地不会跟着变暗。
import * as THREE from 'three';
import { EnvWorld, type EnvCfg, type WorldOpts } from './env_world';

type K = 'leaf' | 'wood';
const one = (names: string, max: number, r: number, kind: K, shadow = true) => names.split(' ').map((n) => [n, { near: [n], max, r, shadow, kind }] as [string, { near: string[]; max: number; r: number; shadow: boolean; kind: K }]);
const CFG: EnvCfg = {
  id: 'ch4', map: { x0: -112, z0: -107, span: 224 }, level: .28, models: true, water: {}, hills: { x: 0, z: 5, dense: 99 },
  butterflies: [[-7, 41], [7, 42], [-6, 44], [3, 5], [-4, 2], [8, 12], [-3, 16], [10, -4], [-20, 4], [-22, 12], [27, 2], [28, 6]],
  lod: Object.fromEntries([
    ...one('dome4 hall4 walls4 bridge4 deck4', 900, 46, 'wood'), ...one('floor4', 900, 46, 'wood', false), ...one('dvine wvine', 900, 46, 'leaf', false), ...one('straw4', 60, 1.2, 'wood', false), ...one('citrus potA potB potC', 90, 1.6, 'wood'), ...one('barrow4 can4 spout4 bench4 sacks4', 70, 1.6, 'wood'),
    ...one('palm palm_b', 170, 5.5, 'leaf'), ...one('banan banan_b', 120, 3.4, 'leaf'), ...one('tfern tfern_b', 100, 2.4, 'leaf'),  ...one('hibR hibO hibP', 70, 1.2, 'leaf', false),
    ...one('hang hang_b hang_c', 110, 3.8, 'leaf', false), ...one('garl', 70, 2.4, 'leaf', false), ...one('ivyw ivyw_b', 100, 2.8, 'leaf', false), ...one('vcol', 100, 4.8, 'leaf', false), ...one('basket', 90, 2.8, 'leaf', false), ...one('crot crot_b', 80, 1.1, 'leaf'), ...one('boug boug_b', 110, 2.8, 'leaf', false), ...one('pitch', 60, 1.4, 'leaf', false), ...one('cactA cactB', 80, 1.4, 'wood'), ...one('lant4', 90, 1.6, 'wood', false), ...one('sign4', 90, 1.6, 'wood'), ...one('debris', 70, 1.8, 'wood'), ...one('litter litter_b', 34, 1.1, 'wood', false),
    ['lily', { near: ['lily', 'lily_b'], max: 70, r: 1.4, kind: 'wood' }],
    // 外面的树隔着玻璃看：早一点换成粗模型
    ['oak', { near: ['oak', 'oak_b'], far: ['oakF'], lod: 38, max: 400, shadow: true, r: 6.5, kind: 'leaf' }],
    ...['monst', 'monst_b'].map((n) => [n, { near: [n], far: ['monF'], lod: 20, max: 80, r: 1.6, shadow: true, kind: 'leaf' as const }] as const),
  ]) as EnvCfg['lod'],
  // 上午十点：金色的光从破洞斜着照进来，影子里带一点天空的蓝和叶子反出来的绿
  look: {
    sun: [1.26, .98, .56], ambSky: [.206, .272, .334], ambGround: [.120, .136, .072],
    grass: [[.052, .112, .020], [.155, .270, .048], [.36, .47, .105]], soil: [[.072, .046, .026], [.225, .150, .082], [.44, .31, .18]], gravel: [[.20, .165, .11], [.52, .44, .31], [.86, .77, .59]], rock: [[.094, .092, .080], [.33, .315, .26], [.64, .60, .48]],
    waterShallow: [.075, .188, .160], waterDeep: [.024, .102, .098], reflect: [[.74, .84, .74], [.26, .50, .62]],
    sky: [[.74, .88, .90], [.33, .64, .88], [.09, .33, .68]], cloud: [[.60, .72, .86], [1.06, 1.03, .97]], cloudAmount: .82,
    haze: [.70, .86, .92],
  },
};
/** 各区自己的色调：西边蕨庭偏冷偏暗，种子库偏暖 */
const ZONE = `\nvec3 zone4(vec2 p) { float in4 = 1. - smoothstep(29., 30.2, length(p - vec2(-5.2, 3.))); float w = in4 * smoothstep(-17.2, -20., p.x), s = step(13.9, p.x) * step(p.x, 24.3) * step(-4.3, p.y) * step(p.y, 8.3); float ea = in4 * smoothstep(14.1, 16.5, p.x) * (1. - s); return mix(vec3(1.), vec3(.50, .76, .84), w) * mix(vec3(1.), vec3(1.12, 1.02, .78), s) * mix(vec3(1.), vec3(1.20, 1.02, .58), ea); }`;
/** 上了漆的铁（模型 A 通道 0.2）：漆皮斑驳处露出锈，朝上、靠下的地方长青苔 */
const RUST = `diffuseColor.rgb *= zone4(vWP.xz);
  if (vC.a > .1 && vC.a < .3) { float r1 = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y) * .17).g, r2 = texture2D(tD1, vec2(vWP.x - vWP.z * .7, vWP.y * 1.3) * .83).g; float ru = smoothstep(.54, .66, r1 * .55 + r2 * .45); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.27, .105, .038), vec3(.13, .055, .028), r2), ru * .72); float mo = smoothstep(.45, .61, r1 * .4 + r2 * .6 + .10 * smoothstep(1.6, 0., vWP.y)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.11, .165, .035), mo * (1. - ru) * .60); }
  if (vC.a > .3 && vC.a < .42) { float r3 = texture2D(tD1, vec2(vWP.x + vWP.y * .7, vWP.z - vWP.y * .5) * .46).g, r4 = texture2D(tD1, vec2(vWP.x - vWP.y * .4, vWP.z + vWP.y * .8) * 1.9).r; diffuseColor.rgb *= mix(vec3(.74, .70, .68), vec3(1.16, 1.12, 1.06), smoothstep(.30, .70, r3 * .6 + r4 * .4)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.44, .36, .25), smoothstep(.60, .74, r4 * .55 + r3 * .45) * .55); }
  { vec2 u4 = vMapUv; if (vC.a < .1 && u4.x > .875 && u4.y > .625 && u4.y < .75) { vec3 w4 = abs(vWP * vec3(1., 1., 1.)); vec2 q4 = vec2(vWP.x + vWP.y * .6, vWP.z - vWP.y * .8); float s1 = texture2D(tD1, q4 * .83).r, s2 = texture2D(tD1, q4.yx * 2.7 + .3).r, s3 = texture2D(tD1, q4 * .21).g; diffuseColor.rgb *= mix(vec3(.78, .79, .82), vec3(1.14, 1.11, 1.05), smoothstep(.25, .75, s1 * .55 + s2 * .45)) * mix(.88, 1.10, s3); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.20, .27, .09), smoothstep(.60, .78, s3 * .6 + s2 * .4) * .45); } } /* 石头面：细的凿点、深浅块、青苔，近看不糊 */`;
/** 最远那圈雪山：叠一层天色，不再是一块突兀的紫蓝 */
const FAR = (s: string) => s.replace('vec3 c = k < .5 ? far', 'far = mix(far, vec3(.62, .80, .92), .42); mid = mix(mid, vec3(.52, .74, .84), .35); near = mix(near, vec3(.42, .62, .64), .50); vec3 c = k < .5 ? far');
/** 会积水的范围：花圃、种子库 */
const WET = (p: string) => `(max(step(-11.15, ${p}.x) * step(${p}.x, 14.1) * step(-9.15, ${p}.y) * step(${p}.y, 24.1), step(14., ${p}.x) * step(${p}.x, 24.1) * step(-4.1, ${p}.y) * step(${p}.y, 8.1)))`;
export class Ch4World extends EnvWorld {
  private leaf4: THREE.Texture | null = null; private b4: string;
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); this.b4 = base; }
  async load() {
    const [ok, t] = await Promise.all([super.load(), new THREE.TextureLoader().loadAsync(this.b4 + 'leaf4.webp')]); if (!ok) { t.dispose(); return ok; }
    const old = (this.leafMat as THREE.MeshLambertMaterial).map!; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; this.leaf4 = t;
    this.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const k = m as THREE.MeshLambertMaterial & THREE.ShaderMaterial; if (k.map === old) k.map = t; for (const u of Object.values(k.uniforms ?? {})) if (u.value === old) u.value = t; } });
    for (const m of [this.leafMat, this.woodMat]) (m as THREE.MeshLambertMaterial).map = t; old.dispose();
    const patch = (m: THREE.Material | null | undefined, from: string, to: string) => { if (!m) return; const f0 = m.onBeforeCompile, key = m.customProgramCacheKey.call(m); m.customProgramCacheKey = () => key + '_wet4'; m.onBeforeCompile = (s, r) => { f0.call(m, s, r); if (!s.fragmentShader.includes(from)) console.warn('第四章：湿地改动没对上', from); s.fragmentShader = s.fragmentShader.replace(from, to); }; };
    // 镜头贴到叶子、栏杆跟前时，近的那一点化成网点让开，不会一片大叶子糊满画面
    for (const m of [this.leafMat, this.woodMat]) { patch(m, '#include <common>', '#include <common>\nuniform sampler2D tD1;' + ZONE); patch(m, '#include <map_fragment>', '{ float nd = length(vViewPosition); if (nd < 1.85 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) >= smoothstep(.85, 1.85, nd)) discard; }\n  #include <map_fragment>\n' + RUST); }
    patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, 'float wy = vP.y', `float wy = (1. - ${WET('vP.xz')}) * 9. + vP.y`); /* 公用着色器的一个小错：那里的噪声低到 .03 以下时 smoothstep 两头颠倒，整块地变湿，留下一块硬边黑斑 */ patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, 'smoothstep(.24 + (mac2 - .5) * .30, .10, wy)', 'smoothstep(max(.15, .24 + (mac2 - .5) * .30), .10, wy)'); patch(this.rockMat, 'float wy = vWP.y', `float wy = (1. - ${WET('vWP.xz')}) * 9. + vWP.y`);
    { const h = this.group.getObjectByName('ch4w_hills') as THREE.Mesh | undefined, m = h?.material as THREE.ShaderMaterial | undefined; if (m) { m.fragmentShader = FAR(m.fragmentShader); m.needsUpdate = true; } const t = this.group.getObjectByName('ch4w_hillwood') as THREE.Mesh | undefined, tm = t?.material as THREE.MeshBasicMaterial | undefined; if (tm) { tm.fog = true; tm.needsUpdate = true; } /* 远坡上的树也进雾 */ }
    return ok;
  }
  /** 能整体淡出的一份材质（花台）：uF = 1 全显示，0 全没有，中间是平滑的半透明 */
  fader(kind: 'leaf' | 'wood', uF: { value: number }) {
    const m = (kind === 'leaf' ? this.leafMat : this.woodMat) as THREE.MeshLambertMaterial, n = m.clone(); n.shadowSide = m.shadowSide; n.customProgramCacheKey = () => m.customProgramCacheKey.call(m) + '_fade4';
    n.transparent = true; n.onBeforeCompile = (s, r) => { m.onBeforeCompile.call(m, s, r); s.uniforms.uF4 = uF; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uF4;\nvoid main() {').replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n  diffuseColor.a = uF4;'); }; return n;
  }
  /** 只画某个高度以下的一份材质（肚子里会往上抽走的水管、舱门、气锤的杆子）：穿过顶板就看不见 */
  cut(kind: 'leaf' | 'wood', y: number) {
    const m = (kind === 'leaf' ? this.leafMat : this.woodMat) as THREE.MeshLambertMaterial, n = m.clone(); n.shadowSide = m.shadowSide; n.customProgramCacheKey = () => m.customProgramCacheKey.call(m) + '_cut4' + y;
    n.onBeforeCompile = (s, r) => { m.onBeforeCompile.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <clipping_planes_fragment>', `if (vWP.y > ${y.toFixed(2)}) discard;\n  #include <clipping_planes_fragment>`); }; return n;
  }
  /** 只要形状：玻璃用自己的材质画 */
  shape(name: string) { const o = this.prop(name, 'wood'); return o ? o.geometry : null; }
  dispose() { super.dispose(); this.leaf4?.dispose(); }
}
