// 喷嚏花：一直在「阿……阿——嚏！」地一鼓一鼓。鼓到最大那一刻挠它（按 F），就会打一个大喷嚏，把上面的东西弹飞。门口的小花和花圃里的两朵大花共用。
import * as THREE from 'three';
import type { Ch4Play } from './chapter4_play';
import type { XZ } from './ch4_layout';

export class Sneeze {
  g = new THREE.Group(); t = 0; head = new THREE.Group(); private pollen: THREE.Mesh[] = []; private puff = 9; private big = 0;
  /** 站在花上时脚的高度 */
  readonly top: number;
  constructor(P: Ch4Play, at: XZ, readonly size: number, y = 0) {
    const s = size, G = this.g; G.name = 'ch4_flower'; G.position.set(at[0], y, at[1]); P.root.add(G); this.top = y + 0.62 * s;
    P.mesh(new THREE.CylinderGeometry(0.16 * s, 0.24 * s, 0.4 * s, 8), P.std(0x4f8a3f), 0, 0.2 * s, 0, G); G.add(this.head); this.head.position.y = 0.36 * s;
    const pm = P.std(0xe88ab0, 0x5a1a34, 0.35), pg = new THREE.SphereGeometry(0.42 * s, 12, 8); for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2, o = P.mesh(pg, pm, Math.cos(a) * 0.62 * s, 0.06 * s, Math.sin(a) * 0.62 * s, this.head); o.scale.set(1, 0.34, 0.8); o.rotation.y = -a; }
    const c = P.mesh(new THREE.SphereGeometry(0.46 * s, 16, 10), P.std(0xf4d070, 0x6a4a10, 0.4), 0, 0.06 * s, 0, this.head); c.scale.y = 0.5;
    const dot = P.glow(0xfff2b0); for (let i = 0; i < 10; i++) { const o = P.mesh(new THREE.SphereGeometry(0.06 * s, 6, 4), dot, 0, 0, 0, G); P.keep(o).visible = false; this.pollen.push(o); }
  }
  /** 放宽以后鼓得慢一些 */
  peak(easy: boolean) { return easy ? 3 : 2.4; }
  win(easy: boolean) { return easy ? 1 : 0.6; }
  tick(dt: number, easy: boolean) { this.t += dt; const P = this.peak(easy), w = this.win(easy); if (this.t - dt <= P + w && this.t > P + w) this.burst(0.35, false); if (this.t > P + w + 1.1) this.t = 0; }
  judge(easy: boolean): 'early' | 'ok' | 'late' { const d = this.t - this.peak(easy), w = this.win(easy); return d < -w ? 'early' : d > w ? 'late' : 'ok'; }
  /** 鼓到最大了：就是现在挠 */
  now(easy: boolean) { return Math.abs(this.t - this.peak(easy)) <= this.win(easy); }
  /** 上面的横条：文字、进度、谁、按哪个键、是不是现在 */
  label(easy: boolean): [string, number, null, string, boolean] { const p = this.peak(easy), w = this.win(easy), t = this.t; return t < p * 0.4 ? ['花在鼓气：阿……', t / p, null, 'F', false] : t < p - w ? ['花在鼓气：阿————', t / p, null, 'F', false] : t <= p + w ? ['阿嚏！快挠它！', 1, null, 'F', true] : ['花在歇气，等一等', 0, null, 'F', false]; }
  /** 打过几次喷嚏、最近一次多响（给声音看） */
  blow = 0; get force() { return this.big; }
  burst(k = 1, reset = true) { this.puff = 0; this.big = k; this.blow++; if (reset) this.t = -0.6; }
  anim(dt: number, easy = false) {
    const p = this.peak(easy), w = this.win(easy), t = this.t, bump = (x: number) => Math.max(0, Math.sin(Math.min(1, Math.max(0, x)) * Math.PI)); let k = t < p * 0.4 ? 0.35 * bump(t / (p * 0.4)) : t < p - w ? 0.12 + 0.5 * bump((t - p * 0.4) / (p * 0.6 - w)) : t <= p + w ? 1 : 0; this.puff += dt;
    const e = Math.max(0, 1 - this.puff * 2.4) * this.big; this.head.scale.lerp(new THREE.Vector3(1 + k * 0.28 - e * 0.25, 1 + k * 0.9 + e * 1.2, 1 + k * 0.28 - e * 0.25), Math.min(1, dt * 12)); this.head.rotation.z = k * 0.06 * Math.sin(t * 24);
    this.pollen.forEach((o, i) => { const u = this.puff / 1.1; o.visible = u < 1; if (u < 1) { const a = i * 2.4, r = u * (0.5 + (i % 3) * 0.4) * this.size * (0.5 + this.big); o.position.set(Math.cos(a) * r, 0.5 * this.size + u * (1.6 + (i % 4) * 0.5) * this.big * this.size, Math.sin(a) * r); } });
  }
}
