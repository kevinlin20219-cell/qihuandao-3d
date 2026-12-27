// 鼓肚兽（开头叫「噪音兽」）：圆滚滚、毛茸茸，头上一只大耳朵。平时睡觉；太吵了耳朵就慢慢竖起来，竖满就醒，拍着肚皮「咚咚咚」。
// 它不追人、不伤人；听见鼓点就跑过去跟着拍肚皮。样子是自己设计的，不像任何现成角色。
import * as THREE from 'three';
import type { Ch5Play } from './chapter5_play';
import type { XZ } from './ch5_layout';

export type BeastMode = 'sleep' | 'walk' | 'dance' | 'awake' | 'thump' | 'calm' | 'peek';
export class Beast {
  g = new THREE.Group(); mode: BeastMode = 'sleep'; ear = 0; at: XZ;
  /** 正式模型的两只耳朵：睡着时往两边耷拉，听见声音竖起来 */ ears: THREE.Object3D[] | null = null;
  /** 还会不会被脚步声吵醒 */
  hears = true;
  /** 垫高多少（窝里的宝宝睡在花瓣上） */ base = 0;
  private body: THREE.Group; private earG: THREE.Group; private earM: THREE.MeshStandardMaterial; private eyes: THREE.Mesh[] = []; private paws: THREE.Mesh[] = []; private to: XZ | null = null; private then: BeastMode = 'sleep'; private yaw: number; private roll = 0; private t = 0; private beatN = 0;
  constructor(private P: Ch5Play, public home: XZ, public size = 1, yaw = 0) {
    this.at = [...home]; this.yaw = yaw; this.g.position.set(home[0], 0, home[1]); this.g.scale.setScalar(size); this.g.name = 'ch5_beast'; P.root.add(this.g); this.body = new THREE.Group(); this.g.add(this.body);
    const fur = P.std(size > 1.2 ? 0x8d6f58 : 0xa07f62), cream = P.std(0xf4e3c6), dark = P.std(0x2c2420), ball = new THREE.SphereGeometry(0.5, 18, 14); P.mesh(ball, fur, 0, 0.5, 0, this.body).scale.set(1.08, 1, 1); const b = P.mesh(ball, cream, 0, 0.46, 0.2, this.body); b.scale.set(0.8, 0.8, 0.72);
    for (const s of [-1, 1]) { const e = P.mesh(new THREE.SphereGeometry(0.05, 8, 6), dark, s * 0.17, 0.78, 0.4, this.body); this.eyes.push(e); this.paws.push(P.mesh(new THREE.SphereGeometry(0.12, 10, 8), fur, s * 0.42, 0.5, 0.36, this.body)); P.mesh(new THREE.SphereGeometry(0.13, 10, 8), fur, s * 0.24, 0.08, 0.34, this.body); }
    P.mesh(new THREE.SphereGeometry(0.045, 8, 6), dark, 0, 0.71, 0.47, this.body);
    this.earG = new THREE.Group(); this.earG.position.set(0, 0.97, 0); this.body.add(this.earG); this.earM = P.std(0xc99f7c) as THREE.MeshStandardMaterial; const ear = P.mesh(new THREE.ConeGeometry(0.15, 0.55, 8), this.earM, 0, 0.27, 0, this.earG); ear.scale.z = 0.5;
    for (const o of [...this.eyes, ...this.paws]) o.castShadow = false; P.merge(this.body, ...this.eyes, ...this.paws, this.earG);
  }
  /** 走过去，到了以后做什么 */
  go(to: XZ, then: BeastMode) { this.to = [...to]; this.then = then; this.mode = 'walk'; this.ear = 0; }
  /** 直接摆在那里 */
  put(at: XZ, mode: BeastMode) { this.at = [...at]; this.to = null; this.mode = mode; this.ear = 0; }
  /** 转过去朝着那里 */
  face(p: XZ) { this.yaw = Math.atan2(p[0] - this.at[0], p[1] - this.at[1]); }
  sleep() { this.mode = 'sleep'; this.ear = 0; }
  turnOver() { this.roll = 1; }
  get still() { return this.mode === 'sleep' || this.mode === 'calm'; }
  update(dt: number, _t: number) {
    this.t += dt; const P = this.P, m = this.mode;
    if (m === 'walk' && this.to) { const dx = this.to[0] - this.at[0], dz = this.to[1] - this.at[1], d = Math.hypot(dx, dz), v = this.then === 'dance' ? 3.6 : 1.7; if (d < 0.12) { this.mode = this.then; this.to = null; } else { this.at[0] += (dx / d) * Math.min(d, v * dt); this.at[1] += (dz / d) * Math.min(d, v * dt); this.yaw = Math.atan2(dx, dz); } }
    const up = m === 'sleep' || m === 'calm' ? 0 : 1, tap = m === 'dance' || m === 'awake' || m === 'thump', rate = m === 'thump' ? 5.6 : 7, ph = Math.sin(this.t * rate);
    if (tap) { const n = Math.floor((this.t * rate) / Math.PI); if (n !== this.beatN) { this.beatN = n; if (m !== 'dance' || n % 2) { P.snd.belly({ at: this.at, vol: m === 'dance' ? 0.35 : 0.8 }, 1 / Math.sqrt(this.size)); if (n % 2 || m === 'thump') P.fx.ring(this.at[0], this.at[1], 0, { k: 0.55 * this.size, color: 0xd9c3a8 }); } } }
    this.roll = Math.max(0, this.roll - dt * 1.2); this.g.position.set(this.at[0], this.base + (m === 'walk' ? Math.abs(Math.sin(this.t * 11)) * 0.16 : 0), this.at[1]); let dy = this.yaw - this.g.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); this.g.rotation.y += dy * Math.min(1, dt * 8);
    const br = up ? 0 : Math.sin(this.t * 1.96) * 0.035; this.body.scale.set(1 + br, (up ? 1 : 0.9) + br * 1.5 + (tap ? Math.abs(ph) * 0.05 : 0), 1 + br); this.body.rotation.z = Math.sin(this.roll * Math.PI) * 0.5; this.body.rotation.x = up ? 0 : 0.1;
    const lift = m === 'sleep' ? this.ear : m === 'calm' ? 0 : 1; this.earG.rotation.z = 1.75 * (1 - lift) + (this.ear > 0.5 ? Math.sin(this.t * 24) * 0.06 : 0); if (this.ears) { const z = this.earG.rotation.z; this.earG.rotation.z = 0; this.ears.forEach((e, i) => { const s = i ? -1 : 1; e.position.set(-s * .17, -.03, 0); e.rotation.set(0, s * .20, s * (.15 + z * .92)); }); } this.earM.color.setHex(0xc99f7c).lerp(RED, m === 'sleep' ? this.ear : 0);
    for (const e of this.eyes) e.scale.set(up ? 1 : 1.5, up ? 1 : 0.22, 1); this.paws.forEach((q, i) => q.position.set((i ? 1 : -1) * (tap ? 0.26 : 0.42), tap ? 0.5 + (i ? ph : -ph) * 0.08 : 0.42, tap ? 0.6 + (i ? ph : -ph) * 0.08 : 0.36));
  }
}
const RED = new THREE.Color(0xe0532f);
