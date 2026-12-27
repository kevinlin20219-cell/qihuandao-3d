// 第一章新内容的小道具：圆木、方木、两堆木料、实验桌、望远镜、鸟窝、松果、树根洞、岛之碎片。
// 和桥头木盒同一种做法、同一张木纹图（ch1_bench.ts）：每件合成一个网格，整套只用一份材质，省绘制次数。
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { at, part, plank, woodTex, type C3 } from './ch1_bench';

let M: THREE.MeshLambertMaterial | null = null;
/** 贴图：上半张是木盒那张木纹（ch1_bench），下半张左边树皮、右边上石头、右边下年轮和干苔 */
function atlas() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!, wood = woodTex(); g.drawImage(wood.image as HTMLCanvasElement, 0, 0); wood.dispose(); let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.save(); g.beginPath(); g.rect(0, 256, 256, 256); g.clip(); g.fillStyle = '#8a6a4c'; g.fillRect(0, 256, 256, 256);
  for (let i = 0; i < 26; i++) { g.fillStyle = r() < .5 ? 'rgba(150,120,88,.30)' : 'rgba(92,66,44,.30)'; g.beginPath(); g.ellipse(r() * 256, 256 + r() * 256, 20 + r() * 34, 8 + r() * 14, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 95; i++) { const x = r() * 290 - 30, y = 256 + r() * 256, l = 30 + r() * 90, w = 2 + r() * 5, b = (r() - .5) * 14; for (const [dy, col] of [[2.4, 'rgba(204,170,128,.50)'], [0, 'rgba(48,30,18,.72)']] as [number, string][]) { g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y + dy); g.quadraticCurveTo(x + l / 2, y + dy + b, x + l, y + dy + b * .4); g.stroke(); } }
  for (let i = 0; i < 12; i++) { g.fillStyle = `rgba(${108 + r() * 30},${132 + r() * 24},52,.34)`; g.beginPath(); g.ellipse(r() * 256, 256 + r() * 256, 8 + r() * 20, 4 + r() * 8, 0, 0, 7); g.fill(); } g.restore();
  g.save(); g.beginPath(); g.rect(256, 256, 256, 128); g.clip(); g.fillStyle = '#c9c4b8'; g.fillRect(256, 256, 256, 128); for (let i = 0; i < 70; i++) { const d = r() < .5; g.fillStyle = d ? 'rgba(128,122,112,.20)' : 'rgba(244,238,222,.24)'; g.beginPath(); g.ellipse(256 + r() * 256, 256 + r() * 128, 5 + r() * 24, 3 + r() * 13, r() * 3, 0, 7); g.fill(); }
  for (let i = 0; i < 260; i++) { g.fillStyle = r() < .6 ? 'rgba(84,78,70,.42)' : 'rgba(255,250,236,.5)'; g.fillRect(256 + r() * 256, 256 + r() * 128, 1 + r() * 2.4, 1 + r() * 2); } for (let i = 0; i < 5; i++) { let x = 256 + r() * 240, y = 256 + r() * 120; g.strokeStyle = 'rgba(82,74,64,.55)'; g.lineWidth = 1.6; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) g.lineTo(x += 6 + r() * 12, y += (r() - .5) * 18); g.stroke(); } g.restore();
  g.save(); g.beginPath(); g.rect(256, 384, 128, 128); g.clip(); g.fillStyle = '#6b4a30'; g.fillRect(256, 384, 128, 128); const ring = (R: number, col: string) => { g.fillStyle = col; g.beginPath(); for (let k = 0; k <= 40; k++) { const a = k / 40 * Math.PI * 2, q = R * (1 + .035 * Math.sin(a * 3 + 1) + .02 * Math.sin(a * 5)); g.lineTo(320 + Math.cos(a) * q, 448 + Math.sin(a) * q); } g.fill(); };
  ring(58, '#4e3420'); ring(53, '#e6bb80'); for (let k = 0; k < 9; k++) { ring(49 - k * 5.2, k % 2 ? '#e9c088' : '#d49f60'); ring(46.5 - k * 5.2, '#e8be86'); } ring(5, '#a8713c'); g.strokeStyle = 'rgba(110,68,32,.75)'; for (const [a, q] of [[.5, 34], [1.9, 40], [3.3, 30], [4.4, 38], [5.5, 41]]) { g.lineWidth = 1.8; g.beginPath(); g.moveTo(320 + Math.cos(a) * q, 448 + Math.sin(a) * q); g.lineTo(320 + Math.cos(a + .04) * 51, 448 + Math.sin(a + .04) * 51); g.stroke(); } g.restore();
  g.save(); g.beginPath(); g.rect(384, 384, 128, 128); g.clip(); g.fillStyle = '#6f8a34'; g.fillRect(384, 384, 128, 128); for (let i = 0; i < 700; i++) { g.strokeStyle = ['rgba(160,186,84,.6)', 'rgba(70,96,32,.6)', 'rgba(122,150,58,.7)'][i % 3]; g.lineWidth = 1.4; const x = 384 + r() * 128, y = 384 + r() * 128; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * 7, y - 3 - r() * 6); g.stroke(); } g.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
/** 整套道具共用的材质 */
export function propMat() {
  if (M) return M; M = new THREE.MeshLambertMaterial({ map: atlas(), vertexColors: true, side: THREE.DoubleSide });
  M.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * .20;'); }; return M;
}
type G = THREE.BufferGeometry;
/** ch1_bench 的木板、绳子、铁件 uv 是按旧图算的，合并时搬到上半张；下半张的件带 low 记号 */
const fix = (g: G) => { if (!g.userData.low) { const u = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setY(i, .5 + Math.max(0, Math.min(1, u.getY(i))) * .5); g.userData.low = true; } return g; };
export const join = (l: G[]) => { const g = mergeGeometries(l.map(fix))!; l.forEach((q) => q.dispose()); g.userData = { low: true }; return g; };
const mesh = (g: G, name: string, shadow = true) => { const m = new THREE.Mesh(g, propMat()); m.name = 'ch1x_' + name; m.castShadow = m.receiveShadow = shadow; return m; };
/** 贴下半张：u、v（0–1）放进 [x0,x1,y0,y1] 这一格；ru、rv 重复几次（来回折，不出接缝）；k = 每个点的明暗 */
const CELL = { bark: [.004, .496, .004, .496], stone: [.504, .996, .254, .496], ring: [.504, .746, .004, .246], moss: [.756, .996, .004, .246] };
export function low(g0: G, cell: keyof typeof CELL, col: C3, o: { u0?: number; v0?: number; ru?: number; rv?: number; swap?: boolean; k?: (x: number, y: number, z: number) => number; green?: (x: number, y: number, z: number) => number } = {}) {
  const g = g0.index ? g0.toNonIndexed() : g0, uv = g.attributes.uv as THREE.BufferAttribute, p = g.attributes.position, c = new Float32Array(uv.count * 3), [a, b, d, e] = CELL[cell], fold = (t: number) => { const q = ((t % 2) + 2) % 2; return q > 1 ? 2 - q : q; };
  for (let i = 0; i < uv.count; i++) { const U = o.swap ? uv.getY(i) : uv.getX(i), V = o.swap ? uv.getX(i) : uv.getY(i), k = o.k ? o.k(p.getX(i), p.getY(i), p.getZ(i)) : 1; uv.setXY(i, a + (b - a) * fold((o.u0 ?? 0) + U * (o.ru ?? 1)), d + (e - d) * fold((o.v0 ?? 0) + V * (o.rv ?? 1))); const gr = o.green ? Math.max(0, Math.min(1, o.green(p.getX(i), p.getY(i), p.getZ(i)))) : 0; c.set([col[0] * k * (1 - .52 * gr), col[1] * k * (1 - .22 * gr), col[2] * k * (1 - .74 * gr)], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.userData.low = true; return g;
}
/** 圆柱、管子贴树皮：纹路顺着长的方向 */
export const bark = (g: G, col: C3, seed: number, along: 'x' | 'y' = 'y') => low(g, 'bark', col, { swap: along === 'y', u0: seed * .37, v0: seed * .61, ru: 1.1, rv: 2 });
/** 不规则的石头圆台：上下半径、高、几条棱；边磨掉一点，顶上略鼓 */
export function rock(r0: number, r1: number, h: number, n: number, seed: number, col: C3): G {
  const P: [number, number][] = [[r0 * .98, 0], [r0 * 1.03, h * .3], [r0 * .98, h * .62], [r1 * 1.02, h * .86], [r1 * .93, h], [r1 * .45, h * 1.03], [0, h * 1.03]], g = new THREE.LatheGeometry(P.map(([x, y]) => new THREE.Vector2(x, y)), n), p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), q = 1 + .05 * Math.sin(a * 3 + seed) + .035 * Math.sin(a * 7 + seed * 2.3 + y * 9) + .02 * Math.sin(a * 11 - y * 17); p.setXYZ(i, x * q, y + (y > h * .8 ? .008 * Math.sin(x * 21 + seed) * Math.cos(z * 19) : 0), z * q); }
  g.computeVertexNormals(); { const N = g.attributes.normal as THREE.BufferAttribute, w = P.length, e = n * w; for (let j = 0; j < w; j++) { const v = [N.getX(j) + N.getX(e + j), N.getY(j) + N.getY(e + j), N.getZ(j) + N.getZ(e + j)], q = Math.hypot(...v) || 1; for (const i of [j, e + j]) N.setXYZ(i, v[0] / q, v[1] / q, v[2] / q); } }
  return low(g, 'stone', col, { ru: 4, rv: 1.6, u0: seed * .3, k: (x, y, z) => (.62 + .38 * Math.min(1, y / h * 1.5)) * (y > h * .85 && Math.hypot(x, z) > r1 * .85 ? 1.18 : 1), green: h > .12 && r0 > .4 ? (x, y, z) => (Math.sin(Math.atan2(z, x) * 2 + seed) * .7 + Math.sin(Math.atan2(z, x) * 5 + seed * 3) * .4 + .15) * (y > h * .25 ? 1 : .3) : undefined });
}
/** 一小团苔藓：扁扁的鼓包 */
export const moss = (x: number, y: number, z: number, r: number, h = .35, ry = 0) => { const g = new THREE.SphereGeometry(r, 9, 5, 0, Math.PI * 2, 0, Math.PI / 2), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), q = 1 + .22 * Math.sin(a * 3 + x * 9) + .1 * Math.sin(a * 5 + z * 7); p.setXYZ(i, p.getX(i) * q, p.getY(i) * h, p.getZ(i) * q); } g.computeVertexNormals(); return at(low(g, 'moss', [.60, .62, .50], { ru: 2, k: (_x, b) => .6 + .55 * Math.min(1, b / (r * h)) }), x, y, z, 0, ry); };
const flat = (g: G, col: C3) => part(g, 'white', col);
const BARK: C3 = [1.06, 1.02, .97], DARK: C3 = [.66, .59, .51];

/** 圆木：横着躺（长边沿 x），两头看得见年轮 */
export const LOG_R = .12, LOG_L = 1.16;
export function logGeo(seed = 1, r = LOG_R, len = LOG_L): G {
  const body = new THREE.CylinderGeometry(r, r, len, 14, 7, true), p = body.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x), q = 1 + .030 * Math.sin(a * 2 + y * 5 + seed) + .022 * Math.sin(a * 5 - y * 9 + seed * 3) - (Math.abs(y) > len / 2 - .001 ? .06 : 0); p.setXYZ(i, x * q, y, z * q); } body.computeVertexNormals();
  const l: G[] = [at(bark(body, BARK, seed), 0, 0, 0, 0, 0, Math.PI / 2)];
  for (const e of [-1, 1]) { const f = new THREE.CircleGeometry(r * .965, 14); l.push(at(low(f, 'ring', [1.06, 1.02, .94]), e * (len / 2), 0, 0, 0, e * Math.PI / 2, 0)); }
  if (r > .06) for (const [x, a] of [[-.22, .9], [.31, 3.6]]) { const k = new THREE.CylinderGeometry(r * .20, r * .30, r * .34, 7, 1, true); l.push(at(at(bark(k, BARK, seed + 3), 0, r * 1.02, 0), x * len, 0, 0, a + seed)); l.push(at(at(low(new THREE.CircleGeometry(r * .20, 7), 'ring', [1, .95, .86]), 0, r * 1.19, 0, -Math.PI / 2), x * len, 0, 0, a + seed)); }
  return join(l);
}
const beamGeo = (seed: number, a = .21, len = LOG_L) => join([plank(len, a, a, (seed % 2 ? [.80, .76, .69] : [.70, .665, .61]) as C3, seed, .016), ...[-1, 1].map((e) => at(low(new THREE.PlaneGeometry(a * .84, a * .84), 'ring', [.92, .86, .76], { ru: .5, rv: .5, u0: .25, v0: .25 }), e * (len / 2 + .002), 0, 0, 0, e * Math.PI / 2, 0))]);
/** 会动的木头：几根合成一次画。逻辑里每根还是一个普通物体（只有位置），摆好以后用 put 抄过来 */
export class Sticks {
  im: THREE.InstancedMesh; private n = 0;
  constructor(round: boolean, max: number) { const m = this.im = new THREE.InstancedMesh(round ? logGeo(1) : beamGeo(2, .19), propMat(), max); m.castShadow = m.receiveShadow = true; m.name = round ? 'ch1x_logs' : 'ch1x_beams'; m.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1.5, -41), 13); m.count = 0; m.visible = false; }
  begin() { this.n = 0; }
  put(o: THREE.Object3D) { if (this.n >= this.im.instanceMatrix.count) return; o.updateMatrix(); this.im.setMatrixAt(this.n++, o.matrix); }
  end(on = true) { this.im.count = this.n; this.im.visible = on && this.n > 0; if (this.im.visible) this.im.instanceMatrix.needsUpdate = true; }
}
/** 一堆木料：下三、中二、上一，两边有挡桩，前面插一块小牌（圆 / 方） */
function pile(round: boolean, x: number, z: number, y: number, yaw: number) {
  const l: G[] = [], d = round ? LOG_R * 2 + .01 : .22; [[-1, 0], [0, 0], [1, 0], [-.5, 1], [.5, 1], [0, 2]].forEach(([a, b], i) => l.push(at(round ? logGeo(i + 1) : beamGeo(i + 1), (i % 3 - 1) * .055 + (i % 2) * .02, d / 2 + b * d * (round ? .87 : 1), a * d)));
  for (const s of [-1, 1]) for (const e of [-1, 1]) { const q = new THREE.CylinderGeometry(.036, .046, .60 + (s + e) * .02, 8, 1); l.push(at(bark(q, [.95, .86, .76], 11 + s + e * 2), s * .36, .29, e * (d * 1.5 + .06), e * .07, 0, 0)); }
  for (const s of [-1, 1]) l.push(at(at(bark(new THREE.CylinderGeometry(.034, .034, d * 3.6, 7, 1), [.8, .7, .6], 5 + s), 0, 0, 0, Math.PI / 2), s * .36, .015, 0)); l.push(moss(-.30, d * 2.7, .02, .09, .4), moss(.12, d * 1.86, d * .55, .07, .4), moss(.5, .0, d * 1.9, .13, .3), moss(-.62, .0, -d * 1.2, .12, .3));
  const sz = d * 1.5 + .10, sx = .80; l.push(at(bark(new THREE.CylinderGeometry(.030, .040, .80, 8, 1), [.92, .84, .74], 4), sx, .40, sz, 0, 0, .03), at(plank(.40, .32, .045, [1.12, 1.02, .88], 5, .014), sx, .86, sz + .035, 0, 0, -.03), at(part(new THREE.TorusGeometry(.043, .012, 5, 12), 'rope', [1, 1, 1], 4), sx, .76, sz + .012, 1.45), at(part(new THREE.TorusGeometry(.043, .012, 5, 12), 'rope', [1, 1, 1], 4), sx, .94, sz + .012, 1.6));
  if (round) for (const [q, c, o] of [[.118, [.30, .17, .08], 0], [.098, [.92, .68, .38], .0012], [.070, [.55, .33, .15], .0024], [.054, [.92, .68, .38], .0036], [.026, [.55, .33, .15], .0048]] as [number, C3, number][]) l.push(at(flat(new THREE.CircleGeometry(q, 22), c), sx, .86, sz + .0605 + o, 0, 0, -.03)); else l.push(at(flat(new THREE.PlaneGeometry(.205, .205), [.42, .25, .12]), sx, .86, sz + .0605, 0, 0, -.03)); if (!round) l.push(at(flat(new THREE.PlaneGeometry(.150, .150), [.92, .68, .38]), sx, .86, sz + .0625, 0, 0, -.03), at(flat(new THREE.PlaneGeometry(.085, .085), [.74, .49, .24]), sx, .86, sz + .0640, 0, 0, -.03));
  // 整堆往中间挪，让脚下的影子连成一片：底下一层压暗
  { const g = join(l), p = g.attributes.position, c = g.attributes.color as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const k = .56 + .44 * Math.min(1, Math.max(0, p.getY(i)) / .30); c.setXYZ(i, c.getX(i) * k, c.getY(i) * k, c.getZ(i) * k); } l.length = 0; l.push(g); }
  return at(join(l), x, y, z, 0, yaw, 0);
}
/** 实验的小木桌：一块小方石、一根橡皮筋、三根小圆木、三根小方木 */
function table(x: number, z: number, y: number, yaw: number) {
  const l: G[] = [], T = .60; for (let k = 0; k < 4; k++) l.push(at(plank(1.24, .05, .158, k % 2 ? [.68, .67, .65] : [.78, .765, .74], k + 2), 0, T, -.243 + k * .162));
  for (const a of [-1, 1]) for (const b of [-1, 1]) l.push(at(plank(.075, T, .075, DARK, a + b * 2 + 5, .01), a * .53, T / 2, b * .25, b * .05, 0, -a * .05));
  l.push(at(plank(1.06, .05, .05, DARK, 7, .008), 0, .24, .23), at(plank(1.06, .05, .05, DARK, 8, .008), 0, .24, -.23));
  // 桌上：和配重石一个样子的小石块（捆着绳）、一根橡皮筋、一把画了格子的木尺、一浅盘圆木和方木
  const top = T + .025, st = new THREE.BoxGeometry(.21, .16, .19, 5, 4, 5); { const p = st.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const a = [p.getX(i) / .105, p.getY(i) / .08, p.getZ(i) / .095], m = Math.max(1, Math.hypot(...a) / 1.50); p.setXYZ(i, p.getX(i) / m, p.getY(i) / m, p.getZ(i) / m); } st.computeVertexNormals(); }
  const sx = -.05, sy = top + .081; l.push(at(low(st, 'stone', [.98, .90, .70], { ru: .7, rv: .9, k: (_a, b) => .72 + .3 * (b + .08) / .16 }), sx, sy, -.05, 0, .1)); for (const q of [-.05, .05]) { const sh = new THREE.Shape(), W = .0985, H = .0835, c = .032, oct = (o: THREE.Shape | THREE.Path, e: number) => { const w = W + e, h = H + e; o.moveTo(-w + c, -h); o.lineTo(w - c, -h); o.quadraticCurveTo(w, -h, w, -h + c); o.lineTo(w, h - c); o.quadraticCurveTo(w, h, w - c, h); o.lineTo(-w + c, h); o.quadraticCurveTo(-w, h, -w, h - c); o.lineTo(-w, -h + c); o.quadraticCurveTo(-w, -h, -w + c, -h); }; oct(sh, .004); const hole = new THREE.Path(); oct(hole, -.012); sh.holes.push(hole); const g = new THREE.ExtrudeGeometry(sh, { depth: .015, bevelEnabled: false, curveSegments: 3 }); g.translate(0, 0, -.0075); g.rotateY(Math.PI / 2); l.push(at(part(g, 'rope', [.80, .70, .54], 11), sx + q, sy, -.05, 0, .1)); }
  l.push(at(flat(new THREE.TorusGeometry(.016, .005, 5, 12), [.20, .19, .18]), sx + .118, sy, -.062, 0, .1), at(flat(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[.13, .0, 0], [.20, -.04, .018], [.29, -.070, .026], [.36, -.070, 0], [.29, -.070, -.026], [.20, -.04, -.018]].map((q) => new THREE.Vector3(...(q as [number, number, number]))), true), 30, .0062, 5, true), [.90, .30, .12]), sx, sy, -.062, 0, .1));
  l.push(at(plank(.74, .012, .062, [1.75, 1.85, 1.75], 9, .003), .02, top + .007, -.235)); for (let k = 0; k <= 12; k++) l.push(at(flat(new THREE.PlaneGeometry(.0075, k % 4 ? .028 : .050), [.09, .05, .03]), -.31 + k * .055, top + .0142, -.235 + (k % 4 ? -.016 : -.006), -Math.PI / 2));
  l.push(at(plank(.46, .014, .24, [.52, .47, .42], 13, .004), -.32, top + .008, .13, 0, .06)); for (const e of [-1, 1]) l.push(at(plank(.46, .034, .014, [.60, .54, .48], 14, .003), -.32 + e * .007, top + .020, .13 + e * .115, 0, .06));
  for (let k = 0; k < 3; k++) l.push(at(logGeo(k + 3, .024, .18), -.43, top + .040 + (k === 2 ? .041 : 0), .135 + (k === 2 ? 0 : (k - .5) * .05), 0, .1, 0), at(beamGeo(k + 6, .044, .18), -.21, top + .038 + (k === 2 ? .044 : 0), .115 + (k === 2 ? 0 : (k - .5) * .048), 0, .02, 0));
  for (const [a, b] of [[.53, .25], [-.53, .25], [.53, -.25], [-.53, -.25]]) l.push(moss(a * 1.08, 0, b * 1.12, .07 + (a + b) * .01, .3));
  return at(join(l), x, y, z, 0, yaw, 0);
}
/** 桥头不动的几样合成一件：两堆木料、实验桌 */
export function yard(o: { round: [number, number]; square: [number, number]; table: [number, number]; y: number }) { return mesh(join([pile(true, ...o.round, o.y, 1.02), pile(false, ...o.square, o.y, .86), table(...o.table, o.y, Math.PI + .12)]), 'yard'); }

/** 望远镜：石座、三条木腿、铜镜筒（朝 -z）；lid = 能推开的石盖 */
export function scope() {
  const l: G[] = [], gold: C3 = [1.42, 1.02, .46], H = 1.02; l.push(rock(.47, .41, .16, 26, 1.7, [.44, .43, .42]));
  for (let k = 0; k < 3; k++) { const a = k * Math.PI * 2 / 3 + .5, b = new THREE.Vector3(Math.sin(a) * .34, .14, Math.cos(a) * .34), t = new THREE.Vector3(Math.sin(a) * .05, H, Math.cos(a) * .05), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), t.clone().sub(b).normalize()); const L = t.distanceTo(b), mm = new THREE.Matrix4().compose(b.clone().add(t).multiplyScalar(.5), q, new THREE.Vector3(1, 1, 1)); l.push(plank(.058, L, .046, [.86, .68, .50], k + 1, .01).applyMatrix4(mm), at(part(new THREE.CylinderGeometry(.036, .024, .10, 8), 'iron', gold), 0, -L / 2 + .035, 0).applyMatrix4(mm), at(part(new THREE.CylinderGeometry(.043, .043, .035, 8), 'iron', gold), 0, L * .08, 0).applyMatrix4(mm), at(plank(.026, .026, .20, [.72, .58, .44], k + 5, .004), Math.sin(a) * .10, H * .60, Math.cos(a) * .10, 0, a)); }
  l.push(at(part(new THREE.CylinderGeometry(.085, .085, .10, 14), 'iron', gold), 0, H + .02, 0));
  const tube: G[] = [part(new THREE.CylinderGeometry(.095, .080, .58, 16, 1, true), 'iron', [1.10, .60, .34]), at(part(new THREE.CylinderGeometry(.062, .062, .34, 14, 1, true), 'iron', gold), 0, -.42, 0)];
  tube.push(at(part(new THREE.CylinderGeometry(.0975, .0935, .15, 16, 1, true), 'rope', [.62, .40, .26], 10), 0, .13, 0)); for (const [y, r] of [[.28, .105], [.21, .098], [.05, .095], [-.27, .092], [-.57, .070]] as const) tube.push(at(part(new THREE.TorusGeometry(r, .014, 6, 18), 'iron', gold), 0, y, 0, Math.PI / 2)); tube.push(at(flat(new THREE.CircleGeometry(.092, 16), [.42, .66, .78]), 0, .275, 0, -Math.PI / 2), at(flat(new THREE.CircleGeometry(.058, 14), [.05, .06, .07]), 0, -.588, 0, Math.PI / 2));
  l.push(at(join(tube), 0, H + .15, -.02, -Math.PI / 2 + .10, 0, 0));
  const g = new THREE.Group(); g.name = 'ch1x_scope'; const lid = mesh(join([at(rock(.33, .30, .075, 22, 4.1, [.52, .51, .49]), 0, .158, 0)]), 'scope_lid'); g.add(mesh(join(l), 'scope_body'), lid); return { g, lid };
}

/** 鸟窝：一圈圈细枝编的碗，架在从树干伸过来的枝杈上。原点在窝口中心 */
export function nest(trunk: THREE.Vector3) {
  const l: G[] = []; let sd = 5; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, TW: C3[] = [[.98, .84, .66], [.78, .62, .46], [1.16, 1.02, .78], [.62, .48, .36]];
  { const bowl = new THREE.SphereGeometry(.172, 16, 7, 0, Math.PI * 2, Math.PI * .5, Math.PI * .5); bowl.scale(1, .66, 1); l.push(low(bowl, 'bark', [.42, .32, .22], { ru: 3, k: (_x, y) => .5 + .5 * Math.min(1, (y + .11) / .10) })); }
  // 四圈弯枝，每圈十来根，一头翘出来一点
  for (let j = 0; j < 4; j++) { const n = 9, y0 = [-.088, -.056, -.022, .008][j], R = [.142, .170, .186, .184][j]; for (let i = 0; i < n; i++) { const a = (i + j * .37 + rnd() * .4) / n * Math.PI * 2, w = 1.15 + rnd() * .55, up = (rnd() - .4) * .035, P = [0, .5, 1].map((t) => { const b = a + (t - .5) * w, q = R + (t === .5 ? .004 : .002 + rnd() * .022); return new THREE.Vector3(Math.cos(b) * q, y0 + up * (t - .5) * 2 + rnd() * .012, Math.sin(b) * q); }); l.push(bark(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 5, .0085 + rnd() * .0055, 4), TW[(i + j) % 4], i + j * 9, 'x')); } }
  for (let k = 0; k < 9; k++) { const a = k * .72 + rnd() * .3, b = new THREE.Vector3(Math.cos(a) * .17, -.02, Math.sin(a) * .17), e = new THREE.Vector3(Math.cos(a + .5) * (.23 + rnd() * .05), .015 + rnd() * .05, Math.sin(a + .5) * (.23 + rnd() * .05)); l.push(bark(new THREE.TubeGeometry(new THREE.LineCurve3(b, e), 1, .006, 4), TW[k % 4], k, 'x')); }
  l.push(moss(0, -.062, 0, .135, .22), moss(.05, -.05, .04, .06, .5), moss(-.05, -.052, -.06, .05, .4)); for (const [a, c] of [[.6, [.20, .42, .62]], [3.4, [.26, .48, .60]]] as [number, C3][]) { const f = new THREE.PlaneGeometry(.034, .13, 2, 6), p = f.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const v = p.getY(i) / .13 + .5; p.setX(i, p.getX(i) * Math.sin(Math.PI * Math.min(1, .12 + v * .95)) ); p.setZ(i, Math.abs(p.getX(i)) * -.4 + .035 * v * v); } f.computeVertexNormals(); l.push(at(flat(f, c), Math.cos(a) * .15, .045, Math.sin(a) * .15, -.55, a, .7)); }
  const t = trunk, limb = (Q: THREE.Vector3[], r0: number, r1: number, sd: number) => { const T = 18, R = 9, cv = new THREE.CatmullRomCurve3(Q), g = new THREE.TubeGeometry(cv, T, 1, R), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i <= T; i++) { const o = cv.getPointAt(i / T), u = i / T, rr = (r0 + (r1 - r0) * Math.pow(u, .7) + .040 * Math.exp(-Math.max(0, u - .06) * 14)) * (1 + .07 * Math.sin(u * 17 + sd)); for (let k = 0; k <= R; k++) { const n = i * (R + 1) + k; p.setXYZ(n, o.x + (p.getX(n) - o.x) * rr, o.y + (p.getY(n) - o.y) * rr, o.z + (p.getZ(n) - o.z) * rr); } } g.computeVertexNormals(); const e = cv.getPointAt(1), d = cv.getTangentAt(1), cap = new THREE.CircleGeometry(r1 * .98, R); cap.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), d)); cap.translate(e.x, e.y, e.z); l.push(bark(g, [.50, .44, .40], sd, 'x'), low(cap, 'ring', [.8, .74, .66])); };
  const D = new THREE.Vector3(t.x, 0, t.z), S = new THREE.Vector3(-t.z, 0, t.x).normalize(), at3 = (u: number, y: number, v = 0) => D.clone().multiplyScalar(u).addScaledVector(S, v).setY(y); D.length();
  limb([at3(1.25, -.52), at3(.92, -.36), at3(.52, -.215, .02), at3(.10, -.178, .01), at3(-.34, -.150, -.02), at3(-.72, -.06, -.05)], .098, .026, 2); limb([at3(.34, -.20, .02), at3(.12, -.165, .10), at3(-.06, -.10, .22), at3(-.16, .03, .34)], .034, .014, 4);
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
/** 大树根下的洞：贴着树干的黑洞口 + 一圈鼓起来的树根。洞口朝 +z */
export function hole() {
  const l: G[] = [], X0 = .10, W = .30, H = .47, wood: C3 = [.50, .465, .44];
  // 洞里：一圈圈往里变黑，贴着树干表面
  { const N = 24, K: [number, number][] = [[1.24, .060], [.94, .034], [.68, .018], [.42, .008], [0, .004]], P: number[] = [], C: number[] = [], U: number[] = [], I: number[] = []; for (let k = 0; k <= N; k++) { const a = Math.PI * (1.08 - 1.16 * k / N); K.forEach(([q, t], n) => { const x = X0 + .01 + Math.cos(a) * W * q, y = Math.sin(a) * H * Math.min(1.08, q); P.push(x, y - .03, trunkZ(Math.max(X0 - .30, x), Math.max(0, y)) + .012 + n * .001); C.push(t * 1.05, t * .92, t * .84); U.push(k / N * 2, q); }); if (k < N) for (let n = 0; n < 4; n++) { const b = k * 5 + n; I.push(b, b + 1, b + 5, b + 5, b + 1, b + 6); } } const g0 = new THREE.BufferGeometry(); g0.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g0.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g0.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g0.setIndex(I); g0.computeVertexNormals(); const g = g0.toNonIndexed(), keep = g.attributes.color.clone(); low(g, 'bark', [1, 1, 1], { ru: 1 }); g.setAttribute('color', keep); { const u = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setXY(i, .88, .56); } l.push(g); }
  // 树根：沿着洞口一圈鼓出来，两头越来越粗，钻进土里；另有几条贴着地面散开
  const root = (Q: [number, number, number][], R0: (t: number) => number, sd: number, T = 30) => { const R = 10, cv = new THREE.CatmullRomCurve3(Q.map((q) => new THREE.Vector3(...q))), g = new THREE.TubeGeometry(cv, T, 1, R), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i <= T; i++) { const o = cv.getPointAt(i / T), t = i / T, rr = R0(t) * (1 + .07 * Math.sin(t * 13 + sd)); for (let k = 0; k <= R; k++) { const n = i * (R + 1) + k, a = k / R * Math.PI * 2, q = rr * (1 + .09 * Math.sin(a * 3 + t * 6 + sd)); p.setXYZ(n, o.x + (p.getX(n) - o.x) * q, o.y + (p.getY(n) - o.y) * q, o.z + (p.getZ(n) - o.z) * q); } } g.computeVertexNormals(); l.push(low(g, 'bark', wood, { ru: 2.4, rv: 2, u0: sd * .3, k: (_x, y) => .55 + .45 * Math.min(1, Math.max(0, y) / .35) })); };
  const on = (x: number, y: number, d = .012): [number, number, number] => [x, y, trunkZ(x, Math.max(0, y)) + d];
  root([[X0 - .56, -.20, trunkZ(X0 - .42, 0) + .16], on(X0 - .39, .0, .07), on(X0 - .37, .19, .03), on(X0 - .27, .39), on(X0 - .06, .52), on(X0 + .18, .47), on(X0 + .33, .28, .02), on(X0 + .41, .06, .05), [X0 + .60, -.20, trunkZ(X0 + .42, 0) + .22]], (t) => .052 + .085 * Math.pow(Math.abs(t * 2 - 1), 2.2), 1, 40);
  root([on(X0 + .02, .88, -.07), on(X0 + .0, .70, -.01), on(X0 - .06, .54, .01), on(X0 - .20, .47, .0)], (t) => .018 + .034 * t, 2, 14); root([on(X0 + .34, .22, .03), on(X0 + .52, .06, .05), [X0 + .80, -.03, trunkZ(.9, 0) + .10], [X0 + 1.06, -.16, trunkZ(.9, 0) + .16]], (t) => .078 - .035 * t, 3, 16); root([on(X0 + .36, .02, .08), [X0 + .44, .0, trunkZ(X0 + .4, 0) + .30], [X0 + .52, -.10, trunkZ(X0 + .4, 0) + .58]], (t) => .066 - .035 * t, 5, 12);
  return mesh(join(l), 'hole');
}

/** 岛之碎片：和第三、四章同一块水晶。这里是大白天，颜色深一点、个头大一点，不然混在草里看不见 */
export function shard() {
  const cm = new THREE.MeshStandardMaterial({ color: 0x2fd0cf, emissive: 0x0fb4c4, emissiveIntensity: .75, roughness: .25, metalness: .1, flatShading: true }), geo = new THREE.OctahedronGeometry(.26, 0), a = geo.clone().scale(.8, 1.45, .42), b = geo.clone().scale(.4, .75, .24).applyMatrix4(new THREE.Matrix4().makeRotationZ(-.5)).translate(.22, -.13, .05);
  const o = new THREE.Group(), r = new THREE.Mesh(new THREE.TorusGeometry(.44, .022, 6, 32), new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, opacity: .9 })), m = new THREE.Mesh(mergeGeometries([a, b])!, cm); r.rotation.x = 1.25; m.name = 'ch1x_shard'; o.add(m, r); o.visible = false; return o;
}
/** 地上的提示：圆木该放在哪（一条黄色的长圆片） */
export function slotMark() {
  const w = LOG_L + .16, h = .46, N = 12, P: number[] = [], C: number[] = [], I: number[] = [], O: [number, number][] = []; for (const e of [1, -1]) for (let k = 0; k <= N; k++) { const a = (-.5 + k / N) * Math.PI; O.push([e * ((w - h) / 2 + Math.cos(a)), e * Math.sin(a)]); }
  const K: [number, number][] = [[1, 0], [.93, .85], [.82, .75], [.70, .14], [0, .10]]; O.forEach(([x, z], i) => { const e = i <= N ? 1 : -1, cx = e * (w - h) / 2, dx = x - cx; K.forEach(([q, al]) => { P.push(cx * (q === 0 ? 0 : 1) + dx * q * h / 2, 0, z * q * h / 2); C.push(1, .80, .32, al); }); const b = i * 5, d = ((i + 1) % O.length) * 5; for (let n = 0; n < 4; n++) I.push(b + n, d + n, b + n + 1, b + n + 1, d + n, d + n + 1); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 4)); g.setIndex(I); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 1, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = 7; m.name = 'ch1x_slot'; m.visible = false; return m;
}
/** 拐弯时画在地上的箭头：石头会往哪走。turn = 一共转多少弧度（往右为正） */
export function arrow(turn: number, len: number) {
  const N = 14, P: number[] = [], I: number[] = []; let x = 0, z = 0, a = 0; const ds = len / N, put = (w: number) => { P.push(x - Math.cos(a) * w, 0, z + Math.sin(a) * w, x + Math.cos(a) * w, 0, z - Math.sin(a) * w); };
  for (let i = 0; i <= N; i++) { put(.10); if (i < N) { a -= turn / N / 2; x += Math.sin(a) * ds; z += Math.cos(a) * ds; a -= turn / N / 2; const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const b = P.length / 3; put(.27); x += Math.sin(a) * .38; z += Math.cos(a) * .38; P.push(x, 0, z); I.push(b, b + 1, b + 2); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffd45a, transparent: true, opacity: .85, depthWrite: false, side: THREE.DoubleSide })); m.renderOrder = 7; m.name = 'ch1x_arrow'; m.visible = false; return m;
}
