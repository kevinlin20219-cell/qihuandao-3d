// 樱花岛地上的花瓣：一片片真的花瓣铺在地上，有人走过就被脚踢起来，往前、往两边飘开，打着转落下。
// 踩过的地方露出浅浅一道泥地（地面着色器里读 tW 这张小图），树上一直有花瓣落下来，过一会儿又补上。
// 只有离脚近的、正在飞的花瓣才算；躺着不动的不花时间。
import * as THREE from 'three';
import type { Ch7Play } from './chapter7_play';
import { ISLE, ISLE_R, SAKURA } from './ch7_layout';
import { FOG, SHADE, type Uni } from './ch7_mat';

const HALF = 8.4, NG = 128, NW = 168, CELL = 0.4, NC = Math.ceil((HALF * 2) / CELL);
const rnd = Math.random, clamp = THREE.MathUtils.clamp;
/** 一片花瓣：尖上有缺口、中间凹下去；八个三角面 */
function petalGeo() {
  const O = [[0, 0], [0.30, 0.30], [0.70, 0.40], [1, 0.17], [0.87, 0], [1, -0.17], [0.70, -0.40], [0.30, -0.30]], P = [0.52, -0.05, 0], I: number[] = []; O.forEach(([u, v], i) => { P.push(u, 0.10 * (v * v * 4 + (u - 0.5) ** 2 * 0.9), v); I.push(0, 1 + i, 1 + ((i + 1) % 8)); }); for (let i = 0; i < P.length; i += 3) P[i] -= 0.5;
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g;
}
const VS = `
attribute vec4 aP, aR, aS; varying vec3 vW, vN, vC; varying vec4 vL; uniform vec4 uFeet[8];
#include <common>
#include <shadowmap_pars_vertex>
void main() {
  float sy = sin(aR.x), cy = cos(aR.x), sp = sin(aR.y), cp = cos(aR.y), sr = sin(aR.z), cr = cos(aR.z); mat3 Y = mat3(cy, 0., -sy, 0., 1., 0., sy, 0., cy), X = mat3(1., 0., 0., 0., cp, sp, 0., -sp, cp), Z = mat3(cr, sr, 0., -sr, cr, 0., 0., 0., 1.), M = Y * X * Z;
  vec3 p = M * (position * aP.w) + aP.xyz, n = M * normalize(vec3(-position.x * .35, 1., -position.z * .9)); vec4 worldPosition = modelMatrix * vec4(p, 1.); vW = worldPosition.xyz; vN = n; vL = aS; float t = aR.w; vC = mix(mix(vec3(.88, .32, .48), vec3(.96, .52, .66), min(t * 2., 1.)), vec3(1., .72, .81), max(t * 2. - 1., 0.)); vC *= .86 + .16 * smoothstep(-.5, .4, position.x);
  float o = 0.; for (int i = 0; i < 8; i++) { vec3 q = vW - uFeet[i].xyz; o = max(o, exp(-dot(q.xz, q.xz) * 8.) * .42 * smoothstep(.5, .0, abs(q.y))); } vC *= (1. - o) * (1. + .55 * smoothstep(.06, .30, aP.y));
  vec3 transformedNormal = normalMatrix * n;
  #include <shadowmap_vertex>
  gl_Position = projectionMatrix * viewMatrix * worldPosition; if (distance(vW, cameraPosition) < 1.1) gl_Position = vec4(0., 0., 9., 1.); // 贴着镜头飘的那几片不画，不然是一大块粉色
}`;
const FS = `
uniform vec3 uSky, uGnd, uSun, uLamp; uniform float uG[32]; varying vec3 vW, vN, vC; varying vec4 vL;
#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
${FOG}
${SHADE}
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW); if (!gl_FrontFacing) N = -N; float k = uG[int(vL.w + .5) & 31], sh = shade7(), S = vL.z * sh * (.35 + .65 * abs(dot(N, uL)));
  vec3 c = vC * (mix(uGnd, uSky, N.y * .5 + .5) * vL.x * mix(.62, 1., sh) + uSun * S + uLamp * pow(max(vL.y, 0.), .82) * k); c += vC * vec3(.17, .10, .12) * min(1., .35 + dot(uSky, vec3(.5))); c += vC * uSun * vL.z * sh * .35 * pow(max(dot(-V, uL), 0.), 2.);
  gl_FragColor = vec4(fogged(c, vW), 1.);
}`;

export class Petals {
  mesh: THREE.Mesh; private n: number; private aP: THREE.InstancedBufferAttribute; private aR: THREE.InstancedBufferAttribute; private aS: THREE.InstancedBufferAttribute;
  /** 速度、转速：每片六个数 */ private v: Float32Array; private st: Uint8Array; private ph: Float32Array;
  private H = new Float32Array(NG * NG); private D = new Float32Array(NG * NG); private L = new Float32Array(NG * NG * 4); private head = new Int32Array(NC * NC); private next: Int32Array; private air: number[] = [];
  private w = new Float32Array(NW * NW); private wB = new Uint8Array(NW * NW); private wT: THREE.DataTexture; private wOn = false; private wDirty = false; private wAge = 0; private feet = new Float32Array(16 * 3).fill(1e9); private drop = 0; private more = 0; private c = ISLE.cherry; private E = new THREE.Vector3();
  constructor(private U: Uni, private P: Ch7Play, ground: THREE.BufferGeometry, own: <T extends { dispose(): void }>(o: T) => T) {
    this.field(ground); const low = new URLSearchParams(location.search).get('quality') === 'low', n = (this.n = low ? 1000 : 2500), g = own(petalGeo()), at = (k: string) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; };
    this.aP = at('aP'); this.aR = at('aR'); this.aS = at('aS'); g.instanceCount = n; this.v = new Float32Array(n * 6); this.st = new Uint8Array(n); this.ph = new Float32Array(n); this.next = new Int32Array(n).fill(-1); this.head.fill(-1);
    for (let i = 0; i < n; i++) { this.ph[i] = rnd() * 6.283; this.aP.array[i * 4 + 3] = 0.058 + 0.036 * rnd(); this.aR.array[i * 4 + 3] = rnd(); this.seat(i); }
    const m = own(new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.clone(THREE.UniformsLib.lights), ...U }, vertexShader: VS, fragmentShader: FS, lights: true, side: THREE.DoubleSide })); this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.receiveShadow = true; this.mesh.name = 'c7a_petals';
    const t = (this.wT = own(new THREE.DataTexture(this.wB, NW, NW, THREE.RedFormat))); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; U.tW.value = t; U.uWa.value.set(this.c[0], this.c[1], 1 / (HALF * 2), 0.72);
  }
  /** 从做好的地面模型里读出：每一格多高、铺了多少花瓣、烘好的光 */
  private field(g: THREE.BufferGeometry) {
    const p = g.getAttribute('position'), m = g.getAttribute('aM'), l = g.getAttribute('aL'), I = g.index!.array, [cx, cz] = this.c, s = NG / (HALF * 2), H = this.H; H.fill(-99);
    for (let i = 0; i < I.length; i += 3) { const q = [I[i], I[i + 1], I[i + 2]], X = q.map((k) => (p.getX(k) - cx + HALF) * s - 0.5), Z = q.map((k) => (p.getZ(k) - cz + HALF) * s - 0.5), d = (Z[1] - Z[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Z[0] - Z[2]); if (Math.abs(d) < 1e-9) continue;
      for (let z = Math.max(0, Math.ceil(Math.min(...Z) - 0.01)); z <= Math.min(NG - 1, Math.max(...Z) + 0.01); z++) for (let x = Math.max(0, Math.ceil(Math.min(...X) - 0.01)); x <= Math.min(NG - 1, Math.max(...X) + 0.01); x++) { const a = ((Z[1] - Z[2]) * (x - X[2]) + (X[2] - X[1]) * (z - Z[2])) / d, b = ((Z[2] - Z[0]) * (x - X[2]) + (X[0] - X[2]) * (z - Z[2])) / d, c = 1 - a - b; if (a < -0.02 || b < -0.02 || c < -0.02) continue; const o = z * NG + x, w = [a, b, c], mx = (f: (k: number) => number) => w[0] * f(q[0]) + w[1] * f(q[1]) + w[2] * f(q[2]);
        H[o] = mx((k) => p.getY(k)); this.D[o] = m.getX(q[0]) === 8 ? 1 - mx((k) => m.getZ(k)) / 255 : 0; const e = (k: number, j: number) => l.getComponent(k, j) ** 2; this.L[o * 4] = mx((k) => e(k, 0)) * 1.25; this.L[o * 4 + 1] = mx((k) => e(k, 1)) * 4; this.L[o * 4 + 2] = mx((k) => e(k, 2)) * 1.25; this.L[o * 4 + 3] = Math.round(l.getComponent(q[0], 3) * 255); } }
  }
  private at(x: number, z: number) { const s = NG / (HALF * 2), i = clamp(Math.floor((x - this.c[0] + HALF) * s), 0, NG - 1), j = clamp(Math.floor((z - this.c[1] + HALF) * s), 0, NG - 1); return j * NG + i; }
  private cell(x: number, z: number) { const i = clamp(Math.floor((x - this.c[0] + HALF) / CELL), 0, NC - 1), j = clamp(Math.floor((z - this.c[1] + HALF) / CELL), 0, NC - 1); return j * NC + i; }
  private light(i: number, o: number) { const S = this.aS.array, L = this.L; for (let k = 0; k < 4; k++) S[i * 4 + k] = L[o * 4 + k]; }
  /** 找个铺花瓣的地方躺下 */
  private seat(i: number) { const A = this.aP.array; for (let t = 0; t < 60; t++) { const a = rnd() * 6.283, r = (ISLE_R - 0.15) * Math.sqrt(rnd()), x = this.c[0] + Math.sin(a) * r, z = this.c[1] + Math.cos(a) * r, o = this.at(x, z); if (this.H[o] < -9) continue; A[i * 4] = x; A[i * 4 + 2] = z; if (rnd() < this.D[o] ** 1.5 + 0.05) break; } this.rest(i, true); }
  private rest(i: number, flat: boolean) { const A = this.aP.array, R = this.aR.array, x = A[i * 4], z = A[i * 4 + 2], o = this.at(x, z); A[i * 4 + 1] = Math.max(this.H[o], -0.05) + 0.010 + 0.014 * rnd(); if (flat) { R[i * 4] = rnd() * 6.283; R[i * 4 + 1] = (rnd() - 0.5) * 0.6; R[i * 4 + 2] = (rnd() - 0.5) * 0.6; } this.light(i, o); this.st[i] = 0; const c = this.cell(x, z); this.next[i] = this.head[c]; this.head[c] = i; }
  /** 从格子里拿出来，飞起来 */
  private lift(i: number) { const A = this.aP.array, c = this.cell(A[i * 4], A[i * 4 + 2]); let p = this.head[c]; if (p === i) this.head[c] = this.next[i]; else while (p >= 0) { if (this.next[p] === i) { this.next[p] = this.next[i]; break; } p = this.next[p]; } this.next[i] = -1; this.st[i] = 1; this.air.push(i); }
  private push(i: number, vx: number, vy: number, vz: number) { const v = this.v, o = i * 6; if (this.st[i] === 0) { this.lift(i); v[o] = vx; v[o + 1] = vy; v[o + 2] = vz; v[o + 3] = (rnd() - 0.5) * 14; v[o + 4] = (rnd() - 0.5) * 26; v[o + 5] = (rnd() - 0.5) * 26; } else { v[o] += vx * 0.4; v[o + 1] = Math.max(v[o + 1], vy * 0.7); v[o + 2] += vz * 0.4; } }
  /** 一只脚从 a 走到 b：踢到的花瓣飞起来，地上扫出一道 */
  private foot(ax: number, az: number, bx: number, bz: number, dt: number) {
    const dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), sp = Math.min(L / dt, 5.5); if (sp < 0.45) return; const fx = dx / L, fz = dz / L, r = 0.17 + 0.030 * sp, s = Math.min(1.25, 0.35 + sp * 0.27), A = this.aP.array, R = r + 0.02;
    const x0 = Math.min(ax, bx) - R, x1 = Math.max(ax, bx) + R, z0 = Math.min(az, bz) - R, z1 = Math.max(az, bz) + R, g = (v: number, c: number) => clamp(Math.floor((v - c + HALF) / CELL), 0, NC - 1);
    for (let j = g(z0, this.c[1]); j <= g(z1, this.c[1]); j++) for (let i = g(x0, this.c[0]); i <= g(x1, this.c[0]); i++) for (let k = this.head[j * NC + i], nx = -1; k >= 0; k = nx) { nx = this.next[k]; const px = A[k * 4] - ax, pz = A[k * 4 + 2] - az, u = clamp(px * fx + pz * fz, 0, L), ox = px - fx * u, oz = pz - fz * u, d = Math.hypot(ox, oz); if (d > r) continue; const q = 1 - d / r, away = (0.45 + 0.75 * rnd()) * s / Math.max(d, 0.02), go = sp * (0.16 + 0.34 * rnd()) * (0.4 + 0.6 * q); this.push(k, fx * go + ox * away + (rnd() - 0.5) * 0.4, (1.2 + 2.3 * rnd()) * s * (0.6 + 0.4 * q), fz * go + oz * away + (rnd() - 0.5) * 0.4); }
    const o = this.at(bx, bz), wi = clamp(Math.floor((bz - this.c[1] + HALF) * NW / (HALF * 2)), 0, NW - 1) * NW + clamp(Math.floor((bx - this.c[0] + HALF) * NW / (HALF * 2)), 0, NW - 1); this.more += L * 58 * this.D[o] * (1 - this.w[wi] * 0.85); const lim = this.n * 0.2;
    while (this.more >= 1) { this.more -= 1; if (this.air.length > lim) continue; let i = -1; for (let k = 0; k < 6 && i < 0; k++) { const j = Math.floor(rnd() * this.n); if (!this.st[j] && Math.hypot(A[j * 4] - bx, A[j * 4 + 2] - bz) > 2.6) i = j; } if (i < 0) continue; this.lift(i); const u = rnd(), a = rnd() * 6.283, e = 0.05 + 0.13 * rnd(); A[i * 4] = ax + dx * u + Math.sin(a) * e; A[i * 4 + 2] = az + dz * u + Math.cos(a) * e; A[i * 4 + 1] = Math.max(this.H[o], 0) + 0.02; const v = this.v, q = i * 6, aw = (0.35 + 0.9 * rnd()) * s, go = sp * (0.12 + 0.36 * rnd()); v[q] = fx * go + Math.sin(a) * aw; v[q + 1] = (1.2 + 2.6 * rnd() ** 1.3) * s; v[q + 2] = fz * go + Math.cos(a) * aw; v[q + 3] = (rnd() - 0.5) * 14; v[q + 4] = (rnd() - 0.5) * 26; v[q + 5] = (rnd() - 0.5) * 26; }
    // 地上那道痕迹
    const c = NW / (HALF * 2), wr = 0.135 * c, X = (bx - this.c[0] + HALF) * c, Z = (bz - this.c[1] + HALF) * c, N = Math.max(1, Math.ceil(L * c * 0.6)); for (let t = 0; t < N; t++) { const mx = X - dx * c * t / N, mz = Z - dz * c * t / N; for (let z = Math.max(0, Math.ceil(mz - wr)); z <= Math.min(NW - 1, mz + wr); z++) for (let x = Math.max(0, Math.ceil(mx - wr)); x <= Math.min(NW - 1, mx + wr); x++) { const e = 1 - ((x - mx) ** 2 + (z - mz) ** 2) / (wr * wr); if (e > 0) { const o = z * NW + x; this.w[o] = Math.min(1, this.w[o] + e * (0.10 + 0.05 * sp) / Math.sqrt(N)); } } } this.wOn = this.wDirty = true;
  }
  /** 支线：别处的花瓣挪过来，厚厚地盖住一块地方 */
  pile(x: number, z: number, r: number, n: number) { const A = this.aP.array; let k = Math.min(n, Math.floor(this.n * 0.4)); for (let t = 0; t < this.n * 3 && k > 0; t++) { const i = Math.floor(rnd() * this.n); if (this.st[i] || Math.hypot(A[i * 4] - x, A[i * 4 + 2] - z) < r) continue; this.lift(i); this.air.pop(); const a = rnd() * 6.283, d = r * Math.sqrt(rnd()); A[i * 4] = x + Math.sin(a) * d; A[i * 4 + 2] = z + Math.cos(a) * d; A[i * 4 + 3] = 0.11 + 0.05 * rnd(); this.rest(i, true); A[i * 4 + 1] = 0.07 + 0.26 * (0.35 + 0.65 * rnd()) * (1 - (d / r) ** 2); k--; } this.aP.needsUpdate = this.aR.needsUpdate = this.aS.needsUpdate = true; }
  /** 剩下的全吹走 */
  clear(x: number, z: number, r: number) { const A = this.aP.array; for (let i = 0; i < this.n; i++) { const dx = A[i * 4] - x, dz = A[i * 4 + 2] - z, d = Math.hypot(dx, dz); if (!this.st[i] && d < r) this.push(i, dx / (d + 0.05) * (2 + 2 * rnd()), 1.4 + 1.6 * rnd(), dz / (d + 0.05) * (2 + 2 * rnd())); } }
  /** 球滚过去，也扫开一道 */
  sweep(ax: number, az: number, bx: number, bz: number, dt: number) { this.foot(ax, az, bx, bz, dt); }
  update(dt: number, t: number) {
    if (dt <= 0) return; dt = Math.min(dt, 0.05); const S = this.U.uSole.value as THREE.Vector4[], F = this.feet, O = this.P.O;
    for (let i = 0; i < 16; i++) { const y = S[i].y, x = S[i].x - O.x, z = S[i].z - O.z, o = i * 3, on = y > -50 && Math.hypot(x - this.c[0], z - this.c[1]) < ISLE_R + 0.6; if (on && F[o] < 1e8 && y < 0.16 && Math.hypot(x - F[o], z - F[o + 1]) < 0.9) this.foot(F[o], F[o + 1], x, z, dt); F[o] = on ? x : 1e9; F[o + 1] = z; }
    // 树上落下来：挑一片离镜头和人都远的，挪到树冠里重新落
    this.drop += dt * 2.4; if (this.drop > 1) { this.drop -= 1; const cam = this.E.copy((window as any).__qhd?.camera?.position ?? this.E); cam.x -= O.x; cam.z -= O.z; const A = this.aP.array; for (let k = 0; k < 12; k++) { const i = Math.floor(rnd() * this.n); if (this.st[i] || Math.hypot(A[i * 4] - cam.x, A[i * 4 + 2] - cam.z) < 6) continue; this.shed(i); break; } }
    if (this.air.length) {
      const A = this.aP.array, R = this.aR.array, v = this.v; for (let q = this.air.length - 1; q >= 0; q--) {
        const i = this.air[q], a = i * 4, o = i * 6, up = v[o + 1] > 0, f = this.ph[i] + t * (5 + (i % 5) * 0.8); v[o + 1] += (-6.2 - v[o + 1] * (up ? 2.2 : 8.2)) * dt; const k = Math.max(0, 1 - 2.4 * dt); v[o] = v[o] * k + Math.cos(f) * (up ? 0.6 : 2.1) * dt; v[o + 2] = v[o + 2] * k + Math.sin(f * 0.83) * (up ? 0.6 : 2.1) * dt;
        A[a] += v[o] * dt; A[a + 1] += v[o + 1] * dt; A[a + 2] += v[o + 2] * dt; const w = Math.max(0, 1 - 0.9 * dt); v[o + 3] *= w; v[o + 4] *= w; v[o + 5] *= w; R[a] += v[o + 3] * dt; R[a + 1] += v[o + 4] * dt; R[a + 2] += v[o + 5] * dt;
        const c = this.at(A[a], A[a + 2]), h = this.H[c], off = Math.hypot(A[a] - this.c[0], A[a + 2] - this.c[1]) > ISLE_R + 0.25; if (h > -9) this.light(i, c); if (off || h < -9) { if (A[a + 1] < -7) { this.air.splice(q, 1); this.shed(i, true); } continue; }
        if (A[a + 1] <= h + 0.014 && !up) { this.air.splice(q, 1); R[a + 1] = (rnd() - 0.5) * 0.6; R[a + 2] = (rnd() - 0.5) * 0.6 + (Math.cos(R[a + 2]) < 0 ? Math.PI : 0); this.rest(i, false); const s = NW / (HALF * 2), wx = Math.floor((A[a] - this.c[0] + HALF) * s), wz = Math.floor((A[a + 2] - this.c[1] + HALF) * s); for (let z = wz - 1; z <= wz + 1; z++) for (let x = wx - 1; x <= wx + 1; x++) if (x >= 0 && z >= 0 && x < NW && z < NW) this.w[z * NW + x] *= 0.86; } }
      this.aP.needsUpdate = this.aR.needsUpdate = this.aS.needsUpdate = true;
    }
    // 痕迹慢慢被落花盖住
    if (this.wOn) { this.wAge += dt; if (this.wAge > 0.2 || this.wDirty) { const k = this.wAge / 55; this.wAge = 0; let any = false; for (let i = 0; i < this.w.length; i++) { const x = this.w[i]; if (x > 0) { const y = Math.max(0, x - k); this.w[i] = y; this.wB[i] = y * 255; any = true; } } this.wOn = any; this.wDirty = false; this.wT.needsUpdate = true; } }
  }
  /** 从树冠里落下一片 */
  private shed(i: number, out = false) { const A = this.aP.array, a = rnd() * 6.283, r = 3.4 * Math.sqrt(rnd()); if (!out) this.lift(i); else { this.st[i] = 1; this.air.push(i); } A[i * 4] = SAKURA[0] - 0.6 + Math.sin(a) * r; A[i * 4 + 1] = 3.5 + 1.3 * rnd(); A[i * 4 + 2] = SAKURA[1] + 0.3 + Math.cos(a) * r; const o = i * 6; this.v.fill(0, o, o + 6); this.v[o] = -0.25; this.v[o + 3] = (rnd() - 0.5) * 5; this.v[o + 4] = (rnd() - 0.5) * 7; this.v[o + 5] = (rnd() - 0.5) * 7; }
}
