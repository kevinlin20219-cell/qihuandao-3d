// 从花圃弹回平台：站上喷嚏花 → 花一鼓一鼓憋气 → 阿嚏！人举着双手飞过玻璃隔断和栏杆，落到北平台。领队先走，镜头跟着；别的伙伴两朵花轮流弹上来。
// 只在叫醒机器人以后用（主线里那次要自己挠花，在 ch4_flower.ts）。镜头和举手的姿势借 ch4_vine.ts 的。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { FLOWERS, type XZ } from './ch4_layout';
import { Hang, RideCam } from './ch4_vine';

const HOP = 0.55, PUFF = 0.85, FLY = 1.45, GAP = 0.7, HIGH = 3.1, UP = new THREE.Vector3(0, 1, 0), ss = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
const turn = (a: number, b: number, k: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
interface Jump { id: CharId; k: number; t: number; wait: number; from: THREE.Vector3; y0: number; to: XZ; hang: Hang; lead: boolean; on: boolean; shot: boolean; pos: THREE.Vector3; q: THREE.Quaternion; w: number; tuck: number; done?: () => void }
export class Pop {
  private js: Jump[] = []; private hangs = new Map<CharId, Hang>(); private cam: RideCam;
  constructor(private P: Ch4Play) { this.cam = new RideCam(P); }
  get lead() { return this.js.some((j) => j.lead); }
  get any() { return this.js.length > 0; }
  away(id: CharId) { return this.js.some((j) => j.id === id); }
  /** ids 第一个是领队，用离他最近的那朵花 */
  go(ids: CharId[], to: XZ[], yaw: number, done?: () => void) {
    const P = this.P; if (this.js.length) return; const k0 = P.dist(FLOWERS[0]) <= P.dist(FLOWERS[1]) ? 0 : 1;
    ids.forEach((id, i) => {
      const a = P.g.actors[id], k = i % 2 ? 1 - k0 : k0; P.unpost(id); P.pins.delete(id); let hang = this.hangs.get(id); if (!hang) this.hangs.set(id, (hang = new Hang(a)));
      this.js.push({ id, k, t: -i * GAP, wait: 0, from: a.pos, y0: 0, to: to[i % to.length], hang, lead: !i, on: false, shot: false, pos: a.pos, q: new THREE.Quaternion(), w: 0, tuck: 0, done: i ? undefined : done });
      if (i) { const b = 0.5 + i * 0.45; P.send(id, [FLOWERS[k][0] + Math.sin(b) * 1.9 * (i % 2 ? -1 : 1), FLOWERS[k][1] + Math.cos(b) * 1.9]); } // 后面的人先跑到花旁边
    });
    this.cam.start(yaw);
  }
  /** 每一步的开头（骨骼动作更新以前）调 */
  tick(dt: number) {
    for (const h of this.hangs.values()) h.release();
    for (const j of [...this.js]) {
      const P = this.P, a = P.g.actors[j.id], f = P.flower.flowers[j.k], top = P.W(FLOWERS[j.k][0], FLOWERS[j.k][1], f.top); j.t += dt;
      if (!j.on) { // 等前一个人飞走、自己也走到花边了再跳上去；走不过来的（等满 2 秒）直接放到花边
        if (a.goal && Math.hypot(a.goal.x - a.pos.x, a.goal.z - a.pos.z) < 0.4) { a.goal = null; a.holding = false; } if (j.t < 0) continue;
        const busy = this.js.some((o) => o !== j && o.on && !o.shot && o.k === j.k), far = P.dist(FLOWERS[j.k], a) > (j.lead ? 3.2 : 2.5); if (busy || (far && !j.lead && (j.wait += dt) < 2)) { j.t = 0; continue; }
        if (far) P.place(j.id, [FLOWERS[j.k][0] + 0.6, FLOWERS[j.k][1] + 1.8], Math.PI); j.on = true; a.goal = null; a.holding = false; j.from = a.pos.clone(); j.y0 = a.yaw; j.hang.measure(); if (j.lead) P.sfx('step_w');
      }
      const end = P.W(j.to[0], j.to[1]), north = Math.atan2(end.x - top.x, end.z - top.z), Q = (tilt: number, y: number) => new THREE.Quaternion().setFromAxisAngle(UP, y).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), tilt)); let y = north;
      if (j.t < HOP) { const k = j.t / HOP; j.pos.lerpVectors(j.from, top, k); j.pos.y += 4 * k * (1 - k) * 0.6; y = turn(j.y0, north, ss(k)); j.q.copy(Q(0, y)); j.w = 0; j.tuck = 0; }
      else if (j.t < HOP + PUFF) { const k = (j.t - HOP) / PUFF; f.t = f.peak(false) * (0.62 + 0.38 * k); /* 花鼓到最大 */ j.pos.copy(top); j.pos.y += 0.32 * ss(k) + 0.03 * Math.sin(j.t * 22) * k; j.q.copy(Q(0.05 * Math.sin(j.t * 17) * k, y)); j.w = ss((k - 0.35) / 0.5); j.tuck = 0; }
      else {
        if (!j.shot) { j.shot = true; f.burst(1); } const k = Math.min(1, (j.t - HOP - PUFF) / FLY); j.pos.lerpVectors(top, end, k); j.pos.y += 0.32 * (1 - k) + 4 * k * (1 - k) * HIGH; j.q.copy(Q(0.30 * Math.sin(Math.min(1, k * 1.7) * Math.PI) - 0.18 * Math.sin(Math.max(0, k - 0.6) * 2.5 * Math.PI), y)); j.w = 1 - ss((k - 0.84) / 0.16); j.tuck = ss(k * 5) * (1 - ss((k - 0.6) / 0.35)) * 0.95;
        if (k >= 1) { this.land(j, end, y); continue; }
      }
      a.teleport(j.pos.clone(), y); P.pins.set(j.id, { p: j.pos.clone(), yaw: y });
    }
    const L = this.js.find((j) => j.lead); if (L) { const u = Math.max(0, Math.min(1, (L.t - HOP - PUFF) / FLY)); this.cam.step(dt, L.t, HOP + PUFF + FLY, new THREE.Vector3(3.5, 0.5 + 0.3 * u, 1.5 - 2.0 * u), new THREE.Vector3(0, 0.1, -0.5)); }
  }
  private land(j: Jump, at: THREE.Vector3, yaw: number) { const P = this.P; this.js = this.js.filter((o) => o !== j); P.pins.delete(j.id); P.g.actors[j.id].teleport(at, yaw); P.sfx('step_w'); if (j.id === 'oudi') P.ball.foot(); if (j.lead) { this.cam.stop(); j.done?.(); } }
  /** 画每一帧之前：两手举高、腿收起来 */
  draw() { for (const j of this.js) if (j.on) this.put(j); }
  /** 抱着花盆的人：只举右手 */
  regrip(id: CharId) { const j = this.js.find((o) => o.id === id && o.on); if (j) this.put(j, true); }
  private put(j: Jump, right = false) { j.hang.pose(j.pos, j.q, j.hang.over(j.pos, j.q), new THREE.Vector3(-3.4, 0, 0).applyQuaternion(j.q), j.w, j.tuck, 0.18 * Math.sin(j.t * 9) * j.tuck, 0, right); }
  dispose() { for (const h of this.hangs.values()) h.release(); this.cam.stop(); this.js = []; this.hangs.clear(); }
}
