// 第二章新内容的小道具：四根漂木（青苔木、红皮木、白桦木、大枯木）、绳桩、绳子、古碑、石钮、石头路、小水车。
// 木件用第一章木盒那张木纹图（ch1_props.ts 的 propMat，常驻、不释放）；树皮自己画一张小图，四种树皮拼在一起，只用一份材质。
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { at, part, plank, type C3 } from './ch1_bench';
import { bark, join as joinP, low, moss, propMat, rock } from './ch1_props';
import { LOGS, STAKES, type V3 } from './ch2_spots';

export { at, part };
type G = THREE.BufferGeometry;
export const join = (l: G[]) => { const g = mergeGeometries(l)!; l.forEach((q) => q.dispose()); return g; };
/** 和着色器里的 smoothstep 一样：(从, 到, 值)，从可以比到大 */
export const ss = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const rng = (s: number) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };

/** 四种树皮：横向 = 绕着树干一圈，纵向 = 顺着树干；每种占四分之一，最右边一小条是木头断面 */
export function barkTex() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d')!, r = rng(23);
  const base = ['#54452c', '#7a4a3a', '#c9c1ad', '#83766a']; for (let k = 0; k < 4; k++) { g.save(); g.beginPath(); g.rect(k * 256, 0, 256, 512); g.clip(); g.translate(k * 256, 0); g.fillStyle = base[k]; g.fillRect(0, 0, 256, 512);
    const vein = (n: number, dark: string, light: string, w: number) => { for (let i = 0; i < n; i++) { const x = r() * 256, y = r() * 512 - 80, l = 50 + r() * 170; g.strokeStyle = r() < .6 ? dark : light; g.globalAlpha = .18 + r() * .4; g.lineWidth = 1 + r() * w; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + (r() - .5) * 16, y + l * .3, x + (r() - .5) * 16, y + l * .7, x + (r() - .5) * 12, y + l); g.stroke(); } g.globalAlpha = 1; };
    if (k === 0) { vein(170, '#33260f', '#8a6d3f', 5); // 青苔连成一整片，铺在朝上的一面（贴图的左右两边），边缘参差、有几处垂下来
      const w = Array.from({ length: 65 }, () => .20 + r() * .16), wd = (y: number, e: number) => { const t = (y / 512 * 64 + e * 23) % 64, a = Math.floor(t), f = t - a; return (w[a] * (1 - f) + w[(a + 1) % 64] * f) * 256; };
      for (const [grow, col, al] of [[10, '#2c3a16', .85], [0, '#46641f', 1], [-14, '#587c28', .9]] as [number, string, number][]) for (const e of [0, 1]) { g.globalAlpha = al; g.fillStyle = col; g.beginPath(); g.moveTo(e * 256, 0); for (let y = 0; y <= 512; y += 6) g.lineTo(e ? 256 - wd(y, 1) - grow : wd(y, 0) + grow, y); g.lineTo(e * 256, 512); g.fill(); }
      for (let i = 0; i < 5200; i++) { const e = r() < .5, y = r() * 512, d = Math.pow(r(), .8) * (wd(y, e ? 1 : 0) + 12), x = e ? 256 - d : d, q = 1.2 + r() * 2.6; g.globalAlpha = .35 + r() * .45; g.fillStyle = ['#5f8a2c', '#79a03c', '#3f5c1c', '#8fb24c', '#4f7424'][Math.floor(r() * 5)]; g.beginPath(); g.ellipse(x, y, q * .8, q * 1.5, r() * .8 - .4, 0, 7); g.fill(); } g.globalAlpha = 1; }
    if (k === 1) { vein(150, '#45251c', '#a47862', 4); for (let i = 0; i < 90; i++) { const x = r() * 256, y = r() * 512, w = 5 + r() * 15, h = 18 + r() * 62, e = () => (r() - .5) * 7; g.globalAlpha = .28 + r() * .30; g.fillStyle = ['#935c4a', '#633629', '#845040', '#704338', '#8a7466'][Math.floor(r() * 5)]; g.beginPath(); g.moveTo(x + e(), y); g.quadraticCurveTo(x + w + e(), y + h * .2, x + w + e(), y + h * .55); g.quadraticCurveTo(x + w * .7 + e(), y + h, x + w * .3 + e(), y + h); g.quadraticCurveTo(x - w * .4 + e(), y + h * .5, x, y); g.fill(); g.globalAlpha *= .9; g.strokeStyle = '#3a2018'; g.lineWidth = .6 + r() * 1.4; g.stroke(); } g.globalAlpha = 1; }
    if (k === 2) { vein(90, '#a59b84', '#e2dbc8', 4); for (let i = 0; i < 16; i++) { g.globalAlpha = .22; g.fillStyle = r() < .5 ? '#a08a6c' : '#8f9a86'; g.beginPath(); g.ellipse(r() * 256, r() * 512, 14 + r() * 30, 8 + r() * 18, 0, 0, 7); g.fill(); }; for (let i = 0; i < 78; i++) { const x = r() * 256, y = r() * 512, w = 10 + r() * 46; g.globalAlpha = .45 + r() * .35; g.fillStyle = '#4b433b'; g.beginPath(); g.ellipse(x, y, w * .36, 1.0 + r() * 2.6, (r() - .5) * .16, 0, 7); g.fill(); } g.globalAlpha = 1; }
    if (k === 3) { vein(190, '#4b4032', '#c5b69c', 4); for (let i = 0; i < 6; i++) { const x = 20 + r() * 216, y = r() * 512; for (let q = 5; q > 0; q--) { g.globalAlpha = .55; g.fillStyle = q % 2 ? '#5e5143' : '#8c7e6c'; g.beginPath(); g.ellipse(x + (r() - .5) * 3, y, q * 2.4, q * 5.2, 0, 0, 7); g.fill(); } } g.globalAlpha = 1; }
    g.restore(); }
  g.fillStyle = '#efe4d0'; g.fillRect(632, 494, 16, 18); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t;
}
/** 一根漂木：长轴沿 x，中心在原点；有一点弯、有几根断枝，两头看得见年轮 */
export function logGeo(k: number, len: number, r: number): G {
  const q = rng(k * 97 + 5), l: G[] = [], bend = (u: number) => Math.sin(u * Math.PI) * (.10 + .06 * k) * (k % 2 ? 1 : -1), bow = (g: G) => { const p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) + bend(p.getX(i) / len + .5)); return g; };
  const paint = (g: G, u0: number, rep: number, col: C3 = [1, 1, 1]) => { const uv = g.attributes.uv as THREE.BufferAttribute, c = new Float32Array(uv.count * 3); for (let i = 0; i < uv.count; i++) { uv.setXY(i, (k + .02 + .96 * ((uv.getX(i) * .999 + u0) % 1)) / 4, uv.getY(i) * rep); c.set(col, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
  const KN = Array.from({ length: k === 2 ? 3 : 5 }, () => [.15 + .70 * q(), q() * 6.28, .14 + q() * .22] as [number, number, number]), body = new THREE.CylinderGeometry(r * .86, r, len, 16, 30, true) as G; { const p = body.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), y = p.getY(i), u = y / len + .5, knob = KN.reduce((v, [ku, ka, kr]) => { const da = Math.atan2(Math.sin(a - ka), Math.cos(a - ka)), du = (u - ku) * len; return v + kr * Math.exp(-(da * da * 2.6 + du * du * 9)); }, 0), end = ss(0, .035, u) * ss(1, .965, u), m = 1 + (.07 * Math.sin(a * 3 + y * 1.7 + k) + .05 * Math.sin(a * 5 - y * 2.9) + .06 * Math.sin(y * 1.3 + k * 2) + knob + (k === 0 ? .10 * Math.max(0, Math.sin(a * 7 + y * 6) * Math.sin(y * 9 - a * 3)) : 0)) * end - (1 - end) * .05; p.setX(i, p.getX(i) * m); p.setZ(i, p.getZ(i) * m); } body.rotateZ(Math.PI / 2); body.rotateX(-Math.PI / 2); } bow(body); body.computeVertexNormals(); { const N = body.attributes.normal as THREE.BufferAttribute, w = 17; for (let j = 0; j <= 30; j++) { const a = j * w, b = a + 16, n = [N.getX(a) + N.getX(b), N.getY(a) + N.getY(b), N.getZ(a) + N.getZ(b)], q = Math.hypot(...n) || 1; for (const e of [a, b]) N.setXYZ(e, n[0] / q, n[1] / q, n[2] / q); } } l.push(paint(body.toNonIndexed() as G, 0, len / 3.2)); body.dispose();
  for (let i = 0; i < (k === 3 ? 6 : 3); i++) { const u = .16 + .68 * q(), h = (k === 3 ? .42 : .26) + q() * .3, b = new THREE.CylinderGeometry(r * .16, r * .30, h, 7, 1).toNonIndexed() as G, a = (q() - .5) * 2.6; paint(b, .3, .3); b.translate(0, h / 2 + r * .72, 0); b.rotateZ((q() - .5) * .9); b.rotateX(a); b.translate((u - .5) * len, 0, 0); l.push(bow(b)); }
  for (const s of [-1, 1]) for (const [f, col, o] of [[.98, [1.18, .86, .55], 0], [.62, [.86, .58, .34], .004], [.46, [1.10, .80, .50], .008], [.18, [.74, .48, .28], .012]] as [number, C3, number][]) { const e = new THREE.CircleGeometry(r * (s < 0 ? .86 : 1) * f, 16).toNonIndexed() as G; paint(e, 0, .001, col); { const uv = e.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < uv.count; i++) uv.setXY(i, 2.5 / 4, .013); } e.rotateY(s * Math.PI / 2); e.translate(s * (len / 2 + o), 0, 0); l.push(bow(e)); }
  l.forEach((g, i) => { if (i) g.computeVertexNormals(); const N = g.attributes.normal, c = g.attributes.color as THREE.BufferAttribute; for (let i = 0; i < N.count; i++) { const m = .62 + .38 * ss(-.75, .35, N.getY(i)); c.setXYZ(i, c.getX(i) * m, c.getY(i) * m, c.getZ(i) * m); } }); const out = join(l); out.computeBoundingSphere(); return out;
}
/** 岸边的绳桩：木桩、一圈绳、一块小木牌；整套一次画 */
export function stakes(knobs: [number, number][]) {
  const l: G[] = [], ring = new THREE.CylinderGeometry(.093, .093, .002, 12);
  for (const s of STAKES) { const [x, z] = s.at, d = s.side === 'west' ? 1 : -1, X = x + d * .18, sd = Math.abs(x + z), b = new THREE.CylinderGeometry(.098, .118, 1.06, 12, 5), p = b.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), m = 1 + .05 * Math.sin(a * 3 + p.getY(i) * 6 + sd) + .04 * Math.sin(a * 5 + sd); p.setX(i, p.getX(i) * m); p.setZ(i, p.getZ(i) * m); } b.computeVertexNormals();
    l.push(at(low(b, 'bark', [.86, .80, .72], { swap: true, u0: sd * .37, ru: 1.2, rv: 2, k: (_x, y) => .5 + .5 * Math.min(1, (y + .53) / .5) }), X, .45, z, .03 * Math.sin(sd * 3), sd, .04 * Math.cos(sd * 5)), at(low(ring.clone(), 'ring', [1, .95, .86]), X, .984, z));
    for (let k = 0; k < 4; k++) l.push(at(part(new THREE.TorusGeometry(.122, .021, 6, 16), 'rope', [.88, .82, .70], 7), X, .62 + k * .040, z, Math.PI / 2 + .04 * Math.sin(k * 2 + sd), 0, 0)); l.push(at(part(new THREE.CylinderGeometry(.017, .012, .20, 6), 'rope', [.88, .82, .70], 3), X + .125 * Math.sin(sd), .56, z + .125 * Math.cos(sd), .15)); }
  // 石钮的矮石座：和绳桩合成一件，少画一次
  for (const [x, z] of knobs) l.push(at(rock(.62, .50, .38, 26, x, [.40, .39, .37]), x, -.02, z, 0, x), at(rock(.40, .385, .045, 24, x + 2, [.28, .28, .27]), x, .335, z));
  ring.dispose(); const m = new THREE.Mesh(joinP(l), propMat()); m.name = 'ch2x_stakes'; m.castShadow = m.receiveShadow = true; return m;
}
/** 绳子：几段合成一次画。set(第几段, 从, 到)；没设的不画 */
export class Ropes {
  im: THREE.InstancedMesh; private o = new THREE.Object3D(); private n = 0; private a = new THREE.Vector3(); private b = new THREE.Vector3(); private geo: G; private mat: THREE.Material;
  constructor(max: number) { this.geo = joinP([part(new THREE.CylinderGeometry(.034, .034, 1, 8, 6, true), 'rope', [.86, .80, .68], 2)]); { const u = this.geo.attributes.uv as THREE.BufferAttribute, p = this.geo.attributes.position; for (let i = 0; i < u.count; i++) { const v = ((p.getY(i) + .5) * 3) % 1; u.setXY(i, .78 + .19 * v, .5 + .5 * (.66 + .30 * (.5 + .5 * Math.sin(Math.atan2(p.getZ(i), p.getX(i)))))); } } this.geo.rotateX(Math.PI / 2); this.mat = propMat(); this.im = new THREE.InstancedMesh(this.geo, this.mat, max); this.im.name = 'ch2x_ropes'; this.im.frustumCulled = false; this.im.count = 0; }
  begin() { this.n = 0; }
  /** 两点之间的一段；sag = 中间垂下去多少（分成 4 截） */
  add(p: THREE.Vector3, q: THREE.Vector3, sag = 0) { const N = sag > .01 ? 5 : 1; for (let i = 0; i < N; i++) { const f = (k: number, v: THREE.Vector3) => { v.lerpVectors(p, q, k); v.y -= sag * 4 * k * (1 - k); return v; }; f(i / N, this.a); f((i + 1) / N, this.b); if (this.n >= this.im.instanceMatrix.count) return; this.o.position.copy(this.a).add(this.b).multiplyScalar(.5); this.o.scale.set(1, 1, this.a.distanceTo(this.b) * 1.02); this.o.lookAt(this.b); this.o.updateMatrix(); this.im.setMatrixAt(this.n++, this.o.matrix); } }
  end() { this.im.count = this.n; this.im.visible = this.n > 0; this.im.instanceMatrix.needsUpdate = true; }
  dispose() { this.geo.dispose(); this.im.dispose(); }
}
/** 石头上刻的字和画：画在透明小片上，贴在石头前面 */
export function carve(w: number, h: number, draw: (g: CanvasRenderingContext2D, W: number, H: number) => void) {
  const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w); const g = c.getContext('2d')!; draw(g, c.width, c.height); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.name = 'ch2x_carve'; return m;
}
/** 刻在凹凸石头上的画：小片的每个点都贴到石头表面。at = 画的中心（本章坐标），yaw = 画朝哪边 */
export function carveOn(rock: THREE.Object3D, c: V3, yaw: number, w: number, h: number, draw: (g: CanvasRenderingContext2D, W: number, H: number) => void, O: THREE.Vector3) {
  const m = carve(w, h, draw), G = new THREE.PlaneGeometry(w, h, 10, 10), p = G.attributes.position as THREE.BufferAttribute, n = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), u = new THREE.Vector3(Math.cos(yaw), 0, -Math.sin(yaw)), R = new THREE.Raycaster(), v = new THREE.Vector3(); m.geometry.dispose(); m.geometry = G; let hit = 0;
  for (let i = 0; i < p.count; i++) { v.set(c[0], c[1], c[2]).addScaledVector(u, p.getX(i)); v.y += p.getY(i); R.set(v.clone().addScaledVector(n, 2).add(O), n.clone().negate()); const q = R.intersectObject(rock, true)[0]; if (q) { hit++; v.copy(q.point).sub(O).addScaledVector(n, .014); } p.setXYZ(i, v.x, v.y, v.z); } if (!hit) return null; G.computeVertexNormals(); G.computeBoundingSphere(); return m;
}
/** 年代久了：刻痕磨掉一点一点 */
export const wear = (g: CanvasRenderingContext2D, W: number, H: number, sd: number) => { const r = rng(sd); g.save(); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 260; i++) { g.globalAlpha = .10 + r() * .45; g.beginPath(); g.ellipse(r() * W, r() * H, 1 + r() * W * .014, 1 + r() * W * .008, r() * 3, 0, 7); g.fill(); } g.restore(); };
export const leafCut = (g: CanvasRenderingContext2D, W: number, H: number) => { g.lineJoin = g.lineCap = 'round'; const line = (w: number, c: string, o: number) => { g.save(); g.translate(o, o); g.strokeStyle = c; g.lineWidth = W * w; g.beginPath(); g.moveTo(W * .24, H * .80); g.bezierCurveTo(W * .10, H * .30, W * .50, H * .10, W * .82, H * .14); g.bezierCurveTo(W * .84, H * .52, W * .62, H * .92, W * .24, H * .80); g.moveTo(W * .24, H * .80); g.quadraticCurveTo(W * .46, H * .50, W * .72, H * .28); g.stroke(); g.restore(); }; line(.050, 'rgba(240,234,214,.45)', W * .012); line(.046, 'rgba(48,48,42,.80)', 0); line(.024, 'rgba(158,132,86,.65)', W * .003); wear(g, W, H, 5); };
/** 石钮：矮石座上一块能按下去的圆石，刻着叶子。两岸各一个，三次画完；press(第几个, 陷下去多少) */
export class Knobs {
  o = new THREE.Group(); private cap: THREE.InstancedMesh; private leaf: THREE.InstancedMesh; private m = new THREE.Matrix4();
  constructor(private at2: [number, number][], own: (...l: { dispose(): void }[]) => void) {
    const n = at2.length, cg = joinP([rock(.335, .315, .20, 28, 7.7, [.50, .49, .45]), at(low(new THREE.TorusGeometry(.262, .012, 5, 30), 'stone', [.22, .22, .21]), 0, .204, 0, Math.PI / 2)]);
    const l = carve(.44, .44, leafCut), lg = l.geometry.rotateX(-Math.PI / 2), lm = l.material as THREE.MeshLambertMaterial; this.cap = new THREE.InstancedMesh(cg, propMat(), n); this.leaf = new THREE.InstancedMesh(lg, lm, n); this.cap.name = 'ch2x_caps'; this.leaf.name = 'ch2x_leaves'; this.cap.castShadow = this.cap.receiveShadow = true; this.o.add(this.cap, this.leaf); own(cg, lg, lm, lm.map!, this.cap, this.leaf); at2.forEach((_, i) => this.press(i, 0)); this.cap.computeBoundingSphere(); this.leaf.computeBoundingSphere();
  }
  press(i: number, d: number) { const [x, z] = this.at2[i]; this.cap.setMatrixAt(i, this.m.makeRotationY(i * 1.3).setPosition(x, .335 - d, z)); this.leaf.setMatrixAt(i, this.m.makeTranslation(x, .552 - d, z)); this.cap.instanceMatrix.needsUpdate = this.leaf.instanceMatrix.needsUpdate = true; }
}
/** 小水车：八片木桨、两个圆箍、一根轴（轴沿 z） */
export function wheel() {
  const l: G[] = [], R = .40; for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; l.push(at(plank(.045, .20, .30, [1.0, .84, .62], k + 1, .008), Math.sin(a) * R * .86, Math.cos(a) * R * .86, 0, 0, 0, -a)); if (k % 2 === 0) for (const z of [-.12, .12]) l.push(at(plank(R * 1.72, .045, .035, [.80, .62, .44], k + 9, .006), 0, 0, z, 0, 0, a + Math.PI / 8)); }
  for (const z of [-.12, .12]) l.push(at(part(new THREE.TorusGeometry(R * .74, .028, 6, 24), 'iron', [1.35, .92, .42]), 0, 0, z)); l.push(at(part(new THREE.CylinderGeometry(.035, .035, .56, 8), 'iron', [.62, .62, .60]), 0, 0, 0, Math.PI / 2));
  const m = new THREE.Mesh(joinP(l), propMat()); m.name = 'ch2x_wheel'; m.castShadow = true; return m;
}
/** 架小水车的木架：两根开叉的短桩 */
export function stand() {
  const l: G[] = [], C: C3 = [.62, .56, .50], stick = (h: number, r0: number, r1: number, sd: number) => bark(new THREE.CylinderGeometry(r1, r0, h, 8, 3), C, sd);
  for (const z of [-.25, .25]) l.push(at(stick(.62, .055, .046, 3 + z), 0, .31, z), at(stick(.22, .036, .026, 5 + z), -.065, .69, z, 0, 0, .36), at(stick(.22, .036, .026, 6 + z), .065, .69, z, 0, 0, -.36), at(low(new THREE.CircleGeometry(.026, 8), 'ring', [.9, .85, .78]), -.104, .793, z, -Math.PI / 2, .36), at(low(new THREE.CircleGeometry(.026, 8), 'ring', [.9, .85, .78]), .104, .793, z, -Math.PI / 2, -.36), at(at(stick(.72, .050, .046, 8 + z), 0, 0, 0, 0, 0, Math.PI / 2), 0, .05, z), at(part(new THREE.TorusGeometry(.058, .014, 5, 12), 'rope', [.8, .74, .62], 5), 0, .57, z, Math.PI / 2), at(part(new THREE.TorusGeometry(.058, .014, 5, 12), 'rope', [.8, .74, .62], 5), 0, .595, z, Math.PI / 2 + .1));
  l.push(at(at(stick(.62, .034, .030, 11), 0, 0, 0, Math.PI / 2), .20, .09, 0), at(at(stick(.62, .034, .030, 12), 0, 0, 0, Math.PI / 2), -.20, .09, 0)); return joinP(l);
}
export const lerp3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
export const logLen = (i: number) => { const { a, b } = LOGS[i]; return Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); };
