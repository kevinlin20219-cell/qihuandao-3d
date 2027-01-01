// 第一章专用的环境引擎：从通用引擎 env_world.ts（dev 989c10a，v131）固定下来的一份（12-26）。
// 为什么单独留：第一章是金色斜阳的森林，颜色、远山、石头都要自己调；通用引擎以后再改，不会影响第一章的画面。
// 贴图和模型：第一章自己的都在 models/ch1_env/（common.wasm 里是从共用模型拷来的那些），共用目录只用 det1、watn 两张没变过的图。
import * as THREE from 'three';
import { roundMush } from './env_mush';
import { HERO_TEX, heroRockFrag } from './hero_rock';
import { HERO_BARK, HERO_LEAF, HERO_LOW, HERO_PINE, LEAF_GOLD, LEAF_GREEN, LEAF_LOW, LEAF_PINE, LEAF_SHRUB, heroLeafFrag, type LeafLook } from './hero_leaf';

/** 本章斜阳金黄，通用灌木直接用会又黄又亮：压一档；小白花也压暗，不然会冒光晕 */
const CH1_GREEN: LeafLook = { ...LEAF_GREEN, vary: [.30, .09, .02] }, CH1_TONES: LeafLook['tones'] = [[.52, .64, .84], [.84, .90, 1.0], [1.04, 1.02, .88]], CH1_LOW: LeafLook = { ...LEAF_LOW, mid: [.052, .108, .021], light: [.088, .150, .034], bloom: [.44, .35, .39], tones: CH1_TONES }, CH1_SHRUB: LeafLook = { ...LEAF_SHRUB, dark: [.020, .054, .016], mid: [.040, .092, .021], light: [.074, .134, .035], tones: CH1_TONES }; // 灌木是陪衬：深的多、亮的少，不抢桌子和鸟窝
type U = Record<string, { value: unknown }>;
type V3 = [number, number, number];
export interface WorldOpts { origin: THREE.Vector3; water?: THREE.Mesh; foam?: THREE.Vector3[]; path?: THREE.Vector2[] }
type LodDef = { near: string[]; far?: string[]; lod?: number; max: number; shadow?: boolean; r: number; kind: 'leaf' | 'grass' | 'rock' | 'wood' | 'reef' | 'hero' | 'hstep' | 'hleaf' | 'hgold' | 'hpine' | 'hlow' | 'hshr'; mid?: string[]; midAt?: number };
/** 颜色全是线性空间 0..1。不写的项用第二章白天的颜色 */
export interface EnvLook {
  ambSky: V3; ambGround: V3; sun: V3;                         // 环境光（天 / 地）、太阳
  grass: [V3, V3, V3]; soil: [V3, V3, V3]; gravel: [V3, V3, V3]; rock: [V3, V3, V3];  // 暗 / 中 / 亮
  waterShallow: V3; waterDeep: V3; reflect: [V3, V3];          // 浅水、深水、倒影（天边 / 天顶）
  sky: [V3, V3, V3]; cloud: [V3, V3]; cloudAmount: number;     // 天边 / 中 / 顶；云（背光 / 受光）；云量 0..1
  haze: V3;                                                    // 山脚的雾色
}
export interface EnvCfg {
  id: string;                                                  // 名字前缀，各章不能重复（着色器缓存也按它分）
  map: { x0: number; z0: number; span: number };               // 地形图范围（和 tools/envart 里一致）
  level: number;                                               // 平常水位
  look?: Partial<EnvLook>;
  /** 水面。stones：踏石水沫带（z=中心线，half=半宽，n=foam 里前几个点是踏石）；lane：木筏航线从哪个 z 开始；boil：瀑布脚下的白沫 */
  /** 哪里的陡坡是土坎（GLSL，lp = 本章坐标，1 = 土）；不写就全是岩石 */
  earth?: string;
  /** 陡坡上也长草的地方（GLSL，0..1，lp = 离章节原点的 x、z） */ turf?: string;
  water?: { /** 立在水里的东西脚下一圈白沫：x、z、半宽、半长、水面高度 */ rings?: ([number, number, number] | [number, number, number, number, number])[]; lane?: { from: number }; stones?: { z: number; half: number; n: number; restFrom: number }; boil?: { z: number; at: [number, number] }; pools?: { x: number; y: number; z: number; w: number; d: number }[]; upstream?: boolean;
    /** 倒影拍摄点（最多 4 个，本地坐标）：加载完在这些位置各拍一圈环境，水面按位置混着反射；不写就用算出来的天光 */ probes?: V3[] };
  butterflies?: [number, number][]; fish?: [number, number, number, number][];   // 鱼：x, y, z, 几条
  ducks?: { x: number; z: number; rx: number; rz: number };   // 鸭子一家：绕着这个椭圆慢慢游
  smoke?: V3;                                                  // 炊烟和火星
  birds?: { x: number; y: number; z: number };                 // 一群白鸟绕着转的中心
  hills?: { x: number; z: number; dense: number };             // 远山圆心；dense = 哪个方向（弧度）林子种密一倍
  lod?: Record<string, LodDef>;                                // 本章自己的模型
  models?: boolean;                                            // 本章目录里另有 models.wasm（自己的模型），和共用的合并
}
const LOOK: EnvLook = {
  ambSky: [.62 * .60, .78 * .60, .95 * .60], ambGround: [.42 * .5, .44 * .5, .26 * .5], sun: [1, .92, .76],
  grass: [[.050, .125, .030], [.135, .285, .066], [.30, .50, .135]], soil: [[.13, .078, .040], [.40, .262, .140], [.70, .52, .32]], gravel: [[.13, .10, .068], [.40, .345, .255], [.60, .545, .435]], rock: [[.120, .119, .118], [.385, .370, .338], [.63, .605, .54]],
  waterShallow: [.17, .40, .34], waterDeep: [.018, .115, .135], reflect: [[.80, .84, .74], [.22, .45, .72]],
  sky: [[.52, .70, .74], [.19, .45, .70], [.055, .22, .54]], cloud: [[.36, .48, .70], [1.04, 1.01, .94]], cloudAmount: 1,
  haze: [.52, .70, .76],
};
const f1 = (n: number) => { const t = String(+n.toFixed(5)); return /[.e]/.test(t) ? t : t + '.'; }, v3 = (a: V3) => `vec3(${a.map(f1).join(', ')})`;

/** 用哪个模型、多远换粗模型、多远不画、投不投影子。src 是布点表里的名字 */
const LOD: Record<string, LodDef> = {
  oak: { near: ['oak', 'oak_b'], far: ['oakF'], lod: 58, max: 400, shadow: true, r: 6.5, kind: 'leaf' },
  willow: { near: ['willow'], max: 170, shadow: true, r: 5.5, kind: 'leaf' },
  birch: { near: ['birch', 'birch_b'], max: 150, shadow: true, r: 5.5, kind: 'leaf' },
  pine: { near: ['pine'], far: ['pineF'], lod: 62, max: 400, shadow: true, r: 6, kind: 'leaf' },
  oakF: { near: ['oakF'], max: 400, r: 7, kind: 'leaf' }, pineF: { near: ['pineF'], max: 400, r: 7, kind: 'leaf' },
  bushA: { near: ['bushA'], max: 95, shadow: true, r: 1.2, kind: 'leaf' }, bushB: { near: ['bushB'], max: 95, shadow: true, r: 1.2, kind: 'leaf' },
  fern: { near: ['fern'], max: 48, r: .9, kind: 'leaf' }, reed: { near: ['reed', 'reed_b', 'reed_c'], max: 75, shadow: true, r: 1.6, kind: 'leaf' }, lily: { near: ['lily', 'lily_b'], max: 70, r: 1, kind: 'leaf' },
  flW: { near: ['flW'], max: 42, r: .5, kind: 'leaf' }, flY: { near: ['flY'], max: 42, r: .5, kind: 'leaf' }, flP: { near: ['flP'], max: 42, r: .5, kind: 'leaf' }, flB: { near: ['flB'], max: 42, r: .5, kind: 'leaf' }, mush: { near: ['mush'], max: 26, r: .3, kind: 'leaf' },
  grass: { near: ['grass', 'grass_b'], max: 44, r: .4, kind: 'grass' }, grassT: { near: ['grassT'], max: 52, r: .8, kind: 'grass' },
};
for (const [k, r, max] of [['gate', 4, 200], ['tent', 2.4, 160], ['bench', 1, 70], ['stump', .8, 80], ['mlog', 2, 90], ['sign', 1.4, 90], ['lamp', 1.5, 110], ['dock', 3.2, 120], ['crate', .9, 100], ['trough', 1.6, 100], ['mats', .9, 60]] as const) LOD[k] = { near: [k], max, shadow: true, r, kind: 'leaf' };
for (const k of ['gate', 'tent', 'bench', 'stump', 'mlog', 'sign', 'lamp', 'dock', 'crate', 'trough', 'mats']) LOD[k].kind = 'wood';
LOD.fence = { near: ['fence', 'fence_b'], max: 85, shadow: true, r: 1.7, kind: 'wood' }; LOD.cherry = { near: ['cherry'], max: 220, shadow: true, r: 6.5, kind: 'leaf' }; LOD.reef = { near: ['reef'], far: ['reef_f'], lod: 30, max: 160, shadow: true, r: 1.5, kind: 'reef' };
LOD.isle = { near: ['isle'], max: 900, r: 1.2, kind: 'rock' }; LOD.isleV = { near: ['isleV'], max: 900, r: 1.3, kind: 'leaf' }; LOD.pebb = { near: ['pebb'], max: 34, r: .6, kind: 'rock' }; LOD.petal = { near: ['petal'], max: 30, r: .9, kind: 'leaf' }; LOD.shelf = { near: ['shelf'], max: 80, shadow: true, r: 1.3, kind: 'wood' }; LOD.light = { near: ['light'], max: 900, r: 19, kind: 'wood' };
for (const [k, r, max] of [['deer', 1, 120], ['fawn', .9, 110], ['squir', .4, 40], ['frog', .2, 32], ['pot', .9, 60], ['rug', .9, 60], ['kfish', 1, 60]] as const) LOD[k] = { near: [k], max, shadow: r > .5, r, kind: 'wood' };
LOD.rabbit = { near: ['rabbit', 'rabbit_b'], max: 60, r: .4, shadow: true, kind: 'wood' }; LOD.flag = { near: ['step', 'step_b'], max: 60, r: .6, kind: 'rock' };
const BK = ['A', 'E'].map((c) => 'block' + c); const SK = ['A', 'B', 'C'].map((c) => 'slab' + c); LOD.slab = { near: SK, far: SK.map((c) => c + '_f'), lod: 30, max: 260, shadow: true, r: 3, kind: 'rock' }; LOD.block = { near: BK, far: BK.map((c) => c + '_f'), lod: 27, max: 260, shadow: true, r: 1.7, kind: 'rock' }; // 岩壁上嵌的石块
for (let k = 0; k < 5; k++) LOD['rock' + k] = { near: ['rock' + k], far: [`rock${k}_f`], lod: 24, max: 260, shadow: true, r: 1.5, kind: 'rock' };

/** 草地颜色：地面和草叶共用同一个公式，草根和地面才接得上。lum 0..1 */
const glGrass = (G: [V3, V3, V3]) => `vec3 grassCol(vec3 tin, float mac, float mac2, float lum) { float g = clamp(lum + (mac - .5) * .30, 0., 1.); vec3 c = (g < .5 ? mix(${v3(G[0])}, ${v3(G[1])}, g * 2.) : mix(${v3(G[1])}, ${v3(G[2])}, g * 2. - 1.)) * tin; c *= mix(.80, 1.10, smoothstep(.34, .66, mac * .6 + mac2 * .4)); return mix(c, c * vec3(1.14, 1.05, .78), smoothstep(.58, .92, mac2) * .30); }\n`;
/** 云影：一大片一大片慢慢飘过的明暗，地面、草、树、石头用同一份，草坪不再一片平光 */
const GL_CLOUD = `float cloudS(sampler2D t, vec2 p, float T) { return mix(.47, 1.07, smoothstep(.32, .44, textureLod(t, p / 44. + vec2(T * .020, T * .012), 2.5).g)); }\n`;
const GL_AMB = 'uniform vec3 uAmbS, uAmbG;\n';
/** 脚边：uFoot = 站在地上的东西（三个伙伴、近处的小动物、鹿、巨石），x y z + 半径（0 = 没有）。脚下一块柔和的暗斑，抬高就变淡；太阳在左前方，暗斑往背光那边偏一点 */
const FN = 12, GL_FOOT = `uniform vec4 uFoot[${FN}]; float footAO(vec3 p) { float k = 1.; for (int i = 0; i < ${FN}; i++) { vec4 f = uFoot[i]; if (f.w <= 0.) continue; vec3 d = p - f.xyz; float up = exp(-max(abs(d.y) - .06, 0.) * 5.); if (abs(d.x) + abs(d.z) > f.w * 5.) continue; vec2 e = d.xz / f.w, e2 = (d.xz - vec2(.14, .06) * f.w) / f.w; float bd = f.w > .2 && f.w < .3 ? .55 : 1.; k *= f.w < .2 ? 1. - up * (.66 * smoothstep(1.35, .45, length(e)) + .10 * exp(-dot(e2, e2) * .45)) : 1. - up * (bd * .52 * exp(-dot(e, e) * 1.3) + .22 * exp(-dot(e2, e2) * .45)); } return k; }\n`;
/** 阴影贴图范围的边上慢慢淡掉：原来是一刀切，远处能看见一条直直的阴影边 */
const TAP = [[0, 0], [1.3, .5], [-1.3, -.5], [.5, -1.3], [-.5, 1.3]];
/** 通用石头 B–F 在本章的微调（共用的 hero_rock.ts 不改）：斜阳下细碎的折痕太显眼，像揉皱的纸，收轻；裂缝压深一点。「抹匀深浅」用正式参数 even: 0 关掉 */
const ROCK_KEEP: [string, string][] = [
  ['3.8 * smoothstep(.42, .24, lb)', '2.6 * smoothstep(.36, .20, lb)'],
  ['fn, .62 * smoothstep(9., 4., vd)', 'fn, .10 * smoothstep(9., 4., vd)'],
  ['(lz.b - .5) * w3.z) * 1.20;', '(lz.b - .5) * w3.z) * .55;'],
  ['w3.x) * .95; hd.b += q *', 'w3.x) * .30; hd.b += q *'],
  ['(lz.b - .5) * w3.z) * .75; }', '(lz.b - .5) * w3.z) * .22; }'],
  ['lb, .7 * smoothstep(14., 5., vd))', 'lb, .12 * smoothstep(14., 5., vd))'],
  ['(hd.b - .5) * .10, lo =', '(hd.b - .5) * .03, lo ='],
  ['vec3(.078, .068, .059), smoothstep(.240, .130, wb)', 'vec3(.050, .043, .037), smoothstep(.235, .150, wb)'],
  // 近处大石头：分成一块块真的平面（每块朝向、深浅不同），块和块之间断断续续裂开；远了、长苔的地方没有
  ['#include <common>', `#include <common>\nvec3 rk3(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }`],
  ['  diffuseColor.rgb = c;', `  if (!wood && !cut && vC.b < .3 && vd < 26.) { float nq = smoothstep(26., 12., vd) * (1. - gk); vec3 wq = vec3(texture2D(tD1, vWP.zy / 2.9).g, texture2D(tD1, vWP.xz / 3.3 + .4).g, texture2D(tD1, vWP.xy / 2.7 + .7).g) - .5, rp = vWP * vec3(1.25, 1.75, 1.25) + wq * .5 + vH * 9., ip = floor(rp - .5), id = ip; float d1 = 9., d2 = 9.;
    for (int k = 0; k < 8; k++) { vec3 o = ip + vec3(float(k & 1), float((k >> 1) & 1), float(k >> 2)), h = o + .15 + .7 * rk3(o + 60.) - rp; float d = dot(h, h); if (d < d1) { d2 = d1; d1 = d; id = o; } else d2 = min(d2, d); }
    vec3 rn = rk3(id + 91.), ft = rn - .5; float eg = sqrt(d2) - sqrt(d1), px = fwidth(vWP.x) + fwidth(vWP.y) + fwidth(vWP.z), mk = smoothstep(.52, .66, texture2D(tD1, vWP.xy / 3.9 + vWP.z * .13).g), ln = (1. - smoothstep(.006, .022 + px * .5, eg)) * mk * smoothstep(15., 8., vd); nW = normalize(nW + (ft - nW * dot(ft, nW)) * 1.7 * nq * smoothstep(.0, .05, eg));
    c *= 1. + nq * ((rn.x + rn.z - 1.) * .16 * smoothstep(.0, .06, eg) - .20 * smoothstep(.10, .0, eg) * mk); c = mix(c, vec3(.090, .079, .068), ln * .72 * nq); }
  diffuseColor.rgb = c;`]];
const rockKeep = (s: { fragmentShader: string }) => { for (const [a, b] of ROCK_KEEP) { if (!s.fragmentShader.includes(a)) console.warn('第一章石头微调对不上 hero_rock.ts 了', a); s.fragmentShader = s.fragmentShader.replace(a, b); } };
const SHADOW_PARS = () => THREE.ShaderChunk.shadowmap_pars_fragment.replace(/vogelDiskSample\( (\d), 5, phi \) \* radius/g, (_, i) => `vec2( ${TAP[+i][0].toFixed(2)}, ${TAP[+i][1].toFixed(2)} ) * texelSize.x`).replace(/return mix\( 1\.0, shadow, shadowIntensity \);/g, 'vec2 sE = min( shadowCoord.xy, 1. - shadowCoord.xy ); return mix( 1.0, shadow, shadowIntensity * smoothstep( 0., .07, min( sE.x, sE.y ) ) );');
/** 第一章自己的雾：远处收进 HAZE（和远山脚下、地形边缘同一个颜色，看不出地形到哪为止）；峡谷水雾只贴着谷底，不再把下半截崖壁蒙成一片水色 */
export const HAZE: V3 = [.61, .655, .600];
const FOG1 = `#ifdef USE_FOG
  { float fogFactor = smoothstep(fogNear, fogFar, vFogDepth) * .80; vec3 fogC = mix(fogColor, ${v3(HAZE)}, smoothstep(fogNear, fogFar * .55, vFogDepth)); float mh = clamp((-6.5 - vFogWY) / 5., 0., 1.); gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(.70, .74, .70), mh * mh * smoothstep(12., 60., vFogDepth) * .42); gl_FragColor.rgb = mix(gl_FragColor.rgb, fogC, fogFactor); }
#endif`;
const softEdge = (s: { fragmentShader: string }, k = 1) => { s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', FOG1); s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', k === 1 ? SHADOW_PARS() : SHADOW_PARS().replace(/shadowIntensity \* smoothstep/g, `shadowIntensity * ${k} * smoothstep`)); };
/** 环境光：天空色 / 地面反光色按朝向混合，再乘遮蔽；替掉 three 的半球光（那盏灯是给第一章配的） */
const GL_RAMP = `vec3 ramp(vec3 a, vec3 b, vec3 c, float t){ return t < .5 ? mix(a, b, t * 2.) : mix(b, c, t * 2. - 1.); }`;
const ambient = (ao: string, cs = 'vCS') => `#include <lights_fragment_end>
  { vec3 nw = inverseTransformDirection(normal, viewMatrix); float aoV = ${ao}; reflectedLight.indirectDiffuse = diffuseColor.rgb * mix(uAmbG, uAmbS, clamp(nw.y * .5 + .5, 0., 1.)) * aoV; reflectedLight.directDiffuse *= mix(.45, 1., aoV) * (${cs}); }`;

export class EnvWorld {
  group = new THREE.Group(); ready = false; info: Record<string, number> = {};
  private tex: THREE.Texture[] = []; private mats: THREE.Material[] = []; private geos: THREE.BufferGeometry[] = [];
  private U = { uT: { value: 0 }, uAmbS: { value: new THREE.Color() }, uAmbG: { value: new THREE.Color() }, uSun: { value: new THREE.Vector3(-.6, .6, -.5).normalize() }, uSunC: { value: new THREE.Color() }, uDrop: { value: 0 }, uRaft: { value: new THREE.Vector4(0, 0, 0, 1) }, uRaftV: { value: 0 }, uO: { value: new THREE.Vector2() }, uCamL: { value: new THREE.Vector3() }, uFoot: { value: Array.from({ length: FN }, () => new THREE.Vector4()) } };
  /** 见 GL_FOOT。坐标是本章坐标 */ get feet() { return this.U.uFoot.value; }
  /** sh = 排在最前面、要投影子的近处实例数；farA = 投影子的模型里 42 米外的实例先放这里，最后接到后面 */
  private pools = new Map<string, { im: THREE.InstancedMesh; n: number; cap: number; sh: number; farN: number; farA: Float32Array | null }>();
  private srcs: { lod: (typeof LOD)[string]; mat: Float32Array; pos: Float32Array; cells: { x: number; y: number; z: number; r: number; a: number; b: number }[] }[] = [];
  /** 低画质 / 自动降档后（像素比 < 1）：草只画一半 */
  lite = false; private cherries = new Float32Array(0);
  private lastP = new THREE.Vector3(1e9, 0, 0); private lastQ = new THREE.Quaternion(); private tick = 0;
  private sky: THREE.Mesh | null = null; private dead = false; private chunks: THREE.Mesh[] = [];
  /** 世界加入场景时再把灰盒河面换成新水面（加载途中离开 / 失败时不动它） */
  attachWater: () => void = () => {}; waterMat: THREE.Material | null = null; leafMat: THREE.Material | null = null; woodMat: THREE.Material | null = null; rockMat: THREE.Material | null = null;
  private look: EnvLook; private GRASS: string; private pre: string; private WL: string; private UV: string; private lods: Record<string, LodDef>;
  constructor(private cfg: EnvCfg, private base: string, private o: WorldOpts) {
    this.look = { ...LOOK, ...cfg.look }; this.GRASS = glGrass(this.look.grass); this.pre = cfg.id + 'w_'; this.WL = f1(-cfg.level); this.UV = `(lp + vec2(${f1(-cfg.map.x0)}, ${f1(-cfg.map.z0)})) / ${f1(cfg.map.span)}`; this.lods = { ...LOD, ...cfg.lod };
    this.group.name = cfg.id + '_world'; this.U.uO.value.set(o.origin.x, o.origin.z); this.U.uAmbS.value.setRGB(...this.look.ambSky); this.U.uAmbG.value.setRGB(...this.look.ambGround); this.U.uSunC.value.setRGB(...this.look.sun);
  }

  async load() {
    const b = this.base, cm = b.replace(/models\/.*$/, 'models/env_common/'), get = (u: string, k = 2): Promise<Response> => fetch(u).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r; }).catch((e) => { if (k <= 0 || this.dead) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => get(u, k - 1)); }), buf = (n: string, d = b) => get(d + n + '.wasm').then((r) => r.arrayBuffer()); // 网络抖动时自动重试两次
    const L = new THREE.TextureLoader(), lt = (u: string, k = 2): Promise<THREE.Texture> => L.loadAsync(u).catch((e) => { if (k <= 0 || this.dead) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => lt(u, k - 1)); }), tx = (n: string, srgb: boolean, rep: boolean, an = 4, d = b) => lt(d + n + '.webp').then((t) => { t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; this.tex.push(t); return t; });
    const wet = !!this.cfg.water; const [terr, models, own, place, flowB, ex, nao, splat, tint, det0, det1, leaf, watn, cloud, rockn, rockb] = await Promise.all([buf('terrain'), buf('common'), this.cfg.models ? buf('models') : null, buf('place'), wet ? buf('flow') : new ArrayBuffer(4), get(b + 'extra.json').then((r) => r.json()) as Promise<{ up?: number[][] }>,
      tx('nao', false, false), tx('splat', false, false), tx('tint', false, false, 1), tx('det01', false, true, 6), tx('det1', false, true, 4, cm), tx('leaf1', true, false, 2), tx('watn', false, true, 4, cm), tx('cloud2', false, true, 1), tx('rockn', false, true, 4), tx('rockb', false, false, 4)]); const hd = b.replace(/models\/.*$/, 'models/hero_v1/'), [heroC, heroN, heroD, heroL, heroB, heroP, heroW] = await Promise.all([tx(HERO_TEX.c, true, false, 6, hd), tx(HERO_TEX.n, false, false, 4, hd), tx(HERO_TEX.d, false, true, 4, hd), tx(HERO_LEAF, false, false, 8, hd), tx(HERO_BARK, false, true, 8, hd), tx(HERO_PINE, false, false, 8, hd), tx(HERO_LOW, false, false, 8, hd)]); // 通用精修石头
    if (this.dead) { this.tex.forEach((t) => t.dispose()); return false; }
    const flow = new THREE.DataTexture(new Uint8Array(flowB), wet ? 512 : 1, wet ? 512 : 1, THREE.RGBAFormat); flow.magFilter = flow.minFilter = THREE.LinearFilter; flow.needsUpdate = true; this.tex.push(flow);
    this.detail = det1; const T: U = { tNao: { value: nao }, tSplat: { value: splat }, tTint: { value: tint }, tD0: { value: det0 }, tD1: { value: det1 }, tFlow: { value: flow }, tWatN: { value: watn }, tCloud: { value: cloud }, tRk: { value: rockn }, tRb: { value: rockb }, tHC: { value: heroC }, tHN: { value: heroN }, tHD: { value: heroD }, tHL: { value: heroL }, tBk: { value: heroB }, tHP: { value: heroP }, tHW: { value: heroW } };
    this.terrain(terr, T); this.readModels(models); if (own) this.readModels(own); this.vegetation(place, leaf, T); this.critters(leaf, this.cherries); if (wet) this.water(T, ex.up ?? []); this.skyAndHills(T, leaf);
    // 倒影：两个位置各一圈环境，已经提前拍好存成 refl.webp（refl.py）。以前每次进场现拍 12 面，着色器要多编译一份，显存多 120 MB
    const pr = this.cfg.water?.probes ?? []; if (pr.length && !(window as any).__qhdReflCap) { const im = (await lt(b + 'refl.webp')).image as HTMLImageElement, S = im.width / 6; if (this.dead) return false; pr.forEach((_, k) => { const ct = new THREE.CubeTexture([0, 1, 2, 3, 4, 5].map((f) => { const c = document.createElement('canvas'); c.width = c.height = S; c.getContext('2d')!.drawImage(im, f * S, k * S, S, S, 0, 0, S, S); return c; })); ct.generateMipmaps = true; ct.minFilter = THREE.LinearMipmapLinearFilter; ct.needsUpdate = true; this.tex.push(ct); this.RU['uR' + k].value = ct; }); this.RU.uHasR.value = 1; }
    this.ready = true; return true;
  }
  /** 地形图边上二十来米慢慢收进雾色，看不出一刀切的边 */
  private edgeFog(f: string, p: string) { const m0 = this.cfg.map; return f.replace('gl_FragColor.rgb = mix(gl_FragColor.rgb, fogC, fogFactor); }', `vec2 eb = min(${p}.xz - vec2(${f1(m0.x0)}, ${f1(m0.z0)}), vec2(${f1(m0.x0 + m0.span)}, ${f1(m0.z0 + m0.span)}) - ${p}.xz); float fe = smoothstep(34., 8., min(eb.x, eb.y)); gl_FragColor.rgb = mix(gl_FragColor.rgb, fogC, fogFactor); gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(.385, .465, .440), fe * .94); }`); }
  private detail: THREE.Texture | null = null;
  geo(n: string) { return this.geoMap.get(n); }
  owns(m: THREE.Material) { return this.mats.includes(m); }
  private mk<M extends THREE.Material>(m: M) { this.mats.push(m); return m; }

  // ------------------------------------------------------------ 地形
  private terrain(buf: ArrayBuffer, T: U) {
    const h = new Uint32Array(buf, 0, 3), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 12, h[0]))) as { chunks: number[][] };
    const V = new Float32Array(buf.slice(12 + h[0], 12 + h[0] + h[1])), I = new Uint16Array(buf.slice(12 + h[0] + h[1], 12 + h[0] + h[1] + h[2]));
    const m = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff }));
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, T, this.U); softEdge(s);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vP; uniform sampler2D tNao, tSplat, tTint, tD0, tD1, tRk; uniform float uT, uDrop; uniform vec3 uSun; ${GL_AMB}${GL_FOOT}
${this.GRASS}${GL_CLOUD}${GL_RAMP}
vec3 gN; float gAO, gCS, crk = 0., topE = 0., blk = .5;`)
        .replace('#include <map_fragment>', `
  vec2 lp = vP.xz, uv = ${this.UV};
  vec3 nao = texture2D(tNao, uv).rgb; gN = vec3(nao.r * 2. - 1., 0., nao.g * 2. - 1.); gN.y = sqrt(max(1. - dot(gN.xz, gN.xz), .03)); gN = normalize(gN); gAO = mix(nao.b, max(nao.b, .80), smoothstep(.10, -.12, vP.y + ${this.WL} + uDrop)); // 水下不压死黑
  vec3 sp = texture2D(tSplat, uv).rgb, tin = texture2D(tTint, uv).rgb * 2.;
  vec2 rp = mat2(.8, .6, -.6, .8) * lp; gCS = cloudS(tD1, lp, uT);
  float mac = texture2D(tD1, lp / 47.).g, mac2 = texture2D(tD1, rp / 17.).g;
  vec3 d0 = texture2D(tD0, lp / 3.1).rgb; float gB = texture2D(tD0, rp / 7.7).r, sB = texture2D(tD0, rp / 9.3).g;
  float g = mix(d0.r, gB, .42), so = mix(d0.g, sB, .4), pe = texture2D(tD1, rp / 2.3).r;
  vec3 gx3 = dFdx(vP), gy3 = dFdy(vP), gG = cross(gx3, gy3); float gl2 = dot(gG, gG); gG = gl2 > 1e-20 ? gG / sqrt(gl2) : gN; if (gG.y < 0.) gG = -gG;
  // 侧向投影：x、z 两个方向都采样，按平滑法线混合（原来按每个三角面硬切方向，相邻面的贴图接不上，看得出方块拼缝）
  float gSl = 1. - mix(gN.y, gG.y, .15); vec2 ax = pow(abs(gN.xz) + 1e-3, vec2(5.)); float sX = ax.x / (ax.x + ax.y);
  vec2 sA = vec2(vP.z, vP.y * 1.25), sB2 = vec2(vP.x, vP.y * 1.25), sAx = vec2(gx3.z, gx3.y * 1.25), sAy = vec2(gy3.z, gy3.y * 1.25), sBx = vec2(gx3.x, gx3.y * 1.25), sBy = vec2(gy3.x, gy3.y * 1.25);
  #define SIDE(T, S) mix(textureGrad(T, sB2 / S, sBx / S, sBy / S), textureGrad(T, sA / S, sAx / S, sAy / S), sX)
  { float k3 = smoothstep(.24, .42, gSl); if (k3 > 0.) { pe = mix(pe, SIDE(tD1, 2.3).r, k3); so = mix(so, SIDE(tD0, 3.1).g, k3); } } // 砾石坡：陡一点就改用侧向投影，不再被俯视投影拉长
  // 岩石：陡处改用侧向投影，贴图不拉长
  float st = smoothstep(.45, .62, 1. - mix(gG.y, gN.y, .85) + (gB - .45) * .24); st = max(st, smoothstep(-1.2, -2.4, vP.y) * smoothstep(.965, .90, mix(gG.y, gN.y, .85) + (gB - .45) * .06)); /* 峡谷里稍陡一点就是岩石，不留一条条墨绿的草皮 */ float stB = smoothstep(.50, .66, 1. - gG.y) * step(-1., vP.y) * (1. - st); /* 近乎直立的土坎：平滑法线看不出它陡，草皮从上往下铺会被拉成一块绿板；照三角面本身算，下面换成带苔的土 */ float st2 = max(st, smoothstep(.12, .30, gSl)); float rk = texture2D(tD0, rp / 5.2).b, rk2 = texture2D(tD0, rp / 13.).b, mossS = 0.;
  if (st2 > 0.) { d0.r = mix(d0.r, SIDE(tD0, 3.1).r, st2); rk = mix(rk, SIDE(tD0, 6.5).b, st2); rk2 = mix(rk2, SIDE(tD0, 15.).b, st2); mossS = SIDE(tD1, 11.).g; }
  // 高度混合：石子先从土里露出来，草从路边一簇簇盖上去
  float wR = smoothstep(.34, .66, sp.g + (rk - .62) * .55), wP = smoothstep(.36, .64, sp.r + (.45 - g) * .50 + (pe - .45) * .06 + (mac2 - .5) * .25), wS = smoothstep(.30, .70, sp.b + (pe - .42) * .45);
  vec3 cg = grassCol(tin, mac, mac2, .47 + (g - .5) * .60) * mix(.66, 1., smoothstep(5., 34., length(vViewPosition))); // 近处草叶底下的地面压暗：叶尖亮、根部暗
  cg = mix(cg, mix(vec3(dot(cg, vec3(.30, .55, .15))) * vec3(1.02, 1.02, .80), cg, .42) * (.80 + .55 * (rk2 - .35)), smoothstep(-1.4, -2.6, vP.y));
  vec3 cs = ramp(${this.look.soil.map(v3).join(', ')}, clamp(so * 1.1 + (mac - .5) * .3 - .08, 0., 1.));
  pe = mix(.50, pe, .62); vec3 cb = ramp(${this.look.gravel.map(v3).join(', ')}, clamp(pe * 1.05 + (mac2 - .5) * .22, 0., 1.));
  // 岩石：裂纹放大、减弱；陡壁是一层层横向岩层，深浅交替，层沿上长草
  // 陡壁：一块块有朝向的石面（法线贴图），朝上的面暖而亮、侧面中灰、背光面偏蓝紫；草只长在台阶上
  float rl = .60 + (rk2 - .60) * .55 + (rk - .60) * .22, ny0 = gN.y; vec3 rN = gN; float ly = vP.y * .77 + (mac2 - .5) * 1.6 + (mac - .5) * 1.1, li = floor(ly), lf = fract(ly), lh = mix(fract(sin(li * 91.7) * 437.5), fract(sin((li + 1.) * 91.7) * 437.5), smoothstep(.80, 1., lf));
  if (st > 0.) { vec4 r1 = SIDE(tRk, 9.); { vec4 r6 = SIDE(tRk, 3.4); r1 = mix(r1, vec4(clamp(r1.rg + (r6.rg - .5) * .70, 0., 1.), r1.b * mix(1., r6.b / .63, .55), 1.), smoothstep(34., 10., length(vViewPosition))); } vec2 gd = (r1.rg * 2. - 1.) * 1.9; vec3 tu = vec3(1. - sX, 0., sX); rN = normalize(gN - (tu * gd.x + vec3(0., gd.y * 1.1, 0.)) * 1.12 * st); rl = mix(rl, (.63 + (r1.b - .63) * 1.75) * .82 + (rk - .6) * .24 + (lh - .5) * .10 + .06, st);
    // 岩层：一层层厚薄不一、每层再断成长短不一的石块；每块自己的朝向和深浅，上沿磨圆发亮、缝里暗。算出来的，多远都清楚
    float sW = sX + (mossS - .5) * .9 + (r1.b - .63) * .8, u = sW > .5 ? vP.z : vP.x, pr = length(gx3) + length(gy3), pw = min(pr, .28), bk = 1. - smoothstep(.10, .34, pr); /* 侧对镜头、一个像素盖住一大片时，圆角和竖缝淡掉，不断成一串黑点 */ float yy = (vP.y + (vP.x + vP.z) * .03 + (mossS - .5) * .9 + (rk2 - .6) * .5) * .70 + .26 * sin(vP.y * .85 + mac * 5.), bi = floor(yy), bf = fract(yy), h1 = fract(sin(bi * 78.233 + 3.1) * 4375.5), wd = 1.9 + 2.9 * h1, uu = u / wd + h1 * 7. + (mossS - .5) * .5 + (r1.b - .63) * .35, ci = floor(uu), cf = fract(uu);
    vec3 hb = fract(sin(vec3(bi * 31.7 + ci * 17.3) + vec3(1.3, 4.7, 9.1)) * 4375.5); float e0 = bf * 1.4, e1 = (1. - bf) * 1.4, ex = min(cf, 1. - cf) * wd, bv = .17 + pw * .8, ce = min(min(e0, e1), ex), fd = 1. / (1. + pr * 5.);
    crk = smoothstep(.075 + pw * .6, .0, ce + (r1.b - .63) * .12) * fd * st; crk = max(crk, smoothstep(.09, .02, abs(sW - .5) / max(fwidth(sW), 1e-4) * pw) * .55 * fd * bk * st); /* 崖面拐弯、换投影方向的地方正好是一道竖缝 */ topE = smoothstep(.34, .06, e1) * st; blk = hb.x;
    rN = normalize(rN + st * (vec3(0., (smoothstep(bv, 0., e1) * 1.0 - smoothstep(bv * 1.6, 0., e0) * .75) * bk + (hb.y - .40) * .55, 0.) + tu * (smoothstep(bv, 0., ex) * (cf < .5 ? -.9 : .9) * bk + (hb.z - .5) * .95)));
    rl += st * ((hb.x - .5) * .26 + topE * .10 - smoothstep(.45, .0, e0) * .10); }
  vec3 cr = ramp(${this.look.rock.map(v3).join(', ')}, clamp(rl * 1.12 - .06 + (mac - .5) * .18, 0., 1.)); cr = mix(cr, cr * vec3(1.02, .99, .94), lh * st * .7);
  cr *= mix(vec3(1.), mix(vec3(.90, .90, .95), vec3(1.02, .94, .83), smoothstep(-.10, .62, dot(rN, uSun)) * .75 + .25 * smoothstep(.0, .7, rN.y)), st); cr *= 1. - .72 * crk; 
  ${this.cfg.earth ? `{ float ea = ${this.cfg.earth}; if (ea > 0.) { float e1 = SIDE(tD0, 2.6).g, e2 = SIDE(tD1, 1.9).r; vec3 er = mix(vec3(.175, .115, .062), vec3(.40, .250, .135), smoothstep(.25, .85, e1 * .7 + (mac - .5) * .3 + .14)); er = mix(er, vec3(.40, .36, .28), smoothstep(.62, .74, e2) * .55); er *= mix(.92, 1.10, smoothstep(.0, .55, dot(gN, uSun))); er = mix(er, cg * 1.05, smoothstep(.30, .58, mossS + (d0.r - .45) * .6 + (gN.y - .55) * .9)); cr = mix(cr, er, ea); rN = mix(rN, gN, ea); } }` : ''}
  float nyL = mix(ny0, gG.y, .18) + st * ((blk - .5) * .16 + topE * .07), led = smoothstep(.62, .9, nyL + (mac2 - .5) * .5) * .75 * (1. - st) + st * smoothstep(.40, .62, max(gAO, smoothstep(-2.4, -1.2, vP.y))) * max(smoothstep(.585, .635, nyL + (d0.r - .45) * .34 + (mossS - .5) * .22), smoothstep(.62, .74, mossS + (d0.r - .45) * .55) * smoothstep(.34, .60, nyL) * smoothstep(.1, .9, vP.y) * .62); ${this.cfg.turf ? `led += ${this.cfg.turf} * smoothstep(.36, .56, mossS * .6 + d0.r * .5) * .9; ` : ''}cr = mix(cr, cg * mix(.85, .78, st), clamp(led, 0., 1.)); gN = normalize(mix(rN, gN, led));
  vec3 c = mix(cg, cs, wP); c = mix(c, cb, wS * (1. - wP * .35)); c = mix(c, cr, max(wR, st));
  if (stB > 0.) { float e1 = SIDE(tD0, 2.1).g, e2 = SIDE(tD1, 1.5).r, e3 = SIDE(tD1, 4.7).g, e4 = SIDE(tD0, .9).r; vec3 er = mix(vec3(.085, .056, .032), vec3(.27, .180, .100), smoothstep(.20, .85, e1 * .65 + e4 * .35)); er = mix(er, vec3(.36, .33, .27) * (.7 + .5 * e4), smoothstep(.60, .70, e2) * .75); er = mix(er, cg * (.55 + .9 * e4), smoothstep(.44, .60, e3 * .7 + e4 * .3 + gN.y * .10)); c = mix(c, er, stB); gN = normalize(mix(gN, gG + vec3(0., (e4 - .5) * .9, 0.), stB * .7)); } // 土坎：深土、嵌着的小石头、一片片苔
  gAO = max(gAO, .60 * smoothstep(-1.2, -2.4, vP.y)); gAO = mix(gAO, max(gAO, .66), st); c *= mix(vec3(.44, .52, .40), vec3(1.), max(smoothstep(.22, .86, gAO), st * .82)); // 东西脚下、树根：压暗偏深绿，不只减环境光
  { float fk = footAO(vec3(lp.x, vP.y, lp.y)); c *= mix(vec3(.52, .56, .66), vec3(1.), fk) * mix(.62, 1., fk); }
  // 水边湿一圈；水下整体压暗偏青，加晃动的光纹
  float wy = vP.y + ${this.WL} + uDrop; float wet = smoothstep(max(.14, .24 + (mac2 - .5) * .30), .10, wy) * step(vP.y, 2.); c *= mix(vec3(1.), vec3(.44, .47, .48), wet); { float fl = (1. - smoothstep(.012, .040 + .03 * pe, wy - .012 * sin(uT * 1.3 + lp.x * 1.7 + lp.y))) * step(-.05, wy) * smoothstep(.18, .5, gSl) * (1. - st); c = mix(c, vec3(.70, .79, .80), fl * smoothstep(.34, .62, pe) * .45); }
  vec2 cuv = lp / 6. + vec2(uT * .013, uT * .021), cg1 = dFdx(cuv), cg2 = dFdy(cuv);
  if (wy < 0. && vP.y < .0) { float ca = min(textureGrad(tD1, cuv, cg1, cg2).b, textureGrad(tD1, rp / 5. - vec2(uT * .017, uT * .011), cg1, cg2).b); c = c * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.6, wy)); c += c * smoothstep(.40, .52, ca) * .85 * smoothstep(-2., -.1, wy); }
  diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', ambient('gAO', 'gCS') + ' reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.16, 1.32, 1.70), max(wP, wS * .95) * (1. - st)); reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.34, 1.30, 1.24), st); /* 土路的影子里多一点天光：不再是一片死褐；崖面背光处也提一点，不像缺了一块 */');
      s.fragmentShader = this.edgeFog(s.fragmentShader, 'vP');
    };
    for (const [vo, vn, io, n] of J.chunks) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(V.subarray(vo * 3, (vo + vn) * 3), 3)); g.setIndex(new THREE.BufferAttribute(I.subarray(io, io + n), 1)); g.computeBoundingSphere(); this.geos.push(g);
      const me = new THREE.Mesh(g, m); me.name = this.pre + 'terrain'; me.receiveShadow = true; me.castShadow = false; me.renderOrder = 5; /* 地形着色最贵：放到草木道具之后画，被挡住的像素不再算 */ this.group.add(me); this.chunks.push(me);
    }
    this.info.terrain = I.length / 3;
  }

  // ------------------------------------------------------------ 草木石头
  private readModels(mb: ArrayBuffer) {
    const hl = new Uint32Array(mb, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(mb, 4, hl))) as Record<string, [number, number, number]>, geo = this.geoMap;
    for (const [k, [off, nv, ni]] of Object.entries(H)) {
      let p = 4 + hl + off; const g = new THREE.BufferGeometry(); const at = (n: string, A: THREE.TypedArray, sz: number, norm: boolean) => { g.setAttribute(n, new THREE.BufferAttribute(A, sz, norm)); };
      at('position', new Float32Array(mb.slice(p, p += nv * 12)), 3, false); at('normal', new Int8Array(mb.slice(p, p += nv * 4)), 4, true); at('uv', new Uint16Array(mb.slice(p, p += nv * 4)), 2, true); at('vcol', new Uint8Array(mb.slice(p, p += nv * 4)), 4, true);
      g.setIndex(new THREE.BufferAttribute(new Uint16Array(mb.slice(p, p += ni * 2)), 1)); this.geos.push(g); geo.set(k, g);
    }
    roundMush(geo.get('mush'));
  }
  private vegetation(pb: ArrayBuffer, leaf: THREE.Texture, T: U) {
    const geo = this.geoMap, wl = this.cfg.level;
    const WIND = `${GL_CLOUD}varying vec4 vC; varying float vH, vG, vCS; varying vec3 vWP; attribute vec4 vcol; uniform sampler2D tD1; uniform float uT, uDrop; uniform vec2 uO; uniform vec3 uCamL; uniform vec4 uFoot[${FN}];\n`;
    /** 风：整棵慢慢摇 + 叶子小幅抖；草按离镜头距离缩短，到边界正好没有，不会突然冒出来 */
    const patchV = (s: { vertexShader: string }, fade: number) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + WIND).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal.xyz;').replace('#include <begin_vertex>', `#include <begin_vertex>
  { vC = vcol; vec3 ip = instanceMatrix[3].xyz; vH = fract(sin(dot(ip.xz, vec2(12.9898, 78.233))) * 43758.5453); vCS = cloudS(tD1, ip.xz + modelMatrix[3].xz - uO, uT); vec2 q = ip.xz;
    ${fade ? `float cd = distance(ip.xz, uCamL.xz); { vec2 so = (uv - .5) * .12; float w = length(so), sw = length(instanceMatrix[0].xyz); if (w > 1e-5 && dot(normal.xz, normal.xz) > .001) { /* 每片草叶绕着自己的叶脉转向镜头：叶子往旁边倒的时候不会只剩一条细线、断成一串点 */ vec2 dn = normalize(normal.xz); vec3 s3 = vec3(-dn.y, 0., dn.x), T = normalize(vec3(dn.x * .66 * vcol.a, 1. - .18 * vcol.a, dn.y * .66 * vcol.a)), vw = ip - uCamL, V = vec3(dot(vw, instanceMatrix[0].xyz), dot(vw, instanceMatrix[1].xyz), dot(vw, instanceMatrix[2].xyz)); V = normalize(V); float hs = dot(so, s3.xz) < 0. ? -1. : 1., k0 = dot(cross(vec3(0., 1., 0.), V), s3) < 0. ? -1. : 1.; vec3 sd = cross(T, V); sd /= max(length(sd), .05); transformed -= vec3(so.x, 0., so.y); transformed += sd * k0 * hs * max(w, .00078 * cd / sw); } transformed.y *= smoothstep(1.1, 2.6, cd); } /* 细草叶撑到半个多像素宽，不断成点 */ transformed *= vec3(1. + smoothstep(3., 15., cd) * 1.3, 1. - smoothstep(${(fade * .55).toFixed(1)}, ${fade.toFixed(1)}, cd + vH * ${(fade * .25).toFixed(1)}), 1. + smoothstep(3., 15., cd) * 1.3);` : ''}
    if (abs(ip.y - ${f1(wl + .02)}) < .006 && vcol.g < .06) transformed.y -= uDrop / length(instanceMatrix[1].xyz); // 睡莲：跟着水位降
    float gw = sin(dot(q, vec2(.105, .060)) - uT * .85 + sin(q.y * .09) * .9); float gu = smoothstep(.1, 1., gw) * 1.6 + .25; vG = smoothstep(.45, 1., gw); float a = vcol.g * (.05 + .10 * gu); float ph = uT * 1.7 + q.x * .6 + q.y * .45;
    transformed.x += a * (sin(ph) + .45 * sin(uT * 4.3 + position.x * 3.1 + position.y * 2.3)); transformed.z += a * .7 * (cos(ph * .83) + .45 * sin(uT * 3.7 + position.z * 3.3 + position.y * 1.7));
    if (vcol.g > .02 && distance(ip.xz, uFoot[0].xz) < 9.) { vec3 of = vec3(0.); float sq = 1.; if (position.y < 2.) for (int i = 0; i < 3; i++) { vec3 d = ip - uFoot[i].xyz; float l = length(d.xz) + 1e-3, k = smoothstep(.80, .10, l) * step(abs(d.y), .8); of.xz += d.xz / l * k * .46; sq *= 1. - .22 * k; } ${fade ? 'transformed.y *= sq;' : 'transformed *= sq * sq;'} // 伙伴走过来，脚边的花草往外让开、压低
      transformed += of * mat3(instanceMatrix) / dot(instanceMatrix[0].xyz, instanceMatrix[0].xyz); } }`)
        .replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y);');
    };
    const flatN = 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;';
    // 叶子：不翻背面法线（法线来自树冠球面），加一点逆光透亮
    const mkLeaf = () => this.mk(new THREE.MeshLambertMaterial({ map: leaf, alphaTest: .42, side: THREE.DoubleSide })); const lm = mkLeaf(), wm = mkLeaf(); lm.shadowSide = THREE.DoubleSide; wm.shadowSide = THREE.BackSide; /* 木道具只用背面投影：不再自己给自己投出网格影 */ this.leafMat = lm; this.woodMat = wm;
    const leafP = (s: THREE.WebGLProgramParametersWithUniforms) => {
      Object.assign(s.uniforms, this.U, { tD1: T.tD1, tBk: T.tBk }); patchV(s, 0); softEdge(s);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying float vH, vCS; varying vec3 vWP; ${GL_AMB} uniform vec3 uSun, uSunC; ${GL_FOOT}`)
        .replace('#include <map_fragment>', `#include <map_fragment>
  bool isFl = vC.a > .9 && vMapUv.x < .25 && vMapUv.y > .75; // 花头：不透光、压一点，白花不再糊成光团
  { vec2 du = dFdx(vMapUv) * 2048., dv = dFdy(vMapUv) * 2048.; float mip = max(0., .5 * log2(max(dot(du, du), dot(dv, dv)))); diffuseColor.a *= 1. + mip * .28; float ar = abs(du.x * dv.y - du.y * dv.x); if (vC.a > .5) diffuseColor.a *= smoothstep(16., 7., max(dot(du, du), dot(dv, dv)) / max(ar, 1e-3)); /* 侧对镜头的叶片只剩一条线，采到的是糊掉的深色 → 树上一颗颗黑点；直接不画 */
    if (vC.a > .5) { if (vC.a > .9) diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.33, .5, .17))) * vec3(1.05, 1.02, .90), diffuseColor.rgb, .72); diffuseColor.rgb *= vC.a > .9 ? mix(vec3(.70, .90, .76), vec3(1.02, 1.0, .74), vH) * (.90 + .20 * vC.b) : vec3(1.04, .94, 1.0) * (.94 + .12 * vC.b);
      float cy = inverseTransformDirection(normalize(vNormal), viewMatrix).y; diffuseColor.rgb *= vC.a > .9 ? isFl ? vec3(.50, .485, .45) : mix(vec3(.64, .80, .78), vec3(1.26, 1.16, .88), smoothstep(-.35, .85, cy)) : mix(vec3(.78, .68, .74), vec3(1.10, 1.08, 1.04), smoothstep(-.4, .7, cy)); if (vC.a < .9) diffuseColor.rgb = min(diffuseColor.rgb, vec3(.42, .405, .39) * mix(1., 2.4, smoothstep(6., 14., length(vViewPosition)))); /* 白花瓣太阳一照就冒光晕：近处封个顶，远处照旧，不然草地少了颜色 */ } } // 一团一团的：顶上黄绿发亮、底下深绿`)
        .replace('#include <alphatest_fragment>', 'if (vC.a < .5 && length(vViewPosition) < 18.) diffuseColor.rgb *= footAO(vWP); // 松鼠趴在树干上：贴着身子有一块影子\n#include <alphatest_fragment>').replace('#include <normal_fragment_begin>', flatN)
        .replace('#include <lights_fragment_end>', ambient('(vC.a > .9 ? .29 + vC.r * vC.r * .90 : vC.a > .5 ? .42 + vC.r * .62 : vC.r * vC.r * 1.15)') + `
  if (vC.a > .5) { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * (vC.a > .9 ? vec3(.95, 1.2, .60) : vec3(1.3, .85, 1.0)) * uSunC * (.10 + .75 * bk) * (isFl ? .25 : vC.r * vC.r); } else if (vC.b > .9) totalEmissiveRadiance += diffuseColor.rgb * vec3(.80, .47, .17) * vC.r * vC.r; // 灯笼的光`);
    };
    for (const x of [lm, wm]) { x.customProgramCacheKey = () => this.pre + 'leaf'; x.onBeforeCompile = leafP; }
    const gm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide }));
    gm.customProgramCacheKey = () => this.pre + 'grass';
    gm.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U, T); patchV(s, 46); softEdge(s);
      // 颜色在顶点算好（按草的位置取一次地面色），片元不再采样
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vGC; varying float vGA; uniform sampler2D tTint, tNao, tSplat; ${this.GRASS}`).replace('#include <project_vertex>', `#include <project_vertex>
  { vec2 lp = instanceMatrix[3].xz, uv = ${this.UV}; vec3 tin = textureLod(tTint, uv, 0.).rgb * 2.; float mac = textureLod(tD1, lp / 47., 2.).g, mac2 = textureLod(tD1, (mat2(.8, .6, -.6, .8) * lp) / 17., 2.).g; vGA = max(textureLod(tNao, uv, 0.).b, .46);
    float t = vC.a; vGC = grassCol(tin, mac, mac2, .43 + t * (.20 + .12 * vC.b)) * mix(.50, .98 + vG * .24, smoothstep(.05, 1., t)) * (.92 + .16 * vH) * mix(vec3(.46, .56, .42), vec3(1.), smoothstep(.22, .86, vGA)); float soilK = smoothstep(.12, .55, textureLod(tSplat, uv, 1.).r); vGC = mix(vGC, ${v3(this.look.soil[1])} * tin * .80, soilK * smoothstep(.62, .0, t)); }`); // 长在土边上的草：根部接成土色，不再像一排悬在路面上的流苏
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying vec3 vGC; varying float vGA, vCS; ${GL_AMB} uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', 'diffuseColor.rgb = vGC;')
        .replace('#include <normal_fragment_begin>', flatN)
        .replace('#include <lights_fragment_end>', ambient('vGA * mix(.86, 1.1, vC.a)') + `
  { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1.0, 1.15, .55) * uSunC * (.03 + .32 * bk) * vC.a; }`);
    };
    const rm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); this.rockMat = rm; rm.customProgramCacheKey = () => this.pre + 'rock';
    rm.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U, T); patchV(s, 0); softEdge(s);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying float vH, vCS; varying vec3 vWP; ${GL_AMB} uniform sampler2D tD0, tD1, tRb; uniform float uDrop, uT; uniform vec3 uSun; varying vec2 vRu, vYw; varying float vSc; uniform sampler2D tRk; ${GL_FOOT}`)
        .replace('#include <map_fragment>', `bool bld = vC.a > .15 && vC.a < .25, bkd = bld || vC.a > .3 && vC.a < .5, slb = vC.a > .008 && vC.a < .1; float slB = .62; vec4 bk = texture2D(tRb, vRu); vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix), nM = nW;
  if (bld) bk = vec4(0., 0., 0., .25 + .75 * vC.r); else if (bkd) { vec3 no = bk.rgb * 2. - 1.; vec3 nG = nW; nW = normalize(vec3(no.x * vYw.x - no.z * vYw.y, no.y, no.x * vYw.y + no.z * vYw.x)); float sb = smoothstep(1.10, 1.9, vSc); nW = normalize(mix(nW, nG, .50 * sb)); bk.a = mix(bk.a, max(bk.a, .58) * .55 + .45 * .72, sb * .85); /* 放大了用的石头：烘焙的刻痕会摊成一团团糊斑，收掉一多半，细节换成下面那层凿面 */ } // 雕刻过的石头：法线和明暗都从烘焙图集来
  // 大石头：烘焙的细节摊得太开，近看是一大片光面 → 再叠一层岩壁的裂缝和层理（和崖壁同一张图）
  if (slb) { vec3 r5 = texture2D(tRk, vWP.xz / 3.6 + floor(vH * 9.) * .37).rgb; slB = r5.b; nW = normalize(nW + vec3(r5.r * 2. - 1., 0., r5.g * 2. - 1.) * .55 * smoothstep(.4, .9, nW.y)); }
  float big = bld ? .8 : bkd ? smoothstep(1.05, 1.7, vSc) * smoothstep(.90, .55, nW.y) : 0., rb2 = .63; if (big > 0.) { vec2 aw = pow(abs(nW.xz) + 1e-3, vec2(4.)); float sx2 = aw.x / (aw.x + aw.y); vec2 o5 = vec2(floor(vH * 7.), floor(vH * 23.)) * .37; vec4 r2 = mix(texture2D(tRk, vec2(vWP.x, vWP.y * 1.25) / 5.2 + .31 + o5), texture2D(tRk, vec2(vWP.z, vWP.y * 1.25) / 5.2 + .77 + o5), sx2); vec2 g5 = r2.rg * 2. - 1.; nW = normalize(nW - (vec3(1. - sx2, 0., sx2) * g5.x + vec3(0., g5.y, 0.)) * 1.45 * big); rb2 = mix(.63, r2.b, big); if (bld) { vec2 u6 = (abs(nM.x) > abs(nM.z) ? vWP.zy : vWP.xy) / vec2(2.1, 1.7) + o5; vec3 r6 = texture2D(tRk, abs(nM.y) > .75 ? vWP.xz / 2.1 : u6).rgb; vec2 g6 = r6.rg * 2. - 1.; nW = normalize(nW - (abs(nM.x) > abs(nM.z) ? vec3(0., g6.y, g6.x) : vec3(g6.x, g6.y, 0.)) * .62); rb2 = mix(rb2, r6.b, .45); } }
  vec3 w3 = pow(abs(nW), vec3(4.)); w3 /= w3.x + w3.y + w3.z; vec3 q = vWP / (2.6 + vC.a * 26.) + vH * 7.;
  float rk = .62; if (!bkd && !slb) rk = texture2D(tD0, q.zy).b * w3.x + texture2D(tD0, q.xz).b * w3.y + texture2D(tD0, q.xy).b * w3.z; bool nearW = vWP.y < ${f1(this.cfg.level + 3)}; float mo = texture2D(tD1, vWP.xz / 3.3).g, gr = texture2D(tD0, vWP.xz / 1.1).r, en = .5; if (nearW) en = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y * 2.) / 1.9).g; // 看不出来的几次取样省掉：石头不再比旧版慢
  rk = .62 + (rk - .62) * .55; float bs = clamp((bk.a - .25) / .75, 0., 1.); if (bkd) rk = .16 + bs * .92 + (rk - .62) * .16 + (rb2 - .63) * (bld ? 2.4 : 1.5); vec3 c = mix(vec3(.075, .08, .08), (bkd ? mix(vec3(.385, .352, .295), vec3(.355, .345, .315), vH) : mix(vec3(.45, .425, .37), vec3(.42, .415, .39), vH)), clamp(rk * 1.35 - .12, 0., 1.)); c *= .78 + .46 * vC.r; if (bkd && !bld) c *= vec3(1.20, 1.13, 1.02); else if (vC.a < .005) c *= vec3(1.24, 1.12, .96); if (bld) c *= mix(vec3(.84, .74, .58), vec3(1.), smoothstep(.30, .66, vC.r)) * mix(vec3(1.05, .99, .90), vec3(.96, 1., 1.03), vH) * (vSc < 1.2 ? .80 : 1.) * mix(1., .80, smoothstep(.35, .95, dot(nW, uSun))); /* 石头根部、缝里沾着土 */ c = vC.b > .3 && vC.b < .6 ? c * vec3(1.40, 1.22, .98) : mix(c, c * vec3(.40, .47, .56), vC.b); // 礁石：深青灰湿石，和浅色河岸石、石龟都分得开
  float wy = vWP.y + ${this.WL} + uDrop; c *= mix(vec3(1.04, 1.0, .99), vec3(.84, .77, .69), smoothstep(-.15, .65, dot(nW, uSun)));
  c = mix(c, mix(vec3(.052, .082, .022), vec3(.225, .282, .088), gr) , (bld ? smoothstep(.62, .78, nM.y * .80 + nW.y * .20 + (mo - .5) * .46 * smoothstep(.40, .75, nM.y) + (gr - .5) * .34 + (rb2 - .63) * -.7) * (vSc < 1.2 ? smoothstep(.22, .46, mo + (gr - .5) * .5) : 1.) * smoothstep(.54, .66, vC.r) : smoothstep(.56, .80, mix(nW.y, nM.y, bkd ? .72 : 0.) * .80 + mo * .55 + (gr - .5) * .34 - .10)) * smoothstep(.16, .46, wy + (en - .5) * .55 + (gr - .5) * .20) * (.92 - vC.b * .62) * (vC.a > .01 && vC.a < .1 ? smoothstep(.50, .66, texture2D(tD1, vWP.xz / .9 + vH).g * .75 + (1. - vC.r) * .42 + (gr - .5) * .35) * .85 : 1.)); // 踏石：青苔只长几块；平时泡在水里的一截颜色更深
  if (vC.a > .008 && vC.a < .1) { float g3 = texture2D(tD1, vWP.xz / 2.6 + vH * 5.).g, g4 = texture2D(tD0, vWP.xz / .8 + vH * 2.).b; c = mix(vec3(.200, .174, .138), mix(vec3(.318, .278, .220), vec3(.282, .266, .228), vH), smoothstep(.25, .75, texture2D(tD1, vWP.xz / 5.3 + vH * 5.).g * .62 + g3 * .26 + g4 * .12)) * (.88 + .30 * fract(vH * 7.3)) * mix(.66, 1.16, smoothstep(.40, .82, slB)) * (.86 + .28 * texture2D(tD0, vWP.xz / .55 + vH).b); c = mix(c * vec3(.62, .52, .40), c, smoothstep(.55, .97, vC.r)); } // 石板、踏脚石：暖灰，每块深浅不同，边上沾着土
  if (length(vViewPosition) < 18.) c *= mix(vec3(.40, .40, .44), vec3(1.), footAO(vWP));
  if (nearW) { c *= mix(vec3(1.), vec3(.42, .46, .48), smoothstep(.22, .13, wy + (en - .5) * .10)); if (wy < 0. && !(vC.a > .01 && vC.a < .1)) { vec3 q3 = vWP / 2.3; vec3 bed = vec3(.27, .245, .19) * (.80 + .40 * (texture2D(tD1, q3.zy).r * w3.x + texture2D(tD1, q3.xz).r * w3.y + texture2D(tD1, q3.xy).r * w3.z)) * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.6, wy)); c = mix(c, bed, smoothstep(.0, -.34, wy)); c = mix(c, vec3(.050, .120, .112), smoothstep(-.10, -.75, wy) * .80); } // 水线：上面 15 厘米湿的，下面融进水色
    float fl = (1. - smoothstep(.008, .028, wy - .010 * sin(uT * 1.4 + vWP.x * 2.3 + vWP.z * 1.7) - .022 * (en - .5))) * smoothstep(-.03, -.01, wy) * smoothstep(.80, .45, nW.y); c = mix(c, vec3(.74, .82, .82), fl * smoothstep(.40, .62, texture2D(tD1, vec2((vWP.x - vWP.z * .8) / 2.1 + uT * .02, (vWP.z + vWP.x * .6) / 2.1)).g) * smoothstep(.36, .60, texture2D(tD1, vWP.xz * 1.7).r) * .34); } // 贴着石头一圈细白沫
  ${this.cfg.water?.boil ? `c *= mix(vec3(.74, .78, .80), vec3(1.), smoothstep(4., 9., distance(vWP.xz, vec2(${f1(this.cfg.water.boil.at[0])}, ${f1(this.cfg.water.boil.at[1] - 2)}))));` : ''}
  diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = bkd || slb ? normalize((viewMatrix * vec4(nW, 0.)).xyz) : normalize(vNormal); vec3 nonPerturbedNormal = normal;').replace('#include <lights_fragment_end>', ambient('(bkd ? smoothstep(.05, .62, bs) : vC.r)') + ' if (slb) reflectedLight.indirectDiffuse *= vec3(1.66, 1.62, 1.54);');
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRu, vYw; varying float vSc;').replace('#include <project_vertex>', '#include <project_vertex>\nvRu = uv; vYw = normalize(instanceMatrix[0].xz); vSc = length(instanceMatrix[0].xyz);');
    };
    // （浮空岛这一章不放）
    for (const mm of [lm, wm, rm]) { const f0 = mm.onBeforeCompile; mm.onBeforeCompile = (s, r) => { f0.call(mm, s, r); s.fragmentShader = this.edgeFog(s.fragmentShader, 'vWP'); }; }
    // 礁石单独一份材质：漂流时石头从筏边滑到镜头跟前会挡住筏尾，按整块石头到镜头的距离网点淡出，旁边的小石先消失
    const rf = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); rf.customProgramCacheKey = () => this.pre + 'reef';
    rf.onBeforeCompile = (s, r) => { rm.onBeforeCompile.call(rm, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vFd; uniform float uRaftV;').replace('#include <project_vertex>', '#include <project_vertex>\n{ float rs = length(instanceMatrix[1].xyz), rd = distance((modelMatrix * instanceMatrix[3]).xz, cameraPosition.xz); vFd = uRaftV > 0. ? (rs > .7 ? smoothstep(3.9, 4.9, rd) : smoothstep(4.9, 5.9, rd)) : 1.; }'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFd;').replace('void main() {', 'void main() {\n  if (vFd < .995 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) >= vFd) discard;'); };
    const hm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); hm.customProgramCacheKey = () => this.pre + 'hero';
    hm.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.U, T); patchV(s, 0); softEdge(s); heroRockFrag(s, { amb: GL_AMB, foot: GL_FOOT, ambient, level: this.cfg.level, WL: this.WL, even: 0 }); rockKeep(s); s.fragmentShader = this.edgeFog(s.fragmentShader, 'vWP'); };
    // 踏脚石：通用石头的材质，外圈陷在土里（越靠边土色越重，边上高高低低），石面压暗，不再像一张张白片
    const hs = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); hs.customProgramCacheKey = () => this.pre + 'hstep';
    hs.onBeforeCompile = (s, r) => { hm.onBeforeCompile.call(hm, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vSt;').replace('#include <project_vertex>', '#include <project_vertex>\nvSt = position.xz / vec2(.51, .43);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vSt;').replace('diffuseColor.rgb = c;', `{ float en = texture2D(tD1, vWP.xz / 1.3).g, e2 = texture2D(tD1, vWP.xz / .37).g, q = smoothstep(.60, .98, length(vSt) + (en - .5) * .70 + (e2 - .5) * .34); c *= vec3(.80, .765, .70); c = mix(c, vec3(.150, .102, .066) * (.72 + .60 * e2), q * .88); }
  diffuseColor.rgb = c;`); };
    const M = { leaf: lm, grass: gm, rock: rm, wood: wm, reef: rf, hero: hm, hstep: hs, hleaf: null as unknown as THREE.MeshLambertMaterial, hgold: null as unknown as THREE.MeshLambertMaterial, hpine: null as unknown as THREE.MeshLambertMaterial, hlow: null as unknown as THREE.MeshLambertMaterial, hshr: null as unknown as THREE.MeshLambertMaterial };
    for (const [k, look] of [['hleaf', CH1_GREEN], ['hgold', LEAF_GOLD], ['hpine', LEAF_PINE], ['hlow', CH1_LOW], ['hshr', CH1_SHRUB]] as const) { const x = this.mk(new THREE.MeshLambertMaterial({ map: k === 'hpine' ? T.tHP.value as THREE.Texture : k === 'hlow' ? T.tHW.value as THREE.Texture : T.tHL.value as THREE.Texture, alphaTest: .42, side: THREE.DoubleSide })); x.shadowSide = THREE.DoubleSide; x.customProgramCacheKey = () => this.pre + k; // 通用精修的树
      x.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.U, { tD1: T.tD1, tBk: T.tBk }); patchV(s, 0); softEdge(s); heroLeafFrag(s, { amb: GL_AMB, foot: GL_FOOT, ambient, look }); s.fragmentShader = this.edgeFog(s.fragmentShader, 'vWP'); }; M[k] = x; }
    // 布点表 → 每种来源一份矩阵（按 12 米格子排好），再开出每种模型的实例池
    const pl = new Uint32Array(pb, 0, 1)[0], PJ = JSON.parse(new TextDecoder().decode(new Uint8Array(pb, 4, pl))) as Record<string, number>; const dv = new DataView(pb, 4 + pl), N0 = dv.byteLength / 10, F = new Float32Array(N0 * 6); for (let i = 0, b = 0, a = 0; i < N0; i++, b += 10, a += 6) { F[a] = dv.getUint16(b, true) / 128 - 256; F[a + 1] = dv.getUint16(b + 2, true) / 128 - 256; F[a + 2] = dv.getUint16(b + 4, true) / 128 - 256; F[a + 4] = dv.getUint16(b + 6, true) / 3000; F[a + 3] = dv.getUint8(b + 8) / 255 * 6.2831853; F[a + 5] = dv.getUint8(b + 9) / 256; } let o = 0, total = 0;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(); const cap = new Map<string, number>();
    for (const [k, n] of Object.entries(PJ)) {
      const lod = this.lods[k]; const A = F.subarray(o, o += n * 6); if (!lod) { console.warn('环境：没有模型', this.cfg.id, k); continue; }
      const idx = [...Array(n).keys()], ce = lod.kind === 'grass' || lod.r < 1 ? 8 : 20, ck = (i: number) => Math.floor((A[i * 6] + 200) / ce) * 1000 + Math.floor((A[i * 6 + 2] + 200) / ce); idx.sort((a, b) => ck(a) - ck(b));
      const mat = new Float32Array(n * 16), pos = new Float32Array(n * 5), cells: (typeof this.srcs)[number]['cells'] = []; let ca = 0;
      idx.forEach((i, j) => { const a = i * 6, s = A[a + 4]; q.setFromAxisAngle(up, A[a + 3]); if (k !== 'lily' && Math.abs(A[a + 1] - wl - .02) < .012) A[a + 1] -= .025; /* 着色器按这个高度认睡莲（跟着水位走），别的东西错开 */ m4.compose(P.set(A[a], A[a + 1], A[a + 2]), q, S.set(s, s, s)).toArray(mat, j * 16); pos.set([A[a], A[a + 1], A[a + 2], s, A[a + 5]], j * 5);
        if (j === n - 1 || ck(idx[j + 1]) !== ck(i)) { const bx = new THREE.Box3(); let ms = 0; for (let t = ca; t <= j; t++) { bx.expandByPoint(P.fromArray(pos, t * 5)); ms = Math.max(ms, pos[t * 5 + 3]); } const c = bx.getCenter(new THREE.Vector3()), r = bx.getSize(new THREE.Vector3()).length() / 2 + lod.r * ms; cells.push({ x: c.x, y: c.y + lod.r * ms * .5, z: c.z, r, a: ca, b: j + 1 }); ca = j + 1; } });
      if (k === 'cherry') this.cherries = pos;
      this.srcs.push({ lod, mat, pos, cells }); total += n; for (const g of [...lod.near, ...(lod.mid ?? []), ...(lod.far ?? [])]) cap.set(g, (cap.get(g) ?? 0) + n);
      for (const [gs, sh] of [[lod.near, lod.shadow], [lod.mid ?? [], lod.shadow], [lod.far ?? [], false]] as const) for (const g of gs) if (!this.pools.has(g)) this.pools.set(g, { im: Object.assign(new THREE.InstancedMesh(new THREE.BufferGeometry(), M[lod.kind], 0), { castShadow: !!sh }), n: 0, cap: 0, sh: 0, farN: 0, farA: null });
    }
    for (const [g, p] of this.pools) {
      const G = geo.get(g)!, kind = p.im.material as THREE.Material; const c = Math.min(cap.get(g)!, kind === gm ? 9000 : 1200); const im = new THREE.InstancedMesh(G, kind, c); im.name = this.pre + '' + g; im.count = 0; im.frustumCulled = false; im.castShadow = p.im.castShadow; im.receiveShadow = true; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); p.im.dispose(); p.im = im; p.cap = c; this.group.add(im);
      if (im.castShadow) { p.farA = new Float32Array(c * 16); let keep = 0; im.onBeforeShadow = () => { keep = im.count; im.count = p.sh; }; im.onAfterShadow = () => { im.count = keep; }; } // 影子只画近处的：远处实例本来就在阴影范围外
    }
    if (this.cfg.ducks) for (const [n, c] of [['duck', 1], ['duckS', 3]] as const) { const g = geo.get(n); if (!g) break; const im = new THREE.InstancedMesh(g, wm, c); im.name = this.pre + n; im.frustumCulled = false; im.receiveShadow = true; this.group.add(im); this.steps.push(im); this.duck.push(im); }
    this.info.instances = total;
  }
  private lastLite = false; private lastA = 0;
  private wide = new THREE.PerspectiveCamera(); private fr = new THREE.Frustum(); private pm = new THREE.Matrix4();
  /** 镜头挪了 0.7 米或转了约 2 度才重算一次（视锥放宽了一点，中间几帧不会露馅） */
  cull(cam: THREE.PerspectiveCamera) {
    { const l = this.group.parent?.parent?.getObjectByName('life'); if (l) for (const c of l.children) if (c.visible && c.name.startsWith('life_butterflies')) { c.visible = false; this.lifeBf.push(c); } } // 第一章那群围着领队飞的蝴蝶会贴到镜头上，这一章用自己的（立体蝴蝶可能晚到，每帧看一眼）
    if (!this.ready || this.dead) return; const lite = this.lite; if (lite !== this.lastLite || cam.aspect !== this.lastA) { this.lastLite = lite; this.lastA = cam.aspect; this.lastP.set(1e9, 0, 0); }
    this.U.uCamL.value.copy(cam.position).sub(this.o.origin);
    const O = this.o.origin, p = cam.position; if (this.lastP.distanceToSquared(p) < .5 && Math.abs(this.lastQ.dot(cam.quaternion)) > .99985) return; this.lastP.copy(p); this.lastQ.copy(cam.quaternion);
    const f0 = cam.fov; const wide = this.wide; wide.copy(cam, false); wide.fov = Math.min(110, f0 + 7); wide.updateProjectionMatrix(); wide.updateMatrixWorld(); this.pm.multiplyMatrices(wide.projectionMatrix, wide.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm);
    const cx = p.x - O.x, cy = p.y - O.y, cz = p.z - O.z, pl = this.fr.planes; for (const q of this.pools.values()) { q.n = 0; q.sh = 0; q.farN = 0; }
    const vis = (x: number, y: number, z: number, r: number) => { const X = x + O.x, Y = y + O.y, Z = z + O.z; for (let i = 0; i < 6; i++) { const n = pl[i]; if (n.normal.x * X + n.normal.y * Y + n.normal.z * Z + n.constant < -r) return false; } return true; };
    for (const s of this.srcs) {
      const L = s.lod, sh = L.shadow ? 26 : 0;
      for (const c of s.cells) {
        const d0 = Math.hypot(c.x - cx, c.y - cy, c.z - cz) - c.r; if (d0 > L.max || (d0 > sh && !vis(c.x, c.y, c.z, c.r))) continue;
        for (let i = c.a; i < c.b; i++) {
          const k = i * 5, x = s.pos[k], y = s.pos[k + 1], z = s.pos[k + 2], sc = s.pos[k + 3], rd = s.pos[k + 4], d = Math.hypot(x - cx, y - cy, z - cz);
          if (d > L.max || (L.kind === 'grass' && ((d > 16 && rd > 1.12 - (d - 16) / 30) || (lite && rd > .5)))) continue; const R = L.r * sc; if (d - R > sh && !vis(x, y + R * .5, z, R)) continue;
          const set = L.far && d > L.lod! * (L.kind === 'rock' || L.kind === 'hero' ? .5 + sc : 1) ? L.far : L.mid && d > L.midAt! * (.5 + sc) ? L.mid : L.near, q = this.pools.get(set[(rd * 997 | 0) % set.length])!;
          if (q.n + q.farN >= q.cap) continue; const far = !!q.farA && d > 42; const dst = far ? q.farA! : (q.im.instanceMatrix.array as Float32Array), src = s.mat; let o = (far ? q.farN++ : q.n++) * 16, j = i * 16; for (const e = j + 16; j < e; j++, o++) dst[o] = src[j];
        }
      }
    }
    let n = 0, t = 0; for (const q of this.pools.values()) { q.sh = q.n; if (q.farA && q.farN) { (q.im.instanceMatrix.array as Float32Array).set(q.farA.subarray(0, q.farN * 16), q.n * 16); q.n += q.farN; } q.im.count = q.n; q.im.visible = q.n > 0; q.im.instanceMatrix.clearUpdateRanges(); q.im.instanceMatrix.addUpdateRange(0, q.n * 16); q.im.instanceMatrix.needsUpdate = true; n += q.n; t += q.n * q.im.geometry.index!.count / 3; } this.info.drawn = n; this.info.drawnTris = t;
  }

  // ------------------------------------------------------------ 水
  private water(T: U, up: number[][]) {
    const PR = this.cfg.water!.probes ?? []; PR.forEach((p, i) => { this.RU['uR' + i] = { value: null }; }); if (PR.length) { this.RU.uRp = { value: PR.map((p) => new THREE.Vector3(...p)) }; this.RU.uHasR = { value: 0 }; }
    const W = this.cfg.water!, path = this.o.path ?? [], lane = W.lane && path.length > 1 ? W.lane : null, st = W.stones, N = 24, pts = (this.o.foam ?? []).slice(0, N); while (pts.length < N) pts.push(new THREE.Vector3(9999, 9999, .01));
    const mk = (fix: '' | 'up' | 'pool') => {
      const m = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true })); m.customProgramCacheKey = () => this.pre + 'water_' + fix;
      m.onBeforeCompile = (s) => {
        softEdge(s, .5); Object.assign(s.uniforms, T, this.U, this.RU, { uP: { value: pts }, uPath: { value: path.length ? path : [new THREE.Vector2()] } });
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.)).xyz;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP; uniform vec4 uRaft; uniform float uRaftV; uniform sampler2D tFlow, tWatN, tD1, tCloud; uniform float uT, uDrop; uniform vec2 uO; uniform vec3 uP[${N}], uSun, uSunC; uniform vec2 uPath[${Math.max(1, path.length)}]; ${GL_AMB} vec3 gN; float gF, gS, shoreA = 1.;${PR.length ? `
uniform samplerCube ${PR.map((_, i) => 'uR' + i).join(', ')}; uniform vec3 uRp[${PR.length}]; uniform float uHasR;
vec3 refl(vec3 P, vec3 R, float lod){ vec3 a = vec3(0.); float w = 1e-4, q, m = 1e9; vec3 d;${PR.map((_, i) => ` d = P - uRp[${i}]; m = min(m, dot(d.xz, d.xz));`).join('')}${PR.map((_, i) => ` d = P - uRp[${i}]; q = exp((m - dot(d.xz, d.xz)) / 230.); if (q > .03) { vec3 s = textureLod(uR${i}, normalize(R * max(13., length(d.xz) * 1.3) + d * vec3(1., 0., 1.)), lod).rgb; a += ${(window as any).__qhdReflCap ? 's' : 's * s * 4.'} * q; w += q; }`).join('')} return w > .02 ? a / w : vec3(-1.); }` : ''}`)
          .replace('#include <map_fragment>', `vec2 lp = vWP.xz - uO, uv = ${this.UV};
  ${fix === '' ? 'vec4 F = texture2D(tFlow, uv); vec2 v = F.rg * 2. - 1.; float dep = F.b * F.b * 3. - uDrop, rap = F.a; if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) { v = vec2(.12, .04); dep = 3.; rap = 0.; }' : fix === 'up' ? 'vec2 v = vec2(.1, .8); float dep = .55, rap = .25;' : 'vec2 v = vec2(.05, .03); float dep = .75, rap = 0.;'}
  float p0 = fract(uT * .28), p1 = fract(uT * .28 + .5), wk = abs(p0 * 2. - 1.); vec2 wuv = lp / 4.6, vv = v * 1.15;
  vec3 a0 = texture2D(tWatN, wuv - vv * p0).rgb, a1 = texture2D(tWatN, wuv + .37 - vv * p1).rgb, a2 = texture2D(tWatN, lp / 1.7 - v * uT * .16 + vec2(uT * .02, .3)).rgb, a3 = texture2D(tWatN, lp / 19. + uT * .006).rgb;
  vec3 wv = mix(a0, a1, wk); vec2 sl = (wv.rg - .5) * (1. + rap * 1.6) + (a2.rg - .5) * .55 + (a3.rg - .5) * .7; float cdist = length(vViewPosition); sl *= mix(1., .24, smoothstep(10., 60., cdist));
  gN = normalize(vec3(-sl.x * .62, 1., -sl.y * .62)); float h = mix(wv.b, a2.b, .35);
  vec2 vd = v / max(length(v), 1e-3); float clr = 0.; // 踏石上方的水变清：一眼看出水下有一排石头
  // 泡沫：岸边一圈 + 急流 + 石头周围
  float fo = 0.; ${fix === '' ? `float sh = (1. - smoothstep(0., .10, dep)) * mix(.30, 1., smoothstep(.40, .56, a2.b)); float shw = texture2D(tD1, lp / 9.).g; fo = sh * smoothstep(.36, .62, h + sh * .42 - .30 + shw * .34 + .07 * sin(uT * 1.1 - dep * 16.)) * .46; float lane = 9.; ${lane ? `if (lp.y > ${f1(lane.from)}) for (int i = 0; i < ${path.length - 1}; i++) { vec2 a = uPath[i], b = uPath[i + 1], ab = b - a; float k = clamp(dot(lp - a, ab) / dot(ab, ab), 0., 1.); lane = min(lane, length(lp - a - ab * k)); }` : ''}
  if (rap > .03) { vec2 g1 = dFdx(wuv) * 1.3, g2 = dFdy(wuv) * 1.3, sd = vd * .13, fv = vd * .85; float s0 = 0., s1 = 0.; for (int k = 0; k < 4; k++) { vec2 o = sd * (float(k) - 1.5); s0 += textureGrad(tWatN, wuv * 1.3 + o - fv * p0, g1, g2).b; s1 += textureGrad(tWatN, wuv * 1.3 + .5 + o - fv * p1, g1, g2).b; } float s = mix(s0, s1, wk) * .25; // 顺着流向取平均 → 拉长的水纹；两段交替推进，不会越拉越歪
    fo = max(fo, smoothstep(.535, .66, s + (rap - .7) * .06 + (texture2D(tD1, lp / 11. - vd * uT * .02).g - .5) * .22) * smoothstep(.05, .5, rap) * mix(.14, 1., smoothstep(.5, 1.9, lane)) * mix(.08, 1., smoothstep(.46, .62, a2.b)) * .66); }
  if (uRaftV > 0.) { vec2 q = lp - uRaft.xy; float al = dot(q, uRaft.zw), si = abs(dot(q, vec2(-uRaft.w, uRaft.z))); float hull = length(max(vec2(si, abs(al)) - vec2(1.0, 1.35), 0.)); fo = max(fo, smoothstep(.40, .02, hull + (a2.b - .5) * .7) * smoothstep(.40, .60, h + .05) * .72); float bk = -al - 1.0; if (bk > 0. && bk < 11.) { float arm = si - (1.05 + bk * .30); fo = max(fo, exp(-arm * arm / (.035 + bk * .018)) * smoothstep(10., 1., bk) * smoothstep(.42, .66, h * .7 + a2.b * .5) * .72 * uRaftV); fo = max(fo, smoothstep(1.0 + bk * .1, .2, si) * smoothstep(3.0, .2, bk) * smoothstep(.46, .62, a2.b) * .38 * uRaftV); } }
  ${W.boil ? `if (lp.y < ${f1(W.boil.z)}) fo = max(fo, (1. - smoothstep(1.4, 4.6, distance(lp * vec2(.75, 1.), vec2(${f1(W.boil.at[0])}, ${f1(W.boil.at[1])})))) * smoothstep(.44, .64, h + .16 + .10 * (a3.b - .5)) * mix(.62, .95, smoothstep(.45, .7, h)) * smoothstep(.30, .56, texture2D(tWatN, lp / 1.05 - vec2(uT * .03, uT * .05)).b * .55 + a2.b * .45)); if (lp.y < ${f1(W.boil.z + 6)}) { float bd = distance(lp * vec2(.85, 1.), vec2(${f1(W.boil.at[0] * .85)}, ${f1(W.boil.at[1])})) + (a3.b - .5) * 1.6; fo = max(fo, smoothstep(.62, .95, sin(bd * 2.5 - uT * 1.5)) * smoothstep(9., 4., bd) * smoothstep(2.2, 3.4, bd) * smoothstep(.46, .64, texture2D(tWatN, lp / 1.3 + vec2(uT * .02, -uT * .03)).b * .5 + a2.b * .5) * .55); }` : ''} // 瀑布脚下：一圈白沫 + 往外推的几圈
  ${st ? `int i0 = abs(lp.y - ${f1(st.z)}) < ${f1(st.half)} ? 0 : ${st.n}, i1 = lp.y > ${f1(st.restFrom)} ? ${N} : ${st.n};` : `int i0 = 0, i1 = ${pts.length && (this.o.foam ?? []).length ? N : 0};`} // 踏石 12 个点只在踏石附近算，礁石那些只在下游算
  for (int i = i0; i < i1; i++) { vec2 d = lp - uP[i].xy; float al = dot(d, vd); float st = step(uP[i].z, 1.); float r = length(d - v * max(al, 0.) * mix(.45, .10, st)); float q = r / (uP[i].z * mix(.80, 1., st)); float ring = smoothstep(.55, .84, q) * (1. - smoothstep(.86, mix(1.16, 1.35, st), q)); ring *= mix(1., smoothstep(.15, .75, dot(d, vd) / max(length(d), .01)) * smoothstep(.40, .58, a2.b) * .62, st); fo = max(fo, ring * smoothstep(mix(.40, .50, st), .70, h * .8 + ring * .24) * .9); clr = max(clr, st * (1. - smoothstep(.75, 1.9, q))); } // 只在石头外圈起沫，不盖住石头本身` : fix === 'up' ? 'fo = smoothstep(.56, .72, h) * .5;' : ''}
  dep = mix(dep, .16, clr); float dk = 1. - exp(-max(dep, 0.) * 1.15); vec3 c = mix(${v3(this.look.waterShallow)}, ${v3(this.look.waterDeep)}, dk);
  ${fix === '' ? `float pd = lane; c = mix(c * 1.12, c * vec3(.62, .74, .82), (1. - smoothstep(1., 4., pd)) * ${lane ? `smoothstep(${f1(lane.from)}, ${f1(lane.from + 6)}, lp.y)` : '0.'});` : ''}
  ${W.boil ? `c = mix(c, mix(vec3(.205, .330, .255), vec3(.022, .108, .112), dk), smoothstep(${f1(W.boil.z + 9)}, ${f1(W.boil.z)}, lp.y));` : ''}
  if (uRaftV > 0.) { vec2 q = lp - uRaft.xy; float hl = length(max(vec2(abs(dot(q, vec2(-uRaft.w, uRaft.z))), abs(dot(q, uRaft.zw))) - vec2(.9, 1.25), 0.)); float hs = 1. - smoothstep(0., .60, hl); c = mix(c, vec3(.022, .075, .086), hs * .62); dk = max(dk, hs * .97); }
  float shore = 1.; ${fix === '' ? 'shore = smoothstep(.02, .20, dep);' : fix === 'pool' && W.pools ? `{ vec2 pq = abs(lp - vec2(${f1(W.pools[0].x)}, ${f1(W.pools[0].z)})) - vec2(${f1(W.pools[0].w / 2 - .8)}, ${f1(W.pools[0].d / 2 - .8)}) + 2.4; float pd2 = length(max(pq, 0.)) + min(max(pq.x, pq.y), 0.) - 2.4 + (texture2D(tD1, lp / 2.9).g - .5) * 1.7 + (texture2D(tD1, lp / 1.1).g - .5) * .35; shore = smoothstep(.16, -.30, pd2); fo = max(fo, smoothstep(.22, .02, abs(pd2 + .06)) * smoothstep(.40, .58, a2.b) * .5); }` : ''} // 筏底下的软影子
  c *= .85 + h * .3; gF = fo; diffuseColor.rgb = mix(c, vec3(.74, .82, .81), fo); diffuseColor.a = max(max(mix(.10, .88, 1. - exp(-max(dep, 0.) * 1.45)), (dk - .9) * 9.6 * step(.5, uRaftV + .2)), fo * .95); gS = 1.; shoreA = shore;`)
          .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
          .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { vec3 V = normalize(cameraPosition - vWP); float nv = clamp(dot(gN, V), 0., 1.); float fr = .035 + .75 * pow(1. - nv, 4.5); vec3 R = reflect(-V, gN); R.y = abs(R.y);
    vec3 sky = mix(${v3(this.look.reflect[0])}, ${v3(this.look.reflect[1])}, smoothstep(.02, .55, R.y)); // 天光倒影
    { float ra = atan(R.z, R.x) / 6.2831853; vec4 rc = textureLod(tCloud, vec2(ra + uT * .00012, 1. - asin(clamp(R.y, 0., 1.)) / 1.0472), 2.5); sky = mix(sky, mix(vec3(.34, .46, .60), vec3(.86, .86, .82), rc.r), rc.g * .75); float tl = .17 + .10 * textureLod(tD1, vec2(ra * 9., .3), 0.).g + .05 * textureLod(tD1, vec2(ra * 31., .7), 0.).g; sky = mix(sky, mix(vec3(.045, .10, .035), vec3(.10, .19, .075), smoothstep(.05, .22, R.y)), smoothstep(tl + .05, tl - .05, R.y) * .72); } // 倒影：云、岸边树林的轮廓
    ${PR.length ? `if (uHasR > .5) { vec3 Rr = reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .62 * smoothstep(7., 38., length(vViewPosition))))); vec3 rr = refl(vWP - vec3(uO.x, 0., uO.y), normalize(vec3(Rr.x, max(abs(Rr.y), .015), Rr.z)), 1. + 1.5 * smoothstep(20., 70., length(vViewPosition))); if (rr.x >= 0.) { sky = max(rr, vec3(.040, .085, .090)); fr = .05 + .82 * pow(1. - nv, 3.4); } } // 真的倒影：岸上的树、石头、天空` : ''}
    float sd = max(dot(reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .55 * smoothstep(6., 30., length(vViewPosition))))), uSun), 0.); vec3 glint = uSunC * (pow(sd, 420.) * 10. + pow(sd, 36.) * .16);
    float lit = clamp(dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(diffuseColor.rgb, vec3(.333)), 1e-3) * .8, .25, 1.);
    reflectedLight.indirectDiffuse = diffuseColor.rgb * uAmbS * 1.15; reflectedLight.directDiffuse *= .75; float k = fr * (1. - gF);
    totalEmissiveRadiance += sky * k * .95 + glint * (1. - gF) * lit; diffuseColor.a = max(diffuseColor.a, min(1., k * 1.1)) * shoreA; }`);
      };
      return m;
    };
    if (lane) { const n = 56, pos: number[] = [], fa: number[] = [], idx: number[] = [], hx = 1.06, hz = 1.46; let len = 0, px = 0, pz = 0; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), k = 1 / Math.pow(Math.pow(Math.abs(c) / hx, 7) + Math.pow(Math.abs(s) / hz, 7), 1 / 7), x = c * k, z = s * k; if (i) len += Math.hypot(x - px, z - pz); px = x; pz = z; pos.push(x + c * .26, -.02, z + s * .26, x + c * .09, .03, z + s * .09, x - c * .02, .155, z - s * .02); fa.push(len, 0, len, .5, len, 1); if (i) for (const q of [0, 1]) { const b = i * 3 + q; idx.push(b - 3, b - 2, b, b, b - 2, b + 1); } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(fa, 2)); g.setIndex(idx); this.geos.push(g); const m = this.mk(new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { tWatN: T.tWatN, uT: this.U.uT } as Record<string, THREE.IUniform>, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
        fragmentShader: `varying vec2 vU; uniform sampler2D tWatN; uniform float uT; void main(){ float n = texture2D(tWatN, vec2(vU.x * .55 + uT * .05, vU.y * .22 - uT * .10)).b * .6 + texture2D(tWatN, vec2(vU.x * 1.4 - uT * .08, vU.y * .3 + uT * .13)).b * .4; float br = smoothstep(.36, .50, texture2D(tWatN, vec2(vU.x * .21 - uT * .03, .37)).b); float a = smoothstep(.40 + vU.y * .22, .52 + vU.y * .20, n + .06) * smoothstep(.04, .42, vU.y) * br, t = smoothstep(.10, .45, vU.y) * smoothstep(.98, .55, vU.y + (n - .5) * .5) * .55; gl_FragColor = vec4(mix(vec3(.060, .215, .235), vec3(.80, .90, .91), a / max(a + t * (1. - a), 1e-3)), (a + t * (1. - a)) * .92);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` })); const ringM = this.mk(new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { tWatN: T.tWatN, uT: this.U.uT } as Record<string, THREE.IUniform>, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
        fragmentShader: `varying vec2 vU; uniform sampler2D tWatN; uniform float uT; void main(){ float n = texture2D(tWatN, vec2(vU.x * .42 + uT * .03, vU.y * .10 - uT * .04)).b; float a = smoothstep(.05, .35, vU.y) * smoothstep(1., .45 + (n - .5) * .9, vU.y) * smoothstep(.30, .52, n + .10); gl_FragColor = vec4(vec3(.80, .90, .91), a * .82);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
      const o = this.skirt = new THREE.Mesh(g, m); o.name = this.pre + 'raft_foam'; o.visible = false; o.renderOrder = 2; o.frustumCulled = false; this.group.add(o); this.ringOf = (x, y, z, ry, hx, hz, e = 2) => { const n = 40, P: number[] = [], F: number[] = [], I: number[] = [], b = .05 + .10 * Math.min(1, Math.max(hx, hz)); let L = x * 7 + z * 3; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), k = 1 / Math.pow(Math.pow(Math.abs(c) / hx, e) + Math.pow(Math.abs(s) / hz, e), 1 / e); P.push(c * k * .9, 0, s * k * .9, c * k + c * b * .35, 0, s * k + s * b * .35, c * k + c * b, 0, s * k + s * b); F.push(L, 0, L, .4, L, 1); L += (Math.max(hx, hz) + b) * Math.PI * 2 / n; if (i) for (const q of [0, 1]) { const v = i * 3 + q; I.push(v - 3, v - 2, v, v, v - 2, v + 1); } }
      const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); rg.setAttribute('uv', new THREE.Float32BufferAttribute(F, 2)); rg.setIndex(I); this.geos.push(rg); const r = new THREE.Mesh(rg, ringM); r.name = this.pre + 'ring'; r.position.set(x, y, z); r.rotation.y = ry; r.renderOrder = 2; this.group.add(r); return r; }; for (const [x, z, hx, hz = hx, y = this.cfg.level] of (W.rings ?? [])) this.ringOf(x, y + .012, z, hx === hz ? x * 3 : 0, hx, hz, hx > .4 ? 2.6 : 2); } // 筏身四周一圈翻起来的碎沫，盖住圆木的下半截
    const w = this.o.water; const main = mk(''); this.waterMat = main;
    this.attachWater = () => { if (!w) return; const g = new THREE.PlaneGeometry(700, 700, 1, 1); this.geos.push(g); w.geometry = g; w.material = main; w.receiveShadow = true; w.renderOrder = 1; };
    // 单独的静水池
    if (W.pools?.length) { const pm = mk('pool'); for (const q of W.pools) { const g = new THREE.PlaneGeometry(q.w, q.d); this.geos.push(g); const p = new THREE.Mesh(g, pm); p.name = this.pre + 'pool_water'; p.rotation.x = -Math.PI / 2; p.position.set(q.x, q.y, q.z); p.receiveShadow = true; p.renderOrder = 1; this.group.add(p); } }
    // 上游水带
    if (W.upstream && up.length > 1) { const rows = up.filter((r) => r[2] - r[1] < 12), pos: number[] = [], idx: number[] = []; const last = rows[rows.length - 1]; rows.push([-60.35, last[1] + .5, last[2] - .1]);
      rows.forEach(([z, a, b], i) => { pos.push(a, 7.1, z, b, 7.1, z); if (i) idx.push(i * 2 - 2, i * 2, i * 2 - 1, i * 2 - 1, i * 2, i * 2 + 1); }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(idx); this.geos.push(g); const m = new THREE.Mesh(g, mk('up')); m.name = this.pre + 'upstream'; m.renderOrder = 1; this.group.add(m);
      this.falls(last[1] + .5, last[2] - .1, T); }
  }
  /** 瀑布：分成粗细不一的三股（中间露出石头），水先平着流过崖口再弯下来；每股前后两层，竖条纹往下跑；脚下一团团圆的水雾 */
  private falls(x0: number, x1: number, T: U) {
    const nx = 12, ny = 20, pos: number[] = [], at: number[] = [], idx: number[] = [], W = x1 - x0, ST = [[.04, .42, .10], [.46, .82, .42], [.74, 1.02, .0]], SHEET = [[-.01, 1.08, -.10]];
    for (let l = 0; l < 2; l++) (l ? ST : SHEET).forEach(([a, b, dz], n) => { const base = pos.length / 3, w = (b - a) * W, cx = x0 + (a + b) / 2 * W;
      for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, t = j / ny, k = Math.max(0, (t - .16) / .84), lip = Math.min(1, t / .16); const y = k > 0 ? 7.03 - 7.55 * k * k : 7.14 - .11 * lip * lip, z = -60.5 + 1.35 * lip + 3.9 * k + dz * (.3 + k * .7), c = 1 - (2 * u - 1) ** 2, wd = w * (1 + k * k * (l ? .26 + n * .10 : .20) + l * .02);
        pos.push(cx + (u - .5) * wd + (wd - w) * (l ? .5 : .5) * (n === 0 ? 1 : 0) + .06 * Math.sin(k * 9 + n * 2) * k, y + .07 * Math.max(0, 1 - k * 3) + c * (.05 - .27 * Math.max(0, 1 - k * 3)), z + c * (.16 + .42 * k) * Math.min(1, w) + .10 * Math.sin(u * 8 + n * 3 + l) * k + l * .14); at.push(u, t, (u - .5) * wd + n * 3.7 + l * 1.9, l); }
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = base + j * (nx + 1) + i; idx.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('fa', new THREE.Float32BufferAttribute(at, 4)); g.setIndex(idx); this.geos.push(g);
    const m = this.mk(new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true }));
    m.onBeforeCompile = (s) => { Object.assign(s.uniforms, T, { uT: this.U.uT }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 fa; varying vec4 vF;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvF = fa;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tWatN; uniform float uT; varying vec4 vF;').replace('#include <map_fragment>', `
  float t = vF.y, k = max(0., (t - .16) / .84), kk = k * k; float s1 = texture2D(tWatN, vec2(vF.z * .30, t * .20 - uT * .36)).b, s2 = texture2D(tWatN, vec2(vF.z * .85 + .3, t * .34 - uT * .58)).b, s3 = texture2D(tWatN, vec2(vF.z * .5, t * .9 - uT * .8)).b; float s = s1 * .5 + s2 * .5;
  float ed = min(vF.x, 1. - vF.x), eg = smoothstep(0., .13 + .18 * s2 * (.3 + k), ed);
  vec3 c = mix(vec3(.20, .50, .60), vec3(.46, .76, .84), smoothstep(.34, .54, s)); c = mix(c, vec3(.76, .87, .88), smoothstep(.52, .68, s + .07 * smoothstep(.02, .16, k) * (1. - k) * (1. - k) + .05 * (1. - eg)) * .92); c = mix(c, vec3(.82, .91, .91), smoothstep(.80, 1.05, k + (s3 - .5) * .35)); c = mix(c, vec3(.16, .52, .58), (1. - smoothstep(.10, .24, t)) * .55);
  float a = vF.w < .5 ? eg * .97 : eg * smoothstep(.50, .60, s2 + .06 * k) * .85; diffuseColor.rgb = c; diffuseColor.a = a * smoothstep(0., .05, t);`); };
    const f = new THREE.Mesh(g, m); f.name = this.pre + 'falls'; f.renderOrder = 2; this.group.add(f);
    const bg = this.geoMap.get('blockB'); if (bg && this.rockMat) { const L = [[-.24, 2.9, -57.55, .80, .4], [-.36, 4.6, -58.6, .85, 1.7], [-.40, .9, -56.9, .80, 1.1], [.46, 6.66, -59.4, .50, .3], [.86, 6.74, -59.4, .40, -.4], [-.34, 6.65, -59.7, .85, .5], [1.32, 6.75, -59.8, .80, -.5], [1.2, -.35, -56.6, .75, .2], [-.2, -.4, -56.8, .85, 2.6]], im = new THREE.InstancedMesh(bg, this.rockMat, L.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(); // 崖口分水的石头、脚下被水冲着的石头
      L.forEach(([u, y, z, sc, yw], i) => im.setMatrixAt(i, m4.compose(new THREE.Vector3(x0 + u * W, y, z), q.setFromEuler(new THREE.Euler(.12 * Math.sin(i * 3), yw, .14 * Math.cos(i * 5))), new THREE.Vector3(sc, sc, sc)))); im.name = this.pre + 'falls_rocks'; im.receiveShadow = true; this.group.add(im); this.steps.push(im); }
    { const pg = new THREE.PlaneGeometry(9.6, 4.8); this.geos.push(pg); const rm = this.mk(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; void main(){ vU = vec2(uv.x * 2. - 1., uv.y); vec4 mv = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mv; }', fragmentShader: `varying vec2 vU; void main(){ float r = length(vU), t = (r - .74) / .20; if (t < 0. || t > 1.) discard; vec3 c = clamp(abs(fract((1. - t) * .78 + vec3(0., .6667, .3333)) * 6. - 3.) - 1., 0., 1.); float a = smoothstep(0., .25, t) * smoothstep(1., .75, t) * smoothstep(.10, .62, vU.y); gl_FragColor = vec4(mix(c, vec3(dot(c, vec3(.33))), .25) * a * .085, 1.); }` }));
      const p = new THREE.Mesh(pg, rm); p.name = this.pre + 'rainbow'; p.position.set(x0 + W * .5 + 1.2, 2.3, -53.6); p.renderOrder = 4; this.group.add(p); } // 水雾上一道淡彩虹
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d')!; for (const [x, y, r, a] of [[64, 70, 58, .8], [38, 78, 38, .6], [92, 80, 36, .6], [52, 46, 40, .6], [82, 50, 38, .6]]) { const gr = c.createRadialGradient(x, y - r * .15, r * .1, x, y, r); gr.addColorStop(0, `rgba(255,255,255,${a * .62})`); gr.addColorStop(.5, `rgba(248,253,255,${a * .24})`); gr.addColorStop(1, 'rgba(235,247,252,0)'); c.fillStyle = gr; c.fillRect(0, 0, 128, 128); } const mt = new THREE.CanvasTexture(cv); mt.colorSpace = THREE.SRGBColorSpace; this.tex.push(mt);
    const sm = this.mk(new THREE.SpriteMaterial({ map: mt, color: 0xffffff, transparent: true, opacity: .34, depthWrite: false })); sm.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <logdepthbuf_vertex>', '#include <logdepthbuf_vertex>\n{ vec4 pz = projectionMatrix * (mvPosition + vec4(0., 0., 3.2, 0.)); gl_Position.z = pz.z / pz.w * gl_Position.w; }'); }; // 深度往镜头拉 1.8 米：雾团不会被岩壁切出一条直边
    for (let i = 0; i < 9; i++) { const sp = new THREE.Sprite(sm); sp.name = this.pre + 'mist'; const h = 1.5 + (i * 37 % 10) * .16; sp.scale.set(h * 1.55, h, 1); sp.position.set(x0 + W * (-.30 + i * .20), .22 + (i * 53 % 10) * .085, -55.2 + (i * 29 % 10) * .11); sp.renderOrder = 3; sp.userData.y = sp.position.y; sp.userData.p = i * 1.7; this.group.add(sp); this.mist.push(sp); }
  }
  private mist: THREE.Sprite[] = [];
  /** 给水里的东西加一圈碎沫（水线位置、朝向、半宽比例） */
  /** 贴着水面的一圈白沫：hx、hz 是那件东西在水线处的半宽，e 越大越方 */
  ringOf: ((x: number, y: number, z: number, ry: number, hx: number, hz: number, e?: number) => THREE.Mesh) | null = null;

  // ------------------------------------------------------------ 天空、远山
  private skyAndHills(T: U, leafT: THREE.Texture) {
    const g = new THREE.SphereGeometry(1, 32, 20, 0, Math.PI * 2, 0, Math.PI * .62); this.geos.push(g);
    const m = this.mk(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...T, ...this.U } as Record<string, THREE.IUniform>, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * position * 100., 1.); gl_Position.z = gl_Position.w; }',
      fragmentShader: `varying vec3 vD; uniform sampler2D tCloud, tD1; uniform float uT; uniform vec3 uSun, uSunC;
void main(){ vec3 d = normalize(vD); float y = max(d.y, 0.); vec3 c = mix(${v3(this.look.sky[0])}, ${v3(this.look.sky[1])}, smoothstep(0., .12, y)); c = mix(c, ${v3(this.look.sky[2])}, smoothstep(.10, .55, y));
  float sd = max(dot(d, uSun), 0.); c += uSunC * (pow(sd, 1200.) * 5. + pow(sd, 60.) * .20 + pow(sd, 8.) * .05);
  // 高空薄云 + 一圈手绘积云（贴图：R 受光，G 厚度），慢慢往下风漂
  vec2 p = d.xz / (y + .22); float ci = texture2D(tD1, p * .10 + uT * .0004).g * .6 + texture2D(tD1, p * vec2(.31, .16) + .4).g * .4; c = mix(c, vec3(.86, .92, .96), smoothstep(.52, .80, ci) * smoothstep(.12, .4, y) * .42);
  float az = atan(d.z, d.x) / 6.2831853, el = asin(clamp(d.y, -1., 1.)) / 1.0472; vec2 gx = dFdx(d.xz), gy = dFdy(d.xz); vec4 cl = textureGrad(tCloud, vec2(az + uT * .00012, 1. - el), gx * .16, gy * .16) * step(0., el);
  float lt = cl.r; vec3 cc = mix(${v3(this.look.cloud[0])}, ${v3(this.look.cloud[1])}, smoothstep(.36, .93, lt)); cc += uSunC * pow(sd, 6.) * .10; cc = mix(cc, ${v3([this.look.sky[0][0], this.look.sky[0][1] - .02, this.look.sky[0][2]])}, .30 * smoothstep(.10, .0, y)); c = mix(c, cc, cl.g * ${f1(.96 * this.look.cloudAmount)});
  gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
    const s = new THREE.Mesh(g, m); s.name = this.pre + 'sky'; s.frustumCulled = false; s.renderOrder = 8; this.sky = s; this.group.add(s);
    // 远山：三层，越远越淡越蓝；顶上带雪白和林线，顶点色画
    const hc = this.cfg.hills ?? { x: 0, z: 0, dense: 99 }, pos: number[] = [], hh: number[] = [], idx: number[] = [], wood: number[][] = []; const rnd = (i: number, k: number) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
    const vn = (x: number, k: number, per: number) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return rnd(((i % per) + per) % per, k) * (1 - u) + rnd((((i + 1) % per) + per) % per, k) * u; };
    [[330, 106, 40, 5], [235, 62, 34, 9], [168, 30, 30, 13]].forEach(([R, H, seg0, per], k) => {
      const seg = seg0 * (k === 2 ? 5 : 8), rows = k === 2 ? 7 : 5, base = pos.length / 3;
      const hAt = (t: number) => { const rid = 1 - Math.abs(vn(t * per, k, per) * 2 - 1), r2 = 1 - Math.abs(vn(t * per * 3, k + 29, per * 3) * 2 - 1); return k ? H * (.32 + .55 * rid * vn(t * per * 2, k + 7, per * 2) + .30 * vn(t * per * 4, k + 11, per * 4) + .12 * vn(t * per * 11, k + 17, per * 11) + (k === 1 ? .07 * vn(t * per * 19, 43, per * 19) : 0)) : H * (.20 + .80 * Math.pow(rid, 1.7) * (.45 + .55 * vn(t * per * 2, 7, per * 2)) + .24 * r2 * r2 + .10 * vn(t * per * 9, 17, per * 9) + .055 * vn(t * per * 23, 41, per * 23)); }; // 最远一层是尖的雪峰
      for (let i = 0; i <= seg; i++) { const t = i / seg, h = hAt(t), sl = (hAt(t + .010) - hAt(t - .010)) / H * 4; // sl：山脊往右是上坡还是下坡，用来分受光面和背光面
        for (let j = 0; j < rows; j++) { const u = j / (rows - 1), a = t * Math.PI * 2, wob = (vn(t * per * 9 + j * 1.7, k + 23, per * 9) - .5); const rr = R + u * 34 + wob * 14 * (1 - Math.abs(u - .5)), y = -6 + (h + 6) * Math.pow(u, .82) + wob * h * .10 * (u > 0 && u < 1 ? 1 : 0); pos.push(hc.x + Math.cos(a) * rr, y, hc.z + Math.sin(a) * rr); const face = hc.dense < 9 && Math.cos(a - hc.dense) > .55, cl = vn(t * per * 5, 61, per * 5); if (k === 2 && j > (face && cl > .66 ? 0 : 1) && j < rows - 1 && cl > .40 && rnd(i * 7 + j, 51) > .30) for (let q = 0; q < (face ? 6 : 3); q++) /* 一丛一丛的，丛和丛之间露出山坡；漂流正对的那一面种密一倍，有两丛一直长到水边 */ { const da = (rnd(i * 5 + q, j + 81) - .5) * .034, dr = (rnd(i * 3 + q, j + 83) - .5) * 7; wood.push([hc.x + Math.cos(a + da) * (rr + dr), Math.max(y - .5 + dr * .12, -.7), hc.z + Math.sin(a + da) * (rr + dr), rnd(i + j * 31 + q * 97, 77)]); }
          hh.push(u, k, y / H + wob * .16, sl); } }
      for (let i = 0; i < seg; i++) for (let j = 0; j < rows - 1; j++) { const a = base + i * rows + j, b = a + rows; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    });
    const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); hg.setAttribute('hh', new THREE.Float32BufferAttribute(hh, 4)); hg.setIndex(idx); hg.computeVertexNormals(); this.geos.push(hg);
    const hm = this.mk(new THREE.ShaderMaterial({ fog: false, side: THREE.DoubleSide, uniforms: { ...T, ...this.U } as Record<string, THREE.IUniform>, vertexShader: 'attribute vec4 hh; varying vec3 vP, vN; varying vec4 vHh; void main(){ vP = position; vN = normal; vHh = hh; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec3 vP, vN; varying vec4 vHh; uniform sampler2D tD1; uniform vec3 uSun; uniform float uT;
void main(){ float k = vHh.y, az = atan(vP.z, vP.x) / 6.2831853; vec3 n = normalize(vN); if (n.y < 0.) n = -n; // 三层：近的看得出树冠，中的有林斑，远的只剩淡蓝和雪
  float c2 = texture2D(tD1, vec2(az * 6., vP.y / 260. + .37)).g, gu = texture2D(tD1, vec2(az * 21. + .1 * c2, vP.y / 900.)).g; // gu：顺着山坡往下的沟
  float l = clamp(dot(n, uSun) * .95 + .46, 0., 1.); l = clamp(l + (gu - .5) * .75, 0., 1.);
  vec3 near = mix(vec3(.105, .175, .115), vec3(.300, .345, .160), smoothstep(.25, .75, l)) * mix(.86, 1.10, c2);
   // 湖对岸：水边一条浅滩，后面一道矮树丛，树才有地方站
  vec3 mid = mix(vec3(.260, .330, .375), vec3(.520, .505, .430), smoothstep(.30, .68, l)); 
  // 雪峰：大面分受光 / 背光，几道岩脊从山顶散开往下、断断续续；雪线参差不齐
  float g3 = texture2D(tD1, vec2(az * 26. + vP.y / 300., vP.y / 120.)).g - .5, g4 = texture2D(tD1, vec2(az * 80. - vP.y / 160., vP.y / 60. + .3)).g - .5; float zig = g3 * 1.5 + g4 * .9;
  float sh = smoothstep(-.10, .06, -vHh.w + zig * .85), sn = smoothstep(.40, .46, vHh.z + g3 * .30 + g4 * .16);
  vec3 snow = mix(vec3(.70, .62, .54), vec3(.36, .42, .54), sh); snow = mix(snow, vec3(.34, .36, .43), smoothstep(.16, .24, g4 + g3 * .5) * smoothstep(.70, .52, vHh.z) * .8);
  snow = mix(snow, vec3(.52, .52, .58), (1. - sh) * smoothstep(.10, .20, texture2D(tD1, vec2(az * 40. + vP.y / 230., vP.y / 210. + .6)).g - .5 + g4 * .3) * smoothstep(1.02, .86, vHh.z) * .75); // 受光面上几道往下走的浅蓝雪脊
  vec3 far = mix(mix(vec3(.62, .56, .54), vec3(.36, .41, .52), sh), snow, sn);
  // 三层远山：越远越淡、越偏蓝。每层自己有山梁和沟：梁朝太阳的一侧是金的，背着的一侧偏蓝；沟里积着淡雾
  { float Lg = k < .5 ? 74. : k < 1.5 ? 46. : 30., S = az * 6.2831853 * (k < .5 ? 345. : k < 1.5 ? 250. : 182.); vec2 q = vec2(S / Lg, vP.y / Lg * .42 + k * .37); q.x += (texture2D(tD1, q * vec2(.11, .19) + .3).g - .5) * 1.5; vec2 e = vec2(.05, 0.);
    #define RG(P) (texture2D(tD1, (P) * vec2(.36, .17) + .13).g * .66 + texture2D(tD1, (P) * vec2(.95, .40) + .57).g * .34)
    float h0 = RG(q), hx = (RG(q + e.xy) - RG(q - e.xy)) * 7., hy = (RG(q + e.yx) - RG(q - e.yx)) * 7.; vec3 rd = normalize(vec3(vP.x, 0., vP.z)), ts = vec3(-rd.z, 0., rd.x), n2 = normalize(-rd * .75 + vec3(0., .62, 0.) - ts * hx * 1.5 - vec3(0., hy * .8, 0.));
    float sd = clamp(dot(n2, normalize(uSun + ts * .35 * sign(dot(ts, uSun) + .001))) * 1.15 + .34, 0., 1.), lt = smoothstep(.10, .86, sd), gl = smoothstep(.56, .34, h0), ut = smoothstep(.0, 1., vHh.x); // gl：沟
    near = mix(vec3(.205, .280, .225), vec3(.395, .415, .230), lt) * mix(.88, 1.10, c2) * mix(1.06, .80, gl); mid = mix(vec3(.262, .350, .415), vec3(.500, .505, .435), lt); mid = mix(mid, vec3(.440, .500, .500), gl * .38); far = mix(vec3(.330, .415, .525), vec3(.590, .560, .520), lt * (.55 + .45 * ut)); far = mix(far, vec3(.470, .530, .560), gl * .35); }
  vec3 c = k < .5 ? far : k < 1.5 ? mid : near; c = mix(c, ${v3(this.look.haze)}, (1. - vHh.x) * (1. - vHh.x) * (k < .5 ? .55 : k < 1.5 ? .75 : 1.)); gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
    const h = new THREE.Mesh(hg, hm); h.name = this.pre + 'hills'; h.frustumCulled = false; h.renderOrder = 6; this.group.add(h); this.info.hills = idx.length / 3;
    // 近层山坡上种一圈远树，山脊线是毛茸茸的树林而不是光滑的面
    { const g2 = this.geoMap.get('pineH'); if (g2) { const hw = this.mk(new THREE.MeshBasicMaterial({ map: leafT, alphaTest: .4, fog: false, side: THREE.DoubleSide })); hw.onBeforeCompile = (q) => { q.fragmentShader = q.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = mix(vec3(.190, .262, .235), vec3(.300, .355, .275), clamp(diffuseColor.g * 1.7, 0., 1.));'); }; const cA = new THREE.Color(.95, .98, .95), cB = new THREE.Color(1.45, 1.25, .95), cc = new THREE.Color(); /* 单独一份不吃雾的材质：树要比山深，山脊才读得成树林 */ const im = new THREE.InstancedMesh(g2, hw, wood.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0); wood.forEach(([x, y, z, r], i) => { const r2 = rnd(i, 91), sc = (.42 + r2 * r2 * .95); cc.copy(cA).lerp(cB, rnd(i, 92) > .5 ? .85 : .12); im.setColorAt(i, cc); m4.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, r * 6.28), new THREE.Vector3(sc * 1.1, sc, sc * 1.1)); im.setMatrixAt(i, m4); }); im.frustumCulled = false; im.name = this.pre + 'hillwood'; this.group.add(im); this.steps.push(im); this.info.hillwood = wood.length; } }
  }

  /** 蝴蝶（14 只）和樱花花瓣：一次绘制，全在顶点着色器里动 */
  private critters(leaf: THREE.Texture, trees: Float32Array) {
    const P: number[] = [], C: number[] = [], K: number[] = [], V: number[] = [], I: number[] = []; let n = 0; const r = (() => { let v = 41; return () => { v = (v * 16807) % 2147483647; return v / 2147483647; }; })();
    const quad = (c: number[], kind: number, ph: number, uv: number[], corner: number[][]) => { corner.forEach((q, i) => { P.push(q[0], q[1], 0); C.push(c[0], c[1], c[2]); K.push(kind, ph, q[2]); V.push(i === 0 || i === 3 ? uv[0] : uv[2], i < 2 ? uv[3] : uv[1]); }); I.push(n, n + 1, n + 2, n, n + 2, n + 3); n += 4; };
    const spots = this.cfg.butterflies ?? [];
    spots.forEach(([x, z], i) => { const o = i % 2 ? 1 : 0, u = [.752 + o * .125, .752, .872 + o * .125, .872]; const ph = r() * 40, y0 = .75 + r() * .5; /* 两片翅膀同一个中心 */ for (const sd of [-1, 1]) quad([x, y0, z], 0, ph, u, [[0, -.07, sd], [.12, -.07, sd], [.12, .07, sd], [0, .07, sd]]); });
    for (let t = 0; t < trees.length / 5; t++) for (let k = 0; k < 16; k++) { const a = r() * 6.28, d = 3.6 * Math.sqrt(r()), sw = [(1536 + 13 * 32 + 16) / 2048, (2048 - 16) / 2048]; quad([trees[t * 5] + Math.cos(a) * d, trees[t * 5 + 1], trees[t * 5 + 2] + Math.sin(a) * d], 1, r() * 40, [sw[0], sw[1], sw[0], sw[1]], [[-.05, -.03, 0], [.05, -.03, 0], [.05, .03, 0], [-.05, .03, 0]]); }
    for (const [x, y, z, m] of this.cfg.fish ?? []) for (let k = 0; k < m; k++) quad([x, y, z], 2, r() * 40, [r(), 0, 1, 1], [[-.27, -.085, 0], [.27, -.085, 0], [.27, .085, 0], [-.27, .085, 0]]); // 小鱼：水面下的暗影，形状在片元里算
    if (this.cfg.birds) for (let i = 0; i < 9; i++) { const c = [-30 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 1.7, 27 + (i % 3) * .5, -40 + Math.ceil(i / 2) * 1.5]; for (const sd of [-1, 1]) quad(c, 3, i * .37, [0, 0, 1, 1], [[0, -.16, sd], [.85, -.02, sd], [.85, .06, sd], [0, .20, sd]]); } // 一小群白鸟，排着队绕山谷飞
    if (this.cfg.smoke) { const S = this.cfg.smoke; for (let k = 0; k < 9; k++) quad(S, 4, k / 9, [0, 0, 1, 1], [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]]); for (let k = 0; k < 8; k++) quad(S, 5, k / 8 + r() * .1, [0, 0, 1, 1], [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]]); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(V, 2)); g.setIndex(I); this.geos.push(g);
    if (!I.length) return; const bd = this.cfg.birds ?? { x: 0, y: 0, z: 0 };
    const m = this.mk(new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { tL: { value: leaf }, uT: this.U.uT, uDrop: this.U.uDrop }, vertexShader: `attribute vec3 aC, aK; varying vec2 vU; varying float vL; uniform float uT, uDrop;
void main(){ vU = uv; vec3 p; float t = uT + aK.y; if (aK.x < .5) { float fl = sin(t * 13.) * 1.05 + .25; float hd = t * .55 + sin(t * .7) * 1.6; vec3 w = vec3(position.x * cos(fl) * aK.z, position.x * sin(fl) + position.y * .35, position.y); float c = cos(hd), s = sin(hd); w = vec3(w.x * c + w.z * s, w.y, -w.x * s + w.z * c);
    p = aC + w + vec3(sin(t * .43) * 1.7 + sin(t * 1.1) * .4, sin(t * .9) * .28 + sin(t * 6.) * .05, cos(t * .37) * 1.6); vL = .85 + .25 * cos(fl); }
  else if (aK.x > 3.5) { float sm = step(aK.x, 4.5), f = fract(uT * mix(.42, .115, sm) + aK.y); vec3 o = aC + (sm > .5 ? vec3(f * f * 1.5 + sin(f * 7. + aK.y * 9.) * .16, .95 + f * 3.4, sin(f * 5. + aK.y * 20.) * .20 - f * .5) : vec3(sin(aK.y * 40. + f * 5.) * .30, .35 + f * 1.5, cos(aK.y * 60. + f * 4.) * .30)); vec4 mv = modelViewMatrix * vec4(o, 1.); mv.xy += position.xy * (sm > .5 ? .10 + f * .42 : .016 * (1. - f * .6)); vU = position.xy; vL = sm > .5 ? 10. + f : 20. + f; gl_Position = projectionMatrix * mv; return; }
  else if (aK.x > 2.5) { float th = uT * .045; float fl = sin(uT * 5.5 + aK.y * 3.) * .55 * smoothstep(-.3, .6, sin(uT * .5 + aK.y)) + .12; vec2 o = aC.xz + vec2(30., 40.); float hd = -th; float c = cos(hd), s = sin(hd); vec3 w = vec3(position.x * cos(fl) * aK.z, position.x * sin(fl), -position.y); vec3 q = vec3(o.x, 0., o.y) + w; q = vec3(q.x * c + q.z * s, q.y, -q.x * s + q.z * c); p = vec3(cos(th) * 62. + ${f1(bd.x)}, aC.y + ${f1(bd.y)} + sin(uT * .3) * 1.5, sin(th) * 62. + ${f1(bd.z)}) + q; vL = 3.; }
  else if (aK.x > 1.5) { float th = t * .32 + sin(t * .21) * 2.; vec2 c0 = vec2(cos(th) * 1.5 + sin(t * .11) * .8, sin(th) * 1.1); vec2 dr = normalize(vec2(-sin(th) * 1.5, cos(th) * 1.1)); p = aC + vec3(c0.x + dr.x * position.x - dr.y * position.y, -uDrop * step(aC.y, ${f1(this.cfg.level + .1)}) + .03, c0.y + dr.y * position.x + dr.x * position.y); vU = position.xy / vec2(.27, .085); vL = -1. - t; }
  else { float f = fract(t * .055); float c = cos(t * 2.1), s = sin(t * 2.1); vec3 w = vec3(position.x * c, position.x * s + position.y * s, position.y * c); p = aC + w + vec3(sin(t * .8) * .7 + f * 2.2, 5.6 * (1. - f), cos(t * .6) * .6 + f * 1.1); vL = .9; }
  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }`, fragmentShader: `varying vec2 vU; varying float vL; uniform sampler2D tL; void main(){ if (vL > 9.) { float rr = dot(vU, vU); if (rr > 1.) discard; float f = fract(vL); if (vL > 19.) { gl_FragColor = vec4(1., .72 - f * .3, .25, (1. - rr) * (1. - f)); return; } gl_FragColor = vec4(vec3(.86, .88, .90), (1. - rr) * (1. - rr) * .30 * smoothstep(0., .15, f) * (1. - f)); return; } if (vL > 2.) { gl_FragColor = vec4(mix(vec3(.80, .84, .88), vec3(.30, .34, .40), smoothstep(.55, 1., vU.x)), 1.); return; } if (vL < 0.) { float w = sin(-vL * 7. - vU.x * 2.) * .28 * (.5 - vU.x * .5); float y = abs(vU.y - w), x = vU.x; float bd = x > -.45 ? .62 * sqrt(max(0., 1. - pow((x - .25) / .75, 2.))) : (-.45 - x) * 1.35 + .10; float a = 1. - smoothstep(bd - .45, bd + .12, y); if (a < .04) discard; gl_FragColor = vec4(.010, .060, .072, a * .42); return; }
 vec4 c = texture2D(tL, vU); if (c.a < .5) discard; gl_FragColor = vec4(c.rgb * vL, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` })); const o = new THREE.Mesh(g, m); o.name = this.pre + 'critters'; o.renderOrder = 4; o.frustumCulled = false; this.group.add(o);
  }

  private RU: U = {}; private probeRT: THREE.WebGLCubeRenderTarget[] = []; private probeQ: [number, number][] | null = null; private cubeCam: THREE.CubeCamera | null = null; private faceCam = new THREE.PerspectiveCamera(90, 1, .3, 900);
  /** 只在 refl.py 里用（window.__qhdReflCap）：现拍一套倒影存成图。平时直接用存好的 refl.webp。每帧拍一面，hide = 拍的时候先藏起来的东西（角色、会动的） */
  reflectStep(R: THREE.WebGLRenderer, scene: THREE.Scene, hide: THREE.Object3D[], all = false) {
    const pr = this.cfg.water?.probes ?? []; if (!this.ready || this.dead || !pr.length || this.RU.uHasR?.value === 1) return;
    if (!this.probeQ) { this.probeQ = []; for (let k = 0; k < pr.length; k++) { const rt = new THREE.WebGLCubeRenderTarget(192, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.probeRT.push(rt); for (let f = 0; f < 6; f++) this.probeQ.push([k, f]); } this.cubeCam = new THREE.CubeCamera(.3, 900, this.probeRT[0]); this.cubeCam.coordinateSystem = R.coordinateSystem; this.cubeCam.updateCoordinateSystem(); }
    const vis: [THREE.Object3D, boolean][] = []; for (const o of [this.o.water, this.skirt, ...this.mist, ...this.duck, ...hide]) if (o) { vis.push([o, o.visible]); o.visible = false; }
    const rt0 = R.getRenderTarget(), au = R.shadowMap.autoUpdate, nu = R.shadowMap.needsUpdate, ac = R.autoClear; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = false; R.autoClear = true;
    do { const [k, f] = this.probeQ.shift()!, c = this.cubeCam!, ch = c.children[f] as THREE.PerspectiveCamera; c.position.set(...pr[k]).add(this.o.origin); c.updateMatrixWorld(true); const fc = this.faceCam; fc.position.setFromMatrixPosition(ch.matrixWorld); fc.quaternion.setFromRotationMatrix(ch.matrixWorld); this.lastP.set(1e9, 0, 0); this.cull(fc); // 每一面各自挑一遍看得见的草木
      const t = this.probeRT[k].texture; t.generateMipmaps = f === 5; R.setRenderTarget(this.probeRT[k], f); R.render(scene, ch); if (f === 5) this.RU['uR' + k].value = t; } while (all && this.probeQ.length);
    R.setRenderTarget(rt0); R.shadowMap.autoUpdate = au; R.shadowMap.needsUpdate = nu; R.autoClear = ac; for (const [o, v] of vis) o.visible = v; this.lastP.set(1e9, 0, 0); if (!this.probeQ.length) { this.RU.uHasR.value = 1; (window as any).__qhdReflCap = this.probeRT; }
  }

  /** 木筏的位置和方向：水面在筏身四周起沫、后面拖出 V 形尾浪（v=0 关掉） */
  setRaft(x: number, z: number, dx: number, dz: number, v: number, y = 0) { this.U.uRaft.value.set(x, z, dx, dz); this.U.uRaftV.value = v; if (this.skirt) { this.skirt.visible = v > 0; this.skirt.position.set(x, y, z); this.skirt.rotation.y = Math.atan2(dx, dz); } }
  private skirt: THREE.Mesh | null = null;

  /** 踏石：一段 4 块，返回的组跟着灰盒石头升降（材质和河岸石头同一个，水线以下自动变湿变暗） */
  stepSegment(xs: number[], tops: number[]) {
    const g = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(); if (!this.rockMat) return null;
    ['step', 'step_b'].forEach((n, k) => { const geo = this.geoMap.get(n); if (!geo) return; const ids = xs.map((_, i) => i).filter((i) => i % 2 === k); const im = new THREE.InstancedMesh(geo, this.rockMat!, ids.length); im.name = this.pre + 'step';
      ids.forEach((i, j) => { const a = Math.sin(xs[i] * 2.4 + 1) * .25 + (i > 1 ? Math.PI : 0); q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), a); const sc = .90 + .10 * Math.abs(Math.sin(xs[i] * 5.1)); m4.compose(new THREE.Vector3(xs[i], tops[i], .06 * Math.sin(xs[i] * 3.3)), q, new THREE.Vector3(sc, 1, 1.12 + .16 * Math.abs(Math.sin(xs[i] * 7.7)))); /* 横向放宽到接近碰撞盒的 1.2 米，偏着站脚也在石头上 */ im.setMatrixAt(j, m4); });
      im.castShadow = im.receiveShadow = true; im.frustumCulled = false; g.add(im); this.steps.push(im); });
    return g;
  }
  /** 玩法道具（吊桥、石门、木桩……）的材质：影子边缘不再有网点，站在上面的人脚下也有暗斑 */
  softProp(m: THREE.Material) {
    if (m.userData.ch1soft) return; m.userData.ch1soft = true; const wood = /cut_wood/.test(m.name), D1 = this.detail; if (m.name === 'rope') { const q = m as THREE.MeshStandardMaterial; q.emissive?.copy(q.color).multiplyScalar(.10); } // 脚下暗斑、木纹只给人能踩的木板；其余道具只换影子和雾，少编译几段，省显存
    const f0 = m.onBeforeCompile, k0 = m.customProgramCacheKey?.bind(m), F = this.U.uFoot;
    m.onBeforeCompile = (s, r) => { f0?.call(m, s, r); softEdge(s); if (!wood) return; s.uniforms.uFoot = F; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFP; varying vec2 vPl;').replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 fp = vec4(transformed, 1.);\n#ifdef USE_BATCHING\n fp = batchingMatrix * fp;\n#endif\n#ifdef USE_INSTANCING\n fp = instanceMatrix * fp;\n#endif\n vFP = (modelMatrix * fp).xyz; vPl = modelMatrix[3].xz; }'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vFP; varying vec2 vPl;\n' + GL_FOOT).replace('#include <color_fragment>', '#include <color_fragment>\n' + `{ float l0 = dot(diffuseColor.rgb, vec3(.33)); diffuseColor.rgb = vec3(.262, .205, .150) * (.86 + .28 * smoothstep(.10, .34, l0)); // 原来贴图上的裂纹是一道道像素锯齿：只留它的大明暗，木纹自己画
  #ifdef USE_COLOR
  diffuseColor.rgb *= mix(vec3(1.), vColor.rgb, .6);
  #endif
  vec3 nq = normalize(cross(dFdx(vFP), dFdy(vFP))); bool flat_ = abs(nq.y) > .6; vec2 gq = flat_ ? vec2(vFP.z * 1.15, vFP.x * .16) : vec2((vFP.x + vFP.z) * 1.6, vFP.y * .17); float pl = floor((vPl.y + 49.8) / .8), ph = fract(sin(pl * 12.989) * 43758.5), ph2 = fract(sin(pl * 7.31 + 2.) * 2375.4); /* 按块取色：每块木板一个颜色，不看像素在哪 */ float g1 = texture2D(tD1w, gq + ph * 3.7).g, g2 = texture2D(tD1w, gq * vec2(4.3, 2.1) + ph).r; float g3 = texture2D(tD1w, gq * vec2(2.2, .55) + ph * 1.9).g; diffuseColor.rgb *= (.78 + .28 * smoothstep(.22, .78, g1) + .20 * (g2 - .5)) * mix(.70, 1., smoothstep(.25, .36, g3)) * (abs(vPl.x) < .9 && vFP.z < -49. ? mix(vec3(.72, .77, .84), vec3(1.16, 1.03, .88), ph) * mix(vec3(1.), vec3(.84, .92, .82), step(.80, ph2)) * mix(.66, 1., smoothstep(.0, .055, 1.05 - abs(vFP.x - vPl.x))) : vec3(1.)); }\n` + 'diffuseColor.rgb *= footAO(vFP);'); s.uniforms.tD1w = { value: D1 }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tD1w;'); };
    m.customProgramCacheKey = () => (k0 ? k0() : '') + '_ch1soft' + (wood ? 'W' : ''); m.needsUpdate = true;
  }
  /** 会动的石头（滚下坡的巨石）：花纹、青苔都长在石头自己身上，跟着一起滚 */
  rollRock() {
    const m = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })), rm = this.rockMat!; m.customProgramCacheKey = () => this.pre + 'roll';
    m.onBeforeCompile = (s, r) => { rm.onBeforeCompile.call(rm, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOP, vON;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvOP = position; vON = normal.xyz;');
      const [a, b] = s.fragmentShader.split('bool bld ='), k = b.indexOf('diffuseColor.rgb = c;'); s.fragmentShader = a.replace('#include <common>', '#include <common>\nvarying vec3 vOP, vON;') + 'vec3 oP = vOP + vec3(3., 40., 7.); bool bld =' + b.slice(0, k).replace('inverseTransformDirection(normalize(vNormal), viewMatrix)', 'normalize(vON)').replace(/vWP/g, 'oP') + b.slice(k).replace('viewMatrix * vec4(nW, 0.)', 'viewMatrix * vec4(mat3(modelMatrix) * nW, 0.)'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform mat4 modelMatrix;'); };
    return m;
  }
  /** 单独拿一件自制模型来用（挂在石龟身上的苔藓、出口的木栏门……） */
  prop(name: string, kind: 'leaf' | 'rock' | 'wood' = 'leaf') { const g = this.geoMap.get(name), m = kind === 'leaf' ? this.leafMat : kind === 'wood' ? this.woodMat : this.rockMat; if (!g || !m) return null; const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4()); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.name = this.pre + 'prop_' + name; this.steps.push(im); return im; }
  private steps: THREE.InstancedMesh[] = []; private geoMap = new Map<string, THREE.BufferGeometry>();

  update(dt: number, sunDir: THREE.Vector3 | null, waterY: number) {
    if (!this.ready) return; const u = this.U; u.uT.value += dt; u.uDrop.value = this.cfg.level - waterY; if (sunDir) u.uSun.value.copy(sunDir).normalize();
    if (this.duck.length) { const D = this.cfg.ducks!, t = u.uT.value; for (let i = 0; i < 4; i++) { const a = -t * .10 - (i ? .22 + i * .15 : 0) * -1, w = 1 + .16 * Math.sin(a * 3), x = D.x + Math.cos(a) * D.rx * w, z = D.z + Math.sin(a) * D.rz * w, a2 = a - .02, w2 = 1 + .16 * Math.sin(a2 * 3), s = i ? .5 : 1; this.dm.compose(this.dp.set(x, waterY + .005 + .012 * Math.sin(t * 2.1 + i * 1.7), z), this.dq.setFromEuler(this.de.set(.03 * Math.sin(t * 2.3 + i), Math.atan2(D.x + Math.cos(a2) * D.rx * w2 - x, D.z + Math.sin(a2) * D.rz * w2 - z) + .10 * Math.sin(t * 1.1 + i * 2), .05 * Math.sin(t * 3.1 + i))), this.ds.set(s * 1.25, s * 1.25, s * 1.25)); const im = this.duck[i ? 1 : 0]; im.setMatrixAt(i ? i - 1 : 0, this.dm); im.instanceMatrix.needsUpdate = true; } }
    for (const s of this.mist) s.position.y = s.userData.y + Math.sin(u.uT.value * .5 + s.userData.p) * .22;
  }
  private duck: THREE.InstancedMesh[] = []; private dm = new THREE.Matrix4(); private dp = new THREE.Vector3(); private dq = new THREE.Quaternion(); private de = new THREE.Euler(); private ds = new THREE.Vector3();
  private lifeBf: THREE.Object3D[] = [];
  dispose() { this.dead = true; this.probeRT.forEach((r) => r.dispose()); this.probeRT = []; this.lifeBf.forEach((c) => (c.visible = true)); this.lifeBf = []; this.group.removeFromParent(); for (const p of this.pools.values()) p.im.dispose(); for (const x of this.steps) x.dispose(); this.steps = []; this.geoMap.clear(); for (const x of [...this.tex, ...this.mats, ...this.geos]) x.dispose(); this.pools.clear(); this.srcs = []; this.tex = []; this.mats = []; this.geos = []; }
}
