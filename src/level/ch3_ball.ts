// 欧弟的足球：平时在欧弟脚边；按 Q 自动瞄准，沿弧线飞到目标、砸中后弹回来；开场时一段一段滚下坡带路。
import * as THREE from 'three';
import type { Ch3Play } from './chapter3_play';

const R = 0.17;
export class Ball {
  mesh: THREE.Group; private halo: THREE.Mesh; mode: 'hidden' | 'rest' | 'fly' | 'roll' | 'foot' = 'hidden';
  private from = new THREE.Vector3(); private to = new THREE.Vector3(); private t = 0; private dur = 1; private arc = 1; private hit: (() => void) | null = null;
  constructor(private P: Ch3Play) {
    const g = new THREE.Group(), b = P.track(new THREE.IcosahedronGeometry(R, 3)), d = P.track(new THREE.CircleGeometry(R * 0.4, 5));
    g.add(new THREE.Mesh(b, P.std(0xf6f4ea, 0x9a9a90))); const dm = P.std(0x23262b);
    const f = (1 + Math.sqrt(5)) / 2, spots = [-1, 1].flatMap((a) => [-f, f].flatMap((b) => [[0, a, b], [a, b, 0], [b, 0, a]])); // 十二块黑色五边形
    for (const [x, y, z] of spots) { const v = new THREE.Vector3(x, y, z).normalize();
      const m = new THREE.Mesh(d, dm); m.position.copy(v).multiplyScalar(R * 0.985 + 0.004); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), v); g.add(m);
    }
    g.name = 'ch3_ball'; g.visible = false; this.mesh = g; P.root.add(g); this.halo = P.mesh(new THREE.RingGeometry(0.34, 0.42, 36), P.glow(0xffd36a, 0.7), 0, 0, 0); this.halo.rotation.x = -Math.PI / 2; this.halo.visible = false; this.halo.name = 'ch3_ball_ring';
  }
  get pos() { return this.mesh.position; }
  rest(x: number, z: number, y = 0) { this.mode = 'rest'; this.mesh.visible = true; this.pos.set(x, y + R, z); }
  /** 滚到 to（贴地） */
  roll(x: number, z: number, speed = 3.4, hit: (() => void) | null = null) { this.go('roll', new THREE.Vector3(x, R, z), 0, speed, hit); }
  /** 踢出去：飞 dur 秒到目标 */
  kick(to: THREE.Vector3, dur: number, arc: number, hit: (() => void) | null) { this.mode = 'fly'; this.P.sfx('kick', { at: [this.pos.x, this.pos.z], vol: 0.8 }); this.mesh.visible = true; this.from.copy(this.pos); this.to.copy(to); this.t = 0; this.dur = dur; this.arc = arc; this.hit = hit; }
  /** 落地、弹回时响一下 */
  private thud(v = 0.5) { this.P.sfx('bounce', { at: [this.pos.x, this.pos.z], vol: v }); }
  private go(mode: 'roll', to: THREE.Vector3, arc: number, speed: number, hit: (() => void) | null) { this.mode = mode; this.mesh.visible = true; this.from.copy(this.pos); this.from.y = R; this.to.copy(to); this.t = 0; this.dur = Math.max(0.2, this.from.distanceTo(to) / speed); this.arc = arc; this.hit = hit; }
  /** 回到欧弟脚边 */
  foot() { this.mode = 'foot'; this.mesh.visible = true; }
  get busy() { return this.mode === 'fly' || this.mode === 'roll'; }
  update(dt: number) {
    { const P = this.P, st = P.s.stage, on = this.mode === 'rest' && this.mesh.visible && st === 'meet'; this.halo.visible = on; if (on) { const k = 1 + Math.sin(P.s.time * 3.2) * 0.12; this.halo.position.set(this.pos.x, 0.06, this.pos.z); this.halo.scale.set(k, k, 1); } const big = P.tower?.relay ? 1.75 : 1; this.mesh.scale.setScalar(this.mesh.scale.x + (big - this.mesh.scale.x) * Math.min(1, dt * 6)); }
    if (this.mode === 'fly' || this.mode === 'roll') {
      this.t += dt; const u = Math.min(1, this.t / this.dur);
      this.pos.lerpVectors(this.from, this.to, this.mode === 'roll' ? 1 - (1 - u) * (1 - u) : u); if (this.mode === 'fly') this.pos.y += Math.sin(u * Math.PI) * this.arc;
      this.mesh.rotation.x -= dt * 9; this.mesh.rotation.z += dt * 3;
      if (u >= 1) { this.thud(this.mode === 'fly' ? 0.7 : 0.35); this.mode = 'rest'; const h = this.hit; this.hit = null; h?.(); }
    } else if (this.mode === 'foot') {
      const a = this.P.g.actors.oudi; if (!a) return; const p = this.P.local(a), y = a.yaw;
      this.pos.lerp(new THREE.Vector3(p.x + Math.sin(y) * 0.42 + Math.cos(y) * 0.1, p.y + R, p.z + Math.cos(y) * 0.42 - Math.sin(y) * 0.1), Math.min(1, dt * 9));
      this.mesh.rotation.x += Math.hypot(a.vel.x, a.vel.z) * dt * 4;
    }
  }
}
