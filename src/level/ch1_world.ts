// 第一章「森林峡谷」的新环境（任务 A，12-25）。引擎在 env_world.ts（三章共用），地形和布点由 tools/envart/ch1/ 生成。
// 只管外观：玩法、坐标、存档一律不动；可走区的地面高度就是从碰撞里量出来的。默认就用它；?ch1env=old 只留给调试对比。
// 新版不再下载旧美术（106 MB）：只下载玩法道具（props.json，11 MB）、碰撞（col.wasm，和旧版同一份三角网）和这一套新环境。
import * as THREE from 'three';
import { EnvWorld, type EnvCfg, type WorldOpts } from './ch1_envbase';
import type { Level } from './chapter1';
import { buildBench, Mark } from './ch1_bench';
import type { Physics } from '../physics';
import { manifestProgress } from '../scene_manifest';
import { Ch1Animals } from './ch1_animals';

const LV = -11; // 峡谷里的河面
const CFG: EnvCfg = {
  id: 'ch1', map: { x0: -112, z0: -142, span: 224 }, level: LV, models: true, water: { boil: { z: -55, at: [-21 * .75, -65.2] } }, // 白沫在瀑布脚下
  lod: {
    elder: { near: ['elder', 'elder_b'], far: ['elderF'], lod: 52, max: 400, shadow: true, r: 9, kind: 'leaf' },
    young: { near: ['young'], max: 150, shadow: true, r: 5.5, kind: 'leaf' }, broad: { near: ['broad'], max: 260, shadow: true, r: 6.5, kind: 'leaf' },
    // 外围林子不投影：斜阳要能照进来；影子只由近处的古树和小树投（也省绘制）
    oak: { near: ['oak', 'oak_b'], far: ['oakF'], lod: 58, max: 400, r: 6.5, kind: 'leaf' }, birch: { near: ['birch', 'birch_b'], max: 150, r: 5.5, kind: 'leaf' }, pine: { near: ['pine'], far: ['pineF'], lod: 62, max: 400, r: 6, kind: 'leaf' },
    ivy: { near: ['ivy'], max: 60, r: 1.8, kind: 'leaf' }, ivyW: { near: ['ivyW'], max: 90, r: 1.3, kind: 'leaf' }, ivyE: { near: ['ivyE'], max: 90, r: 1.4, kind: 'leaf' },
    arch: { near: ['arch'], max: 120, shadow: true, r: 6.5, kind: 'leaf' }, bramble: { near: ['bramble'], max: 90, shadow: true, r: 3, kind: 'leaf' },
    paver0: { near: ['paver0'], max: 60, r: .6, kind: 'rock' }, paver1: { near: ['paver1'], max: 60, r: .6, kind: 'rock' }, paver2: { near: ['paver2'], max: 60, r: .6, kind: 'rock' },
    tstone: { near: ['tstone'], max: 45, r: .6, kind: 'rock' },
    grass: { near: ['grass'], max: 44, r: .4, kind: 'grass' }, reed: { near: ['reed_b'], max: 75, r: 1.6, kind: 'leaf' }, // 变体合并，少几次绘制
    fern: { near: ['fern'], max: 42, r: .9, kind: 'leaf' }, bushA: { near: ['bushA'], max: 84, shadow: true, r: 1.2, kind: 'leaf' },
    grassT: { near: ['grassT'], max: 40, r: .8, kind: 'grass' }, // 高草画到 40 米（共用设置是 52），远处看不出来，省面
    // 12-25 新增：金枫、树蕨、红果灌木、绣球、玉簪、羽扇豆、毛地黄、一枝黄花、芒草、橙罂粟、波斯菊、三叶草、伞菌、层菌、藤花
    fall: { near: ['fall'], max: 26, r: .5, kind: 'leaf' }, maple: { near: ['maple', 'maple_b'], far: ['mapleF'], lod: 58, max: 400, r: 6.5, kind: 'leaf' }, mapleF: { near: ['mapleF'], max: 400, r: 7, kind: 'leaf' }, tfern: { near: ['tfern'], max: 80, shadow: true, r: 2.6, kind: 'leaf' },
    berry: { near: ['berry'], max: 72, r: 1.2, kind: 'leaf' }, hydr: { near: ['hydr'], max: 66, r: 1.2, kind: 'leaf' }, hosta: { near: ['hosta'], max: 36, r: .7, kind: 'leaf' },
    lupin: { near: ['lupin'], max: 48, r: .8, kind: 'leaf' }, foxg: { near: ['foxg'], max: 48, r: .9, kind: 'leaf' }, goldr: { near: ['goldr'], max: 48, r: .8, kind: 'leaf' }, pamp: { near: ['pamp'], max: 58, r: 1.6, kind: 'leaf' },
    flO: { near: ['flO'], max: 40, r: .5, kind: 'leaf' }, flC: { near: ['flC'], max: 40, r: .5, kind: 'leaf' }, clov: { near: ['clov'], max: 24, r: .5, kind: 'leaf' },
    caps: { near: ['caps'], max: 24, r: .4, kind: 'leaf' }, fung: { near: ['fung'], max: 34, r: .6, kind: 'leaf' }, vfl: { near: ['vfl'], max: 60, r: 1.8, kind: 'leaf' },
  },
  butterflies: [[-9, 3], [-11, 7], [-8, -1], [9, 4], [11.5, 1], [12, 8], [8, 9], [-12, 1], [3.2, 21], [-3, 19.5], [6, -5], [-6, -10], [13, -4], [-14, -6], [-4, -43], [5, -41], [-5, -79], [5, -83], [-3, -89], [4, -77], [7, -86]], fish: [],
  birds: { x: 4, y: 4, z: -30 }, hills: { x: 0, z: -30, dense: 99 },
  // 下午四点：斜阳是金的，影子里留一点天空的冷色，天边和远山蒙一层金雾
  look: {
    sun: [1, .73, .34], ambSky: [.262, .365, .432], ambGround: [.195, .185, .115],
    grass: [[.080, .118, .022], [.212, .276, .046], [.42, .455, .10]], soil: [[.148, .080, .035], [.43, .26, .118], [.70, .475, .245]], gravel: [[.325, .218, .122], [.43, .305, .178], [.575, .455, .29]], rock: [[.094, .086, .074], [.35, .31, .245], [.68, .58, .43]],
    sky: [[1.0, .70, .34], [.58, .55, .48], [.12, .27, .50]], cloud: [[.66, .49, .36], [1.0, .80, .48]], cloudAmount: 1,
    hills: [[.60, .51, .40], [.42, .42, .24], [.22, .27, .09]], haze: [.92, .69, .37],
    reflect: [[1.0, .77, .42], [.28, .42, .58]],
  },
};
export class Ch1World extends EnvWorld {
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); }
  async load() {
    const ok = await super.load();
    if (ok) { this.warmHills(); this.ridges(); this.paint(); } return ok;
  }
  private named<T extends THREE.Material>(n: string) { return (this.group.getObjectByName('ch1w_' + n) as THREE.Mesh | undefined)?.material as T | undefined; }
  /** 远山调暖；山脊上的树画成一层淡淡的剪影，不再像贴上去的绿树 */
  private warmHills() {
    const h = this.group.getObjectByName('ch1w_hills') as THREE.Mesh | undefined, c = h?.geometry.attributes.color as THREE.BufferAttribute | undefined, z = [.80, .70, .47];
    if (c) { const n = c.count / 3; for (let i = 0; i < c.count; i++) { const k = [.90, .72, .58][Math.min(2, Math.floor(i / n))]; c.setXYZ(i, c.getX(i) * 1.15 * (1 - k) + z[0] * k, c.getY(i) * (1 - k) + z[1] * k, c.getZ(i) * .8 * (1 - k) + z[2] * k); } c.needsUpdate = true; }
    const w = this.named<THREE.MeshBasicMaterial>('hillwood'); if (w) { w.color.set(1, 1, 1); w.onBeforeCompile = (q) => { q.fragmentShader = q.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor.rgb = mix(vec3(.47, .44, .26), vec3(.60, .54, .33), diffuseColor.g * 1.5);'); }; }
  }
  /** 石头的亮棱和凹处：按网格算每个点是凸是凹，写进遮蔽通道（凸棱亮、凹缝和底部暗），不加面 */
  private ridges() {
    const G = (this as unknown as { geoMap: Map<string, THREE.BufferGeometry> }).geoMap;
    for (const [k, g] of G) { if (!/^rock\d/.test(k)) continue; const p = g.attributes.position as THREE.BufferAttribute, n = g.attributes.normal as THREE.BufferAttribute, v = g.attributes.vcol as THREE.BufferAttribute, I = g.index!.array, id = new Map<string, number>(), of = new Int32Array(p.count); let m = 0;
      for (let i = 0; i < p.count; i++) { const q = [p.getX(i), p.getY(i), p.getZ(i)].map((x) => Math.round(x * 2000)).join(); if (!id.has(q)) id.set(q, m++); of[i] = id.get(q)!; }
      const P = new Float32Array(m * 3), A = new Float32Array(m * 3), N = new Float32Array(m * 3), C = new Float32Array(m), E = new Float32Array(m); let top = 0;
      for (let i = 0; i < p.count; i++) { const o = of[i] * 3; P[o] = p.getX(i); P[o + 1] = p.getY(i); P[o + 2] = p.getZ(i); N[o] += n.getX(i); N[o + 1] += n.getY(i); N[o + 2] += n.getZ(i); top = Math.max(top, P[o + 1]); }
      for (let t = 0; t < I.length; t += 3) for (let e = 0; e < 3; e++) { const a = of[I[t + e]], b = of[I[t + (e + 1) % 3]]; for (const [x, y] of [[a, b], [b, a]]) { for (let c = 0; c < 3; c++) A[x * 3 + c] += P[y * 3 + c]; C[x]++; E[x] += Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]); } }
      const cv = new Float32Array(m); for (let x = 0; x < m; x++) { const l = Math.hypot(N[x * 3], N[x * 3 + 1], N[x * 3 + 2]) || 1; let d = 0; for (let c = 0; c < 3; c++) d += (P[x * 3 + c] - A[x * 3 + c] / C[x]) * N[x * 3 + c] / l; cv[x] = d / (E[x] / C[x]); }
      const so = [...cv].sort((a, b) => a - b), lo = so[Math.floor(m * .30)], hi = so[Math.floor(m * .93)];
      for (let i = 0; i < p.count; i++) { const x = of[i], t = THREE.MathUtils.clamp((cv[x] - lo) / Math.max(hi - lo, 1e-4), 0, 1), h = THREE.MathUtils.clamp(P[x * 3 + 1] / Math.max(top, .1), 0, 1); v.setX(i, THREE.MathUtils.clamp(.34 + .30 * h + .36 * t * t * (.45 + .55 * h), 0, 1)); } v.needsUpdate = true; }
  }
  /** 着色补丁：只改第一章这几份材质。公用引擎里对应的那句话改了的话，这里会在控制台提醒一声，画面退回引擎原来的样子 */
  private paint() {
    const patch = (m: THREE.Material | null | undefined, V: [string, string][], F: [string, string][]) => { if (!m) return; const f0 = m.onBeforeCompile; const go = (src: string, L: [string, string][]) => { for (const [a, b] of L) { if (!src.includes(a)) console.warn('第一章着色补丁没对上：', a.slice(0, 60)); src = src.replace(a, () => b); } return src; }; m.onBeforeCompile = (s, r) => { f0.call(m, s, r); s.vertexShader = go(s.vertexShader, V); s.fragmentShader = go(s.fragmentShader, F); }; };
    // 树叶：每片叶子的随机明暗收小；整棵树上下分出两大块：顶上暖亮、底下冷暗；离镜头很近的叶子压暗，当前景
    const L: [string, string][] = [['mix(vec3(.62, .86, .78), vec3(.96, 1.0, .74), vH) * (.86 + .26 * vC.b)', 'mix(vec3(.74, .92, .84), vec3(1.0, .98, .76), vH) * (.95 + .09 * vC.b) * mix(vec3(.62, .84, .90), vec3(1.20, 1.07, .80), smoothstep(.30, .88, vC.r)) * mix(.80, 1., smoothstep(1.8, 6.5, length(vViewPosition)))'],
      ['float aoV = vC.r * vC.r * 1.15;', 'float aoV = .13 + vC.r * vC.r * 1.04;']];
    patch(this.leafMat, [], L); patch(this.woodMat, [], L);
    // 草：根部接近地面色，只亮草尖；逆光只透草尖；脚边的草压暗
    patch(this.named('grass'), [['vGC = grassCol(tin, mac, mac2, .43 + t * (.20 + .12 * vC.b)) * mix(.90, 1.09 + vG * .30, t) * (.92 + .16 * vH);', 'float t2 = t * t; vGC = grassCol(max(tin, vec3(.94, .97, .80)), mac, mac2, .40 + t2 * (.17 + .10 * vC.b)) * mix(.86, 1.10 + vG * .22, t2) * (.95 + .10 * vH) * mix(.84, 1., smoothstep(2.2, 6.5, distance(instanceMatrix[3].xyz, uCamL)));']],
      [['vec3(1.0, 1.15, .55) * uSunC * (.04 + .5 * bk) * vC.a', 'vec3(.96, 1.02, .50) * uSunC * (.02 + .50 * bk) * vC.a * vC.a * vC.a']]);
    // 石头：三档颜色（冷暗的底、暖灰的面、亮棱），朝天的面偏亮；苔藓边缘打碎，不再像盖了块毯子
    patch(this.rockMat, [], [['rk = .62 + (rk - .62) * .55; vec3 c = mix(vec3(.075, .08, .08), mix(vec3(.45, .435, .39), vec3(.40, .44, .46), vH), clamp(rk * 1.35 - .12, 0., 1.)); c *= .82 + .4 * vC.r;',
      'float slab = step(.008, vC.a) * step(vC.a, .1), vr = mix(vC.r, .29 + .31 * vC.r, slab); float rt = clamp(.50 + (rk - .61) * mix(1.45, 1.9, slab) + (nW.y - .35) * .20 + (vr - .62) * .95, 0., 1.); vec3 rm3 = mix(vec3(.355, .322, .262), vec3(.290, .310, .302), vH); vec3 c = rt < .5 ? mix(vec3(.174, .195, .204), rm3, rt * 2.) : mix(rm3, vec3(.560, .495, .375), rt * 2. - 1.); c *= mix(vec3(.94, 1.0, 1.04), vec3(1.07, 1.0, .90), mo) * mix(vec3(1.), vec3(.92, .88, .80), slab);'],
      ['float aoV = vC.r;', 'float aoV = .36 + .64 * vC.r;'], ['c * vec3(1.40, 1.22, .98)', 'c * vec3(.74, .73, .68)'],
      ['smoothstep(.60, .74, nW.y * .80 + mo * .55 + (gr - .5) * .22 - .10)', 'smoothstep(.60, .72, nW.y * .58 + (mo - .5) * 1.05 + (gr - .5) * .55 + (rk - .61) * .60 + .26)']]);
    // 地面（崖壁的遮蔽最暗只到 .6，不再是一道黑口子）：路按 tint 图上色（中间亮、两边潮暗、落叶色块）；土、石、岩加一层细浮雕，斜阳下有手感；岩壁的层理打乱，不再是一条条重复的横纹
    patch(this.named('terrain'), [], [
      ['gAO = nao.b;', 'gAO = max(nao.b, mix(.36, .60, smoothstep(.75, .45, gN.y)));'], ['vec3 cb = ramp(', 'cs *= mix(vec3(1.), tin, .92); vec3 cb = ramp('],
      ['wP = smoothstep(.32, .68, sp.r + (.45 - g) * .55 + (mac2 - .5) * .25)', 'wP = smoothstep(.36, .64, sp.r + (.45 - g) * .20 + (so - .57) * .55 + (mac2 - .5) * .25)'],
      ['float ly = vP.y * .92 + (mac2 - .5) * 2.6 + (mac - .5) * 1.3 + (rk2 - .6) * .35;', 'float ly = vP.y * .50 + (mac2 - .5) * 3.4 + (mac - .5) * 3.0 + (rk2 - .6) * 1.5;'],
      ['.35), .85);', '.35), .46);'],
      ['float rl = .60 + (rk2 - .60) * .55 + (rk - .60) * .22;', 'float rl = .56 + (rk2 - .60) * .95 + (rk - .60) * .50;'],
      ['cr = mix(cr, cr * vec3(1.10, .98, .84), lh * st * .8);', 'cr *= mix(vec3(.80, .92, 1.02), vec3(1.16, 1.02, .82), smoothstep(.30, .70, mac * .5 + lh * .5)) * mix(1., .72, st * smoothstep(-1., -11., vP.y) * .6);'],
      ['diffuseColor.rgb = c;', '{ float hh = mix(mix(mix(g * .35, so, wP), mix(so, pe, .18), wS), rl, max(wR, st)); vec3 r1 = cross(gy3, gN), r2 = cross(gN, gx3); float dt = dot(gx3, r1); vec3 sg = sign(dt) * (dFdx(hh) * r1 + dFdy(hh) * r2); gN = normalize(abs(dt) * gN - .055 * smoothstep(26., 6., length(vViewPosition)) * sg); } diffuseColor.rgb = c;'],
    ]);
  }
  shafts: THREE.Mesh | null = null;
}

const CREAM = new THREE.Color(1, .93, .62);
const SUN = new THREE.Vector3(-33, 19, -19); // 下午四点：方位和第二章一样（左前方），高度从 40° 压到约 26°，影子拉长、光从树干间斜着进来
/** 林间光柱：几束从树冠缝里斜射下来的淡光，一次绘制；离镜头近了自己淡掉，不糊住人物 */
function lightShafts() {
  const S: [number, number, number, number, number][] = [[2, 0, 18.6, 1.5, 1], [-1.8, 0, 13.9, 1.1, 0.8], [1.9, 0, 7, 1.3, 0.9], [-8.5, 0, 4, 2, 0.8], [-11.5, 0, -1, 1.5, 0.7], [9.4, 0, -3.2, 1.9, 0.8], [12.5, 0, 6, 1.4, 0.7], [-1.2, 0, -2.5, 1.2, 0.8], [3.9, 0, -11.2, 1.5, 0.8], [1.2, 0.4, -19.8, 1.2, 0.8], [-5.3, 1.5, -25.5, 1.4, 0.8], [2.7, 1.5, -36.9, 1.3, 0.8], [-4.6, 1.5, -78, 1.7, 0.9], [3.4, 1.5, -80.5, 1.4, 0.8], [-3.7, 1.5, -85, 2, 1], [4.8, 1.5, -90, 1.6, 0.9], [0.2, 1.6, -94.3, 2.2, 1], [15.5, 4.6, -112.6, 3.0, 1.5], [20, 5, -116.6, 3.6, 1.8], [24.4, 5, -119.4, 2.6, 1.4]];
  const P: number[] = [], U: number[] = [], D: number[] = [], I: number[] = []; const ax = SUN.clone().normalize();
  S.forEach(([x, y, z, w, a], i) => { const n = i * 4; for (const [u, v] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x + ax.x * v * 15, y + ax.y * v * 15 - .2, z + ax.z * v * 15); U.push(u, v); D.push(w, a); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aD', new THREE.Float32BufferAttribute(D, 2)); g.setIndex(I);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uA: { value: ax } },
    vertexShader: 'attribute vec2 aD; varying vec2 vU; varying float vA; uniform vec3 uA; uniform float uT; void main(){ vU = uv; vec3 w = (modelMatrix * vec4(position, 1.)).xyz; vec3 b = (modelMatrix * vec4(position - uA * uv.y * 15., 1.)).xyz; vec3 s = normalize(cross(uA, cameraPosition - w)); w += s * uv.x * aD.x * (1. + .35 * uv.y); vA = aD.y * (.8 + .2 * sin(uT * .35 + position.x)) * smoothstep(6., 15., distance(cameraPosition.xz, b.xz)); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }',
    fragmentShader: 'varying vec2 vU; varying float vA; void main(){ float e = 1. - vU.x * vU.x; float a = e * e * smoothstep(0., .22, vU.y) * smoothstep(1., .45, vU.y); gl_FragColor = vec4(vec3(1., .68, .26) * a * vA * .34, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const o = new THREE.Mesh(g, m); o.name = 'ch1w_shafts'; o.frustumCulled = false; o.renderOrder = 9; return o;
}

/** 树冠漏光：给树叶的影子开一片片洞。洞的花样按「垂直于阳光的平面」取，上下几层叶子的洞对得齐，光能一路照到地面，形成金色光斑 */
function dapple(w: Ch1World) {
  const a = SUN.clone().normalize(), e1 = new THREE.Vector3(0, 1, 0).cross(a).normalize(), e2 = a.clone().cross(e1);
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uE1: { value: e1 }, uE2: { value: e2 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 vcol; varying vec3 vDW; varying float vLf;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 q = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nq = instanceMatrix * q;\n#endif\nvDW = (modelMatrix * q).xyz; vLf = vcol.a; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vDW; varying float vLf; uniform vec3 uE1, uE2;').replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
  if (vLf > .5 && vDW.y > 2.2) { vec2 p = vec2(dot(vDW, uE1), dot(vDW, uE2)); vec2 q = p + .55 * vec2(sin(p.y * 1.3), sin(p.x * 1.1 + 1.7));
    float n = sin(q.x * 1.55) * sin(q.y * 1.95 + .8) + .55 * sin(q.x * .62 + q.y * .81) + .30 * sin(q.x * 3.3 - q.y * 2.7); if (n > -.21) discard; }`); };
  for (const o of w.group.children) if (/w_(elder|elder_b|young|young_b|broad|arch)$/.test(o.name)) (o as THREE.Mesh).customDepthMaterial = m;
}

/** 瀑布：北岸 x=-21 的豁口里流出来，先平流一小段再落进河里。竖向条纹往下跑、边缘破碎，脚下一团水雾 */
function waterfall(tex: THREE.Texture) {
  const g0 = new THREE.Group(); g0.name = 'ch1w_fall'; const nx = 12, ny = 34, X0 = -21, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  // 两叠：崖口平流一段 → 落到半山的石台（y≈-4.3）→ 再落进河里（y=-11）；台子的位置按地形量出来的
  const prof = (t: number): [number, number, number] => { if (t < .14) return [-75.2 + t / .14 * 4.2, .98, 0]; if (t < .48) { const a = (t - .14) / .34; return [-71 + 2.1 * a ** .6, .95 - 5.2 * a ** 1.6, a]; } if (t < .56) { const a = (t - .48) / .08; return [-68.9 + .7 * a, -4.25 - .30 * a, .6]; } const b = (t - .56) / .44; return [-68.2 + 2.4 * b ** .6, -4.55 - 6.75 * b ** 1.5, b]; };
  for (let l = 0; l < 2; l++) { const b = pos.length / 3; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, t = j / ny, [z, y, a] = prof(t), w = (2.5 + .5 * Math.sin(t * 9 + l)) * (1 + t * .62 + .55 * Math.exp(-(((t - .54) * 9) ** 2)) + l * .16);
      pos.push(X0 + (u - .5) * w, y - .10 * Math.abs(u - .5), z + (.28 * Math.sin(u * 9 + l * 2) + l * .3) * a); uv.push(u + l * 2, t); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = b + j * (nx + 1) + i; idx.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const T = { value: 0 }, m = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true }); m.defines = { USE_UV: '' };
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { tWatN: { value: tex }, uT: T }); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tWatN; uniform float uT;').replace('#include <map_fragment>', `
  float ly = step(1.5, vUv.x); float ux = vUv.x - ly * 2., t = vUv.y; vec2 q = vec2(ux + ly * .41, t + ly * .23); vec3 w1 = texture2D(tWatN, vec2(q.x * 1.1 + .1, q.y * .42 - uT * .30)).rgb, w2 = texture2D(tWatN, vec2(q.x * 3.4 + .3, q.y * .70 - uT * .52)).rgb, w3 = texture2D(tWatN, vec2(q.x * .55 + .6, q.y * .16 - uT * .05)).rgb; float s = w1.b * .55 + w2.b * .45;
  // 一股一股的水：大缝隙慢慢挪、细水丝往下跑；越往下越散，石台那里（t≈.5）摊开一片白
  float br = smoothstep(.10, .45, t) * (1. - .8 * exp(-pow((t - .52) * 14., 2.))); float ragged = .05 + .34 * w3.b * (.35 + .65 * t) * (.4 + 1.1 * w2.b); float ed = smoothstep(0., 1., ux / ragged) * smoothstep(0., 1., (1. - ux) / (ragged * 1.15)); float gap = smoothstep(.42, .56, w3.b + (w1.b - .5) * .55) * br;
  float a = (s - .30) * 2.6 + .55 - gap * 1.15 - (1. - ed) * 1.5 + exp(-pow((t - .52) * 12., 2.)) * .5 + smoothstep(.86, 1., t) * .45; diffuseColor.a = clamp(a, 0., .96); diffuseColor.rgb = mix(vec3(.24, .38, .40), vec3(.80, .77, .66), smoothstep(.34, .70, s + .10 * t + .22 * exp(-pow((t - .52) * 12., 2.)) - gap * .12));`); };
  const f = new THREE.Mesh(g, m); f.renderOrder = 2; g0.add(f);
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d')!, gr = c.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,.8)'); gr.addColorStop(.5, 'rgba(255,255,255,.26)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64);
  const mt = new THREE.CanvasTexture(cv); mt.colorSpace = THREE.SRGBColorSpace; const sm = new THREE.SpriteMaterial({ map: mt, color: 0xfff0d2, transparent: true, opacity: .20, depthWrite: false }); // 水雾：离崖壁远一点、淡一点，不会被崖面切出一道道硬边
  for (const [x, y, z, h] of [[-1.2, -4.0, -67.5, 1.5], [.9, -3.9, -67.4, 1.7], [-2.0, -10.3, -64.2, 2.0], [-.7, -10.0, -63.8, 2.5], [.8, -10.1, -63.9, 2.4], [2.1, -10.4, -64.3, 1.9], [.1, -9.4, -63.6, 2.9]]) { const sp = new THREE.Sprite(sm); sp.scale.set(h * 1.7, h, 1); sp.position.set(X0 + x, y, z); sp.renderOrder = 3; g0.add(sp); }
  return { group: g0, T };
}

/** 桥头三处机关各一面青绿小旗：满眼金黄里唯一的冷色，远远就知道要去哪三个地方。一次绘制，没有碰撞 */
function pennants() {
  const pos: number[] = [], uv: number[] = [], col: number[] = [], idx: number[] = []; const quad = (a: number[], b: number[], c: number[], d: number[], k: number[]) => { const n = pos.length / 3; for (const q of [a, b, c, d]) { pos.push(q[0], q[1], q[2]); uv.push(-1, 0); col.push(...k); } idx.push(n, n + 1, n + 2, n, n + 2, n + 3); };
  const pole = (x: number, y0: number, y1: number, z: number) => { const r = .032, k = [.36, .22, .11]; for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .6, b = a + Math.PI / 2; quad([x + r * Math.cos(a), y0, z + r * Math.sin(a)], [x + r * Math.cos(b), y0, z + r * Math.sin(b)], [x + r * Math.cos(b), y1, z + r * Math.sin(b)], [x + r * Math.cos(a), y1, z + r * Math.sin(a)], k); } };
  const flag = (x: number, y: number, z: number, L: number, h: number, dir: number, ph: number, hue: number[] = [.018, .235, .225]) => { const n0 = pos.length / 3, N = 9; for (let i = 0; i <= N; i++) for (let j = 0; j < 3; j++) { const u = i / N, v = j / 2 - .5, w = h * (1 - .62 * u); pos.push(x + dir * L * u, y + v * w - .05 * u * L, z); uv.push(u, ph); const k = u < .14 ? [.86, .62, .22] : hue; col.push(k[0], k[1], k[2]); } for (let i = 0; i < N; i++) for (let j = 0; j < 2; j++) { const a = n0 + i * 3 + j; idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); } };
  pole(-6.25, 1.4, 4.0, -47.2); flag(-6.25, 3.72, -47.2, 1.15, .46, 1, 0); pole(5.72, 3.4, 4.45, -47.25); flag(5.72, 4.18, -47.25, 1.15, .46, -1, 2.1); flag(2.6, 3.86, -49.42, 1.0, .42, 1, 4.2);
  pole(-4.77, 3.3, 4.62, -43.15); flag(-4.77, 4.34, -43.15, 1.2, .48, 1, 3.1, [.80, .21, .022]); // 木盒是橙旗，和三处机关的青旗分得开
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals();
  const T = { value: 0 }, m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); m.defines = { USE_UV: '' };
  m.onBeforeCompile = (s) => { s.uniforms.uT = T; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT; varying float vF;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvF = 0.; if (uv.x >= 0.) { float a = uv.x * (.6 + .4 * uv.x); vF = cos(uT * 5.2 - uv.x * 7.5 + uv.y) * uv.x; transformed.z += a * .22 * sin(uT * 5.2 - uv.x * 7.5 + uv.y); transformed.y += a * .07 * sin(uT * 3.1 - uv.x * 4. + uv.y); }'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vF;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= 1. + .38 * vF;').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * .22;'); };
  const o = new THREE.Mesh(g, m); o.name = 'ch1w_pennants'; return { o, T };
}

/** 碰撞：从旧美术里取出来的同一份三角网和树干圆柱（tools/envart/ch1/colpack.py） */
async function loadCollision(url: string) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const b = await r.arrayBuffer(), jl = new Uint32Array(b, 0, 1)[0], J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, jl))) as { nv: number; nt: number; cyl: number[][] };
  const planes = (off: number, n: number) => { const a = new Uint8Array(b, off, n * 4), o = new Int32Array(n); for (let i = 0; i < n; i++) { const z = (a[i] | (a[n + i] << 8) | (a[2 * n + i] << 16) | (a[3 * n + i] << 24)) >>> 0; o[i] = (z >>> 1) ^ -(z & 1); } return o; };
  const d = planes(4 + jl, J.nv * 3), e = planes(4 + jl + J.nv * 12, J.nt * 3), V = new Float32Array(J.nv * 3), I = new Uint32Array(J.nt * 3);
  for (let k = 0; k < 3; k++) for (let i = 0, a = 0; i < J.nv; i++) { a += d[k * J.nv + i]; V[i * 3 + k] = a / 8192; }
  for (let i = 0, a = 0; i < e.length; i++) { a += e[i]; I[i] = a; }
  return { V, I, cyl: J.cyl };
}

/** 旧环境里要留下的玩法道具：石门拱和刻字牌、吊桥牵引绳、笔记石。其余静态美术全部拿掉 */
const KEEP_ROOT = /^env_(entry_complete_candidate|ch1_canyon_haul_art|ch1_leaf_note_stone)/;
const KEEP_GATE = /arch_masonry|plaque|broken_wing_caps|moss_top_rim|masonry_wings|VIS_growth/;
function sweep(scene: THREE.Scene, gray: THREE.Object3D, level: Level, mine: THREE.Object3D) {
  for (const o of [...scene.children]) {
    if (o.userData.environmentBatch || /^(dense|contact)/i.test(o.name) || (o.userData.zone && !KEEP_ROOT.test(o.name))) o.removeFromParent(); // 分区显隐会改 visible，所以直接移出场景
    else if (/^env_entry_complete/.test(o.name)) o.traverse((c) => { if ((c as THREE.Mesh).isMesh && !KEEP_GATE.test(c.name + ' ' + c.parent?.name)) c.visible = false; });
  }
  const keep = new Set<THREE.Object3D>(); const visit = (v: unknown, d: number) => { if (!v || typeof v !== 'object' || d > 3) return; if ((v as THREE.Object3D).isObject3D) { if (v !== gray) keep.add(v as THREE.Object3D); return; } for (const x of Array.isArray(v) ? v : Object.values(v as object)) visit(x, d + 1); };
  for (const [k, v] of Object.entries(level)) if (k !== 'env') visit(v, 0);
  for (const c of gray.children) { if (c === mine || keep.has(c)) continue; const g = (c as THREE.Mesh).geometry?.type; if ((c as THREE.InstancedMesh).isInstancedMesh || c.name === 'far_hills' || !(c as THREE.Mesh).isMesh || /^(Box|Dodecahedron|Cone|Plane|Cylinder|Icosahedron)Geometry$/.test(g) || (g === 'SphereGeometry' && c.position.z < -78)) c.visible = false; /* 最后一项是苔花的灰盒小球 */ }
}

/** 光、雾、天空：做法同第二章 applyWorldLook，数值换成下午四点的金色斜阳，雾稍近一点（林子里有薄雾）。进第二章时第二章会自己存、自己还原 */
function applyLook(scene: THREE.Scene, Q: any) {
  const r = Q.renderer as THREE.WebGLRenderer, f = scene.fog as THREE.Fog | null;
  for (const n of ['backdrop', 'sun_rays', 'arch_glow', 'life_leaves']) { const o = scene.getObjectByName(n); if (o) o.visible = false; }
  const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) G.value = .62;
  for (const p of Q.composer?.passes ?? []) if ('threshold' in p && 'strength' in p) { p.threshold = .95; p.strength = .34; }
  Q.sunOff = SUN.toArray();
  scene.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as THREE.HemisphereLight;
    if (l.isDirectionalLight && l.castShadow) { l.shadow.normalBias = .05; l.shadow.radius = 2.2; l.color.setHex(0xffb352); l.intensity = 7.0; }
    if (h.isHemisphereLight) { h.color.setHex(0xc4d8dc); h.groundColor.setHex(0x8a7848); h.intensity = 1.0; } });
  if (f) { f.color.setRGB(.86, .70, .44); f.near = 13; f.far = 150; }
  r.toneMappingExposure = 1.07;
}

/** 要在 main.ts 读默认清单之前调用（buildChapter1 里）：把旧美术清单换成只含玩法道具的那一份 */
export const CH1_BASE = 'models/ch1_env/'; const RETRY = 'qhd_ch1retry';
export async function mountCh1World(scene: THREE.Scene, gray: THREE.Object3D, level: Level, ph: Physics) {
  const W = window as any, wait = (ok: () => unknown) => new Promise<void>((done) => { const t = () => (ok() ? done() : setTimeout(t, 150)); t(); });
  const w = new Ch1World(CH1_BASE, { origin: new THREE.Vector3(), water: level.water });
  // 加载进度条：主程序按「至少 150 项」算，新版只有十几项道具，这里补上环境这一份
  const bar = (n: number) => { manifestProgress.done += n; }; manifestProgress.total += 134;
  try {
    const col = loadCollision(CH1_BASE + 'col.wasm').then((c) => { bar(30); return c; }), wat = new THREE.TextureLoader().loadAsync('models/env_common/watn.webp').then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; return t; });
    const zoo = new Ch1Animals(), zooOk = zoo.load(CH1_BASE + 'animals.wasm').then(() => true, (e) => { console.warn('小动物没加载出来，不影响玩', e); return false; });
    if (!(await w.load())) return; bar(60);
    const C = await col; ph.trimesh(C.V, C.I); for (const [x, y, z, r, h] of C.cyl) ph.cylinder({ x, y, z }, r, h * 2); level.roam?.open(ph, true); bar(20);
    const fall = waterfall(await wat), pen = pennants(); dapple(w); w.shafts = lightShafts(); w.group.add(w.shafts, fall.group, pen.o); w.group.name = 'ch1_world';
    const bench = buildBench(), wb = level.workbench; wb.gray.forEach((o) => { o.visible = false; }); wb.group.add(bench); const mk = new Mark(w.group), mk2 = new Mark(w.group);
    const spot = new THREE.Mesh(new THREE.RingGeometry(.55, .75, 32), new THREE.MeshBasicMaterial({ color: 0xe2b45a, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); spot.rotation.x = -Math.PI / 2; spot.position.copy(wb.pos).add(new THREE.Vector3(0, .05, 0)); spot.name = 'ch1_bench_ring'; gray.add(spot);
    const live = await zooOk; if (live) w.group.add(zoo.group);
    await wait(() => W.__qhd && W.__qhd.manifest); const Q = W.__qhd;
    try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
    bar(24);
    const mount = async () => { await wait(() => Q.game.chapter === 'ch1'); // 已经进了第二章：等回来再换
      applyLook(scene, Q); gray.add(w.group); w.attachWater(); level.water.visible = true;
      // 藤门是玩法道具，模型不换；材质原来按旧灯光配得偏灰，乘亮一点、偏绿一点
      { const done = new Set<THREE.Material>(); level.vine.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(1.5, 1.9, 1.0)); } } }); }
      { const done = new Set<THREE.Material>(); level.boulder.mesh.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && m.visible && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(1.75, 1.7, 1.6)); } } }); } // 巨石原来几乎是黑的，和两边的石头接不上
      { const done = new Set<THREE.Material>(); for (const n of ['env_ch1_winch_v001_0', 'env_ch1_counterweight_v001_0', 'env_ch1_ropeclip_v001_0', 'env_ropeclip_post_0']) scene.getObjectByName(n)?.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (!c || done.has(m)) continue; done.add(m); if (/bronze|flange|ring|eye|binding/.test(o.name)) c.setHex(0xffb443); else if (/rope/.test(o.name)) c.multiplyScalar(1.7); else if (/stone/.test(o.name)) c.multiplyScalar(.86); else c.multiply(new THREE.Color(1.35, 1.18, .95)); } }); } // 三处机关提亮、铜件更亮，和黄土分开
      level.vine.footprints.forEach((p) => { p.position.y = .07; });
      // 站位光圈：新地面上有草、又是暖黄的土，原来的淡黄圈看不清。抬高一点、加亮，外面套一圈深色细边（颜色、亮暗变化还是游戏自己管）
      gray.traverse((o) => { const r = o as THREE.Mesh, g = r.geometry as THREE.RingGeometry; if (g?.type !== 'RingGeometry' || r.userData.ch1ring) return; const q0 = g.parameters, q = { innerRadius: q0.outerRadius - .11, outerRadius: q0.outerRadius }; r.geometry = new THREE.RingGeometry(q.innerRadius, q.outerRadius, 48); const edge = new THREE.Mesh(new THREE.RingGeometry(q.innerRadius - .055, q.outerRadius + .055, 40), new THREE.MeshBasicMaterial({ color: 0x2b1503, transparent: true, opacity: .34, depthWrite: false })); edge.userData.ch1ring = r.userData.ch1ring = true; edge.position.z = -.012; r.renderOrder = 7; edge.renderOrder = 6; r.position.y += r.name === 'glow' ? .02 : .065;
        const m = r.material as THREE.MeshBasicMaterial; r.onBeforeRender = () => { m.opacity = Math.min(1, m.opacity * (r.name === 'glow' ? 1.1 : 1.75)); m.color.lerp(CREAM, .18); }; r.add(edge); });
      // 整章偏暖的调色（最后一道后期）：亮部偏金、暗部偏暖棕。第二章不管这几个数，所以按章节来回换
      const gu = (Q.composer?.passes ?? []).map((p: any) => p.uniforms).find((u: any) => u?.warmDark && u?.gold), g0 = gu && { gold: gu.gold.value.clone(), dark: gu.warmDark.value.clone(), sat: gu.sat.value, con: gu.uContrast.value }; let graded = false;
      const grade = (on: boolean) => { if (!gu || on === graded) return; graded = on; if (on) { gu.gold.value.set(1.12, 1.03, .80); gu.warmDark.value.set(.010, .026, .034); gu.sat.value = 1.03; gu.uContrast.value = 1.08; } else { gu.gold.value.copy(g0.gold); gu.warmDark.value.copy(g0.dark); gu.sat.value = g0.sat; gu.uContrast.value = g0.con; } };
      let seen = -1; const old = scene.onBeforeRender;
      scene.onBeforeRender = function (this: unknown, ...a: any[]) { (old as any).apply(scene, a);
        const on = Q.game.chapter === 'ch1'; w.group.visible = on; level.water.visible = on; grade(on); if (!on) return;
        if (scene.children.length !== seen) { sweep(scene, gray, level, w.group); level.water.visible = true; seen = scene.children.length; } // 有几样是晚一两秒才加进来的
        w.lite = !!W.__qhdLite; if ((a[2] as THREE.PerspectiveCamera).isPerspectiveCamera) w.cull(a[2]);
      } as typeof scene.onBeforeRender;
      // 做钩绳这一段的指路标记：缺材料 → 指材料；材料齐了 → 指木盒；做好了 → 指绳扣
      const guide = (dt: number) => { const G = Q.game, bag = G.bag as string[], fixed = level.ropeclipFix.fixed, on = G.chapter === 'ch1' && !G.cinematic && !W.__qhdPanel, have = bag.includes('hook_rope'), both = bag.includes('iron_hook') && bag.includes('vine_rope'), need = !fixed && (G.stage >= 4 || both), cam = Q.camera.position as THREE.Vector3;
        if (have) mk.set('hookrope', 2.6, 4.75, -49.3); else mk.set('hookrope', wb.group.position.x + .1, 3.95, wb.group.position.z + .1); mk.show = on && !fixed && (need || have);
        const miss = need && !have ? level.pickups.find((k) => !k.taken && k.visible && !bag.includes(k.id)) : undefined; if (miss) mk2.set(miss.id === 'iron_hook' ? 'hook' : 'vine', miss.pos.x, miss.pos.y + 1.25, miss.pos.z); mk2.show = on && !!miss;
        mk.tick(dt, cam); mk2.tick(dt, cam); const a = need && !have ? .34 + Math.sin(fall.T.value * 3) * .10 : 0, sm = spot.material as THREE.MeshBasicMaterial; sm.opacity += (a - sm.opacity) * Math.min(1, dt * 5); spot.visible = sm.opacity > .01; };
      level.env = { tick: (dt) => { w.update(dt, SUN, LV); guide(dt); fall.T.value += dt; pen.T.value += dt; (w.shafts!.material as THREE.ShaderMaterial).uniforms.uT.value += dt; if (live) zoo.update(dt, Q.camera.position, Q.game.squad.map((id: string) => Q.game.actors[id]?.pos).filter(Boolean)); } };
      Q.ch1env = w.info; Q.ch1zoo = zoo; };
    if (Q.game.chapter === 'ch1') await mount(); else void mount();
    try { sessionStorage.removeItem(RETRY); } catch { /* */ }
  } catch (e) { // 加载不下来（多半是断网）：自己重开一次；还不行就请玩家点「重新加载」。不再退回旧画面
    console.error('第一章环境加载失败', e); w.dispose(); let again = false; try { again = !sessionStorage.getItem(RETRY); sessionStorage.setItem(RETRY, '1'); } catch { /* */ }
    if (again) { location.reload(); return; }
    const d = document.createElement('div'); d.style.cssText = 'position:fixed;inset:0;z-index:120;display:grid;place-items:center;background:rgba(12,24,18,.72)';
    d.innerHTML = '<div style="max-width:min(400px,calc(100vw - 72px));padding:24px;border-radius:14px;border:1.5px solid #c8a872;background:#fbf3df;color:#3b2c1c;font:17px/1.6 var(--font);text-align:center">森林没有加载好，可能是网断了一下。<br><button style="min-height:44px;margin-top:14px;padding:9px 22px;border:0;border-radius:12px;background:#2f5a3e;color:#fff;font:600 17px/1.4 var(--font);cursor:pointer">重新加载</button></div>';
    d.querySelector('button')!.onclick = () => location.reload(); document.body.appendChild(d);
  }
}
