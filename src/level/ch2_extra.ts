// 第二章新内容的总管（12-26「加内容」）：挑漂木（ch2_jam.ts，主线）、石钮和瀑布、蘑菇圈、碎片、笔记石（ch2_side.ts）、瀑布后的山洞（ch2_cave.ts）。
// chapter2_play.ts 只在各处调用这里，原来的机关、台词、存档阶段都不动。新进度放在存档的 x 里。
import { sfx12 } from './ch12_sfx';
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch2Play } from './chapter2_play';
import { Cave } from './ch2_cave';
import { Jam } from './ch2_jam';
import { secretHtml, X2_HINTS } from './ch2_notes';
import { Ch2Side } from './ch2_side';
import { fixX2, readKeep2, writeKeep2, type Keep2, type V3, type X2Save, type XZ } from './ch2_spots';
import type { Ch2World } from './ch2_world';

export interface Shot { /** 镜头从 p 到 q，看着 l（本章坐标），d 秒 */ p: V3; q: V3; l: V3; d: number; /** 开始时做什么 */ f?: () => void }
type NextFn = (id: CharId, go: string) => string;

export class Ch2Extra {
  s: X2Save; keep: Keep2 = readKeep2(); root = new THREE.Group(); origin: THREE.Vector3; jam: Jam; side: Ch2Side; cave: Cave; /** 正在念台词，先别走开（秒） */ busy = 0;
  private owned: { dispose(): void }[] = []; private cols: RAPIER.Collider[] = []; private dark: { t: number; f: (() => void) | null } | null = null; private timers: { t: number; f: () => void }[] = []; private v = new THREE.Vector3();
  constructor(public P: Ch2Play) {
    this.s = fixX2((P.s as unknown as { x?: unknown }).x, P.s.stage, P.s.segs); (P.s as unknown as { x: X2Save }).x = this.s; this.origin = P.g.ch2!.world(0, 0, 0); this.root.name = 'ch2_extra'; P.root.add(this.root); this.cave = new Cave(this); this.jam = new Jam(this); this.side = new Ch2Side(this);
  }
  get g() { return this.P.g; }
  get id(): CharId { return this.g.active; }

  // ---------- 小工具（坐标都是本章的） ----------
  own(...l: ({ dispose(): void } | null | undefined)[]) { for (const o of l) if (o && !this.owned.includes(o)) this.owned.push(o); }
  W(x: number, z: number, y = .05) { return new THREE.Vector3(this.origin.x + x, this.origin.y + y, this.origin.z + z); }
  loc(a: Actor = this.g.leader) { const p = a.pos; return new THREE.Vector3(p.x - this.origin.x, p.y - this.origin.y, p.z - this.origin.z); }
  distTo(q: XZ, a: Actor = this.g.leader) { const p = a.pos; return Math.hypot(p.x - this.origin.x - q[0], p.z - this.origin.z - q[1]); }
  near(q: XZ, r: number) { return this.distTo(q) < r && Math.abs(this.g.leader.pos.y - this.origin.y) < 1.4; }
  get cam(): THREE.Vector3 | null { return ((window as any).__qhd?.camera?.position as THREE.Vector3 | undefined) ?? null; }
  camLocal(c: THREE.Vector3) { return this.v.copy(c).sub(this.origin); }
  /** 看不见的碰撞盒，离开本章时一起拆掉 */
  box(c: V3, s: V3, yaw: number) { const q = this.g.ph.box(this.W(c[0], c[2], c[1]), { x: s[0], y: s[1], z: s[2] }, yaw); this.cols.push(q); return q; }
  /** 正站在这块地方的人先挪开，免得被关在碰撞里 */
  clear(x: number, z: number, hw: number, hd: number, yaw: number) { for (const a of Object.values(this.g.actors)) { const l = this.loc(a), dx = l.x - x, dz = l.z - z, c = Math.cos(yaw), s = Math.sin(yaw), u = dx * c - dz * s, w = dx * s + dz * c; if (Math.abs(u) > hw + .35 || Math.abs(w) > hd + .35 || l.y > 1.2) continue; const k = (u < 0 ? -1 : 1) * (hw + .55); a.teleport(this.W(x + k * c + w * s, z - k * s + w * c)); } }
  /** 台词。cut = 打断正在说的 */
  say(who: CharId, t: string, dur = 2.4, cut = true) { this.g.ui.say(who, t, dur, undefined, cut); }
  then(who: CharId, t: string, dur = 2.4) { this.g.ui.say(who, t, dur); }
  once(k: string, f: () => void) { if (this.s.said.includes(k)) return false; this.s.said.push(k); f(); return true; }
  later(t: number, f: () => void) { this.timers.push({ t, f }); }
  save() { this.P.save(); }
  saveKeep() { writeKeep2(this.keep); }
  progress() { this.P.progress(); }
  err() { this.P.stepErr++; }
  has(k: number) { return this.keep.shards.includes(k); }
  /** 音效以后在声音那一步接 */
  sfx(n: string) { sfx12(n); }
  /** 黑一下屏，中间换场景 */
  blink(f: () => void) { if (this.dark) { const o = this.dark.f; this.dark.f = () => { o?.(); f(); }; return; } this.dark = { t: 0, f }; this.g.ui.fade(true); }
  get blinking() { return !!this.dark; }
  /** 一段一段的镜头，放完做 done */
  film(L: Shot[], done?: () => void) { const g = this.g, go = (i: number) => { const s = L[i]; if (!s) { done?.(); return; } s.f?.(); g.cinematic = { t: 0, dur: s.d, from: this.W(s.p[0], s.p[2], s.p[1]), to: this.W(s.q[0], s.q[2], s.q[1]), look: this.W(s.l[0], s.l[2], s.l[1]), onDone: () => { if (!this.gone) go(i + 1); } }; }; this.freeCam(); go(0); }
  private gone = false;

  // ---------- 固定镜头（拉木头、在山洞里） ----------
  private fix: { p: V3; l: V3; hard: boolean } | null = null; private vk = 0; private vp = new THREE.Vector3(); private vl = new THREE.Vector3(); private own2 = false;
  /** 这一步镜头放在 p 看着 l（慢慢移过去）；不再调用就慢慢还回去 */
  direct(p: V3, l: V3) { this.fix = { p, l, hard: false }; }
  /** 山洞里：镜头一直固定，走路方向也跟着它 */
  fixCam(p: V3, l: V3) { this.fix = { p, l, hard: true }; }
  freeCam() { this.fix = null; this.vk = 0; if (this.own2) { this.own2 = false; delete (window as any).__qhd?.camOverride; } }
  private view(dt: number, yaw: number): number {
    const Q = (window as any).__qhd, c = Q?.cam as { yaw: number; pitch: number; dist: number } | undefined; if (!Q || !c) return yaw; const F = this.fix; this.fix = null; if (this.g.cinematic) { if (this.vk > 0 || this.own2) this.freeCam(); return this.cave.inside ? 0 : yaw; }
    if (F) { const p = this.W(F.p[0], F.p[2], F.p[1]), l = this.W(F.l[0], F.l[2], F.l[1]); if (this.vk <= 0) { this.vp.copy(p); this.vl.copy(l); } const e = Math.min(1, dt * 4); this.vp.lerp(p, e); this.vl.lerp(l, e); if (F.hard) { this.vk = 1; c.yaw = 0; } }
    this.vk = Math.max(0, Math.min(1, this.vk + (F ? dt * 2 : -dt * 2))); if (this.vk <= 0) { if (this.own2) { this.own2 = false; delete Q.camOverride; } return yaw; }
    const L = this.g.leader.pos.clone(); L.y += this.g.leader.def.height * .85; const cp = Math.cos(c.pitch), P = new THREE.Vector3(L.x + Math.sin(c.yaw) * cp * c.dist, L.y + Math.sin(c.pitch) * c.dist, L.z + Math.cos(c.yaw) * cp * c.dist), k = this.vk * this.vk * (3 - 2 * this.vk); P.lerp(this.vp, k); L.lerp(this.vl, k); this.own2 = true; Q.camOverride = { pos: [P.x, P.y, P.z], look: [L.x, L.y, L.z] }; return this.cave.inside ? 0 : yaw;
  }

  // ---------- 读档、搭场景 ----------
  restore() { this.jam.restore(); this.side.restore(); this.cave.restore(); }
  dress(w: Ch2World) { this.jam.dress((n, k) => w.prop(n, k)); this.side.dress(w); this.cave.dress(w); this.side.restore(); }

  // ---------- 按键 ----------
  get lock() { return !!this.g.cinematic || !!this.dark || this.busy > 0 || this.jam.lock || this.side.lock || this.cave.lock; }
  /** 现在不能换人、换队 */
  get noSwitch() { return this.lock; }
  interact(): boolean { if (this.dark || this.busy > 0) return true; if (this.cave.inside) return this.cave.interact(); return this.jam.interact() || this.side.interact(); }
  skill(): boolean { if (this.cave.inside) return this.id !== 'paipai' && this.id !== 'beibei' ? false : this.id === 'beibei' ? (this.say('beibei', '石壁凉凉的，那边有水声。', 1.8), true) : false; return this.side.skill() || this.jam.skill(); }
  callF(): boolean { if (this.cave.inside) return true; return this.jam.callF() || this.side.callF(); }
  /** 在山洞里不能走远：掉水、卡住以后回哪里 */
  safe(a: Actor): THREE.Vector3 | null { if (this.cave.inside) return this.W(-400, 1.6); const l = this.loc(a); if (this.P.s.stage === 'reunited' && l.z < -37) { const q = this.side.safe(); return this.W(q[0], q[1]); } return null; }
  get exitOk() { return this.side.exitOk(); }

  // ---------- 任务卡、按键条、提示、笔记 ----------
  task(next: NextFn): Task | null { return this.cave.task(next) ?? this.jam.task(next) ?? this.side.task(next); }
  eDo(): string { if (this.dark || this.busy > 0 || this.g.cinematic) return ''; return this.cave.inside ? this.cave.eDo() : this.jam.eDo() || this.side.eDo(); }
  fDo(): string { return this.dark || this.cave.inside || this.g.cinematic ? '' : this.jam.fDo() || this.side.fDo(); }
  /** 正拉着、正数着的时候，按键条只留要按的那个 */
  keys(): [string, string][] | null { const A = this.jam.act; if (A) return A.log === 1 ? [['S', '往后退']] : [['F', '拉绳子']]; if (this.jam.counting) return [['E', '拉']]; if (this.side.lock) return [['E', '按下去']]; return this.lock ? [] : null; }
  /** 现在这一步（没有就用原来的） */
  step(): string | null { return this.cave.stepName() ?? this.jam.stepName() ?? this.side.stepName(); }
  hints(st: string) { return X2_HINTS[st] ?? null; }
  spot(st: string): THREE.Vector3 | null { const q = this.cave.spotOf(st) ?? this.jam.spotOf(st) ?? this.side.spotOf(st); return q ? new THREE.Vector3(...q) : null; }
  /** 按到第 2 级：镜头转过去看一眼 */
  hinted(tier: number, q: THREE.Vector3 | null) { const g = this.g; if (tier !== 1 || !q || g.cinematic || this.lock || this.cave.inside) return; const L = q.clone().add(this.origin); L.y += .9; const P = g.leader.pos.clone(); P.y += 1.9; const d = P.clone().sub(L).setY(0), far = d.length(); if (far < 2.5) return; d.normalize(); const F = P.clone().addScaledVector(d, 2.4), T = far > 9 ? L.clone().addScaledVector(d, 6.5).setY(L.y + 2.4) : F.clone(); g.cinematic = { t: 0, dur: far > 9 ? 2.6 : 1.7, from: F, to: T, look: L }; }
  notes() { return secretHtml(this); }

  // ---------- 每一步 ----------
  /** 最前面：把上一步摆过的骨头放回去，镜头固定时走路方向跟着镜头 */
  begin(dt: number, yaw: number): number {
    this.unpose(); const D = this.dark; if (D) { const b = D.t; D.t += dt; if (b < .42 && D.t >= .42) { const f = D.f; D.f = null; f?.(); } if (D.t >= .62) { this.dark = null; this.g.ui.fade(false); } } this.busy = Math.max(0, this.busy - dt); if (this.timers.length) { for (const q of this.timers) q.t -= dt; const L = this.timers.filter((q) => q.t <= 0); this.timers = this.timers.filter((q) => q.t > 0); for (const q of L) q.f(); } return this.view(dt, yaw);
  }
  after(dt = 1 / 60) { this.jam.after(); this.side.rail(dt); }
  update(dt: number, t: number) { this.jam.update(dt, t); this.side.update(dt, t); this.cave.update(dt); }
  /** 动画之后：拉绳子、抱水车的手 */
  bones(dt: number, t: number) { const K = (a: Actor) => this.keepBones(a); this.jam.bones(dt, t, K); this.cave.bones(K); this.side.hop(dt); }
  private kept = new Map<Actor, { b: THREE.Object3D[]; q: Float32Array; p: Float32Array; on: boolean }>();
  private keepBones(a: Actor) { let k = this.kept.get(a); if (!k || !k.b.length) { const b: THREE.Object3D[] = []; a.model?.traverse((o) => { if ((o as THREE.Bone).isBone) b.push(o); }); k = { b, q: new Float32Array(b.length * 4), p: new Float32Array(b.length * 3), on: false }; this.kept.set(a, k); } if (k.on) return; k.on = true; k.b.forEach((o, i) => { o.quaternion.toArray(k!.q, i * 4); o.position.toArray(k!.p, i * 3); }); }
  private unpose() { for (const k of this.kept.values()) { if (!k.on) continue; k.on = false; k.b.forEach((o, i) => { o.quaternion.fromArray(k.q, i * 4); o.position.fromArray(k.p, i * 3); }); } }

  /** 离开本章：镜头、灯、姿势还原，自己建的都释放 */
  dispose() {
    this.gone = true; this.unpose(); this.kept.clear(); this.timers = []; if (this.dark) { this.dark = null; this.g.ui.fade(false); } this.cave.off(); this.freeCam(); this.g.ui.gauge(null, null); this.jam.leave(); this.side.leave(); this.root.traverse((o) => { const s = o as THREE.Sprite; if (s.isSprite) { s.material.map?.dispose(); s.material.dispose(); } });
    for (const c of this.cols) this.g.ph.remove(c); this.cols = []; this.root.removeFromParent(); for (const o of this.owned) o.dispose(); this.owned = []; for (const a of Object.values(this.g.actors)) a.lockYaw = false;
  }
}
