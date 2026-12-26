// 第一章：石门吊牌、吊桥的绳子和桥板（12-26 精修）。只管外观：没有碰撞，桥板的位置、升桥进度、风摆都还是玩法在算，这里只换样子。
import * as THREE from 'three';
import type { Level } from './chapter1';
import { updateHaulAttributes } from '../codex/bridge_pose';

type V = [number, number, number];
const rng = (s: number) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
class Buf { P: number[] = []; N: number[] = []; T: number[] = []; C: number[] = []; I: number[] = [];
  v(p: V, n: V, u: number, w: number, c: V = [1, 1, 1]) { this.P.push(...p); this.N.push(...n); this.T.push(u, w); this.C.push(...c); return this.P.length / 3 - 1; }
  geo() { const g = new THREE.BufferGeometry(), f = (a: number[], k: number) => new THREE.Float32BufferAttribute(a, k); g.setAttribute('position', f(this.P, 3)); g.setAttribute('normal', f(this.N, 3)); g.setAttribute('uv', f(this.T, 2)); g.setAttribute('color', f(this.C, 3)); g.setIndex(this.I); return g; } }
const sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (a: V, b: V): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a: V): V => { const d = Math.hypot(...a) || 1; return [a[0] / d, a[1] / d, a[2] / d]; };
/** 沿一串点铺一根绳子：uv.x = 绕一圈 0–1，uv.y = 沿绳子走了几米（着色器按它画拧成股的花纹） */
function tube(b: Buf, pts: V[], r: number | ((i: number) => number), sides: number, c: V = [1, 1, 1]) {
  let X: V = [0, 0, 0], len = 0; const n = pts.length, base = b.P.length / 3;
  for (let i = 0; i < n; i++) { const t = unit(sub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])); if (i) len += Math.hypot(...sub(pts[i], pts[i - 1]));
    if (!i) X = unit(cross(Math.abs(t[1]) > .9 ? [1, 0, 0] : [0, 1, 0], t)); else { const d = X[0] * t[0] + X[1] * t[1] + X[2] * t[2]; X = unit([X[0] - t[0] * d, X[1] - t[1] * d, X[2] - t[2] * d]); } const Y = cross(t, X), q = typeof r === 'number' ? r : r(i);
    for (let k = 0; k <= sides; k++) { const a = k / sides * Math.PI * 2, u = Math.cos(a), w = Math.sin(a), m: V = [X[0] * u + Y[0] * w, X[1] * u + Y[1] * w, X[2] * u + Y[2] * w]; b.v([pts[i][0] + m[0] * q, pts[i][1] + m[1] * q, pts[i][2] + m[2] * q], m, k / sides, len / Math.max(q, .008) * .02, c); } }
  for (let i = 0; i < n - 1; i++) for (let k = 0; k < sides; k++) { const p = base + i * (sides + 1) + k, q = p + sides + 1; b.I.push(p, p + 1, q, q, p + 1, q + 1); }
}
/** 绳子材质：一股一股斜着拧，上亮下暗，朝太阳那面偏金；离远了股纹淡掉，不闪 */
export function ropeMat(sun: THREE.Vector3) {
  const m = new THREE.MeshBasicMaterial({ vertexColors: true }); m.defines = { USE_UV: '' };
  m.onBeforeCompile = (s) => { s.uniforms.uSn = { value: sun.clone().normalize() };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRn = normalize(mat3(modelMatrix) * normal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRn; uniform vec3 uSn;').replace('#include <color_fragment>', `#include <color_fragment>
{ float t = vUv.x * 3. + vUv.y * 9., f = abs(fract(t) - .5) * 2., w = fwidth(t), k = 1. - smoothstep(.25, .7, w); vec3 n = normalize(vRn);
  float gr = mix(.80, smoothstep(.98, .45, f) * .55 + .48, k), d = max(dot(n, uSn), 0.), up = n.y * .5 + .5; diffuseColor.rgb *= vec3(.300, .196, .098) * gr * (mix(vec3(.46, .50, .62), vec3(.92, .94, .98), up) + vec3(1.05, .74, .36) * d * .85); }`); };
  m.customProgramCacheKey = () => 'ch1rope2'; return m;
}
/** 绳结：两圈绕绳加一个鼓包；ax 是被绑那根绳的方向 */
function knot(b: Buf, p: V, ax: V, r: number, c: V = [.86, .84, .82]) { const t = unit(ax); tube(b, [-1.4, -.6, .6, 1.4].map((k): V => [p[0] + t[0] * r * k, p[1] + t[1] * r * k, p[2] + t[2] * r * k]), (i) => r * [.60, 1.10, 1.10, .60][i], 5, c); }

/** 吊桥两边的绳子：主绳往下坠，中间一根细绳一段段垂着，竖绳有松有紧，每个接头都打了结；两头绕在桥柱上 */
export function bridgeRopes(level: Level, sun: THREE.Vector3) {
  const B = level.bridge, Z0 = B.startZ, Z1 = B.endZ, L = Z1 - Z0, b = new Buf(), r = rng(1207);
  const deck = (u: number) => 1.44 - .35 * Math.sin(Math.PI * u), at = (u: number) => Z0 + L * u;
  for (const s of [-1, 1]) {
    const S = s < 0 ? .74 : .68, P0: V = [s * 1.27, 2.62, -49.6], P1: V = [s * 1.27, 2.58, -72.4];
    const main = (u: number): V => [s * (1.27 - .10 * Math.sin(Math.PI * u)), 2.60 - S * 4 * u * (1 - u) + .012 * Math.sin(u * 41 + s), P0[2] + (P1[2] - P0[2]) * u], low = (u: number): V => [s * 1.105, deck(u) - .015, at(u)];
    tube(b, Array.from({ length: 33 }, (_, i) => main(i / 32)), .036, 6);
    tube(b, Array.from({ length: 25 }, (_, i) => low(i / 24)), .024, 4, [.80, .78, .78]);
    // 竖绳：约 1.6 米一根，间距不死板；上下都打结
    const U = [0, ...Array.from({ length: 13 }, (_, i) => (i + 1) / 14 + (r() - .5) * .016), 1], mid = (u: number): V => { const a = main(u), c = low(u); return [a[0] * .52 + c[0] * .48 + s * .012, a[1] * .52 + c[1] * .48, a[2] * .5 + c[2] * .5]; };
    for (let i = 1; i < U.length - 1; i++) { const a = main(U[i]), c = low(U[i] + (r() - .5) * .006), bow = (r() - .5) * .05; tube(b, [0, .5, 1].map((k): V => [a[0] + (c[0] - a[0]) * k + s * Math.sin(k * Math.PI) * .014, a[1] + (c[1] - a[1]) * k, a[2] + (c[2] - a[2]) * k + Math.sin(k * Math.PI) * bow]), .0175, 4, [.92, .90, .88]);
      knot(b, a, sub(main(U[i] + .01), main(U[i] - .01)), .050); knot(b, c, [0, 0, 1], .040); knot(b, mid(U[i]), [0, 1, 0], .030); }
    // 中间那根：在每两根竖绳之间垂下一个小弧
    const M: V[] = []; for (let i = 0; i < U.length - 1; i++) { const a = i ? mid(U[i]) : [s * 1.27, 2.02, -49.6] as V, c = i < U.length - 2 ? mid(U[i + 1]) : [s * 1.27, 2.0, -72.4] as V, d = .07 + r() * .07; for (const k of [0, .33, .67]) M.push([a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k - d * 4 * k * (1 - k), a[2] + (c[2] - a[2]) * k]); } M.push([s * 1.27, 2.0, -72.4]); tube(b, M, .019, 4, [.90, .88, .86]);
    // 桥柱上绕的几圈，和牵引绳落地那一头的绳结、绳尾
    for (const [z, y] of [[-49.6, 2.62], [-72.4, 2.58]]) for (const [dy, q] of [[-.075, .029], [-.018, .031], [.042, .030], [-.615, .021], [-.575, .020]]) tube(b, Array.from({ length: 13 }, (_, i): V => { const a = i / 12 * Math.PI * 2, c = Math.cos(a), w = Math.sin(a), k = .206 / Math.max(Math.abs(c), Math.abs(w)) ** .72; return [s * 1.3 + c * k, y + dy + .010 * Math.sin(a + dy * 40), z + w * k]; }), q, 4);
    for (const [z, d] of [[-50.53, 1], [-71.47, -1]]) { const x = s * 1.03; knot(b, [x, 1.525, z], [s * .25, .85, d * .45], .062); tube(b, [[x, 1.52, z], [x + s * .07, 1.545, z + d * .09], [x + s * .10, 1.520, z + d * .21], [x + s * .06, 1.512, z + d * .30]], (i) => [.024, .024, .023, .030][i], 5, [.95, .92, .86]); tube(b, [[x, 1.52, z], [x - s * .05, 1.535, z + d * .08], [x - s * .12, 1.512, z + d * .13]], (i) => [.022, .022, .028][i], 5, [.90, .87, .82]); }
  }
  const g = b.geo(), a = g.getAttribute('position'), u = new Float32Array(a.count), x0 = new Float32Array(a.count); for (let k = 0; k < a.count; k++) { x0[k] = a.getX(k); u[k] = Math.min(1, Math.max(0, (Z0 - a.getZ(k)) / (Z0 - Z1))); }
  g.computeBoundingSphere(); g.boundingSphere!.radius += 1.5; const m = new THREE.Mesh(g, ropeMat(sun)); m.name = 'ch1w_bridge_ropes'; m.castShadow = true;
  // 挂进玩法的护绳组：升好了才显示；风一吹，和桥板用同一条曲线横摆
  for (const c of B.ropes.children) c.visible = false; for (const n of ['ANIM_ropes_L', 'ANIM_ropes_R']) B.ropes.getObjectByName(n)?.removeFromParent(); B.ropes.add(m); B.ropeVis = [{ geo: g, x0, u, sx: 1 }]; B.sway = NaN; return m;
}
/** 桥柱拉到首末桥板的四根牵引绳：原来的模型有两个顶点甩到了对岸，拉出两条笔直的扁带子。照同一套算法（Codex bridge_pose）自己铺一份，四根一次画完 */
export function bridgeHaul(scene: THREE.Object3D, level: Level, sun: THREE.Vector3) {
  const B = level.bridge; if (!B.haul) return; const old = ['VIS_bridge_haul_L', 'VIS_bridge_haul_R', 'VIS_bridge_far_anchor_L', 'VIS_bridge_far_anchor_R'].map((n) => scene.getObjectByName(n)); if (old.some((o) => !o)) return; for (const o of old) o!.removeFromParent();
  const R = 33, S = 7, n = R * S, pos = new Float32Array(n * 12), nor = new Float32Array(n * 12), uv = new Float32Array(n * 8), col = new Float32Array(n * 12).fill(1), I: number[] = [], pa = new THREE.BufferAttribute(new Float32Array(n * 3), 3);
  for (let i = 0; i < R; i++) for (let k = 0; k < S; k++) { const a = k / (S - 1) * Math.PI * 2; pa.setXYZ(i * S + k, i / (R - 1), Math.cos(a), Math.sin(a)); for (let q = 0; q < 4; q++) uv.set([k / (S - 1), i / (R - 1) * .89], (q * n + i * S + k) * 2); }
  for (let q = 0; q < 4; q++) for (let i = 0; i < R - 1; i++) for (let k = 0; k < S - 1; k++) { const p = q * n + i * S + k; I.push(p, p + S, p + 1, p + 1, p + S, p + S + 1); }
  const g = new THREE.BufferGeometry(), P = new THREE.BufferAttribute(pos, 3), N = new THREE.BufferAttribute(nor, 3); g.setAttribute('position', P); g.setAttribute('normal', N); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(I); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, -2, -61), 17);
  const rope = ([[-1, 'near'], [1, 'near'], [-1, 'far'], [1, 'far']] as const).map(([side, bank], q) => ({ side, bank, p: new THREE.BufferAttribute(pos.subarray(q * n * 3, (q + 1) * n * 3), 3), n: new THREE.BufferAttribute(nor.subarray(q * n * 3, (q + 1) * n * 3), 3) })), E = new THREE.Matrix4().elements;
  B.haul = (r, t, w) => { for (const o of rope) updateHaulAttributes(o.p, o.n, pa, E, o.side, r, t, w, o.bank); P.needsUpdate = N.needsUpdate = true; }; B.haul(B.raised, 0, 0);
  const mt = ropeMat(sun); mt.side = THREE.DoubleSide; const m = new THREE.Mesh(g, mt); m.name = 'ch1w_bridge_haul'; m.castShadow = true; B.ropes.parent!.add(m); return m;
}
/** 桥板：宽窄不一、有点歪、长短不齐。只动挂在动画组下面的板子模型；首末两块牵着绳子，不动 */
export function bridgeBoards(level: Level) {
  const A = level.bridge.anim; if (!A) return; const r = rng(4391), n = A.length, w = A.map((_, i) => i && i < n - 1 ? .60 + .20 * r() : .70), gap = A.map(() => .06 + .07 * r()), pitch = .8, span = (n - 2) * pitch + (pitch - .70) , k = (span - gap.slice(1).reduce((a, c) => a + c, 0)) / w.slice(1, n - 1).reduce((a, c) => a + c, 0);
  let e = .35; for (let i = 1; i < n - 1; i++) { const W = w[i] * k, c = e + gap[i] + W / 2, o = A[i].children[0]; e += gap[i] + W; if (!o) continue; o.position.z -= c - i * pitch; o.position.x += (r() - .5) * .05; o.scale.z *= W / .70; o.scale.x *= .955 + .065 * r(); o.rotation.y += (r() - .5) * .045; o.position.y += (r() - .5) * .012; }
}

/** 石门上的吊牌：三块木板串在绳子上，一行一块。字的内容不变，每个字比原来大七成，远看也认得出 */
export function gateSign(scene: THREE.Object3D, host: THREE.Object3D, level: Level, sun: THREE.Vector3) {
  if (!scene.getObjectByName('VIS_plaque_backing')) return; const ROW = ['一个人', '打不开的门', '是留给朋友的'], PX = 440, H = .36, W = [1.30, 1.86, 2.20], c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d')!, t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const FONT = '700 132px "QHD Round","PingFang SC","Microsoft YaHei",sans-serif', draw = () => { const r = rng(77); g.fillStyle = '#e4c795'; g.fillRect(0, 0, 1024, 512);
    for (let i = 0; i < 420; i++) { g.fillStyle = r() < .5 ? 'rgba(126,84,40,.07)' : 'rgba(255,238,200,.10)'; g.fillRect(r() * 1024 - 80, r() * 512, 80 + r() * 380, 1 + r() * 3); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = FONT; (g as any).letterSpacing = '8px'; ROW.forEach((s, i) => { const x = 512 + 4, y = 85 + i * 171 + 5; g.fillStyle = 'rgba(255,248,226,.9)'; g.fillText(s, x + 2, y + 5); g.fillStyle = '#2b190a'; g.fillText(s, x, y); }); t.needsUpdate = true; };
  draw(); document.fonts?.load(FONT, ROW.join('')).then(draw, () => {});
  const b = new Buf(), r = rng(913), Zc = 15.45, D = .075, tilt = [.012, -.010, .007]; let top = 3.500; const rope: number[][] = [];
  ROW.forEach((_, i) => { const w = W[i], y0 = top - H / 2, ca = Math.cos(tilt[i]), sa = Math.sin(tilt[i]), h = H / 2, x = w / 2, n = 20, ring: [number, number][] = []; rope.push([top, top - H]); top -= H + .040;
    // 木板的轮廓：四角磨圆、两头不齐
    for (let k = 0; k < n; k++) { const s = k / n * 4, e = Math.floor(s), f = (s - e) * 2 - 1, J = () => (r() - .5) * .022; const q: [number, number] = e === 0 ? [f * x, h] : e === 1 ? [x + J(), -f * h] : e === 2 ? [-f * x, -h] : [-x + J(), f * h]; const cx = Math.sign(q[0]) * Math.max(0, Math.abs(q[0]) - (x - .05)), cy = Math.sign(q[1]) * Math.max(0, Math.abs(q[1]) - (h - .05)), l = Math.hypot(cx, cy); if (l > .05) { q[0] += cx * (.05 / l - 1); q[1] += cy * (.05 / l - 1); } ring.push(q); }
    const put = (q: [number, number], k: number, z: number, nn: V, col: number) => { const X = q[0] * k, Y = q[1] * (k + (1 - k) * .1); return b.v([X * ca - Y * sa, y0 + X * sa + Y * ca, Zc + z], nn, .5 + X * PX / 1024, 1 - (85 + i * 171 - Y * PX) / 512, [col, col, col]); };
    const fc = (z: number, sg: number, col: number) => { const c0 = put([0, 0], 1, z, [0, 0, sg], col), q = ring.map((p) => put([p[0] - Math.sign(p[0]) * .014, p[1] - Math.sign(p[1]) * .014], 1, z, [0, 0, sg], col)); q.forEach((a, k) => { const d = q[(k + 1) % n]; b.I.push(...(sg > 0 ? [c0, d, a] : [c0, a, d])); }); };
    fc(D / 2, 1, 1); fc(-D / 2, -1, .62); // 正面、背面
    const band = (p0: number, z0: number, p1: number, z1: number, sh: (ny: number) => number) => { for (let k = 0; k < n; k++) { const p = ring[k], q = ring[(k + 1) % n], nx = p[1] - q[1], ny = q[0] - p[0], l = Math.hypot(nx, ny) || 1, col = sh(-ny / l * -1), I = (a: [number, number], o: number): [number, number] => [a[0] - Math.sign(a[0]) * o, a[1] - Math.sign(a[1]) * o]; const A = put(I(p, p0), 1, z0, [0, 0, 1], col), C = put(I(q, p0), 1, z0, [0, 0, 1], col), E = put(I(p, p1), 1, z1, [0, 0, 1], col), F = put(I(q, p1), 1, z1, [0, 0, 1], col); b.I.push(A, C, E, E, C, F); } };
    band(.014, D / 2, 0, D / 2 - .014, (ny) => ny > .5 ? 1.22 : ny < -.5 ? .62 : .86); band(0, D / 2 - .014, 0, -D / 2 + .010, (ny) => ny > .5 ? 1.0 : ny < -.5 ? .34 : .55); band(0, -D / 2 + .010, .014, -D / 2, () => .5); });
  const G = b.geo(); const m = new THREE.Mesh(G, new THREE.MeshBasicMaterial({ map: t, vertexColors: true, side: THREE.DoubleSide, color: new THREE.Color(.74, .70, .62) })); (m.material as THREE.MeshBasicMaterial).onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'diffuseColor *= texture2D(map, vMapUv, -.8);'); }; // 取清楚一级的贴图：远看字的笔画不糊在一起
  m.name = 'ch1w_plaque'; m.castShadow = true;
  // 绳子：从拱顶挂下来，穿过每块板的背面，板和板之间露出一小截，最下面打个结
  const q = new Buf(); for (const x of [-.47, .47]) { const pts: V[] = [[x * 1.10, 4.24, Zc - .01], [x * 1.04, 3.84, Zc - .01], [x, rope[0][0] + .01, Zc]]; tube(q, pts, .021, 6); for (let i = 0; i < 2; i++) tube(q, [[x, rope[i][1] + .02, Zc], [x, rope[i + 1][0] - .02, Zc]], .021, 6); knot(q, [x, rope[0][0] + .018, Zc], [0, 1, 0], .042); knot(q, [x, rope[2][1] - .022, Zc], [0, 1, 0], .040); tube(q, [[x, rope[2][1] - .03, Zc], [x + .012, rope[2][1] - .13, Zc + .01]], (i) => [.018, .026][i], 5); }
  const h = new THREE.Mesh(q.geo(), ropeMat(sun)); h.name = 'ch1w_plaque_ropes'; m.add(h); host.add(m);
  // 显隐还是归玩法管（门开了字才出来）：把新牌子交给它，原来的牌子、吊绳和那行缺笔画的字拿掉
  const K = level.gate; for (const n of ['VIS_plaque_backing', 'VIS_plaque_hangers']) { const o = scene.getObjectByName(n); if (o) { o.removeFromParent(); const i = K.textExtra.indexOf(o); if (i >= 0) K.textExtra.splice(i, 1); } } const old = scene.getObjectByName('TEXT_friendship'); if (old) old.visible = false; K.text = m; m.visible = K.open >= .98;
}
/** 石门拱券的灰缝：石块之间原来是空的，透出后面的绿叶。补一圈比石头略凹的深色灰浆 */
export function gateMortar(host: THREE.Object3D) {
  const n = 16, A = 51 * Math.PI / 180, cy = 1.34, S: [number, number][] = [[2.915, 16.25], [2.900, 15.90], [2.915, 15.40], [3.37, 15.40], [3.37, 16.25]], b = new Buf();
  S.forEach((p, k) => { const q = S[(k + 1) % S.length], dr = q[0] - p[0], dz = q[1] - p[1], l = Math.hypot(dr, dz), nr = dz / l, nz = -dr / l, base = b.P.length / 3; for (let i = 0; i <= n; i++) { const t = -A + 2 * A * i / n, s = Math.sin(t), c = Math.cos(t); for (const [R, z] of [p, q]) b.v([s * R, cy + c * R, z], [s * nr, c * nr, nz], 0, 0); } for (let i = 0; i < n; i++) { const o = base + i * 2; b.I.push(o, o + 2, o + 1, o + 1, o + 2, o + 3); } });
  const m = new THREE.Mesh(b.geo(), new THREE.MeshLambertMaterial({ color: new THREE.Color(.150, .120, .080), side: THREE.DoubleSide })); m.name = 'ch1w_mortar'; m.receiveShadow = true; host.add(m); return m;
}
/** 藤帘：叶子压深、偏冷，和后面亮黄绿的林子分开；再开几十朵浅色小花，一眼看出「这里挂着一道帘子」。花跟着藤一起拨开（共用同一组形态键） */
export function vineCurtain(level: Level) {
  const L: THREE.Mesh[] = []; level.vine.group.traverse((o) => { if (/^VIS_vines_[LR]_leaves$/.test(o.name) && (o as THREE.Mesh).isMesh) L.push(o as THREE.Mesh); }); if (!L.length) return;
  const mats = new Set(L.map((m) => m.material as THREE.MeshStandardMaterial)); for (const k of mats) { const f0 = k.onBeforeCompile, c0 = k.customProgramCacheKey?.bind(k); k.onBeforeCompile = (s, r) => { f0?.call(k, s, r); s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n{ float l = clamp(dot(diffuseColor.rgb, vec3(.35, .5, .15)) * 2.6, 0., 1.); diffuseColor.rgb = mix(vec3(.010, .040, .026), mix(vec3(.050, .150, .060), vec3(.150, .300, .100), smoothstep(.45, 1., l)), smoothstep(.0, .55, l)); }'); }; k.customProgramCacheKey = () => (c0 ? c0() : '') + '_ch1vine'; k.needsUpdate = true; }
  const mt = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); mt.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * .30;'); };
  L.forEach((m, q) => { m.updateWorldMatrix(true, false); const g0 = m.geometry, p = g0.getAttribute('position'), nr = g0.getAttribute('normal'), mo = g0.morphAttributes.position ?? [], inv = m.matrixWorld.clone().invert(), nm = new THREE.Matrix3().getNormalMatrix(m.matrixWorld), r = rng(521 + q * 77), v = new THREE.Vector3(), nn = new THREE.Vector3(), used: THREE.Vector3[] = [], P: number[] = [], N: number[] = [], C: number[] = [], I: number[] = [], M = mo.map(() => [] as number[]);
    for (let t = 0; t < 4000 && used.length < 46; t++) { const i = Math.floor(r() * p.count); v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); if (v.y < .35 || v.y > 5.2 || used.some((u) => u.distanceTo(v) < (r() < .35 ? .17 : .40))) continue; used.push(v.clone()); nn.fromBufferAttribute(nr, i).applyMatrix3(nm); nn.z = Math.abs(nn.z) + .9; nn.normalize(); // 花都朝着来路这一面
      const X = new THREE.Vector3(0, 1, 0).cross(nn).normalize(), Y = nn.clone().cross(X), R = .070 + r() * .040, ph = r() * 6.28, base = P.length / 3, pk = r() < .3 ? [.93, .60, .74] : [.98, .93, .86], c = v.clone().addScaledVector(nn, .07);
      const put = (a: number, k: number, h: number, col: number[]) => { const w = c.clone().addScaledVector(X, Math.cos(a) * k * R).addScaledVector(Y, Math.sin(a) * k * R).addScaledVector(nn, h * R).applyMatrix4(inv); P.push(w.x, w.y, w.z); const ln = nn.clone().transformDirection(inv); N.push(ln.x, ln.y, ln.z); C.push(col[0], col[1], col[2]); mo.forEach((a0, k0) => M[k0].push(a0.getX(i) - (g0.morphTargetsRelative ? 0 : p.getX(i)), a0.getY(i) - (g0.morphTargetsRelative ? 0 : p.getY(i)), a0.getZ(i) - (g0.morphTargetsRelative ? 0 : p.getZ(i)))); };
      put(0, 0, .02, [.95, .66, .16]); for (let k = 0; k < 5; k++) { const a = ph + k * 1.2566; put(a - .50, .72, .22, pk); put(a, 1.06, .30, [Math.min(1, pk[0] * 1.02), Math.min(1, pk[1] * 1.04), Math.min(1, pk[2] * 1.05)]); put(a + .50, .72, .22, pk); I.push(base, base + 1 + k * 3, base + 2 + k * 3, base, base + 2 + k * 3, base + 3 + k * 3); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); if (mo.length) { g.morphAttributes.position = M.map((a) => new THREE.Float32BufferAttribute(a, 3)); g.morphTargetsRelative = true; }
    const f = new THREE.Mesh(g, mt); f.name = 'ch1w_vine_flowers'; f.morphTargetInfluences = m.morphTargetInfluences; f.frustumCulled = m.frustumCulled; g.boundingSphere = g0.boundingSphere?.clone() ?? null; m.add(f); });
}
