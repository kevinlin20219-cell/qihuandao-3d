// Y4 后半：雾林。雾里只看得清几米，风铃每 3 秒响一次：耳朵听得出从哪边来，同时有一排花瓣从那边飘过来。敲响一只，雾散一片、花开一圈。走错了只会绕回上一只风铃。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { BAMBOO, BELLS, PECKER, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';

export class Bells implements Part {
  stages: Part['stages'] = ['bells']; private g: { all: THREE.Group; swing: THREE.Group; lamp: THREE.MeshStandardMaterial; amp: number }[]; private ringT = 1.2; private otherT = 4; private lostT = 0; private lost = 0; private near = false;
  constructor(private P: Ch5Play) {
    this.g = BELLS.map(([x, z]) => {
      const all = new THREE.Group(); all.position.set(x, 0, z); P.root.add(all); P.box(0, 1.25, 0, 0.12, 2.5, 0.12, 0x7a5a45, 0, all); P.box(0.36, 2.42, 0, 0.85, 0.09, 0.09, 0x7a5a45, 0, all); P.col(x, 1, z, 0.24, 2, 0.24);
      const swing = new THREE.Group(); swing.position.set(0.66, 2.38, 0); all.add(swing); const glass = P.mesh(new THREE.SphereGeometry(0.17, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.62), P.std(0x9fdcec, 0x2f6f86, 0.6), 0, -0.24, 0, swing); (glass.material as THREE.Material).side = THREE.DoubleSide; P.box(0, -0.46, 0, 0.015, 0.36, 0.015, 0x55606a, 0, swing); P.box(0, -0.8, 0, 0.13, 0.4, 0.012, 0xf2708f, 0x5a1c2c, swing);
      const lamp = P.std(0xffe9b0, 0xffc04a, 0) as THREE.MeshStandardMaterial; P.mesh(new THREE.BoxGeometry(0.2, 0.26, 0.2), lamp, -0.16, 2.2, 0, all); P.merge(all, swing); P.merge(swing, glass); return { all, swing, lamp, amp: 0 };
    });
  }
  private get k() { return this.P.s.bells; }
  /** 雾有多浓（1 = 看不清）：敲响过的风铃旁边散开 */
  fog(x: number, z: number) { let f = 1; for (let i = 0; i < this.k; i++) { const d = Math.hypot(BELLS[i][0] - x, BELLS[i][1] - z); f = Math.min(f, 0.42 + 0.58 * Math.max(0, Math.min(1, (d - 5) / 5))); } return f; }
  restore() { this.ringT = 1.2; }
  update(dt: number) {
    const P = this.P, k = this.k, b = BELLS[k]; if (!b) return; const p = P.local(), d = P.dist(b);
    if (P.busy) return; if ((this.ringT -= dt) <= 0) { this.ringT = 3; this.g[k].amp = 1; P.snd.bell({ at: b, vol: d < 5 ? 1 : 0.85 }); if (d > 4) P.fx.from(b[0], b[1]); else P.fx.ring(b[0], b[1], 2, { y: 1.7 }); }
    if ((this.otherT -= dt) <= 0) { this.otherT = 5 + Math.random() * 3; const w = P.dist(PECKER) < P.dist(BAMBOO), q = w ? PECKER : BAMBOO; if (w) P.snd.peck({ at: q }); else P.snd.leaves({ at: q }); if (P.dist(q) < 14) P.fx.from(q[0], q[1], 0xb9b7a6); if (P.dist(q) < 4) P.then(P.g.active, w ? '是啄木鸟，不是风铃。' : '是竹叶在响，不是风铃。', 2, 'not_' + w); }
    // 越走越远：雾一卷，又绕回上一只风铃
    const from: XZ = k ? BELLS[k - 1] : [0, 33], far = Math.hypot(b[0] - from[0], b[1] - from[1]) + 6.5; if (d > far && p.z < 33.4) this.lostT += dt; else this.lostT = 0;
    if (this.lostT > 0.6) { this.lostT = 0; this.lost++; P.err(); P.g.ui.fade(true); P.play([[0.5, () => P.g.squad.forEach((id, i) => P.place(id, [from[0] + (i % 2 ? 0.9 : -0.8), from[1] - 1.3 + Math.floor(i / 2) * 0.9]))], [0.9, () => { P.g.ui.fade(false); this.ringT = 0.6; P.now(P.g.active, '咦，又绕回来了。停下来听一听。', 2.4); }]]); }
    if (d < 4.5 && !this.near) { this.near = true; P.then(P.g.active, '看见了！在那里！', 1.6, 'seebell' + k); } else if (d > 7) this.near = false;
  }
  e() {
    const P = this.P, s = P.s, k = this.k, b = BELLS[k]; if (!b || P.dist(b) > 2) return false; s.bells++; P.save(); P.progress(); this.near = false; this.g[k].amp = 2.2; this.ringT = 3.2; P.snd.bell({ at: b, vol: 1.3 }); P.snd.bloom({ at: b }); for (const [i, r] of [2, 1, 0].entries()) P.fx.ring(b[0], b[1], r, { y: 1.2, k: 1 + i * 0.5 }); P.sh.bloom(k + 1, 1);
    const L: [Parameters<Ch5Play['now']>[0], string, number][][] = [[['beibei', '雾散开了……花也开了！', 2.4], ['paipai', '一个声音回来，就开一片花！', 2.6], ['youyou', '铃铛下面有小纸条，风一吹就摆！', 2.6]], [['oudi', '第二只！还有一只，听！', 2.2]], [['hanhan', '三只都响了！雾全散了！', 2.4], ['paipai', '前面有一扇木门，关着呢。', 2.4]]];
    P.g.ui.clearLines(); P.talk(L[k]); if (s.bells >= 3) { P.arrive.beast.hears = false; P.goto('gate'); } return true;
  }
  anim(dt: number, t: number) { this.g.forEach((b, i) => { const on = i < this.k; b.amp = Math.max(on ? 0.25 : 0.06, b.amp - dt * 0.7); b.swing.rotation.z = Math.sin(t * 5 + i) * 0.3 * b.amp; b.swing.rotation.x = Math.sin(t * 4.1 + i * 2) * 0.2 * b.amp; b.lamp.emissiveIntensity = on ? 1.6 : i === this.k && this.P.s.stage === 'bells' ? 0.35 + 0.5 * Math.min(1, b.amp) : 0; }); }
  step(): Step { return 'bell'; }
  target(): XZ | null { return BELLS[Math.min(2, this.k)]; }
  task(): Task { const P = this.P, b = BELLS[Math.min(2, this.k)]; return { title: '听风铃，找路', tip: P.dist(b) < 2 ? '按 [E] 敲响风铃' : '花瓣从哪边飘来，就往哪边走', n: [this.k, 3, '敲响'] }; }
  keys(k: [string, string][]) { const b = BELLS[this.k]; if (b && this.P.dist(b) < 2) k.push(['E', '敲风铃']); }
  /** 第三级提示：风铃连着响几下 */
  help() { this.ringT = 0; }
}
