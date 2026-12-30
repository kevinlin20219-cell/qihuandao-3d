// 滑藤：双手抓住藤、挂在藤下面，顺着藤一路滑下来；镜头在旁边跟着，落地时接回平时的跟随镜头。别的伙伴隔一会儿一个，跟着滑下来。
// 用在两处：北平台 → 花圃；瞭望台 → 北平台。藤的模型在 tools/envart/ch4/side4.py（svine4、nvine4），两头的坐标和垂度要和那边的 VINE_G、VINE_N 一样。
// 人的姿势只在画每一帧之前改（胳膊、腿、身子的朝向），下一帧开始时先放回去，公用的人物文件不动。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import type { XZ } from './ch4_layout';
import { Hold } from './ch5_hold';

type P3 = [number, number, number];
export interface Line { a: P3; b: P3; sag: number; /** 在藤的哪里要把腿抬起来（下面有玻璃隔断） */ over?: number }
export const VINE_G: Line = { a: [-9.2, 5.55, -12.12], b: [-8.85, 1.42, -3.3], sag: 0.1, over: 0.355 }, VINE_N: Line = { a: [5.6, 10.55, -19.08], b: [2.3, 4.3, -12.42], sag: 0.14 };
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), UP = V(0, 1, 0), ss = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
const on = (L: Line, t: number) => V(L.a[0] + (L.b[0] - L.a[0]) * t, L.a[1] + (L.b[1] - L.a[1]) * t - L.sag * 4 * t * (1 - t), L.a[2] + (L.b[2] - L.a[2]) * t);
/** 从藤的哪里抓上去、哪里松手；抓上去、滑、跳下来各几秒；后面的人隔几秒 */
const U0 = 0.05, U1 = 0.9, MOUNT = 0.6, SLIDE = 2.5, DROP = 0.42, GAP = 0.75;

/** 挂在藤上的姿势：量好肩膀和胳膊，算出身子该在哪；画之前把两只手放到藤上、腿收起来 */
export class Hang extends Hold {
  private legs: { up: THREE.Bone; low: THREE.Bone; foot: THREE.Bone; rest: [THREE.Quaternion, THREE.Quaternion, THREE.Quaternion] }[] = []; private sh = V(); private len = 0; private saved = new Map<THREE.Bone, THREE.Quaternion>(); private dirty = false;
  constructor(readonly a: Actor) { super(new THREE.Object3D()); }
  private get h() { return this.a.def.height; }
  /** 站着的时候量一次：肩膀在哪、胳膊多长 */
  measure() {
    const a = this.a, m = a.model as THREE.Object3D | null; this.sh.set(0, this.h * 0.66, 0); this.len = this.h * 0.34; if (!m) return; if (m !== this.model) { this.bind(m); this.bindLegs(m); } if (this.arms.length < 2) return;
    m.updateWorldMatrix(true, true); const w = (b: THREE.Bone) => V().setFromMatrixPosition(b.matrixWorld), S = w(this.arms[0].arm).add(w(this.arms[1].arm)).multiplyScalar(0.5); this.sh.copy(S.sub(a.root.position)).applyAxisAngle(UP, -a.root.rotation.y); this.sh.x = 0; const A = this.arms[0], l1 = w(A.arm).distanceTo(w(A.fore)); this.len = l1 + A.l2 * (l1 / A.l1);
  }
  private bindLegs(m: THREE.Object3D) {
    this.legs = []; let sk: THREE.Skeleton | null = null; m.traverse((o) => { const s = (o as THREE.SkinnedMesh).skeleton; if (s && !sk && s.bones.some((b) => /LeftUpLeg$/.test(b.name))) sk = s; }); if (!sk) return; const S = sk as THREE.Skeleton, find = (n: string) => S.bones.find((b) => b.name.endsWith(n));
    const rot = (b: THREE.Object3D | null) => { const i = S.bones.indexOf(b as THREE.Bone), q = Q(); if (i < 0) return null; S.boneInverses[i].clone().invert().decompose(V(), q, V()); return q; }, local = (b: THREE.Bone) => { const p = rot(b.parent), q = rot(b)!; return p ? p.invert().multiply(q) : b.quaternion.clone(); };
    for (const n of ['Left', 'Right']) { const up = find(n + 'UpLeg'), low = find(n + 'Leg'), foot = find(n + 'Foot'); if (up && low && foot) this.legs.push({ up, low, foot, rest: [local(up), local(low), local(foot)] }); }
  }
  /** 抓的地方 → 脚底该在哪（世界坐标） */
  root(grip: THREE.Vector3, q: THREE.Quaternion) { return grip.clone().sub(V(-this.len * 0.46, this.len * 0.80, this.len * 0.32).add(this.sh).applyQuaternion(q)); }
  /** 两只手举过头顶时，手该在哪 */
  over(pos: THREE.Vector3, q: THREE.Quaternion) { return V(0, this.len * 0.92, this.len * 0.22).add(this.sh).applyQuaternion(q).add(pos); }
  /** 放回没改以前的样子：每帧开头调一次 */
  release() { if (!this.dirty) return; this.dirty = false; for (const [b, q] of this.saved) b.quaternion.copy(q); this.saved.clear(); this.a.root.rotation.set(0, this.a.yaw, 0); }
  /** 画之前调：w = 姿势用几成（抓上去时从 0 到 1，松手时退回 0） */
  pose(pos: THREE.Vector3, q: THREE.Quaternion, grip: THREE.Vector3, T: THREE.Vector3, w: number, tuck: number, kick: number, lift: number, /** 只重摆右手：另一只手抱着花盆 */ right = false) {
    const a = this.a, m = a.model as THREE.Object3D | null; a.root.position.copy(pos); a.root.quaternion.copy(q); if (!m || m !== this.model || this.arms.length < 2) { this.dirty = true; return; }
    const all = [...this.arms.flatMap((A) => [A.arm, A.fore, A.hand, ...A.tips.map((t) => t.b)]), ...this.legs.flatMap((l) => [l.up, l.low, l.foot])]; if (!this.dirty) for (const b of all) this.saved.set(b, b.quaternion.clone()); this.dirty = true; m.updateWorldMatrix(true, true);
    const F = V(0, 0, 1).applyQuaternion(q), L = V(1, 0, 0).applyQuaternion(q), U = V(0, 1, 0).applyQuaternion(q), X = Q(), wp = (b: THREE.Bone) => V().setFromMatrixPosition(b.matrixWorld);
    const setW = (b: THREE.Bone, want: THREE.Quaternion) => { b.quaternion.copy(b.parent!.getWorldQuaternion(Q()).invert().multiply(want)); b.updateWorldMatrix(false, true); };
    for (const A of this.arms) {
      if (right && A.side > 0) continue;
      const out = L.clone().multiplyScalar(A.side), sh = wp(A.arm), l1 = sh.distanceTo(wp(A.fore)), l2 = A.l2 * (l1 / A.l1), h = this.h;
      const to = grip.clone().addScaledVector(T, -A.side * h * 0.075).addScaledVector(F, -h * 0.03).addScaledVector(U, -h * 0.005), dir = to.clone().sub(sh), d = Math.min(dir.length(), (l1 + l2) * 0.985); dir.normalize(); to.copy(sh).addScaledVector(dir, d);
      const pole = out.clone().addScaledVector(U, -0.55).addScaledVector(F, -0.25); pole.addScaledVector(dir, -pole.dot(dir)).normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), e = sh.clone().addScaledVector(dir, x).addScaledVector(pole, Math.sqrt(Math.max(0, l1 * l1 - x * x)));
      const point = (b: THREE.Bone, rest: THREE.Quaternion, c: THREE.Bone, want: THREE.Vector3) => { b.quaternion.copy(rest); b.updateWorldMatrix(false, true); const o = wp(b), cur = wp(c).sub(o).normalize(), wq = b.getWorldQuaternion(Q()); X.setFromUnitVectors(cur, want.clone().sub(o).normalize()); setW(b, X.clone().multiply(wq)); };
      point(A.arm, A.rest[0], A.fore, e); point(A.fore, A.rest[1], A.hand, to);
      const f = U.clone().addScaledVector(F, 0.42).normalize(), palm = F.clone().addScaledVector(U, -0.42); palm.addScaledVector(f, -palm.dot(f)).normalize(); const tn = V().crossVectors(palm, f).multiplyScalar(A.side).normalize();
      setW(A.hand, Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, tn, V().crossVectors(f, tn))).multiply(A.grip)); for (const t of A.tips) t.b.quaternion.copy(t.q);
    }
    if (!right) this.legs.forEach((l, i) => { const s = i ? -1 : 1, turn = (b: THREE.Bone, rest: THREE.Quaternion, ang: number) => { b.quaternion.copy(rest); b.updateWorldMatrix(false, true); setW(b, Q().setFromAxisAngle(L, ang).multiply(b.getWorldQuaternion(Q()))); }; turn(l.up, l.rest[0], -(1.05 * tuck + kick * s * (1 - lift) + 0.5 * lift)); turn(l.low, l.rest[1], 1.25 * tuck + kick * s * 0.6 * (1 - lift) - 0.85 * lift); l.foot.quaternion.copy(l.rest[2]); });
    if (w < 1) for (const [b, q0] of this.saved) if (!right || this.arms.some((A) => A.side < 0 && (b === A.arm || b === A.fore || b === A.hand || A.tips.some((t) => t.b === b)))) b.quaternion.copy(q0.clone().slerp(b.quaternion, w));
  }
}
/** 跟着人走的镜头：从现在的位置出发，移到旁边跟着，最后接上平时的跟随镜头（滑藤、花弹人都用） */
export class RideCam {
  private s: { p: THREE.Vector3; l: THREE.Vector3 } | null = null; private follow = V();
  constructor(private P: Ch4Play) {}
  get on() { return !!this.s; }
  /** yaw = 结束以后镜头的方向 */
  start(yaw: number) { const P = this.P, c = (window as any).__qhd?.camera as THREE.Camera | undefined; P.look(yaw); this.s = c && P.cam ? { p: c.position.clone(), l: P.cam.target.clone() } : null; this.follow.copy(this.body()); if (this.s) this.set(this.s.p.clone(), this.s.l.clone()); }
  private body() { const a = this.P.g.leader; return a.pos.clone().add(V(0, a.def.height * 0.8, 0)); }
  /** t = 过了几秒，end = 一共几秒，off = 镜头离人多远，ahead = 往前看多少 */
  step(dt: number, t: number, end: number, off: THREE.Vector3, ahead: THREE.Vector3) {
    if (!this.s) return; const g = this.P.g, c = this.P.cam!, p = this.s.p.clone(), l = this.s.l.clone(), k = ss(t / 1.0), z = ss((t - (end - 1.3)) / 1.3); this.follow.lerp(this.body(), Math.min(1, dt * 9)); p.lerp(this.follow.clone().add(off), k); l.lerp(this.follow.clone().add(ahead), k);
    const y = c.yaw, d3 = V(Math.sin(y) * Math.cos(c.pitch), Math.sin(c.pitch), Math.cos(y) * Math.cos(c.pitch)), hit = g.ph.ray(c.target, d3, c.dist + 0.3), d = hit === null ? c.dist : Math.min(c.dist, Math.max(1, hit - 0.3)); p.lerp(c.target.clone().addScaledVector(d3, d), z); l.lerp(c.target, z); this.set(p, l);
  }
  private set(p: THREE.Vector3, l: THREE.Vector3) { const g = this.P.g; if (g.cinematic) { g.cinematic.from.copy(p); g.cinematic.to.copy(p); g.cinematic.look.copy(l); g.cinematic.t = 0; } else g.cinematic = { t: 0, dur: 60, from: p, to: p.clone(), look: l }; }
  stop() { if (this.s) this.P.g.cinematic = null; this.s = null; }
}
interface Ride { id: CharId; L: Line; t: number; from: THREE.Vector3; to: XZ; hang: Hang; lead: boolean; pos: THREE.Vector3; q: THREE.Quaternion; y0: number; grip: THREE.Vector3; w: number; tuck: number; kick: number; lift: number; on: boolean; done?: () => void }
export class Vine {
  private rides: Ride[] = []; private hangs = new Map<CharId, Hang>(); private cam: RideCam;
  constructor(private P: Ch4Play) { this.cam = new RideCam(P); }
  /** 领队还在藤上：不能走、不能按别的 */
  get lead() { return this.rides.some((r) => r.lead); }
  /** 还有人没滑完 */
  get any() { return this.rides.length > 0; }
  away(id: CharId) { return this.rides.some((r) => r.id === id); }
  /** 滑下去：ids 第一个是领队；to 是每个人落地的位置；yaw = 落地以后镜头的方向 */
  go(L: Line, ids: CharId[], to: XZ[], yaw: number, done?: () => void) {
    const P = this.P; if (this.rides.length) return;
    ids.forEach((id, i) => {
      const a = P.g.actors[id]; P.unpost(id); P.pins.delete(id); let hang = this.hangs.get(id); if (!hang) this.hangs.set(id, (hang = new Hang(a))); hang.measure();
      this.rides.push({ id, L, t: -i * GAP, from: a.pos, to: to[i % to.length], hang, lead: !i, pos: a.pos, q: Q(), y0: 0, grip: V(), w: 0, tuck: 0, kick: 0, lift: 0, on: false, done: i ? undefined : done });
      if (i) P.send(id, [L.a[0] + (i % 2 ? -0.5 : 0.5), L.a[2] - 1.1 - Math.floor((i - 1) / 2) * 0.8]); // 后面的人先到藤边上排队
    });
    this.cam.start(yaw);
  }
  /** 每一步的开头（骨骼动作更新以前）：先把上一帧改过的姿势放回去，再往下滑一点 */
  tick(dt: number) {
    for (const h of this.hangs.values()) h.release();
    for (const r of [...this.rides]) {
      const P = this.P, a = P.g.actors[r.id], O = P.sh.world(0, 0, 0); r.t += dt;
      if (r.t < 0) { if (a.goal && Math.hypot(a.goal.x - a.pos.x, a.goal.z - a.pos.z) < 0.4) { a.goal = null; a.holding = false; } continue; } // 排队等着：走到就站好
      const D = V(r.L.b[0] - r.L.a[0], 0, r.L.b[2] - r.L.a[2]).normalize();
      if (!r.on) { r.on = true; a.goal = null; a.holding = false; const q = P.local(a); if (Math.hypot(q.x - r.L.a[0], q.z - r.L.a[2]) > 2.6 || Math.abs(a.pos.y + 2.4 - r.L.a[1]) > 1.6) P.place(r.id, [r.L.a[0], r.L.a[2] - 0.9], Math.atan2(D.x, D.z)); r.from = a.pos.clone(); r.y0 = a.yaw; r.hang.measure(); if (r.lead || !this.lead) P.sfx('slide'); }
      const u = Math.min(1, Math.max(0, (r.t - MOUNT) / SLIDE)), g = U0 + (U1 - U0) * (1.4 * u * u - 0.4 * u * u * u), grip = on(r.L, g).add(O), yaw = Math.atan2(D.x, D.z), m = ss(r.t / MOUNT);
      // 身子挂在藤靠镜头的这一侧，脸朝前、稍微偏向镜头，藤不挡脸；顺着藤一荡一荡：刚出发时脚落在后面，快到时脚伸向前
      const face = yaw + 0.6, swing = u > 0 ? 0.24 * Math.sin(Math.min(1, u * 1.9) * Math.PI) - 0.16 * ss((u - 0.55) * 2.6) + 0.05 * Math.sin(r.t * 6.5) : 0, tilt = (k: number, y: number) => Q().setFromAxisAngle(V().crossVectors(UP, D), swing * k).multiply(Q().setFromAxisAngle(UP, y)), turn = (y0: number, y1: number, k: number) => y0 + Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)) * k, q = tilt(1, face), P1 = r.hang.root(grip, q);
      if (r.t < MOUNT) { const k = r.t / MOUNT; r.pos.lerpVectors(r.from, P1, m); r.pos.y += 4 * k * (1 - k) * 0.42; { const y = turn(r.y0, face, m); r.q.copy(tilt(m, y)); a.teleport(r.pos.clone(), y); } r.w = ss(k * 1.6); r.tuck = ss(k * 1.3) * 0.8; r.kick = 0.25 * Math.sin(k * Math.PI); }
      else if (u < 1) { r.pos.copy(P1); r.q.copy(q); r.w = 1; const low = ss((u - 0.72) / 0.28); r.tuck = 1 - low * 0.75; r.kick = 0.12 * Math.sin(r.t * 5) * (1 - low) + low * 0.12; a.teleport(r.pos.clone(), face); }
      else { const k = Math.min(1, (r.t - MOUNT - SLIDE) / DROP), end = P.W(r.to[0], r.to[1]), from = P1, y1 = Math.atan2(end.x - from.x, end.z - from.z); r.pos.lerpVectors(from, end, k); r.pos.y = from.y + (end.y - from.y) * k * k + 0.22 * Math.sin(k * Math.PI); { const y = turn(face, y1, ss(k)); r.q.copy(tilt(1 - ss(k), y)); a.teleport(r.pos.clone(), y); } r.w = 1 - ss(k * 1.5); r.tuck = 0.25 + 0.35 * Math.sin(k * Math.PI); r.kick = 0; if (k >= 1) { this.land(r); continue; } }
      r.lift = r.L.over ? ss((0.17 - Math.abs(g - r.L.over)) / 0.1) : 0; r.grip.copy(grip); P.pins.set(r.id, { p: r.pos.clone(), yaw: a.yaw });
    }
    const L = this.rides.find((r) => r.lead); if (L) { const D = V(L.L.b[0] - L.L.a[0], 0, L.L.b[2] - L.L.a[2]).normalize(), end = MOUNT + SLIDE + DROP, u = Math.min(1, L.t / end); this.cam.step(dt, L.t, end, V(D.z, 0, -D.x).multiplyScalar(3.5).addScaledVector(D, 0.1 + 1.6 * u).add(V(0, 0.45 + 0.5 * u, 0)), D.multiplyScalar(0.5)); }
  }
  private land(r: Ride) {
    const P = this.P; this.rides = this.rides.filter((x) => x !== r); P.pins.delete(r.id); P.sfx('step_w'); if (r.id === 'oudi') P.ball.foot(); if (!r.lead) return;
    this.cam.stop(); r.done?.();
  }
  /** 画每一帧之前：把抓藤的姿势摆上（要等骨骼动作更新完，由 ch4_art.ts 调） */
  draw() { for (const r of this.rides) if (r.on) this.put(r); }
  /** 抱着花盆的人：花盆摆好以后，右手再放回藤上（左手搂着花盆） */
  regrip(id: CharId) { const r = this.rides.find((x) => x.id === id && x.on); if (r) this.put(r, true); }
  private put(r: Ride, right = false) { r.hang.pose(r.pos, r.q, r.grip, V(r.L.b[0] - r.L.a[0], r.L.b[1] - r.L.a[1], r.L.b[2] - r.L.a[2]).normalize(), r.w, r.tuck, r.kick, r.lift, right); }
  dispose() { for (const h of this.hangs.values()) h.release(); this.cam.stop(); this.rides = []; this.hangs.clear(); }
}
