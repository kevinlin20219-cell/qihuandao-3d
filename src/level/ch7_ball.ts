// 欧弟的足球（第七章用）：平时在欧弟脚边；踢出去沿弧线飞到目标，砸中后再弹回来。
import * as THREE from 'three';
import type { Ch7Play } from './chapter7_play';

const R = 0.17;
export class Ball {
  mesh = new THREE.Group(); mode: 'foot' | 'rest' | 'fly' = 'foot';
  private from = new THREE.Vector3(); private to = new THREE.Vector3(); private t = 0; private dur = 1; private arc = 1; private hit: (() => void) | null = null;
  constructor(private P: Ch7Play) {
    const g = this.mesh; g.name = 'ch7_ball'; g.add(new THREE.Mesh(P.track(new THREE.IcosahedronGeometry(R, 3)), P.std(0xf6f4ea)));
    const d = P.track(new THREE.CircleGeometry(R * 0.4, 5)), dm = P.std(0x23262b), f = (1 + Math.sqrt(5)) / 2;
    for (const [x, y, z] of [-1, 1].flatMap((a) => [-f, f].flatMap((b) => [[0, a, b], [a, b, 0], [b, 0, a]]))) { const v = new THREE.Vector3(x, y, z).normalize(), m = new THREE.Mesh(d, dm); m.position.copy(v).multiplyScalar(R * 0.985 + 0.004); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), v); g.add(m); }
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
