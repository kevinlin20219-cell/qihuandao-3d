// 第四章「种子温室的秘密」的环境配置（白天）。引擎在 env_world.ts（各章共用），地形、布点、房子和道具由 tools/envart/ch4/ 生成。
// 只在这一章成立的两处小改：草木图集换成自己的一份（多了龟背竹、芭蕉、砖墙……）；「被水泡湿」只算花圃和种子库里面，外面的草地不会跟着变暗。
import * as THREE from 'three';
import { PLANTERS } from './ch4_layout';
import { EnvWorld, type EnvCfg, type WorldOpts } from './env_world';

type K = 'leaf' | 'wood';
const one = (names: string, max: number, r: number, kind: K, shadow = true) => names.split(' ').map((n) => [n, { near: [n], max, r, shadow, kind }] as [string, { near: string[]; max: number; r: number; shadow: boolean; kind: K }]);
const CFG: EnvCfg = {
  id: 'ch4', map: { x0: -112, z0: -107, span: 224 }, level: .28, models: true, water: {}, hills: { x: 0, z: 5, dense: 99 },
  butterflies: [[-7, 41], [7, 42], [-6, 44], [3, 5], [-4, 2], [8, 12], [-3, 16], [10, -4], [-20, 4], [-22, 12], [27, 2], [28, 6]],
  lod: Object.fromEntries([
    ...one('dome4 hall4 walls4 bridge4 deck4', 900, 46, 'wood'), ...one('floor4', 900, 46, 'wood', false), ...one('dvine', 900, 46, 'leaf', false), ...one('straw4', 60, 1.2, 'wood', false), ...one('citrus potA potB potC', 90, 1.6, 'wood'), ...one('barrow4 can4 spout4 bench4 sacks4', 70, 1.6, 'wood'),
    ...one('palm palm_b', 170, 5.5, 'leaf'), ...one('banan banan_b', 120, 3.4, 'leaf'), ...one('tfern tfern_b', 100, 2.4, 'leaf'),  ...one('hibR hibO hibP', 70, 1.2, 'leaf', false),
    ...one('hang hang_b hang_c', 110, 3.8, 'leaf'), ...one('garl', 70, 2.4, 'leaf', false), ...one('ivyw ivyw_b', 100, 2.8, 'leaf', false), ...one('vcol', 100, 4.8, 'leaf', false), ...one('basket', 90, 2.8, 'leaf', false), ...one('crot crot_b', 80, 1.1, 'leaf'), ...one('boug boug_b', 110, 2.8, 'leaf', false), ...one('pitch', 60, 1.4, 'leaf', false), ...one('cactA cactB', 80, 1.4, 'wood'), ...one('lant4', 90, 1.6, 'wood', false), ...one('debris', 70, 1.8, 'wood'), ...one('litter litter_b', 34, 1.1, 'wood', false),
    ['lily', { near: ['lily', 'lily_b'], max: 70, r: 1.4, kind: 'wood' }],
    // 外面的树隔着玻璃看：早一点换成粗模型
    ['oak', { near: ['oak', 'oak_b'], far: ['oakF'], lod: 38, max: 400, shadow: true, r: 6.5, kind: 'leaf' }],
    ...['monst', 'monst_b'].map((n) => [n, { near: [n], far: ['monF'], lod: 20, max: 80, r: 1.6, shadow: true, kind: 'leaf' as const }] as const),
  ]) as EnvCfg['lod'],
  // 上午十点：金色的光从破洞斜着照进来，影子里带一点天空的蓝和叶子反出来的绿
  look: {
    sun: [1.10, .88, .52], ambSky: [.222, .284, .336], ambGround: [.124, .140, .070],
    grass: [[.052, .112, .020], [.155, .270, .048], [.36, .47, .105]], soil: [[.072, .046, .026], [.225, .150, .082], [.44, .31, .18]], gravel: [[.20, .165, .11], [.52, .44, .31], [.86, .77, .59]], rock: [[.094, .092, .080], [.33, .315, .26], [.64, .60, .48]],
    waterShallow: [.075, .188, .160], waterDeep: [.024, .102, .098], reflect: [[.74, .84, .74], [.26, .50, .62]],
    sky: [[.80, .84, .70], [.34, .60, .78], [.10, .31, .62]], cloud: [[.50, .60, .70], [.96, .90, .76]], cloudAmount: .82,
    hills: [[.50, .60, .64], [.32, .44, .34], [.17, .29, .11]], haze: [.80, .86, .76],
  },
};
/** 各区自己的色调：西边蕨庭偏冷偏暗，种子库偏暖 */
const ZONE = `\nvec3 zone4(vec2 p) { float in4 = 1. - smoothstep(29., 30.2, length(p - vec2(-5.2, 3.))); float w = in4 * smoothstep(-17.2, -20., p.x), s = step(13.9, p.x) * step(p.x, 24.3) * step(-4.3, p.y) * step(p.y, 8.3); float ea = in4 * smoothstep(14.1, 16.5, p.x) * (1. - s); return mix(vec3(1.), vec3(.56, .82, .96), w) * mix(vec3(1.), vec3(1.26, 1.0, .64), s) * mix(vec3(1.), vec3(1.20, 1.02, .58), ea); }`;
/** 上了漆的铁（模型 A 通道 0.2）：漆皮斑驳处露出锈，朝上、靠下的地方长青苔 */
const RUST = `diffuseColor.rgb *= zone4(vWP.xz);
  if (vC.a > .1 && vC.a < .3) { float r1 = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y) * .17).g, r2 = texture2D(tD1, vec2(vWP.x - vWP.z * .7, vWP.y * 1.3) * .83).g; float ru = smoothstep(.54, .66, r1 * .55 + r2 * .45); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.27, .105, .038), vec3(.13, .055, .028), r2), ru * .72); float mo = smoothstep(.50, .64, r1 * .4 + r2 * .6 + .10 * smoothstep(1.6, 0., vWP.y)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.11, .165, .035), mo * (1. - ru) * .42); }`;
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
    for (const m of [this.leafMat, this.woodMat]) { patch(m, '#include <common>', '#include <common>\nuniform sampler2D tD1;' + ZONE); patch(m, '#include <map_fragment>', '{ float nd = length(vViewPosition); if (nd < 1.7 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) >= smoothstep(.75, 1.7, nd)) discard; }\n  #include <map_fragment>\n' + RUST); }
    patch((this.group.getObjectByName('ch4w_terrain') as THREE.Mesh | undefined)?.material as THREE.Material, 'float wy = vP.y', `float wy = (1. - ${WET('vP.xz')}) * 9. + vP.y`); patch(this.rockMat, 'float wy = vWP.y', `float wy = (1. - ${WET('vWP.xz')}) * 9. + vWP.y`);
    // 花圃的水：近看清、远看映出穹顶的铁肋和天光；贴着墙脚、花坛有一圈白水线
    { const m = this.waterMat!, f0 = m.onBeforeCompile, key = m.customProgramCacheKey.call(m); m.customProgramCacheKey = () => key + '_pond4'; m.onBeforeCompile = (s, r) => { f0.call(m, s, r); const rep = (a: string, b: string) => { if (!s.fragmentShader.includes(a)) console.warn('第四章：水面改动没对上', a); s.fragmentShader = s.fragmentShader.replace(a, b); };
      rep('void main() {', `float bx4(vec2 p, vec4 b) { vec2 d = max(vec2(b.x, b.z) - p, p - vec2(b.y, b.w)); return length(max(d, 0.)) + min(max(d.x, d.y), 0.); }\nvoid main() {`);
      rep('gS = 1.;', `float bd = lp.x < 14. ? -bx4(lp, vec4(-10.96, 13.96, -8.96, 23.96)) : -bx4(lp, vec4(14.0, 23.96, -3.96, 7.96)); ${PLANTERS.map((q) => `bd = min(bd, bx4(lp, vec4(${q.map((v) => v.toFixed(2)).join(', ')})));`).join(' ')} float sf = smoothstep(.30, .06, bd + (h - .5) * .34 + .05 * sin(uT * 1.3 + lp.x * 2. + lp.y * 1.7)); fo = max(fo, sf * smoothstep(.30, .58, a2.b + .12) * .85); gF = fo; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .72, .70), sf * .5 * (1. - step(.99, fo)));
  float wd = 0., rp = 0.; for (int i = 9; i < 17; i++) { float r = distance(lp, uP[i].xy); if (r > 1.5) continue; wd = max(wd, smoothstep(.62, .18, r)); float ph = fract(uT * .75 + float(i) * .37), q = r - .22 - ph * 1.05; rp = max(rp, (smoothstep(.07, .0, abs(q)) + .6 * smoothstep(.05, .0, abs(q + .20))) * (1. - ph) * step(.16, r)); rp = max(rp, smoothstep(.05, .0, abs(r - .25 - .015 * sin(uT * 5.))) * .8); } fo = max(fo, rp * .75); gF = fo; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .74, .72), rp * .6);
  float dp4 = .5 + .5 * sin(lp.x * .31 + sin(lp.y * .23) * 1.7) * sin(lp.y * .27 + 1.); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.022, .138, .136), (.24 + .34 * dp4) * (1. - fo)); float sv = step(14., lp.x); diffuseColor.a = max(diffuseColor.a * mix(.44, .98, dp4) * mix(1., .35, sv), max(fo * mix(.80, .30, sv), wd * mix(.60, .25, sv))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(.4, .5, .1))) * vec3(1.05, 1.0, .84), sv * .75); gS = 1.;`);
      rep('float sd = max(dot(R, uSun), 0.); vec3 glint', `{ vec2 hp = lp - vec2(-5.2, 3.) + R.xz / max(R.y, .08) * 12.; float hr = length(hp), an = atan(hp.y, hp.x) * 3.8197; float rib = smoothstep(.10, .03, abs(fract(an) - .5) * hr * .26) + smoothstep(.16, .05, abs(fract(hr / 5.2) - .5) * 5.2) * .8; sky = mix(sky, vec3(.10, .19, .15), clamp(rib, 0., 1.) * .72 * step(hr, 29.)); sky = mix(sky, mix(vec3(.05, .13, .05), vec3(.22, .34, .22), smoothstep(60., 29., hr)), smoothstep(28.5, 30., hr) * .8); } // 倒影里的穹顶
    float sd = max(dot(R, uSun), 0.); vec3 glint`);
      rep('float k = fr * (1. - gF);', 'float k = min(1., fr * 1.75 + .05) * (1. - gF);'); }; }
    return ok;
  }
  /** 能整体淡出的一份材质（花台）：uF = 1 全显示，0 全没有，中间是平滑的半透明 */
  fader(kind: 'leaf' | 'wood', uF: { value: number }) {
    const m = (kind === 'leaf' ? this.leafMat : this.woodMat) as THREE.MeshLambertMaterial, n = m.clone(); n.shadowSide = m.shadowSide; n.customProgramCacheKey = () => m.customProgramCacheKey.call(m) + '_fade4';
    n.transparent = true; n.onBeforeCompile = (s, r) => { m.onBeforeCompile.call(m, s, r); s.uniforms.uF4 = uF; s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float uF4;\nvoid main() {').replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n  diffuseColor.a = uF4;'); }; return n;
  }
  /** 只要形状：玻璃用自己的材质画 */
  shape(name: string) { const o = this.prop(name, 'wood'); return o ? o.geometry : null; }
  dispose() { super.dispose(); this.leaf4?.dispose(); }
}
