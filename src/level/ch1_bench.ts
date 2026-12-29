// 桥头的大木盒（做钩绳的地方）：自己建的模型，一张自己画的木纹贴图。
// 用户 12-25：「做钩绳的地方不明显」。所以：木盒够大、盖子敞开、里面看得见绳子和工具；背后立一块画着钩绳的木牌、一面橙旗；
// 该去的时候头顶有一张纸片标记（和界面同一种剪纸风），脚下一圈光。
import { noMirror } from '../light_pass';
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export type C3 = [number, number, number];
/** 木纹图：左 3/4 是一条条木板的纹理，右 1/4 从上到下是绳子、铁、纯白 */
export function woodTex() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d')!; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.fillStyle = '#b9854f'; g.fillRect(0, 0, 384, 256);
  for (let i = 0; i < 230; i++) { const y = r() * 256, x = r() * 384 - 60, l = 60 + r() * 260, d = r() < .55; g.strokeStyle = d ? `rgba(96,56,24,${.10 + r() * .22})` : `rgba(238,194,132,${.10 + r() * .24})`; g.lineWidth = .8 + r() * 2.6; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + l * .3, y + (r() - .5) * 7, x + l * .7, y + (r() - .5) * 7, x + l, y + (r() - .5) * 4); g.stroke(); }
  for (let k = 0; k < 5; k++) { const x = 30 + r() * 320, y = 24 + r() * 208; for (let q = 5; q > 0; q--) { g.fillStyle = q % 2 ? 'rgba(92,52,22,.34)' : 'rgba(196,142,84,.42)'; g.beginPath(); g.ellipse(x, y, q * 3.4, q * 1.8, 0, 0, 7); g.fill(); } }
  g.fillStyle = '#d9b06a'; g.fillRect(384, 0, 128, 96); g.strokeStyle = 'rgba(112,70,24,.62)'; g.lineWidth = 6; for (let i = -8; i < 18; i++) { g.beginPath(); g.moveTo(384 + i * 13, 96); g.lineTo(384 + i * 13 + 34, 0); g.stroke(); }
  const m = g.createLinearGradient(0, 96, 0, 176); m.addColorStop(0, '#aeb6ba'); m.addColorStop(.5, '#7d868c'); m.addColorStop(1, '#596066'); g.fillStyle = m; g.fillRect(384, 96, 128, 80); g.fillStyle = '#fff'; g.fillRect(384, 176, 128, 80);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
/** 倒了角的木块：长边沿 x；木纹顺着最长的方向走，每块取不同的一段 */
export function plank(w: number, h: number, d: number, col: C3, seed: number, bev = .012) {
  const g = new THREE.BoxGeometry(w, h, d, 1, 1, 1).toNonIndexed(), p = g.attributes.position as THREE.BufferAttribute, n = g.attributes.normal as THREE.BufferAttribute, uv = g.attributes.uv as THREE.BufferAttribute, S = [w, h, d], L = S.indexOf(Math.max(...S));
  const u0 = (seed * .37) % .35, v0 = (seed * .61) % .7, c = new Float32Array(p.count * 3), k = 1 + (((seed * 7.3) % 1) - .5) * .16;
  for (let i = 0; i < p.count; i++) { const P = [p.getX(i), p.getY(i), p.getZ(i)], N = [Math.abs(n.getX(i)), Math.abs(n.getY(i)), Math.abs(n.getZ(i))], a = N.indexOf(Math.max(...N)), O = [0, 1, 2].filter((q) => q !== a), along = O.includes(L) ? L : O[0], ac = O.find((q) => q !== along)!; uv.setXY(i, u0 + (P[along] / 2.6 + .5) * .38, v0 + (P[ac] / 1.1 + .5) * .28); c.set([col[0] * k, col[1] * k, col[2] * k], i * 3); }
  // 倒角：每个面往里缩一点，再补 12 条斜边
  const E: number[] = [], EN: number[] = [], EU: number[] = [], EC: number[] = [], hx = [w / 2, h / 2, d / 2];
  for (let i = 0; i < p.count; i++) { const P = [p.getX(i), p.getY(i), p.getZ(i)], N = [n.getX(i), n.getY(i), n.getZ(i)]; for (let q = 0; q < 3; q++) if (Math.abs(N[q]) < .5) P[q] -= Math.sign(P[q]) * bev; p.setXYZ(i, P[0], P[1], P[2]); }
  for (let a = 0; a < 3; a++) for (const s1 of [-1, 1]) for (const s2 of [-1, 1]) { const b = (a + 1) % 3, e = (a + 2) % 3, V = (t: number, q: number) => { const o = [0, 0, 0]; o[a] = t * (hx[a] - bev); o[b] = s1 * (hx[b] - (q ? bev : 0)); o[e] = s2 * (hx[e] - (q ? 0 : bev)); return o; }; const nn = [0, 0, 0]; nn[b] = s1 * .707; nn[e] = s2 * .707; const Q = [V(-1, 0), V(1, 0), V(1, 1), V(-1, 1)], T = s1 * s2 > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]; for (const q of T) { E.push(...Q[q]); EN.push(...nn); EU.push(u0 + .1, v0 + .1); EC.push(Math.min(1, col[0] * k * 1.28), Math.min(1, col[1] * k * 1.24), Math.min(1, col[2] * k * 1.16)); } }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute([...(p.array as Float32Array), ...E], 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute([...(n.array as Float32Array), ...EN], 3)); o.setAttribute('uv', new THREE.Float32BufferAttribute([...(uv.array as Float32Array), ...EU], 2)); o.setAttribute('color', new THREE.Float32BufferAttribute([...c, ...EC], 3)); return o;
}
/** 绳子、铁件：uv 放到贴图右边那几格 */
export function part(g: THREE.BufferGeometry, cell: 'rope' | 'iron' | 'white', col: C3, ru = 1) {
  const q = g.index ? g.toNonIndexed() : g, uv = q.attributes.uv as THREE.BufferAttribute, [v0, v1] = cell === 'rope' ? [.635, .99] : cell === 'iron' ? [.33, .60] : [.05, .28], c = new Float32Array(uv.count * 3);
  for (let i = 0; i < uv.count; i++) { const u = (uv.getX(i) * ru) % 1; uv.setXY(i, .77 + .21 * (u === 0 && uv.getX(i) > .5 ? 1 : u), v0 + (v1 - v0) * uv.getY(i)); c.set(col, i * 3); }
  q.setAttribute('color', new THREE.BufferAttribute(c, 3)); return q;
}
export const at = (g: THREE.BufferGeometry, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0) => g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(1, 1, 1)));
const coil = (x: number, y: number, z: number, R: number, rx: number, ry = 0) => [0, 1, 2].map((k) => at(part(new THREE.TorusGeometry(R - k * .012, .024, 6, 18), 'rope', [1, 1, 1], 9), x, y + (rx ? k * .042 : 0), z + (rx ? 0 : k * .042), rx, 0, ry));
const hookPath = (s: number) => new THREE.CatmullRomCurve3([[0, .20, 0], [0, .05, 0], [.015, -.06, 0], [.085, -.115, 0], [.15, -.05, 0], [.145, .03, 0]].map(([a, b, c]) => new THREE.Vector3(a * s, b * s, c * s)));

/** 木牌上的画：铁钩 + 藤条 = 钩绳 */
function signTex() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d')!; drawIcon(g, 'hook', 48, 82, .95); drawIcon(g, 'vine', 128, 82, .95); drawIcon(g, 'hookrope', 210, 82, .95);
  g.strokeStyle = '#4a2a10'; g.lineWidth = 8; g.lineCap = 'round'; for (const [a, b, e, f] of [[80, 82, 98, 82], [89, 73, 89, 91], [161, 76, 178, 76], [161, 89, 178, 89]]) { g.beginPath(); g.moveTo(a, b); g.lineTo(e, f); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
/** 三样东西的小画（牌子、头顶标记共用）：中心 x,y，高约 90×k */
export function drawIcon(g: CanvasRenderingContext2D, n: 'hook' | 'vine' | 'hookrope', x: number, y: number, k: number) {
  g.save(); g.translate(x, y); g.scale(k, k); g.lineCap = g.lineJoin = 'round';
  const st = (w: number, col: string, f: () => void) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); f(); g.stroke(); };
  const hk = (oy: number, s: number) => { const f = () => { g.moveTo(-4 * s, (-34 + oy) * 1); g.lineTo(-4 * s, oy + 4 * s); g.bezierCurveTo(-4 * s, oy + 40 * s, 32 * s, oy + 38 * s, 30 * s, oy + 8 * s); }; st(17 * s, '#2c3438', f); st(9 * s, '#9aa6ac', f); st(6 * s, '#2c3438', () => g.arc(-4 * s, -40 + oy, 7 * s, 0, 7)); };
  const lp = (cx: number, cy: number, r: number, a: string, b: string) => { st(15, a, () => g.ellipse(cx, cy, r, r * .72, 0, 0, 7)); st(8, b, () => g.ellipse(cx, cy, r, r * .72, 0, 0, 7)); };
  if (n === 'hook') hk(2, 1); else if (n === 'vine') { // 一段弯弯的藤条，两边长叶子
    const f = () => { g.moveTo(22, 26); g.bezierCurveTo(6, 40, -26, 38, -30, 14); g.bezierCurveTo(-34, -14, -8, -28, 12, -20); g.bezierCurveTo(34, -10, 26, 14, 6, 14); g.bezierCurveTo(-10, 13, -14, -2, 2, -6); }; st(15, '#2e4a1c', f); st(8, '#7a9a3c', f);
    for (const [a, b, r, q] of [[24, -24, -.75, 1.15], [30, 28, .15, 1.15]]) { g.save(); g.translate(a, b); g.rotate(r); g.scale(q, q); g.fillStyle = '#5da23c'; g.strokeStyle = '#2e4a1c'; g.lineWidth = 4; g.beginPath(); g.moveTo(-10, 0); g.quadraticCurveTo(2, -13, 17, 0); g.quadraticCurveTo(2, 13, -10, 0); g.closePath(); g.fill(); g.stroke(); g.restore(); } }
  else { lp(4, -20, 23, '#7d5a24', '#d3a14f'); lp(4, -28, 23, '#7d5a24', '#dcb066'); st(11, '#7d5a24', () => { g.moveTo(-4, -10); g.lineTo(-4, 6); }); st(5, '#d3a14f', () => { g.moveTo(-4, -10); g.lineTo(-4, 6); }); hk(26, .62); }
  g.restore();
}
/** 头顶标记：一张剪纸（米色纸、白边、下面一个尖），和界面标准 v1 同一种画法 */
function markTex() {
  const c = document.createElement('canvas'); c.width = 192; c.height = 224; const g = c.getContext('2d')!; const blob = (e: number, dy: number) => { g.beginPath(); g.moveTo(96, 214 + dy + e * .4); g.lineTo(70 - e * .3, 172 + dy); g.bezierCurveTo(24 - e, 168 + dy, 14 - e, 132 + dy, 16 - e, 92 + dy); g.bezierCurveTo(18 - e, 38 + dy - e, 52, 16 + dy - e, 98, 16 + dy - e); g.bezierCurveTo(148, 14 + dy - e, 176 + e, 44 + dy - e, 176 + e, 96 + dy); g.bezierCurveTo(176 + e, 140 + dy, 162 + e, 170 + dy, 122 + e * .3, 173 + dy); g.closePath(); };
  g.fillStyle = 'rgba(20,52,42,.42)'; blob(8, 8); g.fill(); g.fillStyle = '#fffef8'; blob(8, 0); g.fill(); g.fillStyle = '#ffc838'; blob(-3, -1); g.fill(); g.fillStyle = '#fdefcd'; g.beginPath(); g.ellipse(96, 94, 64, 62, 0, 0, 7); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return { t, c, g };
}
/** 会浮动的头顶标记；icon 换图，show 控制显隐 */
export class Mark {
  private s: THREE.Sprite; private tx = markTex(); private icon = ''; private a = 0; private base: ImageData; at = new THREE.Vector3(); show = false; private T = 0;
  constructor(parent: THREE.Object3D) { this.base = this.tx.g.getImageData(0, 0, 192, 224); this.s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.tx.t, transparent: true, depthWrite: false, fog: false, toneMapped: false })); this.s.center.set(.5, 0); this.s.name = 'ch1w_mark'; this.s.renderOrder = 20; this.s.visible = false; noMirror(this.s); parent.add(this.s); }
  set(icon: 'hook' | 'vine' | 'hookrope', x: number, y: number, z: number) { this.at.set(x, y, z); if (icon !== this.icon) { this.icon = icon; this.tx.g.putImageData(this.base, 0, 0); drawIcon(this.tx.g, icon, 94, icon === 'hookrope' ? 100 : 98, icon === 'hookrope' ? 1.12 : 1.2); this.tx.t.needsUpdate = true; } }
  /** 换成界面里的小图（ui2 的 pic，48×40）：图片载入以后再画上去 */
  setPic(name: string, svg: string, x: number, y: number, z: number) {
    this.at.set(x, y, z); if (name === this.icon) return; this.icon = name; this.tx.g.putImageData(this.base, 0, 0); this.tx.t.needsUpdate = true;
    const im = new Image(); im.onload = () => { if (this.icon !== name) return; this.tx.g.drawImage(im, 40, 49, 108, 90); this.tx.t.needsUpdate = true; }; im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="432" height="360" '));
  }
  tick(dt: number, cam: THREE.Vector3) {
    this.T += dt; this.a += ((this.show ? 1 : 0) - this.a) * Math.min(1, dt * 6); this.s.visible = this.a > .02; if (!this.s.visible) return;
    const d = cam.distanceTo(this.at), k = Math.min(2.1, Math.max(.80, d * .092)) * this.a; // 远一点也看得清，近了不挡脸
    this.s.position.copy(this.at); this.s.position.y += Math.sin(this.T * 2.6) * .07; this.s.scale.set(k * .857, k, 1); this.s.material.opacity = Math.min(1, this.a * 1.2) * THREE.MathUtils.smoothstep(d, 1.6, 2.8);
  }
}

/** 木盒整件：一次绘制 + 牌子上的画一次绘制 */
export function buildBench() {
  const W: C3 = [.90, .87, .82], D: C3 = [.66, .59, .51], L: C3 = [1.03, 1.0, .95], g: THREE.BufferGeometry[] = []; let n = 1; const pl = (w: number, h: number, d: number, c: C3, x: number, y: number, z: number, rx = 0, ry = 0, rz = 0, bev = .014) => g.push(at(plank(w, h, d, c, n++, bev), x, y, z, rx, ry, rz));
  const X = .66, Z = .33, H = .60; // 半宽、半深、箱口高
  for (let k = 0; k < 3; k++) { const y = .13 + k * .178; pl(X * 2, .1775, .05, k === 1 ? L : W, 0, y, Z); pl(X * 2, .1775, .05, W, 0, y, -Z); pl(.05, .1775, Z * 2, W, X, y, 0); pl(.05, .1775, Z * 2, W, -X, y, 0); }
  for (const a of [-1, 1]) for (const b of [-1, 1]) pl(.13, H + .06, .13, D, a * (X + .005), (H + .06) / 2, b * (Z + .005), 0, 0, 0, .02);
  pl(X * 2 - .06, .04, Z * 2 - .06, [.42, .33, .25], 0, .30, 0);                                                         // 箱底（抬高，东西放在上面看得见）
  pl(X * 2 + .16, .06, .09, D, 0, H, Z + .012); pl(X * 2 + .16, .06, .09, D, 0, H, -Z - .012);                          // 箱口压条
  const lid = -1.18, lz = -Z - .03, ly = H + .04; for (let k = 0; k < 4; k++) { const q = .09 + k * .172; pl(X * 2 + .14, .1715, .05, k % 2 ? W : L, 0, ly + Math.sin(-lid) * q, lz - Math.cos(lid) * q, -Math.PI / 2 - lid, 0, 0); } // 盖子往后敞开
  for (const a of [-.46, .46]) pl(.09, .66, .035, D, a, ly + Math.sin(-lid) * .35 + .012, lz - Math.cos(lid) * .35 + .036, -Math.PI / 2 - lid, 0, 0);
  // 左半边搭一块工作板：上面放木槌、铁钩；右半边是箱子里的绳子
  pl(.62, .05, Z * 2 + .10, L, -.31, H + .045, 0, 0, .02, 0); pl(.26, .11, .12, D, -.42, H + .125, .04, 0, .5, 0, .02); g.push(at(part(new THREE.CylinderGeometry(.018, .021, .34, 7), 'white', [.62, .40, .22]), -.27, H + .125, .12, 0, .5 + Math.PI / 2, Math.PI / 2));
  g.push(at(part(new THREE.TubeGeometry(hookPath(1.05), 18, .017, 6), 'iron', [.95, .97, 1]), -.18, H + .09, -.16, Math.PI / 2, 0, .7));
  g.push(...coil(.30, .47, .04, .21, Math.PI / 2), ...coil(.34, .60, -.02, .17, Math.PI / 2 - .12), at(part(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[.36, .62, .10], [.42, .68, .26], [.44, .60, .40], [.43, .38, .43], [.47, .16, .45]].map(([a, b, c]) => new THREE.Vector3(a, b, c))), 16, .021, 6), 'rope', [1, 1, 1], 8), 0, 0, 0)); // 一头搭在箱口外面
  for (const a of [-.40, .40]) g.push(at(part(new THREE.TorusGeometry(.055, .012, 5, 12, Math.PI), 'iron', [.9, .92, .95]), a, .36, Z + .035, Math.PI, 0, 0));
  // 背后的木牌：两根柱子、一块牌、一面橙旗
  for (const a of [-.60, .60]) pl(.085, 2.02, .085, D, a, 1.01, -Z - .42, 0, 0, a * -.02, .018); pl(1.42, .10, .10, D, 0, 2.0, -Z - .42, 0, 0, .012, .02); pl(1.10, .30, .05, L, 0, 1.70, -Z - .37, 0, 0, .008); pl(1.10, .30, .05, W, 0, 1.40, -Z - .37, 0, 0, .008);
  const t = woodTex(), m = new THREE.MeshLambertMaterial({ map: t, vertexColors: true, side: THREE.DoubleSide }); m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse += diffuseColor.rgb * .20;'); };
  const geo = mergeGeometries(g)!; g.forEach((q) => q.dispose()); const o = new THREE.Mesh(geo, m); o.name = 'ch1w_bench'; o.castShadow = o.receiveShadow = true;
  const sm = new THREE.MeshLambertMaterial({ map: signTex(), transparent: true, alphaTest: .3 }); sm.onBeforeCompile = m.onBeforeCompile; const sg = new THREE.Mesh(new THREE.PlaneGeometry(1.04, .60), sm); sg.position.set(0, 1.55, -Z - .338); sg.rotation.z = .008; sg.receiveShadow = true; sg.name = 'ch1w_bench_sign'; o.add(sg);
  return o;
}
