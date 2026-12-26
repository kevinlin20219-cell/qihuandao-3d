// 欧弟的足球（第五章用）：平时在欧弟脚边；踢出去沿弧线飞到目标，砸中后再弹回来。
import * as THREE from 'three';
import type { Ch5Play } from './chapter5_play';

const R = 0.17;
export class Ball {
  mesh = new THREE.Group(); mode: 'foot' | 'rest' | 'fly' = 'foot';
  private from = new THREE.Vector3(); private to = new THREE.Vector3(); private t = 0; private dur = 1; private arc = 1; private hit: (() => void) | null = null;
  constructor(private P: Ch5Play) {
    const g = this.mesh; g.name = 'ch5_ball'; const geo = P.track(new THREE.IcosahedronGeometry(R, 14)), p = geo.getAttribute('position'), c = new Float32Array(p.count * 3), f = (1 + Math.sqrt(5)) / 2, v = new THREE.Vector3(), q = new THREE.Vector3();
    const D = [-1, 1].flatMap((a) => [-f, f].flatMap((b) => [[0, a, b], [a, b, 0], [b, 0, a]])).map(([x, y, z]) => new THREE.Vector3(x, y, z).normalize()); // 十二块黑的五边形，一共三十二块皮
    const near = D.map((d) => D.filter((o) => o !== d).sort((a, b) => b.dot(d) - a.dot(d)).slice(0, 5));
    for (let i = 0; i < p.count; i += 3) { q.set(0, 0, 0); for (let k = 0; k < 3; k++) q.add(v.fromBufferAttribute(p, i + k)); q.normalize(); let b = 0; D.forEach((d, k) => { const t = q.dot(d); if (t > (D[b] as THREE.Vector3).dot(q)) b = k; }); let e = -1; for (const o of near[b]) { const m = v.copy(o).sub(D[b]).normalize(); e = Math.max(e, q.dot(m)); } const black = e < -0.187, seam = !black && (e < -0.165 || near[b].some((o) => q.dot(o) > 0.74 && Math.abs(q.dot(v.crossVectors(D[b], o).normalize())) < 0.020)); const s = black ? 0.018 : seam ? 0.35 : 0.9; for (let k = 0; k < 3; k++) { c[(i + k) * 3] = s; c[(i + k) * 3 + 1] = s; c[(i + k) * 3 + 2] = s * (black ? 1.2 : 0.96); } }
    geo.setAttribute('color', new THREE.BufferAttribute(c, 3)); const n = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize().toArray(n, i * 3); } geo.setAttribute('normal', new THREE.BufferAttribute(n, 3)); const o = new THREE.Mesh(geo, P.track(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6 }))); o.name = 'ch5_ball_skin'; o.castShadow = o.receiveShadow = true; g.add(o);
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
