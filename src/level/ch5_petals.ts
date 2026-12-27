// 看得见的声音：每个声音荡开一圈花瓣（低音圈大又慢，高音圈小又密）；远处的声音从那个方向飘来一排花瓣；还有满天落花和花瓣风。
// 用户定：没开声音的孩子也要能通关，所以这些一直都有。三组实例化网格，一共 3 次绘制。
import * as THREE from 'three';
import type { Ch5Play } from './chapter5_play';
import type { XZ } from './ch5_layout';

interface Ring { x: number; y: number; z: number; t: number; life: number; r: number; waves: number; color: number }
interface Wave { x: number; z: number; dx: number; dz: number; t: number; color: number }
const RN = 560, WN = 90, FN = 260;
const rnd = (i: number) => { const v = Math.sin(i * 91.7 + 3.1) * 43758.5453; return v - Math.floor(v); };

/** 一片花瓣：根细、肩宽、顶上有个小缺口，两边微微翘起来；平放在地上，长 2r */
export function petalGeo(r: number) {
  const T: [number, number][] = [[-1, .10], [-.55, .42], [0, .70], [.5, .74], [.86, .50], [.97, .22]], pos: number[] = [], idx: number[] = []; for (const [x, w] of T) { const c = x > .9 ? -.14 : 0; pos.push(x * r, .10 * r, -w * r, (x + c) * r, 0, 0, x * r, .10 * r, w * r); }
  for (let i = 0; i < T.length - 1; i++) for (const j of [0, 1]) { const a = i * 3 + j; idx.push(a, a + 1, a + 3, a + 1, a + 4, a + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}

export class Petals {
  private rings: Ring[] = []; private waves: Wave[] = []; private ringM: THREE.InstancedMesh; private waveM: THREE.InstancedMesh; private fallM: THREE.InstancedMesh; private seed: number[][] = [];
  /** 花瓣风还剩几秒、往哪边吹；雪一样的花瓣有多密（0–1） */
  gustT = 0; gustDir: XZ = [0, 1]; density = 0.25;
  /** 测试用：荡过几圈 */
  count = 0;
  private M = new THREE.Matrix4(); private Q = new THREE.Quaternion(); private E = new THREE.Euler(); private V = new THREE.Vector3(); private S = new THREE.Vector3(); private C = new THREE.Color();
  constructor(private P: Ch5Play) {
    const g = petalGeo(0.062).rotateX(Math.PI / 2), m = P.track(new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, fog: false })), m2 = P.track(new THREE.MeshBasicMaterial({ color: 0xe9dde2, side: THREE.DoubleSide })); P.track(g); g.scale(1, 0.7, 1);
    const mk = (n: number, mt: THREE.Material, name: string) => { const o = new THREE.InstancedMesh(g, mt, n); o.name = name; o.frustumCulled = false; o.count = 0; P.root.add(o); return o; };
    this.ringM = mk(RN, m, 'ch5_rings'); this.waveM = mk(WN, m, 'ch5_waves'); this.fallM = mk(FN, m2, 'ch5_fall');
    for (let i = 0; i < FN; i++) { this.seed.push([(rnd(i) - 0.5) * 30, rnd(i + 400) * 9, (rnd(i + 800) - 0.5) * 30, 0.5 + rnd(i + 60) * 0.6]); this.fallM.setColorAt(i, this.C.setHSL(0.945, 0.62, 0.70 + rnd(i + 9) * 0.13)); }
  }
  /** pitch：0 低 … 2 高 */
  ring(x: number, z: number, pitch: number, o: { y?: number; k?: number; color?: number } = {}) { this.count++; if (this.rings.length > 12) this.rings.shift(); const p = Math.max(0, Math.min(2, pitch)), k = o.k ?? 1; this.rings.push({ x, y: o.y ?? 0.35, z, t: 0, life: 1.9 - p * 0.45, r: (4.4 - p * 1.15) * k, waves: 1 + Math.round(p), color: o.color ?? 0xffb3cb }); }
  /** 从 (x,z) 那边传来的声音：花瓣从六米外飘过身边 */
  from(x: number, z: number, color = 0xffb3cb) { const p = this.P.local(), d = Math.hypot(x - p.x, z - p.z) || 1, dx = (p.x - x) / d, dz = (p.z - z) / d, s = Math.min(6.5, d); this.count++; if (this.waves.length > 4) this.waves.shift(); this.waves.push({ x: p.x - dx * s, z: p.z - dz * s, dx, dz, t: 0, color }); }
  gust(dir: XZ, t = 1.5) { this.gustDir = dir; this.gustT = t; }
  update(dt: number, t: number) {
    const { M, Q, E, V, S, C } = this; let n = 0;
    for (const r of this.rings) r.t += dt; this.rings = this.rings.filter((r) => r.t < r.life);
    for (const r of this.rings) for (let w = 0; w < r.waves; w++) {
      const u = r.t / r.life - w * 0.16; if (u <= 0 || u >= 1) continue; const e = 1 - (1 - u) * (1 - u), R = r.r * e, N = Math.min(26, Math.max(8, Math.round(R * 5 + 6))), s = (1.5 - u) * (r.waves > 2 ? 0.8 : 1.25);
      for (let i = 0; i < N && n < RN; i++) { const a = (i / N) * Math.PI * 2 + w * 0.4 + r.t * 0.5; M.compose(V.set(r.x + Math.cos(a) * R, r.y + Math.sin(u * 3.1) * 0.35, r.z + Math.sin(a) * R), Q.setFromEuler(E.set(-1.2 + (rnd(i * 7 + w) - 0.5) * 2.2, a + (rnd(i * 5 + w) - 0.5) * 1.6, t * 2 + i * 2.4)), S.set(s, s, s)); this.ringM.setMatrixAt(n, M); this.ringM.setColorAt(n++, C.setHex(r.color)); }
    }
    this.ringM.count = n; this.ringM.instanceMatrix.needsUpdate = true; if (this.ringM.instanceColor) this.ringM.instanceColor.needsUpdate = true; n = 0;
    for (const w of this.waves) w.t += dt; this.waves = this.waves.filter((w) => w.t < 2.1);
    for (const w of this.waves) for (let i = 0; i < 18 && n < WN; i++) { const a = (i / 17 - 0.5) * 1.9, R = 0.6 + w.t * 4.2, bx = w.dx * Math.cos(a) - w.dz * Math.sin(a), bz = w.dz * Math.cos(a) + w.dx * Math.sin(a), s = 1.7 * Math.sin((w.t / 2.1) * Math.PI); M.compose(V.set(w.x + bx * R, 0.75 + Math.sin(i * 2 + w.t * 5) * 0.22, w.z + bz * R), Q.setFromEuler(E.set(i, t * 3, i * 2)), S.set(s, s, s)); this.waveM.setMatrixAt(n, M); this.waveM.setColorAt(n++, C.setHex(w.color)); }
    this.waveM.count = n; this.waveM.instanceMatrix.needsUpdate = true; if (this.waveM.instanceColor) this.waveM.instanceColor.needsUpdate = true;
    // 落花：跟着镜头走，风来了横着飞
    this.gustT = Math.max(0, this.gustT - dt); const G = Math.min(1, this.gustT * 1.4), p = this.P.local(), N = Math.round(FN * Math.min(1, this.density + G)), wrap = (v: number, c: number, h: number) => ((((v - c + h) % (2 * h)) + 2 * h) % (2 * h)) - h + c;
    for (let i = 0; i < N; i++) { const q = this.seed[i]; q[1] -= dt * (0.55 * q[3] + 0.2) * (1 - G * 0.7); if (q[1] < 0) q[1] += 9; q[0] += dt * (0.35 + this.gustDir[0] * G * 13) ; q[2] += dt * (0.12 + this.gustDir[1] * G * 13); let s = (0.42 + 0.34 * rnd(i + 31)) * (1 + G * 0.8); V.set(wrap(q[0], p.x, 15) + Math.sin(t * q[3] + i) * 0.25, q[1], wrap(q[2], p.z, 15)); { const c5 = ((window as any).__qhd?.camera as THREE.Camera | undefined)?.position; if (c5) s *= Math.max(0, Math.min(1, (Math.hypot(V.x + this.P.O.x - c5.x, V.y - c5.y, V.z + this.P.O.z - c5.z) - 1.2) / 2)); } /* 贴着镜头的不画，免得像一块白胶布 */ M.compose(V, Q.setFromEuler(E.set(t * q[3] + i, i, t * 0.7)), S.set(s, s, s)); this.fallM.setMatrixAt(i, M); }
    this.fallM.count = N; this.fallM.instanceMatrix.needsUpdate = true;
  }
  dispose() { this.ringM.dispose(); this.waveM.dispose(); this.fallM.dispose(); }
}
