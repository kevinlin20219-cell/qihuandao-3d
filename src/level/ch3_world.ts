// 第三章「星光湖」的环境配置（夜晚）。引擎在 env_world.ts（三章共用），地形、布点、自制道具由 tools/envart/ch3/ 生成。
import { addGrass } from './hero_grass';
import { addWillow } from './hero_willow';
import { addSakura } from './hero_sakura';
import { addGround } from './hero_ground';
import { addFoam } from './hero_water';
import * as THREE from 'three';
import { Ch3Props } from './ch3_props';
import { EnvWorld, type EnvCfg, type EnvLight, type WorldOpts } from './env_world3';
import { SLAMPS, WRECK } from './ch3_layout';

type V3 = [number, number, number];
/** 灯笼杆的灯头在杆子旁边 0.52 米、高 1.72 米（和 veg.py 的 lamp() 一致），yaw 和 bake.py 里摆的一样 */
const POLES: [number, number, number][] = [[-1.5, 29.2, 3.0], [-9.2, 22.6, 1.2], [10.4, 23.2, .4], [23.2, 17.6, 2.6], [5.2, 17.0, 1.4], [-18.2, -11.0, 1.6], [12.7, -45.2, 2.9], [11.9, -51.2, .6], [16.0, -61.2, .8], [4.4, -61.6, 2.4]];
const WARM: V3 = [2.05, 1.06, .40], HOT: V3 = [1.75, .80, .27], TOP: V3 = [1.9, 1.35, .70];
const lit = (x: number, y: number, z: number, r = 8.6, c = WARM, w = 1): EnvLight => ({ p: [x, y, z], r, c, w });
/** 灯的编号：程序按名字改亮度 */
export const L3 = { fire: 0, pierR: 1, pierB: 2, plat: 3, boat: 4, hand: 5, lamp: [6, 7, 8], top: 9, glass: 10, spirit: 11, door: 12, hole: 13, poles: 14, slamp: [24, 25, 26, 27, 28, 29], wreck: 30 }; // poles 十盏：14–23
export const LIGHTS: EnvLight[] = [
  lit(3, .75, 41, 11, HOT, 0), lit(-18.92, 1.58, 13.82, 6.5), lit(15, 1.8, 10.22, 7), lit(-21.1, 1.62, -1.78, 6.5), lit(14, 1.0, 6, 6), lit(0, 1, 40, .05, [.8, .42, .16], .8),
  lit(-4, 2.65, -55, 10, TOP, .9), lit(-3, 2.65, -45, 10, TOP, .9), lit(3, 2.65, -43.8, 10, TOP, .9), lit(8, 16.6, -56, 16, [1.2, .95, .6], 1.5), lit(8, 5.4, -112, 14, [.30, .95, .50], 1.2), lit(-11, .8, -55, 8, [.62, .50, 1.5], 1.0),
  lit(8 + 2.69, 1.8, -56 + 2.24, 7, [2.1, 1.08, .40], 0), lit(8 - 2.64, 1.1, -56 + 2.48, 5, WARM, 0),
  ...POLES.map(([x, z, a]) => lit(x + Math.cos(a) * .52, 1.72, z - Math.sin(a) * .52)),
  ...SLAMPS.map(([x, z]) => lit(x, .82, z, 6.2, [.98, .47, .16])), lit(WRECK[0], -.2, WRECK[1], 6.5, [.16, .85, .95], 1.0), // 支线：小路灯（点了才亮）、沉船边的小鱼群
];
const BK = ['A', 'C', 'E'].map((c) => 'block' + c), SK = ['A', 'C'].map((c) => 'slab' + c);
const own = (max: number, r: number, shadow = true) => ({ max, r, shadow, kind: 'wood' as const });
const CFG: EnvCfg = {
  id: 'ch3', map: { x0: -112, z0: -128, span: 224 }, level: -.35, models: true, water: { probes: [[14, .1, 2], [-12, .1, 1], [3, .1, -30], [8, .1, -80]] }, hills: { x: 2, z: -42, dense: 99 },
  turf: '.55',
  night: { dim: .16, lamp: 3.3, calm: .62, glint: .25, leaf: [.40, .50, .84], wood: [.86, .90, 1] }, lights: LIGHTS,
  look: {
    ambSky: [.155, .245, .43], ambGround: [.085, .115, .135], sun: [.50, .66, .95],
    grass: [[.026, .078, .060], [.066, .175, .112], [.150, .300, .185]], soil: [[.080, .064, .054], [.226, .184, .144], [.42, .358, .285]], gravel: [[.10, .095, .085], [.29, .28, .26], [.56, .56, .52]], rock: [[.105, .120, .148], [.225, .245, .275], [.44, .47, .50]],
    waterShallow: [.035, .125, .165], waterDeep: [.006, .030, .070], reflect: [[.105, .185, .300], [.022, .055, .150]],
    sky: [[.115, .200, .315], [.036, .082, .195], [.010, .024, .082]], cloud: [[.056, .095, .180], [.140, .195, .310]], cloudAmount: .55,
    hills: [[.088, .148, .245], [.076, .130, .218], [.062, .108, .182]], haze: [.092, .158, .250],
  },
  lod: {
    // 通用精修的岩壁、石头、阔叶树、针叶树、灌木：tools/envart/ch3/hero3.py 摆的
    ...Object.fromEntries(['talusA', 'talusAx', ...['A', 'B', 'C', 'D', 'E'].flatMap((c) => ['wall' + c, 'wall' + c + 'x'])].map((k) => [k, { near: [k], far: [k + '_f'], lod: k.startsWith('wall') ? 26 : 20, max: 300, r: k.startsWith('wall') ? 9 : 4, kind: 'hero' as const }])),
    ...Object.fromEntries(['rockB', 'rockC', 'rockD', 'rockG', 'rockE', 'rockF'].map((k) => [k, { near: [k], far: [k + '_f'], lod: 15, max: 260, shadow: true, r: 1.5, kind: 'hero' as const }])),
    ...Object.fromEntries(['pebA', 'pebB', 'pebC'].map((k) => [k, { near: [k], far: [k + '_f'], lod: 18, max: 150, shadow: true, r: 1.5, kind: 'hero' as const }])),
    oak: { near: ['treeA', 'treeA_b', 'treeA_c'], far: ['treeAF', 'treeA_bF', 'treeA_cF'], lod: 34, max: 400, shadow: true, r: 6.5, kind: 'hleaf' }, oakF: { near: ['treeAF', 'treeDF', 'treeA_bF', 'treeD_bF', 'treeA_cF'], max: 400, r: 7, kind: 'hleaf' },
    ...Object.fromEntries(['vineA', 'vineB', 'vineC'].map((k) => [k, { near: [k], far: [k + 'F'], lod: 30, max: 200, r: 3, kind: 'hlow' as const }])),
    grass: { near: ['grass', 'grass_b'], far: ['grassF', 'grass_bF'], lod: 9, max: 44, r: .4, kind: 'grass' }, grassT: { near: ['grassT'], far: ['grassTF'], lod: 11, max: 52, r: .8, kind: 'grass' },
    willow: { near: ['willowA', 'willowB'], far: ['willowAF', 'willowBF'], lod: 30, max: 170, shadow: true, r: 5.5, kind: 'hshr' }, lily: { near: ['lilyA', 'lilyB'], max: 70, r: 1, kind: 'hlow' },
    reed: { near: ['reed', 'reed_b', 'reed_c'], far: ['reedF'], lod: 21, max: 95, shadow: true, r: 1.6, kind: 'leaf' }, slab: { near: SK, far: SK.map((c) => c + '_f'), lod: 30, max: 260, r: 3, kind: 'rock' }, block: { near: BK, far: BK.map((c) => c + '_f'), lod: 27, max: 260, r: 1.7, kind: 'rock' }, /* 崖壁都在 14 米外：不投影子，省绘制 */ pine: { near: ['firA', 'firA_b', 'pinA'], far: ['firAF', 'firA_bF', 'pinAF'], lod: 34, max: 400, r: 6.5, kind: 'hpine' }, pineF: { near: ['firAF', 'firA_bF', 'firAF', 'pinAF'], max: 400, r: 7, kind: 'hpine' }, fern3: { near: ['fernA', 'fernA_b'], far: ['fernAF', 'fernA_bF'], lod: 13, max: 38, r: 1, kind: 'hlow' }, bushA: { near: ['shrA', 'shrA_b', 'shrC'], far: ['shrAF', 'shrA_bF', 'shrCF'], lod: 20, max: 95, shadow: true, r: 1.6, kind: 'hshr' }, bushB: { near: ['shrBf', 'shrB'], far: ['shrBfF', 'shrBF'], lod: 18, max: 95, shadow: true, r: 1.2, kind: 'hlow' }, weed: { near: ['weed', 'weed_b'], max: 20, r: .4, kind: 'grass' }, litter: { near: ['litter', 'litter_b'], max: 24, r: .8, kind: 'wood' }, scree: { near: ['scree', 'scree_b'], max: 20, r: .6, kind: 'rock' }, ...Object.fromEntries(([['pierR', 90, 4], ['pierB', 90, 4], ['plat', 90, 2.6], ['fireW', 60, 1.2], ['lampN', 110, 1.5], ['pumpB', 90, 1.8], ['table3', 70, 1.4], ['bench3', 70, 2.8], ['lamp3', 140, 2.2], ['hook', 60, .8], ['stone3', 110, 1.2], ['slamp', 90, .9], ['flag3', 90, 1.4], ['wreck3', 200, 6]] as const).map(([k, m, r]) => [k, { near: [k], ...own(m, r) }]).concat([['tower3', { near: ['tower3'], ...own(900, 12) }], ['glass', { near: ['glass'], ...own(900, 7, false) }]] as never)) } as EnvCfg['lod'],
};
/** 本章自制道具的石头、铜、铸铁原来是纯色块：这里按颜色格加石纹、裂缝、青苔、铜锈和高光 */
const STONE_HEAD = `
float dh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float dn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(dh(i), dh(i + vec2(1., 0.)), f.x), mix(dh(i + vec2(0., 1.)), dh(i + vec2(1., 1.)), f.x), f.y); }
float d3(vec3 p, vec3 w) { return dot(vec3(dn(p.yz), dn(p.zx + 5.), dn(p.xy + 11.)), w); }
`;
const STONE_BODY = `
  if (vC.b > .9) { float dh2 = distance(vWP.xz, vec2(8., -112.)), wn = dn(vWP.xy * 2.3 + vWP.z) * .6 + dn(vWP.zy * 5.1 + vWP.x) * .4; if (dh2 < 6.) { float a2 = atan(vWP.z + 112., vWP.x - 8.) * 5.3, h2_ = vWP.y - 3.8; float lf = dn(vec2(a2 * 1.3, 3.)) * 2.3 + dn(vec2(a2 * 4.7, h2_ * 2.6)) * 1.5 - h2_ * .95; diffuseColor.rgb *= mix(vec3(1.12, 1.02, .86), vec3(.20, .34, .16), smoothstep(.62, 1.05, lf)) * (.82 + .30 * wn); } else if (abs(vWP.x - 8.) < .9 && vWP.z > -53.3 && vWP.y > .7 && vWP.y < 2.) { float yy = (vWP.y - .84) / 1.02, xx = (vWP.x - 8.) / .62; float sf = smoothstep(.20, .16, abs(yy - .30)) * smoothstep(.95, .85, abs(xx + .1)) * step(.42, dn(vec2(xx * 7., 1.))) * step(yy, .30 + .16 * dn(vec2(xx * 9., 5.))); diffuseColor.rgb *= mix(vec3(.62, .52, .40), vec3(1.10, 1.03, .92), smoothstep(-.1, .75, yy)) * (.84 + .28 * wn) * (1. - .42 * sf) * (1. - .28 * smoothstep(.55, 1., abs(xx))); } }
  int sid = vMapUv.x > .75 && vMapUv.y > .968 ? int(floor((vMapUv.x * 2048. - 1536.) / 32.)) + 16 * int(floor((1. - vMapUv.y) * 64.)) : -1; float metal = 0.; vec3 wNd = inverseTransformDirection(normal, viewMatrix);
  if (sid == 4) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.200, .188, .172), .78); if (sid == 11 || sid == 4 || sid == 15) { vec3 w = pow(abs(wNd), vec3(3.)); w /= w.x + w.y + w.z; float a = d3(vWP * 1.7, w), b = d3(vWP * 6.5 + 3., w), c = d3(vWP * 23., w), ck = d3(vWP * 2.6 + 9., w);
    float crack = 0. * ck, pit = smoothstep(.30, .16, b) * .5; vec3 tone = mix(vec3(1.0, 1.05, 1.15), vec3(1.30, 1.21, 1.08), a); diffuseColor.rgb *= tone * (.62 + .50 * a) * (.74 + .46 * b) * (.86 + .26 * c) * (1. - .55 * crack) * (1. - .45 * pit);
    { float g = d3(vWP * 58., w), g2 = d3(vWP * 11. + 21., w); diffuseColor.rgb *= (.76 + .46 * g) * (.88 + .24 * g2); } float ms = smoothstep(.60, .74, a * .50 + b * .24 + c * .10 + wNd.y * .16 - clamp(vWP.y - .3, 0., 2.5) * .07 + .06); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.085, .135, .045) * (.6 + .9 * c), ms * .80);
    if (sid == 11 && vWP.y > -.4 && vWP.y < 2.2 && distance(vWP.xz, vec2(11., -65.9)) < 1.1) { /* 点灯人的立石：大块敲出来的平面，棱上磨白，面上有凿点，脚下发湿 */ vec3 tx = vec3(.939, 0., .343); vec2 p0 = vec2(dot(vWP - vec3(11., 0., -65.9), tx), vWP.y) * vec2(2.5, 2.2) + vec2(3.3, 1.7) + (vec2(b, a) - .5) * .46 + (vec2(c, d3(vWP * 14. + 17., w)) - .5) * .15, ip = floor(p0), id0 = ip; float d1 = 9., d2 = 9.; vec2 cc = vec2(0.); for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) { vec2 o = ip + vec2(float(x), float(y)), q = o + .15 + .7 * vec2(dh(o), dh(o + 31.7)) - p0; float d = dot(q, q); if (d < d1) { d2 = d1; d1 = d; id0 = o; cc = q; } else d2 = min(d2, d); } float eg = sqrt(d2) - sqrt(d1), pk = smoothstep(.62, .80, dn(vWP.xy * 26. + vWP.z * 19.)); vec2 tl = vec2(dh(id0 + 5.), dh(id0 + 13.)) - .5; wNd = normalize(wNd + tx * tl.x * .74 + vec3(0., tl.y * .70, 0.)); normal = normalize((viewMatrix * vec4(wNd, 0.)).xyz); diffuseColor.rgb *= vec3(.94, .99, 1.08) * (.80 + .30 * dh(id0 + 21.)) * (1. + .34 * tl.y - .24 * tl.x) * mix(1., mix(.52, 1., smoothstep(.0, .05, eg)) * mix(1.16, 1., smoothstep(.05, .13, eg)), smoothstep(.40, .62, b * .55 + a * .45)) /* 只有几段裂开，不是满石头的直缝 */ * (1. - .28 * pk) * mix(.36, 1., smoothstep(-.10, .12, vWP.y + (b - .5) * .22)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.50, .60, .68), smoothstep(.075, .0, abs(vWP.y + .325 - (c - .5) * .07)) * .60); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.070, .120, .050) * (.6 + .9 * c), smoothstep(.50, .66, b * .6 + a * .3 - vWP.y * .22 + .12) * .75); }
    float h = a * .5 + b * .32 + c * .12 - crack * .35 - pit * .25; vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float dt = dot(px, r1); vec3 gr = sign(dt) * (dFdx(h) * r1 + dFdy(h) * r2); normal = normalize(abs(dt) * normal - clamp(gr, -abs(dt) * 1.4, abs(dt) * 1.4) * .10); }
  else if ((sid == 0 || sid == 1) && vWP.y > .9 && vWP.y < 15.4 && length(vWP.xz - vec2(8., -56.)) < 3.1) { /* 灯塔塔身：砖缝、剥落露砖、雨水痕、脚下的青苔 */
    vec2 td = vWP.xz - vec2(8., -56.); float an = atan(td.y, td.x), hh = vWP.y, row = floor(hh / .37); vec2 bq = vec2(an / 6.2831853 * 20. + mod(row, 2.) * .5, hh / .37), bf = abs(fract(bq) - .5), id = floor(bq); float fw = clamp(length(vViewPosition) / 26., 0., 1.);
    float jo = smoothstep(.5, .5 - .045, bf.x) * smoothstep(.5, .5 - .085, bf.y); jo = mix(jo, .86, fw); float n1 = dn(vec2(an * 5., hh * 1.1)), n2 = dn(vec2(an * 17., hh * 4.)), n3 = dn(vec2(an * 60., hh * 22.)), bd = fract((hh - 1.) / 2.2);
    float b1 = (dn(vec2(an * 1.9 + 8.6, hh * .42 + 4.3)) - .60) * .30; /* 掉漆一大片一大片地聚着，别处几乎没有 */ float bare = smoothstep(.690, .715, n1 * .62 + n2 * .28 + dh(id) * .10 + .10 * smoothstep(.80, 1., abs(bd * 2. - 1.)) + b1) * (hh < 12. ? 1. : .4), coat = smoothstep(.652, .662, n1 * .62 + n2 * .28 + dh(id) * .04 + n3 * .05 + .10 * smoothstep(.80, 1., abs(bd * 2. - 1.)) + b1) * (hh < 12. ? 1. : .4); vec3 pt = sid == 0 ? vec3(.330, .046, .038) : vec3(.500, .490, .465); pt *= (.80 + .26 * n1 + .16 * n2) * mix(.72, 1., jo) * (.92 + .16 * dh(id + 7.));
    vec3 br = mix(vec3(.200, .110, .080), vec3(.300, .185, .130), dh(id + 3.)) * mix(.38, 1., jo) * (.75 + .5 * n3); vec3 tc = mix(pt, (sid == 0 ? vec3(.225, .190, .160) : vec3(.330, .300, .255)) * (.70 + .30 * n2 + .32 * n3), coat * .90); tc *= 1. - .38 * smoothstep(.0, .5, coat) * smoothstep(1., .5, coat); tc = mix(tc, br, bare * .94); /* 漆、灰泥、砖三层，边上看得出厚度 */ float stk = smoothstep(.50, .82, dn(vec2(an * 24., hh * .32))) * smoothstep(.05, .95, bd); tc *= 1. - .42 * stk; tc *= 1. - .34 * smoothstep(.90, 1., bd) - .16 * smoothstep(.08, .0, bd); tc = mix(tc, vec3(.085, .115, .060) * (.6 + .8 * n2), smoothstep(3.1, 1.0, hh + n1 * 1.2) * .62 * (.4 + .6 * n2)); tc *= mix(1., .50, smoothstep(13.0, 14.5, hh)); diffuseColor.rgb = tc;
    { float h = jo * (.35 + .5 * bare) - bare * .35 - coat * .45 + n3 * .10; vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float dt = dot(px, r1); vec3 gr = sign(dt) * (dFdx(h) * r1 + dFdy(h) * r2); normal = normalize(abs(dt) * normal - clamp(gr, -abs(dt) * 1.2, abs(dt) * 1.2) * .055 * (1. - fw)); } }
  else if (sid == 0 || sid == 1) { vec3 w = pow(abs(wNd), vec3(3.)); w /= w.x + w.y + w.z; float a = d3(vWP * vec3(1.6, .35, 1.6), w), b = d3(vWP * 5., w), c = d3(vWP * vec3(9., 1.1, 9.), w); diffuseColor.rgb *= (.78 + .30 * a) * (.88 + .20 * b) * mix(1., .80 + .30 * c, .55); }
  else if (sid == 10 || sid == 5 || sid == 9) { vec3 w = pow(abs(wNd), vec3(3.)); w /= w.x + w.y + w.z; float a = d3(vWP * 5., w), b = d3(vWP * 19., w); metal = sid == 9 ? .35 : 1.; if (sid == 10) { diffuseColor.rgb = mix(vec3(.30, .155, .038), vec3(.52, .30, .080), a) * (.70 + .5 * b); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.10, .30, .23), smoothstep(.60, .78, a * .7 + b * .3) * .75); } else if (sid == 5) { diffuseColor.rgb = mix(vec3(.030, .085, .060), vec3(.075, .165, .095), a) * (.7 + .5 * b); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.20, .085, .035), smoothstep(.62, .76, b * .5 + a * .5) * .7); metal *= smoothstep(-.6, .2, 1. - a); } }
`;
export class Ch3World extends EnvWorld {
  /** 在编译之前调一次 */
  detail() {
    const m = (this as unknown as { woodMat: THREE.MeshLambertMaterial | null }).woodMat; if (!m) return; const old = m.onBeforeCompile.bind(m), N = 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;';
    m.onBeforeCompile = (s, r) => { old(s, r); if (!s.fragmentShader.includes(N)) return; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + STONE_HEAD).replace(N, N + STONE_BODY).replace('#include <opaque_fragment>', `  if (metal > 0.) { vec3 V = normalize(vViewPosition), sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float sp = pow(max(dot(normal, normalize(V + sv)), 0.), 42.), fr = pow(1. - max(dot(normal, V), 0.), 3.); vec3 R = inverseTransformDirection(reflect(-V, normal), viewMatrix); vec3 q = lamps(vWP + R * .4, R); outgoingLight += (uSunC * sp * .55 + vec3(.10, .17, .30) * fr * .8 + q * q * .16) * mix(vec3(1.), diffuseColor.rgb * 2.2, .6) * metal; }
#include <opaque_fragment>`); };
    m.customProgramCacheKey = () => 'ch3_detail'; m.needsUpdate = true;
  }
  readonly props = new Ch3Props(); private at: string;
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); this.at = base; }
  dispose() { this.props.dispose(); super.dispose(); }
  async load() { const ok = await super.load(); if (ok) { addGrass(this, { top: .16 }); await addWillow(this, { tint: [1.12, 1.16, 1.62] }); } if (ok) await addSakura(this, { kinds: ['F', 'H', 'A'], tint: [.60, .70, .66], amb: 1.05, tweak: (t, i) => { if (!i) { t.yaw = 3.7; t.s = 1.05; } else t.s *= i === 1 ? .98 : 1.1; } }); if (ok) { await addGround(this, { relief: 1.05, gravel: .4 }); await addFoam(this, { tint: [.62, .72, .86], shore: .85 }); await this.props.load(this, this.at + 'props3.webp'); } return ok; } // 樱花：通用精修，月光下的灰粉色；小岛那棵别再放大，会挡住水母。最西边那棵挂着「岛之碎片」：这个朝向和大小，碎片紧挨着枝条、从草地上看不被花挡住，不要改
  /** 自制模型的几何体（给倒影用） */
  geo(name: string) { return (this as unknown as { geoMap: Map<string, THREE.BufferGeometry> }).geoMap.get(name) ?? null; }
  /** 改一盏灯：亮度倍数 k，位置可选 */
  setLight(i: number, k: number, p?: V3) { const l = this.lights[i]; if (!l) return; l.k = k; if (p) l.p = p; }
  /** 某个位置被灯照得多亮（线性颜色），给人物用的环境光跟着走 */
  warmAt(x: number, z: number, out: THREE.Color) {
    out.setRGB(0, 0, 0); for (const l of this.lights) { if (l.k <= 0 || l.r < 1) continue; const d2 = (l.p[0] - x) ** 2 + (l.p[1] - 1) ** 2 + (l.p[2] - z) ** 2, q = d2 / (l.r * l.r); if (q >= 1) continue; const a = (1 - q) * (1 - q) / (1 + q * 7) * l.k; out.r += l.c[0] * a; out.g += l.c[1] * a; out.b += l.c[2] * a; } return out;
  }
}
