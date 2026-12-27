// 第一章新内容的小道具：圆木、方木、两堆木料、实验桌、望远镜、鸟窝、松果、树根洞、岛之碎片。第二章的绳桩、石钮、水车、蘑菇也用这里的材质。
// 每件合成一个网格，整套只用一份材质、一张带凹凸的贴图（tools/envart/ch12/tex.py 算出来的，src/level/tex12/），省绘制次数。
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { at, part, plank, type C3 } from './ch1_bench';
import texUrl from './tex12/props.webp?url';
import norUrl from './tex12/props_n.webp?url';

type G = THREE.BufferGeometry;
type P3 = [number, number, number];
let M: THREE.MeshLambertMaterial | null = null;
/** 读一张贴图；没下好以前先当没有 */
export function tex12(url: string, srgb: boolean) { const t = new THREE.TextureLoader().load(url); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
/** 整套道具共用的材质（两章都用，常驻、不释放） */
export function propMat() {
  if (M) return M; M = new THREE.MeshLambertMaterial({ map: tex12(texUrl, true), normalMap: tex12(norUrl, false), vertexColors: true, side: THREE.DoubleSide }); M.normalScale.set(1.15, 1.15);
  M.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * .14;'); }; return M;
}
// 贴图上的格子：[左, 右, 下, 上]
const C = { wood: [0, .5, .5, 1], bark: [.5, 1, .5, 1], stone: [0, .5, .25, .5], ring: [.5, .75, .25, .5], moss: [.75, 1, .25, .5], rope: [0, .25, .125, .25], iron: [.25, .5, .125, .25], white: [.55, .95, .02, .2] } as Record<string, number[]>, PAD = .004;
const cellU = (c: number[], t: number) => c[0] + PAD + (c[1] - c[0] - PAD * 2) * t, cellV = (c: number[], t: number) => c[2] + PAD + (c[3] - c[2] - PAD * 2) * t, c01 = (t: number) => Math.max(0, Math.min(1, t));
const ss = (a: number, b: number, x: number) => { const t = c01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const rnd12 = (s: number) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
/** ch1_bench 的铁件、纯色件的 uv 是按它自己那张图算的，合并时搬到新格子里；这里做的件带 low 记号，不动 */
const fix = (g: G) => { if (!g.userData.low) { const u = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) { const a = u.getX(i), b = u.getY(i), c = a < .75 ? C.wood : b > .62 ? C.rope : b > .31 ? C.iron : C.white; u.setXY(i, cellU(c, c01(a < .75 ? a / .75 : (a - .77) / .21)), cellV(c, c01(a < .75 ? b : b > .62 ? (b - .635) / .355 : b > .31 ? (b - .33) / .27 : (b - .05) / .23))); } g.userData.low = true; } return g; };
export const join = (l: G[]) => { const g = mergeGeometries(l.map(fix))!; l.forEach((q) => q.dispose()); g.userData = { low: true }; return g; };
const mesh = (g: G, name: string, shadow = true) => { const m = new THREE.Mesh(g, propMat()); m.name = 'ch1x_' + name; m.castShadow = m.receiveShadow = shadow; return m; };
/** 贴进某一格：u、v（0–1）；ru、rv 重复几次（来回折，不出接缝）；k = 每个点的明暗；green = 染多少青苔色 */
export function low(g0: G, cell: string, col: C3, o: { u0?: number; v0?: number; ru?: number; rv?: number; swap?: boolean; k?: (x: number, y: number, z: number) => number; green?: (x: number, y: number, z: number) => number } = {}) {
  const g = g0.index ? g0.toNonIndexed() : g0, uv = g.attributes.uv as THREE.BufferAttribute, p = g.attributes.position, c = new Float32Array(uv.count * 3), K = C[cell], fold = (t: number) => { const q = ((t % 2) + 2) % 2; return q > 1 ? 2 - q : q; };
  for (let i = 0; i < uv.count; i++) { const U = o.swap ? uv.getY(i) : uv.getX(i), V = o.swap ? uv.getX(i) : uv.getY(i), k = o.k ? o.k(p.getX(i), p.getY(i), p.getZ(i)) : 1; uv.setXY(i, cellU(K, fold((o.u0 ?? 0) + U * (o.ru ?? 1))), cellV(K, fold((o.v0 ?? 0) + V * (o.rv ?? 1)))); const gr = o.green ? c01(o.green(p.getX(i), p.getY(i), p.getZ(i))) : 0; c.set([col[0] * k * (1 - .52 * gr), col[1] * k * (1 - .22 * gr), col[2] * k * (1 - .74 * gr)], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.userData.low = true; return g;
}
/** 再乘一遍明暗（做接触的暗影） */
export const shade = (g: G, f: (x: number, y: number, z: number) => number) => { const p = g.attributes.position, c = g.attributes.color as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const k = f(p.getX(i), p.getY(i), p.getZ(i)); c.setXYZ(i, c.getX(i) * k, c.getY(i) * k, c.getZ(i) * k); } return g; };
/** 圆柱、管子贴树皮：纹路顺着长的方向 */
export const bark = (g: G, col: C3, seed: number, along: 'x' | 'y' = 'y') => low(g, 'bark', col, { swap: along === 'y', u0: (seed * .37) % 1, ru: .6, rv: 1 });
/** 刨过的木块（倒了角）：木纹顺着最长的方向，每块取不同的一段，1 米约 380 个像素 */
export function board(w: number, h: number, d: number, col: C3, seed: number, bev = .012): G {
  const g = plank(w, h, d, [1, 1, 1], 1, bev), p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv as THREE.BufferAttribute, c = new Float32Array(p.count * 3), S = [w, h, d], L = S.indexOf(Math.max(...S)), D = .78, sp = Math.min(.96, S[L] * D), u0 = ((seed * .377) % 1) * (.98 - sp), k = 1 + (((seed * 7.31) % 1) - .5) * .22;
  for (let i = 0; i < p.count; i++) { const P = [p.getX(i), p.getY(i), p.getZ(i)], N = [Math.abs(n.getX(i)), Math.abs(n.getY(i)), Math.abs(n.getZ(i))], a = N.indexOf(Math.max(...N)), O = [0, 1, 2].filter((q) => q !== a), al = O.includes(L) ? L : O[0], ac = O.find((q) => q !== al)!, wv = S[ac] * D, v0 = ((seed * .619 + a * .31) % 1) * Math.max(0, .98 - wv); uv.setXY(i, cellU(C.wood, c01(u0 + (P[al] / S[al] + .5) * (al === L ? sp : S[al] * D))), cellV(C.wood, c01(v0 + (P[ac] / S[ac] + .5) * wv))); const bv = N[a] < .9 ? 1.16 : 1; c.set([col[0] * k * bv, col[1] * k * bv, col[2] * k * bv], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.userData.low = true; return g;
}
/** 一根绳子：沿着一串点；三股拧的纹路一段接一段，不断开 */
export function cord(P: P3[], r: number, o: { closed?: boolean; seg?: number; col?: C3; R?: number } = {}): G {
  const V = P.map((q) => new THREE.Vector3(...q)), cv = new THREE.CatmullRomCurve3(V, !!o.closed), T = o.seg ?? P.length * 4, R = o.R ?? 7, g = new THREE.TubeGeometry(cv, T, r, R, !!o.closed), uv = g.attributes.uv as THREE.BufferAttribute, n = g.toNonIndexed(), I = g.index!, q = n.attributes.uv as THREE.BufferAttribute, c = new Float32Array(q.count * 3), m = Math.max(1, Math.min(5, Math.round(cv.getLength() / T / (r * 1.5)))) / 6, col = o.col ?? [.92, .90, .86];
  for (let i = 0; i < I.count; i += 3) { const a = [0, 1, 2].map((k) => uv.getX(I.getX(i + k)) * T), lo = Math.floor(Math.min(...a) + 1e-4); for (let k = 0; k < 3; k++) q.setXY(i + k, cellU(C.rope, c01((a[k] - lo) * m)), cellV(C.rope, uv.getY(I.getX(i + k)))); } for (let i = 0; i < q.count; i++) c.set(col, i * 3);
  n.setAttribute('color', new THREE.BufferAttribute(c, 3)); n.userData.low = true; g.dispose(); return n;
}
/** 一圈绳子，躺平（y 朝上）；tilt 歪一点 */
export const hoop = (x: number, y: number, z: number, R: number, r: number, tilt = 0, col?: C3) => cord(Array.from({ length: 8 }, (_, i) => { const a = i / 8 * Math.PI * 2; return [x + Math.cos(a) * R, y + Math.sin(a + tilt * 9) * tilt * R, z + Math.sin(a) * R] as P3; }), r, { closed: true, seg: 20, col });
/** 不规则的石头圆台：上下半径、高、几条棱；边磨掉一点，顶上略鼓 */
export function rock(r0: number, r1: number, h: number, n: number, seed: number, col: C3): G {
  const P: [number, number][] = [[r0 * .98, 0], [r0 * 1.03, h * .3], [r0 * .98, h * .62], [r1 * 1.02, h * .86], [r1 * .93, h], [r1 * .45, h * 1.03], [0, h * 1.03]], g = new THREE.LatheGeometry(P.map(([x, y]) => new THREE.Vector2(x, y)), n), p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), q = 1 + .05 * Math.sin(a * 3 + seed) + .035 * Math.sin(a * 7 + seed * 2.3 + y * 9) + .02 * Math.sin(a * 11 - y * 17); p.setXYZ(i, x * q, y + (y > h * .8 ? .008 * Math.sin(x * 21 + seed) * Math.cos(z * 19) : 0), z * q); }
  g.computeVertexNormals(); { const N = g.attributes.normal as THREE.BufferAttribute, w = P.length, e = n * w; for (let j = 0; j < w; j++) { const v = [N.getX(j) + N.getX(e + j), N.getY(j) + N.getY(e + j), N.getZ(j) + N.getZ(e + j)], q = Math.hypot(...v) || 1; for (const i of [j, e + j]) N.setXYZ(i, v[0] / q, v[1] / q, v[2] / q); } }
  // 顶面用俯视的贴法，侧面绕着贴
  const big = r0 > .4, o = low(g, 'stone', col, { ru: big ? 4 : 2, rv: 1, u0: seed * .3, k: (x, y, z) => (.62 + .38 * Math.min(1, y / h * 1.5)) * (y > h * .85 && Math.hypot(x, z) > r1 * .85 ? 1.18 : 1), green: h > .12 && big ? (x, y, z) => (Math.sin(Math.atan2(z, x) * 2 + seed) * .7 + Math.sin(Math.atan2(z, x) * 5 + seed * 3) * .4 + .15) * (y > h * .25 ? 1 : .3) : undefined }), q = o.attributes.position, uv = o.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < q.count; i += 3) { const ys = [0, 1, 2].map((k) => q.getY(i + k)); if (Math.min(...ys) > h * .9) for (let k = 0; k < 3; k++) uv.setXY(i + k, cellU(C.stone, c01(.5 + q.getX(i + k) / r1 * .45 * Math.min(1, r1))), cellV(C.stone, c01(.5 + q.getZ(i + k) / r1 * .9 * Math.min(1, r1)))); } return o;
}
/** 一小团苔藓：扁扁的鼓包 */
export const moss = (x: number, y: number, z: number, r: number, h = .35, ry = 0) => { const g = new THREE.SphereGeometry(r, 11, 6, 0, Math.PI * 2, 0, Math.PI / 2), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), q = 1 + .22 * Math.sin(a * 3 + x * 9) + .1 * Math.sin(a * 5 + z * 7); p.setXYZ(i, p.getX(i) * q, p.getY(i) * h, p.getZ(i) * q); } g.computeVertexNormals(); return at(low(g, 'moss', [.92, .92, .80], { ru: 1, k: (_x, b) => .6 + .55 * Math.min(1, b / (r * h)) }), x, y, z, 0, ry); };
const flat = (g: G, col: C3) => part(g, 'white', col);
const BARK: C3 = [.98, .96, .93], DARK: C3 = [.58, .56, .54], WOOD: C3 = [.84, .84, .85];

/** 圆木：横着躺（长边沿 x）。粗细不匀、有鼓包，两头斜着锯开、看得见年轮，带一两个断枝 */
export const LOG_R = .12, LOG_L = 1.16;
export function logGeo(seed = 1, r = LOG_R, len = LOG_L, o: { wob?: number; nx?: number; nr?: number } = {}): G {
  const q = rnd12(seed * 131 + 7), W = o.wob ?? 1, nr = o.nr ?? 18, nx = o.nx ?? 12, ph = [q() * 6, q() * 6, q() * 6], kn = Array.from({ length: 3 }, () => [(q() - .5) * .8 * len, q() * 6.283, .10 + q() * .14]), tilt = [-1, 1].map(() => [(q() - .5) * .18 * W, (q() - .5) * .18 * W]);
  const rad = (a: number, x: number) => { let m = 1 + W * (.045 * Math.sin(a * 2 + ph[0] + x * 2.4) + .032 * Math.sin(a * 3 + ph[1] - x * 5) + .022 * Math.sin(a * 5 + ph[2] + x * 8) + .018 * Math.cos(x * 9 + ph[1])); for (const [kx, ka, kh] of kn) { const da = Math.atan2(Math.sin(a - ka), Math.cos(a - ka)); m += W * kh * Math.exp(-(da * da * 3 + ((x - kx) / r) ** 2 * 1.3)); } return r * m; };
  const P: number[] = [], U: number[] = [], I: number[] = [], sp = Math.min(.94, len * .78), u0 = q() * (.98 - sp);
  for (let i = 0; i <= nx; i++) { const t = i / nx, x0 = (t - .5) * len, e = Math.min(1, Math.min(t, 1 - t) * nx * .9), end = t < .5 ? 0 : 1; for (let k = 0; k <= nr; k++) { const a = k / nr * Math.PI * 2, R = rad(a, x0) * (e < .5 ? .965 : 1), y = Math.cos(a) * R, z = Math.sin(a) * R, f = Math.pow(Math.abs(t * 2 - 1), 6); P.push(x0 + (tilt[end][0] * y + tilt[end][1] * z) * f, y, z); U.push(cellU(C.bark, u0 + t * sp), cellV(C.bark, k / nr)); } }
  for (let i = 0; i < nx; i++) for (let k = 0; k < nr; k++) { const a = i * (nr + 1) + k, b = a + nr + 1; I.push(a, a + 1, b, b, a + 1, b + 1); }
  const g0 = new THREE.BufferGeometry(); g0.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g0.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g0.setIndex(I); g0.computeVertexNormals(); { const N = g0.attributes.normal as THREE.BufferAttribute; for (let i = 0; i <= nx; i++) { const a = i * (nr + 1), b = a + nr, v = new THREE.Vector3(N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)).normalize(); for (const e of [a, b]) N.setXYZ(e, v.x, v.y, v.z); } }
  const body = g0.toNonIndexed(), n = body.attributes.position.count, c = new Float32Array(n * 3), tint = .90 + q() * .18; for (let i = 0; i < n; i++) c.set([BARK[0] * tint, BARK[1] * tint, BARK[2] * tint * (.96 + q() * .02)], i * 3); body.setAttribute('color', new THREE.BufferAttribute(c, 3)); body.userData.low = true; const l: G[] = [body];
  // 断面：点和树皮的边对得上，不露缝；年轮那一格最外圈就是树皮
  for (const e of [0, 1]) { const row = e * nx * (nr + 1), ce = new THREE.Vector3(), Q: number[] = [], V: number[] = [], J: number[] = [], s = e ? 1 : -1; for (let k = 0; k < nr; k++) ce.add(new THREE.Vector3(P[(row + k) * 3], P[(row + k) * 3 + 1], P[(row + k) * 3 + 2])); ce.multiplyScalar(1 / nr); const ro = q() * 6; Q.push(ce.x, ce.y, ce.z); V.push(cellU(C.ring, .5), cellV(C.ring, .5)); for (let k = 0; k <= nr; k++) { const m = (row + k) * 3, a = k / nr * Math.PI * 2 + ro; Q.push(P[m], P[m + 1], P[m + 2]); V.push(cellU(C.ring, .5 + Math.cos(a) * .485), cellV(C.ring, .5 + Math.sin(a) * .485)); if (k) J.push(0, s > 0 ? k : k + 1, s > 0 ? k + 1 : k); }
    const f0 = new THREE.BufferGeometry(); f0.setAttribute('position', new THREE.Float32BufferAttribute(Q, 3)); f0.setAttribute('uv', new THREE.Float32BufferAttribute(V, 2)); f0.setIndex(J); f0.computeVertexNormals(); const f = f0.toNonIndexed(); f.setAttribute('color', new THREE.BufferAttribute(new Float32Array(f.attributes.position.count * 3).fill(1), 3)); f.userData.low = true; l.push(f); }
  if (r > .06) for (let k = 0; k < 2; k++) { const x = (q() - .5) * .7 * len, a = q() * 6.283, R = rad(a, x), h = r * (.30 + q() * .5), w = r * (.20 + q() * .10), b = bark(new THREE.CylinderGeometry(w * .82, w * 1.3, h, 8, 2, true), BARK, seed + k), cap = low(new THREE.CircleGeometry(w * .82, 8), 'ring', [.95, .93, .9]); at(b, 0, R + h * .42, 0); at(cap, 0, R + h * .92, 0, -Math.PI / 2); for (const z of [b, cap]) { z.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(a, 0, (q() - .5) * .5, 'XYZ'))); at(z, x, 0, 0); l.push(z); } }
  return join(l);
}
/** 方木：刨过的长方条，两头看得见方方的年轮、一道裂口 */
const beamGeo = (seed: number, a = .21, len = LOG_L, col: C3 = WOOD) => { const q = rnd12(seed * 77 + 3), l: G[] = [board(len, a, a, [col[0] * (.92 + q() * .16), col[1] * (.92 + q() * .14), col[2] * (.92 + q() * .12)], seed * 1.7 + q(), a > .1 ? .015 : .004)]; for (const e of [-1, 1]) { const f = new THREE.PlaneGeometry(a - .028 * (a > .1 ? 1 : .3), a - .028 * (a > .1 ? 1 : .3)), uv = f.attributes.uv as THREE.BufferAttribute, ox = .30 + q() * .14, oy = .30 + q() * .14, w = .40; for (let i = 0; i < uv.count; i++) uv.setXY(i, ox + (uv.getX(i) - .5) * w + .13, oy + (uv.getY(i) - .5) * w + .13); l.push(at(low(f, 'ring', [.96, .94, .92]), e * (len / 2 + .0015), 0, 0, 0, e * Math.PI / 2, 0)); } return join(l); };
/** 会动的木头：几根合成一次画。逻辑里每根还是一个普通物体（只有位置），摆好以后用 put 抄过来 */
export class Sticks {
  im: THREE.InstancedMesh; private n = 0;
  constructor(round: boolean, max: number) { const m = this.im = new THREE.InstancedMesh(round ? logGeo(1, LOG_R, LOG_L, { wob: .55 }) : beamGeo(2, .19), propMat(), max); m.castShadow = m.receiveShadow = true; m.name = round ? 'ch1x_logs' : 'ch1x_beams'; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.5, -41), 13); m.count = 0; m.visible = false; }
  begin() { this.n = 0; }
  put(o: THREE.Object3D) { if (this.n >= this.im.instanceMatrix.count) return; o.updateMatrix(); this.im.setMatrixAt(this.n++, o.matrix); }
  end(on = true) { this.im.count = this.n; this.im.visible = on && this.n > 0; if (this.im.visible) this.im.instanceMatrix.needsUpdate = true; }
}
/** 一堆木料：下三、中二、上一，参差不齐；两边有带皮的挡桩，底下垫两根横木，旁边一块牌子（圆 / 方） */
function pile(round: boolean, x: number, z: number, y: number, yaw: number) {
  const l: G[] = [], q = rnd12(round ? 91 : 57), d = round ? .252 : .222, S: { x: number; y: number; z: number; r: number }[] = [];
  for (const [i, [a, b]] of [[-1, 0], [0, 0], [1, 0], [-.5, 1], [.5, 1], [0, 2]].entries()) { const r = round ? .108 + q() * .026 : .105, len = LOG_L * (.92 + q() * .20), Y = .055 + d / 2 + b * d * (round ? .845 : 1), Z = a * d, X = (q() - .5) * (round ? .16 : .13), ry = (q() - .5) * (round ? .10 : .07); S.push({ x: X, y: Y, z: Z, r }); l.push(at(round ? logGeo(i + 11, r, len, { nr: 16, nx: 10 }) : beamGeo(i + 1, .21, len), X, Y, Z, round ? q() * 6.28 : 0, ry, 0)); }
  // 木头挨着木头的地方压暗
  l.forEach((g, i) => shade(g, (_x, py, pz) => { let k = .50 + .50 * ss(0, .22, py); S.forEach((o, j) => { if (j === i) return; const e = round ? Math.hypot(py - o.y, pz - o.z) - o.r : Math.max(Math.abs(py - o.y), Math.abs(pz - o.z)) - .105; k *= .42 + .58 * ss(-.004, .085, e); }); return k; }));
  for (const s of [-1, 1]) for (const e of [-1, 1]) { const h = .60 + q() * .10, g = bark(new THREE.CylinderGeometry(.034, .046, h, 9, 3), [.86, .82, .76], 11 + s + e * 2), c = low(new THREE.CircleGeometry(.034, 9), 'ring', [.95, .92, .88]); at(c, 0, h / 2 + .001, 0, -Math.PI / 2); for (const k of [g, c]) l.push(shade(at(k, s * .36, h / 2 - .02, e * (d * 1.5 + .055), e * .06, q(), s * .02), (_x, b) => .5 + .5 * ss(0, .25, b))); }
  for (const s of [-1, 1]) l.push(shade(logGeo(5 + s, .042, d * 3.9, { nr: 9, nx: 5 }).applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI / 2)).translate(s * .33, .025, 0), () => .62));
  if (round) l.push(moss(-.28, S[5].y + .098, .01, .085, .35), moss(.20, S[4].y + .10, S[4].z + .03, .070, .35)); l.push(moss(.56, -.01, d * 1.95, .13, .3), moss(-.62, -.01, -d * 1.3, .12, .3));
  // 牌子：带皮的木桩，一块厚木板用绳子捆着，画着圆或者方
  const sz = d * 1.5 + .20, sx = .74; l.push(shade(at(bark(new THREE.CylinderGeometry(.030, .042, .86, 9, 4), [.90, .86, .80], 4), sx, .41, sz, 0, 0, .03), (_x, b) => .5 + .5 * ss(0, .3, b)), at(board(.42, .33, .045, [.86, .85, .84], 5, .014), sx, .87, sz + .037, 0, 0, -.03));
  for (const e of [.765, .965]) l.push(cord([[sx - .038, e, sz - .034], [sx + .038, e + .006, sz - .034], [sx + .050, e + .004, sz + .020], [sx + .036, e, sz + .070], [sx - .036, e - .004, sz + .070], [sx - .050, e, sz + .020]], .0095, { closed: true, seg: 20 }));
  if (round) l.push(at(low(new THREE.CircleGeometry(.112, 24), 'ring', [1.05, 1.02, .98]), sx, .865, sz + .0625, 0, 0, -.03)); else for (const [w, c, o] of [[.200, [.26, .15, .08], 0], [.166, [.88, .66, .40], .0012], [.104, [.50, .31, .16], .0024], [.074, [.88, .66, .40], .0036]] as [number, C3, number][]) l.push(at(flat(new THREE.PlaneGeometry(w, w), c), sx, .865, sz + .0625 + o, 0, 0, -.03));
  return at(join(l), x, y, z, 0, yaw, 0);
}
/** 实验的小木桌：厚木板桌面；桌上一块捆着绳子的小石块、一根橡皮筋、一把木尺、一只浅木盘，盘里三根小圆木、三根小方木 */
function table(x: number, z: number, y: number, yaw: number) {
  const l: G[] = [], T = .60; for (let k = 0; k < 4; k++) l.push(at(board(1.24 + ((k * 7) % 3) * .012 - .012, .052, .157, k % 2 ? [.80, .80, .81] : [.88, .87, .87], k * 1.3 + 2, .009), ((k * 5) % 3 - 1) * .006, T + (k % 2) * .002, -.243 + k * .162, 0, 0, 0));
  for (const a of [-1, 1]) { l.push(at(board(.09, .035, .60, [.62, .61, .60], a + 21, .008), a * .46, T - .044, 0)); for (const b of [-1, 1]) l.push(shade(at(board(.074, T, .074, [.70, .69, .68], a + b * 2 + 5, .010), a * .53, T / 2, b * .25, b * .05, 0, -a * .05), (_x, q) => (.55 + .45 * ss(0, .22, q)) * (1 - .35 * ss(.46, .58, q)))); }
  l.push(at(board(1.06, .052, .046, [.66, .65, .64], 7, .008), 0, .24, .23), at(board(1.06, .052, .046, [.66, .65, .64], 8, .008), 0, .24, -.23));
  const top = T + .028;
  // 小石块：六个面都不太平、棱角磨圆；绳子绕着它走，打一个结
  const HX = .118, HY = .088, HZ = .104, st = new THREE.BoxGeometry(2, 2, 2, 8, 7, 8), sq = (v: number) => Math.sign(v) * Math.pow(Math.abs(v), .92), sp = st.attributes.position as THREE.BufferAttribute; for (let i = 0; i < sp.count; i++) { const v = [sp.getX(i), sp.getY(i), sp.getZ(i)].map(sq), m = Math.pow(v.reduce((t, c) => t + Math.pow(Math.abs(c), 7), 0), 1 / 7), n = 1 + .030 * Math.sin(v[0] * 4 + v[1] * 3) + .026 * Math.sin(v[2] * 5 - v[1] * 4 + 1); sp.setXYZ(i, v[0] / m * HX * n, v[1] / m * HY * n, v[2] / m * HZ * n); }
  { const e = new Map<string, number[]>(), kf = (i: number) => [sp.getX(i), sp.getY(i), sp.getZ(i)].map((c) => c.toFixed(4)).join(); st.computeVertexNormals(); const N = st.attributes.normal as THREE.BufferAttribute; for (let i = 0; i < sp.count; i++) { const v = e.get(kf(i)) ?? [0, 0, 0]; v[0] += N.getX(i); v[1] += N.getY(i); v[2] += N.getZ(i); e.set(kf(i), v); } for (let i = 0; i < sp.count; i++) { const v = e.get(kf(i))!, h = Math.hypot(...v); N.setXYZ(i, v[0] / h, v[1] / h, v[2] / h); } }
  const sx = -.20, sy = top + HY, sz = .0, R = (g: G) => at(g, sx, sy, sz, 0, .16, 0); l.push(R(low(st, 'stone', [.98, .94, .84], { ru: .52, rv: .9, k: (_a, b) => .55 + .45 * ss(-HY, -HY * .3, b) })));
  const loop = (f: (a: number, b: number) => P3, w: number, h: number) => Array.from({ length: 16 }, (_, i) => { const a = i / 16 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), m = Math.pow(Math.pow(Math.abs(c), 7) + Math.pow(Math.abs(s), 7), 1 / 7); return f(c / m * (w + .007), s / m * (h + .007)); });
  for (const q of [-.052, .052]) l.push(R(cord(loop((a, b) => [q + .004 * Math.sin(b * 30), b, a], HZ, HY), .0105, { closed: true, seg: 40, R: 6 }))); l.push(R(cord(loop((a, b) => [a, .012 + .004 * Math.sin(a * 25), b], HX, HZ), .0105, { closed: true, seg: 44, R: 6 })), R(cord([[-.075, .010, -HZ - .012], [-.060, .030, -HZ - .022], [-.038, .012, -HZ - .026], [-.056, -.008, -HZ - .022], [-.040, -.030, -HZ - .014]], .0100, { seg: 14, R: 6 })));
  l.push(R(at(flat(new THREE.TorusGeometry(.017, .0048, 6, 14), [.16, .16, .17]), HX + .014, .012, 0, 0, 0, 0)), R(flat(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(([[HX + .026, .012, 0], [HX + .09, -.045, .020], [HX + .18, -HY + .006, .028], [HX + .25, -HY + .006, 0], [HX + .18, -HY + .006, -.026], [HX + .09, -.045, -.018]] as P3[]).map((q) => new THREE.Vector3(...q)), true), 36, .0060, 6, true), [.74, .20, .08])));
  // 木尺：浅色的新木头，长短刻度
  l.push(at(board(.70, .012, .060, [1.28, 1.34, 1.32], 9, .003), -.08, top + .006, -.245, 0, .03)); for (let k = 0; k <= 20; k++) { const u = -.335 + k * .0335, h = k % 5 ? .020 : .040; l.push(at(at(flat(new THREE.PlaneGeometry(.0048, h), [.05, .03, .02]), u, 0, -.030 + h / 2 + .002, -Math.PI / 2), -.08, top + .0128, -.245, 0, .03)); }
  // 浅木盘：左边圆木，右边方木，中间一道隔板
  const tx = .37, tz = .02, tw = .40, td = .27, TC: C3 = [.50, .48, .46], tr = (g: G, a: number, b: number, c: number, ry = 0) => l.push(at(at(g, a, b, c, 0, ry, 0), tx, top, tz, 0, -.07, 0)); tr(board(tw, .012, td, TC, 13, .003), 0, .006, 0); for (const e of [-1, 1]) { tr(board(tw + .02, .040, .014, [.62, .60, .57], 14 + e, .003), 0, .020, e * td / 2); tr(board(.014, .040, td, [.62, .60, .57], 17 + e, .003), e * tw / 2, .020, 0); } tr(board(.010, .030, td - .01, [.62, .60, .57], 19, .002), 0, .021, 0);
  for (let k = 0; k < 3; k++) { const c = k === 2 ? 0 : k - .5; tr(shade(logGeo(k + 31, .0285, .215, { nr: 11, nx: 4, wob: .7 }).applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI / 2)), () => (k === 2 ? 1.08 : .88)), -.10 + c * .066, .041 + (k === 2 ? .050 : 0), .004 * k, .03 * k); tr(shade(beamGeo(k + 6, .050, .215, [.98, .97, .95]).applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI / 2)), () => (k === 2 ? 1.06 : .9)), .10 + c * .062, .038 + (k === 2 ? .052 : 0), -.004 * k, -.04 * k); }
  for (const [a, b] of [[.56, .28], [-.56, .28], [.56, -.28], [-.56, -.28]]) l.push(moss(a * 1.02, -.01, b * 1.02, .065 + (a + b) * .01, .3)); return at(join(l), x, y, z, 0, yaw, 0);
}
/** 桥头不动的几样合成一件：两堆木料、实验桌 */
export function yard(o: { round: [number, number]; square: [number, number]; table: [number, number]; y: number }) { return mesh(join([pile(true, ...o.round, o.y, -.30), pile(false, ...o.square, o.y, -.42), table(...o.table, o.y, Math.PI + .12)]), 'yard'); }

/** 望远镜：石座、三条木腿、铜镜筒（朝 -z）；lid = 能推开的石盖 */
export function scope() {
  const l: G[] = [], gold: C3 = [1.12, .66, .20], H = 1.02; l.push(rock(.47, .41, .16, 28, 1.7, [.62, .61, .59]));
  for (let k = 0; k < 3; k++) { const a = k * Math.PI * 2 / 3 + .5, b = new THREE.Vector3(Math.sin(a) * .34, .14, Math.cos(a) * .34), t = new THREE.Vector3(Math.sin(a) * .05, H, Math.cos(a) * .05), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), t.clone().sub(b).normalize()), L = t.distanceTo(b), mm = new THREE.Matrix4().compose(b.clone().add(t).multiplyScalar(.5), q, new THREE.Vector3(1, 1, 1)); l.push(board(.058, L, .046, [.72, .66, .60], k + 1, .008).applyMatrix4(mm), at(part(new THREE.CylinderGeometry(.036, .024, .10, 10), 'iron', gold), 0, -L / 2 + .035, 0).applyMatrix4(mm), at(part(new THREE.CylinderGeometry(.043, .043, .035, 10), 'iron', gold), 0, L * .08, 0).applyMatrix4(mm), at(board(.026, .026, .20, [.60, .56, .52], k + 5, .004), Math.sin(a) * .10, H * .60, Math.cos(a) * .10, 0, a)); }
  l.push(at(part(new THREE.CylinderGeometry(.085, .085, .10, 16), 'iron', gold), 0, H + .02, 0));
  const tube: G[] = [part(new THREE.CylinderGeometry(.095, .080, .58, 20, 1, true), 'iron', [.86, .38, .17]), at(part(new THREE.CylinderGeometry(.062, .062, .34, 16, 1, true), 'iron', gold), 0, -.42, 0), at(low(new THREE.CylinderGeometry(.0982, .0940, .16, 20, 1, true), 'bark', [.62, .44, .34], { ru: .5, rv: .25 }), 0, .13, 0)];
  for (const [y, r] of [[.28, .105], [.215, .0985], [.045, .095], [-.27, .092], [-.57, .070]] as const) tube.push(at(part(new THREE.TorusGeometry(r, .013, 8, 22), 'iron', gold), 0, y, 0, Math.PI / 2)); tube.push(at(flat(new THREE.CircleGeometry(.092, 18), [.30, .52, .62]), 0, .275, 0, -Math.PI / 2), at(flat(new THREE.CircleGeometry(.058, 16), [.05, .06, .07]), 0, -.588, 0, Math.PI / 2));
  l.push(at(join(tube), 0, H + .15, -.02, -Math.PI / 2 + .10, 0, 0));
  const g = new THREE.Group(); g.name = 'ch1x_scope'; const lid = mesh(at(rock(.33, .30, .075, 24, 4.1, [.74, .73, .70]), 0, .158, 0), 'scope_lid'); g.add(mesh(join(l), 'scope_body'), lid); return { g, lid };
}

/** 鸟窝：一圈圈弯枝编的碗，架在从树干伸过来的一根枝上。原点在窝口中心 */
export function nest(trunk: THREE.Vector3) {
  const l: G[] = [], rnd = rnd12(5), TW: C3[] = [[1.25, 1.08, .84], [.98, .80, .60], [1.42, 1.28, 1.02], [.74, .60, .46]];
  { const bowl = new THREE.SphereGeometry(.172, 16, 7, 0, Math.PI * 2, Math.PI * .5, Math.PI * .5); bowl.scale(1, .66, 1); l.push(low(bowl, 'bark', [.50, .40, .30], { ru: 1, k: (_x, y) => .5 + .5 * Math.min(1, (y + .11) / .10) })); }
  for (let j = 0; j < 4; j++) { const n = 10, y0 = [-.088, -.056, -.022, .008][j], R = [.142, .170, .186, .184][j]; for (let i = 0; i < n; i++) { const a = (i + j * .37 + rnd() * .4) / n * Math.PI * 2, w = 1.15 + rnd() * .55, up = (rnd() - .4) * .035, P = [0, .5, 1].map((t) => { const b = a + (t - .5) * w, q = R + (t === .5 ? .004 : .002 + rnd() * .022); return new THREE.Vector3(Math.cos(b) * q, y0 + up * (t - .5) * 2 + rnd() * .012, Math.sin(b) * q); }); l.push(low(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 5, .0080 + rnd() * .0050, 5), 'wood', TW[(i + j) % 4], { ru: .22, rv: .06, u0: rnd(), v0: rnd() * .9 })); } }
  for (let k = 0; k < 10; k++) { const a = k * .66 + rnd() * .3, b = new THREE.Vector3(Math.cos(a) * .17, -.02, Math.sin(a) * .17), e = new THREE.Vector3(Math.cos(a + .5) * (.22 + rnd() * .05), .012 + rnd() * .045, Math.sin(a + .5) * (.22 + rnd() * .05)); l.push(low(new THREE.TubeGeometry(new THREE.LineCurve3(b, e), 1, .0052, 5), 'wood', TW[k % 4], { ru: .1, rv: .05, u0: rnd() })); }
  l.push(moss(0, -.062, 0, .135, .22), moss(.05, -.05, .04, .06, .5), moss(-.05, -.052, -.06, .05, .4)); for (const [a, c] of [[.6, [.20, .42, .62]], [3.4, [.26, .48, .60]]] as [number, C3][]) { const f = new THREE.PlaneGeometry(.034, .13, 2, 6), p = f.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const v = p.getY(i) / .13 + .5; p.setX(i, p.getX(i) * Math.sin(Math.PI * Math.min(1, .12 + v * .95)) ); p.setZ(i, Math.abs(p.getX(i)) * -.4 + .035 * v * v); } f.computeVertexNormals(); l.push(at(flat(f, c), Math.cos(a) * .15, .045, Math.sin(a) * .15, -.55, a, .7)); }
  const t = trunk, limb = (Q: THREE.Vector3[], r0: number, r1: number, sd: number, ru: number) => { const T = 20, R = 10, cv = new THREE.CatmullRomCurve3(Q), g = new THREE.TubeGeometry(cv, T, 1, R), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i <= T; i++) { const o = cv.getPointAt(i / T), u = i / T, rr = (r0 + (r1 - r0) * Math.pow(u, .7) + .034 * Math.exp(-((u - .03) ** 2) * 120)) * (1 + .07 * Math.sin(u * 17 + sd)); for (let k = 0; k <= R; k++) { const n = i * (R + 1) + k; p.setXYZ(n, o.x + (p.getX(n) - o.x) * rr, o.y + (p.getY(n) - o.y) * rr, o.z + (p.getZ(n) - o.z) * rr); } } g.computeVertexNormals(); const e = cv.getPointAt(1), d = cv.getTangentAt(1), cap = new THREE.CircleGeometry(r1 * .98, R); cap.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), d)); cap.translate(e.x, e.y, e.z); l.push(low(g, 'bark', [.92, .80, .70], { ru, rv: .5, u0: sd * .3 }), low(cap, 'ring', [.95, .9, .84])); };
  const D = new THREE.Vector3(t.x, 0, t.z), S = new THREE.Vector3(-t.z, 0, t.x).normalize(), at3 = (u: number, y: number, v = 0) => D.clone().multiplyScalar(u).addScaledVector(S, v).setY(y);
  limb([at3(1.06, -.47), at3(.86, -.35), at3(.52, -.215, .02), at3(.10, -.178, .01), at3(-.34, -.150, -.02), at3(-.72, -.06, -.05)], .098, .026, 2, .95); limb([at3(.34, -.20, .02), at3(.12, -.165, .10), at3(-.06, -.10, .22), at3(-.16, .03, .34)], .034, .014, 4, .4);
  return mesh(join(l), 'nest');
}
/** 大松果：一层层鳞片。中心在原点，竖着，高约 0.24 */
export function cone() {
  const l: G[] = [], core = new THREE.SphereGeometry(.062, 10, 8); core.scale(1, 1.62, 1); l.push(flat(core, [.12, .06, .03]));
  for (let j = 0; j < 7; j++) { const v = j / 6, y = -.085 + v * .165, r = .066 * Math.sqrt(Math.max(.06, 1 - ((v - .36) / .72) ** 2)), n = 9 - Math.round(v * 3); for (let i = 0; i < n; i++) { const a = (i + (j % 2) * .5) / n * Math.PI * 2, g = new THREE.ConeGeometry(.026 - v * .007, .050, 4); g.scale(1, 1, .5); l.push(flat(g, j % 2 ? [.27, .13, .055] : [.36, .185, .08]).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r), new THREE.Quaternion().setFromEuler(new THREE.Euler(1.02 - v * .55, a, 0, 'YXZ')), new THREE.Vector3(1, 1, 1)))); } }
  return mesh(join(l), 'cone', false);
}
/** 古树树干朝着洞口这一面的起伏（洞口自己的坐标，x 从 -0.9 起每 0.15 米一格，y 从 0 起每 0.15 米一行）：在游戏里对着树干打点量出来的。树的模型换了要重量 */
const TRUNK_Z = [[-.595, -.368, .59, .426, .262, .07, -.119, -.191, -.229, -.198, -.171, -.157, -.142], [-.605, -.4, .206, .325, .192, .029, -.132, -.203, -.238, -.224, -.213, -.216, -.23], [-.621, -.43, .002, .245, .133, .003, -.143, -.213, -.25, -.247, -.26, -.269, -.29], [-.647, -.459, -.103, .157, .065, -.038, -.154, -.222, -.26, -.267, -.294, -.33, -.38], [-.662, -.483, -.197, .074, .035, -.055, -.165, -.231, -.272, -.286, -.334, -.38, -.44], [-.701, -.507, -.245, -.034, -.015, -.086, -.176, -.241, -.281, -.308, -.374, -.43, -.50], [-.732, -.53, -.285, -.084, -.05, -.103, -.186, -.25, -.294, -.333, -.4, -.47, -.55]];
const trunkZ = (x: number, y: number) => { const u = Math.max(0, Math.min(11.999, (x + .9) / .15)), v = Math.max(0, Math.min(5.999, y / .15)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, T = TRUNK_Z; return (T[j][i] * (1 - a) + T[j][i + 1] * a) * (1 - b) + (T[j + 1][i] * (1 - a) + T[j + 1][i + 1] * a) * b; };
/** 大树根下的洞：贴着树干的黑洞口。洞口朝 +z。周围的树根见 holeRoots */
const HX0 = .10;
export function hole() {
  const W = .335, H = .47, N = 30, P: number[] = [], I: number[] = [], z0 = trunkZ(HX0, .2), Zs: number[] = [];
  for (let k = 0; k <= N; k++) { const a = Math.PI * (1.10 - 1.20 * k / N); for (const q of [1.10, .72, .36, 0]) { const x = HX0 + .005 + Math.cos(a) * W * q, y = Math.sin(a) * H * q, e = .05, yy = Math.max(0, y), z = Math.max(trunkZ(x, yy), trunkZ(x - e, yy), trunkZ(x + e, yy), trunkZ(x, yy + e), trunkZ(x, Math.max(0, yy - e))); Zs.push(z); P.push(x, y - .03, Math.min(z, trunkZ(HX0 - .27, yy) + .03) + .012); } if (k < N) for (let n = 0; n < 3; n++) { const b = k * 4 + n; I.push(b, b + 1, b + 4, b + 4, b + 1, b + 5); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
  const m = new THREE.ShaderMaterial({ uniforms: { map: { value: propMat().map } }, vertexShader: 'varying vec3 vP, vD; void main(){ vP = position; vD = position - (inverse(modelMatrix) * vec4(cameraPosition, 1.)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 vP, vD; uniform sampler2D map; void main(){ vec3 c = vec3(${(HX0 + .02).toFixed(3)}, .06, ${(z0 - .20).toFixed(3)}), R = vec3(.44, .54, .46), o = (vP - c) / R, d = normalize(vD) / R; float A = dot(d, d), B = dot(o, d), C = dot(o, o) - 1., t = (-B + sqrt(max(0., B * B - A * C))) / A; vec3 h = vP + normalize(vD) * t; float fl = step(h.y, -.03); if (h.y < -.03) { float s = (-.03 - vP.y) / min(-.001, normalize(vD).y); h = vP + normalize(vD) * max(0., s); }
 float dp = clamp((vP.z - h.z) / .60, 0., 1.), an = atan(h.x - c.x, h.z - c.z); vec2 u = vec2(.5 + .5 * fract(h.y * 1.1 + .1), .5 + .5 * fract(an * .55)); if (fl > .5) u = vec2(.76, .51) + fract(h.xz * .9) * vec2(.23, .23); vec3 b = textureGrad(map, u, vec2(.002, 0.), vec2(0., .002)).rgb; float gr = .5 + .5 * sin(an * 34. + sin(h.y * 7. + an * 3.) * 1.3), g2 = .5 + .5 * sin(an * 11. + h.y * 2.2); vec3 col = mix(mix(vec3(.105, .062, .034), vec3(.235, .150, .088), gr * .45 + g2 * .55) * (.80 + .4 * b.g), vec3(.055, .038, .022) * (.35 + 1.6 * b.g), fl); col *= mix(1.7, .30, smoothstep(0., .85, dp)) * mix(1., .50, smoothstep(.10, .45, h.y)) * (1. - .92 * smoothstep(.80, 1., dot(o, o))); gl_FragColor = vec4(col, 1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }); const o = new THREE.Mesh(g, m); o.name = 'ch1x_hole'; return o;
}
/** 洞口的树根：用古树自己的树皮（同一份材质、同一张图），贴着树干鼓出来，和树干接的地方连法线也过渡，看着是树自己长的。elder = 场景里古树的网格 */
export function holeRoots(elder: THREE.InstancedMesh, at4: THREE.Matrix4) {
  const E = elder.geometry, ep = E.attributes.position, eu = E.attributes.uv, en = E.attributes.normal as THREE.BufferAttribute, ec = E.attributes.vcol as THREE.BufferAttribute; let u0 = 1, u1 = 0, nw = 0, c2 = 0, c3 = 0, c1 = 0, v0 = 1, y0 = 9, v1 = 0, y1 = -9;
  for (let i = 0; i < ep.count; i++) { const y = ep.getY(i); if (y < -.05 || y > 2.2 || Math.hypot(ep.getX(i), ep.getZ(i)) > 1.7) continue; const u = eu.getX(i), v = eu.getY(i); u0 = Math.min(u0, u); u1 = Math.max(u1, u); if (y < y0) { y0 = y; v0 = v; nw = en.itemSize > 3 ? en.getW(i) : 0; c1 = ec.getY(i); c2 = ec.getZ(i); c3 = ec.getW(i); } if (y > y1) { y1 = y; v1 = v; } }
  const dv = (v1 - v0) / Math.max(.1, y1 - y0), P: number[] = [], N: number[] = [], U: number[] = [], V: number[] = [], I: number[] = [], tn = (x: number, y: number) => new THREE.Vector3(-(trunkZ(x + .04, y) - trunkZ(x - .04, y)) / .08, -(trunkZ(x, y + .05) - trunkZ(x, y - .05)) / .10, 1).normalize();
  const root = (Q: P3[], R0: (t: number) => number, sd: number, T: number, uu: number) => { const R = 14, cv = new THREE.CatmullRomCurve3(Q.map((q) => new THREE.Vector3(...q))), F = cv.computeFrenetFrames(T, false), L = cv.getLength(), base = P.length / 3; for (let i = 0; i <= T; i++) { const o = cv.getPointAt(i / T), t = i / T, rr = R0(t) * (1 + .06 * Math.sin(t * 13 + sd)); for (let k = 0; k <= R; k++) { const a = k / R * Math.PI * 2, d = F.normals[i].clone().multiplyScalar(Math.cos(a)).addScaledVector(F.binormals[i], Math.sin(a)), q = rr * (1 + .08 * Math.sin(a * 3 + t * 5 + sd)), x = o.x + d.x * q, y = o.y + d.y * q, z = o.z + d.z * q, h = z - trunkZ(x, Math.max(0, y)), m = ss(-.01, rr * .85, h), n = d.lerp(tn(x, Math.max(.05, y)), 1 - m).normalize(); P.push(x, y, z); N.push(n.x, n.y, n.z, nw); U.push(u0 + (u1 - u0) * (((uu + k / R * .42) % 1)), v0 + dv * (t * L + sd * .13)); V.push(Math.min(1, (.42 + .50 * m) * (.55 + .45 * ss(-.05, .30, y))), c1, c2, c3); } } for (let i = 0; i < T; i++) for (let k = 0; k < R; k++) { const a = base + i * (R + 1) + k, b = a + R + 1; I.push(a, a + 1, b, b, a + 1, b + 1); } };
  const on = (x: number, y: number, d = 0): P3 => [x, y, trunkZ(x, Math.max(0, y)) + d], X = HX0;
  // 一整圈合抱的根：上面细、贴着树干，两头越来越粗，钻进土里；另外几条从它身上分出去
  root([[X - .72, -.75, trunkZ(X - .42, 0) + .16], [X - .56, -.28, trunkZ(X - .42, 0) + .09], on(X - .43, .02, .045), on(X - .385, .21, .030), on(X - .28, .405, .022), on(X - .05, .53, .022), on(X + .20, .48, .022), on(X + .36, .28, .032), on(X + .45, .04, .05), [X + .60, -.28, trunkZ(X + .42, 0) + .14], [X + .76, -.75, trunkZ(X + .42, 0) + .24]], (t) => { const e = Math.abs(t * 2 - 1); return .066 + .080 * Math.pow(e, 2.2) - .09 * ss(.80, 1, e); }, 1, 56, .02);
  root([on(X - .02, 1.02, -.10), on(X + .02, .82, -.05), on(X - .04, .64, -.02), on(X - .20, .50, -.02)], (t) => .030 + .050 * t, 2, 16, .30); root([on(X + .30, 1.02, -.10), on(X + .34, .76, -.03), on(X + .40, .50, .015), on(X + .49, .24, .04), on(X + .60, .02, .07), [X + .72, -.32, trunkZ(X + .5, 0) + .18], [X + .86, -.75, trunkZ(X + .5, 0) + .30]], (t) => .034 + .11 * t - .09 * ss(.6, 1, t), 4, 30, .46);
  root([on(X + .40, .20, .0), on(X + .60, .05, .02), [X + .88, -.04, trunkZ(.9, 0) + .06], [X + 1.16, -.20, trunkZ(.9, 0) + .10]], (t) => .115 - .055 * t, 3, 18, .10); root([on(X + .42, .04, .06), [X + .52, -.10, trunkZ(X + .4, 0) + .26], [X + .60, -.55, trunkZ(X + .4, 0) + .46]], (t) => .080 - .05 * t, 5, 14, .52); root([on(X - .42, .06, .04), [X - .56, -.10, trunkZ(X - .42, 0) + .22], [X - .66, -.55, trunkZ(X - .42, 0) + .42]], (t) => .085 - .055 * t, 6, 14, .22);
  const g = new THREE.BufferGeometry(), like = (src: THREE.BufferAttribute, data: number[], n: number) => { const A = src.array as Float32Array, T = A.constructor as new (n: number) => Float32Array, out = new THREE.BufferAttribute(new T(data.length), n, src.normalized); for (let i = 0; i < data.length / n; i++) for (let k = 0; k < n; k++) out.setComponent(i, k, data[i * n + k]); return out; };
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); if (en.itemSize > 3) g.setAttribute('normal', like(en, N, 4)); else g.setAttribute('normal', new THREE.Float32BufferAttribute(N.filter((_, i) => i % 4 < 3), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('vcol', like(ec, V, 4)); g.setIndex(I);
  const im = new THREE.InstancedMesh(g, elder.material, 1); im.name = 'ch1x_roots'; im.setMatrixAt(0, at4); im.receiveShadow = true; im.computeBoundingSphere(); return im;
}

/** 岛之碎片：和第三、四章同一块水晶。这里是大白天，颜色深一点、个头大一点，不然混在草里看不见 */
export function shard() {
  const cm = new THREE.MeshStandardMaterial({ color: 0x2fd0cf, emissive: 0x0fb4c4, emissiveIntensity: .75, roughness: .25, metalness: .1, flatShading: true }), geo = new THREE.OctahedronGeometry(.26, 0), a = geo.clone().scale(.8, 1.45, .42), b = geo.clone().scale(.4, .75, .24).applyMatrix4(new THREE.Matrix4().makeRotationZ(-.5)).translate(.22, -.13, .05);
  const o = new THREE.Group(), r = new THREE.Mesh(new THREE.TorusGeometry(.44, .022, 6, 32), new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, opacity: .9 })), m = new THREE.Mesh(mergeGeometries([a, b])!, cm); r.rotation.x = 1.25; m.name = 'ch1x_shard'; o.add(m, r); o.visible = false; return o;
}
/** 地上的提示：圆木该放在哪（一条黄色的长圆片） */
export function slotMark() {
  const w = LOG_L + .16, h = .46, N = 12, P: number[] = [], C: number[] = [], I: number[] = [], O: [number, number][] = []; for (const e of [1, -1]) for (let k = 0; k <= N; k++) { const a = (-.5 + k / N) * Math.PI; O.push([e * ((w - h) / 2 + Math.cos(a)), e * Math.sin(a)]); }
  const K: [number, number][] = [[1, 0], [.93, .85], [.82, .75], [.70, .14], [0, .10]]; O.forEach(([x, z], i) => { const e = i <= N ? 1 : -1, cx = e * (w - h) / 2, dx = x - cx; K.forEach(([q, al]) => { P.push(cx * (q === 0 ? 0 : 1) + dx * q * h / 2, 0, z * q * h / 2); C.push(1.5, 1.02, .22, al); }); const b = i * 5, d = ((i + 1) % O.length) * 5; for (let n = 0; n < 4; n++) I.push(b + n, d + n, b + n + 1, b + n + 1, d + n, d + n + 1); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 1, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = 7; m.name = 'ch1x_slot'; m.visible = false; return m;
}
/** 拐弯时画在地上的箭头：石头会往哪走。turn = 一共转多少弧度（往右为正） */
export function arrow(turn: number, len: number) {
  const N = 14, P: number[] = [], I: number[] = []; let x = 0, z = 0, a = 0; const ds = len / N, put = (w: number) => { P.push(x - Math.cos(a) * w, 0, z + Math.sin(a) * w, x + Math.cos(a) * w, 0, z - Math.sin(a) * w); };
  for (let i = 0; i <= N; i++) { put(.10); if (i < N) { a -= turn / N / 2; x += Math.sin(a) * ds; z += Math.cos(a) * ds; a -= turn / N / 2; const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const b = P.length / 3; put(.27); x += Math.sin(a) * .38; z += Math.cos(a) * .38; P.push(x, 0, z); I.push(b, b + 1, b + 2); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffd45a, transparent: true, opacity: .85, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = 7; m.name = 'ch1x_arrow'; m.visible = false; return m;
}
