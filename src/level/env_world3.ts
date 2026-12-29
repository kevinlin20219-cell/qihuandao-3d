// 【第三章的环境程序】= env_world.ts（第二章那版：真倒影、雕刻石头、新云和远山）+ 夜晚和灯。只有第三章用，改它不影响别的章。素材用 models/env_common/。
// 通用环境引擎（12-25 从第二章的 ch2_world.ts 拆出来，三章共用）：
// 一整张连续地形 + 实例化草木石头 + 流向水面 + 瀑布 + 天空和远山。只管外观，碰撞和玩法由各章自己的灰盒负责。
// 性能做法：每种模型只有一次绘制；镜头动了才重新挑「看得见、够近」的实例；远处换省面数的版本；全部用便宜的 Lambert 光照。
// 每章写一份 EnvCfg（参考 ch2_world.ts），不改这个文件；要加新能力，加可选字段、默认值保持第二章的样子。
// 资源由 tools/envart 生成：共用的在 models/env_common/，每章自己的在各章目录。
import * as THREE from 'three';
import { HERO_TEX, heroRockFrag } from './hero_rock';
import { HERO_BARK, HERO_LEAF, HERO_LOW, HERO_PINE, type LeafLook, heroLeafFrag } from './hero_leaf';

type U = Record<string, { value: unknown }>;
type V3 = [number, number, number];
export interface WorldOpts { origin: THREE.Vector3; water?: THREE.Mesh; foam?: THREE.Vector3[]; path?: THREE.Vector2[] }
type LodDef = { near: string[]; far?: string[]; lod?: number; max: number; shadow?: boolean; r: number; kind: 'leaf' | 'grass' | 'rock' | 'wood' | 'reef' | 'hero' | 'hleaf' | 'hpine' | 'hshr' | 'hlow'; mid?: string[]; midAt?: number };
/** 颜色全是线性空间 0..1。不写的项用第二章白天的颜色 */
export interface EnvLook {
  ambSky: V3; ambGround: V3; sun: V3;                         // 环境光（天 / 地）、太阳
  grass: [V3, V3, V3]; soil: [V3, V3, V3]; gravel: [V3, V3, V3]; rock: [V3, V3, V3];  // 暗 / 中 / 亮
  waterShallow: V3; waterDeep: V3; reflect: [V3, V3];          // 浅水、深水、倒影（天边 / 天顶）
  sky: [V3, V3, V3]; cloud: [V3, V3]; cloudAmount: number;     // 天边 / 中 / 顶；云（背光 / 受光）；云量 0..1
  hills: [V3, V3, V3]; haze: V3;                               // 远山：最远 / 中 / 近（夜里用）；山脚的雾色
}
/** p 位置（章节局部坐标）、r 照多远、c 颜色（线性，可以大于 1）、w 水面倒影强度（默认 1） */
export interface EnvLight { p: V3; r: number; c: V3; w?: number }
const NL = 12;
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
  /** 夜晚（第三章起用）：不写就是白天，着色器和以前一字不差。dim = 引擎里写死的白天亮色乘几；lamp = 灯笼自发光乘几；calm = 水面波纹乘几；glint = 月光碎光乘几；leaf / wood = 草木贴图、木头道具乘的颜色 */
  night?: { dim: number; lamp: number; calm: number; glint: number; leaf?: V3; wood?: V3 };
  /** 灯：照亮四周的地面、草木、木头，在水面上拉出倒影。最多同时算 12 盏，按离镜头远近自动挑；亮度可以中途改（setLight） */
  lights?: EnvLight[];
}
const LOOK: EnvLook = {
  ambSky: [.62 * .60, .78 * .60, .95 * .60], ambGround: [.42 * .5, .44 * .5, .26 * .5], sun: [1, .92, .76],
  grass: [[.050, .125, .030], [.135, .285, .066], [.30, .50, .135]], soil: [[.13, .078, .040], [.40, .262, .140], [.70, .52, .32]], gravel: [[.13, .10, .068], [.40, .345, .255], [.60, .545, .435]], rock: [[.120, .119, .118], [.385, .370, .338], [.63, .605, .54]],
  waterShallow: [.17, .40, .34], waterDeep: [.018, .115, .135], reflect: [[.80, .84, .74], [.22, .45, .72]],
  sky: [[.52, .70, .74], [.19, .45, .70], [.055, .22, .54]], cloud: [[.36, .48, .70], [1.04, 1.01, .94]], cloudAmount: 1,
  hills: [[.30, .44, .60], [.24, .40, .44], [.12, .24, .13]], haze: [.52, .70, .76],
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
const BK = ['A', 'B', 'C', 'D', 'E', 'F'].map((c) => 'block' + c); const SK = ['A', 'B', 'C', 'D'].map((c) => 'slab' + c); LOD.slab = { near: SK, far: SK.map((c) => c + '_f'), lod: 30, max: 260, shadow: true, r: 3, kind: 'rock' }; LOD.block = { near: BK, far: BK.map((c) => c + '_f'), lod: 27, max: 260, shadow: true, r: 1.7, kind: 'rock' }; // 岩壁上嵌的石块
for (let k = 0; k < 5; k++) LOD['rock' + k] = { near: ['rock' + k], far: [`rock${k}_f`], lod: 24, max: 260, shadow: true, r: 1.5, kind: 'rock' };

/** 草地颜色：地面和草叶共用同一个公式，草根和地面才接得上。lum 0..1 */
const glGrass = (G: [V3, V3, V3]) => `vec3 grassCol(vec3 tin, float mac, float mac2, float lum) { float g = clamp(lum + (mac - .5) * .30, 0., 1.); vec3 c = (g < .5 ? mix(${v3(G[0])}, ${v3(G[1])}, g * 2.) : mix(${v3(G[1])}, ${v3(G[2])}, g * 2. - 1.)) * tin; c *= mix(.80, 1.10, smoothstep(.34, .66, mac * .6 + mac2 * .4)); c = mix(c, c * vec3(1.75, 1.16, .62), smoothstep(.50, .80, mac2) * .62); c = mix(c, vec3(dot(c, vec3(.33, .5, .17))) * vec3(.92, 1.06, .96), smoothstep(.50, .24, mac2 * .6 + mac * .4) * .42); return c; } /* 三种草色：青绿、黄绿、灰绿，一片一片的 */\n`;
/** 云影：一大片一大片慢慢飘过的明暗，地面、草、树、石头用同一份，草坪不再一片平光 */
const GL_CLOUD = `float cloudS(sampler2D t, vec2 p, float T) { return mix(.47, 1.07, smoothstep(.32, .44, textureLod(t, p / 44. + vec2(T * .020, T * .012), 2.5).g)); }\n`;
const GL_AMB = 'uniform vec3 uAmbS, uAmbG;\n';
/** 站在地上的人：x y z + 有没有（0 = 没有）。脚下一块柔和的暗斑画在地面自己身上，不会被草挡住 */
const FN = 8, GL_FOOT = `uniform vec4 uFoot[${FN}]; float footAO(vec3 p) { float k = 1.; for (int i = 0; i < ${FN}; i++) { vec4 f = uFoot[i]; if (f.w <= 0.) continue; vec3 d = p - f.xyz; if (abs(d.x) + abs(d.z) > 1.6) continue; k *= 1. - f.w * exp(-dot(d.xz, d.xz) * 7.5) * .62 * exp(-max(abs(d.y) - .1, 0.) * 5.); } return k; }\n`;
const GL_LAMPS = `uniform vec4 uLP[${NL}]; uniform vec3 uLC[${NL}];
vec3 lamps(vec3 p, vec3 n) { vec3 s = vec3(0.); for (int i = 0; i < ${NL}; i++) { vec3 d = uLP[i].xyz - p; float d2 = dot(d, d), q = d2 * uLP[i].w; if (q < 1.) { float a = 1. - q; s += uLC[i] * a * a / (1. + q * 7.) * (.38 + .62 * max(dot(n, d) * inversesqrt(d2 + .01), 0.)); } } return s; }\n`;
/** 阴影贴图范围的边上慢慢淡掉：原来是一刀切，远处能看见一条直直的阴影边 */
const TAP = [[0, 0], [1.3, .5], [-1.3, -.5], [.5, -1.3], [-.5, 1.3]];
const SHADOW_PARS = () => THREE.ShaderChunk.shadowmap_pars_fragment.replace(/vogelDiskSample\( (\d), 5, phi \) \* radius/g, (_, i) => `vec2( ${TAP[+i][0].toFixed(2)}, ${TAP[+i][1].toFixed(2)} ) * texelSize.x`).replace(/return mix\( 1\.0, shadow, shadowIntensity \);/g, 'vec2 sE = min( shadowCoord.xy, 1. - shadowCoord.xy ); return mix( 1.0, shadow, shadowIntensity * smoothstep( 0., .07, min( sE.x, sE.y ) ) );');
/** 湖对岸贴着地面的一层薄雾，树林和湖水分得开。树、石头、地面、草要一起加：漏掉地面，地面会变成一块块黑洞。镜头升高往下看时没有雾 */
const MIST = '.24 * smoothstep( 30., 78., vFogDepth ) * exp( -max( vFogWY, 0. ) / 3.2 ) * smoothstep( 13., 5., cameraPosition.y )';
const softEdge = (s: { fragmentShader: string }, k = 1) => { s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', k === 1 ? SHADOW_PARS() : SHADOW_PARS().replace(/shadowIntensity \* smoothstep/g, `shadowIntensity * ${k} * smoothstep`)); };
/** 环境光：天空色 / 地面反光色按朝向混合，再乘遮蔽；替掉 three 的半球光（那盏灯是给第一章配的） */
const ambient = (ao: string, cs = 'vCS') => `#include <lights_fragment_end>
  { vec3 nw = inverseTransformDirection(normal, viewMatrix); float aoV = ${ao}; reflectedLight.indirectDiffuse = diffuseColor.rgb * mix(uAmbG, uAmbS, clamp(nw.y * .5 + .5, 0., 1.)) * aoV; reflectedLight.directDiffuse *= mix(.45, 1., aoV) * (${cs}); }`;

export class EnvWorld {
  /** 夜晚用：灯的声明和加光；白天是空字符串 */
  private GLA = GL_AMB; private K = ''; private lit = (pos: string) => (this.cfg.lights ? `\n  reflectedLight.indirectDiffuse += diffuseColor.rgb * lamps(${pos}, inverseTransformDirection(normal, viewMatrix));` : '');
  lights: (EnvLight & { k: number })[] = [];
  group = new THREE.Group(); ready = false; info: Record<string, number> = {};
  private tex: THREE.Texture[] = []; private mats: THREE.Material[] = []; private geos: THREE.BufferGeometry[] = [];
  private U = { uT: { value: 0 }, uAmbS: { value: new THREE.Color() }, uAmbG: { value: new THREE.Color() }, uSun: { value: new THREE.Vector3(-.6, .6, -.5).normalize() }, uSunC: { value: new THREE.Color() }, uDrop: { value: 0 }, uRaft: { value: new THREE.Vector4(0, 0, 0, 1) }, uRaftV: { value: 0 }, uO: { value: new THREE.Vector2() }, uCamL: { value: new THREE.Vector3() }, uLP: { value: Array.from({ length: NL }, () => new THREE.Vector4(0, -999, 0, 1)) }, uLC: { value: Array.from({ length: NL }, () => new THREE.Vector3()) }, uLW: { value: new Float32Array(NL) }, uFoot: { value: Array.from({ length: FN }, () => new THREE.Vector4()) } };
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
    if (cfg.lights) { this.GLA = GL_AMB + GL_LAMPS; this.lights = cfg.lights.map((l) => ({ ...l, k: 1 })); } if (cfg.night) this.K = ` * ${f1(cfg.night.dim)}`;
    this.group.name = cfg.id + '_world'; this.U.uO.value.set(o.origin.x, o.origin.z); this.U.uAmbS.value.setRGB(...this.look.ambSky); this.U.uAmbG.value.setRGB(...this.look.ambGround); this.U.uSunC.value.setRGB(...this.look.sun);
  }

  async load() {
    const b = this.base, cm = b.replace(/models\/.*$/, 'models/env_common/'), get = (u: string, k = 2): Promise<Response> => fetch(u).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r; }).catch((e) => { if (k <= 0 || this.dead) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => get(u, k - 1)); }), buf = (n: string, d = b) => get(d + n + '.wasm').then((r) => r.arrayBuffer()); // 网络抖动时自动重试两次
    const L = new THREE.TextureLoader(), lt = (u: string, k = 2): Promise<THREE.Texture> => L.loadAsync(u).catch((e) => { if (k <= 0 || this.dead) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => lt(u, k - 1)); }), tx = (n: string, srgb: boolean, rep: boolean, an = 4, d = b) => lt(d + n + '.webp').then((t) => { t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; this.tex.push(t); return t; });
    const wet = !!this.cfg.water; const [terr, models, own, place, flowB, ex, nao, splat, tint, det0, det1, leaf, watn, cloud, rockn, rockb] = await Promise.all([buf('terrain'), buf('models', cm), this.cfg.models ? buf('models') : null, buf('place'), wet ? buf('flow') : new ArrayBuffer(4), get(b + 'extra.json').then((r) => r.json()) as Promise<{ up?: number[][] }>,
      tx('nao', false, false), tx('splat', false, false), tx('tint', false, false, 1), tx('det0', false, true, 6), tx('det1', false, true, 4, cm), tx('leaf', true, false, 2), tx('watn', false, true, 4, cm), tx('cloud', false, true, 1, cm), tx('rockn', false, true, 4, cm), tx('rockb', false, false, 4, cm)]);
    const hd = b.replace(/models\/.*$/, 'models/hero_v1/'), [heroC, heroN, heroD, heroL, heroB, heroP, heroW] = await Promise.all([tx(HERO_TEX.c, true, false, 6, hd), tx(HERO_TEX.n, false, false, 4, hd), tx(HERO_TEX.d, false, true, 4, hd), tx(HERO_LEAF, false, false, 8, hd), tx(HERO_BARK, false, true, 8, hd), tx(HERO_PINE, false, false, 8, hd), tx(HERO_LOW, false, false, 8, hd)]); // 通用精修的石头和树，各章共用同一份贴图
    if (this.dead) { this.tex.forEach((t) => t.dispose()); return false; }
    const flow = new THREE.DataTexture(new Uint8Array(flowB), wet ? 512 : 1, wet ? 512 : 1, THREE.RGBAFormat); flow.magFilter = flow.minFilter = THREE.LinearFilter; flow.needsUpdate = true; this.tex.push(flow);
    const T: U = { tNao: { value: nao }, tSplat: { value: splat }, tTint: { value: tint }, tD0: { value: det0 }, tD1: { value: det1 }, tFlow: { value: flow }, tWatN: { value: watn }, tCloud: { value: cloud }, tRk: { value: rockn }, tRb: { value: rockb }, tHC: { value: heroC }, tHN: { value: heroN }, tHD: { value: heroD }, tHL: { value: heroL }, tBk: { value: heroB }, tHP: { value: heroP }, tHW: { value: heroW } };
    this.terrain(terr, T); this.readModels(models); if (own) this.readModels(own); this.vegetation(place, leaf, T); this.critters(leaf, this.cherries); if (wet) this.water(T, ex.up ?? []); this.skyAndHills(T, leaf);
    this.ready = true; return true;
  }
  private mk<M extends THREE.Material>(m: M) { this.mats.push(m); return m; }

  // ------------------------------------------------------------ 地形
  private terrain(buf: ArrayBuffer, T: U) {
    const h = new Uint32Array(buf, 0, 3), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 12, h[0]))) as { chunks: number[][] };
    const V = new Float32Array(buf.slice(12 + h[0], 12 + h[0] + h[1])), I = new Uint16Array(buf.slice(12 + h[0] + h[1], 12 + h[0] + h[1] + h[2]));
    const m = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff }));
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, T, this.U); softEdge(s); if (this.cfg.night) s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', THREE.ShaderChunk.fog_fragment.replace('fogC, fogFactor )', `fogC, max( fogFactor, ${MIST} ) )`));
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vP; uniform sampler2D tNao, tSplat, tTint, tD0, tD1, tRk; uniform float uT, uDrop; uniform vec3 uSun; ${this.GLA}${GL_FOOT}
${this.GRASS}${GL_CLOUD}vec3 ramp(vec3 a, vec3 b, vec3 c, float t){ return t < .5 ? mix(a, b, t * 2.) : mix(b, c, t * 2. - 1.); }
vec3 gN; float gAO, gCS;`)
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
  float st = smoothstep(.42, .70, 1. - mix(gG.y, gN.y, .85)), st2 = 0.; ${this.cfg.night ? '{ float fc = smoothstep(.62, .38, gG.y); st = max(st, fc); gN = normalize(mix(gN, gG, fc * .72)); } /* 按三角面判断陡不陡：俯视存的法线在竖壁上会被拉成一道道绿痕 */ ' : ''}st2 = max(st, smoothstep(.12, .30, gSl)); float rk = texture2D(tD0, rp / 5.2).b, rk2 = texture2D(tD0, rp / 13.).b, mossS = 0.;
  gAO = mix(gAO, max(gAO, .80), st); /* 石壁不吃树影那层压暗，不然成一堵黑墙 */ if (st2 > 0.) { d0.r = mix(d0.r, SIDE(tD0, 3.1).r, st2); rk = mix(rk, SIDE(tD0, 6.5).b, st2); rk2 = mix(rk2, SIDE(tD0, 15.).b, st2); mossS = SIDE(tD1, 11.).g; }
  // 高度混合：石子先从土里露出来，草从路边一簇簇盖上去
  float wR = smoothstep(.34, .66, sp.g + (rk - .62) * .55), wP = smoothstep(.36, .64, sp.r + (.45 - g) * .55 + (mac2 - .5) * ${this.cfg.night ? '.62' : '.25'}), wS = smoothstep(.30, .70, sp.b + (pe - .42) * .45);
  vec3 cg = grassCol(tin, mac, mac2, .44 + (g - .5) * .62) * mix(${this.cfg.night ? '.42' : '.86'}, 1., smoothstep(5., 34., length(vViewPosition)))${this.cfg.night ? ' * mix(1., .30 + 1.45 * smoothstep(.22, .74, texture2D(tD0, lp / 1.15).r * .55 + texture2D(tD0, rp / .47).r * .45), 1. - smoothstep(5., 17., length(vViewPosition))) * mix(1., (.40 + 1.25 * smoothstep(.30, .70, texture2D(tD0, lp / 1.9, -1.2).r * .5 + texture2D(tD0, rp / .83, -1.2).r * .5)) * (.74 + .52 * smoothstep(.35, .65, texture2D(tD1, lp / 7.).g)), smoothstep(16., 34., length(vViewPosition)))' : ''}; // 近处草叶底下的地面压暗：叶尖亮、根部暗
  ${this.cfg.night ? `{ float so1 = texture2D(tD1, lp / 6.3).g * .55 + texture2D(tD1, rp / 2.1).g * .45; so = mix(so1, so, .80); so = .5 + (so - .5) * 1.55; float sn = 1. - smoothstep(9., 24., length(vViewPosition)); if (wP * sn > .02) { vec2 q0 = lp / 1.9; float s0 = texture2D(tD0, q0).g, s1 = texture2D(tD0, q0 + vec2(.006, 0.)).g, s2 = texture2D(tD0, q0 + vec2(0., .006)).g; gN = normalize(gN + vec3(s0 - s1, 0., s0 - s2) * 3.2 * wP * sn); so = mix(so, so * .55 + s0 * .50, sn * .8); float s4 = texture2D(tD0, rp / .87).g, s5 = texture2D(tD0, rp / .87 + vec2(.008, 0.)).g, s6 = texture2D(tD0, rp / .87 + vec2(0., .008)).g, nn = 1. - smoothstep(4., 11., length(vViewPosition)); gN = normalize(gN + vec3(s4 - s5, 0., s4 - s6) * 2.2 * wP * nn); so += (s4 - .5) * .55 * nn; wS = max(wS, wP * smoothstep(.50, .64, texture2D(tD1, rp / 4.3 + .6).g + (pe - .5) * .22) * .85 * sn); { float w9 = wS * sn; if (w9 > .02) { vec2 q9 = rp / 2.3; float t0 = texture2D(tD1, q9).r, t1 = texture2D(tD1, q9 + vec2(.0045, 0.)).r, t2 = texture2D(tD1, q9 + vec2(0., .0045)).r; vec3 dn = vec3(t0 - t1, 0., t0 - t2); gN = normalize(gN + vec3(dn.x * .8 - dn.z * .6, 0., dn.x * .6 + dn.z * .8) * 3.4 * w9); so *= 1. - .35 * w9 * smoothstep(.42, .30, t0); } } /* 卵石：朝灯的一面亮、背面暗，石缝里压一圈影子 */ } } /* 近处的土路：石子、土疙瘩有高低，灯一照有亮面和暗面 */` : ''}vec3 cs = ramp(${this.look.soil.map(v3).join(', ')}, clamp(so * 1.1 + (mac - .5) * .3 - .08, 0., 1.));${this.cfg.night ? ` { cs *= mix(vec3(.78, .80, .86), vec3(1.10, 1.05, .98), smoothstep(.36, .62, texture2D(tD1, lp / 11. + .37).g)); }` : ''}
  { float tn = 1. - smoothstep(7., 20., length(vViewPosition)); if (tn > .01) { float w1 = texture2D(tD0, lp / .61 + .3).g * .6 + texture2D(tD0, rp / .29).g * .4, w2 = texture2D(tD1, rp / 3.7).g; cs *= mix(vec3(1.), mix(vec3(.80, .97, 1.24), vec3(1.24, 1.01, .76), smoothstep(.40, .60, w1 * .75 + w2 * .25)) * (.86 + .30 * smoothstep(.35, .65, w2)), tn * .85); } } // 近处的石子一颗偏冷一颗偏暖，路面也有大块深浅
  pe = mix(.50, pe, .62); vec3 cb = ramp(${this.look.gravel.map(v3).join(', ')}, clamp(pe * 1.05 + (mac2 - .5) * .22, 0., 1.));
  // 岩石：裂纹放大、减弱；陡壁是一层层横向岩层，深浅交替，层沿上长草
  // 陡壁：一块块有朝向的石面（法线贴图），朝上的面暖而亮、侧面中灰、背光面偏蓝紫；草只长在台阶上
  float rl = .60 + (rk2 - .60) * .55 + (rk - .60) * .22, ny0 = gN.y; vec3 rN = gN; float ly = vP.y * .77 + (mac2 - .5) * 1.6 + (mac - .5) * 1.1, li = floor(ly), lf = fract(ly), lh = mix(fract(sin(li * 91.7) * 437.5), fract(sin((li + 1.) * 91.7) * 437.5), smoothstep(.80, 1., lf));
  if (st > 0.) { vec4 r1 = SIDE(tRk, 9.); vec2 gd = (r1.rg * 2. - 1.) * 1.9; vec3 tu = vec3(1. - sX, 0., sX); rN = normalize(gN - (tu * gd.x + vec3(0., gd.y * 1.1, 0.)) * .78 * st); rl = mix(rl, r1.b * .82 + (rk - .6) * .18 + (lh - .5) * .16, st); }
  vec3 cr = ramp(${this.look.rock.map(v3).join(', ')}, clamp(rl * 1.12 - .06 + (mac - .5) * .18, 0., 1.)); ${this.cfg.night ? 'cr *= mix(vec3(1.), vec3(1.36, 1.33, 1.24), st); ' : ''} cr = mix(cr, cr * vec3(1.08, .98, .86), lh * st * .7);
  cr *= mix(vec3(1.), mix(vec3(.70, .76, .98), vec3(1.16, 1.06, .90), smoothstep(-.10, .62, dot(rN, uSun)) * .75 + .25 * smoothstep(.0, .7, rN.y)), st); 
  ${this.cfg.earth ? `{ float ea = ${this.cfg.earth}; if (ea > 0.) { float e1 = SIDE(tD0, 2.6).g, e2 = SIDE(tD1, 1.9).r; vec3 er = mix(vec3(.175, .115, .062), vec3(.40, .250, .135), smoothstep(.25, .85, e1 * .7 + (mac - .5) * .3 + .14)); er = mix(er, vec3(.40, .36, .28), smoothstep(.62, .74, e2) * .55); er *= mix(.92, 1.10, smoothstep(.0, .55, dot(gN, uSun))); er = mix(er, cg * 1.05, smoothstep(.30, .58, mossS + (d0.r - .45) * .6 + (gN.y - .55) * .9)); cr = mix(cr, er, ea); rN = mix(rN, gN, ea); } }` : ''}
  float nyL = mix(ny0, gG.y, .18), led = smoothstep(.62, .9, nyL + (mac2 - .5) * .5) * .75 * (1. - st) + st * max(smoothstep(.52, .66, nyL + (d0.r - .45) * .34 + (mossS - .5) * .22), smoothstep(.62, .74, mossS + (d0.r - .45) * .55) * smoothstep(.34, .60, nyL) * smoothstep(.1, .9, vP.y) * .62); ${this.cfg.turf ? `led += ${this.cfg.turf} * smoothstep(.36, .56, mossS * .6 + d0.r * .5) * .9; ` : ''}cr = mix(cr, cg * mix(.85, .78, st), clamp(led, 0., 1.)); gN = normalize(mix(rN, gN, led));
  ${this.cfg.night ? '{ float bg = texture2D(tD1, lp / 23. + .19).g * .62 + texture2D(tD1, rp / 9. + .4).g * .38; cg *= mix(vec3(.72, .78, .90), vec3(1.24, 1.18, .92), smoothstep(.34, .66, bg)); cs *= mix(.84, 1.14, smoothstep(.36, .64, texture2D(tD1, rp / 7. + .7).g)); cb *= .74; } /* 大块的深浅：从高处看草地和路都不再是一整片平色 */ ' : ''}vec3 c = mix(cg, cs, wP); c = mix(c, cb, wS * (1. - wP * .35)); c = mix(c, cr, max(wR, st));
  c *= mix(vec3(.44, .52, .40), vec3(1.), smoothstep(.22, .86, gAO)); // 东西脚下、树根：压暗偏深绿，不只减环境光
  // 水边湿一圈；水下整体压暗偏青，加晃动的光纹
  float wy = vP.y + ${this.WL} + uDrop; float wet = smoothstep(max(.14, .24 + (mac2 - .5) * .30), .10, wy) /* 上下限不能反过来：反了，干地上会冒出一块块黑斑 */ * step(vP.y, 2.); c *= mix(vec3(1.), vec3(.44, .47, .48), wet); { float fl = (1. - smoothstep(.012, .040 + .03 * pe, wy - .012 * sin(uT * 1.3 + lp.x * 1.7 + lp.y))) * step(-.05, wy) * smoothstep(.18, .5, max(gSl, st)); ${this.cfg.night ? 'c *= mix(1., .60, smoothstep(.62, .22, wy) * step(vP.y, 1.5)); ' : ''}c = mix(c, vec3(.78, .86, .86)${this.cfg.night ? ' * .5' : ''}, fl * smoothstep(.40, .55, pe) * .6); }
  vec2 cuv = lp / 6. + vec2(uT * .013, uT * .021), cg1 = dFdx(cuv), cg2 = dFdy(cuv);
  if (wy < 0. && vP.y < .0) { float ca = min(textureGrad(tD1, cuv, cg1, cg2).b, textureGrad(tD1, rp / 5. - vec2(uT * .017, uT * .011), cg1, cg2).b); c = c * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.6, wy)); c += c * smoothstep(.40, .52, ca) * .85 * smoothstep(-2., -.1, wy); }
  ${this.cfg.night ? 'c *= mix(vec3(1.), vec3(.42, .50, .56), smoothstep(8., 17., vP.y) * (1. - .88 * st)); /* 高处的草坡压暗，竖着的石壁不压：压了就成一块黑 */ if (vP.y < 1. && wy > -.02) { float wl2 = texture2D(tD1, lp / 3.1 + .13).g * .66 + texture2D(tD1, rp / .74).r * .34, up2 = .155 * smoothstep(.32, .70, wl2) + .012 * sin(uT * .9 + lp.x * 1.1 + lp.y * .7), fm = smoothstep(up2 + .010, up2 - .014, wy); c = mix(c, c * vec3(.44, .54, .62) + vec3(.004, .012, .020) * (.5 + wl2), fm * .90); c = mix(c, vec3(.15, .21, .24), smoothstep(.012, .002, abs(wy - up2)) * smoothstep(.46, .62, texture2D(tD1, lp / .9 + uT * .01).r) * .50); } c *= footAO(vP); ' : ''}diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', ambient('gAO', 'gCS') + this.lit('vP'));
    };
    { // 小块并成四大块（总共才两万面，按块剔除省下的比多出来的绘制次数少）
      const Q: number[][][] = [[], [], [], []]; for (const c of J.chunks) { let x = 0, z = 0; for (let i = 0; i < c[1]; i++) { x += V[(c[0] + i) * 3]; z += V[(c[0] + i) * 3 + 2]; } Q[(x / c[1] > this.cfg.map.x0 + this.cfg.map.span / 2 ? 1 : 0) + (z / c[1] > this.cfg.map.z0 + this.cfg.map.span / 2 ? 2 : 0)].push(c); }
      for (const q of Q) { if (!q.length) continue; const nv = q.reduce((s, c) => s + c[1], 0), ni = q.reduce((s, c) => s + c[3], 0), pv = new Float32Array(nv * 3), pi = new Uint16Array(ni); let a = 0, b = 0; for (const [vo, vn, io, n] of q) { pv.set(V.subarray(vo * 3, (vo + vn) * 3), a * 3); for (let i = 0; i < n; i++) pi[b + i] = I[io + i] + a; a += vn; b += n; }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pv, 3)); g.setIndex(new THREE.BufferAttribute(pi, 1)); g.computeBoundingSphere(); this.geos.push(g);
        const me = new THREE.Mesh(g, m); me.name = this.pre + 'terrain'; me.receiveShadow = true; me.castShadow = false; me.renderOrder = 5; this.group.add(me); this.chunks.push(me); }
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
  }
  private vegetation(pb: ArrayBuffer, leaf: THREE.Texture, T: U) {
    const geo = this.geoMap, wl = this.cfg.level;
    const WIND = `${GL_CLOUD}varying vec4 vC; varying float vH, vG, vCS; varying vec3 vWP; attribute vec4 vcol; uniform sampler2D tD1; uniform float uT, uDrop; uniform vec2 uO; uniform vec3 uCamL; uniform vec4 uFoot[${FN}];\n`;
    /** 风：整棵慢慢摇 + 叶子小幅抖；草按离镜头距离缩短，到边界正好没有，不会突然冒出来 */
    const patchV = (s: { vertexShader: string }, fade: number) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + WIND).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal.xyz;').replace('#include <begin_vertex>', `#include <begin_vertex>
  { vC = vcol; vec3 ip = instanceMatrix[3].xyz; vH = fract(sin(dot(ip.xz, vec2(12.9898, 78.233))) * 43758.5453); vCS = cloudS(tD1, ip.xz + modelMatrix[3].xz - uO, uT); vec2 q = ip.xz;
    ${fade ? `float cd = distance(ip.xz, uCamL.xz); transformed *= vec3(1. + smoothstep(8., 40., cd) * .9, 1. - smoothstep(${(fade * .55).toFixed(1)}, ${fade.toFixed(1)}, cd + vH * ${(fade * .25).toFixed(1)}), 1. + smoothstep(8., 40., cd) * .9);` : ''}
    ${fade ? `if (cd < 15.) { vec3 of = vec3(0.); float sq = 1.; for (int i = 0; i < ${FN}; i++) { if (uFoot[i].w <= 0.) continue; vec3 d = ip - uFoot[i].xyz; float l = length(d.xz) + 1e-3, k = smoothstep(.62, .08, l) * step(abs(d.y), .8) * uFoot[i].w; of.xz += d.xz / l * k * .30; sq *= 1. - .52 * k; } transformed.y *= sq; transformed.xz += transpose(mat2(instanceMatrix[0].xz, instanceMatrix[2].xz)) * of.xz * vcol.a / max(dot(instanceMatrix[0].xz, instanceMatrix[0].xz), .01); } /* 人脚边的草往外让、压低 */` : `
#ifdef TREE
    if (uv.x > .97 && uv.y > .98 && position.y > .9 && fract(vH * 9.7) > .42) transformed = vec3(0., -.5, 0.);
    { float dT = distance(ip.xz, uCamL.xz), fk = smoothstep(40., 58., dT) * smoothstep(1.8, 4.2, position.y); if (fk > 0.) { /* 远处的树：每棵按自己的位置算一套胖瘦、偏心、分叉，同一个模型也长得不一样 */
      vec4 r4 = fract(sin(vec4(dot(ip.xz, vec2(12.99, 78.23)), dot(ip.xz, vec2(39.35, 11.14)), dot(ip.xz, vec2(73.16, 52.24)), dot(ip.xz, vec2(27.17, 57.58)))) * 43758.5453); bool nd = uv.x > .75 && uv.y < .25; float az = atan(position.z, position.x), rr = length(position.xz), ty = clamp((position.y - 2.4) / 6.2, 0., 1.);
      float kk = nd ? mix(1.22, .74, r4.x) * (1. + .20 * sin(az * 2. + r4.z * 6.283) * (1. - ty)) : mix(mix(.90, 1.32, r4.x), mix(.92, .52, r4.y), ty) * (1. + .22 * sin(az * 2. + r4.z * 6.283) + .13 * sin(az * 3. + r4.w * 6.283 + ty * 2.2));
      transformed.xz *= mix(1., kk, fk); transformed.xz += (r4.xy - .5) * 1.3 * ty * ty * fk; if (!nd && vcol.a > .5) transformed.y += fk * ((r4.z - .5) * 2.0 * ty + .85 * sin(az + r4.w * 6.283) * smoothstep(1., 4.2, rr)); } }
#endif
`}
    if (abs(ip.y - ${f1(wl + .02)}) < .006 && vcol.g < .06) transformed.y -= uDrop / length(instanceMatrix[1].xyz); // 睡莲：跟着水位降
    float gw = sin(dot(q, vec2(.105, .060)) - uT * .85 + sin(q.y * .09) * .9); float gu = smoothstep(.1, 1., gw) * 1.6 + .25; vG = smoothstep(.45, 1., gw); float a = vcol.g * (.05 + .10 * gu); float ph = uT * 1.7 + q.x * .6 + q.y * .45;
    transformed.x += a * (sin(ph) + .45 * sin(uT * 4.3 + position.x * 3.1 + position.y * 2.3)); transformed.z += a * .7 * (cos(ph * .83) + .45 * sin(uT * 3.7 + position.z * 3.3 + position.y * 1.7)); }`)
        .replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y);');
    };
    const flatN = 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;';
    // 叶子：不翻背面法线（法线来自树冠球面），加一点逆光透亮
    const mkLeaf = () => this.mk(new THREE.MeshLambertMaterial({ map: leaf, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide })); const lm = mkLeaf(), wm = mkLeaf(); lm.shadowSide = THREE.DoubleSide; wm.shadowSide = THREE.BackSide; /* 木道具只用背面投影：不再自己给自己投出网格影 */ lm.defines = { TREE: '' }; this.leafMat = lm; this.woodMat = wm; if (this.cfg.night?.leaf) lm.color.setRGB(...this.cfg.night.leaf); if (this.cfg.night?.wood) wm.color.setRGB(...this.cfg.night.wood);
    const leafP = (s: THREE.WebGLProgramParametersWithUniforms) => {
      Object.assign(s.uniforms, this.U, { tD1: T.tD1 }); patchV(s, 0); softEdge(s);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying float vH, vCS; varying vec3 vWP; ${this.GLA} uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', `#include <map_fragment>
  bool isFl = vC.a > .9 && vMapUv.x < .25 && vMapUv.y > .75; // 花头：不透光、压一点，白花不再糊成光团
  ${this.cfg.night ? 'if (vMapUv.x > .875 && vMapUv.y > .5 && vMapUv.y < .75) diffuseColor.rgb *= vec3(.42, .44, .50); /* 白桦树皮夜里压暗：远处不再是一根根悬着的白杆子 */ ' : ''}{ vec2 du = dFdx(vMapUv) * 2048., dv = dFdy(vMapUv) * 2048.; float mip = max(0., .5 * log2(max(dot(du, du), dot(dv, dv)))); diffuseColor.a *= vMapUv.x > .75 && vMapUv.y < .25 ? 1. + max(0., mip - .45) * .95 : 1. + mip * .28; /* 针叶细，远了更容易糊没，多补一点 */ float ar = abs(du.x * dv.y - du.y * dv.x); if (vC.a > .5) diffuseColor.a *= smoothstep(16., 7., max(dot(du, du), dot(dv, dv)) / max(ar, 1e-3)); /* 侧对镜头的叶片只剩一条线，采到的是糊掉的深色 → 树上一颗颗黑点；直接不画 */
    bool bark = vMapUv.x > .75 && (vMapUv.y > .5 && vMapUv.y < .75 || vMapUv.y > .968 && vMapUv.x < .7815), lfy = vC.a > .5;${this.cfg.night ? '\n#ifdef TREE\n  lfy = lfy || !bark;\n#endif\n' : ''}
    if (lfy) { if (vC.a > .9) diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.33, .5, .17))) * vec3(1.05, 1.02, .90), diffuseColor.rgb, .72); diffuseColor.rgb *= vC.a > .9 ? mix(vec3(.70, .90, .76), vec3(1.02, 1.0, .74), vH) * (.90 + .20 * vC.b) : vec3(1.04, .94, 1.0) * (.94 + .12 * vC.b);
      float cy = inverseTransformDirection(normalize(vNormal), viewMatrix).y; diffuseColor.rgb *= vC.a > .9 ? isFl ? vec3(.62, .60, .56) : mix(vec3(.64, .80, .78), vec3(1.26, 1.16, .88), smoothstep(-.35, .85, cy)) : mix(vec3(.80, .62, .82), vec3(1.10, 1.08, 1.04), smoothstep(-.4, .7, cy)); ${this.cfg.night ? 'diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.33, .5, .17))) * vec3(.92, 1.0, 1.12), diffuseColor.rgb, vC.a > .9 ? .66 : .82) * mix(vec3(.72, .80, 1.0), vec3(1.05, 1.08, 1.12), smoothstep(-.3, .9, cy)); float dz = length(vViewPosition); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(.33, .5, .17))) * vec3(.58, .84, 1.34), smoothstep(4., 40., dz) * .78) * mix(1.02, .92, smoothstep(10., 50., dz)); /* 越远越蓝、越灰：近处绿、中间青、远处蓝 */ ' : ''}} ${this.cfg.night ? '\n#ifdef TREE\n  else if (vC.b < .9) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.12, 1.03, .88) * dot(diffuseColor.rgb, vec3(.33, .5, .17)), .90);\n#else\n  else if (vC.b < .9) { if (vMapUv.x > .25 && vMapUv.x < .5 && vMapUv.y > .75) { float wl0 = dot(diffuseColor.rgb, vec3(.33, .5, .17)); diffuseColor.rgb = mix(vec3(wl0) * vec3(1.06, 1.0, .92), diffuseColor.rgb, .70) * vec3(1.02, .98, .90); diffuseColor.rgb *= mix(vec3(.42, .52, .46), vec3(1.), smoothstep(-.34, .06, vWP.y)); } else diffuseColor.rgb *= vec3(1.13, 1.03, .87); } /* 木头：少一点橙，贴水的一截发黑、带青 */\n#endif\n /* 树干在蓝光里会发紫，补回灰褐 */ ' : ''}} // 一团一团的：顶上黄绿发亮、底下深绿`)
        .replace('#include <normal_fragment_begin>', flatN)
        .replace('#include <lights_fragment_end>', ambient(this.cfg.night ? '(vC.a > .9 ? .40 + vC.r * vC.r * .80 : vC.a > .5 ? .46 + vC.r * .60 : .06 + vC.r * vC.r * 1.10)' : '(vC.a > .9 ? .29 + vC.r * vC.r * .90 : vC.a > .5 ? .42 + vC.r * .62 : vC.r * vC.r * 1.15)') + (this.cfg.night ? '\n vec3 li0 = reflectedLight.indirectDiffuse;' + this.lit('vWP') + '\n if (vC.a > .5) reflectedLight.indirectDiffuse = mix(li0, reflectedLight.indirectDiffuse, .62); /* 灯旁边的树冠别烤得太黄 */' : this.lit('vWP')) + `
  if (vC.a > .5) { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * (vC.a > .9 ? vec3(.95, 1.2, .60) : vec3(1.3, .85, 1.0)) * uSunC * (.10 + .75 * bk) * (isFl ? .25 : vC.r * vC.r); } else if (vC.b > .9) totalEmissiveRadiance += diffuseColor.rgb * vec3(.80, .47, .17) * vC.r * vC.r${this.cfg.night ? ' * ' + f1(this.cfg.night.lamp) : ''}; // 灯笼的光`);
    };
    for (const x of [lm, wm]) { x.customProgramCacheKey = () => this.pre + 'leaf'; x.onBeforeCompile = leafP; }
    const gm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide }));
    gm.customProgramCacheKey = () => this.pre + 'grass';
    gm.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U, T); patchV(s, 46); softEdge(s); if (this.cfg.night) s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', THREE.ShaderChunk.fog_fragment.replace('fogC, fogFactor )', `fogC, max( fogFactor, ${MIST} ) )`));
      // 颜色在顶点算好（按草的位置取一次地面色），片元不再采样
      const NG = !!this.cfg.lights; s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${NG ? GL_LAMPS + 'varying vec3 vLm;' : ''}varying vec3 vGC; varying float vGA; uniform sampler2D tTint, tNao, tSplat; ${this.GRASS}`).replace('#include <project_vertex>', `{ vec2 lp = instanceMatrix[3].xz, uv = ${this.UV}; vec2 nn = textureLod(tNao, uv, 0.).rg * 2. - 1.; vec2 wo = (mat3(instanceMatrix) * vec3(transformed.x, 0., transformed.z)).xz; float sy0 = max(length(instanceMatrix[1].xyz), .05); transformed.y *= mix(1., .52, smoothstep(.03, .34, textureLod(tSplat, uv, 0.).r)); /* 路边的草矮下去 */ transformed.y += clamp(-dot(nn, wo) / sqrt(max(1. - dot(nn, nn), .25)), -.30, .30) / sy0; /* 一丛草跟着坡面走：外圈的叶子不再悬空 */ }
#include <project_vertex>
  { vec2 lp = instanceMatrix[3].xz, uv = ${this.UV}; vec3 tin = textureLod(tTint, uv, 0.).rgb * 2.; float mac = textureLod(tD1, lp / 47., 2.).g, mac2 = textureLod(tD1, (mat2(.8, .6, -.6, .8) * lp) / 17., 2.).g; vGA = textureLod(tNao, uv, 0.).b;
    float t = vC.a; vGC = grassCol(tin, mac, mac2, .40 + t * (.18 + .22 * vC.b)) * mix(.36, .92 + vG * .22, smoothstep(.0, .80, t)) * (.80 + .34 * vH) * mix(vec3(.86, .97, 1.08), vec3(1.30, 1.08, .68), fract(vH * 7.3) * .75) * mix(vec3(.46, .56, .42), vec3(1.), smoothstep(.22, .86, vGA)); vGC *= mix(vec3(.80, .92, 1.06), vec3(1.16, 1.04, .82), vC.b); if (vC.b > .86) vGC = mix(vGC, dot(vGC, vec3(.33, .5, .17)) * vec3(1.55, 1.18, .62), smoothstep(.25, 1., t) * .75); /* 十来片里有一片是干黄的 */ vGC *= .82 * mix(.70, 1.26, smoothstep(-.7, .8, sin(lp.x * .83 + 1.4 * sin(lp.y * .57)) * .6 + sin(lp.y * 1.21 - .8 * sin(lp.x * .71) + 2.) * .5)); ${this.cfg.night ? '{ float fd = smoothstep(16., 34., length((modelViewMatrix * vec4(instanceMatrix[3].xyz, 1.)).xyz)); vGC = mix(vGC, grassCol(tin, mac, mac2, .46) * mix(.62, .86, t), fd * .94); } /* 远处的草往地面色靠：从高处看是一片绒毛，不是一粒粒黑点 */ { float g1 = textureLod(tD1, lp / 31. + .21, 3.).g, g2 = textureLod(tD1, lp / 9. + .63, 3.).g; vGC *= mix(vec3(.66, .84, 1.06), vec3(1.28, 1.14, .74), smoothstep(.36, .64, g1 * .62 + g2 * .38)); } /* 三五米一片：有的偏黄偏亮，有的偏蓝偏暗，不是一整块绿 */ ' : ''}{ vec3 fp = instanceMatrix[3].xyz; for (int i = 0; i < ${FN}; i++) if (uFoot[i].w > 0.) vGC *= 1. - uFoot[i].w * .55 * exp(-dot(fp.xz - uFoot[i].xz, fp.xz - uFoot[i].xz) * 5.) * step(abs(fp.y - uFoot[i].y), .8); } }${NG ? '\n  vLm = lamps(vWP + vec3(0., .15, 0.), vec3(0., 1., 0.)) * (.40 + .95 * vC.a);' : ''}`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying vec3 vGC; varying float vGA, vCS; ${NG ? 'varying vec3 vLm; ' : ''}${GL_AMB} uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', '{ vec3 gv = normalize(vViewPosition); if (abs(dot(normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))), gv)) < .13 && abs(inverseTransformDirection(gv, viewMatrix).y) < .24) discard; } /* 正好侧对镜头的草叶只剩一条虚线：不画 */ diffuseColor.rgb = vGC * mix(.74, 1.16, smoothstep(.36, .54, vC.r)); /* 叶子当中一道折痕：一半暗一半亮 */')
        .replace('#include <normal_fragment_begin>', flatN)
        .replace('#include <lights_fragment_end>', ambient('vGA * mix(.86, 1.1, vC.a)') + (NG ? '\n  reflectedLight.indirectDiffuse += diffuseColor.rgb * vLm;' : '') + `
  { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1.0, 1.15, .55) * uSunC * (.04 + .5 * bk) * vC.a; }`);
    };
    const rm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); this.rockMat = rm; rm.customProgramCacheKey = () => this.pre + 'rock';
    rm.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U, T); patchV(s, 0); softEdge(s);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC; varying float vH, vCS; varying vec3 vWP; ${this.GLA}${GL_FOOT} uniform sampler2D tD0, tD1, tRb; uniform float uDrop, uT; uniform vec3 uSun; varying vec2 vRu, vYw;`)
        .replace('#include <map_fragment>', `bool bkd = vC.a > .3 && vC.a < .5; vec4 bk = texture2D(tRb, vRu); vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix); float nyR = nW.y;
  if (bkd) { vec3 no = bk.rgb * 2. - 1.; nW = normalize(vec3(no.x * vYw.x - no.z * vYw.y, no.y, no.x * vYw.y + no.z * vYw.x)); nyR = nW.y; ${this.cfg.night ? 'nyR -= .16; /* 苔藓按石头原来的朝向长，只在顶面 */ nW = normalize(mix(nW, vec3(-.25, .72, .45), .66)); ' : ''}} // 雕刻过的石头：法线和明暗都从烘焙图集来
  vec3 w3 = pow(abs(nW), vec3(4.)); w3 /= w3.x + w3.y + w3.z; vec3 q = vWP / (2.6 + vC.a * 26.) + vH * 7.;
  float rk = texture2D(tD0, q.zy).b * w3.x + texture2D(tD0, q.xz).b * w3.y + texture2D(tD0, q.xy).b * w3.z; float mo = texture2D(tD1, vWP.xz / 3.3).g, gr = texture2D(tD0, vWP.xz / 1.1).r, en = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y * 2.) / 1.9).g;
  rk = .62 + (rk - .62) * ${this.cfg.night ? '1.05' : '.55'}; float bs = clamp((bk.a - .25) / .75, 0., 1.); if (bkd) rk = ${this.cfg.night ? '.36 + bs * .72 + (rk - .62) * .55' : '.16 + bs * .92 + (rk - .62) * .16'}; vec3 c = mix(vec3(.075, .08, .08), (bkd ? mix(vec3(.385, .352, .295), vec3(.355, .345, .315), vH) : mix(vec3(.45, .435, .39), vec3(.40, .44, .46), vH)), clamp(rk * 1.35 - .12, 0., 1.)); c *= .78 + .46 * vC.r; c = vC.b > .3 && vC.b < .6 ? c * vec3(1.40, 1.22, .98) : mix(c, c * vec3(.40, .47, .56), vC.b); // 礁石：深青灰湿石，和浅色河岸石、石龟都分得开
  float wy = vWP.y + ${this.WL} + uDrop; c *= mix(vec3(1.02, 1.0, 1.06), vec3(1.20, 1.07, .92), smoothstep(-.15, .65, dot(nW, uSun)));
  c = mix(c, mix(vec3(.05, .09, .018), vec3(.27, .36, .08), gr) , smoothstep(${this.cfg.night ? '.58, .92' : '.56, .80'}, nyR * .80 + mo * .55 + (gr - .5) * ${this.cfg.night ? '.62 + (en - .5) * .5' : '.34'} - .10) * smoothstep(.16, .46, wy + (en - .5) * .55 + (gr - .5) * .20) * (.92 - vC.b * .62) * (vC.a > .01 && vC.a < .1 ? smoothstep(.46, .60, mo + (gr - .5) * .3) : 1.)); if (vC.a > .01 && vC.a < .1) c *= mix(vec3(.58, .64, .60), vec3(1.), smoothstep(-.46, -.26, vWP.y)); // 踏石：青苔只长几块；平时泡在水里的一截颜色更深
  if (vC.a > .01 && vC.a < .1) { float tp = smoothstep(.72, .92, nW.y) * smoothstep(-.30, -.42, vWP.y); c = mix(c, vec3(.075, .215, .225), smoothstep(-.42, -.95, vWP.y) * .92 * (1. - tp)); c = mix(c, vec3(.40, .46, .36) * (.80 + .35 * mo), tp * .85); } // 踏石：水下的石面留亮，一眼看得出一块块圆石； // 越深越融进水色，不再像一块块玻璃板
  if (vWP.y < 1.5) { c *= mix(vec3(1.), vec3(.42, .46, .48), smoothstep(${this.cfg.night ? '.46, .16, wy + (en - .5) * .26' : '.22, .13, wy + (en - .5) * .10'})); if (wy < 0. && !(vC.a > .01 && vC.a < .1)) { vec3 q3 = vWP / 2.3; vec3 bed = vec3(.27, .245, .19) * (.80 + .40 * (texture2D(tD1, q3.zy).r * w3.x + texture2D(tD1, q3.xz).r * w3.y + texture2D(tD1, q3.xy).r * w3.z)) * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.6, wy)); c = mix(c, bed, smoothstep(.0, -.34, wy)); c = mix(c, vec3(.050, .120, .112), smoothstep(-.10, -.75, wy) * .80); } // 水线：上面 15 厘米湿的，下面融进水色
    float fl = (1. - smoothstep(.008, .028, wy - .010 * sin(uT * 1.4 + vWP.x * 2.3 + vWP.z * 1.7) - .022 * (en - .5))) * smoothstep(-.03, -.01, wy) * smoothstep(.80, .45, nW.y); c = mix(c, vec3(.74, .82, .82), fl * smoothstep(.40, .62, texture2D(tD1, vec2((vWP.x - vWP.z * .8) / 2.1 + uT * .02, (vWP.z + vWP.x * .6) / 2.1)).g) * smoothstep(.36, .60, texture2D(tD1, vWP.xz * 1.7).r) * ${this.cfg.night ? '.13' : '.34'}); } // 贴着石头一圈细白沫
  ${this.cfg.water?.boil ? `c *= mix(vec3(.52, .58, .62), vec3(1.), smoothstep(4., 9., distance(vWP.xz, vec2(${f1(this.cfg.water.boil.at[0])}, ${f1(this.cfg.water.boil.at[1] - 2)}))));` : ''}
  ${this.cfg.night ? 'c *= mix(vec3(.72, .78, .88), bkd ? vec3(.54, .60, .71) : vec3(.47, .53, .65), smoothstep(.9, 2.6, vWP.y)); c *= mix(1., .30, smoothstep(.04, -.26, wy)); /* 泡在水里的一截压暗：石头坐在水里，不是漂着 */ { float so = smoothstep(1.35, .55, distance(vWP.xz, vec2(3., 41.))); c *= mix(vec3(1.), vec3(.46, .40, .37) * (.72 + .5 * en), so); } /* 营火边的石头是黑的，不再发白 */ { float fz = smoothstep(18., 52., length(vViewPosition)); if (fz > 0.) { float lm = dot(c, vec3(.33, .5, .17)), nz = texture2D(tD1, vWP.xz / 5.3 + vWP.y * .31).g * .6 + texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y * 1.7) / 3.1).g * .4; c = mix(c, vec3(.088, .102, .132) * (.45 + .95 * nz) + lm * vec3(.34, .38, .46) * (.6 + .8 * nz), fz * .88); } } /* 远处嵌在崖脚的石块：背光那一面原来是一块块平平的深色，换成和崖壁一样的深浅 */ ' : ''}diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = bkd ? normalize((viewMatrix * vec4(nW, 0.)).xyz) : normalize(vNormal); vec3 nonPerturbedNormal = normal;').replace('#include <lights_fragment_end>', ambient(this.cfg.night ? '(bkd ? max(smoothstep(.05, .62, bs), .55 * smoothstep(26., 60., length(vViewPosition))) : vC.r) * footAO(vWP)' : '(bkd ? smoothstep(.05, .62, bs) : vC.r)') + this.lit('vWP').replace('* lamps', this.cfg.night ? '* .62 * lamps' : '* lamps'));
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRu, vYw;').replace('#include <project_vertex>', '#include <project_vertex>\nvRu = uv; vYw = normalize(instanceMatrix[0].xz);');
    };
    // 天上的浮空岛别被雾吃光
    const FOG = THREE.ShaderChunk.fog_fragment.replace('gl_FragColor.rgb, fogC, fogFactor )', 'gl_FragColor.rgb, fogC, max( fogFactor * mix( 1., .42, smoothstep( 24., 40., vWP.y ) ), ${MIST} ) )'.replace('${MIST}', MIST)); // 后一半见 MIST
    // 通用精修的石头、岩壁（hero_rock.ts）和阔叶树（hero_leaf.ts）：那两个文件几章共用、不改；夜里的颜色、灯光、远处变蓝都在这里另外加
    const hm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); hm.customProgramCacheKey = () => this.pre + 'hero';
    hm.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.U, T); patchV(s, 0); softEdge(s); heroRockFrag(s, { amb: this.GLA, foot: GL_FOOT, ambient, level: this.cfg.level, WL: this.WL, moss: [[.050, .100, .064], [.082, .156, .094], [.130, .232, .140]] });
      s.fragmentShader = s.fragmentShader.replace('* .55 * smoothstep(60., 25., vd)', '* .16 * smoothstep(60., 25., vd)').replace('#include <alphatest_fragment>', `diffuseColor.rgb *= mix(vec3(.60, .69, .88), vec3(.50, .59, .78), smoothstep(.9, 2.6, vWP.y)) * mix(1., .80, smoothstep(26., 48., vd));
  { float so = smoothstep(1.35, .55, distance(vWP.xz, vec2(3., 41.))); diffuseColor.rgb = mix(diffuseColor.rgb, dot(hc.rgb, vec3(.33, .5, .17)) * vec3(.250, .205, .180), so); } /* 营火边的石头是黑的 */
  diffuseColor.rgb = mix(vec3(.105, .098, .084) * (.55 + .95 * texture2D(tD1, vWP.xz / .9 + vWP.y * .7).g), diffuseColor.rgb, smoothstep(-.50, -.345, vWP.y)); /* 泡在水里的那截换成湖底碎石的颜色：太白像影子，太黑透过水又成了一块蓝板 */
  { float fz = smoothstep(22., 70., vd), lm = dot(diffuseColor.rgb, vec3(.33, .5, .17)); diffuseColor.rgb = mix(diffuseColor.rgb, lm * vec3(.72, .98, 1.42), fz * .70); } /* 越远越蓝 */\n#include <alphatest_fragment>`)
        .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse += diffuseColor.rgb * lamps(vWP, nW) * .72;\n#include <aomap_fragment>`); };
    const W3: LeafLook['wood'] = [[.030, .026, .026], [.112, .092, .080]], NT: LeafLook['tones'] = [[.66, .82, 1.0], [1.0, 1.0, .96], [1.24, 1.12, .74]], NIGHT: Record<string, LeafLook> = { // 夜里的叶子：阔叶树、针叶树、灌木、蕨和开小花的矮灌木
      hleaf: { dark: [.018, .046, .040], mid: [.034, .084, .062], light: [.054, .124, .086], vary: [.10, .06, .02], wood: W3, lift: 1.35 },
      hpine: { dark: [.011, .034, .036], mid: [.021, .060, .054], light: [.044, .102, .078], vary: [.10, .05, .02], wood: W3, lift: 1.35, graze: 9, tip: .20 },
      hshr: { dark: [.010, .028, .016], mid: [.027, .064, .031], light: [.062, .112, .050], vary: [.24, .14, .0], wood: W3, lift: 1.1, graze: 5, near: .5, tones: NT },
      hlow: { dark: [.010, .028, .016], mid: [.030, .068, .032], light: [.064, .114, .050], vary: [.20, .08, .0], wood: W3, lift: 1.1, graze: 7, near: .5, bloom: [.44, .48, .66], tones: NT } };
    const [hl, hp, hs, hw] = (['hleaf', 'hpine', 'hshr', 'hlow'] as const).map((kd) => { const x = this.mk(new THREE.MeshLambertMaterial({ map: (kd === 'hpine' ? T.tHP : kd === 'hlow' ? T.tHW : T.tHL).value as THREE.Texture, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide })); x.shadowSide = THREE.DoubleSide; x.customProgramCacheKey = () => this.pre + kd;
      x.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.U, { tD1: T.tD1, tBk: T.tBk }); patchV(s, 0); softEdge(s); heroLeafFrag(s, { amb: this.GLA, foot: GL_FOOT, ambient, look: NIGHT[kd] });
        s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', `{ float dz = length(vViewPosition), lm = dot(diffuseColor.rgb, vec3(.33, .5, .17)), fa = smoothstep(44., 92., dz), tr = fract(vH * 3.7 + .2); vec3 tn = mix(mix(vec3(.80, 1.12, .82), vec3(.60, 1.02, 1.06), tr), mix(vec3(.74, .92, 1.10), vec3(.84, .90, 1.22), tr), fa);
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(lm, ${kd === 'hpine' ? '.030' : '.040'}, smoothstep(24., 80., dz) * .45) * tn, smoothstep(${kd === 'hleaf' || kd === 'hpine' ? '8., 50.' : '16., 56.'}, dz) * .78) * mix(1., .80, smoothstep(10., 45., dz)) * mix(1., 1.42, fa) * mix(1., mix(.80, 1.22, tr), smoothstep(12., 40., dz)); } /* 近处绿，中间青绿、一棵一个深浅，远处淡蓝灰 */\n#include <alphatest_fragment>`)
          .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse += diffuseColor.rgb * lamps(vWP, inverseTransformDirection(normal, viewMatrix)) * .60;\n#include <aomap_fragment>`); }; return x; });
    for (const mm of [lm, wm, rm, hm, hl, hp, hs, hw]) { const f0 = mm.onBeforeCompile; mm.onBeforeCompile = (s, r) => { f0.call(mm, s, r); s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', FOG); }; }
    // 礁石单独一份材质：漂流时石头从筏边滑到镜头跟前会挡住筏尾，按整块石头到镜头的距离网点淡出，旁边的小石先消失
    const rf = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); rf.customProgramCacheKey = () => this.pre + 'reef';
    rf.onBeforeCompile = (s, r) => { rm.onBeforeCompile.call(rm, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vFd; uniform float uRaftV;').replace('#include <project_vertex>', '#include <project_vertex>\n{ float rs = length(instanceMatrix[1].xyz), rd = distance((modelMatrix * instanceMatrix[3]).xz, cameraPosition.xz); vFd = uRaftV > 0. ? (rs > .7 ? smoothstep(3.9, 4.9, rd) : smoothstep(4.9, 5.9, rd)) : 1.; }'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFd;').replace('void main() {', 'void main() {\n  if (vFd < .995 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) >= vFd) discard;'); };
    const M = { leaf: lm, grass: gm, rock: rm, wood: wm, reef: rf, hero: hm, hleaf: hl, hpine: hp, hshr: hs, hlow: hw };
    // 布点表 → 每种来源一份矩阵（按 12 米格子排好），再开出每种模型的实例池
    const pl = new Uint32Array(pb, 0, 1)[0], PJ = JSON.parse(new TextDecoder().decode(new Uint8Array(pb, 4, pl))) as Record<string, number>; const dv = new DataView(pb, 4 + pl), N0 = dv.byteLength / 10, F = new Float32Array(N0 * 6); for (let i = 0, b = 0, a = 0; i < N0; i++, b += 10, a += 6) { F[a] = dv.getUint16(b, true) / 128 - 256; F[a + 1] = dv.getUint16(b + 2, true) / 128 - 256; F[a + 2] = dv.getUint16(b + 4, true) / 128 - 256; F[a + 4] = dv.getUint16(b + 6, true) / 3000; F[a + 3] = dv.getUint8(b + 8) / 255 * 6.2831853; F[a + 5] = dv.getUint8(b + 9) / 256; } let o = 0, total = 0;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(); const cap = new Map<string, number>();
    for (const [k, n] of Object.entries(PJ)) {
      const lod = this.lods[k]; const A = F.subarray(o, o += n * 6); if (!lod) { console.warn('环境：没有模型', this.cfg.id, k); continue; }
      const idx = [...Array(n).keys()], ce = lod.kind === 'grass' || lod.r < 1 ? 8 : 20, ck = (i: number) => Math.floor((A[i * 6] + 200) / ce) * 1000 + Math.floor((A[i * 6 + 2] + 200) / ce); idx.sort((a, b) => ck(a) - ck(b));
      const mat = new Float32Array(n * 16), pos = new Float32Array(n * 5), cells: (typeof this.srcs)[number]['cells'] = []; let ca = 0;
      const tq = new THREE.Quaternion(), ta = new THREE.Vector3(); idx.forEach((i, j) => { const a = i * 6, s = A[a + 4]; q.setFromAxisAngle(up, A[a + 3]); const tree = /^(oak|birch|pine|willow|cherry|bush)/.test(k), h1 = Math.abs(Math.sin(A[a] * 12.9 + A[a + 2] * 78.2)), h2 = Math.abs(Math.sin(A[a] * 39.3 + A[a + 2] * 11.1)); if (tree) q.premultiply(tq.setFromAxisAngle(ta.set(Math.cos(h1 * 40), 0, Math.sin(h1 * 40)), (k.startsWith('pine') ? .035 : .085) * h2)); const far0 = k === 'oakF', sy = far0 ? .62 + .74 * h1 : tree ? .78 + .46 * h1 : 1; /* 每棵树歪一点点、高矮胖瘦不一样 */ if (k !== 'lily' && Math.abs(A[a + 1] - wl - .02) < .012) A[a + 1] -= .025; /* 着色器按这个高度认睡莲（跟着水位走），别的东西错开 */ m4.compose(P.set(A[a], A[a + 1], A[a + 2]), q, S.set(s * (far0 ? .74 + .50 * h2 : tree ? .86 + .30 * h2 : 1), s * sy, s * (far0 ? .80 + .40 * h1 : tree ? .90 + .24 * h1 : 1))).toArray(mat, j * 16); pos.set([A[a], A[a + 1], A[a + 2], s, A[a + 5]], j * 5);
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
  private lOrd: { i: number; d: number }[] = []; private lDir = new THREE.Vector3();
  /** 灯比 12 盏多时：挑离镜头近的、在镜头前面的（远处湖对岸的灯也要有倒影） */
  private pickLights(cam: THREE.PerspectiveCamera) {
    const L = this.lights, c = this.U.uCamL.value, f = cam.getWorldDirection(this.lDir), P = this.U.uLP.value, C = this.U.uLC.value, W = this.U.uLW.value; if (this.lOrd.length !== L.length) this.lOrd = L.map((_, i) => ({ i, d: 0 }));
    for (const o of this.lOrd) { const l = L[o.i], x = l.p[0] - c.x, y = l.p[1] - c.y, z = l.p[2] - c.z, d = Math.hypot(x, y, z); o.d = l.k <= 0.001 ? 1e9 : Math.max(0, d - l.r) * (x * f.x + y * f.y + z * f.z < -l.r ? 4 : 1); } this.lOrd.sort((a, b) => a.d - b.d);
    // 站在岸边看湖对面：名额里照不到画面的灯（整圈光都在镜头背后）让出来，给正前方对岸的灯，最多两盏，水面中间才有它们的倒影。照得到画面的灯一盏都不换
    if (c.y < 8) { let n = 0; const O = this.lOrd, at = (o: { i: number }) => { const l = L[o.i], x = l.p[0] - c.x, y = l.p[1] - c.y, z = l.p[2] - c.z; return [x * f.x + y * f.y + z * f.z, Math.hypot(x, y, z)]; }; for (let j = NL; j < O.length && n < 2; j++) { const q = L[O[j].i]; if (O[j].d > 1e8 || q.p[1] > 4) continue; const [v, d] = at(O[j]); if (d < 34 || v < d * .8) continue; let k = -1; for (let i = NL - 1; i >= 0; i--) { const l = L[O[i].i]; if (at(O[i])[0] < -l.r) { k = i; break; } } if (k < 0) break; const t = O[k]; O[k] = O[j]; O[j] = t; n++; } }
    for (let i = 0; i < NL; i++) { const o = this.lOrd[i], l = o && L[o.i]; if (!l || l.k <= 0.001) { P[i].set(0, -999, 0, 1); C[i].set(0, 0, 0); W[i] = 0; continue; } P[i].set(l.p[0], l.p[1], l.p[2], 1 / (l.r * l.r)); C[i].set(l.c[0] * l.k, l.c[1] * l.k, l.c[2] * l.k); W[i] = l.w ?? 1; }
  }
  private lastLite = false; private lastA = 0;
  private wide = new THREE.PerspectiveCamera(); private fr = new THREE.Frustum(); private pm = new THREE.Matrix4();
  /** 镜头挪了 0.7 米或转了约 2 度才重算一次（视锥放宽了一点，中间几帧不会露馅） */
  cull(cam: THREE.PerspectiveCamera) {
    { const l = this.group.parent?.parent?.getObjectByName('life'); if (l) for (const c of l.children) if (c.visible && c.name.startsWith('life_butterflies')) { c.visible = false; this.lifeBf.push(c); } } // 第一章那群围着领队飞的蝴蝶会贴到镜头上，这一章用自己的（立体蝴蝶可能晚到，每帧看一眼）
    if (!this.ready || this.dead) return; const lite = this.lite; if (lite !== this.lastLite || cam.aspect !== this.lastA) { this.lastLite = lite; this.lastA = cam.aspect; this.lastP.set(1e9, 0, 0); }
    this.U.uCamL.value.copy(cam.position).sub(this.o.origin); if (this.lights.length) this.pickLights(cam);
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
          if (d > L.max || (L.kind === 'grass' && ((d > 16 && rd > (this.cfg.night ? 1.03 - (d - 16) / 30 : 1.15 - (d - 16) / 34)) || (lite && rd > .5)))) continue; const R = L.r * sc; if (d - R > sh && !vis(x, y + R * .5, z, R)) continue;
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
varying vec3 vWP; uniform vec4 uRaft; uniform float uRaftV; uniform sampler2D tFlow, tWatN, tD1, tCloud; uniform float uT, uDrop; uniform vec2 uO; uniform vec3 uP[${N}], uSun, uSunC; uniform vec2 uPath[${Math.max(1, path.length)}]; ${GL_AMB}${this.cfg.lights ? `uniform vec4 uLP[${NL}]; uniform vec3 uLC[${NL}]; uniform float uLW[${NL}];` : ''} vec3 gN; float gF, gS, gOut = 0., gRip = .5, gTree = 0., gBw = .5, shoreA = 1.;${PR.length ? `
uniform samplerCube ${PR.map((_, i) => 'uR' + i).join(', ')}; uniform vec3 uRp[${PR.length}]; uniform float uHasR;
vec3 refl(vec3 P, vec3 R, float lod){ vec3 a = vec3(0.); float w = 1e-4, q, m = 1e9; vec3 d;${PR.map((_, i) => ` d = P - uRp[${i}]; m = min(m, dot(d.xz, d.xz));`).join('')}${PR.map((_, i) => ` d = P - uRp[${i}]; q = exp((m - dot(d.xz, d.xz)) / 230.); if (q > .03) { a += textureLod(uR${i}, normalize(R * sqrt(400. + dot(d.xz, d.xz) * 1.8) + d * vec3(1., 0., 1.)), lod).rgb * q; w += q; }`).join('')} return w > .02 ? a / w : vec3(-1.); }` : ''}`)
          .replace('#include <map_fragment>', `vec2 lp = vWP.xz - uO, uv = ${this.UV};
  ${fix === '' ? 'vec4 F = texture2D(tFlow, uv); vec2 v = F.rg * 2. - 1.; float dep = F.b * F.b * 3. - uDrop, rap = F.a; if (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) { v = vec2(.12, .04); dep = 3.; rap = 0.; }' : fix === 'up' ? 'vec2 v = vec2(.1, .8); float dep = .55, rap = .25;' : 'vec2 v = vec2(.05, .03); float dep = .75, rap = 0.;'}
  ${fix === '' && this.cfg.night ? 'float outM = smoothstep(.030, .0, min(min(uv.x, 1. - uv.x), min(uv.y, 1. - uv.y)) - .012); /* 地图外面的水：只剩一片暗色，不反光 */ ' : 'float outM = 0.; '}float p0 = fract(uT * .28), p1 = fract(uT * .28 + .5), wk = abs(p0 * 2. - 1.); vec2 wuv = lp / 4.6, vv = v * 1.15;
  vec3 a0 = texture2D(tWatN, wuv - vv * p0).rgb, a1 = texture2D(tWatN, wuv + .37 - vv * p1).rgb, a2 = texture2D(tWatN, lp / 1.7 - v * uT * .16 + vec2(uT * .02, .3)).rgb, a3 = texture2D(tWatN, lp / 19. + uT * .006).rgb;
  vec3 wv = mix(a0, a1, wk); vec2 sl = (wv.rg - .5) * (1. + rap * 1.6) + (a2.rg - .5) * .55 + (a3.rg - .5) * .7; float cdist = length(vViewPosition); sl *= mix(1., .24, smoothstep(10., 60., cdist))${this.cfg.night ? ' * ' + f1(this.cfg.night.calm) : ''};
  gN = normalize(vec3(-sl.x * .62, 1., -sl.y * .62)); float h = mix(wv.b, a2.b, .35);
  vec2 vd = v / max(length(v), 1e-3); float clr = 0.; // 踏石上方的水变清：一眼看出水下有一排石头
  // 泡沫：岸边一圈 + 急流 + 石头周围
  float fo = 0.; ${fix === '' ? `float sh = (1. - smoothstep(0., .10, dep)) * mix(.30, 1., smoothstep(.40, .56, a2.b)); float shw = texture2D(tD1, lp / 9.).g; fo = sh * smoothstep(.36, .62, h + sh * .42 - .30 + shw * .34 + .07 * sin(uT * 1.1 - dep * 16.)) * .46; float lane = 9.; ${lane ? `if (lp.y > ${f1(lane.from)}) for (int i = 0; i < ${path.length - 1}; i++) { vec2 a = uPath[i], b = uPath[i + 1], ab = b - a; float k = clamp(dot(lp - a, ab) / dot(ab, ab), 0., 1.); lane = min(lane, length(lp - a - ab * k)); }` : ''}
  if (rap > .03) { vec2 g1 = dFdx(wuv) * 1.3, g2 = dFdy(wuv) * 1.3, sd = vd * .055, fv = vd * .85; float s0 = 0., s1 = 0.; for (int k = 0; k < 4; k++) { vec2 o = sd * (float(k) - 1.5); s0 += textureGrad(tWatN, wuv * 1.3 + o - fv * p0, g1, g2).b; s1 += textureGrad(tWatN, wuv * 1.3 + .5 + o - fv * p1, g1, g2).b; } float s = mix(s0, s1, wk) * .25; // 顺着流向取平均 → 拉长的水纹；两段交替推进，不会越拉越歪
    fo = max(fo, smoothstep(.55, .66, s + (rap - .7) * .06) * smoothstep(.05, .5, rap) * mix(.14, 1., smoothstep(.5, 1.9, lane)) * mix(.08, 1., smoothstep(.46, .62, a2.b)) * .66); }
  if (uRaftV > 0.) { vec2 q = lp - uRaft.xy; float al = dot(q, uRaft.zw), si = abs(dot(q, vec2(-uRaft.w, uRaft.z))); float hull = length(max(vec2(si, abs(al)) - vec2(1.0, 1.35), 0.)); fo = max(fo, smoothstep(.40, .02, hull + (a2.b - .5) * .7) * smoothstep(.40, .60, h + .05) * .72); float bk = -al - 1.0; if (bk > 0. && bk < 11.) { float arm = si - (1.05 + bk * .30); fo = max(fo, exp(-arm * arm / (.035 + bk * .018)) * smoothstep(10., 1., bk) * smoothstep(.42, .66, h * .7 + a2.b * .5) * .72 * uRaftV); fo = max(fo, smoothstep(1.0 + bk * .1, .2, si) * smoothstep(3.0, .2, bk) * smoothstep(.46, .62, a2.b) * .38 * uRaftV); } }
  ${W.boil ? `if (lp.y < ${f1(W.boil.z)}) fo = max(fo, (1. - smoothstep(1.4, 4.6, distance(lp * vec2(.75, 1.), vec2(${f1(W.boil.at[0])}, ${f1(W.boil.at[1])})))) * smoothstep(.34, .58, h + .16)); if (lp.y < ${f1(W.boil.z + 6)}) { float bd = distance(lp * vec2(.85, 1.), vec2(${f1(W.boil.at[0] * .85)}, ${f1(W.boil.at[1])})) + (a3.b - .5) * 1.6; fo = max(fo, smoothstep(.62, .95, sin(bd * 2.5 - uT * 1.5)) * smoothstep(9., 4., bd) * smoothstep(2.2, 3.4, bd) * smoothstep(.40, .60, h + .06) * .85); }` : ''} // 瀑布脚下：一圈白沫 + 往外推的几圈
  ${st ? `int i0 = abs(lp.y - ${f1(st.z)}) < ${f1(st.half)} ? 0 : ${st.n}, i1 = lp.y > ${f1(st.restFrom)} ? ${N} : ${st.n};` : `int i0 = 0, i1 = ${pts.length && (this.o.foam ?? []).length ? N : 0};`} // 踏石 12 个点只在踏石附近算，礁石那些只在下游算
  for (int i = i0; i < i1; i++) { vec2 d = lp - uP[i].xy; float al = dot(d, vd); float st = step(uP[i].z, 1.); float r = length(d - v * max(al, 0.) * mix(.45, .10, st)); float q = r / (uP[i].z * mix(.80, 1., st)); float ring = smoothstep(.55, .84, q) * (1. - smoothstep(.86, mix(1.16, 1.35, st), q)); ring *= mix(1., smoothstep(.15, .75, dot(d, vd) / max(length(d), .01)) * smoothstep(.40, .58, a2.b) * .62, st); fo = max(fo, ring * smoothstep(mix(.40, .50, st), .70, h * .8 + ring * .24) * .9); clr = max(clr, st * (1. - smoothstep(.75, 1.9, q))); } // 只在石头外圈起沫，不盖住石头本身` : fix === 'up' ? 'fo = smoothstep(.56, .72, h) * .5;' : ''}
  dep = mix(dep, .16, clr); float dk = 1. - exp(-max(dep, 0.) * 1.15); vec3 c = mix(${v3(this.look.waterShallow)}, ${v3(this.look.waterDeep)}, dk);
  ${fix === '' && this.cfg.night ? 'gBw = texture2D(tD1, vec2(lp.x * .8 + lp.y * .6, (lp.y * .8 - lp.x * .6) * 2.4) / 88.).g * .62 + texture2D(tD1, lp / 29. + .3).g * .38; gBw = smoothstep(.34, .66, gBw); c *= mix(.68, 1.45, gBw); c = mix(c, vec3(.024, .100, .128), smoothstep(2.7, .2, dep) * .50); /* 湖面一条条风吹过的深浅，靠岸发青：从高处看不再是一整片死蓝 */' : ''}
  ${fix === '' ? `float pd = lane; c = mix(c * 1.12, c * vec3(.62, .74, .82), (1. - smoothstep(1., 4., pd)) * ${lane ? `smoothstep(${f1(lane.from)}, ${f1(lane.from + 6)}, lp.y)` : '0.'});` : ''}
  ${W.boil ? `c = mix(c, mix(vec3(.21, .60, .55), vec3(.014, .205, .275), dk), smoothstep(${f1(W.boil.z + 9)}, ${f1(W.boil.z)}, lp.y));` : ''}
  if (uRaftV > 0.) { vec2 q = lp - uRaft.xy; float hl = length(max(vec2(abs(dot(q, vec2(-uRaft.w, uRaft.z))), abs(dot(q, uRaft.zw))) - vec2(.9, 1.25), 0.)); float hs = 1. - smoothstep(0., .60, hl); c = mix(c, vec3(.022, .075, .086), hs * .62); dk = max(dk, hs * .97); }
  float shore = 1.; ${fix === '' ? 'shore = smoothstep(.02, .20, dep);' : fix === 'pool' && W.pools ? `{ vec2 pq = abs(lp - vec2(${f1(W.pools[0].x)}, ${f1(W.pools[0].z)})) - vec2(${f1(W.pools[0].w / 2 - .8)}, ${f1(W.pools[0].d / 2 - .8)}) + 2.4; float pd2 = length(max(pq, 0.)) + min(max(pq.x, pq.y), 0.) - 2.4 + (texture2D(tD1, lp / 2.9).g - .5) * 1.7 + (texture2D(tD1, lp / 1.1).g - .5) * .35; shore = smoothstep(.16, -.30, pd2); fo = max(fo, smoothstep(.22, .02, abs(pd2 + .06)) * smoothstep(.40, .58, a2.b) * .5); }` : ''} // 筏底下的软影子
  c *= .85 + h * .3; gF = fo; diffuseColor.rgb = mix(c, vec3(.74, .82, .81)${this.cfg.night ? ' * .55' : ''}, fo); diffuseColor.a = max(max(mix(.10, .88, 1. - exp(-max(dep, 0.) * 1.45)), (dk - .9) * 9.6 * step(.5, uRaftV + .2)), fo * .95); gS = 1.; shoreA = shore; gOut = outM; gRip = h * .55 + a2.b * .45;`)
          .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
          .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { vec3 V = normalize(cameraPosition - vWP); float nv = clamp(dot(gN, V), 0., 1.); float fr = .035 + .75 * pow(1. - nv, 4.5); vec3 R = reflect(-V, gN); R.y = abs(R.y);
    vec3 sky = mix(${v3(this.look.reflect[0])}, ${v3(this.look.reflect[1])}, smoothstep(.02, .55, R.y)); // 天光倒影
    { float ra = atan(R.z, R.x) / 6.2831853; vec4 rc = textureLod(tCloud, vec2(ra + uT * .00012, 1. - asin(clamp(R.y, 0., 1.)) / 1.0472), 2.5); sky = mix(sky, mix(vec3(.34, .46, .60), vec3(.86, .86, .82), rc.r)${this.K}, rc.g * .75); float tl = .17 + .10 * textureLod(tD1, vec2(ra * 9., .3), 0.).g + .05 * textureLod(tD1, vec2(ra * 31., .7), 0.).g; sky = mix(sky, mix(vec3(.045, .10, .035), vec3(.10, .19, .075), smoothstep(.05, .22, R.y))${this.K ? this.K + ' * .8' : ''}, smoothstep(tl + .05, tl - .05, R.y) * .72); } // 倒影：云、岸边树林的轮廓
    ${PR.length ? `if (uHasR > .5) { vec3 Rr = reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .62 * smoothstep(7., 38., length(vViewPosition))))); vec3 rr = refl(vWP - vec3(uO.x, 0., uO.y), normalize(vec3(Rr.x, max(abs(Rr.y), .015), Rr.z)), 1. + 1.5 * smoothstep(20., 70., length(vViewPosition))); if (rr.x >= 0.) { ${this.cfg.night ? 'rr = mix(rr, mix(vec3(.62, .92, 1.42) * dot(rr, vec3(.3, .5, .2)), vec3(.040, .085, .150), .45), .92 * smoothstep(9., 34., length(vViewPosition))); /* 远处的水面只留明暗、不留颜色：灯和花树的倒影不再拉成一道道弧线 */ ' : ''}sky = max(${this.cfg.night ? 'min(rr * mix(vec3(.62), vec3(1.30), smoothstep(.02, .16, dot(rr, vec3(.3, .5, .2)))), vec3(.26, .32, .42))' : 'rr'}, vec3(.040, .085, .090)${this.K}); fr = .05 + .82 * pow(1. - nv, 3.4); } } // 真的倒影：岸上的树、石头、天空` : ''}${fix === '' && this.cfg.night ? `
    { vec3 Rt = reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .45))); vec2 rd = normalize(Rt.xz + 1e-5); float rt = max(Rt.y, .004) / max(length(Rt.xz), .05), tr = 0., tn = textureLod(tD1, vec2(dot(lp, vec2(rd.y, -rd.x)) * .045, .31), 0.).g, ht = 3.6 + 6.5 * tn; for (int i = 0; i < 6; i++) { float fi = float(i) + .8 * gRip, dm = 1.2 + fi * 2.7 + fi * fi * .36, l0 = smoothstep(.10, .0, textureLod(tFlow, uv + rd * dm / 224., 0.).b); tr = max(tr, smoothstep(1.18, .72, rt * dm / ht) * l0 * (1. - smoothstep(7., 25., dm))); } gTree = tr * (1. - gOut) * mix(.60, 1., smoothstep(.36, .60, gRip)); sky *= mix(.80, 1.22, gBw); sky = mix(sky, vec3(.008, .024, .034) + vec3(.010, .020, .024) * gRip, gTree * .86); } /* 顺着倒影的方向往前找岸：岸上有树林就压一片深色的树影，上沿跟着树顶高低 */` : ''}
    float sd = max(dot(reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .55 * smoothstep(6., 30., length(vViewPosition))))), uSun), 0.); ${this.cfg.night ? `float g0 = pow(sd, 150.) * 1.55 + pow(sd, 36.) * .13; vec3 glint = uSunC * vec3(.86, .98, 1.10) * g0 / (1. + g0 * 1.5) * ${f1(this.cfg.night.glint * 2.1)} * (1. - gOut); /* 月光碎光：收成柔的银蓝色，不再是一片撕碎的白纸 */
    { vec3 Rm = reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .66))); float dl = length(vViewPosition), ca = 1. - dot(normalize(Rm.xz + 1e-5), normalize(uSun.xz)), el = Rm.y - uSun.y, sp = mix(smoothstep(.40, .66, gRip) * mix(.62, 1., smoothstep(6., 22., dl)), .46, smoothstep(26., 90., dl)); float mp = exp(-ca * mix(170., 240., smoothstep(5., 50., dl))) * exp(-el * el * (el > 0. ? 5. : 3.2)) * (.10 + .90 * sp); glint += vec3(.42, .60, .86) * mp * .76 * mix(.36, 1., smoothstep(4., 15., dl)) * mix(1., .34, smoothstep(9., 20., cameraPosition.y)) * (1. - gOut); } /* 月光路：月亮正下方一条碎银子，从对岸一直铺到船边 */` : 'vec3 glint = uSunC * (pow(sd, 420.) * 10. + pow(sd, 36.) * .16);'}${this.cfg.lights ? `
    vec3 lr = vec3(0.); { vec3 pl = vec3(lp.x, vWP.y, lp.y); vec3 Rl = reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .60))); vec2 rh = normalize(Rl.xz); for (int i = 0; i < ${NL}; i++) { if (uLW[i] <= 0.) continue; vec3 d = uLP[i].xyz - pl; float dh = length(d.xz) + .01, dl = length(d); float ca = 1. - dot(rh, d.xz / dh), el = Rl.y - d.y / dl; float s = exp(-ca * (900. + dh * 52.)) * exp(-el * el * (el > 0. ? 22. : 52.)); lr += uLC[i] * uLW[i] * s * .80 * (1. + 1.5 * smoothstep(28., 60., dl)) / (1. + dl * .022); } lr *= mix(.22, 1.25, smoothstep(.40, .60, gRip)) * vec3(1.06, .86, .56); lr = lr / (1. + max(lr.r, max(lr.g, lr.b)) * .75); } /* 灯下一条竖着的光带，被水波打断；不再是一大片铜色 */` : ''}
    float lit = clamp(dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(diffuseColor.rgb, vec3(.333)), 1e-3) * .8, .25, 1.);
    reflectedLight.indirectDiffuse = diffuseColor.rgb * uAmbS * 1.15; reflectedLight.directDiffuse *= .75; float k = fr * (1. - gF); { float dt = 1. - gTree * .72 * smoothstep(.12, .45, fr); reflectedLight.indirectDiffuse *= dt; reflectedLight.directDiffuse *= dt; }${this.cfg.lights ? ' { float lk = 1. - clamp(max(lr.r, max(lr.g, lr.b)) * 1.5, 0., .88); reflectedLight.indirectDiffuse *= lk; reflectedLight.directDiffuse *= lk; sky *= lk; } /* 灯的倒影盖住底下的蓝：橙的才是橙的，不会混成肉粉色 */' : ''}
    totalEmissiveRadiance += sky * k * .95 + glint * (1. - gF) * lit${this.cfg.lights ? ' + lr * (1. - gF)' : ''}; ${this.cfg.night ? 'float shn = smoothstep(.42, .02, dep); totalEmissiveRadiance += vec3(.014, .040, .050) * shn * (.55 + .9 * a2.b) + vec3(.10, .155, .18) * smoothstep(.045, .0, abs(dep - .055 - .030 * sin(uT * .9 + lp.x * 1.1 + lp.y * .7) - (a2.b - .5) * .10)) * smoothstep(.42, .62, a2.b); /* 岸边浅水发青，再有一线细细的水沫：水和岸不再一刀切 */ if (gOut > 0.) { reflectedLight.indirectDiffuse *= 1. - gOut; reflectedLight.directDiffuse *= 1. - gOut; totalEmissiveRadiance = mix(totalEmissiveRadiance, ' + v3(this.look.haze) + ', gOut); } ' : ''}diffuseColor.a = max(diffuseColor.a, min(1., k * 1.1)) * shoreA; }`);
        if (this.cfg.night) s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', THREE.ShaderChunk.fog_fragment.replace('fogC, fogFactor )', 'fogC, fogFactor * ( 1. - gOut ) )')); // 地图外的水不吃那层越远越白的雾：从高处看，树背后不再冒出一片片白碎片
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
      fragmentShader: `varying vec3 vD; uniform sampler2D tCloud, tD1; uniform float uT; uniform vec3 uSun, uSunC; float sh2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float svn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(sh2(i), sh2(i + vec2(1., 0.)), f.x), mix(sh2(i + vec2(0., 1.)), sh2(i + vec2(1., 1.)), f.x), f.y); }
void main(){ vec3 d = normalize(vD); float y = max(d.y, 0.); vec3 c = mix(${v3(this.look.sky[0])}, ${v3(this.look.sky[1])}, smoothstep(0., .17, y)); c = mix(c, ${v3(this.look.sky[2])}, smoothstep(.10, .55, y));
  float sd = max(dot(d, uSun), 0.), moon = 0., halo = 0.; vec3 night = vec3(0.), mooC = vec3(1.); ${this.cfg.night ? `{ // 夜空：三档星星、一条淡银河、一轮圆月（按屏幕算圆，靠边也不会拉成椭圆）
    float up = smoothstep(.03, .30, d.y); vec2 sp = d.xz / (1. + max(d.y, 0.)); float mw = exp(-pow(dot(d, normalize(vec3(.62, .30, -.52))) * 3.1, 2.)); float dust = svn(sp * 5.) * .48 + svn(sp * 11. + 3.) * .30 + svn(sp * 23. + 7.) * .22; /* 用算出来的噪声：贴图里的石子纹放大了是一圈圈卷线 */ night += vec3(.085, .110, .20) * mw * smoothstep(.34, .72, dust) * up;
    for (int k = 0; k < 2; k++) { vec2 q = sp * (k == 0 ? 34. : 84.), ic = floor(q); vec3 h = fract(sin(vec3(dot(ic, vec2(127.1, 311.7)), dot(ic, vec2(269.5, 183.3)), dot(ic, vec2(419.2, 371.9))) + float(k) * 7.) * 43758.5453); float on = step(k == 0 ? .84 : .80 - mw * .34, h.z); vec2 o = fract(q) - (.2 + .6 * h.xy); float r = length(o), px = fwidth(q.x) * .75, big = step(.955, h.z); float sz = k == 0 ? mix(.030 + .026 * h.x, .075, big) : .050; float a = smoothstep(sz + px, max(sz - px, 0.), r) * min(1., sz / px); if (k == 0) a += big * exp(-r * r * 90.) * .35; night += mix(vec3(.66, .80, 1.), vec3(1., .88, .70), h.y) * a * on * up * (k == 0 ? mix(.80, 1.5, big) : .34) * (.72 + .28 * sin(uT * (1. + h.x * 2.5) + h.y * 40.)); }
    vec3 vs = mat3(viewMatrix) * uSun, vd = mat3(viewMatrix) * d; if (vs.z < -.05 && vd.z < -.05) { vec2 mq = (vd.xy / -vd.z - vs.xy / -vs.z) * (-vs.z) / .047; float mr = length(mq), mp = fwidth(mr); moon = smoothstep(1. + mp, 1. - mp, mr); vec2 cq = mq * .5; float cr = 0.; { vec2 wq = mq + (vec2(texture2D(tD1, mq * .11 + .17, 1.).g, texture2D(tD1, mq * .11 + .63, 1.).g) - .5) * 1.1; cr = smoothstep(.40, .12, length((wq - vec2(-.30, .28)) * vec2(1., 1.25))) * .13 + smoothstep(.34, .10, length(wq - vec2(.24, .40))) * .10 + smoothstep(.46, .14, length((wq - vec2(-.12, -.30)) * vec2(.8, 1.2))) * .11 + smoothstep(.22, .06, length(wq - vec2(.52, .02))) * .08; } /* 月海：几大块晕开的暗斑，不是一个个圆坑 */ float mar = texture2D(tD1, cq * .22 + .31, 1.5).g; mooC = vec3(1.02, 1.0, .90) * (.80 - .30 * smoothstep(.44, .64, mar) - cr * 1.5) * (1. - .34 * mr * mr * mr); halo = (1. - moon) * (exp(-max(0., mr - 1.) * 1.9) * .24 + exp(-max(0., mr - 1.) * .42) * .10); } c += uSunC * (pow(sd, 26.) * .07 + pow(sd, 6.) * .045); }` : `c += uSunC * (pow(sd, 1200.) * 5. + pow(sd, 60.) * .22 + pow(sd, 8.) * .10);`}
  // 高空薄云 + 一圈手绘积云（贴图：R 受光，G 厚度），慢慢往下风漂
  vec2 p = d.xz / (y + .22); float ci = texture2D(tD1, p * .10 + uT * .0004, 2.).g * .6 + texture2D(tD1, p * vec2(.31, .16) + .4, 2.).g * .4; c = mix(c, vec3(.86, .92, .96)${this.K}, smoothstep(.52, .80, ci) * smoothstep(.12, .4, y) * ${this.cfg.night ? '.0' : '.42'}); /* 夜里不要薄云：放大了是一圈圈卷线 */
  float az = atan(d.z, d.x) / 6.2831853, el = asin(clamp(d.y, -1., 1.)) / 1.0472; vec2 gx = dFdx(d.xz), gy = dFdy(d.xz); vec4 cl = textureGrad(tCloud, vec2(az + uT * .00012, 1. - el), gx * .16 ${this.cfg.night ? '+ vec2(.017, 0.)' : ''}, gy * .16 ${this.cfg.night ? '+ vec2(0., .017)' : ''}) * step(0., el); /* 夜里的云糊一点：不要一圈圈鱼鳞边 */
  float lt = cl.r; vec3 cc = mix(${v3(this.look.cloud[0])}, ${v3(this.look.cloud[1])}, smoothstep(.36, .93, lt)); cc += uSunC * pow(sd, 6.) * .10; cc = mix(cc, ${v3([this.look.sky[0][0], this.look.sky[0][1] - .02, this.look.sky[0][2]])}, .50 * smoothstep(.16, .0, y)); ${this.cfg.night ? `float cv = smoothstep(.10, .62, cl.g); c += night * (1. - cv) * (1. - moon); c = mix(c, mooC, moon * (1. - cv * .82)); c += vec3(.62, .74, 1.) * halo * (1. - cv * .45); cc += vec3(.20, .26, .36) * halo * 2.2 * lt; ` : ''}c = mix(c, cc, cl.g * ${f1(.96 * this.look.cloudAmount)}${this.cfg.night ? ' * mix(.35, 1., smoothstep(.06, .34, y))' : ''});
  gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
    const s = new THREE.Mesh(g, m); s.name = this.pre + 'sky'; s.frustumCulled = false; s.renderOrder = 8; this.sky = s; this.group.add(s);
    // 远山：三层，越远越淡越蓝；顶上带雪白和林线，顶点色画
    const hc = this.cfg.hills ?? { x: 0, z: 0, dense: 99 }, pos: number[] = [], hh: number[] = [], idx: number[] = [], wood: number[][] = []; const rnd = (i: number, k: number) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
    const vn = (x: number, k: number, per: number) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return rnd(((i % per) + per) % per, k) * (1 - u) + rnd((((i + 1) % per) + per) % per, k) * u; };
    [[330, 106, 40, 5], [235, 62, 34, 9], [168, 30, 30, 13]].forEach(([R, H, seg0, per], k) => {
      const seg = seg0 * 5, rows = 7, base = pos.length / 3;
      const hAt = (t: number) => { const rid = 1 - Math.abs(vn(t * per, k, per) * 2 - 1), r2 = 1 - Math.abs(vn(t * per * 3, k + 29, per * 3) * 2 - 1); return k ? H * (.32 + .55 * rid * vn(t * per * 2, k + 7, per * 2) + .30 * vn(t * per * 4, k + 11, per * 4) + .12 * vn(t * per * 11, k + 17, per * 11)) : H * (.20 + .80 * Math.pow(rid, 1.7) * (.45 + .55 * vn(t * per * 2, 7, per * 2)) + .24 * r2 * r2 + .10 * vn(t * per * 9, 17, per * 9)); }; // 最远一层是尖的雪峰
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
  vec3 near = mix(vec3(.070, .165, .105), vec3(.165, .315, .165), smoothstep(.25, .75, l)) * mix(.86, 1.10, c2);
  near = mix(vec3(.135, .260, .115) * (.82 + .3 * c2), near, smoothstep(.10, .26, vHh.x));
  near = mix(vec3(.40, .40, .27), near, smoothstep(.10, .75, vP.y + (c2 - .5) * .8)); near = mix(near, vec3(.10, .185, .095), smoothstep(2.6, 1.0, vP.y) * smoothstep(.55, .95, vP.y + (c2 - .5) * .8) * .7); // 湖对岸：水边一条浅滩，后面一道矮树丛，树才有地方站
  vec3 mid = mix(vec3(.176, .307, .343), vec3(.270, .456, .478), smoothstep(.30, .68, l)); 
  // 雪峰：大面分受光 / 背光，几道岩脊从山顶散开往下、断断续续；雪线参差不齐
  float g3 = texture2D(tD1, vec2(az * 26. + vP.y / 300., vP.y / 120.)).g - .5, g4 = texture2D(tD1, vec2(az * 80. - vP.y / 160., vP.y / 60. + .3)).g - .5; float zig = g3 * 1.5 + g4 * .9;
  float sh = smoothstep(-.10, .06, -vHh.w + zig * .85), sn = smoothstep(.40, .46, vHh.z + g3 * .30 + g4 * .16);
  vec3 snow = mix(vec3(.560, .730, 1.02), vec3(.205, .315, .600), sh); snow = mix(snow, vec3(.181, .231, .328), smoothstep(.16, .24, g4 + g3 * .5) * smoothstep(.70, .52, vHh.z) * .8);
  snow = mix(snow, vec3(.330, .490, .820), (1. - sh) * smoothstep(.10, .20, texture2D(tD1, vec2(az * 40. + vP.y / 230., vP.y / 210. + .6)).g - .5 + g4 * .3) * smoothstep(1.02, .86, vHh.z) * .75); // 受光面上几道往下走的浅蓝雪脊
  vec3 far = mix(mix(vec3(.330, .480, .640), vec3(.195, .305, .480), sh), snow, sn);
  vec3 c = k < .5 ? far : k < 1.5 ? mid : near; ${this.cfg.night ? `c = (k < .5 ? ${v3(this.look.hills[0])} : k < 1.5 ? ${v3(this.look.hills[1])} : ${v3(this.look.hills[2])}) * (.86 + .28 * smoothstep(.2, .9, dot(n, uSun) * .5 + .5)) * mix(.92, 1.06, c2) * mix(1., .56, smoothstep(.0, .5, max(-n.z, -n.x))); /* 南边、东边的山正对月亮，压回来 */
  { float Lg = k < .5 ? 74. : k < 1.5 ? 46. : 30., S = az * 6.2831853 * (k < .5 ? 345. : k < 1.5 ? 250. : 182.); vec2 q = vec2(S / Lg, vP.y / Lg * 1.05 + k * .37); q.x += (texture2D(tD1, q * vec2(.11, .13) + .3, 1.).g - .5) * 2.8 + q.y * .35; vec2 e = vec2(.05, 0.);
    #define RG(P) (texture2D(tD1, (P) * vec2(.30, .20) + .13, 3.6).g * .70 + texture2D(tD1, (P) * vec2(.80, .46) + .57, 3.0).g * .30)
    float h0 = RG(q), hx = (RG(q + e.xy) - RG(q - e.xy)) * 4.2, hy = (RG(q + e.yx) - RG(q - e.yx)) * 2.4; vec3 rd = normalize(vec3(vP.x, 0., vP.z)), ts = vec3(-rd.z, 0., rd.x), n2 = normalize(-rd * .75 + vec3(0., .62, 0.) - ts * hx * .95 - vec3(0., hy * .8, 0.));
    float sd2 = clamp(dot(n2, normalize(ts * sign(dot(ts, uSun) + .001) * .8 + vec3(0., .62, 0.) - rd * .30)) * 1.0 + .12, 0., 1.), lt = smoothstep(.05, 1., sd2), gl = smoothstep(.60, .30, h0), ut = smoothstep(.10, 1., vHh.x);
    c *= mix(vec3(.93, .94, .97), vec3(1.07, 1.06, 1.05), lt * (.45 + .55 * ut)) * mix(.82, 1.12, smoothstep(-.95, .95, -vHh.w + (texture2D(tD1, vec2(az * 14., vP.y / 210.), 2.5).g - .5) * .9)); c = mix(c, ${v3(this.look.haze)} * 1.08, gl * .14 * (1. - ut * .5)); c *= mix(1.10, .92, ut); } ` : ''}c = mix(c, ${v3(this.look.haze)}, (1. - vHh.x) * (1. - vHh.x) * (k < .5 ? .55 : k < 1.5 ? .60 : ${this.cfg.night ? '.62' : '.16'})); gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
    const h = new THREE.Mesh(hg, hm); h.name = this.pre + 'hills'; h.frustumCulled = false; h.renderOrder = 6; this.group.add(h); this.info.hills = idx.length / 3;
    // 近层山坡上种一圈远树，山脊线是毛茸茸的树林而不是光滑的面
    { const g2 = this.geoMap.get('pineH'); if (g2) { const hw = this.mk(new THREE.MeshBasicMaterial({ map: leafT, alphaTest: .4, fog: false, side: THREE.DoubleSide })); if (this.cfg.night) { hw.color.setScalar(this.cfg.night.dim); hw.customProgramCacheKey = () => this.pre + 'hillwood'; hw.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\n  { vec2 du = dFdx(vMapUv) * 2048., dv = dFdy(vMapUv) * 2048.; diffuseColor.a *= 1. + .55 * max(0., .5 * log2(max(dot(du, du), dot(dv, dv)))); } diffuseColor.rgb = mix(diffuseColor.rgb, ${v3(this.look.haze)}, .60);`); }; } /* 夜里：远处的树也要融进雾里，不能比近处的还黑 */ const cA = new THREE.Color(.64, .86, .84), cB = new THREE.Color(1.02, 1.10, 1.02), cc = new THREE.Color(); /* 单独一份不吃雾的材质：树要比山深，山脊才读得成树林 */ const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), mx = this.cfg.map.x0 + this.cfg.map.span / 2, mz = this.cfg.map.z0 + this.cfg.map.span / 2, SEC: number[][] = Array.from({ length: 10 }, () => []); wood.forEach(([x, wyy, z], i) => (this.cfg.night && wyy > 19.8 ? [] : SEC[Math.min(9, Math.floor((Math.atan2(z - mz, x - mx) / 6.28319 + .5) * 10))]).push(i)); /* 山脊最高处的树只露个尖，看着像天上一个黑点：不种 */
      for (const S of SEC) { if (!S.length) continue; /* 按方向分成十块：镜头背后的山脊树不用画 */ const im = new THREE.InstancedMesh(g2, hw, S.length); S.forEach((i, j) => { const [x, y, z, r] = wood[i], r2 = rnd(i, 91), sc = (.42 + r2 * r2 * .95); cc.copy(cA).lerp(cB, rnd(i, 92) > .5 ? .85 : .12); im.setColorAt(j, cc); m4.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, r * 6.28), new THREE.Vector3(sc * 1.1, sc, sc * 1.1)); im.setMatrixAt(j, m4); }); im.computeBoundingSphere(); im.name = this.pre + 'hillwood'; this.group.add(im); this.steps.push(im); } this.info.hillwood = wood.length; } }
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
  /** 拍倒影用的环境：每帧拍一面（约二十帧拍完，不卡），hide = 拍的时候先藏起来的东西（角色、会动的） */
  reflectStep(R: THREE.WebGLRenderer, scene: THREE.Scene, hide: THREE.Object3D[], all = false) {
    const pr = this.cfg.water?.probes ?? []; if (!this.ready || this.dead || !pr.length || (this.RU.uHasR?.value === 1 && !this.probeQ?.length)) return;
    if (!this.probeQ) { this.probeQ = []; for (let k = 0; k < pr.length; k++) { const rt = new THREE.WebGLCubeRenderTarget(192, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.probeRT.push(rt); for (let f = 0; f < 6; f++) this.probeQ.push([k, f]); } this.cubeCam = new THREE.CubeCamera(.3, 900, this.probeRT[0]); this.cubeCam.coordinateSystem = R.coordinateSystem; this.cubeCam.updateCoordinateSystem(); }
    const vis: [THREE.Object3D, boolean][] = []; for (const o of [this.o.water, this.skirt, ...this.mist, ...this.duck, ...this.group.children.filter((c) => /cherry|lamp|lily|LILY/.test(c.name)), ...hide]) if (o) /* 花树和灯不进环境倒影：它们的倒影另外画，不然湖上会有一道道紫色、橙色的弧 */ { vis.push([o, o.visible]); o.visible = false; }
    const rt0 = R.getRenderTarget(), au = R.shadowMap.autoUpdate, nu = R.shadowMap.needsUpdate, ac = R.autoClear; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = false; R.autoClear = true;
    do { const [k, f] = this.probeQ.shift()!, c = this.cubeCam!, ch = c.children[f] as THREE.PerspectiveCamera; c.position.set(...pr[k]).add(this.o.origin); c.updateMatrixWorld(true); const fc = this.faceCam; fc.position.setFromMatrixPosition(ch.matrixWorld); fc.quaternion.setFromRotationMatrix(ch.matrixWorld); this.lastP.set(1e9, 0, 0); this.cull(fc); for (const [o] of vis) o.visible = false; // 每一面各自挑一遍看得见的草木（挑的时候会重新打开，要再藏一次）
      const t = this.probeRT[k].texture; t.generateMipmaps = f === 5; R.setRenderTarget(this.probeRT[k], f); R.render(scene, ch); if (f === 5) this.RU['uR' + k].value = t; } while (all && this.probeQ.length);
    R.setRenderTarget(rt0); R.shadowMap.autoUpdate = au; R.shadowMap.needsUpdate = nu; R.autoClear = ac; for (const [o, v] of vis) o.visible = v; this.lastP.set(1e9, 0, 0); if (!this.probeQ.length) this.RU.uHasR.value = 1;
  }

  /** 灯塔点亮以后，倒影重新拍一遍（拍完之前先用旧的） */
  reprobe() { if (this.probeRT.length && this.probeQ && !this.probeQ.length) for (let k = 0; k < this.probeRT.length; k++) for (let f = 0; f < 6; f++) this.probeQ.push([k, f]); }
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
