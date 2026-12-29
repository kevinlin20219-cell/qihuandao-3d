// 第一章「森林峡谷」的新环境（任务 A，12-25）。引擎在 env_world.ts（三章共用），地形和布点由 tools/envart/ch1/ 生成。
// 只管外观：玩法、坐标、存档一律不动；可走区的地面高度就是从碰撞里量出来的。默认就用它；?ch1env=old 只留给调试对比。
// 新版不再下载旧美术（106 MB）：只下载玩法道具（props.json，11 MB）、碰撞（col.wasm，和旧版同一份三角网）和这一套新环境。
import { ROCKS } from './ch1_rocks';
import { addGrass } from './hero_grass';
import { addWillow } from './hero_willow';
import { addSakura } from './hero_sakura';
import { addGround } from './hero_ground';
import { addFall, addFoam } from './hero_water';
import * as THREE from 'three';
import { EnvWorld, HAZE, type EnvCfg, type WorldOpts } from './ch1_envbase';
import type { Level } from './chapter1';
import { buildBench, Mark } from './ch1_bench';
import { dress } from './ch1_dress';
import { mossFlowers } from './ch1_mossflower';
import type { Physics } from '../physics';
import { manifestProgress } from '../scene_manifest';
import { Ch1Animals } from './ch1_animals';

const LV = -11; // 峡谷里的河面
const CFG: EnvCfg = {
  id: 'ch1', map: { x0: -112, z0: -142, span: 224 }, level: LV, models: true, water: { boil: { z: -40, at: [-21 * .75, -65.2] }, probes: [[3, -9.4, -61], [-32, -9.4, -61.5]] }, // 白沫在瀑布脚下
  lod: {
    /* 草、柳树：通用精修的 */ willowN: { near: ['willowA', 'willowB'], far: ['willowAF', 'willowBF'], lod: 30, max: 170, shadow: true, r: 5.5, kind: 'hshr' }, willowK: { near: ['willowAk'], far: ['willowAkF'], lod: 30, max: 170, shadow: false, r: 5.5, kind: 'hshr' }, // 挂鸟窝那棵 = 旧树干 willow + 新树冠 willowK（树冠不投影子：太密，鸟窝和树干会黑成一片）
    elder: { near: ['treeC', 'treeC_b'], far: ['treeCF', 'treeC_bF'], lod: 52, max: 400, shadow: true, r: 9, kind: 'hleaf' },
    young: { near: ['treeD', 'treeD_b'], far: ['treeDF', 'treeD_bF'], lod: 34, max: 150, shadow: true, r: 5.5, kind: 'hleaf' }, broad: { near: ['treeA_b'], far: ['treeA_bF'], lod: 46, max: 260, shadow: true, r: 6.5, kind: 'hleaf' }, oakF: { near: ['treeAF', 'treeA_bF', 'treeA_cF'], max: 400, r: 7, kind: 'hleaf' },
    // 外围林子不投影：斜阳要能照进来；影子只由近处的古树和小树投（也省绘制）
    oak: { near: ['treeA', 'treeA_b', 'treeA_c'], far: ['treeAF', 'treeA_bF', 'treeA_cF'], lod: 46, max: 400, r: 6.5, kind: 'hleaf' }, birch: { near: ['birch', 'birch_b'], max: 150, r: 5.5, kind: 'leaf' }, pine: { near: ['firA', 'firA_b', 'pinA'], far: ['firAF', 'firA_bF', 'pinAF'], lod: 46, max: 400, r: 6, kind: 'hpine' }, pineF: { near: ['firAF', 'firA_bF', 'pinAF'], max: 400, r: 7, kind: 'hpine' },
    ivy: { near: ['vineA', 'vineB', 'vineA', 'vineC'], far: ['vineAF', 'vineBF', 'vineAF', 'vineCF'], lod: 24, max: 60, r: 2.2, kind: 'hlow' }, ivyW: { near: ['ivyW'], max: 90, r: 1.3, kind: 'leaf' }, ivyE: { near: ['ivyE'], max: 90, r: 1.4, kind: 'leaf' },
    arch: { near: ['arch'], max: 120, shadow: true, r: 6.5, kind: 'leaf' }, bramble: { near: ['bramble'], max: 90, shadow: true, r: 3, kind: 'leaf' },
    paver0: { near: ['paver0'], max: 60, r: .6, kind: 'rock' }, paver1: { near: ['paver1'], max: 60, r: .6, kind: 'rock' }, paver2: { near: ['paver2'], max: 60, r: .6, kind: 'rock' },
    tstone: { near: ['tstone0', 'tstone1', 'tstone2'], max: 45, r: .6, kind: 'rock' },
    grass: { near: ['grass', 'grass_b'], far: ['grassF', 'grass_bF'], lod: 9, max: 40.8, r: .4, kind: 'grass' }, reed: { near: ['reed_b'], max: 75, r: 1.6, kind: 'leaf' }, // 变体合并，少几次绘制
    fern: { near: ['fernA', 'fernA_b'], far: ['fernAF', 'fernA_bF'], lod: 13, max: 38, r: 1, kind: 'hlow' }, bushA: { near: ['shrA', 'shrA_b', 'shrC'], far: ['shrAF', 'shrA_bF', 'shrCF'], lod: 20, max: 74, shadow: true, r: 1.4, kind: 'hshr' }, bushB: { near: ['shrB', 'shrBf', 'shrB'], far: ['shrBF', 'shrBfF', 'shrBF'], lod: 18, max: 74, shadow: true, r: 1.2, kind: 'hlow' },
    grassT: { near: ['grassT'], far: ['grassTF'], lod: 11, max: 38, r: .8, kind: 'grass' }, // 高草画到 38 米（共用设置是 52），远处看不出来，省面
    // 12-25 新增：金枫、树蕨、红果灌木、绣球、玉簪、羽扇豆、毛地黄、一枝黄花、芒草、橙罂粟、波斯菊、三叶草、伞菌、层菌、藤花
    slab: { near: ['slabA', 'slabB', 'slabC'], far: ['slabA_f', 'slabB_f', 'slabC_f'], lod: 36.6, max: 260, shadow: true, r: 3, kind: 'rock' }, // 排得比原来密，近模少画几米
    ...Object.fromEntries([0, 1, 2, 3, 4].map((k) => ['big' + k, { near: ['big' + k], far: [`big${k}_f`], lod: 24, max: 260, shadow: true, r: 1.5, kind: 'rock' as const }])), // 大石头：Blender 里劈出来的，见 tools/envart/ch1/blender/rocks.py
    ...Object.fromEntries((['rockA', 'rootA', 'talusA', 'talusAx', 'wallA', 'wallAx', 'wallB', 'wallBx', 'wallC', 'wallCx', 'wallD', 'wallDx', 'wallE', 'wallEx'] as const).map((k) => [k, { near: [k], far: [k + '_f'], lod: k.startsWith('wall') ? 22 : 16, max: k === 'rootA' ? 70 : 300, shadow: true, r: k.startsWith('wall') ? 9 : 4, kind: 'hero' as const }])), // 通用精修石头（tools/envart/hero）
    ...Object.fromEntries((['rockB', 'rockC', 'rockD', 'rockG', 'rockE', 'rockF', 'pebA', 'pebB', 'pebC'] as const).map((k) => [k, { near: [k], far: [k + '_f'], lod: 13, max: 260, shadow: true, r: 1.5, kind: 'hero' as const }])), // 一对一换掉 big0–4、rock0/1/3
    ...Object.fromEntries((['stepA', 'stepB', 'stepC', 'stepD', 'stepE', 'stepF'] as const).map((k) => [k, { near: [k], max: 52, r: .7, kind: 'hstep' as const }])), // 换掉踏脚石
    fall: { near: ['fall'], max: 26, r: .5, kind: 'leaf' }, maple: { near: ['treeG', 'treeG_b'], far: ['treeGF', 'treeG_bF'], lod: 46, max: 400, r: 6.5, kind: 'hgold' }, mapleF: { near: ['treeGF', 'treeG_bF'], max: 400, r: 7, kind: 'hgold' }, tfern: { near: ['tfern'], max: 80, shadow: true, r: 2.6, kind: 'leaf' },
    berry: { near: ['berry'], max: 72, r: 1.2, kind: 'leaf' }, hydr: { near: ['hydr'], max: 60, r: 1.2, kind: 'leaf' }, hosta: { near: ['hosta'], max: 36, r: .7, kind: 'leaf' },
    lupin: { near: ['lupinN'], far: ['lupin'], lod: 7.5, max: 48, r: .8, kind: 'leaf' }, foxg: { near: ['foxg'], max: 48, r: .9, kind: 'leaf' }, goldr: { near: ['goldr'], max: 48, r: .8, kind: 'leaf' }, pamp: { near: ['pamp'], max: 58, r: 1.6, kind: 'leaf' },
    flO: { near: ['flO'], max: 40, r: .5, kind: 'leaf' }, flC: { near: ['flC'], max: 40, r: .5, kind: 'leaf' }, clov: { near: ['clov'], max: 24, r: .5, kind: 'leaf' },
    caps: { near: ['caps'], max: 24, r: .4, kind: 'leaf' }, fung: { near: ['fung'], max: 34, r: .6, kind: 'leaf' }, vfl: { near: ['vfl'], max: 60, r: 1.8, kind: 'leaf' },
  },
  butterflies: [[-9, 3], [-11, 7], [-8, -1], [9, 4], [11.5, 1], [12, 8], [8, 9], [-12, 1], [3.2, 21], [-3, 19.5], [6, -5], [-6, -10], [13, -4], [-14, -6], [-4, -43], [5, -41], [-5, -79], [5, -83], [-3, -89], [4, -77], [7, -86]], fish: [],
  hills: { x: 0, z: -30, dense: 99 },
  // 下午四点：斜阳是金的，影子里留一点天空的冷色，天边和远山蒙一层金雾
  look: {
    sun: [1, .74, .37], ambSky: [.272, .362, .505], ambGround: [.195, .182, .140],
    grass: [[.054, .108, .026], [.166, .262, .052], [.375, .448, .115]], soil: [[.172, .118, .080], [.375, .268, .172], [.60, .462, .318]], gravel: [[.30, .220, .140], [.42, .325, .215], [.575, .475, .335]], rock: [[.095, .090, .084], [.36, .322, .262], [.66, .57, .435]],
    sky: [[1.0, .88, .64], [.25, .53, .88], [.09, .31, .74]], cloud: [[.56, .56, .66], [1.02, .92, .76]], cloudAmount: 1,
    haze: HAZE,
    reflect: [[1.0, .80, .50], [.28, .46, .66]],
  },
};
export class Ch1World extends EnvWorld {
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); }
  async load() {
    const ok = await super.load(); if (ok) { addGrass(this); await addWillow(this); await addSakura(this, { kinds: ['F', 'A'] }); await addGround(this); await addFoam(this); } // 樱花、手绘地面、白沫：通用精修
    if (ok) this.paint(); return ok;
  }
  private named<T extends THREE.Material>(n: string) { return (this.group.getObjectByName('ch1w_' + n) as THREE.Mesh | undefined)?.material as T | undefined; }
  /** 着色补丁：只改第一章这几份材质。引擎（ch1_envbase.ts）里对应的那句话改了的话，这里会在控制台提醒一声，画面退回引擎原来的样子 */
  private paint() {
    const patch = (m: THREE.Material | null | undefined, V: [string, string][], F: [string, string][]) => { if (!m) return; const f0 = m.onBeforeCompile; const go = (src: string, L: [string, string][]) => { for (const [a, b] of L) { if (!src.includes(a)) console.warn('第一章着色补丁没对上：', a.slice(0, 60)); src = src.replace(a, () => b); } return src; }; m.onBeforeCompile = (s, r) => { f0.call(m, s, r); s.vertexShader = go(s.vertexShader, V); s.fragmentShader = go(s.fragmentShader, F); }; };
    // 树叶：离镜头很近的叶子压暗，当前景；树冠底下偏冷
    const L: [string, string][] = [['mix(vec3(.64, .80, .78), vec3(1.26, 1.16, .88), smoothstep(-.35, .85, cy))', 'mix(vec3(.60, .80, .86), vec3(1.00, 1.05, .80), smoothstep(-.35, .85, cy)) * mix(.78, 1., smoothstep(1.8, 6.5, length(vViewPosition)))']];
    patch(this.leafMat, [], L); patch(this.woodMat, [], L);
    // 石头：石板、踏脚石（A 在 .01–.1）颜色和路边的石头接上
    patch(this.rockMat, [], [['c * vec3(1.40, 1.22, .98)', 'c * mix(vec3(.50, .47, .42), vec3(.66, .63, .57), vH) * (.72 + .56 * texture2D(tD1, vWP.xz / 1.7 + vH * 3.).r) * mix(vec3(.62, .52, .42), vec3(1.), smoothstep(.45, .95, vC.r))']]);
    // 柳树、松树、倒木这些没换模型的树：树皮换成通用精修那张（1 米 × 2 米），颜色和新树一样，前后不再是两种画法
    const B: [string, string][] = [['#include <common>', '#include <common>\nuniform sampler2D tBk, tD1;'], ['#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec2 bu = (vMapUv - vec2(.754, .504)) / vec2(.117, .242); if (vC.a < .5 && all(greaterThan(bu, vec2(-.005))) && all(lessThan(bu, vec2(1.005)))) { vec2 b2 = bu * vec2(1.05, 2.3) + vH * 3.; vec3 tb = texture2D(tBk, b2).rgb; float h = mix(.56, tb.r, .95), lo = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y) / 5.).g;
  vec3 c = mix(vec3(.074, .053, .039), vec3(.242, .170, .114), smoothstep(.12, .95, h)) * (.80 + .42 * lo); float mo = smoothstep(.60, .80, lo + (.5 - h) * .5 + smoothstep(1.6, .0, vWP.y) * .12); c = mix(c, mix(vec3(.034, .056, .016), vec3(.112, .150, .040), h), mo * .6); diffuseColor.rgb = c * mix(1.40, 1.48, smoothstep(.1, .8, vC.r));
  vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(b2), s1 = dFdy(b2); vec3 a1 = cross(q1, normal), a0 = cross(normal, q0), tg = a1 * s0.x + a0 * s1.x, bt = a1 * s0.y + a0 * s1.y; float iv = 1. / sqrt(max(max(dot(tg, tg), dot(bt, bt)), 1e-20)); vec2 bn = (tb.gb * 2. - 1.) * mix(.35, 1., smoothstep(22., 6., length(vViewPosition))); normal = normalize(normal + (tg * bn.x + bt * bn.y) * iv); } }`]];
    patch(this.leafMat, [], B); patch(this.woodMat, [], B);
    // 地面：路按 tint 图上色（中间亮、两边潮暗、落叶色块）；土、石加一层细浮雕，斜阳下有手感
    patch(this.named('terrain'), [], [
      ['vec3 c = mix(cg, cs, wP);', 'gAO = max(gAO, .62 * smoothstep(.80, .50, gG.y)); vec3 c = mix(cg, cs, wP);'], // 陡坎不再黑成一个洞
      ['vec3 cb = ramp(', 'cs *= mix(vec3(1.), tin, .92); vec3 cb = ramp('],
      ['diffuseColor.rgb = c;', '{ float hh = mix(mix(g * .35, so, wP), mix(so, pe, .18), wS); vec3 r1 = cross(gy3, gN), r2 = cross(gN, gx3); float dt = dot(gx3, r1); vec3 sg = sign(dt) * (dFdx(hh) * r1 + dFdy(hh) * r2); gN = normalize(abs(dt) * gN - .055 * (1. - max(wR, st)) * smoothstep(26., 6., length(vViewPosition)) * sg); } diffuseColor.rgb = c;'],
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
    vertexShader: 'attribute vec2 aD; varying vec2 vU; varying float vA; uniform vec3 uA; uniform float uT; void main(){ vU = uv; vec3 w = (modelMatrix * vec4(position, 1.)).xyz; vec3 b = (modelMatrix * vec4(position - uA * uv.y * 15., 1.)).xyz; vec3 s = normalize(cross(uA, cameraPosition - w)); w += s * uv.x * aD.x * (1. + .35 * uv.y); vA = aD.y * (.8 + .2 * sin(uT * .35 + position.x)) * smoothstep(6., 15., distance(cameraPosition.xz, b.xz)) * smoothstep(62., 34., distance(cameraPosition.xz, b.xz)); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }',
    fragmentShader: 'varying vec2 vU; varying float vA; void main(){ float e = 1. - vU.x * vU.x; float a = e * e * smoothstep(0., .22, vU.y) * smoothstep(1., .45, vU.y); gl_FragColor = vec4(vec3(1., .68, .26) * a * vA * .34, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const o = new THREE.Mesh(g, m); o.name = 'ch1w_shafts'; o.frustumCulled = false; o.renderOrder = 9; return o;
}

/** 树冠漏光：给树叶的影子开一片片洞。洞的花样按「垂直于阳光的平面」取，上下几层叶子的洞对得齐，光能一路照到地面，形成金色光斑 */
function dapple(w: Ch1World) {
  const a = SUN.clone().normalize(), e1 = new THREE.Vector3(0, 1, 0).cross(a).normalize(), e2 = a.clone().cross(e1);
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { uE1: { value: e1 }, uE2: { value: e2 } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 vcol; varying vec3 vDW; varying float vLf;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 q = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nq = instanceMatrix * q;\n#endif\nvDW = (modelMatrix * q).xyz; vLf = vcol.a; }');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vDW; varying float vLf; uniform vec3 uE1, uE2; float dhs(vec2 p){ p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); } float dvn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(dhs(i), dhs(i + vec2(1., 0.)), f.x), mix(dhs(i + vec2(0., 1.)), dhs(i + vec2(1., 1.)), f.x), f.y); }').replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
  if (vLf > .5 && vDW.y > 2.2) { vec2 p = vec2(dot(vDW, uE1), dot(vDW, uE2)); vec2 q = p + .55 * vec2(sin(p.y * 1.3), sin(p.x * 1.1 + 1.7));
    float n = sin(q.x * 1.55) * sin(q.y * 1.95 + .8) + .55 * sin(q.x * .62 + q.y * .81) + .30 * sin(q.x * 3.3 - q.y * 2.7);
    // 大影子的边和里头再按叶子大小打碎：树荫是一片叶影和一粒粒光点，不是一整块圆斑
    vec2 a = mat2(.86, .51, -.51, .86) * p; float lf = dvn(a * vec2(3.1, 4.3)) * .62 + dvn(a.yx * vec2(8.7, 6.4) + 5.3) * .38; if (n + (lf - .5) * 3.4 > -.04 || dvn(a * vec2(4.3, 5.2) + 11.7) > .70) discard; }`); };
  for (const o of w.group.children) if (/w_(tree[ACDG](_[bc])?|arch)$/.test(o.name)) (o as THREE.Mesh).customDepthMaterial = m;
}

/** 阴影图跟着领队走，这里把取景框按像素格对齐（对着地面不动），走路时叶影的小光点不会一闪一闪。离开第一章还原 */
function snap(sun: THREE.DirectionalLight | undefined, on: boolean) {
  const c = sun?.shadow?.camera as THREE.OrthographicCamera | undefined; if (!sun || !c) return; const H = 26; let dx = 0, dy = 0;
  if (on) { const t = 2 * H / sun.shadow.mapSize.x, p = sun.target.position, d = SX.copy(sun.position).sub(p).normalize(), x = SY.set(0, 1, 0).cross(d).normalize(), r = p.dot(x), y = SZ.copy(d).cross(x), u = p.dot(y); dx = Math.round(r / t) * t - r; dy = Math.round(u / t) * t - u; } else if (c.left === -H && c.top === H) return;
  c.left = -H + dx; c.right = H + dx; c.top = H + dy; c.bottom = -H + dy; c.updateProjectionMatrix();
}
const SX = new THREE.Vector3(), SY = new THREE.Vector3(), SZ = new THREE.Vector3();

/** 瀑布：北岸 x=-21 的豁口里流出来，先平流一小段再落进河里。竖向条纹往下跑、边缘破碎，脚下一团水雾 */
function waterfall(tex: THREE.Texture) {
  const g0 = new THREE.Group(); g0.name = 'ch1w_fall'; const nx = 12, ny = 56, X0 = -21, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  // 两叠：崖口平流一段 → 落到半山的石台（y≈-4.3）→ 再落进河里（y=-11）；台子的位置按地形量出来的
  const prof = (t: number): [number, number, number] => { if (t < .055) return [-80.6 + t / .055 * 3.3, 2.56 - .10 * t / .055, 0]; if (t < .085) { const a = (t - .055) / .03; return [-77.3 + .7 * a, 2.46 - 1.46 * a, .35 * a]; } if (t < .14) return [-76.6 + (t - .085) / .055 * 5.6, .99, 0]; /* 上面一截小溪 → 跌一级 → 水潭 → 崖口 */ if (t < .48) { const a = (t - .14) / .34; return [-71 + 2.1 * a ** .6, .95 - 5.2 * a ** 1.6, a]; } if (t < .56) { const a = (t - .48) / .08; return [-68.9 + .7 * a, -4.25 - .30 * a, .6]; } const b = (t - .56) / .44; return [-68.2 + 2.4 * b ** .6, -4.55 - 6.75 * b ** 1.5, b]; };
  for (let l = 0; l < 2; l++) { const b = pos.length / 3; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, t = j / ny, [z, y, a] = prof(t), w = (2.9 - 1.25 * Math.max(0, 1 - t / .085) ** .5 + .4 * Math.sin(t * 9 + l)) * (1 + t * .62 + .55 * Math.exp(-(((t - .54) * 9) ** 2)) + l * .16);
      pos.push(X0 + (u - .5) * w, y - .10 * Math.abs(u - .5), z + (.28 * Math.sin(u * 9 + l * 2) + l * .3) * a); uv.push(u + l * 2, t); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = b + j * (nx + 1) + i; idx.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const T = { value: 0 }, m = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true }); m.defines = { USE_UV: '' };
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { tWatN: { value: tex }, uT: T }); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tWatN; uniform float uT;').replace('#include <map_fragment>', `
  float ly = step(1.5, vUv.x); float ux = vUv.x - ly * 2., t = vUv.y; vec2 q = vec2(ux + ly * .41, t + ly * .23); vec3 w1 = texture2D(tWatN, vec2(q.x * 2.3 + .1, q.y * .36 - uT * .30)).rgb, w2 = texture2D(tWatN, vec2(q.x * 7.1 + .3, q.y * .52 - uT * .52)).rgb, w3 = texture2D(tWatN, vec2(q.x * .55 + .6, q.y * .16 - uT * .05)).rgb; float s = w1.b * .55 + w2.b * .45;
  // 三股粗细不一的水，中间露出石头；石台那里（t≈.52）和落点摊开成一片白；边缘被碎浪咬得参差不齐
  float k = smoothstep(.10, .24, t), pool = exp(-pow((t - .52) * 13., 2.)), wob = (w3.b - .5) * .10 + .02 * sin(t * 13. + ux * 3.); float sx = ux + wob * k, st = 0.;
  { vec3 c3 = vec3(.10, .47, .90), h3 = vec3(.050, .225, .060) * (1. + .55 * smoothstep(.2, 1., t)); for (int i = 0; i < 3; i++) { float dd = abs(sx - c3[i] - .02 * sin(t * 7. + float(i) * 2.)) / h3[i]; st = max(st, smoothstep(1.12, .55, dd + (w2.b - .5) * .9 * k)); } }
  float full = max(1. - k, pool), body = mix(st, 1., full); float ed = smoothstep(0., .10 + .10 * w2.b, min(ux, 1. - ux));
  float a = body * ed * (.62 + .60 * smoothstep(.30, .55, s)) + (1. - body) * ed * smoothstep(.60, .74, w2.b) * .55 * k; a *= smoothstep(0., .03, t);
  a *= 1. - smoothstep(.80, .97, t + (w2.b - .5) * .30 + (w1.b - .5) * .16); diffuseColor.a = clamp(a, 0., .95); float wh = s + .20 * pool + .16 * smoothstep(.80, 1., t) + .10 * smoothstep(.14, .24, t) * smoothstep(.40, .22, t); diffuseColor.rgb = mix(mix(vec3(.15, .29, .36), vec3(.32, .49, .56), smoothstep(.32, .52, wh)), vec3(.60, .70, .74), smoothstep(.50, .80, wh));`); };
  const f = new THREE.Mesh(g, m); f.renderOrder = 2; g0.add(f);
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d')!, gr = c.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,.8)'); gr.addColorStop(.5, 'rgba(255,255,255,.26)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64);
  const mt = new THREE.CanvasTexture(cv); mt.colorSpace = THREE.SRGBColorSpace; const sm = new THREE.MeshBasicMaterial({ map: mt, color: 0xeaf2ee, transparent: true, opacity: .34, depthWrite: false }); // 水雾：离崖壁远一点、淡一点，不会被崖面切出一道道硬边
  sm.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <project_vertex>', 'vec4 mvPosition = modelViewMatrix * vec4(instanceMatrix[3].xyz, 1.); mvPosition.xy += position.xy * vec2(instanceMatrix[0][0], instanceMatrix[1][1]); gl_Position = projectionMatrix * mvPosition;'); }; // 永远正对镜头；十几团雾一次画完
  const PUFF = [[-1.2, -4.0, -67.5, 1.5], [.9, -3.9, -67.4, 1.7], [-2.0, -10.3, -64.2, 2.0], [-.7, -10.0, -63.8, 2.5], [.8, -10.1, -63.9, 2.4], [2.1, -10.4, -64.3, 1.9], [.1, -9.4, -63.6, 2.9], [-1.5, -10.7, -64.6, 1.2], [.2, -10.7, -64.4, 1.4], [1.6, -10.7, -64.7, 1.1], [0, -4.3, -67.7, 1.2], [-.9, -4.3, -67.8, 1.0], [.9, -4.3, -67.8, 1.05], [-.8, -8.6, -63.4, 3.6], [-1.9, -10.8, -64.9, 1.5], [.9, -10.8, -64.8, 1.6], [2.3, -10.8, -65.0, 1.3], [-.4, -10.9, -64.0, 1.7], [-1.6, -10.2, -65.3, 2.3], [-.5, -10.0, -65.2, 2.6], [.7, -10.1, -65.2, 2.5], [1.8, -10.3, -65.4, 2.2], [-.9, -9.2, -65.6, 2.2], [.5, -9.0, -65.7, 2.3], [2.7, -10.6, -65.8, 1.6], [-2.6, -10.6, -65.7, 1.6]], puff = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), sm, PUFF.length), M4 = new THREE.Matrix4();
  PUFF.forEach(([x, y, z, h], i) => puff.setMatrixAt(i, M4.makeScale(h * 1.7, h, 1).setPosition(X0 + x, y, z))); puff.renderOrder = 3; puff.name = 'ch1w_puff'; g0.add(puff);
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

/** 每半米一格的「晒太阳」图：x -28..28、z -93..37 */
async function loadShade() {
  const im = await new THREE.ImageLoader().loadAsync(CH1_BASE + 'shade.webp'), c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(im, 0, 0); const W = c.width, H = c.height, d = g.getImageData(0, 0, W, H).data;
  const at = (i: number, j: number) => d[(THREE.MathUtils.clamp(j, 0, H - 1) * W + THREE.MathUtils.clamp(i, 0, W - 1)) * 4] / 255;
  return (x: number, z: number) => { const u = (x + 28) * 2 - .5, v = (z + 93) * 2 - .5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b; };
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
  if (f) { f.color.setRGB(.80, .73, .56); f.near = 16; f.far = 170; }
  r.toneMappingExposure = 1.07;
}

/** 要在 main.ts 读默认清单之前调用（buildChapter1 里）：把旧美术清单换成只含玩法道具的那一份 */
export const CH1_BASE = 'models/ch1_env/'; const RETRY = 'qhd_ch1retry';
/** 大石头换过模型：人走得到的那些照新形状补一层碰撞（用远看的简模，每块约 200 面），不然人会走进石头里。旧碰撞还在 */
function rockWalls(w: Ch1World, ph: Physics) {
  const V: number[] = [], I: number[] = [], v = new THREE.Vector3(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  for (const [k, x, y, z, yaw, s] of ROCKS) { const g = (w.group.getObjectByName('ch1w_' + k + '_f') as THREE.Mesh | undefined)?.geometry; if (!g) { console.warn('石头碰撞缺模型', k); continue; } m.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, yaw), new THREE.Vector3(s, s, s)); const p = g.attributes.position, b = V.length / 3; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m); V.push(v.x, v.y, v.z); } for (let i = 0; i < g.index!.count; i++) I.push(b + g.index!.getX(i)); }
  if (I.length) ph.trimesh(new Float32Array(V), new Uint32Array(I));
  ph.box({ x: -9.9, y: 3.5, z: -84.9 }, { x: 1.2, y: 4, z: 7.2 }); // 鹿林左边那堆石头背后的夹缝：从石头顶上掉进去就出不来，填实（从路上看不到）
}
export async function mountCh1World(scene: THREE.Scene, gray: THREE.Object3D, level: Level, ph: Physics) {
  const W = window as any, wait = (ok: () => unknown) => new Promise<void>((done) => { const t = () => (ok() ? done() : setTimeout(t, 150)); t(); });
  const w = new Ch1World(CH1_BASE, { origin: new THREE.Vector3(), water: level.water });
  // 加载进度条：主程序按「至少 150 项」算，新版只有十几项道具，这里补上环境这一份
  const bar = (n: number) => { manifestProgress.done += n; }; manifestProgress.total += 134;
  try {
    const col = loadCollision(CH1_BASE + 'col.wasm').then((c) => { bar(30); return c; }), wat = new THREE.TextureLoader().loadAsync('models/env_common/watn.webp').then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; return t; });
    const zoo = new Ch1Animals(), zooOk = zoo.load(CH1_BASE + 'animals.wasm').then(() => true, (e) => { console.warn('小动物没加载出来，不影响玩', e); return false; });
    if (!(await w.load())) return; bar(60);
    const C = await col; ph.trimesh(C.V, C.I); for (const [x, y, z, r, h] of C.cyl) ph.cylinder({ x, y, z }, r, h * 2); rockWalls(w, ph); level.roam?.open(ph, true); bar(20);
    const fall = waterfall(await wat), pen = pennants(), mossF = mossFlowers(level); dapple(w); w.shafts = lightShafts(); w.group.add(w.shafts, fall.group, pen.o, mossF.o); w.group.name = 'ch1_world';
    await addFall(w, { level: LV, foot: [-21, -64.6, 5.2, 4.2], hide: /^ch1w_fall$/, tint: [1, .97, .90], streams: [ // 瀑布口：通用精修。一宽两窄，中间撞石台
      [[-21, .99, -76.4, 1.9], [-21, .95, -71.2, 2.5], [-20.9, -4.25, -68.9, 2.3], [-20.9, -4.5, -68.2, 2.7], [-20.8, -11, -65.7, 3.3]],
      [[-19.6, .97, -71.9, .7], [-19.45, .95, -71.05, .9], [-19.0, -4.6, -68.5, 1.0], [-18.9, -11, -66.3, 1.9]], [[-22.4, .97, -71.9, .5], [-22.5, .95, -71.05, .6], [-22.7, -4.4, -68.7, .9], [-22.8, -11, -66.1, 1.5]]],
      rocks: [['rockE', -19.75, .72, -71.2, .50, .6], ['pebA', -22.25, .75, -71.25, .42, 2.1], ['rockB', -23.9, -11.4, -65.2, .85, 1.2], ['rockE', -18.0, -11.4, -65.0, .75, 3.3], ['pebB', -20.0, -4.6, -68.0, .5, .4]] });
    { const m = (w.group.getObjectByName('hero_fall_water') as THREE.Mesh | undefined)?.material as THREE.ShaderMaterial | undefined; if (m) { m.fragmentShader = m.fragmentShader.replace('vec3(.040, .135, .175), vec3(.115, .265, .325)', 'vec3(.215, .335, .375), vec3(.265, .400, .440)').replace('vec3(.205, .345, .395), ss(.46', 'vec3(.350, .470, .500), ss(.46').replace('vec3(.40, .50, .535), ss(.78', 'vec3(.52, .60, .62), ss(.78').replace('mix(.52, 1.12, ss(.22', 'mix(.76, 1.10, ss(.22').replace('vec3(.33, .43, .46)', 'vec3(.46, .55, .57)'); m.needsUpdate = true; } } // 本章的瀑布都是远看：水丝间的深蓝提亮，不然像蓝白条纹布
    const bench = buildBench(), wb = level.workbench; wb.gray.forEach((o) => { o.visible = false; }); wb.group.add(bench); const mk = new Mark(w.group), mk2 = new Mark(w.group);
    const spot = new THREE.Mesh(new THREE.RingGeometry(.55, .75, 32), new THREE.MeshBasicMaterial({ color: 0xe2b45a, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); spot.rotation.x = -Math.PI / 2; spot.position.copy(wb.pos).add(new THREE.Vector3(0, .05, 0)); spot.name = 'ch1_bench_ring'; gray.add(spot);
    const live = await zooOk; if (live) w.group.add(zoo.group); const SH = await loadShade().catch(() => null);
    await wait(() => W.__qhd && W.__qhd.manifest); const Q = W.__qhd;
    try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
    bar(24);
    const mount = async () => { await wait(() => Q.game.chapter === 'ch1'); // 已经进了第二章：等回来再换
      applyLook(scene, Q); gray.add(w.group); w.attachWater(); level.water.visible = true;
      // 藤门是玩法道具，模型不换；材质原来按旧灯光配得偏灰，乘亮一点、偏绿一点
      { const done = new Set<THREE.Material>(); level.vine.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(1.15, 1.42, .80)); } } }); }
      { const done = new Set<THREE.Material>(); level.boulder.mesh.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && m.visible && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(.94, 1.09, 1.36)); } } }); } // 巨石原来几乎是黑的，和两边的石头接不上
      { const done = new Set<THREE.Material>(); for (const n of ['env_ch1_winch_v001_0', 'env_ch1_counterweight_v001_0', 'env_ch1_ropeclip_v001_0', 'env_ropeclip_post_0']) scene.getObjectByName(n)?.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (!c || done.has(m)) continue; done.add(m); if (/bronze|flange|ring|eye|binding/.test(o.name)) c.setHex(0xffb443); else if (/rope/.test(o.name)) c.multiplyScalar(1.7); else if (/stone/.test(o.name)) c.multiplyScalar(.86); else c.multiply(new THREE.Color(1.35, 1.18, .95)); } }); } // 三处机关提亮、铜件更亮，和黄土分开
      dress(w, scene, level, new Set([...Object.values(Q.game.actors).map((a: any) => a.root), zoo.group].filter(Boolean)), SUN); level.gate.padVis.forEach((o) => { o.traverse((m) => { m.visible = false; }); });
      level.vine.footprints.forEach((p) => { p.position.y = .07; });
      // 站位光圈：新地面上有草、又是暖黄的土，原来的淡黄圈看不清。抬高一点、加亮，外面套一圈深色细边（颜色、亮暗变化还是游戏自己管）
      gray.traverse((o) => { const r = o as THREE.Mesh, g = r.geometry as THREE.RingGeometry; if (g?.type !== 'RingGeometry' || r.userData.ch1ring) return; const q0 = g.parameters, q = { innerRadius: q0.outerRadius - .11, outerRadius: q0.outerRadius }; r.geometry = new THREE.RingGeometry(q.innerRadius, q.outerRadius, 48); const edge = new THREE.Mesh(new THREE.RingGeometry(q.innerRadius - .055, q.outerRadius + .055, 40), new THREE.MeshBasicMaterial({ color: 0x2b1503, transparent: true, opacity: .34, depthWrite: false })); edge.userData.ch1ring = r.userData.ch1ring = true; edge.position.z = -.012; r.renderOrder = 7; edge.renderOrder = 6; r.position.y += r.name === 'glow' ? .02 : .065;
        const m = r.material as THREE.MeshBasicMaterial; m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= vec3(.78, .70, .52);'); }; r.onBeforeRender = () => { m.opacity = Math.min(1, m.opacity * (r.name === 'glow' ? 1.1 : 1.75)); m.color.lerp(CREAM, .18); }; r.add(edge); });
      // 整章偏暖的调色（最后一道后期）：亮部偏金、暗部偏暖棕。第二章不管这几个数，所以按章节来回换
      const gu = (Q.composer?.passes ?? []).map((p: any) => p.uniforms).find((u: any) => u?.warmDark && u?.gold), g0 = gu && { gold: gu.gold.value.clone(), dark: gu.warmDark.value.clone(), sat: gu.sat.value, con: gu.uContrast.value }; let graded = false;
      let rimL: THREE.DirectionalLight | null = null, rim0 = 0; scene.traverse((o) => { const l = o as THREE.DirectionalLight; if (l.isDirectionalLight && !l.castShadow && l.color.getHex() === 0xffd28a) { rimL = l; rim0 = l.intensity; } }); // 背后那盏勾边灯：这一章不开多重采样，太强的话头发丝上全是一粒粒亮点
      const GG = [1.12, 1.03, .80], GD = [.010, .026, .034], is = (v: THREE.Vector3, w: number[]) => Math.abs(v.x - w[0]) + Math.abs(v.y - w[1]) + Math.abs(v.z - w[2]) < 1e-4;
      // 离开第一章时，只还原「还是第一章设的那个值」：第二章提前备好时会先设好自己的调色，这边晚一帧才收尾，以前整个盖掉，第二章就偏灰（12-28 修）。每帧都看一眼：第二章离开时会把第一章的值放回来，那时也要还原
      const ungrade = () => { if (rimL) { const l = rimL as THREE.DirectionalLight, r = l.intensity / (rim0 * .35); for (const k of [1, .8]) if (Math.abs(r - k) < 1e-3) { l.intensity = rim0 * k; break; } } /* 勾边灯：.8 是第二章进场时给所有灯乘过的 */ if (is(gu.gold.value, GG)) gu.gold.value.copy(g0.gold); if (is(gu.warmDark.value, GD)) { gu.warmDark.value.copy(g0.dark); if (gu.sat.value === 1.03) gu.sat.value = g0.sat; } if (gu.uContrast.value === 1.08) gu.uContrast.value = g0.con; };
      const grade = (on: boolean) => { if (!gu) return; if (on === graded) { if (!on) ungrade(); return; } graded = on; if (on && rimL) (rimL as THREE.DirectionalLight).intensity = rim0 * .35; scene.getObjectByName('life')?.traverse((o: any) => { if (o.isPoints) { o.userData.sz ??= o.material.size; o.material.size = o.userData.sz * (on ? .5 : 1); } }); /* 光点离镜头近的时候比孩子的手还大：这一章缩一半 */ if (on) { gu.gold.value.fromArray(GG); gu.warmDark.value.fromArray(GD); gu.sat.value = 1.03; gu.uContrast.value = 1.08; if (gu.uFx) gu.uFx.value = 1; W.__qhdMsaa = false; } else ungrade(); }; // 离开时不关柔化和多重采样：第二到七章都要开、各自会设，这边晚一帧关会把它们的关掉。边缘柔化用后期那一道（FXAA）。多重采样这一章不开：内存多约 190 MB、软件渲染慢 3 倍多，画面只差几粒边缘毛点（12-26 对比过）
      let toneOff = () => {}; let seen = -1; const old = scene.onBeforeRender;
      scene.onBeforeRender = function (this: unknown, ...a: any[]) { (old as any).apply(scene, a);
        const on = Q.game.chapter === 'ch1'; snap(Q.sun, on); w.group.visible = on; level.water.visible = on; grade(on); if (!on) { toneOff(); return; }
        if (scene.children.length !== seen) { sweep(scene, gray, level, w.group); level.water.visible = true; seen = scene.children.length; } // 有几样是晚一两秒才加进来的
        w.lite = !!W.__qhdLite; if ((a[2] as THREE.PerspectiveCamera).isPerspectiveCamera) w.cull(a[2]);
      } as typeof scene.onBeforeRender;
      // 做钩绳这一段的指路标记：缺材料 → 指材料；材料齐了 → 指木盒；做好了 → 指绳扣
      const guide = (dt: number) => { const G = Q.game, bag = G.bag as string[], fixed = level.ropeclipFix.fixed, on = G.chapter === 'ch1' && !G.cinematic && !W.__qhdPanel, have = bag.includes('hook_rope'), both = bag.includes('iron_hook') && bag.includes('vine_rope'), need = !fixed && (G.stage >= 4 || both), cam = Q.camera.position as THREE.Vector3;
        if (have) mk.set('hookrope', 2.6, 4.75, -49.3); else mk.set('hookrope', wb.group.position.x + .1, 3.95, wb.group.position.z + .1); mk.show = on && !fixed && (need || have);
        const miss = need && !have ? level.pickups.find((k) => !k.taken && k.visible && !bag.includes(k.id)) : undefined; if (miss) mk2.set(miss.id === 'iron_hook' ? 'hook' : 'vine', miss.pos.x, miss.pos.y + 1.25, miss.pos.z); mk2.show = on && !!miss;
        mk.tick(dt, cam); mk2.tick(dt, cam); const a = need && !have ? .34 + Math.sin(fall.T.value * 3) * .10 : 0, sm = spot.material as THREE.MeshBasicMaterial; sm.opacity += (a - sm.opacity) * Math.min(1, dt * 5); spot.visible = sm.opacity > .01; };
      // 站在地上的东西登记脚的位置：地面给它压一块接触暗斑，花草往外让
      const FB = new Map<any, THREE.Object3D[]>(), FV = new THREE.Vector3(), FV2 = new THREE.Vector3(), FT = w.feet, feet = () => { const G = Q.game, cam = Q.camera.position as THREE.Vector3; let n = 0; for (let i = 0; i < 3; i++) { const p = G.actors[G.squad[i]]?.pos; if (p) FT[n].set(p.x, p.y - .02, p.z, .25); else FT[n].set(0, -99, 0, 0); n++; }
        for (let i = 0; i < 3; i++) { const a = G.actors[G.squad[i]]; if (!a?.root) continue; let b = FB.get(a); if (!b || b.length < 2) { b = []; a.root.traverse((o: any) => { if (o.isBone && /(Left|Right)ToeBase$/i.test(o.name)) b!.push(o); }); FB.set(a, b); } for (const o of b) { o.getWorldPosition(FV); if (o.parent) { FV2.setFromMatrixPosition(o.parent.matrixWorld); FV.x += (FV2.x - FV.x) * .42; FV.z += (FV2.z - FV.z) * .42; } FT[n++].set(FV.x, a.pos.y - .02, FV.z, Math.max(.02, .135 - Math.max(0, FV.y - a.pos.y - .10) * .5)); } } // 每只脚底下一小块深的，抬脚就变小
        const b = level.boulder; if ((!b.gone || b.mesh.visible) && n < FT.length && cam.distanceTo(b.mesh.position) < 34) FT[n++].set(b.mesh.position.x, b.mesh.position.y - b.radius, b.mesh.position.z, .72);
        const d = level.deer; if (d.visible && cam.distanceTo(d.position) < 40) { const s = Math.sin(d.rotation.y), c = Math.cos(d.rotation.y); for (const k of [-.55, .55]) if (n < FT.length) FT[n++].set(d.position.x + s * k, d.position.y, d.position.z + c * k, .46); }
        if (live) for (const p of zoo.near(cam)) { if (n >= FT.length) break; FT[n++].set(p.x, p.y, p.z, .15); } while (n < FT.length) FT[n++].w = 0; };
      // 人物的明暗跟着脚下的光走：站进树荫就暗一点、冷一点（shade.webp：每半米一格，离地 0.9 米处晒得到多少太阳，由 tools/envart/ch1/shade.py 算好）
      const TN = new Map<any, { k: number; m: { c: THREE.Color; b: THREE.Color }[] }>(), CS = new THREE.Color(.42, .50, .68), CL = new THREE.Color(1.04, 1.0, .95), CT = new THREE.Color();
      const tone = (dt: number) => { if (!SH) return; for (const id of Object.keys(Q.game.actors)) { const a = Q.game.actors[id]; if (!a?.root?.visible) continue; let t = TN.get(a);
        if (!t || (t.m.length < 2 && a.anim)) { const m: { c: THREE.Color; b: THREE.Color }[] = [], had = new Set(); a.root.traverse((o: any) => { for (const k of ([] as any[]).concat(o.isMesh ? o.material : [])) if (k?.isMeshStandardMaterial && !had.has(k)) { had.add(k); m.push({ c: k.color, b: k.color.clone() }); } }); TN.set(a, t = { k: -1, m }); }
        const p = a.pos, v = SH(p.x, p.z); t.k = t.k < 0 ? v : t.k + (v - t.k) * Math.min(1, dt * 5); CT.copy(CS).lerp(CL, t.k); for (const q of t.m) q.c.copy(q.b).multiply(CT); } };
      toneOff = () => { TN.forEach((t) => t.m.forEach((q) => q.c.copy(q.b))); TN.clear(); };
      level.env = { tick: (dt) => { w.update(dt, SUN, LV); feet(); tone(dt); guide(dt); if (!Q.sun?.castShadow || Q.sun.shadow.map) /* 阴影图还没有时不画倒影，不然显卡报错 */ w.reflectStep(Q.renderer, scene, [...Q.game.squad.map((i: string) => Q.game.actors[i]?.root), zoo.group, w.shafts, fall.group].filter(Boolean)); fall.T.value += dt; pen.T.value += dt; mossF.tick(dt); (w.shafts!.material as THREE.ShaderMaterial).uniforms.uT.value += dt; if (live) zoo.update(dt, Q.camera.position, Q.game.squad.map((id: string) => Q.game.actors[id]?.pos).filter(Boolean)); } };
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
