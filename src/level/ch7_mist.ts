// 雾之心：抱着大树打瞌睡的一大团雾（灰盒用一堆半透明的球）。整章都在呼吸：呼气长、吸气短。
// 它有五个样子：sleep 睡着、blow 朝一座岛吹、pant 喘气、big 变得很大（派派走进去）、cloud 小云趴在派派帽子上。
import * as THREE from 'three';
import type { Ch7Play } from './chapter7_play';
import { ISLE, TREE, type IsleId } from './ch7_layout';

export const OUT = 2.7, IN = 1.9; // 呼气、吸气各几秒
export type MistMode = 'sleep' | 'blow' | 'pant' | 'big' | 'cloud' | 'gone';
const N = 26, rnd = (i: number) => { const v = Math.sin(i * 91.7 + 3.1) * 43758.5; return v - Math.floor(v); };
export class Mist {
  mode: MistMode = 'sleep'; to: IsleId | null = null; /** 大雾里还剩多大：1 → 0 */ size = 1; private sizeNow = 1; t = 0; private im: THREE.InstancedMesh; private puffs: THREE.InstancedMesh; private pm: THREE.MeshBasicMaterial; private mt: THREE.MeshBasicMaterial; private M = new THREE.Matrix4(); private V = new THREE.Vector3(); private S = new THREE.Vector3(); private Q = new THREE.Quaternion(); private face = new THREE.Group(); private blow = 0;
  constructor(private P: Ch7Play) {
    const g = P.track(new THREE.SphereGeometry(1, 12, 9)); this.mt = P.glow(0xe9eff7, 0.5); this.pm = P.glow(0xe9eff7, 0.55); this.im = new THREE.InstancedMesh(g, this.mt, N); this.puffs = new THREE.InstancedMesh(g, this.pm, 14); for (const o of [this.im, this.puffs]) { o.frustumCulled = false; o.renderOrder = 3; P.root.add(o); } this.puffs.visible = false;
    // 一张打瞌睡的脸：两道弯弯的眼睛
    const ink = P.glow(0x55657c); for (const s of [-1, 1]) { const o = new THREE.Mesh(P.track(new THREE.TorusGeometry(0.42, 0.06, 6, 14, Math.PI)), ink); o.position.set(s * 0.85, 0.1, 0); o.rotation.z = Math.PI; this.face.add(o); } P.root.add(this.face);
  }
  /** 呼吸到哪了：呼气 0…1，吸气 1…2 */
  get phase() { const u = this.t % (OUT + IN); return u < OUT ? u / OUT : 1 + (u - OUT) / IN; }
  get inhale() { return this.phase >= 1; }
  /** 0 = 憋到底，1 = 吸满 */
  get chest() { const p = this.phase; return p < 1 ? 1 - p : p - 1; }
  set(m: MistMode, to: IsleId | null = null) { this.mode = m; this.to = to; this.blow = 0; if (m === 'big') { this.size = this.sizeNow = 1; } }
  /** 小云的位置（趴在派派头上） */
  private hat(o: THREE.Vector3) { const a = this.P.g.actors.paipai; if (!a) return o.set(0, -50, 0); const p = this.P.local(a); return o.set(p.x, p.y + a.def.height + 0.1 + (this.P.dawn?.lift ?? 0), p.z); }
  update(dt: number) {
    const fast = this.mode === 'pant' ? 1.5 : 1; this.t += dt * fast; const P = this.P, c = this.chest, sky = P.sh.place === 'sky', m = this.mode; this.sizeNow += (this.size - this.sizeNow) * Math.min(1, dt * 2.2); const k = this.sizeNow;
    const show = m === 'cloud' ? true : sky && m !== 'gone'; this.im.visible = show; this.face.visible = show && m !== 'cloud'; if (!show) { this.puffs.visible = false; return; }
    if (m === 'cloud') { const h = this.hat(new THREE.Vector3()), n = 6; for (let i = 0; i < N; i++) { const s = i < n ? 0.1 + rnd(i) * 0.045 + c * 0.01 : 0; this.im.setMatrixAt(i, this.M.compose(this.V.set(h.x + Math.cos(i * 1.1) * 0.12, h.y + 0.05 + (i % 2) * 0.05, h.z + Math.sin(i * 1.1) * 0.1), this.Q, this.S.setScalar(s))); } this.mt.opacity = 0.92; }
    else {
      const me = P.local(), ahead = (z: number) => (m === 'big' ? Math.max(0, Math.min(1, (me.z - 1.5 - z) / 1.4)) : 1); // 大雾只在派派前面，不挡住她自己
      const R = (m === 'big' ? 1.4 + 3.4 * k : 3.6) * (0.9 + c * 0.16), H = m === 'big' ? 0.8 + 2.2 * k : 2.6; for (let i = 0; i < N; i++) { const a = i * 2.4 + this.t * 0.05, r = R * (0.72 + rnd(i) * 0.5), s = (m === 'big' ? 0.7 + 1.5 * k : 1.35) * (0.7 + rnd(i + 5) * 0.65) * (0.92 + c * 0.16); if (i === 0 && m !== 'big') { this.im.setMatrixAt(0, this.M.compose(this.V.set(TREE[0], 1.95 + c * 0.1, TREE[1] + R), this.Q, this.S.set(2.25, 1.62, 1.75))); continue; } /* 脸长在这一大团上 */ const front = m !== 'big' && Math.cos(a) > 0.35 && Math.abs(Math.sin(a) * r) < 2.6 ? 0.66 : 1, z = TREE[1] + Math.cos(a) * r * front + (m === 'big' ? 1.2 * k : 0), q = s * ahead(z); this.im.setMatrixAt(i, this.M.compose(this.V.set(TREE[0] + Math.sin(a) * r, 0.6 + rnd(i + 11) * H + Math.sin(this.t + i) * 0.1, z), this.Q, this.S.set(q, q * 0.8, q))); }
      this.mt.opacity = m === 'big' ? 0.62 : 0.5; this.face.position.set(0, 2.1 + c * 0.12, TREE[1] + R * 1.28 + 0.75); this.face.scale.setScalar(m === 'big' ? 1.2 : 1); this.face.visible = m !== 'big' || k < 0.5;
    }
    this.im.instanceMatrix.needsUpdate = true;
    // 朝一座岛吹过去的雾
    const on = m === 'blow' && !!this.to; this.puffs.visible = on; if (on) { this.blow += dt; const [x, z] = ISLE[this.to!]; for (let i = 0; i < 14; i++) { const u = (this.blow * 0.42 + i / 14) % 1, w = 0.5 + u * 1.7; this.puffs.setMatrixAt(i, this.M.compose(this.V.set(TREE[0] + (x - TREE[0]) * (0.12 + u * 0.88) + Math.sin(i * 2 + u * 5) * 0.8, 2 + Math.sin(i + u * 4) * 0.7, TREE[1] + (z - TREE[1]) * (0.12 + u * 0.88)), this.Q, this.S.set(w, w * 0.7, w))); } this.puffs.instanceMatrix.needsUpdate = true; }
    const l = P.local(), d = Math.hypot(l.x - TREE[0], l.z - TREE[1]), near = 1 / (1 + Math.max(0, d - 8) * 0.05); P.snd.breath((m === 'big' ? 0.9 * k : m === 'blow' ? 1 : m === 'pant' ? 0.8 : 0.42) * near * (this.inhale ? 0.8 : 1), !this.inhale, 0);
  }
  dispose() { this.im.dispose(); this.puffs.dispose(); }
}
/** 佑佑抱着的小苗：n 片叶子 */
export class Sprout {
  g = new THREE.Group(); private top = new THREE.Group(); private q0 = new THREE.Quaternion(); private q1 = new THREE.Quaternion(); private ax = new THREE.Vector3(); private leaves: THREE.Mesh[] = []; private pot: THREE.Object3D; private grow: number[] = []; n = 0;
  constructor(P: Ch7Play) {
    const lf = P.track(new THREE.SphereGeometry(0.075, 8, 6)), green = P.std(0x7cc05a, 0x5fae3a, 0.35); this.pot = P.mesh(new THREE.CylinderGeometry(0.13, 0.1, 0.17, 12), P.std(0xc8693a), 0, 0.085, 0, this.g); this.top.position.y = 0.16; this.g.add(this.top); P.mesh(new THREE.CylinderGeometry(0.014, 0.02, 0.4, 6), P.std(0x4f8a45), 0, 0.2, 0, this.top);
    for (let i = 0; i < 8; i++) { const a = i * 2.3, o = new THREE.Mesh(lf, green); o.position.set(Math.sin(a) * 0.1, 0.1 + i * 0.043, Math.cos(a) * 0.1); o.rotation.set(0.4, a, 0); o.scale.setScalar(0); this.top.add(o); this.leaves.push(o); this.grow.push(0); } P.root.add(this.g);
  }
  set(n: number, now = false) { this.n = n; if (now) this.grow = this.grow.map((_, i) => (i < n ? 1 : 0)); }
  /** 叶子朝世界方向 (x, z) 歪过去，k = 歪多少（弧度）；yaw = 花盆现在朝哪 */
  lean(x: number, z: number, k: number, yaw: number) { const L = Math.hypot(x, z); if (L < 1e-3 || Math.abs(k) < 1e-3) this.q0.identity(); else { this.ax.set(z / L, 0, -x / L); this.q0.setFromAxisAngle(this.ax, k); this.q1.setFromAxisAngle(this.ax.set(0, 1, 0), yaw); this.q0.multiply(this.q1).premultiply(this.q1.invert()); } this.top.quaternion.slerp(this.q0, 0.16); }
  /** 叶子伸长一点（指着天上的时候） */
  stretch(k: number) { this.top.scale.set(1, k, 1); }
  /** 叶尖在世界里的位置（局部坐标系里） */
  tip(o: THREE.Vector3) { this.top.updateWorldMatrix(true, false); return o.set(0, 0.36, 0).applyMatrix4(this.top.matrixWorld); }
  bare(on: boolean) { this.pot.visible = !on; }
  update(dt: number, t: number) { this.leaves.forEach((o, i) => { const w = i < this.n ? 1 : 0; this.grow[i] += (w - this.grow[i]) * Math.min(1, dt * 2.4); const s = this.grow[i] * (1 + Math.sin(t * 2 + i) * 0.04); const q = o.userData.k as number | undefined; if (q) o.scale.setScalar(s * q); else o.scale.set(s * 1.25, s * 0.35, s * 0.8); }); }
}
