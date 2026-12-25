// 第三章「星光湖」的环境配置（夜晚）。引擎在 env_world.ts（三章共用），地形、布点、自制道具由 tools/envart/ch3/ 生成。
import * as THREE from 'three';
import { EnvWorld, type EnvCfg, type EnvLight, type WorldOpts } from './env_world1';
import { SLAMPS, WRECK } from './ch3_layout';

type V3 = [number, number, number];
/** 灯笼杆的灯头在杆子旁边 0.52 米、高 1.72 米（和 veg.py 的 lamp() 一致），yaw 和 bake.py 里摆的一样 */
const POLES: [number, number, number][] = [[-1.5, 29.2, 3.0], [-9.2, 22.6, 1.2], [10.4, 23.2, .4], [23.2, 17.6, 2.6], [5.2, 17.0, 1.4], [-18.2, -11.0, 1.6], [10.2, -43.6, 2.6], [11.9, -51.2, .6], [16.0, -61.2, .8], [4.4, -61.6, 2.4]];
const WARM: V3 = [1.55, .80, .30], HOT: V3 = [1.75, .80, .27], TOP: V3 = [1.9, 1.35, .70];
const lit = (x: number, y: number, z: number, r = 7.5, c = WARM, w = 1): EnvLight => ({ p: [x, y, z], r, c, w });
/** 灯的编号：程序按名字改亮度 */
export const L3 = { fire: 0, pierR: 1, pierB: 2, plat: 3, boat: 4, hand: 5, lamp: [6, 7, 8], top: 9, glass: 10, spirit: 11, door: 12, hole: 13, poles: 14, slamp: [24, 25, 26, 27, 28, 29], wreck: 30 }; // poles 十盏：14–23
export const LIGHTS: EnvLight[] = [
  lit(3, .75, 41, 11, HOT, 0), lit(-18.92, 1.58, 13.82, 6.5), lit(15, 1.8, 10.22, 7), lit(-21.1, 1.62, -1.78, 6.5), lit(14, 1.0, 6, 6), lit(0, 1, 40, .05, [.8, .42, .16], .8),
  lit(-4, 2.65, -55, 10, TOP, .9), lit(-3, 2.65, -45, 10, TOP, .9), lit(3, 2.65, -43.8, 10, TOP, .9), lit(8, 16.6, -56, 16, [1.2, .95, .6], 1.5), lit(8, 5.4, -112, 14, [.30, .95, .50], 1.2), lit(-11, .8, -55, 8, [.62, .50, 1.5], 1.0),
  lit(8 + 2.69, 1.8, -56 + 2.24, 7, [2.1, 1.08, .40], 0), lit(8 - 2.64, 1.1, -56 + 2.48, 5, WARM, 0),
  ...POLES.map(([x, z, a]) => lit(x + Math.cos(a) * .52, 1.72, z - Math.sin(a) * .52)),
  ...SLAMPS.map(([x, z]) => lit(x, .82, z, 6.2, [.98, .47, .16])), lit(WRECK[0], -.2, WRECK[1], 6.5, [.16, .85, .95], 1.0), // 支线：小路灯（点了才亮）、沉船边的小鱼群
];
const own = (max: number, r: number, shadow = true) => ({ max, r, shadow, kind: 'wood' as const });
const CFG: EnvCfg = {
  id: 'ch3', map: { x0: -112, z0: -128, span: 224 }, level: -.35, models: true, water: {}, hills: { x: 2, z: -42, dense: 99 },
  night: { dim: .16, lamp: 4.6, calm: .62, glint: .33, leaf: [.40, .50, .84], wood: [.86, .90, 1] }, lights: LIGHTS,
  look: {
    ambSky: [.155, .245, .43], ambGround: [.085, .115, .135], sun: [.50, .66, .95],
    grass: [[.026, .078, .060], [.066, .175, .112], [.150, .300, .185]], soil: [[.085, .062, .050], [.245, .185, .135], [.44, .36, .27]], gravel: [[.10, .095, .085], [.29, .28, .26], [.56, .56, .52]], rock: [[.060, .070, .086], [.215, .235, .262], [.44, .47, .50]],
    waterShallow: [.035, .125, .165], waterDeep: [.006, .030, .070], reflect: [[.105, .185, .300], [.022, .055, .150]],
    sky: [[.115, .200, .315], [.036, .082, .195], [.010, .024, .082]], cloud: [[.030, .055, .115], [.150, .205, .320]], cloudAmount: .55,
    hills: [[.055, .100, .175], [.034, .068, .110], [.016, .040, .050]], haze: [.090, .165, .265],
  },
  lod: { fern3: { near: ['fern3'], max: 48, r: .9, kind: 'leaf' }, ...Object.fromEntries(([['pierR', 90, 4], ['pierB', 90, 4], ['plat', 90, 2.6], ['fireW', 60, 1.2], ['pumpB', 90, 1.8], ['table3', 70, 1.4], ['bench3', 70, 2.8], ['lamp3', 140, 2.2], ['hook', 60, .8], ['stone3', 110, 1.2], ['slamp', 90, .9], ['flag3', 90, 1.4], ['wreck3', 200, 6]] as const).map(([k, m, r]) => [k, { near: [k], ...own(m, r) }]).concat([['tower3', { near: ['tower3'], ...own(900, 12) }], ['glass', { near: ['glass'], ...own(900, 7, false) }]] as never)) } as EnvCfg['lod'],
};
/** 本章自制道具的石头、铜、铸铁原来是纯色块：这里按颜色格加石纹、裂缝、青苔、铜锈和高光 */
const STONE_HEAD = `
float dh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float dn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(dh(i), dh(i + vec2(1., 0.)), f.x), mix(dh(i + vec2(0., 1.)), dh(i + vec2(1., 1.)), f.x), f.y); }
float d3(vec3 p, vec3 w) { return dot(vec3(dn(p.yz), dn(p.zx + 5.), dn(p.xy + 11.)), w); }
`;
const STONE_BODY = `
  int sid = vMapUv.x > .75 && vMapUv.y > .968 ? int(floor((vMapUv.x * 2048. - 1536.) / 32.)) + 16 * int(floor((1. - vMapUv.y) * 64.)) : -1; float metal = 0.; vec3 wNd = inverseTransformDirection(normal, viewMatrix);
  if (sid == 11 || sid == 4 || sid == 15) { vec3 w = pow(abs(wNd), vec3(3.)); w /= w.x + w.y + w.z; float a = d3(vWP * 1.7, w), b = d3(vWP * 6.5 + 3., w), c = d3(vWP * 23., w), ck = d3(vWP * 2.6 + 9., w);
    float crack = smoothstep(.030, .0, abs(ck - .5)) * smoothstep(.35, .6, a), pit = smoothstep(.30, .16, b) * .5; vec3 tone = mix(vec3(1.0, 1.05, 1.15), vec3(1.30, 1.21, 1.08), a); diffuseColor.rgb *= tone * (.62 + .50 * a) * (.74 + .46 * b) * (.86 + .26 * c) * (1. - .55 * crack) * (1. - .45 * pit);
    { float g = d3(vWP * 58., w), g2 = d3(vWP * 11. + 21., w); diffuseColor.rgb *= (.76 + .46 * g) * (1. - .42 * smoothstep(.045, .0, abs(g2 - .5))); } float ms = smoothstep(.60, .74, a * .50 + b * .24 + c * .10 + wNd.y * .16 - clamp(vWP.y - .3, 0., 2.5) * .07 + .06); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.085, .135, .045) * (.6 + .9 * c), ms * .80);
    float h = a * .5 + b * .32 + c * .12 - crack * .35 - pit * .25; vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px); float dt = dot(px, r1); vec3 gr = sign(dt) * (dFdx(h) * r1 + dFdy(h) * r2); normal = normalize(abs(dt) * normal - clamp(gr, -abs(dt) * 1.4, abs(dt) * 1.4) * .10); }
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
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); }
  /** 改一盏灯：亮度倍数 k，位置可选 */
  setLight(i: number, k: number, p?: V3) { const l = this.lights[i]; if (!l) return; l.k = k; if (p) l.p = p; }
  /** 某个位置被灯照得多亮（线性颜色），给人物用的环境光跟着走 */
  warmAt(x: number, z: number, out: THREE.Color) {
    out.setRGB(0, 0, 0); for (const l of this.lights) { if (l.k <= 0 || l.r < 1) continue; const d2 = (l.p[0] - x) ** 2 + (l.p[1] - 1) ** 2 + (l.p[2] - z) ** 2, q = d2 / (l.r * l.r); if (q >= 1) continue; const a = (1 - q) * (1 - q) / (1 + q * 7) * l.k; out.r += l.c[0] * a; out.g += l.c[1] * a; out.b += l.c[2] * a; } return out;
  }
}
