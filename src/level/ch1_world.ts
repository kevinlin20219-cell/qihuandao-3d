// 第一章「森林峡谷」的新环境（任务 A，12-25）。引擎在 env_world.ts（三章共用），地形和布点由 tools/envart/ch1/ 生成。
// 只管外观：碰撞、玩法、坐标、存档一律不动（可走区的地面高度就是从碰撞里量出来的）。?ch1env=new 打开，不写就是旧版。
// 现在只细做了「入口 → 林间空地」（z > -16）；藤门后面只有大形，等用户看过再铺开。
import * as THREE from 'three';
import { EnvWorld, type EnvCfg, type WorldOpts } from './env_world';
import type { Level } from './chapter1';

const LV = -20; // 这一段没有水：水位放得很低，地面不会出现「水边变湿」
const CFG: EnvCfg = {
  id: 'ch1', map: { x0: -112, z0: -142, span: 224 }, level: LV, models: true,
  lod: {
    elder: { near: ['elder', 'elder_b'], far: ['elderF'], lod: 52, max: 400, shadow: true, r: 9, kind: 'leaf' },
    young: { near: ['young', 'young_b'], max: 150, shadow: true, r: 5.5, kind: 'leaf' }, broad: { near: ['broad'], max: 260, shadow: true, r: 6.5, kind: 'leaf' },
    // 外围林子不投影：斜阳要能照进来；影子只由近处的古树和小树投（也省绘制）
    oak: { near: ['oak', 'oak_b'], far: ['oakF'], lod: 58, max: 400, r: 6.5, kind: 'leaf' }, birch: { near: ['birch', 'birch_b'], max: 150, r: 5.5, kind: 'leaf' }, pine: { near: ['pine'], far: ['pineF'], lod: 62, max: 400, r: 6, kind: 'leaf' },
    ivy: { near: ['ivy'], max: 60, r: 1.8, kind: 'leaf' }, ivyW: { near: ['ivyW'], max: 90, r: 1.3, kind: 'leaf' }, ivyE: { near: ['ivyE'], max: 90, r: 1.4, kind: 'leaf' },
    arch: { near: ['arch'], max: 120, shadow: true, r: 6.5, kind: 'leaf' }, bramble: { near: ['bramble'], max: 90, shadow: true, r: 3, kind: 'leaf' },
    paver0: { near: ['paver0'], max: 60, r: .6, kind: 'rock' }, paver1: { near: ['paver1'], max: 60, r: .6, kind: 'rock' }, paver2: { near: ['paver2'], max: 60, r: .6, kind: 'rock' },
    tstone: { near: ['tstone'], max: 45, r: .6, kind: 'rock' },
  },
  butterflies: [[-9, 3], [-11, 7], [-8, -1], [9, 4], [11.5, 1], [12, 8], [8, 9], [-12, 1], [3.2, 21], [-3, 19.5], [6, -5], [-6, -10], [13, -4], [-14, -6]],
  birds: { x: 4, y: 4, z: -30 }, hills: { x: 0, z: -30, dense: 99 },
  // 下午四点：斜阳是金的，影子里留一点天空的冷色，天边和远山蒙一层金雾
  look: {
    sun: [1, .80, .47], ambSky: [.270, .345, .490], ambGround: [.195, .165, .095],
    sky: [[.86, .70, .46], [.40, .53, .62], [.085, .25, .53]], cloud: [[.60, .50, .43], [1.0, .84, .60]], cloudAmount: 1,
    hills: [[.50, .50, .50], [.36, .42, .30], [.19, .27, .11]], haze: [.80, .69, .47],
    reflect: [[.92, .80, .56], [.24, .42, .64]],
  },
};
export class Ch1World extends EnvWorld {
  constructor(base: string, o: WorldOpts) { super(CFG, base, o); }
  shafts: THREE.Mesh | null = null;
}

const SUN = new THREE.Vector3(-33, 19, -19); // 下午四点：方位和第二章一样（左前方），高度从 40° 压到约 26°，影子拉长、光从树干间斜着进来
/** 林间光柱：几束从树冠缝里斜射下来的淡光，一次绘制；离镜头近了自己淡掉，不糊脸 */
function lightShafts() {
  const S: [number, number, number, number][] = [[1.4, 21, 1.5, 1], [-1.8, 13.2, 1.1, .8], [1.6, 8.2, 1.3, .9], [-8.5, 4, 2.0, .8], [-11.5, -1, 1.5, .7], [9.5, 0, 1.9, .8], [12.5, 6, 1.4, .7], [-1.2, -2.5, 1.2, .8], [3.5, -10.5, 1.5, .8]];
  const P: number[] = [], U: number[] = [], D: number[] = [], I: number[] = []; const ax = SUN.clone().normalize();
  S.forEach(([x, z, w, a], i) => { const n = i * 4; for (const [u, v] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x + ax.x * v * 15, ax.y * v * 15 - .2, z + ax.z * v * 15); U.push(u, v); D.push(w, a); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aD', new THREE.Float32BufferAttribute(D, 2)); g.setIndex(I);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uA: { value: ax } },
    vertexShader: 'attribute vec2 aD; varying vec2 vU; varying float vA; uniform vec3 uA; uniform float uT; void main(){ vU = uv; vec3 w = (modelMatrix * vec4(position, 1.)).xyz; vec3 b = (modelMatrix * vec4(position - uA * uv.y * 15., 1.)).xyz; vec3 s = normalize(cross(uA, cameraPosition - w)); w += s * uv.x * aD.x * (1. + .35 * uv.y); vA = aD.y * (.8 + .2 * sin(uT * .35 + position.x)) * smoothstep(3.5, 9., distance(cameraPosition.xz, b.xz)); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }',
    fragmentShader: 'varying vec2 vU; varying float vA; void main(){ float e = 1. - vU.x * vU.x; float a = e * e * smoothstep(0., .22, vU.y) * smoothstep(1., .45, vU.y); gl_FragColor = vec4(vec3(1., .74, .36) * a * vA * .22, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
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
    float n = sin(q.x * 1.55) * sin(q.y * 1.95 + .8) + .55 * sin(q.x * .62 + q.y * .81) + .30 * sin(q.x * 3.3 - q.y * 2.7); if (n > .02) discard; }`); };
  for (const o of w.group.children) if (/w_(elder|elder_b|young|young_b|broad|arch)$/.test(o.name)) (o as THREE.Mesh).customDepthMaterial = m;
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
  keep.delete(level.water);
  for (const c of gray.children) { if (c === mine || keep.has(c)) continue; const g = (c as THREE.Mesh).geometry?.type; if ((c as THREE.InstancedMesh).isInstancedMesh || c.name === 'far_hills' || !(c as THREE.Mesh).isMesh || /^(Box|Dodecahedron|Cone|Plane|Cylinder|Icosahedron)Geometry$/.test(g)) c.visible = false; }
}

/** 光、雾、天空：做法同第二章 applyWorldLook，数值换成下午四点的金色斜阳，雾稍近一点（林子里有薄雾）。进第二章时第二章会自己存、自己还原 */
function applyLook(scene: THREE.Scene, Q: any) {
  const r = Q.renderer as THREE.WebGLRenderer, f = scene.fog as THREE.Fog | null;
  for (const n of ['backdrop', 'sun_rays', 'arch_glow', 'life_leaves']) { const o = scene.getObjectByName(n); if (o) o.visible = false; }
  const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) G.value = Math.min(G.value, .42);
  for (const p of Q.composer?.passes ?? []) if ('threshold' in p && 'strength' in p) { p.threshold = .95; p.strength = .34; }
  Q.sunOff = SUN.toArray();
  scene.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as THREE.HemisphereLight;
    if (l.isDirectionalLight && l.castShadow) { l.shadow.normalBias = .05; l.shadow.radius = 2.2; l.color.setHex(0xffc472); l.intensity = 7.4; }
    if (h.isHemisphereLight) { h.color.setHex(0xc6d8f0); h.groundColor.setHex(0x8f7a4c); h.intensity = 1.0; } });
  if (f) { f.color.setRGB(.70, .60, .39); f.near = 16; f.far = 230; }
  r.toneMappingExposure = 1.12;
}

export async function mountCh1World(scene: THREE.Scene, gray: THREE.Object3D, level: Level) {
  const wait = (ok: () => unknown) => new Promise<void>((done) => { const t = () => (ok() ? done() : setTimeout(t, 150)); t(); });
  const w = new Ch1World('models/ch1_env/', { origin: new THREE.Vector3() }), W = window as any;
  try {
    if (!(await w.load())) return;
    dapple(w); w.shafts = lightShafts(); w.group.add(w.shafts); w.group.name = 'ch1_world';
    const env = new URLSearchParams(location.search).get('env_manifest');
    await wait(() => W.__qhd && (W.__qhd.manifest || env === '')); const Q = W.__qhd;
    try { const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ }
    await wait(() => Q.game.chapter === 'ch1'); // 已经进了第二章：等回来再换
    applyLook(scene, Q); gray.add(w.group); // 藤门是玩法道具，模型不换；材质原来按旧灯光配得偏灰，乘亮一点、偏绿一点
    { const done = new Set<THREE.Material>(); level.vine.group.traverse((o) => { for (const m of ([] as THREE.Material[]).concat((o as THREE.Mesh).material ?? [])) { const c = (m as THREE.MeshStandardMaterial).color; if (c && !done.has(m)) { done.add(m); c.multiply(new THREE.Color(1.5, 1.9, 1.0)); } } }); }
    level.vine.footprints.forEach((p) => { p.position.y = .07; });
    let seen = -1; const old = scene.onBeforeRender;
    scene.onBeforeRender = function (this: unknown, ...a: any[]) { (old as any).apply(scene, a);
      const on = Q.game.chapter === 'ch1'; w.group.visible = on; if (!on) return;
      if (scene.children.length !== seen) { sweep(scene, gray, level, w.group); seen = scene.children.length; } // 旧美术里有几样是晚一两秒才加进来的
      w.lite = !!W.__qhdLite; if ((a[2] as THREE.PerspectiveCamera).isPerspectiveCamera) w.cull(a[2]);
    } as typeof scene.onBeforeRender;
    level.env = { tick: (dt) => { w.update(dt, SUN, LV); (w.shafts!.material as THREE.ShaderMaterial).uniforms.uT.value += dt; } };
    Q.ch1env = w.info;
  } catch (e) { console.error('第一章新环境加载失败，继续用旧版', e); w.dispose(); }
}
