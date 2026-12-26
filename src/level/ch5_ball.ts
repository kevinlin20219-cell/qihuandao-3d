// 欧弟的足球（第五章用）：平时在欧弟脚边；踢出去沿弧线飞到目标，砸中后再弹回来。
import * as THREE from 'three';
import type { Ch5Play } from './chapter5_play';

const R = 0.17;
/** 十二块黑的五边形 + 二十块白的六边形，每块从中心往外铺四圈，贴在球面上；白皮之间一道浅缝 */
function ballGeo() {
  const f = (1 + Math.sqrt(5)) / 2, V = [-1, 1].flatMap((a) => [-f, f].flatMap((b) => [[0, a, b], [a, b, 0], [b, 0, a]])).map((q) => new THREE.Vector3(...(q as [number, number, number]))), P: number[] = [], C: number[] = [], N: number[] = [], near = (i: number, j: number) => i !== j && V[i].distanceTo(V[j]) < 2.01, cut = (i: number, j: number) => V[i].clone().lerp(V[j], 1 / 3), v = new THREE.Vector3();
  const skin = (poly: THREE.Vector3[], black: boolean) => {
    const c = poly.reduce((a, b) => a.add(b), new THREE.Vector3()).divideScalar(poly.length), n = c.clone().normalize(), u = poly[0].clone().sub(c).normalize(), w = new THREE.Vector3().crossVectors(n, u); poly.sort((a, b) => Math.atan2(v.copy(a).sub(c).dot(w), v.dot(u)) - Math.atan2(v.copy(b).sub(c).dot(w), v.dot(u)));
    const K = 4, rings = [0, 0.35, 0.68, 0.945, 1], at = (r: number, k: number) => { const m = poly.length * K, q = ((k % m) + m) % m, a = poly[Math.floor(q / K)], b = poly[(Math.floor(q / K) + 1) % poly.length]; return c.clone().lerp(a.clone().lerp(b, (q % K) / K), r); }, put = (p: THREE.Vector3, s: number) => { p.normalize(); N.push(p.x, p.y, p.z); P.push(p.x * R, p.y * R, p.z * R); C.push(s, s, s * (black ? 1.25 : 0.97)); };
    for (let r = 0; r < 4; r++) for (let k = 0; k < poly.length * K; k++) { const s = black ? 0.022 : r === 3 ? 0.40 : 0.88; for (const [a, b] of [[r, k], [r + 1, k], [r + 1, k + 1], [r, k], [r + 1, k + 1], [r, k + 1]]) put(at(rings[a], b), s); }
  };
  for (let i = 0; i < 12; i++) skin([...Array(12).keys()].filter((j) => near(i, j)).map((j) => cut(i, j)), true);
  for (let i = 0; i < 12; i++) for (let j = i + 1; j < 12; j++) for (let k = j + 1; k < 12; k++) if (near(i, j) && near(j, k) && near(i, k)) skin([cut(i, j), cut(j, i), cut(j, k), cut(k, j), cut(k, i), cut(i, k)], false);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g;
}
export class Ball {
  mesh = new THREE.Group(); mode: 'foot' | 'rest' | 'fly' = 'foot';
  private from = new THREE.Vector3(); private to = new THREE.Vector3(); private t = 0; private dur = 1; private arc = 1; private hit: (() => void) | null = null;
  constructor(private P: Ch5Play) {
    const g = this.mesh; g.name = 'ch5_ball'; const geo = P.track(ballGeo()); const o = new THREE.Mesh(geo, P.track(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6 }))); o.name = 'ch5_ball_skin'; o.castShadow = o.receiveShadow = true; g.add(o);
    P.root.add(g);
  }
  get pos() { return this.mesh.position; }
  get busy() { return this.mode === 'fly'; }
  rest(x: number, y: number, z: number) { this.mode = 'rest'; this.pos.set(x, y + R, z); }
  foot() { this.mode = 'foot'; }
  kick(to: THREE.Vector3, dur: number, arc: number, hit: (() => void) | null = null) { this.mode = 'fly'; this.from.copy(this.pos); this.to.copy(to); this.t = 0; this.dur = dur; this.arc = arc; this.hit = hit; }
  update(dt: number) {
    if (this.mode === 'fly') {
      this.t += dt; const u = Math.min(1, this.t / this.dur); this.pos.lerpVectors(this.from, this.to, u); this.pos.y += 4 * u * (1 - u) * this.arc; this.mesh.rotation.x -= dt * 9; this.mesh.rotation.z += dt * 3;
      if (u >= 1) { this.mode = 'rest'; const h = this.hit; this.hit = null; h?.(); }
    } else if (this.mode === 'foot') {
      const a = this.P.g.actors.oudi; if (!a) return; const p = this.P.local(a), y = a.yaw, to = new THREE.Vector3(p.x + Math.sin(y) * 0.42 + Math.cos(y) * 0.1, p.y + R, p.z + Math.cos(y) * 0.42 - Math.sin(y) * 0.1);
      if (this.pos.distanceTo(to) > 6) this.pos.copy(to); else this.pos.lerp(to, Math.min(1, dt * 9)); this.mesh.rotation.x += Math.hypot(a.vel.x, a.vel.z) * dt * 4;
    }
  }
}
