// 第七章：大树吊在半空时，从石头底下垂到八个人手里的八条老树根（用户 12-30 21:35：太亮太橙，像麻花绳，上头平平切断）。
// 两头的位置照 chapter7_shell.ts 的 hang() 算，玩法不动；树一截一截落下来时重新算形状，所以粗细和树皮不会被压扁拉长。
// 每条：一根主根、五股小根绕着它、上端五条粗根扒在石头上、沿途十几根细须。三角面比原来的少一半。
import * as THREE from 'three';
import type { Ch7Art } from './ch7_art';
import type { Ch7Play } from './chapter7_play';
import { PIT, PIT_R, SEATS } from './ch7_layout';
import { mat7, SUN7 } from './ch7_mat';

const cl = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ss = (a: number, b: number, x: number) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); }, h2 = (x: number, y: number) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const AZ = 96, PO = 48, C = new THREE.Vector3(0, -2.2, 0), V = () => new THREE.Vector3();
export class Hang7 {
  private mesh: THREE.Mesh; private S = new Float32Array(AZ * PO); private ty = 1e9; private n = 0; private pos!: THREE.BufferAttribute; private nor!: THREE.BufferAttribute; private aL!: THREE.BufferAttribute; private aU!: THREE.BufferAttribute; private aC!: THREE.BufferAttribute; private aM!: THREE.BufferAttribute; private aS!: THREE.BufferAttribute; private I: number[] | null = [];
  constructor(A: Ch7Art, private P: Ch7Play) {
    this.map((A.clod as THREE.Mesh).geometry); const m = mat7(A.U); m.vertexShader = m.vertexShader.replace('attribute vec2 aU;', 'attribute vec2 aU, aS;').replace('vec3 p = position;', 'vec3 p = position; p.x += sin(uT * .8 + aS.y) * .08 * aS.x; p.z += cos(uT * .63 + aS.y) * .05 * aS.x;'); P.track(m);
    const g = P.track(new THREE.BufferGeometry()), N = 20000, mk = (k: string, s: number) => { const b = new THREE.BufferAttribute(new Float32Array(N * s), s); g.setAttribute(k, b); return b; }; this.pos = mk('position', 3); this.nor = mk('normal', 3); this.aL = mk('aL', 4); this.aU = mk('aU', 2); this.aC = mk('aC', 4); this.aM = mk('aM', 4); this.aS = mk('aS', 2);
    this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'c7a_hang'; this.mesh.frustumCulled = false; this.build(10.5); g.setIndex(this.I!); this.I = null; this.ty = 1e9;
    for (const k of Object.keys(g.attributes)) { const b = g.attributes[k] as THREE.BufferAttribute; const c = new THREE.BufferAttribute((b.array as Float32Array).slice(0, this.n * b.itemSize), b.itemSize); g.setAttribute(k, c); } this.pos = g.attributes.position as THREE.BufferAttribute; this.nor = g.attributes.normal as THREE.BufferAttribute; this.aL = g.attributes.aL as THREE.BufferAttribute; this.aU = g.attributes.aU as THREE.BufferAttribute; this.aC = g.attributes.aC as THREE.BufferAttribute; this.aM = g.attributes.aM as THREE.BufferAttribute; this.aS = g.attributes.aS as THREE.BufferAttribute;
    A.skin(P.sh.roots, []); P.sh.tree.add(this.mesh);
  }
  /** 石头底面有多鼓：从中心往每个方向量一次，树根好贴着它走 */
  private map(g: THREE.BufferGeometry) {
    const S = this.S, W = new Float32Array(AZ * PO), p = g.attributes.position, ix = g.index!, a = V(), b = V(), c = V(), q = V(); for (let i = 0; i < ix.count; i += 3) { a.fromBufferAttribute(p, ix.getX(i)); b.fromBufferAttribute(p, ix.getX(i + 1)); c.fromBufferAttribute(p, ix.getX(i + 2)); for (let u = 0; u <= 4; u++) for (let v = 0; v <= 4 - u; v++) { q.copy(a).multiplyScalar(u / 4).addScaledVector(b, v / 4).addScaledVector(c, 1 - (u + v) / 4).sub(C); const r = q.length(), k = (Math.floor((Math.atan2(q.x, q.z) / 6.28318531 + 1) * AZ) % AZ) + AZ * Math.min(PO - 1, Math.floor(Math.acos(cl(q.y / r, -1, 1)) / Math.PI * PO)); S[k] += r; W[k]++; } }
    for (let k = 0; k < S.length; k++) if (W[k]) S[k] /= W[k];
    for (let t = 0; t < 6; t++) for (let j = 0; j < PO; j++) for (let i = 0; i < AZ; i++) if (!S[j * AZ + i]) S[j * AZ + i] = Math.max(S[j * AZ + (i + 1) % AZ], S[j * AZ + (i + AZ - 1) % AZ], S[Math.min(PO - 1, j + 1) * AZ + i]);
  }
  private rock(d: THREE.Vector3) { const u = (Math.atan2(d.x, d.z) / 6.28318531 + 1) % 1 * AZ - 0.5, v = cl(Math.acos(cl(d.y / d.length(), -1, 1)) / Math.PI * PO - 0.5, 0, PO - 1.001), i = Math.floor(u), j = Math.floor(v), p = u - i, q = v - j, S = this.S, s = (a: number, b: number) => S[b * AZ + (a + AZ) % AZ]; return (s(i, j) * (1 - p) + s(i + 1, j) * p) * (1 - q) + (s(i, j + 1) * (1 - p) + s(i + 1, j + 1) * p) * q; }
  /** 一根管子：path 是一串点，rad 每点多粗；K = 几边 */
  private tube(L: THREE.Vector3[], rad: (u: number) => number, K: number, seed: number, tone: number, moss: number, sway: (u: number) => number, dark: (u: number) => number) {
    const n = L.length, d = V(), e = V(), w = V(), t = V(), o = this.n; e.set(0.31, 0.17, 0.93); let len = 0; for (let i = 0; i < n; i++) {
      d.copy(L[Math.min(n - 1, i + 1)]).sub(L[Math.max(0, i - 1)]).normalize(); e.addScaledVector(d, -e.dot(d)).normalize(); w.copy(d).cross(e); if (i) len += L[i].distanceTo(L[i - 1]); const u = i / (n - 1), r0 = rad(u), dk = dark(u);
      for (let k = 0; k <= K; k++) { const a = k / K * 6.28318531, kn = 1 + (K > 5 ? 0.16 * Math.sin(a * 3 + seed + u * 5) + 0.10 * Math.sin(a * 2 - seed * 2 + u * 13) + 0.12 * (h2(seed * 7 + i, 3) - 0.5) : 0), j = this.n++; t.copy(e).multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)); this.pos.setXYZ(j, L[i].x + t.x * r0 * kn, L[i].y + t.y * r0 * kn, L[i].z + t.z * r0 * kn); this.nor.setXYZ(j, t.x, t.y, t.z);
        const up = t.y * 0.5 + 0.5, s = tone * (0.88 + 0.24 * h2(seed + i * 0.13, 5)) * (0.90 + 0.18 * up); this.aL.setXYZW(j, 0.84 * Math.sqrt(dk * (0.62 + 0.38 * up)), 0, 0.92 * Math.sqrt(cl(t.dot(SUN7), 0, 1) * dk), 0); this.aU.setXY(j, k / K * Math.max(1, Math.round(r0 * 9)), len * 0.62 + seed * 0.37); this.aC.setXYZW(j, 0.58 * s, 0.505 * s, 0.435 * s, 0.05); this.aM.setXYZW(j, 3, 5, 255 * cl(moss * ss(0.55, 0.0, u) * (0.25 + 0.95 * up) * (0.6 + 0.8 * h2(seed + i, 9))), 0); this.aS.setXY(j, sway(u), seed);
        if (this.I && i && k < K) { const A = o + (i - 1) * (K + 1) + k, B = A + 1; this.I.push(A, B, A + K + 1, B, B + K + 1, A + K + 1); } } }
  }
  private build(ty: number) {
    this.n = 0; const A = V(), B = V(), H = V(), N = V(), d = V(), q = V(); SEATS.forEach((p, i) => {
      const x = p[0] - PIT[0], z = p[1] - PIT[1], k = (PIT_R + 1.1) / Math.hypot(x, z); A.set(x * 0.32, -1.6, z * 0.32); B.set(x * k, ty > 20 ? (i % 4 ? -9 - i : 1.4 - ty) : 0.95 - ty, z * k); d.copy(B).sub(A); const L0 = d.length(); d.normalize(); H.copy(A); for (let s = 0; s < L0 * 0.8; s += 0.06) { H.copy(A).addScaledVector(d, s); q.copy(H).sub(C); if (q.length() > this.rock(q) - 0.02) break; } // 从石头哪里钻出来
      q.copy(H).sub(C); const rr = (v: THREE.Vector3) => this.rock(v), out = V().set(x, 0, z).normalize(), side = V().set(out.z, 0, -out.x); N.copy(q).normalize(); const Ln = B.distanceTo(H), sd = i * 3.7 + 1, bend = Math.min(0.5, Ln * 0.07);
      const c1 = V().copy(H).addScaledVector(N, 0.35).addScaledVector(d, Ln * 0.26).add(V().set(0, -bend, 0)), c2 = V().copy(B).addScaledVector(d, -Ln * 0.28).addScaledVector(side, (h2(i, 2) - 0.5) * bend * 1.6).add(V().set(0, bend * 0.35, 0)), P0 = V().copy(H).addScaledVector(N, -0.45);
      const at = (u: number) => { const a = 1 - u, o = V().copy(P0).multiplyScalar(a * a * a).addScaledVector(c1, 3 * a * a * u).addScaledVector(c2, 3 * a * u * u).addScaledVector(B, u * u * u), w = Math.sin(Math.PI * u) * Math.min(1, Ln / 5); return o.addScaledVector(side, w * (0.13 * Math.sin(u * 9 + sd) + 0.05 * Math.sin(u * 23 + sd * 2))).addScaledVector(out, w * 0.10 * Math.sin(u * 11 + sd * 3)); };
      const sway = (u: number) => u * u, shade = (u: number) => 0.42 + 0.58 * ss(0.02, 0.32, u), main = (u: number) => 0.285 * (1 - 0.86 * Math.max(0, (u - 0.10) / 0.90) ** 0.80) + 0.09 * ss(0.20, 0.03, u) /* 上头和原来的模型一样粗（外沿半径 0.37 左右），越往下越细（用户 12-30 22:20、22:21） */;
      const M = Array.from({ length: 27 }, (_, j) => at(j / 26)); this.tube(M, main, 10, sd, 1.0, 0.5, sway, shade);
      // 五股小根：绕着主根，快到底的时候散开、垂下去
      for (let s = 0; s < 5; s++) { const ph = s * 1.257 + sd, tw = 6 + s * 0.8, L: THREE.Vector3[] = []; for (let j = 0; j < 27; j++) { const u = 0.05 + 0.95 * j / 26, o = at(u), a = ph + u * tw + 0.5 * Math.sin(u * 8 + ph), fr = ss(0.88, 1, u), gap = 0.94 + 0.34 * Math.max(0, Math.sin(u * 14 + ph * 2)) ** 3 + fr * 1.1, r = main(u) * gap + 0.012; q.copy(side).multiplyScalar(Math.cos(a)).addScaledVector(out, Math.sin(a)); o.addScaledVector(q, r); o.y -= fr * fr * (0.30 + 0.22 * h2(i, s)); L.push(o); } this.tube(L, (u) => (0.105 - 0.011 * s) * (1 - 0.78 * u) + 0.008, 6, ph + 3, 1.12 + s * 0.08, 0.35, sway, shade); }
      // 上端：五条粗根扒在石头上，尖头钻回石头里
      const T1 = V().copy(side), T2 = V().copy(N).cross(T1).normalize(); T1.copy(T2).cross(N).normalize(); for (let f = 0; f < 5; f++) { const a = f * 1.2566 + 0.5 * (h2(i, f + 20) - 0.5) + 0.3, R = 0.95 + 0.75 * h2(i, f + 30), s0 = at(0.10 + 0.03 * h2(i, f)), L: THREE.Vector3[] = []; for (let j = 0; j < 9; j++) { const u = j / 8, e = V().copy(H).addScaledVector(T1, Math.cos(a + u * 0.5 * (h2(i, f + 40) - 0.5)) * R * u).addScaledVector(T2, Math.sin(a + u * 0.5 * (h2(i, f + 40) - 0.5)) * R * u); q.copy(e).sub(C); const s = rr(q) - 0.01 - 0.30 * ss(0.62, 1, u) + 0.03 * Math.sin(u * 9 + f); e.copy(C).addScaledVector(q.normalize(), s); L.push(e.lerp(s0, (1 - ss(0, 0.34, u)))); } this.tube(L, (u) => 0.175 * (1 - 0.74 * u) * (0.8 + 0.4 * h2(i, f + 50)), 7, a + i, 1.0, 0.7, () => 0, () => 0.50); }
      // 细须
      for (let f = 0; f < 13; f++) { const u0 = 0.10 + 0.84 * (f + h2(i, f + 60)) / 13, o = at(u0), a = f * 2.4 + i, l = (0.22 + 0.55 * h2(i, f + 70) ** 2) * (0.7 + 0.6 * u0), L: THREE.Vector3[] = []; q.copy(side).multiplyScalar(Math.cos(a)).addScaledVector(out, Math.sin(a)); for (let j = 0; j < 6; j++) { const u = j / 5; L.push(V().copy(o).addScaledVector(q, main(u0) * 0.8 + l * 0.42 * Math.sin(u * 1.7) + 0.03 * Math.sin(u * 8 + f)).add(V().set(0, -l * u * u * 1.05, 0))); } this.tube(L, (u) => 0.024 * (1 - 0.8 * u) + 0.003, 4, a, 1.35, 0, () => u0 * u0, () => shade(u0)); }
    });
  }
  update() {
    const P = this.P, on = P.sh.roots.visible && P.sh.place === 'ground'; this.mesh.visible = on; if (!on) return; const ty = P.sh.treeNow; if (Math.abs(ty - this.ty) < 0.015) return; this.ty = ty; this.build(ty); for (const b of [this.pos, this.nor, this.aL, this.aU, this.aC, this.aM, this.aS]) b.needsUpdate = true;
  }
}
