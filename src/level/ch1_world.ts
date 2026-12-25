// 第一章「森林峡谷」的新环境（任务 A，12-25）。引擎在 env_world.ts（三章共用），地形和布点由 tools/envart/ch1/ 生成。
// 只管外观：玩法、坐标、存档一律不动；可走区的地面高度就是从碰撞里量出来的。?ch1env=new 打开，不写就是旧版。
// 新版不再下载旧美术（106 MB）：只下载玩法道具（props.json，11 MB）、碰撞（col.wasm，和旧版同一份三角网）和这一套新环境。
import * as THREE from 'three';
import { EnvWorld, type EnvCfg, type WorldOpts } from './env_world';
import type { Level } from './chapter1';
import type { Physics } from '../physics';
import { manifestProgress } from '../scene_manifest';
import { Ch1Animals } from './ch1_animals';

const LV = -11; // 峡谷里的河面
const CFG: EnvCfg = {
  id: 'ch1', map: { x0: -112, z0: -142, span: 224 }, level: LV, models: true, water: { boil: { z: -55, at: [-21 * .75, -65.2] } }, // 白沫在瀑布脚下
  lod: {
    elder: { near: ['elder', 'elder_b'], far: ['elderF'], lod: 52, max: 400, shadow: true, r: 9, kind: 'leaf' },
    young: { near: ['young', 'young_b'], max: 150, shadow: true, r: 5.5, kind: 'leaf' }, broad: { near: ['broad'], max: 260, shadow: true, r: 6.5, kind: 'leaf' },
    // 外围林子不投影：斜阳要能照进来；影子只由近处的古树和小树投（也省绘制）
    oak: { near: ['oak', 'oak_b'], far: ['oakF'], lod: 58, max: 400, r: 6.5, kind: 'leaf' }, birch: { near: ['birch', 'birch_b'], max: 150, r: 5.5, kind: 'leaf' }, pine: { near: ['pine'], far: ['pineF'], lod: 62, max: 400, r: 6, kind: 'leaf' },
    ivy: { near: ['ivy'], max: 60, r: 1.8, kind: 'leaf' }, ivyW: { near: ['ivyW'], max: 90, r: 1.3, kind: 'leaf' }, ivyE: { near: ['ivyE'], max: 90, r: 1.4, kind: 'leaf' },
    arch: { near: ['arch'], max: 120, shadow: true, r: 6.5, kind: 'leaf' }, bramble: { near: ['bramble'], max: 90, shadow: true, r: 3, kind: 'leaf' },
    paver0: { near: ['paver0'], max: 60, r: .6, kind: 'rock' }, paver1: { near: ['paver1'], max: 60, r: .6, kind: 'rock' }, paver2: { near: ['paver2'], max: 60, r: .6, kind: 'rock' },
    tstone: { near: ['tstone'], max: 45, r: .6, kind: 'rock' },
    grassT: { near: ['grassT'], max: 40, r: .8, kind: 'grass' }, // 高草画到 40 米（共用设置是 52），远处看不出来，省面
    // 12-25 新增：金枫、树蕨、红果灌木、绣球、玉簪、羽扇豆、毛地黄、一枝黄花、芒草、橙罂粟、波斯菊、三叶草、伞菌、层菌、藤花
    maple: { near: ['maple', 'maple_b'], far: ['mapleF'], lod: 58, max: 400, r: 6.5, kind: 'leaf' }, mapleF: { near: ['mapleF'], max: 400, r: 7, kind: 'leaf' }, tfern: { near: ['tfern'], max: 80, shadow: true, r: 2.6, kind: 'leaf' },
    berry: { near: ['berry'], max: 80, shadow: true, r: 1.2, kind: 'leaf' }, hydr: { near: ['hydr'], max: 70, shadow: true, r: 1.2, kind: 'leaf' }, hosta: { near: ['hosta'], max: 42, r: .7, kind: 'leaf' },
    lupin: { near: ['lupin'], max: 48, r: .8, kind: 'leaf' }, foxg: { near: ['foxg'], max: 48, r: .9, kind: 'leaf' }, goldr: { near: ['goldr'], max: 48, r: .8, kind: 'leaf' }, pamp: { near: ['pamp'], max: 62, shadow: true, r: 1.6, kind: 'leaf' },
    flO: { near: ['flO'], max: 40, r: .5, kind: 'leaf' }, flC: { near: ['flC'], max: 40, r: .5, kind: 'leaf' }, clov: { near: ['clov'], max: 24, r: .5, kind: 'leaf' },
    caps: { near: ['caps'], max: 24, r: .4, kind: 'leaf' }, fung: { near: ['fung'], max: 34, r: .6, kind: 'leaf' }, vfl: { near: ['vfl'], max: 60, r: 1.8, kind: 'leaf' },
  },
  butterflies: [[-9, 3], [-11, 7], [-8, -1], [9, 4], [11.5, 1], [12, 8], [8, 9], [-12, 1], [3.2, 21], [-3, 19.5], [6, -5], [-6, -10], [13, -4], [-14, -6], [-4, -43], [5, -41], [-5, -79], [5, -83], [-3, -89], [4, -77], [7, -86]], fish: [],
  birds: { x: 4, y: 4, z: -30 }, hills: { x: 0, z: -30, dense: 99 },
  // 下午四点：斜阳是金的，影子里留一点天空的冷色，天边和远山蒙一层金雾
  look: {
    sun: [1, .73, .34], ambSky: [.345, .355, .385], ambGround: [.235, .180, .090],
    grass: [[.080, .118, .022], [.212, .276, .046], [.42, .455, .10]], soil: [[.148, .080, .035], [.43, .26, .118], [.70, .475, .245]], gravel: [[.15, .11, .066], [.45, .36, .24], [.82, .71, .52]], rock: [[.094, .086, .074], [.35, .31, .245], [.68, .58, .43]],
    sky: [[1.0, .70, .34], [.58, .55, .48], [.12, .27, .50]], cloud: [[.66, .49, .36], [1.0, .80, .48]], cloudAmount: 1,
    hills: [[.60, .51, .40], [.42, .42, .24], [.22, .27, .09]], haze: [.92, .69, .37],
    reflect: [[1.0, .77, .42], [.28, .42, .58]],
  },
};
export class Ch1World extends EnvWorld {
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); this.b1 = base; }
  private b1: string;
  /** 草木图集换成第一章自己的一份（tools/envart/ch1/tiles1.py）：格子排法和共用那张一样，只把用不到的几格换成了新植物；换完就把共用那张放掉，内存不涨 */
  async load() {
    const [ok, t] = await Promise.all([super.load(), new THREE.TextureLoader().loadAsync(this.b1 + 'leaf1.webp')]); if (!ok) { t.dispose(); return ok; }
    const old = (this.leafMat as THREE.MeshLambertMaterial).map!; t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2; this.leaf1 = t;
    this.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const k = m as THREE.MeshLambertMaterial & THREE.ShaderMaterial; if (k.map === old) k.map = t; for (const u of Object.values(k.uniforms ?? {})) if (u.value === old) u.value = t; } });
    { const c = (n: string, r: number, g: number, b: number) => { const o = this.group.getObjectByName('ch1w_' + n) as THREE.Mesh | undefined; if (o) (o.material as THREE.MeshBasicMaterial).color.multiply(new THREE.Color(r, g, b)); }; c('hillwood', 1.75, 1.02, .42); c('hills', 1.30, 1.02, .70); } // 远山和山脊上的树也调暖
    for (const m of [this.leafMat, this.woodMat]) (m as THREE.MeshLambertMaterial).map = t; old.dispose(); return ok;
  }
  private leaf1: THREE.Texture | null = null;
  dispose() { super.dispose(); this.leaf1?.dispose(); }
  shafts: THREE.Mesh | null = null;
}

const CREAM = new THREE.Color(1, .93, .62);
const SUN = new THREE.Vector3(-33, 19, -19); // 下午四点：方位和第二章一样（左前方），高度从 40° 压到约 26°，影子拉长、光从树干间斜着进来
/** 林间光柱：几束从树冠缝里斜射下来的淡光，一次绘制；离镜头近了自己淡掉，不糊脸 */
function lightShafts() {
  const S: [number, number, number, number, number][] = [[2, 0, 18.6, 1.5, 1], [-1.8, 0, 13.9, 1.1, 0.8], [1.9, 0, 7, 1.3, 0.9], [-8.5, 0, 4, 2, 0.8], [-11.5, 0, -1, 1.5, 0.7], [9.4, 0, -3.2, 1.9, 0.8], [12.5, 0, 6, 1.4, 0.7], [-1.2, 0, -2.5, 1.2, 0.8], [3.9, 0, -11.2, 1.5, 0.8], [1.2, 0.4, -19.8, 1.2, 0.8], [-5.3, 1.5, -25.5, 1.4, 0.8], [2.7, 1.5, -36.9, 1.3, 0.8], [-1.9, 1.5, -43.9, 1.6, 0.7], [5.6, 1.5, -43, 1.5, 0.7], [-4.6, 1.5, -78, 1.7, 0.9], [3.4, 1.5, -80.5, 1.4, 0.8], [-3.7, 1.5, -85, 2, 1], [4.8, 1.5, -90, 1.6, 0.9], [0.2, 1.6, -94.3, 2.2, 1]];
  const P: number[] = [], U: number[] = [], D: number[] = [], I: number[] = []; const ax = SUN.clone().normalize();
  S.forEach(([x, y, z, w, a], i) => { const n = i * 4; for (const [u, v] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x + ax.x * v * 15, y + ax.y * v * 15 - .2, z + ax.z * v * 15); U.push(u, v); D.push(w, a); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aD', new THREE.Float32BufferAttribute(D, 2)); g.setIndex(I);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uA: { value: ax } },
    vertexShader: 'attribute vec2 aD; varying vec2 vU; varying float vA; uniform vec3 uA; uniform float uT; void main(){ vU = uv; vec3 w = (modelMatrix * vec4(position, 1.)).xyz; vec3 b = (modelMatrix * vec4(position - uA * uv.y * 15., 1.)).xyz; vec3 s = normalize(cross(uA, cameraPosition - w)); w += s * uv.x * aD.x * (1. + .35 * uv.y); vA = aD.y * (.8 + .2 * sin(uT * .35 + position.x)) * smoothstep(3.5, 9., distance(cameraPosition.xz, b.xz)); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }',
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
  for (let l = 0; l < 2; l++) { const b = pos.length / 3; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, t = j / ny, [z, y, a] = prof(t), w = 2.9 * (1 + t * .55 + l * .1);
      pos.push(X0 + (u - .5) * w, y - .10 * Math.abs(u - .5), z + (.28 * Math.sin(u * 9 + l * 2) + l * .3) * a); uv.push(u + l * 2, t); }
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = b + j * (nx + 1) + i; idx.push(a, a + nx + 1, a + 1, a + 1, a + nx + 1, a + nx + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const T = { value: 0 }, m = new THREE.MeshBasicMaterial({ transparent: true, side: THREE.DoubleSide, depthWrite: false, forceSinglePass: true }); m.defines = { USE_UV: '' };
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, { tWatN: { value: tex }, uT: T }); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tWatN; uniform float uT;').replace('#include <map_fragment>', `
  float ly = step(1.5, vUv.x); float ux = vUv.x - ly * 2.; vec2 q = vec2(ux + ly * .41, vUv.y + ly * .23); float s1 = texture2D(tWatN, vec2(q.x * 1.3, q.y * .55 - uT * .34)).b, s2 = texture2D(tWatN, vec2(q.x * 3.1 + .3, q.y * .9 - uT * .55)).b, s = s1 * .6 + s2 * .4;
  float t = vUv.y, ed = smoothstep(0., .10 + .10 * s, ux) * smoothstep(0., .10 + .10 * s, 1. - ux); diffuseColor.rgb = mix(vec3(.26, .38, .36), vec3(.86, .78, .62), smoothstep(.36, .66, s + t * .14)); diffuseColor.a = smoothstep(.30, .52, s + .20 - .10 * t - (1. - ed) * .34) * .95;`); };
  const f = new THREE.Mesh(g, m); f.renderOrder = 2; g0.add(f);
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const c = cv.getContext('2d')!, gr = c.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,.8)'); gr.addColorStop(.5, 'rgba(255,255,255,.26)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = gr; c.fillRect(0, 0, 64, 64);
  const mt = new THREE.CanvasTexture(cv); mt.colorSpace = THREE.SRGBColorSpace; const sm = new THREE.SpriteMaterial({ map: mt, color: 0xfff0d2, transparent: true, opacity: .20, depthWrite: false }); // 水雾：离崖壁远一点、淡一点，不会被崖面切出一道道硬边
  for (const [x, y, z, h] of [[-1.2, -4.0, -67.5, 1.5], [.9, -3.9, -67.4, 1.7], [-2.0, -10.3, -64.2, 2.0], [-.7, -10.0, -63.8, 2.5], [.8, -10.1, -63.9, 2.4], [2.1, -10.4, -64.3, 1.9], [.1, -9.4, -63.6, 2.9]]) { const sp = new THREE.Sprite(sm); sp.scale.set(h * 1.7, h, 1); sp.position.set(X0 + x, y, z); sp.renderOrder = 3; g0.add(sp); }
  return { group: g0, T };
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
    if (h.isHemisphereLight) { h.color.setHex(0xf0dfc4); h.groundColor.setHex(0x9c7a42); h.intensity = 1.0; } });
  if (f) { f.color.setRGB(.86, .64, .32); f.near = 14; f.far = 215; }
  r.toneMappingExposure = 1.07;
}

/** 要在 main.ts 读默认清单之前调用（buildChapter1 里）：把旧美术清单换成只含玩法道具的那一份 */
export const CH1_BASE = 'models/ch1_env/';
export async function mountCh1World(scene: THREE.Scene, gray: THREE.Object3D, level: Level, ph: Physics) {
  const W = window as any, wait = (ok: () => unknown) => new Promise<void>((done) => { const t = () => (ok() ? done() : setTimeout(t, 150)); t(); });
  const w = new Ch1World(CH1_BASE, { origin: new THREE.Vector3(), water: level.water });
  // 加载进度条：主程序按「至少 150 项」算，新版只有十几项道具，这里补上环境这一份
  const bar = (n: number) => { manifestProgress.done += n; }; manifestProgress.total += 134;
  try {
    const col = loadCollision(CH1_BASE + 'col.wasm').then((c) => { bar(30); return c; }), wat = new THREE.TextureLoader().loadAsync('models/env_common/watn.webp').then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; return t; });
    const zoo = new Ch1Animals(), zooOk = zoo.load(CH1_BASE + 'animals.wasm').then(() => true, (e) => { console.warn('小动物没加载出来，不影响玩', e); return false; });
    if (!(await w.load())) return; bar(60);
    const C = await col; ph.trimesh(C.V, C.I); for (const [x, y, z, r, h] of C.cyl) ph.cylinder({ x, y, z }, r, h * 2); level.roam?.open(ph); bar(20);
    const fall = waterfall(await wat); dapple(w); w.shafts = lightShafts(); w.group.add(w.shafts, fall.group); w.group.name = 'ch1_world'; const live = await zooOk; if (live) w.group.add(zoo.group);
    await wait(() => W.__qhd && W.__qhd.manifest); const Q = W.__qhd;
    try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
    bar(24);
    const mount = async () => { await wait(() => Q.game.chapter === 'ch1'); // 已经进了第二章：等回来再换
      applyLook(scene, Q); gray.add(w.group); w.attachWater(); level.water.visible = true;
      // 藤门是玩法道具，模型不换；材质原来按旧灯光配得偏灰，乘亮一点、偏绿一点
      { const done = new Set<THREE.Material>(); level.vine.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(1.5, 1.9, 1.0)); } } }); }
      { const done = new Set<THREE.Material>(); level.boulder.mesh.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && m.visible && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(1.75, 1.7, 1.6)); } } }); } // 巨石原来几乎是黑的，和两边的石头接不上
      level.vine.footprints.forEach((p) => { p.position.y = .07; });
      // 站位光圈：新地面上有草、又是暖黄的土，原来的淡黄圈看不清。抬高一点、加亮，外面套一圈深色细边（颜色、亮暗变化还是游戏自己管）
      gray.traverse((o) => { const r = o as THREE.Mesh, g = r.geometry as THREE.RingGeometry; if (g?.type !== 'RingGeometry' || r.userData.ch1ring) return; const q = g.parameters, edge = new THREE.Mesh(new THREE.RingGeometry(q.innerRadius - .055, q.outerRadius + .055, 40), new THREE.MeshBasicMaterial({ color: 0x2b1503, transparent: true, opacity: .34, depthWrite: false })); edge.userData.ch1ring = r.userData.ch1ring = true; edge.position.z = -.012; r.renderOrder = 7; edge.renderOrder = 6; r.position.y += r.name === 'glow' ? .02 : .065;
        const m = r.material as THREE.MeshBasicMaterial; r.onBeforeRender = () => { m.opacity = Math.min(1, m.opacity * 1.75); m.color.lerp(CREAM, .18); }; r.add(edge); });
      // 整章偏暖的调色（最后一道后期）：亮部偏金、暗部偏暖棕。第二章不管这几个数，所以按章节来回换
      const gu = (Q.composer?.passes ?? []).map((p: any) => p.uniforms).find((u: any) => u?.warmDark && u?.gold), g0 = gu && { gold: gu.gold.value.clone(), dark: gu.warmDark.value.clone(), sat: gu.sat.value }; let graded = false;
      const grade = (on: boolean) => { if (!gu || on === graded) return; graded = on; if (on) { gu.gold.value.set(1.13, 1.03, .78); gu.warmDark.value.set(.040, .020, -.012); gu.sat.value = 1.02; } else { gu.gold.value.copy(g0.gold); gu.warmDark.value.copy(g0.dark); gu.sat.value = g0.sat; } };
      let seen = -1; const old = scene.onBeforeRender;
      scene.onBeforeRender = function (this: unknown, ...a: any[]) { (old as any).apply(scene, a);
        const on = Q.game.chapter === 'ch1'; w.group.visible = on; level.water.visible = on; grade(on); if (!on) return;
        if (scene.children.length !== seen) { sweep(scene, gray, level, w.group); level.water.visible = true; seen = scene.children.length; } // 有几样是晚一两秒才加进来的
        w.lite = !!W.__qhdLite; if ((a[2] as THREE.PerspectiveCamera).isPerspectiveCamera) w.cull(a[2]);
      } as typeof scene.onBeforeRender;
      level.env = { tick: (dt) => { w.update(dt, SUN, LV); fall.T.value += dt; (w.shafts!.material as THREE.ShaderMaterial).uniforms.uT.value += dt; if (live) zoo.update(dt, Q.camera.position, Q.game.squad.map((id: string) => Q.game.actors[id]?.pos).filter(Boolean)); } };
      Q.ch1env = w.info; Q.ch1zoo = zoo; };
    if (Q.game.chapter === 'ch1') await mount(); else void mount();
  } catch (e) { // 加载不下来：记一笔，重开成旧版
    console.error('第一章新环境加载失败，换回旧版', e); w.dispose(); try { sessionStorage.setItem('qhd_ch1env', 'old'); location.reload(); } catch { /* */ }
  }
}
