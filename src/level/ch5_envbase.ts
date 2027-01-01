// 通用环境引擎（12-25 从第二章的 ch2_world.ts 拆出来，三章共用）：
// 一整张连续地形 + 实例化草木石头 + 流向水面 + 瀑布 + 天空和远山。只管外观，碰撞和玩法由各章自己的灰盒负责。
// 性能做法：每种模型只有一次绘制；镜头动了才重新挑「看得见、够近」的实例；远处换省面数的版本；全部用便宜的 Lambert 光照。
// 每章写一份 EnvCfg（参考 ch2_world.ts），不改这个文件；要加新能力，加可选字段、默认值保持第二章的样子。
// 资源由 tools/envart 生成：共用的在 models/env_common/，每章自己的在各章目录。
import { Lawn } from './ch5_lawn';
import * as THREE from 'three';
import { roundMush } from './env_mush';
import { HERO_TEX, heroRockFrag } from './hero_rock';
import { HERO_BARK, HERO_LEAF, HERO_LOW, HERO_PINE, LEAF_GREEN, LEAF_LOW, LEAF_PINE, LEAF_SHRUB, heroLeafFrag, type LeafLook } from './hero_leaf';
import { Sakura } from './ch5_sakura';
import { Kit } from './ch5_kit';

type U = Record<string, { value: unknown }>;
type V3 = [number, number, number];
export interface WorldOpts { origin: THREE.Vector3; water?: THREE.Mesh; foam?: THREE.Vector3[]; path?: THREE.Vector2[] }
type LodDef = { near: string[]; far?: string[]; lod?: number; max: number; shadow?: boolean; r: number; kind: 'leaf' | 'grass' | 'rock' | 'wood' | 'reef' | 'sak' | 'bark' | 'hero' | 'hleaf' | 'hpine' | 'hlow' | 'hshr'; mid?: string[]; midAt?: number };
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
  /** 主次：这些地方（x, z, 半径）最亮，其余压暗一点，视线有落点 */ focus?: [number, number, number][];
  /** 离线画好的远山全景 hills2.webp 和积云 cloud2.webp（tools/envart/ch2/far.py） */ far2?: boolean;
  /** 本章自己的叶片图集（放在本章目录），不写就用公用的 */ leaf?: string;
  /** 整面雕刻的峭壁：本章目录里有 cliff.wasm + cliffn.webp（tools/envart/ch2/cliff.py） */ cliff?: boolean;
  models?: boolean;                                            // 本章目录里另有 models.wasm（自己的模型），和共用的合并
}
const LOOK: EnvLook = {
  ambSky: [.62 * .60, .78 * .60, .95 * .60], ambGround: [.42 * .5, .44 * .5, .26 * .5], sun: [1, .92, .76],
  grass: [[.050, .125, .030], [.135, .285, .066], [.30, .50, .135]], soil: [[.13, .078, .040], [.40, .262, .140], [.70, .52, .32]], gravel: [[.13, .10, .068], [.40, .345, .255], [.60, .545, .435]], rock: [[.120, .119, .118], [.385, .370, .338], [.63, .605, .54]],
  waterShallow: [.20, .40, .27], waterDeep: [.012, .105, .140], reflect: [[.80, .84, .74], [.22, .45, .72]],
  sky: [[.52, .70, .74], [.19, .45, .70], [.055, .22, .54]], cloud: [[.36, .48, .70], [1.04, 1.01, .94]], cloudAmount: 1,
  haze: [.52, .70, .76],
};
/** 树种按一片一片分：返回这一带是不是以针叶为主 */
const vnW = (x: number, z: number) => Math.sin(x * 2.1 + Math.sin(z * 1.7) * 1.3) + Math.sin(z * 2.7 - x * .8) > .1;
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
  flW: { near: ['flW'], max: 30, r: .5, kind: 'leaf' }, flY: { near: ['flY'], max: 30, r: .5, kind: 'leaf' }, flP: { near: ['flP'], max: 30, r: .5, kind: 'leaf' }, flB: { near: ['flB'], max: 30, r: .5, kind: 'leaf' }, mush: { near: ['mush'], max: 26, r: .3, kind: 'leaf' },
  grass: { near: ['grass', 'grass_b'], max: 44, r: .4, kind: 'grass' }, grassT: { near: ['grassT'], max: 52, r: .8, kind: 'grass' },
};
for (const [k, r, max] of [['gate', 4, 200], ['tent', 2.4, 160], ['bench', 1, 70], ['stump', .8, 80], ['mlog', 2, 90], ['sign', 1.4, 90], ['lamp', 1.5, 110], ['dock', 3.2, 120], ['crate', .9, 100], ['trough', 1.6, 100], ['mats', .9, 60]] as const) LOD[k] = { near: [k], max, shadow: true, r, kind: 'leaf' };
for (const k of ['gate', 'tent', 'bench', 'stump', 'mlog', 'sign', 'lamp', 'dock', 'crate', 'trough', 'mats']) LOD[k].kind = 'wood';
LOD.fence = { near: ['fence', 'fence_b'], max: 85, shadow: true, r: 1.7, kind: 'wood' }; LOD.cherry = { near: ['cherry'], max: 220, shadow: true, r: 6.5, kind: 'leaf' }; LOD.reef = { near: ['reef'], far: ['reef_f'], lod: 30, max: 160, shadow: true, r: 1.5, kind: 'reef' };
LOD.isle = { near: ['isle'], max: 900, r: 1.2, kind: 'rock' }; LOD.isleV = { near: ['isleV'], max: 900, r: 1.3, kind: 'leaf' }; LOD.pebb = { near: ['pebb', 'pebb_b', 'pebb_c', 'pebb_d'], max: 34, r: .6, kind: 'rock' }; LOD.petal = { near: ['petal'], max: 30, r: .9, kind: 'leaf' }; LOD.shelf = { near: ['shelf'], max: 80, shadow: true, r: 1.3, kind: 'wood' }; LOD.light = { near: ['light'], max: 900, r: 19, kind: 'wood' };
for (const [k, r, max] of [['deer', 1, 120], ['fawn', .9, 110], ['squir', .4, 40], ['frog', .2, 32], ['pot', .9, 60], ['rug', .9, 60], ['kfish', 1, 60]] as const) LOD[k] = { near: [k], max, shadow: r > .5, r, kind: 'wood' };
LOD.rabbit = { near: ['rabbit', 'rabbit_b'], max: 60, r: .4, shadow: true, kind: 'wood' }; LOD.flag = { near: ['step', 'step_b'], max: 60, r: .6, kind: 'rock' };
const BK = ['A', 'B', 'C', 'D', 'E', 'F'].map((c) => 'block' + c); const SK = ['A', 'B', 'C', 'D'].map((c) => 'slab' + c); LOD.slab = { near: SK, far: SK.map((c) => c + '_f'), lod: 30, max: 260, shadow: true, r: 3, kind: 'rock' }; LOD.block = { near: BK, far: BK.map((c) => c + '_f'), lod: 27, max: 260, shadow: true, r: 1.7, kind: 'rock' }; // 岩壁上嵌的石块
for (let k = 0; k < 5; k++) LOD['rock' + k] = { near: ['rock' + k], far: [`rock${k}_f`], lod: 24, max: 260, shadow: true, r: 1.5, kind: 'rock' };

/** 草地颜色：地面和草叶共用同一个公式，草根和地面才接得上。lum 0..1 */
const glGrass = (G: [V3, V3, V3]) => `vec3 grassCol(vec3 tin, float mac, float mac2, float lum) { float g = clamp(lum + (mac - .5) * .30, 0., 1.); vec3 c = (g < .5 ? mix(${v3(G[0])}, ${v3(G[1])}, g * 2.) : mix(${v3(G[1])}, ${v3(G[2])}, g * 2. - 1.)) * tin; c *= mix(.80, 1.10, smoothstep(.34, .66, mac * .6 + mac2 * .4)); c = mix(c, c * vec3(1.26, 1.06, .62), smoothstep(.50, .74, mac2) * .72); c = mix(c, c * vec3(.68, .92, 1.08), smoothstep(.48, .27, mac2) * .66); return c; }\n`;
/** 云影：一大片一大片慢慢飘过的明暗，地面、草、树、石头用同一份，草坪不再一片平光 */
const GL_CLOUD0 = (F: [number, number, number][]) => `float cloudS(sampler2D t, vec2 p, float T) { float c = mix(.70, 1.06, smoothstep(.32, .44, textureLod(t, p / 44. + vec2(T * .020, T * .012), 2.5).g));${F.length ? ` float k = 0.; vec2 d;${F.map(([x, z, r]) => ` d = (p - vec2(${f1(x)}, ${f1(z)})) / ${f1(r)}; k = max(k, exp(-dot(d, d)));`).join('')} c = mix(c * .93, max(c, .98) * 1.04, k);` : ''} return c; }\n`;
const GL_AMB = 'uniform vec3 uAmbS, uAmbG;\n';
/** 阴影贴图范围的边上慢慢淡掉：原来是一刀切，远处能看见一条直直的阴影边 */
const TAP = [[0, 0], [1.3, .5], [-1.3, -.5], [.5, -1.3], [-.5, 1.3]];
const SHADOW_PARS = () => THREE.ShaderChunk.shadowmap_pars_fragment.replace(/vogelDiskSample\( (\d), 5, phi \) \* radius/g, (_, i) => `vec2( ${TAP[+i][0].toFixed(2)}, ${TAP[+i][1].toFixed(2)} ) * texelSize.x`).replace(/return mix\( 1\.0, shadow, shadowIntensity \);/g, 'vec2 sE = min( shadowCoord.xy, 1. - shadowCoord.xy ); return mix( 1.0, shadow, shadowIntensity * smoothstep( 0., .07, min( min( sE.x, sE.y ), ( 1. - shadowCoord.z ) * .6 ) ) );');
/** 远处的雾：晴天淡淡的紫蓝，起雾时整片都是雾的颜色 */
const FOG5 = () => THREE.ShaderChunk.fog_fragment.replace(/mix\( fogColor, vec3\([^)]*\), (smoothstep\([^;]*\)) \);/, 'mix( fogColor, vec3( .62, .69, .84 ), $1 * (1. - uFogC.a) );').replace(/mix\( gl_FragColor\.rgb, vec3\([^)]*\), mistF \)/, 'mix( gl_FragColor.rgb, uFogC.rgb, mistF * .8 )').replace(/#endif\s*$/, 'gl_FragColor.rgb += ( fract( sin( dot( gl_FragCoord.xy, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ) - .5 ) * .008 * fogFactor;\n#endif\n');
const softEdge = (s: { fragmentShader: string }, k = 1) => { s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', k === 1 ? SHADOW_PARS() : SHADOW_PARS().replace(/shadowIntensity \* smoothstep/g, `shadowIntensity * ${k} * smoothstep`));  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uFogC;').replace('#include <fog_fragment>', FOG5()); };
/** 环境光：天空色 / 地面反光色按朝向混合，再乘遮蔽；替掉 three 的半球光（那盏灯是给第一章配的） */
const ambient = (ao: string, cs = 'vCS') => `#include <lights_fragment_end>
  { vec3 nw = inverseTransformDirection(normal, viewMatrix); float aoV = ${ao}; reflectedLight.indirectDiffuse = diffuseColor.rgb * mix(uAmbG, uAmbS, clamp(nw.y * .5 + .5, 0., 1.)) * aoV; reflectedLight.directDiffuse *= mix(.45, 1., aoV) * (${cs}); }`;

const SHRUB5: [V3, V3, V3] = [[.62, .74, .86], [.90, .95, .96], [1.02, .99, .86]]; // 一丛一个深浅：最亮那档压下来，不像荧光绿的毛线球
const HERO5: Record<'tree' | 'low' | 'shrub', LeafLook> = {
  tree: { ...LEAF_GREEN, dark: [.044, .104, .034], mid: [.072, .150, .034], light: [.106, .190, .046], lift: 1.45 }, 
  low: { ...LEAF_LOW, mid: [.049, .104, .022], light: [.080, .138, .032], bloom: [.62, .46, .54], tones: SHRUB5 }, shrub: { ...LEAF_SHRUB, mid: [.047, .102, .021], light: [.076, .135, .032], tones: SHRUB5 },
};
export class EnvWorld {
  group = new THREE.Group(); ready = false; info: Record<string, number> = {};
  private tex: THREE.Texture[] = []; private mats: THREE.Material[] = []; private geos: THREE.BufferGeometry[] = [];
  private U = { uT: { value: 0 }, uAmbS: { value: new THREE.Color() }, uAmbG: { value: new THREE.Color() }, uSun: { value: new THREE.Vector3(-.6, .6, -.5).normalize() }, uSunC: { value: new THREE.Color() }, uDrop: { value: 0 }, /** 灯：x、z、（空）、亮度 */ uLamp: { value: Array.from({ length: 7 }, () => new THREE.Vector4(9999, 9999, 0, 0)) }, uRaft: { value: new THREE.Vector4(0, 0, 0, 1) }, uRaftV: { value: 0 }, /** 雾：颜色和浓度，天空、远山一起淡进雾里 */ uFogC: { value: new THREE.Vector4(1, 1, 1, 0) }, uO: { value: new THREE.Vector2() }, uCamL: { value: new THREE.Vector3() } };
  /** sh = 排在最前面、要投影子的近处实例数；farA = 投影子的模型里 42 米外的实例先放这里，最后接到后面 */
  private pools = new Map<string, { im: THREE.InstancedMesh; n: number; cap: number; sh: number; farN: number; farA: Float32Array | null }>();
  private srcs: { lod: (typeof LOD)[string]; mat: Float32Array; pos: Float32Array; cells: { x: number; y: number; z: number; r: number; a: number; b: number }[] }[] = [];
  /** 低画质 / 自动降档后（像素比 < 1）：草只画一半 */
  lite = false; private cherries = new Float32Array(0);
  private lastP = new THREE.Vector3(1e9, 0, 0); private lastQ = new THREE.Quaternion(); private tick = 0;
  private sky: THREE.Mesh | null = null; private dead = false; private chunks: THREE.Mesh[] = [];
  /** 世界加入场景时再把灰盒河面换成新水面（加载途中离开 / 失败时不动它） */
  attachWater: () => void = () => {}; waterMat: THREE.Material | null = null; leafMat: THREE.Material | null = null; woodMat: THREE.Material | null = null; rockMat: THREE.Material | null = null;
  private look: EnvLook; private GRASS: string; private CLOUD: string; private pre: string; private WL: string; private UV: string; private lods: Record<string, LodDef>;
  constructor(private cfg: EnvCfg, private base: string, private o: WorldOpts) {
    this.look = { ...LOOK, ...cfg.look }; this.GRASS = glGrass(this.look.grass); this.CLOUD = GL_CLOUD0(cfg.focus ?? []); this.pre = cfg.id + 'w_'; this.WL = f1(-cfg.level); this.UV = `(lp + vec2(${f1(-cfg.map.x0)}, ${f1(-cfg.map.z0)})) / ${f1(cfg.map.span)}`; this.lods = { ...LOD, ...cfg.lod };
    this.sak = new Sakura(cfg.map, this.UV, this.pre); this.group.name = cfg.id + '_world'; this.U.uO.value.set(o.origin.x, o.origin.z); this.U.uAmbS.value.setRGB(...this.look.ambSky); this.U.uAmbG.value.setRGB(...this.look.ambGround); this.U.uSunC.value.setRGB(...this.look.sun);
  }

  async load() {
    const b = this.base, cm = b.replace(/models\/.*$/, 'models/env_common/'), get = (u: string, k = 2): Promise<Response> => fetch(u).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r; }).catch((e) => { if (k <= 0 || this.dead) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => get(u, k - 1)); }), buf = (n: string, d = b) => get(d + n + '.wasm').then((r) => r.arrayBuffer()); // 网络抖动时自动重试两次
    const L = new THREE.TextureLoader(), lt = (u: string, k = 2): Promise<THREE.Texture> => L.loadAsync(u).catch((e) => { if (k <= 0 || this.dead) throw e; return new Promise((ok) => setTimeout(ok, 600)).then(() => lt(u, k - 1)); }), tx = (n: string, srgb: boolean, rep: boolean, an = 4, d = b) => lt(d + n + '.webp').then((t) => { t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = an; this.tex.push(t); return t; });
    // 显卡压缩格式的大贴图（tools/envart/ch2/ktx.mjs）：显存是普通贴图的四分之一；解码器没准备好或解不开时退回 webp
    const kx = async (n: string, web: string, srgb: boolean, an: number): Promise<THREE.Texture> => { const K = (window as unknown as { __qhdKtx?: { parse(b: ArrayBuffer, ok: (t: THREE.CompressedTexture) => void, bad: (e: unknown) => void): void } }).__qhdKtx; if (K) try { const d = await buf(n), t = await new Promise<THREE.CompressedTexture>((ok, bad) => K.parse(d, ok, bad)); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = an; t.onUpdate = () => { for (const m of t.mipmaps ?? []) (m as { data: Uint8Array | null }).data = null; t.onUpdate = null; }; /* 传进显卡就放掉内存里那一份（两张约 11 MB） */ t.needsUpdate = true; this.tex.push(t); return t; } catch (e) { console.warn('ktx2', n, e); } return tx(web, srgb, false, an); };
    const wet = !!this.cfg.water; const [terr, models, own, place, flowB, ex, nao, splat, tint, det0, det1, leaf, watn, cloud, rockn, rockb] = await Promise.all([buf('terrain'), buf('models', cm), this.cfg.models ? buf('models') : null, buf('place'), wet ? buf('flow') : new ArrayBuffer(4), get(b + 'extra.json').then((r) => r.json()) as Promise<{ up?: number[][] }>,
      tx('nao', false, false), tx('splat', false, false), tx('tint', false, false, 1), tx(this.cfg.leaf ? 'det0b' : 'det0', false, true, 6, this.cfg.leaf ? b : cm), tx('det1', false, true, 4, cm), this.cfg.leaf ? tx(this.cfg.leaf, true, false, 2) : tx('leaf', true, false, 2, cm), tx('watn', false, true, 4, cm), tx(this.cfg.far2 ? 'cloud2' : 'cloud', false, true, 1, this.cfg.far2 ? b : cm), tx('rockn', false, true, 4, cm), tx('rockb', false, false, 4, cm)]); const hd = b.replace(/models\/.*$/, 'models/hero_v1/'), [heroC, heroN, heroD, heroL, heroB, heroP, heroW] = await Promise.all([tx(HERO_TEX.c, true, false, 6, hd), tx(HERO_TEX.n, false, false, 4, hd), tx(HERO_TEX.d, false, true, 4, hd), tx(HERO_LEAF, false, false, 8, hd), tx(HERO_BARK, false, true, 8, hd), tx(HERO_PINE, false, false, 8, hd), tx(HERO_LOW, false, false, 8, hd)]); /* 通用精修的石头、树、灌木、蕨：几章共用的贴图 */ const [cb, cn, hl] = await Promise.all([this.cfg.cliff ? buf('cliff') : null, this.cfg.cliff ? kx('cliffk', 'cliffn', false, 8) : null, this.cfg.far2 ? tx('hills2', true, false, 2) : null]); if (hl) hl.wrapS = THREE.RepeatWrapping;
    if (this.dead) { this.tex.forEach((t) => t.dispose()); return false; }
    const flow = new THREE.DataTexture(new Uint8Array(flowB), wet ? 512 : 1, wet ? 512 : 1, THREE.RGBAFormat); flow.magFilter = flow.minFilter = THREE.LinearFilter; flow.needsUpdate = true; this.tex.push(flow);
    const T: U = { tNao: { value: nao }, tSplat: { value: splat }, tTint: { value: tint }, tD0: { value: det0 }, tD1: { value: det1 }, tFlow: { value: flow }, tWatN: { value: watn }, tCloud: { value: cloud }, tRk: { value: rockn }, tRb: { value: rockb }, tCl: { value: cn }, tHl: { value: hl }, tHC: { value: heroC }, tHN: { value: heroN }, tHD: { value: heroD } }, HT: U = { hleaf: { value: heroL }, hpine: { value: heroP }, hlow: { value: heroW }, hshr: { value: heroL }, bark: { value: heroB } };
    this.terrain(terr, T); if (cb) this.cliffs(cb, T); this.readModels(models); if (own) this.readModels(own); { const [sm, st, mt, pt, bk, pb, sd] = await Promise.all([buf('sak5'), tx('sak5', true, false, 2), tx('mat5', false, true, 4), tx('petal5', false, true, 4), tx('bark5', false, true, 4), buf('props5'), buf('side5')]); if (this.dead) { this.tex.forEach((t) => t.dispose()); return false; } this.sak.read(sm, this.geoMap, this.geos); T.tMat = { value: mt }; T.tPetal = { value: pt }; T.tBk = { value: bk }; this.tex.push(...this.sak.zones((ex as { trees?: number[][] }).trees ?? [])); this.sak.readCover(splat, det1); Object.assign(T, this.sak.Z); this.T5 = T; this.sak.build(st, (m) => this.mk(m), { U: this.U, T, cloud: this.CLOUD, amb: GL_AMB, soft: softEdge, ambient }); this.kit = new Kit(pb, { U: this.U, T, cloud: this.CLOUD, amb: GL_AMB, soft: softEdge, ambient, sky: [v3(this.look.reflect[0]), v3(this.look.reflect[1])] }); this.kit.add(sd); } this.vegetation(place, leaf, T, HT); if (this.tV && this.tI) { this.lawn = new Lawn({ U: this.U, T, cloud: this.CLOUD, amb: GL_AMB, soft: softEdge, ambient, grass: this.GRASS, uv: this.UV, bloom: this.sak.glB, level: this.cfg.level }, this.tV, this.tI, this.kit?.flats() ?? []); this.group.add(this.lawn.group); this.tV = this.tI = null; } this.critters(leaf, this.cherries); if (wet) this.water(T, ex.up ?? []); this.skyAndHills(T, leaf);
    this.ready = true; return true;
  }
  private mk<M extends THREE.Material>(m: M) { this.mats.push(m); return m; }

  // ------------------------------------------------------------ 地形
  private terrain(buf: ArrayBuffer, T: U) {
    const h = new Uint32Array(buf, 0, 3), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 12, h[0]))) as { chunks: number[][] };
    const V = new Float32Array(buf.slice(12 + h[0], 12 + h[0] + h[1])), I = new Uint16Array(buf.slice(12 + h[0] + h[1], 12 + h[0] + h[1] + h[2]));
    { const n = J.chunks.reduce((a, c) => a + c[3], 0), t = new Uint32Array(n); let o = 0; for (const [vo, , io, k] of J.chunks) for (let i = 0; i < k; i++) t[o++] = I[io + i] + vo; this.tV = V; this.tI = t; }
    const m = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff }));
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, T, this.U); softEdge(s, .84); s.fragmentShader = s.fragmentShader.replace(/return mix\( 1\.0, shadow,/g, 'shadow = max( shadow, gDap ); return mix( 1.0, shadow,').replace('#include <common>', '#include <common>\nfloat gDap = 0.;');
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vP; uniform sampler2D tNao, tSplat, tTint, tD0, tD1, tRk; uniform float uT, uDrop; uniform vec3 uSun; ${GL_AMB}
${this.GRASS}${this.CLOUD}vec3 ramp(vec3 a, vec3 b, vec3 c, float t){ return t < .5 ? mix(a, b, t * 2.) : mix(b, c, t * 2. - 1.); }
uniform vec4 uLamp[7]; vec3 gN; float gAO, gCS; uniform sampler2D tPetal, tPet; ${this.sak.glB}`)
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
  float st = smoothstep(.42, .70, 1. - mix(gG.y, gN.y, .85)), st2 = max(st, smoothstep(.22, .42, gSl)); float rk = texture2D(tD0, rp / 5.2).b, rk2 = texture2D(tD0, rp / 13.).b, mossS = 0.;
  if (st2 > 0.) { d0.r = mix(d0.r, SIDE(tD0, 3.1).r, st2); rk = mix(rk, SIDE(tD0, 6.5).b, st2); rk2 = mix(rk2, SIDE(tD0, 15.).b, st2); mossS = SIDE(tD1, 11.).g; }
  // 高度混合：石子先从土里露出来，草从路边一簇簇盖上去
  float wR = smoothstep(.34, .66, sp.g + (rk - .62) * .55) * mix(1., .30, smoothstep(.4, 1.2, vP.y)), wP = smoothstep(.43, .57, sp.r + (.45 - g) * .62 + (mac2 - .5) * .30), wS = smoothstep(.30, .70, sp.b + (pe - .42) * .45);
  vec3 cg = grassCol(tin, mac, mac2, .47 + (g - .5) * .60) * mix(.60, 1., smoothstep(3., 11., length(vViewPosition))); // 近处草叶底下的地面压暗：叶尖亮、根部暗
  vec3 cs = ramp(${this.look.soil.map(v3).join(', ')}, clamp(so * 1.1 + (mac - .5) * .3 - .08, 0., 1.));
  pe = mix(.50, pe, .62 * smoothstep(.84, .97, gG.y)); /* 岸边太陡的地方砾石会被拉长，花纹淡掉 */ vec3 cb = ramp(${this.look.gravel.map(v3).join(', ')}, clamp(pe * 1.05 + (mac2 - .5) * .22, 0., 1.));
  // 岩石：裂纹放大、减弱；陡壁是一层层横向岩层，深浅交替，层沿上长草
  // 陡壁：一块块有朝向的石面（法线贴图），朝上的面暖而亮、侧面中灰、背光面偏蓝紫；草只长在台阶上
  float rl = .60 + (rk2 - .60) * .55 + (rk - .60) * .22, ny0 = gN.y; vec3 rN = gN; float ly = vP.y * .77 + (mac2 - .5) * 1.6 + (mac - .5) * 1.1, li = floor(ly), lf = fract(ly), lh = mix(fract(sin(li * 91.7) * 437.5), fract(sin((li + 1.) * 91.7) * 437.5), smoothstep(.80, 1., lf));
  if (st > 0.) { vec4 r1 = SIDE(tRk, 9.); vec2 gd = (r1.rg * 2. - 1.) * 1.9; vec3 tu = vec3(1. - sX, 0., sX); rN = normalize(gN - (tu * gd.x + vec3(0., gd.y * 1.1, 0.)) * .78 * st); rl = mix(rl, r1.b * .82 + (rk - .6) * .18 + (lh - .5) * .16, st); }
  vec3 cr = ramp(${this.look.rock.map(v3).join(', ')}, clamp(rl * 1.12 - .06 + (mac - .5) * .18, 0., 1.)); cr = mix(cr, cr * vec3(1.08, .98, .86), lh * st * .7);
  cr *= mix(vec3(1.), mix(vec3(.70, .76, .98), vec3(1.16, 1.06, .90), smoothstep(-.10, .62, dot(rN, uSun)) * .75 + .25 * smoothstep(.0, .7, rN.y)), st); 
  ${this.cfg.earth ? `{ float ea = ${this.cfg.earth}; if (ea > 0.) { float e1 = SIDE(tD0, 2.6).g, e2 = SIDE(tD1, 1.9).r; vec3 er = mix(vec3(.175, .115, .062), vec3(.40, .250, .135), smoothstep(.25, .85, e1 * .7 + (mac - .5) * .3 + .14)); er = mix(er, vec3(.40, .36, .28), smoothstep(.62, .74, e2) * .55); er *= mix(.92, 1.10, smoothstep(.0, .55, dot(gN, uSun))); er = mix(er, cg * 1.05, smoothstep(.30, .58, mossS + (d0.r - .45) * .6 + (gN.y - .55) * .9)); cr = mix(cr, er, ea); rN = mix(rN, gN, ea); } }` : ''}
  float nyL = mix(ny0, gG.y, .18), led = smoothstep(.62, .9, nyL + (mac2 - .5) * .5) * .75 * (1. - st) + st * max(smoothstep(.52, .66, nyL + (d0.r - .45) * .34 + (mossS - .5) * .22), smoothstep(.62, .74, mossS + (d0.r - .45) * .55) * smoothstep(.34, .60, nyL) * smoothstep(.1, .9, vP.y) * .62); ${this.cfg.turf ? `led += ${this.cfg.turf} * (.62 + .38 * smoothstep(.36, .56, mossS * .6 + d0.r * .5)); ` : ''}cr = mix(cr, cg * mix(.98, .94, st), clamp(led, 0., 1.)); { float dt5 = st2 * smoothstep(75., 25., length(vViewPosition)); if (dt5 > .01) cr *= mix(1., .58 + .84 * mix(SIDE(tD0, 1.4).r, SIDE(tD0, .55).r, .45), dt5); } /* 陡坡：满坡是草，草叶的纹理看得清，不是一团糊的灰紫 */ gN = normalize(mix(rN, gN, led));
  { float gr5 = (1. - wP) * (1. - st) * step(.0, vP.y + .2); vec2 e5 = vec2(.9, 0.), q5 = lp / 13.; float u0 = texture2D(tD1, q5).g, ux = texture2D(tD1, q5 + e5.xy / 13.).g - u0, uz = texture2D(tD1, q5 + e5.yx / 13.).g - u0; gN = normalize(gN - vec3(ux, 0., uz) * 2.6 * gr5); cg *= mix(.88, 1.10, smoothstep(.30, .70, u0)); }
  { float cd7 = length(vViewPosition), f7 = smoothstep(13., 26., cd7) * (1. - wP) * (1. - st) * step(.0, vP.y + .2); if (f7 > .01) { float b7 = texture2D(tD0, rp / 11.3).r, m7 = texture2D(tD1, lp / 23. + .31).g, p7 = texture2D(tD1, lp / 4.7).r, q7 = texture2D(tD1, rp / 6.1).b; cg *= mix(1., .74 + .56 * b7, f7); cg = mix(cg, mix(vec3(.93, .92, .84), vec3(.95, .84, .42), step(.55, q7)), smoothstep(.56, .70, p7) * smoothstep(.55, .66, m7) * f7 * .42); } } /* 远看草坪：一丛丛深浅不一，零星开着小花，不是一整块绒布 */
  float lip5 = smoothstep(.02, .30, wP) * smoothstep(.62, .34, wP); vec3 c = mix(cg, cs, wP) * (1. - .22 * lip5 * smoothstep(4., 13., length(vViewPosition))); { float n5 = smoothstep(9., 2., length(vViewPosition)) * wP * (1. - st); if (n5 > .01) { float g1 = texture2D(tD1, rp / .83).r, g2 = texture2D(tD0, lp / .57).g, g3 = texture2D(tD1, lp / .31).r; float pb = smoothstep(.70, .77, g1 + (g3 - .5) * .20), cr5 = smoothstep(.36, .26, g1); c *= 1. + n5 * ((g2 - .5) * .34 + (g3 - .5) * .16 - .16 * cr5); c = mix(c, vec3(.60, .54, .46) * (.70 + .55 * g3), pb * n5 * .55); } } c = mix(c, cb, wS * (1. - wP * .35)); float bs5 = bloomSoft(lp, (vec2(texture2D(tD1, lp / 6.3).g, texture2D(tD1, rp / 7.1).g) - .5) * 7.); gDap = texture2D(tPet, uv).r * bs5 * smoothstep(.505, .575, texture2D(tD1, lp / 4.1 + vec2(sin(uT * .35), cos(uT * .29)) * .012).g * .6 + texture2D(tD1, rp / 1.9 + vec2(cos(uT * .31), sin(uT * .4)) * .02).g * .4) * .92; c = mix(c, cr, max(wR, st));
  c *= mix(vec3(.54, .57, .55), vec3(1.), smoothstep(.22, .86, gAO)); // 东西脚下、树根：压暗偏深绿，不只减环境光
${this.sak.sand(0, -1)}${this.sak.ground(this.cfg.level, 'uv')}  // 水边湿一圈；水下整体压暗偏青，加晃动的光纹
  float wy = vP.y + ${this.WL} + uDrop; float wet = smoothstep(max(.15, .24 + (mac2 - .5) * .30), .10, wy) * step(vP.y, 2.); c *= mix(vec3(1.), vec3(.44, .47, .48), wet); { float fl = (1. - smoothstep(.012, .040 + .03 * pe, wy - .012 * sin(uT * 1.3 + lp.x * 1.7 + lp.y))) * step(-.05, wy) * smoothstep(.18, .5, max(gSl, st)) * smoothstep(.16, .40, 1. - gG.y); c = mix(c, vec3(.78, .86, .86), fl * smoothstep(.40, .55, pe) * .6); }
  vec2 cuv = lp / 6. + vec2(uT * .013, uT * .021), cg1 = dFdx(cuv), cg2 = dFdy(cuv);
  if (wy < 0. && vP.y < .0) { float ca = min(textureGrad(tD1, cuv, cg1, cg2).b, textureGrad(tD1, rp / 5. - vec2(uT * .017, uT * .011), cg1, cg2).b); c = c * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.6, wy)); c += c * smoothstep(.40, .52, ca) * .85 * smoothstep(-2., -.1, wy); }
  diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', ambient('gAO', 'gCS') + `
  for (int i = 0; i < 7; i++) { vec2 d6 = vP.xz - uLamp[i].xy; reflectedLight.indirectDiffuse += (diffuseColor.rgb + .03) * vec3(1.0, .60, .24) * uLamp[i].w * 1.5 * exp(-dot(d6, d6) / 3.6); }`);
    };
    // 小块按 56 米一格并成大块，少画很多次
    const G5 = new Map<string, number[][]>(); for (const c of J.chunks) { const x = V[c[0] * 3], z = V[c[0] * 3 + 2], k = Math.floor((x - this.cfg.map.x0) / 56) + '_' + Math.floor((z - this.cfg.map.z0) / 56); (G5.get(k) ?? G5.set(k, []).get(k)!).push(c); }
    for (const L of G5.values()) {
      const nv = L.reduce((a, c) => a + c[1], 0), ni = L.reduce((a, c) => a + c[3], 0), P = new Float32Array(nv * 3), Q = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let a = 0, b = 0; for (const [vo, vn, io, n] of L) { P.set(V.subarray(vo * 3, (vo + vn) * 3), a * 3); for (let k = 0; k < n; k++) Q[b + k] = I[io + k] + a; a += vn; b += n; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(Q, 1)); g.computeBoundingSphere(); this.geos.push(g);
      const me = new THREE.Mesh(g, m); me.name = this.pre + 'terrain'; me.receiveShadow = true; me.castShadow = false; me.renderOrder = 5; /* 地形着色最贵：放到草木道具之后画，被挡住的像素不再算 */ this.group.add(me); this.chunks.push(me);
    }
    this.info.terrain = I.length / 3;
  }

  // ------------------------------------------------------------ 峭壁：整面墙是一个雕刻过的模型，法线、明暗、草的边都烘在一张图里
  private cliffs(buf: ArrayBuffer, T: U) {
    const hl = new Uint32Array(buf, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))) as [string, number, number, number][];
    const m = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); m.customProgramCacheKey = () => this.pre + 'cliff';
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, T, this.U); softEdge(s);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP; varying vec2 vCu; varying vec4 vC; attribute vec4 vcol;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position; vCu = uv; vC = vcol;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vP; varying vec2 vCu; varying vec4 vC; uniform sampler2D tNao, tTint, tD0, tD1, tRk, tCl; uniform float uT, uDrop; uniform vec3 uSun; ${GL_AMB}
${this.GRASS}${this.CLOUD}vec3 gN; float gAO, gCS;`)
        .replace('#include <map_fragment>', `
  vec2 lp = vP.xz, uv = ${this.UV}; vec4 bk = texture2D(tCl, vCu); vec2 nx = bk.rg * 2. - 1.; vec3 n0 = vec3(nx.x, sqrt(max(0., 1. - dot(nx, nx))), nx.y); gCS = cloudS(tD1, lp, uT);
  float val = clamp((bk.a - .06) / .94, 0., 1.), mac = texture2D(tD1, lp / 47.).g, mac2 = texture2D(tD1, (mat2(.8, .6, -.6, .8) * lp) / 17.).g; vec3 tin = texture2D(tTint, uv).rgb * 2.;
  // 细节：石面颗粒和小裂纹（侧向投影），只在近处加
  float ne = smoothstep(26., 7., length(vViewPosition)); vec3 w3 = pow(abs(n0) + 1e-3, vec3(4.)); w3 /= w3.x + w3.y + w3.z; vec3 q = vP / 1.45, q2 = vP / 4.6;
  float dt = texture2D(tD0, q.zy).b * w3.x + texture2D(tD0, q.xz).b * w3.y + texture2D(tD0, q.xy).b * w3.z, d2 = texture2D(tD0, q2.zy).b * w3.x + texture2D(tD0, q2.xz).b * w3.y + texture2D(tD0, q2.xy).b * w3.z;
  vec2 sH = vec2(vP.x + vP.z * .9, vP.y); float sk = texture2D(tD1, vec2(sH.x / 2.6, sH.y / 17.)).g, bl = texture2D(tD1, vec2(sH.x / 7.5, sH.y / 6.)).g, gr = texture2D(tD0, lp / 1.1).r, en = texture2D(tD1, vec2(sH.x, sH.y * 2.) / 1.9).g;
  vec3 q3 = vP / .52; float nf = smoothstep(11., 2.5, length(vViewPosition)); float d3 = nf > 0. ? texture2D(tD0, q3.zy).b * w3.x + texture2D(tD0, q3.xz).b * w3.y + texture2D(tD0, q3.xy).b * w3.z : .6; float v = clamp(val + (dt - .60) * (.20 + .26 * ne) + (d2 - .60) * .22 + (d3 - .60) * .30 * nf, 0., 1.);
  // 底色：缝里冷暗 → 石面 → 棱边暖亮；一层偏赭、一层偏青灰；大片的旧斑、往下淌的水渍
  vec3 mid = mix(mix(vec3(.262, .266, .268), vec3(.352, .300, .222), smoothstep(.30, .72, vC.r + (bl - .5) * .5)), vec3(.315, .300, .264), .35);
  vec3 c = v < .5 ? mix(vec3(.105, .110, .122), mid, smoothstep(.0, 1., v * 2.)) : mix(mid, vec3(.475, .430, .345), (v - .5) * 1.6); c *= .84 + .32 * vC.g;
  float up = n0.y; float wall = smoothstep(.75, .35, up); c = mix(c, c * vec3(.80, .82, .80), smoothstep(.56, .74, sk + (dt - .6) * .15) * wall * .45); c = mix(c, mix(c, vec3(.33, .35, .22), .40), smoothstep(.62, .80, bl + (en - .5) * .35) * .45);
  c *= mix(vec3(.80, .86, 1.02), vec3(1.10, 1.02, .90), smoothstep(-.25, .60, dot(n0, uSun))); // 朝阳面暖、背阳面冷
  // 草：台面上铺满，边上一缕缕往下挂；草底下压一道暗边
  float ms = bk.b + (gr - .45) * .70 + (en - .5) * .36 - .85 * smoothstep(.50, .66, mac2 * .55 + texture2D(tD1, lp / 5.3).g * .45 + (dt - .6) * .25), mo = smoothstep(.34, .58, ms); vec3 cg = mix(mix(vec3(.050, .080, .022), vec3(.215, .285, .085), gr), grassCol(tin, mac, mac2, .40 + (gr - .5) * .7) * vec3(.86, .74, .80), smoothstep(.84, .97, up) * .62) * mix(.66, .92, smoothstep(.30, .8, bk.b)); // 边上是橄榄色的苔，往里才是草
  c *= mix(1., .62, smoothstep(.12, .42, ms) * (1. - mo)); float dryT = smoothstep(${f1(this.cfg.level + .22)}, ${f1(this.cfg.level + .75)}, vP.y + (en - .5) * .5); mo *= dryT; c = mix(c, cg, mo);
  // 水线：湿一圈，水下融进水色，贴着石头一线细沫
  float wy = vP.y + ${this.WL} + uDrop; if (vP.y < 1.4) { c *= mix(vec3(1.), vec3(.40, .45, .48), smoothstep(.30, .12, wy + (en - .5) * .16)); c = mix(c, c * vec3(.62, .80, .50), smoothstep(.75, .2, wy + (en - .5) * .4) * .55);
    if (wy < 0.) { vec3 bed = vec3(.190, .185, .135) * (.55 + .80 * texture2D(tD1, (vP.xz + vP.y * .7) / 2.3).r) * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.3, wy)); c = mix(c, bed, smoothstep(.02, -.26, wy) * .88); c = mix(c, vec3(.030, .100, .105), smoothstep(-.45, -1.5, wy) * .9); } float fl = (1. - smoothstep(.010, .036, wy - .012 * sin(uT * 1.4 + vP.x * 2.3 + vP.z * 1.7) - .026 * (en - .5))) * smoothstep(-.03, -.01, wy); c = mix(c, vec3(.76, .85, .85), fl * smoothstep(.40, .60, en) * smoothstep(.75, .45, up) * .55); }
  ${this.cfg.water?.boil ? `c *= mix(vec3(.60, .66, .70), vec3(1.), smoothstep(2.6, 7.5, distance(lp, vec2(${f1(this.cfg.water.boil.at[0])}, ${f1(this.cfg.water.boil.at[1] - 2)}))));` : ''}
  gAO = mix(.34 + .66 * smoothstep(.02, .50, val), 1., mo * .5); gN = normalize(mix(n0, vec3(0., 1., 0.), mo * .45));
  if (ne > .01) { float hb = ((dt - .6) * .030 + (d3 - .6) * .013 * nf) * ne * (1. - mo); vec3 sx = dFdx(vP), sy = dFdy(vP), r1 = cross(sy, gN), r2 = cross(gN, sx); float de = dot(sx, r1); gN = normalize(abs(de) * gN - sign(de) * (dFdx(hb) * r1 + dFdy(hb) * r2) + 1e-7); } // 近处石面的细凹凸
  diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
        .replace('#include <lights_fragment_end>', ambient('gAO', 'gCS') + `
  { reflectedLight.indirectDiffuse += diffuseColor.rgb * gAO * (vec3(.30, .27, .20) * max(0., dot(gN, vec3(.42, .30, .855))) + vec3(.05, .10, .11) * max(0., -gN.y * .6 + .25)); }`); // 背阳的墙：从镜头这边来的一层暖反光，切面才分得出来
    };
    for (const [n, off, nv, ni] of H) {
      let p = 4 + hl + off; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf.slice(p, p += nv * 12)), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf.slice(p, p += nv * 4)), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(buf.slice(p, p += nv * 4)), 2, true)); g.setAttribute('vcol', new THREE.BufferAttribute(new Uint8Array(buf.slice(p, p += nv * 4)), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf.slice(p, p + ni * 2)), 1)); g.computeBoundingSphere(); this.geos.push(g);
      const me = new THREE.Mesh(g, m); me.name = this.pre + 'cliff_' + n; me.receiveShadow = me.castShadow = true; me.renderOrder = 1; this.group.add(me); this.info.cliff = (this.info.cliff ?? 0) + ni / 3;
    }
  }

  // ------------------------------------------------------------ 草木石头
  /** 樱花（ch5_sakura.ts）和本章共用的贴图 */ sak!: Sakura; /** 道具（ch5_kit.ts） */ kit: Kit | null = null; T5: U = {};
  private readModels(mb: ArrayBuffer) {
    const hl = new Uint32Array(mb, 0, 1)[0], H = JSON.parse(new TextDecoder().decode(new Uint8Array(mb, 4, hl))) as Record<string, [number, number, number]>, geo = this.geoMap;
    for (const [k, [off, nv, ni]] of Object.entries(H)) {
      let p = 4 + hl + off; const g = new THREE.BufferGeometry(); const at = (n: string, A: THREE.TypedArray, sz: number, norm: boolean) => { g.setAttribute(n, new THREE.BufferAttribute(A, sz, norm)); };
      at('position', new Float32Array(mb.slice(p, p += nv * 12)), 3, false); at('normal', new Int8Array(mb.slice(p, p += nv * 4)), 4, true); at('uv', new Uint16Array(mb.slice(p, p += nv * 4)), 2, true); at('vcol', new Uint8Array(mb.slice(p, p += nv * 4)), 4, true);
      g.setIndex(new THREE.BufferAttribute(new Uint16Array(mb.slice(p, p += ni * 2)), 1)); this.geos.push(g); geo.set(k, g);
    }
    roundMush(geo.get('mush'));
  }
  private vegetation(pb: ArrayBuffer, leaf: THREE.Texture, T: U, HT: U) {
    const geo = this.geoMap, wl = this.cfg.level;
    const WIND = `${this.CLOUD}varying vec4 vC; varying float vH, vG, vCS; varying vec3 vWP; attribute vec4 vcol; uniform sampler2D tD1; uniform float uT, uDrop; uniform vec2 uO; uniform vec3 uCamL;\n`;
    /** 风：整棵慢慢摇 + 叶子小幅抖；草按离镜头距离缩短，到边界正好没有，不会突然冒出来 */
    const patchV = (s: { vertexShader: string }, fade: number) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + WIND).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normal.xyz;').replace('#include <begin_vertex>', `#include <begin_vertex>
  { vC = vcol; vec3 ip = instanceMatrix[3].xyz; vH = fract(sin(dot(ip.xz, vec2(12.9898, 78.233))) * 43758.5453); vCS = cloudS(tD1, ip.xz + modelMatrix[3].xz - uO, uT); vec2 q = ip.xz;
    ${fade ? `float cd = distance(ip.xz, uCamL.xz); transformed *= vec3(1. + smoothstep(4., 20., cd) * 1.7, 1. - smoothstep(${(fade * .55).toFixed(1)}, ${fade.toFixed(1)}, cd + vH * ${(fade * .25).toFixed(1)}), 1. + smoothstep(4., 20., cd) * 1.7);` : ''}
    if (abs(ip.y - ${f1(wl + .02)}) < .006 && vcol.g < .06) transformed.y -= uDrop / length(instanceMatrix[1].xyz); // 睡莲：跟着水位降
    float gw = sin(dot(q, vec2(.105, .060)) - uT * .85 + sin(q.y * .09) * .9); float gu = smoothstep(.1, 1., gw) * 1.6 + .25; vG = smoothstep(.45, 1., gw); float a = (abs(vcol.a - .9686) < .0015 ? .16 * position.y : vcol.g) * (.05 + .10 * gu); float ph = uT * 1.7 + q.x * .6 + q.y * .45;
    transformed.x += a * (sin(ph) + .45 * sin(uT * 4.3 + position.x * 3.1 + position.y * 2.3)); transformed.z += a * .7 * (cos(ph * .83) + .45 * sin(uT * 3.7 + position.z * 3.3 + position.y * 1.7)); }`)
        .replace('#include <project_vertex>', `#include <project_vertex>\nvWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz - vec3(uO.x, 0., uO.y);
  if (abs(vcol.a - .9686) < .0015) { int ci = gl_VertexID & 3; vec2 co = vec2(ci == 1 || ci == 2 ? .5 : -.5, ci >= 2 ? .5 : -.5); float an = (vcol.b - .5) * 2.4 + .05 * sin(uT * 1.5 + position.x * 5. + position.z * 3.), cs = vcol.g * length(instanceMatrix[1].xyz) * smoothstep(.35, 1.3, -mvPosition.z); vec3 upV = mat3(viewMatrix) * vec3(0., 1., 0.); vec2 e = mat2(cos(an), sin(an), -sin(an), cos(an)) * co * cs; mvPosition.xyz += vec3(e.x, e.y * upV.y, e.y * upV.z) ; gl_Position = projectionMatrix * mvPosition; vNormal = normalize(normalize(vNormal) + vec3(co * .5, .08)); }`); // 灌木的叶团：四个角都在团子中心，朝着镜头展开，侧着看也不会拉成条
    };
    const flatN = 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;';
    // 叶子：不翻背面法线（法线来自树冠球面），加一点逆光透亮
    const mkLeaf = () => this.mk(new THREE.MeshLambertMaterial({ map: leaf, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide })); const lm = mkLeaf(), wm = mkLeaf(); lm.shadowSide = THREE.DoubleSide; wm.shadowSide = THREE.BackSide; /* 木道具只用背面投影：不再自己给自己投出网格影 */ this.leafMat = lm; this.woodMat = wm;
    const leafP = (s: THREE.WebGLProgramParametersWithUniforms) => {
      Object.assign(s.uniforms, this.U, { tD1: T.tD1 }); patchV(s, 0); softEdge(s);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\n varying float vH, vCS; varying vec3 vWP; ${GL_AMB} uniform sampler2D tD1; uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', `#include <map_fragment>
  bool isFl = vC.a > .9 && vMapUv.x < .25 && vMapUv.y > .75; // 花头：不透光、压一点，白花不再糊成光团
  if (vC.a > .955 && vC.a < .985) diffuseColor.rgb = mix(textureLod(map, vMapUv, 5.).rgb, diffuseColor.rgb, mix(1., .52, smoothstep(6., 22., length(vViewPosition)))); // 灌木远看是一丛叶子的明暗，不是一颗颗菜花
  { vec2 du = dFdx(vMapUv) * 2048., dv = dFdy(vMapUv) * 2048.; float mip = max(0., .5 * log2(max(dot(du, du), dot(dv, dv)))); diffuseColor.a *= 1. + mip * (vMapUv.x > .75 && vMapUv.y > .75 ? .75 : .28); /* 松针那一格细，远了多补一些，不露黑孔 */ float ar = abs(du.x * dv.y - du.y * dv.x); if (vC.a > .5 && abs(vC.a - .949) > .012) diffuseColor.a *= smoothstep(9., 4., max(dot(du, du), dot(dv, dv)) / max(ar, 1e-3)); /* 侧对镜头的叶片只剩一条线，采到的是糊掉的深色 → 树上一颗颗黑点；直接不画 */
    if (vC.a > .5) { if (vC.a > .9) diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(.33, .5, .17))) * vec3(1.05, 1.02, .90), diffuseColor.rgb, .72); diffuseColor.rgb *= vC.a > .9 ? mix(vec3(.70, .90, .76), vec3(1.02, 1.0, .74), vH) * (.90 + .20 * vC.b) : vec3(1.04, .94, 1.0) * (.94 + .12 * vC.b);
      float cy = inverseTransformDirection(normalize(vNormal), viewMatrix).y; diffuseColor.rgb *= vC.a > .9 ? isFl ? vec3(.70, .68, .64) : mix(vec3(.86, 1.02, .92), vec3(1.44, 1.27, .92), smoothstep(-.35, .85, cy)) : mix(vec3(.80, .62, .82), vec3(1.10, 1.08, 1.04), smoothstep(-.4, .7, cy)); } } 
  if (vC.a > .9 && !isFl) { float hu = texture2D(tD1, vWP.xz / 19.).g * .6 + texture2D(tD1, vWP.zx / 7.3 + .4).r * .4; diffuseColor.rgb *= mix(vec3(.72, .92, .98), vec3(1.22, 1.08, .74), smoothstep(.32, .66, hu)); if (vMapUv.y < .25 && vMapUv.x > .5) { diffuseColor.rgb *= vec3(.66, .78, .70); diffuseColor.a = smoothstep(.30, .62, diffuseColor.a); /* 竹叶：压深一档、收掉毛边，竿子才看得出来 */ } } /* 一丛偏蓝绿、一丛偏黄绿，灌木和竹子不再一个颜色 */
  if (vC.a > .9) { float lu = dot(diffuseColor.rgb, vec3(.3, .6, .1)); diffuseColor.rgb = mix(diffuseColor.rgb, lu * vec3(.96, 1.06, .92), .26 * smoothstep(16., 55., length(vViewPosition))); } // 一团一团的：顶上黄绿发亮、底下深绿`)
        .replace('#include <normal_fragment_begin>', flatN)
        .replace('#include <lights_fragment_end>', ambient('(vC.a > .9 ? .36 + vC.r * vC.r * .86 : vC.a > .5 ? .42 + vC.r * .62 : vC.r * vC.r * 1.15)') + `
  if (vC.a > .5) { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); reflectedLight.directDiffuse += diffuseColor.rgb * (vC.a > .9 ? vec3(.95, 1.2, .60) : vec3(1.3, .85, 1.0)) * uSunC * (.10 + .75 * bk) * (isFl ? .25 : vC.r * vC.r) * (vMapUv.y < .25 && vMapUv.x > .5 ? .45 : 1.); } else if (vC.b > .9) totalEmissiveRadiance += diffuseColor.rgb * vec3(.80, .47, .17) * vC.r * vC.r; // 灯笼的光`);
    };
    for (const x of [lm, wm]) { x.customProgramCacheKey = () => this.pre + 'leaf'; x.onBeforeCompile = leafP; }
    const gm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide }));
    gm.customProgramCacheKey = () => this.pre + 'grass';
    gm.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U, T); patchV(s, 46); softEdge(s);
      // 颜色在顶点算好（按草的位置取一次地面色），片元不再采样
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vGC; varying float vGA; uniform sampler2D tTint, tNao; ${this.GRASS}`).replace('#include <project_vertex>', `#include <project_vertex>
  { vec2 lp = instanceMatrix[3].xz, uv = ${this.UV}; vec3 tin = textureLod(tTint, uv, 0.).rgb * 2.; float mac = textureLod(tD1, lp / 47., 2.).g, mac2 = textureLod(tD1, (mat2(.8, .6, -.6, .8) * lp) / 17., 2.).g; float t = vC.a; vGA = textureLod(tNao, uv, 0.).b; vGA = mix(vGA, max(vGA, .74), smoothstep(.15, .7, t)); // 草尖伸到亮处，不跟着草根一起发黑
    vGC = grassCol(tin, mac, mac2, .43 + t * (.20 + .12 * vC.b)) * mix(mix(.60, .90, smoothstep(4., 13., distance(instanceMatrix[3].xz, uCamL.xz))), mix(.98 + vG * .26, 1.02, smoothstep(5., 20., distance(instanceMatrix[3].xz, uCamL.xz))), smoothstep(.05, 1., t)) /* 远一点的草丛和草地一个亮度，不像插上去的 */ * (.92 + .16 * vH) * mix(vec3(.46, .56, .42), vec3(1.), smoothstep(.22, .86, vGA)); }`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\n varying vec3 vGC; varying float vGA, vCS; ${GL_AMB} uniform vec3 uSun, uSunC;`)
        .replace('#include <map_fragment>', 'diffuseColor.rgb = clamp(vGC, 0., .9); // 侧对镜头的草叶只有一丝宽，颜色会被外推到几百倍，泛光后变成一个大光球')
        .replace('#include <normal_fragment_begin>', flatN)
        .replace('#include <lights_fragment_end>', ambient('vGA * mix(.86, 1.1, vC.a)') + `
  { vec3 sv = normalize((viewMatrix * vec4(uSun, 0.)).xyz); float bk = pow(clamp(dot(normalize(vViewPosition), -sv) * .5 + .5, 0., 1.), 3.); float lit5 = clamp(dot(reflectedLight.directDiffuse, vec3(.333)) / max(dot(diffuseColor.rgb, vec3(.333)), 1e-3) * 1.1, 0., 1.); reflectedLight.directDiffuse += lit5 * diffuseColor.rgb * vec3(1.0, 1.15, .55) * uSunC * (.04 + .5 * bk) * vC.a * mix(1., .30, smoothstep(5., 18., length(vViewPosition))); }`);
    };
    const rm = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); this.rockMat = rm; rm.customProgramCacheKey = () => this.pre + 'rock';
    rm.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, this.U, T); patchV(s, 0); softEdge(s);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\n varying float vH, vCS; varying vec3 vWP; ${GL_AMB} uniform sampler2D tD0, tD1, tRb; uniform float uDrop, uT; uniform vec3 uSun; varying vec2 vRu, vYw;`)
        .replace('#include <map_fragment>', `bool bkd = vC.a > .3 && vC.a < .5; vec4 bk = texture2D(tRb, vRu); vec3 nW = inverseTransformDirection(normalize(vNormal), viewMatrix);
  if (bkd) { vec3 no = bk.rgb * 2. - 1.; nW = normalize(vec3(no.x * vYw.x - no.z * vYw.y, no.y, no.x * vYw.y + no.z * vYw.x)); } // 雕刻过的石头：法线和明暗都从烘焙图集来
  vec3 w3 = pow(abs(nW), vec3(4.)); w3 /= w3.x + w3.y + w3.z; vec3 q = vWP / (2.6 + vC.a * 26.) + vH * 7.;
  float rk = texture2D(tD0, q.zy).b * w3.x + texture2D(tD0, q.xz).b * w3.y + texture2D(tD0, q.xy).b * w3.z; float mo = texture2D(tD1, vWP.xz / 3.3).g, gr = texture2D(tD0, vWP.xz / 1.1).r, en = texture2D(tD1, vec2(vWP.x + vWP.z, vWP.y * 2.) / 1.9).g;
  rk = .62 + (rk - .62) * .55; float bs = clamp((bk.a - .25) / .75, 0., 1.); if (bkd) rk = .16 + bs * .92 + (rk - .62) * .16; vec3 c = mix(vec3(.075, .08, .08), (bkd ? mix(vec3(.268, .240, .194), vec3(.246, .238, .216), vH) : mix(vec3(.45, .435, .39), vec3(.40, .44, .46), vH)), clamp(rk * 1.35 - .12, 0., 1.)); c *= .78 + .46 * vC.r; c = vC.b > .3 && vC.b < .6 ? c * vec3(1.40, 1.22, .98) : mix(c, c * vec3(.40, .47, .56), vC.b); // 礁石：深青灰湿石，和浅色河岸石、石龟都分得开
  float wy = vWP.y + ${this.WL} + uDrop; c *= mix(vec3(1.02, 1.0, 1.06), vec3(1.20, 1.07, .92), smoothstep(-.15, .65, dot(nW, uSun)));
  c = mix(c, mix(vec3(.050, .080, .022), vec3(.215, .285, .085), gr) , smoothstep(.56, .80, nW.y * .80 + mo * .55 + (gr - .5) * .34 - .10) * smoothstep(.16, .46, wy + (en - .5) * .55 + (gr - .5) * .20) * (.92 - vC.b * .62) * (vC.a > .01 && vC.a < .1 ? smoothstep(.46, .60, mo + (gr - .5) * .3) : 1.)); if (vC.a > .01 && vC.a < .1) c *= mix(vec3(.58, .64, .60), vec3(1.), smoothstep(-.46, -.26, vWP.y)); // 踏石：青苔只长几块；平时泡在水里的一截颜色更深
  if (vC.a > .01 && vC.a < .1) { float tp = smoothstep(.72, .92, nW.y) * smoothstep(-.30, -.42, vWP.y); c = mix(c, vec3(.075, .215, .225), smoothstep(-.42, -.95, vWP.y) * .92 * (1. - tp)); c = mix(c, vec3(.30, .37, .28) * (.72 + .45 * mo), tp * .85); } // 踏石：水下的石面留亮，一眼看得出一块块圆石； // 越深越融进水色，不再像一块块玻璃板
  if (vWP.y < 1.5) { c *= mix(vec3(1.), vec3(.42, .46, .48), smoothstep(.22, .13, wy + (en - .5) * .10)); if (wy < 0. && !(vC.a > .01 && vC.a < .1)) { vec3 q3 = vWP / 2.3; vec3 bed = vec3(.190, .185, .135) * (.55 + .80 * (texture2D(tD1, q3.zy).r * w3.x + texture2D(tD1, q3.xz).r * w3.y + texture2D(tD1, q3.xy).r * w3.z)) * mix(vec3(1.05, 1.1, 1.), vec3(.35, .62, .60), smoothstep(0., -1.3, wy)); c = mix(c, bed, smoothstep(.02, -.26, wy) * .88); nW = normalize(mix(nW, vec3(0., 1., 0.), smoothstep(.02, -.25, wy) * .75)); c = mix(c, vec3(.030, .100, .105), smoothstep(-.45, -1.5, wy) * .9); } // 水线：上面 15 厘米湿的，下面融进水色
    float fl = (1. - smoothstep(.008, .028, wy - .010 * sin(uT * 1.4 + vWP.x * 2.3 + vWP.z * 1.7) - .022 * (en - .5))) * smoothstep(-.03, -.01, wy) * smoothstep(.80, .45, nW.y); c = mix(c, vec3(.74, .82, .82), fl * smoothstep(.40, .62, texture2D(tD1, vec2((vWP.x - vWP.z * .8) / 2.1 + uT * .02, (vWP.z + vWP.x * .6) / 2.1)).g) * smoothstep(.36, .60, texture2D(tD1, vWP.xz * 1.7).r) * .34); } // 贴着石头一圈细白沫
  ${this.cfg.water?.boil ? `c *= mix(vec3(.52, .58, .62), vec3(1.), smoothstep(4., 9., distance(vWP.xz, vec2(${f1(this.cfg.water.boil.at[0])}, ${f1(this.cfg.water.boil.at[1] - 2)}))));` : ''}
  diffuseColor.rgb = c;`)
        .replace('#include <normal_fragment_begin>', 'vec3 normal = bkd ? normalize((viewMatrix * vec4(nW, 0.)).xyz) : normalize(vNormal); vec3 nonPerturbedNormal = normal;').replace('#include <lights_fragment_end>', ambient('(bkd ? smoothstep(.05, .62, bs) : vC.r)'));
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRu, vYw;').replace('#include <project_vertex>', '#include <project_vertex>\nvRu = uv; vYw = normalize(instanceMatrix[0].xz);');
    };
    // 天上的浮空岛别被雾吃光
    const FOG = THREE.ShaderChunk.fog_fragment.replace('gl_FragColor.rgb, fogC, fogFactor )', 'gl_FragColor.rgb, fogC, fogFactor * mix( 1., .42, smoothstep( 24., 40., vWP.y ) ) )');
    for (const mm of [lm, wm, rm]) { const f0 = mm.onBeforeCompile; mm.onBeforeCompile = (s, r) => { f0.call(mm, s, r); s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', FOG); }; }
    // 礁石单独一份材质：漂流时石头从筏边滑到镜头跟前会挡住筏尾，按整块石头到镜头的距离网点淡出，旁边的小石先消失
    const rf = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); rf.customProgramCacheKey = () => this.pre + 'reef';
    rf.onBeforeCompile = (s, r) => { rm.onBeforeCompile.call(rm, s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vFd; uniform float uRaftV;').replace('#include <project_vertex>', '#include <project_vertex>\n{ float rs = length(instanceMatrix[1].xyz), rd = distance((modelMatrix * instanceMatrix[3]).xz, cameraPosition.xz); vFd = uRaftV > 0. ? (rs > .7 ? smoothstep(3.9, 4.9, rd) : smoothstep(4.9, 5.9, rd)) : 1.; }'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFd;').replace('void main() {', 'void main() {\n  if (vFd < .995 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) >= vFd) discard;'); };
    const M = { leaf: lm, grass: gm, rock: rm, wood: wm, reef: rf, sak: this.sak.mat, bark: this.sak.bark, ...this.heroMats(T, HT, patchV) };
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
      const G = geo.get(g)!, kind = p.im.material as THREE.Material; const c = Math.min(cap.get(g)!, kind === gm ? 9000 : 1200); const im = new THREE.InstancedMesh(G, kind, c); im.name = this.pre + '' + g; im.count = 0; im.frustumCulled = false; im.castShadow = p.im.castShadow; im.receiveShadow = true; if (kind === this.sak.mat) im.customDepthMaterial = this.sak.depth; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); p.im.dispose(); p.im = im; p.cap = c; this.group.add(im);
      if (im.castShadow) { p.farA = new Float32Array(c * 16); let keep = 0; im.onBeforeShadow = () => { keep = im.count; im.count = p.sh; }; im.onAfterShadow = () => { im.count = keep; }; } // 影子只画近处的：远处实例本来就在阴影范围外
    }
    if (this.cfg.ducks) for (const [n, c] of [['duck', 1], ['duckS', 3]] as const) { const g = geo.get(n); if (!g) break; const im = new THREE.InstancedMesh(g, wm, c); im.name = this.pre + n; im.frustumCulled = false; im.receiveShadow = true; this.group.add(im); this.steps.push(im); this.duck.push(im); }
    this.info.instances = total;
  }
  /** 通用精修的石头、树、灌木、蕨（共用文件 hero_rock.ts、hero_leaf.ts，不在这里改）。颜色是这一章自己的：春天上午，嫩一点、偏暖一点 */
  private heroMats(T: U, HT: U, patchV: (s: { vertexShader: string }, fade: number) => void) {
    const foot = 'float footAO(vec3 p) { return 1.; }', M = {} as Record<'hero' | 'hleaf' | 'hpine' | 'hlow' | 'hshr', THREE.MeshLambertMaterial>;
    const hr = M.hero = this.mk(new THREE.MeshLambertMaterial({ color: 0xffffff })); hr.customProgramCacheKey = () => this.pre + 'hero';
    hr.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.U, T); patchV(s, 0); softEdge(s); heroRockFrag(s, { amb: GL_AMB, foot, ambient, level: this.cfg.level, WL: this.WL, tint: [.84, .84, .83] }); /* 在绿丛里太白，压暗一点 */ };
    for (const [k, look] of [['hleaf', HERO5.tree], ['hpine', LEAF_PINE], ['hlow', HERO5.low], ['hshr', HERO5.shrub]] as const) {
      const m = M[k] = this.mk(new THREE.MeshLambertMaterial({ map: HT[k].value as THREE.Texture, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide })); m.shadowSide = THREE.DoubleSide; m.customProgramCacheKey = () => this.pre + k;
      m.onBeforeCompile = (s) => { Object.assign(s.uniforms, this.U, { tD1: T.tD1, tBk: HT.bark }); patchV(s, 0); softEdge(s); heroLeafFrag(s, { amb: GL_AMB, foot, ambient, look }); };
    }
    return M;
  }
  private lastLite = false; private lastA = 0; private lawn: Lawn | null = null; private tV: Float32Array | null = null; private tI: Uint32Array | null = null;
  private pm2 = new THREE.Matrix4(); private wide = new THREE.PerspectiveCamera(); private fr = new THREE.Frustum(); private pm = new THREE.Matrix4();
  /** 平面倒影（ch5_mirror.ts 拍，水面取用） */ readonly mirror = { tMir: { value: null as THREE.Texture | null }, uMirM: { value: new THREE.Matrix4() }, uMir: { value: 0 } };
  private only: RegExp | null = null;
  /** 给倒影挑一遍：只要树 */
  cullMirror(cam: THREE.PerspectiveCamera) { this.only = /^(sk|big|tree|fir|pin|bam|g[KMN]|gt[KMN])/; this.lastP.set(1e9, 0, 0); const k = this.U.uCamL.value.clone(); this.cull(cam); this.U.uCamL.value.copy(k); this.only = null; this.lastP.set(1e9, 0, 0); }
  /** 镜头挪了 0.7 米或转了约 2 度才重算一次（视锥放宽了一点，中间几帧不会露馅） */
  cull(cam: THREE.PerspectiveCamera) {
    { const l = this.group.parent?.parent?.getObjectByName('life'); if (l) for (const c of l.children) if (c.visible && (c.name.startsWith('life_butterflies') || c.name === 'life_dust' || c.name === 'life_leaves')) { c.visible = false; this.lifeBf.push(c); } } // 第一章的光尘飘到镜头跟前会糊成一个大光球；那群围着领队飞的蝴蝶会贴到镜头上，这一章用自己的（立体蝴蝶可能晚到，每帧看一眼）
    if (!this.ready || this.dead) return; const lite = this.lite; if (lite !== this.lastLite || cam.aspect !== this.lastA) { this.lastLite = lite; this.lastA = cam.aspect; this.lastP.set(1e9, 0, 0); }
    this.U.uCamL.value.copy(cam.position).sub(this.o.origin); if (this.lawn && !this.only) this.lawn.update(cam, this.pm2.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), this.o.origin, lite);
    const O = this.o.origin, p = cam.position; if (this.lastP.distanceToSquared(p) < .5 && Math.abs(this.lastQ.dot(cam.quaternion)) > .9992) return; /* 转头 4.6 度以内不用重挑：下面的视野两边各多留了 6 度以上 */ this.lastP.copy(p); this.lastQ.copy(cam.quaternion);
    const f0 = cam.fov; const wide = this.wide; wide.copy(cam, false); wide.fov = Math.min(110, f0 + 12); wide.updateProjectionMatrix(); wide.updateMatrixWorld(); this.pm.multiplyMatrices(wide.projectionMatrix, wide.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm);
    const cx = p.x - O.x, cy = p.y - O.y, cz = p.z - O.z, pl = this.fr.planes; for (const q of this.pools.values()) { q.n = 0; q.sh = 0; q.farN = 0; }
    const vis = (x: number, y: number, z: number, r: number) => { const X = x + O.x, Y = y + O.y, Z = z + O.z; for (let i = 0; i < 6; i++) { const n = pl[i]; if (n.normal.x * X + n.normal.y * Y + n.normal.z * Z + n.constant < -r) return false; } return true; };
    for (const s of this.srcs) {
      if (this.only && !this.only.test(s.lod.near[0])) continue; const L = s.lod, sh = L.shadow ? 26 : 0;
      for (const c of s.cells) {
        const d0 = Math.hypot(c.x - cx, c.y - cy, c.z - cz) - c.r; if (d0 > L.max || (d0 > sh && !vis(c.x, c.y, c.z, c.r))) continue;
        for (let i = c.a; i < c.b; i++) {
          const k = i * 5, x = s.pos[k], y = s.pos[k + 1], z = s.pos[k + 2], sc = s.pos[k + 3], rd = s.pos[k + 4], d = Math.hypot(x - cx, y - cy, z - cz);
          if (d > L.max || (L.kind === 'grass' && ((d > 16 && rd > 1.15 - (d - 16) / 34) || (lite && rd > .5)))) continue; const R = L.r * sc; if (d - R > sh && !vis(x, y + R * .5, z, R)) continue;
          const set = L.far && this.only ? L.far : L.far && d > L.lod! * (L.kind === 'rock' || L.kind === 'hero' ? .5 + sc : 1) ? L.far : L.mid && d > L.midAt! * (.5 + sc) * (L.kind === 'bark' && this.sak.openAt(x, z) < .5 ? 2.5 : 1) /* 没开花的树：细枝多留一段距离，花苞才不会悬空 */ ? L.mid : L.near, q = this.pools.get(set[(rd * 997 | 0) % set.length])!;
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
        softEdge(s, .5); Object.assign(s.uniforms, T, this.U, this.RU, this.mirror, { uP: { value: pts }, uPath: { value: path.length ? path : [new THREE.Vector2()] } });
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.)).xyz;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP; uniform vec4 uRaft; uniform float uRaftV; uniform sampler2D tFlow, tWatN, tD1, tCloud; uniform float uT, uDrop; uniform vec2 uO; uniform vec3 uP[${N}], uSun, uSunC; uniform vec2 uPath[${Math.max(1, path.length)}]; ${GL_AMB} vec3 gN; float gF, gS, gRq = 0., shoreA = 1., gPt = 0.; vec3 gPc = vec3(0.); uniform sampler2D tMir; uniform mat4 uMirM; uniform float uMir; uniform sampler2D tPetal; uniform float uB[9];${PR.length ? `
uniform samplerCube ${PR.map((_, i) => 'uR' + i).join(', ')}; uniform vec3 uRp[${PR.length}]; uniform float uHasR;
vec3 refl(vec3 P, vec3 R, float lod){ vec3 a = vec3(0.); float w = 1e-4, q, m = 1e9; vec3 d;${PR.map((_, i) => ` d = P - uRp[${i}]; m = min(m, dot(d.xz, d.xz));`).join('')}${PR.map((_, i) => ` d = P - uRp[${i}]; q = exp((m - dot(d.xz, d.xz)) / 230.); if (q > .03) { a += textureLod(uR${i}, normalize(R * max(13., length(d.xz) * 1.3) + d * vec3(1., 0., 1.)), lod).rgb * q; w += q; }`).join('')} return w > .02 ? a / w : vec3(-1.); }` : ''}`)
          .replace('#include <map_fragment>', `vec2 lp = vWP.xz - uO, uv = ${this.UV};
  ${fix === '' ? 'vec4 F = texture2D(tFlow, uv); vec2 v = F.rg * 2. - 1.; float dep = F.b * F.b * 3. - uDrop, rap = F.a; { vec2 e2 = min(uv, 1. - uv); float ed2 = smoothstep(0., .07, min(e2.x, e2.y)); v = mix(vec2(.12, .04), v, ed2); dep = mix(3., dep, ed2); rap *= ed2; }' : fix === 'up' ? 'vec2 v = vec2(.1, .8); float dep = .55, rap = .25;' : 'vec2 v = vec2(.05, .03); float dep = .75, rap = 0.;'}
  float p0 = fract(uT * .28), p1 = fract(uT * .28 + .5), wk = abs(p0 * 2. - 1.); vec2 wuv = lp / 4.6, vv = v * 1.15;
  vec3 a0 = texture2D(tWatN, wuv - vv * p0).rgb, a1 = texture2D(tWatN, wuv + .37 - vv * p1).rgb, a2 = texture2D(tWatN, lp / 1.7 - v * uT * .16 + vec2(uT * .02, .3)).rgb, a3 = texture2D(tWatN, lp / 19. + uT * .006).rgb;
  vec3 wv = mix(a0, a1, wk); float rq = smoothstep(.04, .30, rap); gRq = rq; vec2 sl = (wv.rg - .5) * mix(.50, .80, rq) * (1. + rap * .5) + (a2.rg - .5) * mix(.10, .14, rq) + (a3.rg - .5) * .85; float cdist = length(vViewPosition); sl *= .42; sl *= mix(1., mix(.16, .24, rq), smoothstep(mix(4., 10., rq), mix(34., 60., rq), cdist)); // 静水：细纹收掉，只留大块缓波，倒影才看得清
  gN = normalize(vec3(-sl.x * .62, 1., -sl.y * .62)); float h = mix(mix(wv.b, a3.b, .45 * (1. - rq)), a2.b, mix(.06, .35, rq));
  vec2 vd = v / max(length(v), 1e-3); float clr = 0.; // 踏石上方的水变清：一眼看出水下有一排石头
  // 泡沫：岸边一圈 + 急流 + 石头周围
  float fo = 0.; ${fix === '' ? `float sh = (1. - smoothstep(0., .10, dep)) * mix(.30, 1., smoothstep(.40, .56, a2.b)); float shw = texture2D(tD1, lp / 9.).g; fo = sh * smoothstep(.36, .62, h + sh * .42 - .30 + shw * .34 + .07 * sin(uT * 1.1 - dep * 16.)) * .46; float lane = 9.; ${lane ? `if (lp.y > ${f1(lane.from)}) for (int i = 0; i < ${path.length - 1}; i++) { vec2 a = uPath[i], b = uPath[i + 1], ab = b - a; float k = clamp(dot(lp - a, ab) / dot(ab, ab), 0., 1.); lane = min(lane, length(lp - a - ab * k)); }` : ''}
  if (rap > .03) { vec2 g1 = dFdx(wuv) * 1.3, g2 = dFdy(wuv) * 1.3, sd = vd * .055, fv = vd * .85; float s0 = 0., s1 = 0.; for (int k = 0; k < 5; k++) { vec2 o = sd * 1.35 * (float(k) - 2.); s0 += textureGrad(tWatN, wuv * 1.9 + o - fv * 1.4 * p0, g1, g2).b; s1 += textureGrad(tWatN, wuv * 1.9 + .5 + o - fv * 1.4 * p1, g1, g2).b; } float s = mix(s0, s1, wk) * .20; // 顺着流向取平均 → 拉长的水纹；两段交替推进，不会越拉越歪
    float fs = s + (rap - .7) * .06 + (wv.b - .5) * .08; fo = max(fo, smoothstep(.51, .82, fs) * smoothstep(.05, .5, rap) * mix(.16, 1., smoothstep(.5, 1.9, lane)) * mix(.18, 1., smoothstep(.40, .62, a2.b + .10 * smoothstep(.60, .72, fs))) * .78); } // 白沫顺流拉长，边上渐隐、中间带细孔
  if (uRaftV > 0.) { vec2 q = lp - uRaft.xy; float al = dot(q, uRaft.zw), si = abs(dot(q, vec2(-uRaft.w, uRaft.z))); float hull = length(max(vec2(si, abs(al)) - vec2(1.0, 1.35), 0.)); fo = max(fo, smoothstep(.46, .0, hull + (a2.b - .5) * .8) * smoothstep(.44, .72, h * .6 + a2.b * .45) * .58); float bk = -al - 1.0; if (bk > 0. && bk < 11.) { float arm = si - (1.05 + bk * .30); fo = max(fo, exp(-arm * arm / (.035 + bk * .018)) * smoothstep(10., 1., bk) * smoothstep(.42, .66, h * .7 + a2.b * .5) * .72 * uRaftV); fo = max(fo, smoothstep(1.0 + bk * .1, .2, si) * smoothstep(3.0, .2, bk) * smoothstep(.50, .64, a2.b) * .20 * uRaftV); } }
  ${W.boil ? `if (lp.y < ${f1(W.boil.z)}) fo = max(fo, (1. - smoothstep(1.4, 4.6, distance(lp * vec2(.75, 1.), vec2(${f1(W.boil.at[0])}, ${f1(W.boil.at[1])})))) * smoothstep(.34, .58, h + .16)); if (lp.y < ${f1(W.boil.z + 6)}) { float bd = distance(lp * vec2(.85, 1.), vec2(${f1(W.boil.at[0] * .85)}, ${f1(W.boil.at[1])})) + (a3.b - .5) * 1.6; fo = max(fo, smoothstep(.62, .95, sin(bd * 2.5 - uT * 1.5)) * smoothstep(9., 4., bd) * smoothstep(2.2, 3.4, bd) * smoothstep(.40, .60, h + .06) * .85); }` : ''} // 瀑布脚下：一圈白沫 + 往外推的几圈
  ${st ? `int i0 = abs(lp.y - ${f1(st.z)}) < ${f1(st.half)} ? 0 : ${st.n}, i1 = lp.y > ${f1(st.restFrom)} ? ${N} : ${st.n};` : `int i0 = 0, i1 = ${pts.length && (this.o.foam ?? []).length ? N : 0};`} // 踏石 12 个点只在踏石附近算，礁石那些只在下游算
  for (int i = i0; i < i1; i++) { vec2 d = lp - uP[i].xy; float al = dot(d, vd); float st = step(uP[i].z, 1.); float r = length(d - v * max(al, 0.) * mix(.45, .10, st)); float q = r / (uP[i].z * mix(.80, 1., st)); float ring = smoothstep(.55, .84, q) * (1. - smoothstep(.86, mix(1.16, 1.35, st), q)); ring *= mix(1., smoothstep(.15, .75, dot(d, vd) / max(length(d), .01)) * smoothstep(.40, .58, a2.b) * .62, st); { float upst = smoothstep(.2, -.8, dot(d, vd) / max(length(d), .01)) * (1. - st); fo = max(fo, mix(smoothstep(.48, .70, ring * (.40 + .16 * upst) + h * .42 + (a2.b - .5) * .62) * .88, ring * smoothstep(.50, .70, h * .8 + ring * .24), st) * .92); } clr = max(clr, st * (1. - smoothstep(.75, 1.9, q))); } // 只在石头外圈起沫，不盖住石头本身` : fix === 'up' ? 'fo = smoothstep(.56, .72, h) * .5;' : ''}
  dep = mix(dep, .16, clr); float dk = 1. - exp(-max(dep, 0.) * 1.15); vec3 c = mix(${v3(this.look.waterShallow)}, ${v3(this.look.waterDeep)}, dk);
  ${fix === '' ? `float pd = lane; c = mix(c * 1.12, c * vec3(.62, .74, .82), (1. - smoothstep(1., 4., pd)) * ${lane ? `smoothstep(${f1(lane.from)}, ${f1(lane.from + 6)}, lp.y)` : '0.'});` : ''}
  ${W.boil ? `c = mix(c, mix(vec3(.21, .60, .55), vec3(.014, .205, .275), dk), smoothstep(${f1(W.boil.z + 9)}, ${f1(W.boil.z)}, lp.y));` : ''}
  if (uRaftV > 0.) { vec2 q = lp - uRaft.xy; float hl = length(max(vec2(abs(dot(q, vec2(-uRaft.w, uRaft.z))), abs(dot(q, uRaft.zw))) - vec2(.9, 1.25), 0.)); float hs = 1. - smoothstep(0., .60, hl); c = mix(c, vec3(.022, .075, .086), hs * .62); dk = max(dk, hs * .97); }
  float shore = 1.; ${fix === '' ? 'shore = smoothstep(.02, .20, dep);' : fix === 'pool' && W.pools ? `{ vec2 pq = abs(lp - vec2(${f1(W.pools[0].x)}, ${f1(W.pools[0].z)})) - vec2(${f1(W.pools[0].w / 2 - .8)}, ${f1(W.pools[0].d / 2 - .8)}) + 2.4; float pd2 = length(max(pq, 0.)) + min(max(pq.x, pq.y), 0.) - 2.4 + (texture2D(tD1, lp / 2.9).g - .5) * 1.7 + (texture2D(tD1, lp / 1.1).g - .5) * .35; shore = smoothstep(.16, -.30, pd2); fo = max(fo, smoothstep(.22, .02, abs(pd2 + .06)) * smoothstep(.40, .58, a2.b) * .5); }` : ''} // 筏底下的软影子
${fix === '' ? this.sak.lake() : ''}  c *= .85 + h * .3; gF = fo; diffuseColor.rgb = mix(mix(c, vec3(.66, .76, .77), fo), gPc, gPt); diffuseColor.a = max(max(mix(.05, .90, 1. - exp(-max(dep, 0.) * 1.35)), (dk - .9) * 9.6 * step(.5, uRaftV + .2)), fo * .95); diffuseColor.a = max(diffuseColor.a, gPt); gF = max(fo, gPt * .92); gS = 1.; shoreA = max(shore, gPt * smoothstep(.0, .03, dep));`)
          .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize((viewMatrix * vec4(gN, 0.)).xyz); vec3 nonPerturbedNormal = normal;')
          .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  { vec3 V = normalize(cameraPosition - vWP); float nv = clamp(dot(gN, V), 0., 1.); float fr = .035 + .75 * pow(1. - nv, 4.5); vec3 R = reflect(-V, gN); R.y = abs(R.y);
    vec3 sky = mix(${v3(this.look.reflect[0])}, ${v3(this.look.reflect[1])}, smoothstep(.02, .55, R.y)); // 天光倒影
    { float ra = atan(R.z, R.x) / 6.2831853; vec4 rc = textureLod(tCloud, vec2(ra + uT * .00012, 1. - asin(clamp(R.y, 0., 1.)) / 1.0472), 2.5); sky = mix(sky, mix(vec3(.38, .54, .68), vec3(.82, .87, .90), rc.r), rc.g * .40); float tl = .17 + .10 * textureLod(tD1, vec2(ra * 9., .3), 0.).g + .05 * textureLod(tD1, vec2(ra * 31., .7), 0.).g; sky = mix(sky, mix(vec3(.045, .10, .035), vec3(.10, .19, .075), smoothstep(.05, .22, R.y)), smoothstep(tl + .05, tl - .05, R.y) * .72); } // 倒影：云、岸边树林的轮廓
    ${PR.length ? `if (uHasR > .5) { vec3 Rr = reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .62 * smoothstep(7., 38., length(vViewPosition))))); vec3 rr = refl(vWP - vec3(uO.x, 0., uO.y), normalize(vec3(Rr.x, max(abs(Rr.y), .015), Rr.z)), 1.7 + 1.4 * gRq + 1.2 * smoothstep(20., 70., length(vViewPosition))); if (rr.x >= 0.) { sky = max(rr, vec3(.040, .085, .090)); fr = .05 + .82 * pow(1. - nv, 3.4); } } // 真的倒影：岸上的树、石头、天空` : ''}
    if (uMir > .5) { float cd6 = length(vViewPosition); vec4 mp = uMirM * vec4(vWP, 1.); vec2 mu = mp.xy / mp.w + gN.xz * vec2(.16, .26) * mix(1., .35, smoothstep(6., 40., cd6)); float lo = 1.0 + 1.1 * smoothstep(4., 30., cd6); vec3 mr = textureLod(tMir, clamp(mu, .002, .998), lo).rgb * .5 + textureLod(tMir, clamp(mu + vec2(0., .010), .002, .998), lo).rgb * .25 + textureLod(tMir, clamp(mu - vec2(0., .010), .002, .998), lo).rgb * .25; sky = mr * vec3(.92, .96, .97); fr = .10 + .80 * pow(1. - nv, 2.6); } // 花湖：真的倒影，水纹把它轻轻揉开
    float sd = max(dot(reflect(-V, normalize(mix(gN, vec3(0., 1., 0.), .55 * smoothstep(6., 30., length(vViewPosition))))), uSun), 0.); vec3 glint = uSunC * (pow(sd, 420.) * 10. * (1. - .75 * gRq) + pow(sd, 36.) * .16);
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
    this.attachWater = () => { if (!w) return; const g = new THREE.PlaneGeometry(150, 104, 1, 1); this.geos.push(g); w.geometry = g; w.material = main; w.receiveShadow = true; w.renderOrder = 1; };
    // 单独的静水池
    if (W.pools?.length) { const pm = mk('pool'); for (const q of W.pools) { const g = new THREE.PlaneGeometry(q.w, q.d); this.geos.push(g); const p = new THREE.Mesh(g, pm); p.name = this.pre + 'pool_water'; p.rotation.x = -Math.PI / 2; p.position.set(q.x, q.y, q.z); p.receiveShadow = true; p.renderOrder = 1; this.group.add(p); } }
    // 上游水带
    if (W.upstream && up.length > 1) { const rows = up.filter((r) => r[2] - r[1] < 12), pos: number[] = [], idx: number[] = []; const last = rows[rows.length - 1]; rows.push([-60.35, last[1] + .5, last[2] - .1]);
      rows.forEach(([z, a, b], i) => { pos.push(a, 7.1, z, b, 7.1, z); if (i) idx.push(i * 2 - 2, i * 2, i * 2 - 1, i * 2 - 1, i * 2, i * 2 + 1); }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(idx); this.geos.push(g); const m = new THREE.Mesh(g, mk('up')); m.name = this.pre + 'upstream'; m.renderOrder = 1; this.group.add(m);
      this.falls(last[1] + .5, last[2] - .1, T); }
  }
  /** 瀑布：六股，粗细、前后都不一样；主股砸在半山的石台上弹起来再分成两股；竖纹按水下落的速度拉长；脚下一团团翻起来的白沫 */
  private falls(x0: number, x1: number, T: U) {
    const W = x1 - x0, X = (u: number) => x0 + u * W, pos: number[] = [], at: number[] = [], a2: number[] = [], idx: number[] = []; type Pt = [number, number, number, number]; // x, y, z, 宽
    // 每股：崖口 → 落点（可以有石台）；solid = 里层厚水，lace = 外层碎水
    const ST: { a: Pt; m?: Pt; b: Pt; s: number }[] = [
      { a: [X(.38), 7.03, -59.25, 2.05], m: [X(.37), 2.95, -56.95, 2.45], b: [X(.42), -.42, -55.5, 3.10], s: 1 },
      { a: [X(.90), 7.03, -59.35, 1.0], b: [X(.96), -.42, -56.4, 1.65], s: 5 },
      { a: [X(.04), 7.03, -59.45, .46], m: [X(.02), 4.65, -58.05, .60], b: [X(-.03), -.42, -56.7, 1.0], s: 9 },
      { a: [X(.16), 2.92, -56.75, .55], b: [X(.08), -.42, -55.6, .95], s: 13 },
      { a: [X(.70), 7.0, -59.5, .20], b: [X(.71), -.42, -57.2, .42], s: 17 }];
    const nx = 10; for (let l = 0; l < 2; l++) for (const S of ST) { const legs: [Pt, Pt, number][] = S.m ? [[S.a, S.m, 0], [S.m, S.b, 1]] : [[S.a, S.b, 0]]; let tau = 0;
      const rows: number[][] = []; if (S.a[1] > 6) for (const q of [0, .5]) rows.push([S.a[0], 7.12 - .05 * q, S.a[2] - 1.2 + 1.2 * q, S.a[3] * (1.06 - .06 * q), -.30 + .30 * q, 0]);
      for (const [p, q, hop] of legs) { const h = p[1] - q[1], T1 = Math.sqrt(2 * h / 9.8) * 1.25, n = Math.max(5, Math.round(h * 2.2)); for (let j = hop ? 1 : 0; j <= n; j++) { const k = j / n; rows.push([p[0] + (q[0] - p[0]) * k, p[1] - h * k * k + (hop ? .55 * k * (1 - k) : 0), p[2] + (q[2] - p[2]) * k, p[3] + (q[3] - p[3]) * Math.pow(k, 1.4), tau + T1 * k, hop ? .35 + .65 * k : S.m ? k * .45 + (k > .9 ? .3 : 0) : k]); } tau += T1; }
      const base = pos.length / 3; rows.forEach(([cx, y, z, w, ta, wh], j) => { for (let i = 0; i <= nx; i++) { const u = i / nx, v = u * 2 - 1, c = Math.sqrt(Math.max(0, 1 - v * v * .96)), ww = w * (l ? 1.16 : 1), lump = .10 * Math.sin(v * 5 + S.s + ta * 2) * Math.min(1, ta + .3); pos.push(cx + v * ww * .5 + .05 * Math.sin(ta * 5 + S.s), y + (ta <= 0 ? -.05 * v * v : 0), z + (c * (.10 + .20 * Math.min(1, w)) + lump) * Math.min(1, Math.max(0, ta) * 2.4 + .15) + l * .10); at.push(u, ta, v * ww * .5 + S.s, l); a2.push(wh, S.s, w); } if (j) for (let i = 0; i < nx; i++) { const a = base + (j - 1) * (nx + 1) + i; idx.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } }); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('fa', new THREE.Float32BufferAttribute(at, 4)); g.setAttribute('fb', new THREE.Float32BufferAttribute(a2, 3)); g.setIndex(idx); this.geos.push(g);
    const m = this.mk(new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true }));
    m.onBeforeCompile = (s) => { Object.assign(s.uniforms, T, { uT: this.U.uT }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 fa; attribute vec3 fb; varying vec4 vF; varying vec3 vB;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvF = fa; vB = fb;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tWatN; uniform float uT; varying vec4 vF; varying vec3 vB;').replace('#include <map_fragment>', `
  float ph = vF.y - uT, wh = vB.x, v = vF.x * 2. - 1.; float s1 = texture2D(tWatN, vec2(vF.z * .34 + vB.y * .13, ph * .17)).b, s2 = texture2D(tWatN, vec2(vF.z * 1.05 + vB.y * .37, ph * .26)).b, s3 = texture2D(tWatN, vec2(vF.z * 2.6, ph * .42 + .3)).b, s = s1 * .36 + s2 * .38 + s3 * .26; // 横向细、竖向长：一根根水丝
  float ed = (1. - abs(v)) * vB.z * .5; float rag = .05 + .16 * wh; float eg = smoothstep(0., .07 + .10 * wh, ed - rag * (1.15 - s2 * 1.25));   // 边上撕开成一缕缕
  vec3 c = mix(vec3(.085, .335, .430), vec3(.27, .60, .68), smoothstep(.36, .49, s)); c = mix(c, vec3(.66, .84, .87), smoothstep(.47, .57, s + wh * .07)); c = mix(c, vec3(.93, .97, .96), smoothstep(.55, .66, s + wh * .15)); c = mix(c, vec3(.10, .42, .50), (1. - smoothstep(-.12, .18, vF.y)) * .65);
  c *= mix(.74, 1.06, smoothstep(-1., .5, -v * .9 + .25)); // 每股自己有圆的感觉：左边迎光、右边暗一点
  float a = vF.w < .5 ? eg * mix(.86, .97, smoothstep(.40, .58, s)) : eg * smoothstep(.52, .60, s + wh * .05) * .80; diffuseColor.rgb = c; diffuseColor.a = a * smoothstep(-.30, -.05, vF.y);`); };
    const f = new THREE.Mesh(g, m); f.name = this.pre + 'falls'; f.renderOrder = 2; this.group.add(f);
    // 分水的石头、半山接水的石台、脚下被冲着的石头
    const mk = (n: string, L: number[][]) => { const bg = this.geoMap.get(n); if (!bg || !this.rockMat) return; const im = new THREE.InstancedMesh(bg, this.rockMat, L.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(); L.forEach(([x, y, z, sc, yw, sy = 1], i) => im.setMatrixAt(i, m4.compose(new THREE.Vector3(x, y, z), q.setFromEuler(new THREE.Euler(.10 * Math.sin(i * 3), yw, .10 * Math.cos(i * 5))), new THREE.Vector3(sc, sc * sy, sc)))); im.name = this.pre + 'falls_rocks'; im.receiveShadow = true; this.group.add(im); this.steps.push(im); };
    mk('blockC', [[X(.40), 2.05, -57.75, 1.0, .08], [X(.62), .4, -57.6, .8, .6]]); mk('blockA', [[X(.03), 3.95, -58.75, .66, .3], [X(.19), 6.72, -59.55, .46, .7], [X(.70), 1.6, -58.3, .75, -.4]]); mk('blockB', [[X(.67), 6.62, -59.5, .52, .4], [X(-.18), 6.6, -59.5, .8, .9], [X(1.14), 6.6, -59.6, .8, -.5]]);
    mk('rock2', [[X(.74), -.66, -54.75, .72, .4], [X(-.24), -.62, -55.9, 1.15, 2.], [X(1.28), -.62, -55.7, 1.1, 4.]]); mk('rock0', [[X(.24), -.66, -54.7, .62, 1.], [X(.86), -.60, -54.9, .5, 3.]]);
    { const pg = new THREE.PlaneGeometry(9.6, 4.8); this.geos.push(pg); const rm = this.mk(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; void main(){ vU = vec2(uv.x * 2. - 1., uv.y); vec4 mv = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mv; }', fragmentShader: `varying vec2 vU; void main(){ float r = length(vU), t = (r - .74) / .20; if (t < 0. || t > 1.) discard; vec3 c = clamp(abs(fract((1. - t) * .78 + vec3(0., .6667, .3333)) * 6. - 3.) - 1., 0., 1.); float a = smoothstep(0., .25, t) * smoothstep(1., .75, t) * smoothstep(.10, .62, vU.y); gl_FragColor = vec4(mix(c, vec3(dot(c, vec3(.33))), .25) * a * .085, 1.); }` }));
      const p = new THREE.Mesh(pg, rm); p.name = this.pre + 'rainbow'; p.position.set(x0 + W * .5 + 1.2, 2.3, -53.6); p.renderOrder = 4; this.group.add(p); } // 水雾上一道淡彩虹
    // 白沫和水雾：一次绘制。kind 0 = 贴着落点翻滚的白沫团，1 = 往上飘散的薄雾，2 = 溅出去的水珠
    { const P: number[] = [], C: number[] = [], K: number[] = [], I: number[] = []; let n = 0, sd = 7; const r = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; }; const add = (x: number, y: number, z: number, k: number, s: number) => { const a = r(), b = r(); for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(i, j, 0); C.push(x, y, z); K.push(k, a, s, b); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); n += 4; };
      for (const S of ST) { const [bx, , bz, bw] = S.b, m0 = Math.max(3, Math.round(bw * 7)); for (let i = 0; i < m0; i++) add(bx + (r() - .5) * bw * 1.15, -.36, bz + .1 + r() * .35, 0, .30 + r() * .26); if (bw > .9) for (let i = 0; i < bw * 5; i++) add(bx + (r() - .5) * bw, -.3, bz + .25, 2, .028 + r() * .030); if (S.m) for (let i = 0; i < S.m[3] * 5; i++) add(S.m[0] + (r() - .5) * S.m[3], S.m[1] - .05, S.m[2] + .12, i % 3 ? 0 : 2, i % 3 ? .16 + r() * .14 : .025 + r() * .02); }
      for (let i = 0; i < 16; i++) add(X(-.35 + 1.7 * (i + r()) / 16), -.1 + r() * .5, -55.6 + r() * 1.3, 1, .8 + r() * .8);
      const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); pg.setAttribute('aC', new THREE.Float32BufferAttribute(C, 3)); pg.setAttribute('aK', new THREE.Float32BufferAttribute(K, 4)); pg.setIndex(I); this.geos.push(pg);
      const pm = this.mk(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { tWatN: T.tWatN, uT: this.U.uT, uDrop: this.U.uDrop } as Record<string, THREE.IUniform>, vertexShader: `attribute vec3 aC; attribute vec4 aK; varying vec2 vU; varying vec3 vK; uniform float uT, uDrop; void main(){ vU = position.xy; float sp = aK.x < .5 ? .75 : aK.x < 1.5 ? .13 : 1.05, f = fract(uT * sp * (.8 + .4 * aK.w) + aK.y); float an = aK.y * 37.; vec3 o = aC; float s = aK.z;
  if (aK.x < .5) { o += vec3(cos(an) * .35 * f, sin(f * 3.14159) * .34 * (s / .4), (.25 + .5 * aK.w) * f); s *= .55 + .75 * f; } else if (aK.x < 1.5) { o += vec3(sin(an + f * 2.) * .5, f * 1.9, .5 * f); s *= .7 + 1.1 * f; } else { o += vec3(cos(an) * .9 * f, 1.5 * f * (1.25 - 1.5 * f) * (.5 + aK.w), (.4 + aK.w * .8) * f); s *= 1.2 - .6 * f; }
  o.y -= uDrop * step(aC.y, .3); vK = vec3(aK.x, f, aK.y); vec4 mv = modelViewMatrix * vec4(o, 1.); mv.xy += position.xy * s; gl_Position = projectionMatrix * mv; if (aK.x > .5 && aK.x < 1.5) { vec4 pz = projectionMatrix * (mv + vec4(0., 0., 1.6, 0.)); gl_Position.z = pz.z / pz.w * gl_Position.w; } }`,
        fragmentShader: `varying vec2 vU; varying vec3 vK; uniform sampler2D tWatN; void main(){ float r = length(vU); if (r > 1.) discard; if (vK.x > 1.5) { gl_FragColor = vec4(vec3(.90, .97, .98), smoothstep(1., .6, r) * (1. - vK.y) * .9); return; } float n = texture2D(tWatN, vU * .16 + vK.z * 7.).b, n2 = texture2D(tWatN, vU * .42 + vK.z * 3. - vK.y * .1).b;
  if (vK.x > .5) { gl_FragColor = vec4(vec3(.86, .94, .96), pow(max(0., 1. - r), 1.4) * (.55 + n * .6) * smoothstep(0., .2, vK.y) * smoothstep(1., .35, vK.y) * .34); return; }
  float e = r + (n - .5) * .75 + (n2 - .5) * .45; float a = smoothstep(.86, .62, e) * smoothstep(0., .12, vK.y) * smoothstep(1., .55, vK.y); vec3 c = mix(vec3(.56, .77, .83), vec3(.96, .99, .98), smoothstep(-.55, .35, vU.y + (n2 - .5) * .9)); gl_FragColor = vec4(c, a * .95);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` })); const o = new THREE.Mesh(pg, pm); o.name = this.pre + 'spray'; o.renderOrder = 3; o.frustumCulled = false; this.group.add(o); }
  }
  private mist: THREE.Sprite[] = [];
  /** 给水里的东西加一圈碎沫（水线位置、朝向、半宽比例） */
  /** 贴着水面的一圈白沫：hx、hz 是那件东西在水线处的半宽，e 越大越方 */
  ringOf: ((x: number, y: number, z: number, ry: number, hx: number, hz: number, e?: number) => THREE.Mesh) | null = null;

  // ------------------------------------------------------------ 天空、远山
  private skyAndHills(T: U, leafT: THREE.Texture) {
    const g = new THREE.SphereGeometry(1, 32, 20, 0, Math.PI * 2, 0, Math.PI * .62); this.geos.push(g);
    const m = this.mk(new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...T, ...this.U } as Record<string, THREE.IUniform>, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * position * 100., 1.); gl_Position.z = gl_Position.w; }',
      fragmentShader: `varying vec3 vD; uniform sampler2D tCloud, tD1; uniform float uT; uniform vec3 uSun, uSunC; uniform vec4 uFogC;
void main(){ vec3 d = normalize(vD); float y = max(d.y, 0.); vec3 c = mix(${v3(this.look.sky[0])}, ${v3(this.look.sky[1])}, smoothstep(0., .17, y)); c = mix(c, ${v3(this.look.sky[2])}, smoothstep(.10, .55, y));
  float sd = max(dot(d, uSun), 0.); c += uSunC * (pow(sd, 1200.) * 5. + pow(sd, 60.) * .20 + pow(sd, 8.) * .05);
  // 高空薄云 + 一圈手绘积云（贴图：R 受光，G 厚度），慢慢往下风漂
  vec2 p = d.xz / (y + .22); float ci = 0.; for (int k = 0; k < 4; k++) { vec2 o = vec2(float(k & 1) - .5, float(k >> 1) - .5) * .0032; ci += texture2D(tD1, p * .10 + uT * .0004 + o, 2.).g * .15 + texture2D(tD1, p * vec2(.31, .16) + .4 + o, 1.).g * .10; } c = mix(c, vec3(.86, .92, .96), smoothstep(.50, .74, ci) * smoothstep(.12, .4, y) * .30);
  float az = atan(d.z, d.x) / 6.2831853, el = asin(clamp(d.y, -1., 1.)) / 1.0472; vec2 gx = dFdx(d.xz), gy = dFdy(d.xz); vec4 cl = textureGrad(tCloud, vec2(az + uT * .00012, 1. - el), gx * .16, gy * .16) * step(0., el);
  float lt = cl.r * mix(.66, 1., smoothstep(.40, 1., cl.g)); /* 边上不描白线 */ cl.g = smoothstep(.12, 1., cl.g + (texture2D(tD1, vec2(az * 34., el * 9.)).g - .5) * .55 * (1. - cl.g)); vec3 cc = mix(${v3(this.look.cloud[0])}, ${v3(this.look.cloud[1])}, smoothstep(${this.cfg.far2 ? '.34, .84' : '.36, .93'}, lt)); cc += uSunC * pow(sd, 6.) * .10; cc = mix(cc, ${v3([this.look.sky[0][0], this.look.sky[0][1] - .02, this.look.sky[0][2]])}, .50 * smoothstep(.16, .0, y)); c = mix(c, cc, cl.g * ${f1(.96 * this.look.cloudAmount)});
  { vec3 m5 = uFogC.rgb * mix(vec3(1.), vec3(.80, .97, 1.10), smoothstep(.03, .50, y)) * (1. + .10 * smoothstep(.2, .9, y)) + vec3(.16, .085, .045) * pow(sd, 3.) + vec3(.05, .012, .02) * smoothstep(.35, .0, y) * smoothstep(-.4, .8, d.x); c = mix(c, m5, uFogC.a * (1. - .35 * smoothstep(.25, 1., y))); } c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) * .008; gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
    const s = new THREE.Mesh(g, m); s.name = this.pre + 'sky'; s.frustumCulled = false; s.renderOrder = 8; this.sky = s; this.group.add(s);
    // 远山：三层，越远越淡越蓝；顶上带雪白和林线，顶点色画
    const hc = this.cfg.hills ?? { x: 0, z: 0, dense: 99 }, pos: number[] = [], hh: number[] = [], idx: number[] = [], wood: number[][] = []; const rnd = (i: number, k: number) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };
    const vn = (x: number, k: number, per: number) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return rnd(((i % per) + per) % per, k) * (1 - u) + rnd((((i + 1) % per) + per) % per, k) * u; };
    [[330, 106, 40, 5], [235, 62, 34, 9], [168, 30, 30, 13]].forEach(([R0, H, seg0, per], k) => { if (this.cfg.far2) return; const far2 = !!this.cfg.far2;
      const seg = seg0 * 5, rows = 7, base = pos.length / 3;
      const hAt = (t: number) => { const rid = 1 - Math.abs(vn(t * per, k, per) * 2 - 1), r2 = 1 - Math.abs(vn(t * per * 3, k + 29, per * 3) * 2 - 1); return k ? H * (.32 + .55 * rid * vn(t * per * 2, k + 7, per * 2) + .30 * vn(t * per * 4, k + 11, per * 4) + .12 * vn(t * per * 11, k + 17, per * 11)) : H * (.20 + .80 * Math.pow(rid, 1.7) * (.45 + .55 * vn(t * per * 2, 7, per * 2)) + .24 * r2 * r2 + .10 * vn(t * per * 9, 17, per * 9)); }; // 最远一层是尖的雪峰
      for (let i = 0; i <= seg; i++) { const t = i / seg, h = hAt(t), sl = (hAt(t + .010) - hAt(t - .010)) / H * 4; // sl：山脊往右是上坡还是下坡，用来分受光面和背光面
        for (let j = 0; j < rows; j++) { const u = j / (rows - 1), a = t * Math.PI * 2, wob = (vn(t * per * 9 + j * 1.7, k + 23, per * 9) - .5), R = far2 ? R0 - 34 * Math.pow(vn(t * per, 71, per), 2.2) - 10 * vn(t * per * 4, 73, per * 4) * (1 - u) : R0; const rr = R + u * 34 + wob * 14 * (1 - Math.abs(u - .5)), y = -6 + (h + 6) * Math.pow(u, .82) + wob * h * .10 * (u > 0 && u < 1 ? 1 : 0); pos.push(hc.x + Math.cos(a) * rr, y, hc.z + Math.sin(a) * rr); const face = hc.dense < 9 && Math.cos(a - hc.dense) > .55, cl = vn(t * per * 5, 61, per * 5); if (k === 2 && j > (face && cl > .66 ? 0 : 1) && j < rows - 1 && cl > .40 && rnd(i * 7 + j, 51) > .30) for (let q = 0; q < (face ? 6 : 3); q++) /* 一丛一丛的，丛和丛之间露出山坡；漂流正对的那一面种密一倍，有两丛一直长到水边 */ { const da = (rnd(i * 5 + q, j + 81) - .5) * .034, dr = (rnd(i * 3 + q, j + 83) - .5) * 7; wood.push([hc.x + Math.cos(a + da) * (rr + dr), Math.max(y - .5 + dr * .12, -.7), hc.z + Math.sin(a + da) * (rr + dr), rnd(i + j * 31 + q * 97, 77)]); }
          hh.push(u, k, y / H + wob * .16, sl); } }
      for (let i = 0; i < seg; i++) for (let j = 0; j < rows - 1; j++) { const a = base + i * rows + j, b = a + rows; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    });
    const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); hg.setAttribute('hh', new THREE.Float32BufferAttribute(hh, 4)); hg.setIndex(idx); hg.computeVertexNormals(); this.geos.push(hg);
    const hm = this.mk(new THREE.ShaderMaterial({ fog: false, side: THREE.DoubleSide, uniforms: { ...T, ...this.U } as Record<string, THREE.IUniform>, vertexShader: 'attribute vec4 hh; varying vec3 vP, vN; varying vec4 vHh; void main(){ vP = position; vN = normal; vHh = hh; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec3 vP, vN; varying vec4 vHh; uniform sampler2D tD1; uniform vec3 uSun; uniform float uT; uniform vec4 uFogC;
void main(){ float k = vHh.y, az = atan(vP.z, vP.x) / 6.2831853; vec3 n = normalize(vN); if (n.y < 0.) n = -n; // 三层：近的看得出树冠，中的有林斑，远的只剩淡蓝和雪
  float c2 = texture2D(tD1, vec2(az * 6., vP.y / 260. + .37)).g, gu = texture2D(tD1, vec2(az * 21. + .1 * c2, vP.y / 900.)).g; // gu：顺着山坡往下的沟
  float l = clamp(dot(n, uSun) * .95 + .46, 0., 1.); l = clamp(l + (gu - .5) * .75, 0., 1.);
  float c5 = texture2D(tD1, vP.xz / 23.).g, c6 = texture2D(tD1, vP.xz / 7.).g; vec3 near = mix(vec3(.070, .165, .095), vec3(.205, .335, .125), smoothstep(.25, .75, l + (c5 - .5) * .7)) * mix(.80, 1.14, c6); near = mix(near, vec3(.31, .385, .15), smoothstep(.56, .70, c5) * .55);
  near = mix(vec3(.135, .260, .115) * (.82 + .3 * c2), near, smoothstep(.10, .26, vHh.x));
  near = mix(vec3(.40, .40, .27), near, smoothstep(.10, .75, vP.y + (c2 - .5) * .8)); near = mix(near, vec3(.10, .185, .095), smoothstep(2.6, 1.0, vP.y) * smoothstep(.55, .95, vP.y + (c2 - .5) * .8) * .7); // 湖对岸：水边一条浅滩，后面一道矮树丛，树才有地方站
  vec3 mid = mix(vec3(.176, .307, .343), vec3(.270, .456, .478), smoothstep(.30, .68, l)); 
  // 雪峰：大面分受光 / 背光，几道岩脊从山顶散开往下、断断续续；雪线参差不齐
  float g3 = texture2D(tD1, vec2(az * 26. + vP.y / 300., vP.y / 120.)).g - .5, g4 = texture2D(tD1, vec2(az * 80. - vP.y / 160., vP.y / 60. + .3)).g - .5; float zig = g3 * 1.5 + g4 * .9;
  float sh = smoothstep(-.10, .06, -vHh.w + zig * .85), sn = smoothstep(.40, .46, vHh.z + g3 * .30 + g4 * .16);
  vec3 snow = mix(vec3(.560, .730, 1.02), vec3(.205, .315, .600), sh); snow = mix(snow, vec3(.181, .231, .328), smoothstep(.16, .24, g4 + g3 * .5) * smoothstep(.70, .52, vHh.z) * .8);
  snow = mix(snow, vec3(.330, .490, .820), (1. - sh) * smoothstep(.10, .20, texture2D(tD1, vec2(az * 40. + vP.y / 230., vP.y / 210. + .6)).g - .5 + g4 * .3) * smoothstep(1.02, .86, vHh.z) * .75); // 受光面上几道往下走的浅蓝雪脊
  vec3 far = mix(mix(vec3(.330, .480, .640), vec3(.195, .305, .480), sh), snow, sn);
  vec3 c = k < .5 ? far : k < 1.5 ? mid : near; c = mix(c, ${v3(this.look.haze)}, (1. - vHh.x) * (1. - vHh.x) * (k < .5 ? .55 : k < 1.5 ? .60 : .16)); c = mix(c, uFogC.rgb, uFogC.a); gl_FragColor = vec4(c, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` }));
    const h = new THREE.Mesh(hg, hm); h.name = this.pre + 'hills'; h.frustumCulled = false; h.renderOrder = 6; if (idx.length) this.group.add(h); this.info.hills = idx.length / 3;
    // 近层山坡上种一圈远树，山脊线是毛茸茸的树林而不是光滑的面
    if (this.cfg.far2) { // 对岸：针叶、阔叶、水边灌木三种混着长，一丛里有高有低；离水近的矮而密，远处的淡一点
      const hw = this.mk(new THREE.MeshBasicMaterial({ map: leafT, alphaTest: .4, fog: false, side: THREE.DoubleSide })); hw.customProgramCacheKey = () => this.pre + 'hillwood2'; hw.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 vcol; varying vec4 vC; varying float vHy;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvC = vcol; vHy = normal.y;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vC;\n#define vC clamp(vC, 0., 1.)\n varying float vHy;').replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= vC.a > .9 ? mix(vec3(.30, .44, .50), vec3(1.02, 1.0, .74), smoothstep(.25, .95, vC.r) * smoothstep(-.5, .8, vHy)) : vec3(.42);').replace('#include <opaque_fragment>', 'outgoingLight = mix(outgoingLight, vec3(.40, .56, .60), .20);\n#include <opaque_fragment>'); };
      const kinds: [string, number[][]][] = [['pineH', []], ['oakH', []], ['bushB', []]]; wood.forEach((w, i) => { const r = rnd(i, 95), low = w[1] < .6; kinds[low && r < .75 ? 2 : r < (vnW(w[0] * .05 + 40, w[2] * .05) ? .82 : .22) ? 0 : 1][1].push([...w, i]); });
      for (const [n, L] of kinds) { const g2 = this.geoMap.get(n); if (!g2 || !L.length) continue; const im = new THREE.InstancedMesh(g2, hw, L.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), cc = new THREE.Color(); L.forEach(([x, y, z, r, i], j) => { const a = rnd(i, 91), sc = n === 'bushB' ? 1.6 + a * 2.6 : n === 'pineH' ? .55 + a * a * 1.05 : .55 + a * .75; cc.setRGB(.72 + .34 * rnd(i, 92), .84 + .26 * rnd(i, 93), .70 + .26 * rnd(i, 94)); im.setColorAt(j, cc); im.setMatrixAt(j, m4.compose(new THREE.Vector3(x, y - (n === 'bushB' ? .3 : 0), z), q.setFromAxisAngle(up, r * 6.28), new THREE.Vector3(sc * 1.12, sc, sc * 1.12))); }); im.frustumCulled = false; im.name = this.pre + 'hillwood_' + n; this.group.add(im); this.steps.push(im); this.info['hillwood_' + n] = L.length; }
      // 远山全景：贴在一个大圆筒上，按仰角取图
      const R = 330, Y0 = 4, e0 = -9 * Math.PI / 180, eb = -34 * Math.PI / 180, e1 = 25 * Math.PI / 180, bg = new THREE.CylinderGeometry(R, R, 1, 48, 1, true); this.geos.push(bg); const bm = this.mk(new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, fog: false, uniforms: { tHl: T.tHl, uFogC: this.U.uFogC } as Record<string, THREE.IUniform>, vertexShader: `varying vec3 vB; void main(){ vB = vec3(position.x, mix(${f1(Math.tan(eb) * R)}, ${f1(Math.tan(e1) * R)}, position.y + .5), position.z); gl_Position = projectionMatrix * modelViewMatrix * vec4(vB, 1.); }`,
        fragmentShader: `varying vec3 vB; uniform sampler2D tHl; uniform vec4 uFogC; void main(){ vec2 d = vB.xz; float v = min(.992, 1. - (atan(vB.y, length(d)) - (${f1(e0)})) / ${f1(e1 - e0)}); vec2 gx = dFdx(d) / ${f1(R * 6.2831853)}, gy = dFdy(d) / ${f1(R * 6.2831853)}; float u = atan(d.y, d.x) / 6.2831853; vec4 c = textureGrad(tHl, vec2(u, v), vec2(length(gx), dFdx(v)), vec2(length(gy), dFdy(v))); if (c.a < .01) discard; { float e8 = (atan(vB.y, length(d)) - (${f1(e0)})) * 57.3, f8 = smoothstep(15., 11., e8), lu = dot(c.rgb, vec3(.3, .6, .1)); vec3 cb = textureLod(tHl, vec2(u, v), 4.2).rgb; c.rgb = mix(c.rgb, cb, .58 * f8); c.rgb = mix(c.rgb, vec3(.33, .47, .50), .22 * f8); /* 山上的林子：一棵棵的硬边收软，隔一层薄雾，不像一片片菜叶 */ c.rgb *= mix(vec3(1.), vec3(.80, .885, 1.), smoothstep(.55, .85, lu)); /* 雪山偏冷，和白云分得开 */ } float lw = smoothstep(2.6, .2, (atan(vB.y, length(d)) - (${f1(e0)})) * 57.3); c = mix(c, vec4(.105, .165, .070, 1.), lw); gl_FragColor = vec4(mix(c.rgb, uFogC.rgb, uFogC.a), c.a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}` })); const bo = new THREE.Mesh(bg, bm); bo.name = this.pre + 'hills_far'; bo.position.set(hc.x, Y0, hc.z); bo.frustumCulled = false; bo.renderOrder = -1; this.group.add(bo);
    } else { const g2 = this.geoMap.get('pineH'); if (g2) { const hw = this.mk(new THREE.MeshBasicMaterial({ map: leafT, alphaTest: .4, fog: false, side: THREE.DoubleSide })); hw.onBeforeCompile = (s) => { s.uniforms.uFogC = this.U.uFogC; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uFogC;').replace('#include <opaque_fragment>', 'outgoingLight = mix(mix(outgoingLight, vec3(.52, .66, .70), .28), uFogC.rgb, uFogC.a);\n#include <opaque_fragment>'); }; const cA = new THREE.Color(.64, .86, .84), cB = new THREE.Color(1.02, 1.10, 1.02), cc = new THREE.Color(); /* 单独一份不吃雾的材质：树要比山深，山脊才读得成树林 */ const im = new THREE.InstancedMesh(g2, hw, wood.length), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0); wood.forEach(([x, y, z, r], i) => { const r2 = rnd(i, 91), sc = (.42 + r2 * r2 * .95); cc.copy(cA).lerp(cB, rnd(i, 92) > .5 ? .85 : .12); im.setColorAt(i, cc); m4.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, r * 6.28), new THREE.Vector3(sc * 1.1, sc, sc * 1.1)); im.setMatrixAt(i, m4); }); im.frustumCulled = false; im.name = this.pre + 'hillwood'; this.group.add(im); this.steps.push(im); this.info.hillwood = wood.length; } }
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
    const pr = this.cfg.water?.probes ?? []; if (!this.ready || this.dead || !pr.length || this.RU.uHasR?.value === 1) return;
    if (!this.probeQ) { this.probeQ = []; for (let k = 0; k < pr.length; k++) { const rt = new THREE.WebGLCubeRenderTarget(192, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.probeRT.push(rt); for (let f = 0; f < 6; f++) this.probeQ.push([k, f]); } this.cubeCam = new THREE.CubeCamera(.3, 900, this.probeRT[0]); this.cubeCam.coordinateSystem = R.coordinateSystem; this.cubeCam.updateCoordinateSystem(); }
    const vis: [THREE.Object3D, boolean][] = []; for (const o of [this.o.water, this.skirt, ...this.mist, ...this.duck, ...hide]) if (o) { vis.push([o, o.visible]); o.visible = false; }
    const rt0 = R.getRenderTarget(), au = R.shadowMap.autoUpdate, nu = R.shadowMap.needsUpdate, ac = R.autoClear; R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = false; R.autoClear = true;
    do { const [k, f] = this.probeQ.shift()!, c = this.cubeCam!, ch = c.children[f] as THREE.PerspectiveCamera; c.position.set(...pr[k]).add(this.o.origin); c.updateMatrixWorld(true); const fc = this.faceCam; fc.position.setFromMatrixPosition(ch.matrixWorld); fc.quaternion.setFromRotationMatrix(ch.matrixWorld); this.lastP.set(1e9, 0, 0); this.cull(fc); // 每一面各自挑一遍看得见的草木
      const t = this.probeRT[k].texture; t.generateMipmaps = f === 5; R.setRenderTarget(this.probeRT[k], f); R.render(scene, ch); if (f === 5) this.RU['uR' + k].value = t; } while (all && this.probeQ.length);
    R.setRenderTarget(rt0); R.shadowMap.autoUpdate = au; R.shadowMap.needsUpdate = nu; R.autoClear = ac; for (const [o, v] of vis) o.visible = v; this.lastP.set(1e9, 0, 0); if (!this.probeQ.length) this.RU.uHasR.value = 1;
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
  /** 单独拿一件自制模型来用（挂在石龟身上的苔藓、出口的木栏门……） */
  prop(name: string, kind: 'leaf' | 'rock' | 'wood' = 'leaf') { const g = this.geoMap.get(name), m = kind === 'leaf' ? this.leafMat : kind === 'wood' ? this.woodMat : this.rockMat; if (!g || !m) return null; const im = new THREE.InstancedMesh(g, m, 1); im.setMatrixAt(0, new THREE.Matrix4()); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.name = this.pre + 'prop_' + name; this.steps.push(im); return im; }
  private steps: THREE.InstancedMesh[] = []; private geoMap = new Map<string, THREE.BufferGeometry>();

  setLamp(i: number, x: number, z: number, k: number) { this.U.uLamp.value[i].set(x, z, 0, k); }
  setFog(c: THREE.Color, k: number) { this.U.uFogC.value.set(c.r, c.g, c.b, k); }
  update(dt: number, sunDir: THREE.Vector3 | null, waterY: number) {
    if (!this.ready) return; const u = this.U; u.uT.value += dt; u.uDrop.value = this.cfg.level - waterY; if (sunDir) u.uSun.value.copy(sunDir).normalize();
    if (this.duck.length) { const D = this.cfg.ducks!, t = u.uT.value; for (let i = 0; i < 4; i++) { const a = -t * .10 - (i ? .22 + i * .15 : 0) * -1, w = 1 + .16 * Math.sin(a * 3), x = D.x + Math.cos(a) * D.rx * w, z = D.z + Math.sin(a) * D.rz * w, a2 = a - .02, w2 = 1 + .16 * Math.sin(a2 * 3), s = i ? .5 : 1; this.dm.compose(this.dp.set(x, waterY + .005 + .012 * Math.sin(t * 2.1 + i * 1.7), z), this.dq.setFromEuler(this.de.set(.03 * Math.sin(t * 2.3 + i), Math.atan2(D.x + Math.cos(a2) * D.rx * w2 - x, D.z + Math.sin(a2) * D.rz * w2 - z) + .10 * Math.sin(t * 1.1 + i * 2), .05 * Math.sin(t * 3.1 + i))), this.ds.set(s * 1.25, s * 1.25, s * 1.25)); const im = this.duck[i ? 1 : 0]; im.setMatrixAt(i ? i - 1 : 0, this.dm); im.instanceMatrix.needsUpdate = true; } }
    for (const s of this.mist) s.position.y = s.userData.y + Math.sin(u.uT.value * .5 + s.userData.p) * .22;
  }
  private duck: THREE.InstancedMesh[] = []; private dm = new THREE.Matrix4(); private dp = new THREE.Vector3(); private dq = new THREE.Quaternion(); private de = new THREE.Euler(); private ds = new THREE.Vector3();
  private lifeBf: THREE.Object3D[] = [];
  dispose() { this.dead = true; this.lawn?.dispose(); this.lawn = null; this.kit?.dispose(); this.kit = null; this.probeRT.forEach((r) => r.dispose()); this.probeRT = []; this.lifeBf.forEach((c) => (c.visible = true)); this.lifeBf = []; this.group.removeFromParent(); for (const p of this.pools.values()) p.im.dispose(); for (const x of this.steps) x.dispose(); this.steps = []; this.geoMap.clear(); for (const x of [...this.tex, ...this.mats, ...this.geos]) x.dispose(); this.pools.clear(); this.srcs = []; this.tex = []; this.mats = []; this.geos = []; }
}
