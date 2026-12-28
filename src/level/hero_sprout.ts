// 通用精修的旅行幼苗：一盆小苗从第四章发芽，抱到第七章种下，几章共用这一个。形状在这里算，贴图 site/models/hero_v1/hero_sprout.webp（tools/envart/hero/sprout.py 画的）。
// 三个样子：bud 刚发的芽（两片圆圆的子叶）、young 小苗（四片叶）、big 大苗（八片叶，一片片长出来）。只管外观。
// 用法：const s = await HeroSprout.load('young', { origin: 'mid' }); 花盆.add(s.g); 每帧 s.update(dt, t)；离开本章时 s.dispose()。
import * as THREE from 'three';
export type SproutStage = 'bud' | 'young' | 'big';
export interface SproutOpts { /** 原点在盆底（默认）还是盆身中间（ch5_hold.ts 的双手抱要中间） */ origin?: 'foot' | 'mid'; /** 花盆口半径，默认 0.13，整盆按它缩放 */ r?: number; /** 贴图在哪 */ base?: string; /** 颜色乘多少，夜里压暗 */ tint?: [number, number, number] }
/** 一片叶：在茎上多高、转到哪边、往上翘多少、多长、多宽（1 = 正常，子叶更圆） */
type Leaf = [number, number, number, number, number];
const R = .13, H = .17, SOIL = .146, ST: Record<SproutStage, { h: number; leaf: Leaf[]; keep: Leaf[] }> = {
  bud: { h: .135, leaf: [], keep: [[.125, .35, .42, .205, 1.25], [.120, 2.75, .30, .215, 1.25], [.135, 2.1, .95, .080, .95], [.135, 5.2, 1.05, .070, .95]] },
  young: { h: .150, leaf: [[.075, .3, .26, .225, 1], [.100, 3.3, .28, .215, 1], [.122, 1.8, .38, .175, 1], [.138, 5.0, .48, .150, 1]], keep: [[.150, 3.9, .90, .062, .95], [.150, .8, 1.0, .054, .95]] },
  big: { h: .42, leaf: Array.from({ length: 8 }, (_, i) => [.10 + i * .043, i * 2.3, .30 + i * .055, .240 - i * .018, 1] as Leaf), keep: [[.42, 1.2, 1.15, .070, .9], [.42, 3.4, 1.22, .060, .9], [.42, 5.4, 1.28, .054, .9]] } };
const bend = (y: number): [number, number] => [Math.sin(y * 9) * .010 + y * .02 + y * y * .10, Math.sin(y * 7 + 1) * .010 - .0084 - y * y * .06];
class Buf { P: number[] = []; N: number[] = []; T: number[] = []; C: number[] = []; L: number[] = []; I: number[] = []; get n() { return this.P.length / 3; }
  v(x: number, y: number, z: number, u: number, v: number, c: number | [number, number, number], leaf = 0) { this.P.push(x, y, z); this.T.push(u, v); this.C.push(...(typeof c === 'number' ? [c, c, c] : c)); this.L.push(leaf); }
  grid(b: number, rows: number, cols: number) { const w = cols + 1; for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = b + j * w + i; this.I.push(a, a + w, a + 1, a + 1, a + w, a + w + 1); } }
  geo() { const g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.P, 3], ['uv', this.T, 2], ['color', this.C, 3], ['aLeaf', this.L, 1]] as const) g.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); g.setIndex(this.I); g.computeVertexNormals(); return g; } }
/** 手拉的陶盆：外凸的盆沿、一圈圈不太圆的坯、里面一层土 */
function pot() {
  const b = new Buf(), n = 40, prof: [number, number, number][] = [[0, .004, .30], [.088, .003, .30], [.0985, .000, .30], [.1015, .006, .34], [.1055, .034, .74], [.1110, .070, 1], [.1165, .104, .96], [.1185, .121, .66], [.1290, .1235, .74], [.1325, .131, 1.04], [.1335, .146, 1.08], [.1320, .160, 1.12], [.1275, .1685, 1.16], [.1215, .1695, 1.08], [.1185, .163, .80], [.1170, .140, .42]];
  let len = 0; prof.forEach(([r, y, c], j) => { if (j) len += Math.hypot(r - prof[j - 1][0], y - prof[j - 1][1]); for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, w = 1 + .010 * Math.sin(a * 2 + y * 14) + .006 * Math.sin(a * 5 + y * 40 + 1) + .004 * Math.sin(a * 3 - y * 70), d = j > 8 && j < 14 ? .0022 * Math.sin(a * 2 + 2) + .0012 * Math.sin(a * 7) : 0, k = c * (1 + .05 * Math.sin(a * 3 + 2)); b.v(Math.cos(a) * r * w, y + d, Math.sin(a) * r * w, i / n * .498 + .001, .495 - Math.min(.485, len * 1.62), [k, k, k]); } }); b.grid(0, prof.length - 1, n);
  const s0 = b.n, m = 7, k2 = 22; for (let j = 0; j <= m; j++) for (let i = 0; i <= k2; i++) { const a = i / k2 * Math.PI * 2, r = j / m * .1185, h = .006 * Math.sin(r * 90 + a * 3) + .005 * Math.cos(a * 5 + r * 60) * (j / m) + .010 * Math.exp(-((r / .03) ** 2)) - .006 * (j / m) ** 4; b.v(Math.cos(a) * r, SOIL + h, Math.sin(a) * r, .25 + Math.cos(a) * r * 1.9, .75 + Math.sin(a) * r * 1.9, .62 + .55 * (1 - (j / m) ** 3) * (r < .012 ? .6 : 1)); } b.grid(s0, m, k2);
  let sd = 5; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let q = 0; q < 11; q++) { const a = rn() * 7, r = .035 + rn() * .068, e = .0045 + rn() * .0075, o = b.n, g = q % 4 === 0; for (let j = 0; j <= 4; j++) for (let i = 0; i <= 6; i++) { const t = j / 4 * Math.PI, f = i / 6 * Math.PI * 2, w = 1 + .18 * Math.sin(f * 2 + q); b.v(Math.cos(a) * r + Math.sin(t) * Math.cos(f) * e * w, SOIL + .004 + Math.cos(t) * e * .75, Math.sin(a) * r + Math.sin(t) * Math.sin(f) * e, .08 + .3 * rn(), .6 + .3 * rn(), g ? [2.3, 2.6, 3.0] : .95); } b.grid(o, 4, 6); }
  const g = b.geo(), N = g.attributes.normal as THREE.BufferAttribute; for (let j = 0; j < prof.length; j++) { const a = j * (n + 1), c = a + n, x = N.getX(a) + N.getX(c), y = N.getY(a) + N.getY(c), z = N.getZ(a) + N.getZ(c), l = Math.hypot(x, y, z) || 1; N.setXYZ(a, x / l, y / l, z / l); N.setXYZ(c, x / l, y / l, z / l); } return g;
}
/** 茎：越往上越细，长叶子的地方鼓一圈；下面发红，上面嫩绿 */
function stem(b: Buf, st: { h: number; leaf: Leaf[]; keep: Leaf[] }) {
  const o = b.n, n = 26, m = 8, r0 = .0078 + st.h * .006, nodes = [...st.leaf, ...st.keep].map((l) => l[0]); for (let j = 0; j <= n; j++) { const t = j / n, y = t * st.h, [x, z] = bend(y), r = (r0 * (1 - .58 * t) + .0022 * nodes.reduce((s, q) => Math.max(s, Math.exp(-(((y - q) / .006) ** 2))), 0)) * (1 + .5 * Math.exp(-y / .012)) * (j === n ? .35 : 1), c: [number, number, number] = [1.05 - .45 * t, .62 + .42 * t, .62 - .05 * t]; for (let i = 0; i <= m; i++) { const a = i / m * Math.PI * 2; b.v(x + Math.cos(a) * r, y, z + Math.sin(a) * r, .745 + .01 * (i / m), .55 - .2 * t, c); } } b.grid(o, n, m);
}
/** 一片叶，长 1，朝 +x：顺着主脉对折一点、先抬后垂、边上起伏 */
function blade(b: Buf, M: THREE.Matrix4, wide: number, seed: number) {
  const o = b.n, nt = 9, nx = 4, v = new THREE.Vector3(); for (let j = 0; j <= nt; j++) for (let i = 0; i <= nx; i++) { const t = j / nt, s = i / nx * 2 - 1, k = Math.sin(Math.PI * Math.min(1, t * 1.05)); v.set(t - .10 * t * t * t, .30 * t - .52 * t * t + Math.abs(s) * .085 * k + .022 * Math.sin(t * 11 + seed + s * 2) * Math.abs(s) * k, s * .37 * wide).applyMatrix4(M); const c = .80 + .24 * t; b.v(v.x, v.y, v.z, .75 + s * .2485, 1 - t * .998 - .001, c, 1); } b.grid(o, nt, nx);
}
const mat4 = ([y, a, p, s, w]: Leaf) => { const [x, z] = bend(y); return { m: new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, a, p, 'YXZ')), new THREE.Vector3(s, s, s)), w }; };
export class HeroSprout {
  readonly g = new THREE.Group(); /** 花盆和土，可以单独藏 */ readonly pot: THREE.Mesh; /** 苗：歪、伸长都在它身上 */ readonly top = new THREE.Group(); n = 0; readonly max: number;
  private leaves: THREE.InstancedMesh | null = null; private L: Leaf[]; private grow: number[]; private q0 = new THREE.Quaternion(); private q1 = new THREE.Quaternion(); private ax = new THREE.Vector3(); private M = new THREE.Matrix4(); private E = new THREE.Euler(0, 0, 0, 'YXZ'); private Q = new THREE.Quaternion(); private p = new THREE.Vector3(); private s = new THREE.Vector3(); private own: { dispose(): void }[] = []; private h: number; private ph = Math.random() * 7;
  private constructor(stage: SproutStage, map: THREE.Texture, o: SproutOpts) {
    const st = ST[stage], k = (o.r ?? R) / R, m = new THREE.MeshStandardMaterial({ map, vertexColors: true, alphaTest: .5, side: THREE.DoubleSide, roughness: .82, metalness: 0 }); if (o.tint) m.color.setRGB(...o.tint); this.h = st.h; this.L = st.leaf; this.max = this.n = st.leaf.length; this.grow = st.leaf.map(() => 1);
    m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aLeaf; varying float vLf;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLf = aLeaf;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vLf;').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
#if NUM_DIR_LIGHTS > 0
  { vec3 l5 = directionalLights[0].direction; float b5 = max(dot(-normal, l5), 0.) * .55 + pow(max(dot(-normalize(vViewPosition), l5), 0.), 3.) * .45; reflectedLight.directDiffuse += diffuseColor.rgb * vec3(1.05, 1.25, .45) * directionalLights[0].color * b5 * .30 * vLf; } // 背着光时叶子透亮
#endif`); }; m.customProgramCacheKey = () => 'heroSprout';
    const pg = pot(), b = new Buf(); stem(b, st); st.keep.forEach((l, i) => { const q = mat4(l); blade(b, q.m, q.w, i * 2.1); }); const tg = b.geo(); this.own.push(m, pg, tg, map); this.pot = new THREE.Mesh(pg, m); this.pot.name = 'hero_pot'; const body = new THREE.Mesh(tg, m); body.name = 'hero_stem'; this.top.add(body);
    if (st.leaf.length) { const lb = new Buf(); blade(lb, new THREE.Matrix4(), 1, 1); const lg = lb.geo(); this.own.push(lg); const im = this.leaves = new THREE.InstancedMesh(lg, m, st.leaf.length); im.name = 'hero_leaves'; im.frustumCulled = false; this.own.push(im); this.top.add(im); }
    this.top.position.y = SOIL + .008; const all = new THREE.Group(); all.scale.setScalar(k); all.add(this.pot, this.top); if (o.origin === 'mid') all.position.y = -H / 2 * k; this.g.add(all); this.g.name = 'hero_sprout_' + stage; this.g.traverse((x) => { x.castShadow = x.receiveShadow = true; }); this.update(0, 0);
  }
  static async load(stage: SproutStage, o: SproutOpts = {}) { const t = await new THREE.TextureLoader().loadAsync((o.base ?? 'models/hero_v1/') + 'hero_sprout.webp'); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new HeroSprout(stage, t, o); }
  /** 长出几片叶；now = 不等，马上变 */
  set(n: number, now = false) { this.n = n; if (now) this.grow = this.grow.map((_, i) => (i < n ? 1 : 0)); }
  /** 苗朝世界方向 (x, z) 歪过去，k = 歪多少（弧度）；yaw = 花盆现在朝哪 */
  lean(x: number, z: number, k: number, yaw: number) { const L = Math.hypot(x, z); if (L < 1e-3 || Math.abs(k) < 1e-3) this.q0.identity(); else { this.q0.setFromAxisAngle(this.ax.set(z / L, 0, -x / L), k); this.q1.setFromAxisAngle(this.ax.set(0, 1, 0), yaw); this.q0.multiply(this.q1).premultiply(this.q1.invert()); } this.top.quaternion.slerp(this.q0, .16); }
  /** 伸长：1 = 平常 */
  stretch(k: number) { this.top.scale.set(1, k, 1); }
  /** 整棵从土里长出来：0 = 还没露头，1 = 长好 */
  open(k: number) { const s = Math.max(.001, k); this.top.visible = k > .01; this.top.scale.set(.35 + .65 * s, s, .35 + .65 * s); }
  /** 叶尖在世界里的位置 */
  tip(o: THREE.Vector3) { this.top.updateWorldMatrix(true, false); return o.set(0, this.h * .9, 0).applyMatrix4(this.top.matrixWorld); }
  /** 藏起花盆，只留苗（种进土里以后） */
  bare(on: boolean) { this.pot.visible = !on; }
  update(dt: number, t: number) {
    const im = this.leaves; if (!im) return; this.L.forEach(([y, a, p, s], i) => { this.grow[i] += ((i < this.n ? 1 : 0) - this.grow[i]) * Math.min(1, dt * 2.4); const g = this.grow[i], [x, z] = bend(y), w = Math.sin(t * 1.7 + i * 1.3 + this.ph); this.E.set(w * .05, a + w * .03, p + (1 - g) * .8 + Math.sin(t * 2 + i) * .035); im.setMatrixAt(i, this.M.compose(this.p.set(x, y, z), this.Q.setFromEuler(this.E), this.s.setScalar(Math.max(1e-4, s * g)))); }); im.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.g.removeFromParent(); this.own.forEach((x) => x.dispose()); this.own = []; }
}
