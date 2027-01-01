// 真的把东西捡起来（八个孩子通用，按身高和骨头长度自己算）：
//   走到东西旁边（侧身对着镜头，后背不挡手）→ 蹲下、手伸到东西上 → 手指合拢 → 站起来举到胸前看一眼 → 放进书包。
// 怎么用：在把原来的东西藏起来「之前」调一次 actor.pickUp(东西)。这里会照样子复制一份，从原地一直跟着手走，原来那份照旧由关卡自己藏。
//   半空里的东西（碎片）不用蹲，伸手接住；大件（浮木、船桨）自动用两只手。
// 只在动作算完以后改骨头，下一帧先还原，走路、跑步那些动作照旧。
import * as THREE from 'three';
import { Hold } from './level/ch5_hold';
import type { Actor } from './actor';
import { handsOf, type Side } from './hands';

export interface PickOpts { /** 强制用两只手 / 一只手 */ hands?: 1 | 2; /** 东西中心在哪（不给就量它的外框） */ at?: THREE.Vector3; /** 拿在手里最大多大（米） */ max?: number; /** 不走过去，就在原地伸手 */ stay?: boolean; /** 捡起来以后一直抱着、不收进书包（小鸟、木头、水车）：不复制东西，关卡每帧把它放到 actor.pick.bring；to = 站起来以后抱在哪 */ keep?: () => THREE.Vector3; /** 拿到以后不收，往旁边一扔（落叶） */ toss?: boolean; /** 快一点（1 = 平常） */ speed?: number }
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), UP = V(0, 1, 0);
const clamp = THREE.MathUtils.clamp, ease = (x: number) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
/** 伸手、合拢、站起、看一眼、放进书包、收手（秒） */
const T = { reach: .46, grab: .16, lift: .44, show: .62, stow: .40, end: .24 };
const T1 = T.reach, T2 = T1 + T.grab, T3 = T2 + T.lift, T4 = T3 + T.show, T5 = T4 + T.stow, T6 = T5 + T.end;
/** 地上的光圈、光点不跟着手走 */
const SKIP = /^(Ring|Torus|Circle|Plane)/;

type Leg = { up: THREE.Object3D; leg: THREE.Object3D; foot: THREE.Object3D };
export class PickUp extends Hold {
  /** 捏在哪（相对东西中心）、长的那个方向、是不是细长的（铁钩、藤条：竖着握在拳头里；松果、碎片：托在手心） */
  private off = V(); private long = V(0, 1, 0); private held = V(); private heldN = 0; private pts: THREE.Vector3[] = []; private bend = V(1, 0, 0); /** 双手拿的长棍子：半径；不是棍子就是 0 */ private pole = 0; /** 横着的长木头朝哪（人正对着它站，两只手才够得到两头）；不是就是 0 */ private log = V(); /** 东西搁在树桩、台子上：台子有多粗，人站在外面，别踩进去 */ private base = 0; private reachOut = 0; private rod = false; private sign = 0; private item = new THREE.Group(); private home = V(); private home_q = Q(); private rad = .1; private wide = .1; private half = .1; private k1 = 1; private clock = -1; private walkT = 0; private stand = V(); private gap = .3; private near = 9; private stall = 0; private tries = 0; private face = 0; side: 1 | -1 = 1; private two = false; private low = 1; private saved: [THREE.Object3D, THREE.Quaternion, THREE.Vector3][] = []; private hips: THREE.Object3D | null = null; private spine: THREE.Object3D[] = []; private head: THREE.Object3D | null = null; private legs: Leg[] = []; private from = V(); active = false; private iq = Q(); private to: (() => THREE.Vector3) | null = null; private toss = false; private speed = 1; private fly: THREE.Vector3 | null = null; /** keep 的时候，东西这一刻该在哪；不在捡就是空 */ bring: THREE.Vector3 | null = null;
  constructor(private a: Actor) { super(new THREE.Group()); }

  start(src: THREE.Object3D | null, scene: THREE.Object3D, o: PickOpts = {}): boolean {
    this.rod = false; this.pole = 0; this.sign = 0; this.off.set(0, 0, 0); this.log.set(0, 0, 0); this.base = 0;
    const a = this.a, m = a.model as THREE.Object3D | null; if (!m) return false; this.cancel(); if (m !== this.model) this.rig(m); if (this.arms.length < 2 || !this.hips || this.legs.length < 2) return false;
    this.to = o.keep ?? null; this.toss = !!o.toss; this.speed = o.speed ?? 1; this.bring = null; this.fly = null; const c = src ? src.clone(true) : new THREE.Group(); src?.updateWorldMatrix(true, true); c.visible = true; const drop: THREE.Object3D[] = []; if (src) this.bake(src, c);
    c.traverse((n) => { const q = n as THREE.Mesh; if ((n as THREE.Sprite).isSprite || (n as THREE.Points).isPoints || (n as THREE.Light).isLight || (q.isMesh && SKIP.test(q.geometry?.type ?? '')) || /glow|halo|ring|COL_|MK_/i.test(n.name)) drop.push(n); }); drop.forEach((n) => n !== c && n.removeFromParent());
    src?.matrixWorld.decompose(c.position, c.quaternion, c.scale); c.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(c, true); if (box.isEmpty()) { if (!o.at) return false; box.setFromCenterAndSize(o.at, V(.5, .2, .2)); }
    const mid = box.getCenter(V()), size = box.getSize(V()); if (o.at) mid.copy(o.at); this.wide = Math.max(size.x, size.y, size.z); this.two = o.hands ? o.hands === 2 : this.wide > .55;
    const h = a.def.height, cap = o.max ?? (this.two ? (mid.y - a.pos.y > h * .34 ? h * .38 : h * .62) : h * .25); this.k1 = Math.min(this.two ? 1 : 1.35, cap / this.wide); // 太小的拿到眼前放大一点点，远远也看得清
    this.rad = clamp(Math.min(size.x, size.y, size.z) / 2, .02, .16); this.half = this.wide / 2; if (this.to) { this.k1 = 1; this.two = true; this.half = Math.min(this.half, .3); }
    // 东西挂在一个空架子上，架子原点就是东西的中心
    this.item = new THREE.Group(); this.item.name = 'pickup_item'; this.item.position.copy(mid); this.item.updateMatrixWorld(true); this.item.add(c); { const r0 = this.rad; this.shape(c, mid); if (this.two) { this.pole = this.rod && this.rad < .045 ? this.rad : 0; this.rad = r0; if (this.rod && !this.pole && Math.abs(this.long.y) < .5) this.log.set(this.long.x, 0, this.long.z).normalize(); this.rod = false; if (!this.pole) this.off.set(0, 0, 0); } } c.position.sub(mid); this.home.copy(mid); this.home_q.identity(); this.iq.identity(); scene.add(this.item); this.item.visible = !this.to; c.traverse((n) => { (n as THREE.Mesh).frustumCulled = false; });
    const p = a.pos; // 太高、太远够不着的：自己飘到面前来，伸手接住
    if (!this.to && (mid.y - p.y > h * 1.02 || mid.y - p.y < -.6 || Math.hypot(mid.x - p.x, mid.z - p.z) > (o.stay ? h * .35 : 1.9))) { this.fly = mid.clone(); const d = V(mid.x - p.x, 0, mid.z - p.z); if (d.length() < .1) d.set(Math.sin(a.yaw), 0, Math.cos(a.yaw)); d.normalize(); mid.set(p.x + d.x * h * .3, p.y + h * .62, p.z + d.z * h * .3); this.home.copy(mid); }
    if (src?.parent && !this.two && !this.fly && !o.stay) { const B = new THREE.Box3(); for (const n of src.parent.children) { if (n === src || !n.visible || /glow|ring|halo|COL_|MK_/i.test(n.name) || SKIP.test((n as THREE.Mesh).geometry?.type ?? '')) continue; B.setFromObject(n); const R = Math.min(B.max.x - B.min.x, B.max.z - B.min.z) / 2; if (B.max.y > p.y + .25 && B.max.y < mid.y + .08 && R < .5 && B.min.x < mid.x && B.max.x > mid.x && B.min.z < mid.z && B.max.z > mid.z) this.base = Math.max(this.base, R); } }
    this.low = clamp(1 - (mid.y - p.y - h * .10) / (h * .46), .12, 1); this.plan(p, mid, o.stay || !!this.fly); if (this.fly) { this.turnSide(); mid.set(p.x + Math.sin(this.face) * h * .3, mid.y, p.z + Math.cos(this.face) * h * .3); this.home.copy(mid); } if (this.to) this.bring = mid.clone(); this.clock = -1; this.walkT = this.stall = this.tries = 0; this.near = 9; this.active = true; return true;
  }
  /** 看看东西是细长的还是一团的；细长的挑最细的那一段来握 */
  /** 大件：往 side 方向伸出去（最多 cap 米）那一边的边缘在哪、有多厚。手就托在那里，不再夹着空气 */
  private edge(side: THREE.Vector3, cap: number, sc: number) {
    const P = this.pts.map((p) => p.clone().applyQuaternion(this.iq).multiplyScalar(sc)), d = P.map((p) => p.dot(side)), m = Math.max(...d, .02), at = Math.min(cap, m - .02); let q = P.filter((_, i) => d[i] > at - .035 && d[i] < at + .045); if (q.length < 6) q = P; const c = V(), lo = V(9, 9, 9), hi = V(-9, -9, -9);
    for (const p of q) { lo.min(p); hi.max(p); } c.copy(lo).add(hi).multiplyScalar(.5); c.addScaledVector(side, at - c.dot(side)); return { c, r: clamp((hi.y - lo.y) / 2, .016, .12) };
  }
  private shape(c: THREE.Object3D, mid: THREE.Vector3) {
    const P: THREE.Vector3[] = []; c.updateWorldMatrix(true, true); c.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; const a = m.geometry.attributes.position, st = Math.max(1, Math.floor(a.count / 1500)); for (let i = 0; i < a.count; i += st) P.push(V().fromBufferAttribute(a as THREE.BufferAttribute, i).applyMatrix4(m.matrixWorld)); }); this.pts = [V()]; if (P.length < 8) return; const B = new THREE.Box3().setFromPoints(P), cc = B.getCenter(V()); void mid; for (const p of P) p.sub(cc); { const n = Math.ceil(P.length / 260); this.pts = P.filter((_, i) => i % n === 0); }
    const M = P.reduce((s, p) => s.add(p), V()).multiplyScalar(1 / P.length), k = [0, 0, 0, 0, 0, 0]; for (const p of P) { const x = p.x - M.x, y = p.y - M.y, z = p.z - M.z; k[0] += x * x; k[1] += y * y; k[2] += z * z; k[3] += x * y; k[4] += y * z; k[5] += z * x; }
    const mul = (v: THREE.Vector3) => V(k[0] * v.x + k[3] * v.y + k[5] * v.z, k[3] * v.x + k[1] * v.y + k[4] * v.z, k[5] * v.x + k[4] * v.y + k[2] * v.z), e = V(.5, .7, .6); for (let i = 0; i < 30; i++) e.copy(mul(e)).normalize(); const s1 = mul(e).length(), rest = k[0] + k[1] + k[2] - s1; if (s1 < rest * 2.2) return;
    { const w = V(.3, .2, .9); w.addScaledVector(e, -w.dot(e)).normalize(); for (let n = 0; n < 30; n++) { w.copy(mul(w)); w.addScaledVector(e, -w.dot(e)).normalize(); } const q = P.map((p) => p.clone().sub(M).dot(w)), hi = Math.max(...q), lo = Math.min(...q); this.bend.copy(w).multiplyScalar(hi > -lo ? 1 : -1); } // 弯钩往哪边弯
    const t = P.map((p) => p.dot(e)), lo = Math.min(...t), hi = Math.max(...t); let best = 9; for (let b = 0; b < 7; b++) { const m0 = lo + (hi - lo) * (.18 + b * .09), q = P.filter((_, i) => Math.abs(t[i] - m0) < (hi - lo) * .07); if (q.length < 4) continue; const ce = q.reduce((s, p) => s.add(p), V()).multiplyScalar(1 / q.length); let r = 0; for (const p of q) { const d = p.clone().sub(ce); d.addScaledVector(e, -d.dot(e)); r = Math.max(r, d.length()); } const sc = r + Math.abs(b - 3) * .002; if (sc < best) { best = sc; this.off.copy(ce); this.rad = clamp(r, .008, .05); } } if (best < 9) { this.rod = true; this.long.copy(e); }
  }
  /** 跟着骨头动的东西（鹿角上的断木）：把这一刻的样子定下来，变成普通模型，才能拿在手里 */
  private bake(src: THREE.Object3D, c: THREE.Object3D) {
    const A: THREE.Object3D[] = [], B: THREE.Object3D[] = []; src.traverse((o) => A.push(o)); c.traverse((o) => B.push(o)); A.forEach((o, i) => { const s = o as THREE.SkinnedMesh; if (!s.isSkinnedMesh || !B[i]) return; s.skeleton.update(); const g = s.geometry.clone(), p = g.attributes.position, v = V(), q = new Float32Array(p.count * 3); for (let k = 0; k < p.count; k++) { s.getVertexPosition(k, v); v.toArray(q, k * 3); } g.setAttribute('position', new THREE.BufferAttribute(q, 3)); g.deleteAttribute('skinIndex'); g.deleteAttribute('skinWeight'); g.morphAttributes = {}; g.computeVertexNormals(); const m = new THREE.Mesh(g, s.material); m.position.copy(B[i].position); m.quaternion.copy(B[i].quaternion); m.scale.copy(B[i].scale); m.castShadow = true; this.baked.push(g); const P = B[i].parent; if (P) { P.add(m); B[i].removeFromParent(); } });
  }
  private baked: THREE.BufferGeometry[] = [];
  private rig(m: THREE.Object3D) {
    this.bind(m); const f = (n: string) => m.getObjectByName(n) ?? null, S = ['Spine', 'Spine1', 'Spine2'].map(f).filter(Boolean) as THREE.Object3D[]; this.hips = f('Hips'); this.spine = S; this.head = f('Neck') ?? f('Head');
    this.legs = (['Left', 'Right'] as const).map((s) => ({ up: f(s + 'UpLeg'), leg: f(s + 'Leg'), foot: f(s + 'Foot') })).filter((l) => l.up && l.leg && l.foot) as Leg[];
  }
  /** 站哪儿、朝哪儿：人和镜头看的方向至少错开一点，手和东西才不会被后背挡住 */
  /** 东西会自己到手边时：侧过身来，别用后背挡着 */
  private turnSide() { const c = (window as any).__qhd?.camera as THREE.Camera | undefined; if (!c) return; const cy = Math.atan2(this.home.x - c.position.x, this.home.z - c.position.z), u = Math.atan2(Math.sin(this.face - cy), Math.cos(this.face - cy)); if (u * this.side < 1.15) this.face = cy + this.side * 1.15; }
  private plan(p: THREE.Vector3, mid: THREE.Vector3, stay?: boolean) {
    const a = this.a, h = a.def.height, cam = (window as any).__qhd?.camera as THREE.Camera | undefined, d = V(mid.x - p.x, 0, mid.z - p.z), far = d.length(); if (far < .05) d.set(Math.sin(a.yaw), 0, Math.cos(a.yaw)); d.normalize(); const y0 = Math.atan2(d.x, d.z);
    let yaw = y0; const look = V(); if (cam) { look.set(mid.x - cam.position.x, 0, mid.z - cam.position.z).normalize(); const cy = Math.atan2(look.x, look.z); let u = y0 - cy; u = Math.atan2(Math.sin(u), Math.cos(u)); const s = a.rightBusy > 0 || (a as any).obs?.o > .3 ? 1 : u >= 0 ? 1 : -1; this.side = s; if (!stay && u * s < 1.15) yaw = cy + s * 1.15; } if (this.log.lengthSq() > .5 && !stay) { yaw = Math.atan2(-this.log.z, this.log.x); if (Math.cos(yaw - y0) < 0) yaw += Math.PI; }
    let gap = this.two ? h * .20 + Math.min(.12, this.rad) : h * (.17 + .07 * this.low) + Math.min(.10, this.rad), gap0 = gap; if (this.base) gap = Math.max(gap, this.base + h * .10); this.reachOut = gap - gap0; this.gap = gap; const at = (y: number) => V(mid.x - Math.sin(y) * gap, p.y, mid.z - Math.cos(y) * gap);
    // 那边是水、悬崖或者墙，就少转一点
    const ok = (q: THREE.Vector3) => { const g = a.groundAt?.(q); return g === undefined || (g !== null && Math.abs(g - p.y) < .22); }; let y = yaw; for (const w of [1, .6, .3, 0]) { y = y0 + Math.atan2(Math.sin(yaw - y0), Math.cos(yaw - y0)) * w; if (ok(at(y))) break; }
    this.face = y; this.stand.copy(stay ? p : at(y)); if (stay) this.face = y0;
  }
  /** 走过去的时候替玩家走；抓到手以前站住；返回 null = 玩家自己走 */
  wish(): THREE.Vector3 | null {
    if (!this.active || this.clock >= (this.low < .35 ? T2 : T3)) return null; if (this.clock >= 0) return V(); const p = this.a.pos, d = V(this.stand.x - p.x, 0, this.stand.z - p.z), l = d.length(); return l < .05 ? V() : d.multiplyScalar(Math.min(this.a.def.walk, l / .10) / l);
  }
  /** 站起来多少了：0 = 还在地上，1 = 抱好了 */
  get k() { return this.active ? ease((this.clock - T2) / T.lift) : 1; }
  /** 东西现在在哪（世界坐标） */
  get at() { return this.to ? this.bring ?? this.home : this.item.position; }
  cancel() { this.undo(); this.bring = null; if (!this.active) return; this.active = false; this.item.removeFromParent(); this.baked.forEach((g) => g.dispose()); this.baked.length = 0; }
  /** 动作算之前：把上一帧改过的骨头还原 */
  undo() { for (const [b, q, p] of this.saved) { b.quaternion.copy(q); b.position.copy(p); } this.saved.length = 0; }

  /** 动作算完以后调 */
  tick(dt: number) {
    if (!this.active) return; const a = this.a, m = a.model as THREE.Object3D | null; if (!m || m !== this.model || !this.item.parent) { this.cancel(); return; }
    const p = a.pos, turn = (k: number) => { let u = this.face - a.yaw; u = Math.atan2(Math.sin(u), Math.cos(u)); a.yaw += u * Math.min(1, k * dt); a.root.rotation.y = a.yaw; return Math.abs(u); };
    if (this.clock < 0) { this.walkT += dt; const l = Math.hypot(this.stand.x - p.x, this.stand.z - p.z), u = l < .30 ? turn(13) : 9; if (l < this.near - .012) { this.near = l; this.stall = 0; } else this.stall += dt;
      if (l >= .06 && this.stall > .2 && !this.tries) { this.tries = 1; this.stall = 0; this.near = 9; const d = V(p.x - this.home.x, 0, p.z - this.home.z).normalize(); this.stand.copy(this.home).addScaledVector(d, this.gap); this.stand.y = p.y; this.face = Math.atan2(-d.x, -d.z); return; } // 被石头、树挡住了：改成从自己这边直接走过去
      if (!((l < .06 && u < .25) || this.walkT > 1.1 || (this.tries && this.stall > .2))) return; this.clock = 0;
      const far = Math.hypot(this.home.x - p.x, this.home.z - p.z); this.face = Math.atan2(this.home.x - p.x, this.home.z - p.z); if (!this.fly && far > this.gap + .16) { this.fly = this.home.clone(); this.turnSide(); this.home.set(p.x + Math.sin(this.face) * this.gap, Math.min(this.home.y, p.y + this.a.def.height * .7), p.z + Math.cos(this.face) * this.gap); } } // 还是够不着：东西滑到手边来
    if (this.clock < T3) { if (this.clock > 0) turn(13); if (Math.hypot(this.home.x - p.x, this.home.z - p.z) > 2.6) { this.cancel(); return; } }
    this.clock += dt * (this.fly && this.clock < T1 ? .55 : this.speed); if (this.clock >= (this.to ? T3 + .12 : T6)) { this.cancel(); return; } this.pose(this.clock, dt);
  }

  private keep(b: THREE.Object3D) { this.saved.push([b, b.quaternion.clone(), b.position.clone()]); }
  /** 在世界坐标里把骨头 b 转 dq */
  private spin(b: THREE.Object3D, dq: THREE.Quaternion) { const w = b.getWorldQuaternion(Q()), pq = b.parent!.getWorldQuaternion(Q()); b.quaternion.copy(pq.invert().multiply(dq).multiply(w)); b.updateWorldMatrix(false, true); }
  private aim(b: THREE.Object3D, child: THREE.Object3D, want: THREE.Vector3) { const o = V().setFromMatrixPosition(b.matrixWorld), c = V().setFromMatrixPosition(child.matrixWorld).sub(o).normalize(), w = want.clone().sub(o).normalize(); this.spin(b, Q().setFromUnitVectors(c, w)); }
  /** 两段骨头够到 to；pole = 关节往哪边弯 */
  private reach2(u: THREE.Object3D, l: THREE.Object3D, e: THREE.Object3D, to: THREE.Vector3, pole: THREE.Vector3) {
    const s = V().setFromMatrixPosition(u.matrixWorld), j = V().setFromMatrixPosition(l.matrixWorld), k = V().setFromMatrixPosition(e.matrixWorld), l1 = s.distanceTo(j), l2 = j.distanceTo(k), dir = to.clone().sub(s), d = clamp(dir.length(), Math.abs(l1 - l2) + .01, (l1 + l2) * .992); dir.normalize(); const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), n = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize();
    this.aim(u, l, s.clone().addScaledVector(dir, x).addScaledVector(n, Math.sqrt(Math.max(0, l1 * l1 - x * x)))); this.aim(l, e, s.addScaledVector(dir, d));
  }

  private pose(t: number, dt: number) {
    const a = this.a, m = a.model as THREE.Object3D, h = a.def.height, y = a.yaw, F = V(Math.sin(y), 0, Math.cos(y)), L = V(Math.cos(y), 0, -Math.sin(y)), side = this.side, out = L.clone().multiplyScalar(side); m.updateWorldMatrix(true, true);
    const down = t < T1 ? ease(t / T1) : t < T2 ? 1 : t < T3 ? 1 - ease((t - T2) / T.lift) : 0, c = down * this.low, w = t < T5 ? ease(t / (T1 * .7)) : 1 - ease((t - T5) / T.end), grip = ease((t - T1 + .05) / T.grab) * (1 - ease((t - T5 + .06) / .16)), up = ease((t - T2) / T.lift), bag = ease((t - T4) / T.stow);
    // ---- 身体：单膝蹲，靠近镜头那条腿在前 ----
    if (c > .002) {
      const feet = this.legs.map((g) => ({ g, p: V().setFromMatrixPosition(g.foot.matrixWorld), q: g.foot.getWorldQuaternion(Q()) })), H = this.hips!; for (const g of this.legs) { this.keep(g.up); this.keep(g.leg); this.keep(g.foot); } this.keep(H);
      const hw = V().setFromMatrixPosition(H.matrixWorld); hw.y -= h * .235 * c; hw.addScaledVector(F, -h * .035 * c); H.position.copy(H.parent!.worldToLocal(hw)); H.updateWorldMatrix(false, true);
      feet.forEach((f, i) => { const s = i === 0 ? 1 : -1, near = s === side, to = f.p.clone().addScaledVector(F, h * (near ? .055 : -.125) * c).addScaledVector(L, s * h * .012 * c); if (!near) to.y += h * .038 * c; this.reach2(f.g.up, f.g.leg, f.g.foot, to, F.clone().addScaledVector(L, s * .28).addScaledVector(UP, near ? .1 : -.25)); const q = f.q.clone(); if (!near) q.premultiply(Q().setFromAxisAngle(L, .78 * c)); f.g.foot.quaternion.copy(f.g.foot.parent!.getWorldQuaternion(Q()).invert().multiply(q)); f.g.foot.updateWorldMatrix(false, true); });
    }
    const lean = c * .62 + down * Math.min(.5, this.reachOut / h * 3); for (const b of this.spine) { this.keep(b); if (lean > .002) this.spin(b, Q().setFromAxisAngle(L, lean / this.spine.length)); }
    if (t < T3 && c > .01 && !this.two) this.spin(this.spine[this.spine.length - 1], Q().setFromAxisAngle(UP, -side * .30 * c)); // 肩膀跟着手送出去一点
    // ---- 东西在哪 ----
    const chest = V().setFromMatrixPosition(this.chest!.matrixWorld), show = this.two ? chest.clone().addScaledVector(F, h * (this.log.lengthSq() > .5 ? .15 : .20) + this.rad * (this.log.lengthSq() > .5 ? this.k1 : 1)).addScaledVector(UP, -h * (this.log.lengthSq() > .5 ? .10 : .035)) : chest.clone().addScaledVector(F, h * .205).addScaledVector(out, h * (this.rod ? .17 : .085)).addScaledVector(UP, h * ((this.rod ? -.105 : .055) + .012 * Math.sin(t * 5)));
    const pack = chest.clone().addScaledVector(F, -h * .115).addScaledVector(out, h * .125).addScaledVector(UP, -h * .13), over = chest.clone().addScaledVector(F, h * .06).addScaledVector(out, h * .20).addScaledVector(UP, -h * .09); // 从身边绕到后面，塞进书包侧袋
    this.held.set(0, 0, 0); this.heldN = 0;
    const at = V(); if (this.to) show.copy(this.to()); if (t < T2) { at.copy(this.home); if (this.fly) { const k = ease(t / T1); at.lerpVectors(this.fly, this.home, k); at.y += Math.sin(Math.PI * k) * .15; } this.from.copy(this.home); } else if (t < T4) { at.lerpVectors(this.from, show, up); at.addScaledVector(F, Math.sin(Math.PI * up) * h * .03); } else { const A = show.clone().lerp(over, bag), B = over.clone().lerp(pack, bag); at.copy(A.lerp(B, bag)); }
    const sc = (1 + (this.k1 - 1) * up) * (t > T4 ? Math.max(.02, 1 - ease((bag - .55) / .45)) : 1); this.item.scale.setScalar(sc); this.item.visible = !this.to && t < T5 - .02;
    if (this.toss && t >= T4) { at.copy(show).addScaledVector(out, h * .55 * bag).addScaledVector(F, h * .1 * bag); at.y += h * (.10 * Math.sin(Math.PI * bag) - .30 * bag * bag); } if (this.to) (this.bring ??= V()).copy(at);
    // ---- 手臂 ----
    const g0 = new THREE.Vector3(), r = Math.min(this.rad, .16) * sc + h * .004;
    for (const A of this.arms) {
      const near = A.side === side; if (!near && !this.two) { if (c > .02) this.rest(A, c, F, L, h); continue; }
      for (const b of [A.arm, A.fore, A.hand]) this.keep(b); const o2 = L.clone().multiplyScalar(A.side), q0 = [A.arm.quaternion.clone(), A.fore.quaternion.clone(), A.hand.quaternion.clone()];
      const H = handsOf(m)!, sd: Side = A.side > 0 ? 'Left' : 'Right', air = 1 - ease((this.low - .25) / .3), v = clamp(Math.max(up, air), 0, 1), bendy = UP.clone().multiplyScalar(-1 + .8 * bag).addScaledVector(o2, .75).addScaledVector(F, -.55 + .3 * down - .5 * bag);
      if (this.pole) { // 长棍子：两手一前一后，从下面握住
        const E = this.long.clone().applyQuaternion(this.iq).normalize(), rr = this.pole * sc; if (Math.abs(E.dot(F)) > Math.abs(E.dot(o2)) ? E.dot(F) < 0 : E.dot(o2) * A.side < 0) E.negate(); // 都朝前（或者都朝左）
        const f = V().crossVectors(E, UP).normalize(), ahead = F.clone().addScaledVector(o2, -1); if (f.dot(ahead) < 0) f.negate(); f.addScaledVector(UP, -.15).normalize(); const pm = UP.clone(); pm.addScaledVector(f, -pm.dot(f)).normalize();
        g0.copy(at).add(this.off.clone().applyQuaternion(this.iq).multiplyScalar(sc)).addScaledVector(E, A.side * h * .085).sub(H.offset(sd, rr, f, pm)); this.reach2(A.arm, A.fore, A.hand, g0, bendy); H.turn(sd, f, pm); H.open(sd, w * (1 - grip) * .8); H.grip(sd, rr, w * grip);
      } else if (this.two) { // 大件：两只手掌从两边夹住、托着
        const s = this.edge(o2, h * .16, sc), q = s.r >= .065, sr = q ? s.r * .8 : s.r, f = (q ? F.clone().multiplyScalar(.74).addScaledVector(UP, .62).addScaledVector(o2, -.18) : o2.clone().multiplyScalar(-.72).addScaledVector(F, .62).addScaledVector(UP, -.22 * (1 - up))).normalize(), pm = q ? UP.clone().multiplyScalar(.75).addScaledVector(F, -.66) : UP.clone().multiplyScalar(.9).addScaledVector(o2, -.25); if (q && this.log.lengthSq() > .5) { /* 还在地上：手从这一侧伸下去抠住木头底下；抬起来再变成托着 */ f.lerp(UP.clone().multiplyScalar(-.80).addScaledVector(F, .50).addScaledVector(o2, -.15).normalize(), 1 - v).normalize(); pm.lerp(F.clone().multiplyScalar(.85).addScaledVector(UP, .25), 1 - v); } pm.addScaledVector(f, -pm.dot(f)).normalize();
        g0.copy(at).add(s.c).sub(H.offset(sd, sr, f, pm)); this.reach2(A.arm, A.fore, A.hand, g0, bendy); H.turn(sd, f, pm); H.open(sd, w * (1 - grip) * .7); H.grip(sd, sr, w * grip); { const p = V(); if (H.bar(sd, sr, p)) { this.held.add(p.sub(s.c)); this.heldN++; } }
      } else {
        // 手指往哪、手心朝哪：地上的从上面抓；举起来以后，细长的竖着握在拳头里，一团的托在手心
        const f0 = V(), p0 = V(), f1 = V(), p1 = V(), E = this.long;
        if (this.rod && Math.abs(E.y) < .7) { f0.crossVectors(UP, E).normalize(); if (f0.dot(F.clone().addScaledVector(o2, -.4)) < 0) f0.negate(); f0.addScaledVector(UP, -.45); p0.copy(UP).negate().addScaledVector(F, -.2); } else if (this.rod) { f0.copy(F).addScaledVector(o2, -.55); p0.copy(o2).negate().addScaledVector(F, -.5); } else { f0.copy(F).multiplyScalar(.62).addScaledVector(UP, -.72).addScaledVector(o2, -.22); p0.copy(UP).multiplyScalar(-.80).addScaledVector(F, -.55).addScaledVector(o2, -.35); }
        if (this.rod) { f1.copy(o2).multiplyScalar(-.62).addScaledVector(F, .78).addScaledVector(UP, .05); p1.copy(o2).multiplyScalar(-.78).addScaledVector(F, -.62); } else { f1.copy(F).multiplyScalar(.72).addScaledVector(o2, -.52).addScaledVector(UP, .22); p1.copy(UP).addScaledVector(F, -.35).addScaledVector(o2, -.25); }
        const f = f0.normalize().lerp(f1.normalize(), v).normalize(), pm = p0.normalize().lerp(p1.normalize(), v); if (bag > 0) { f.lerp(F.clone().multiplyScalar(-.45).addScaledVector(UP, -.85).addScaledVector(o2, -.1), bag).normalize(); pm.lerp(o2.clone().multiplyScalar(-1), bag); } pm.addScaledVector(f, -pm.dot(f)).normalize();
        const rr = (this.rod ? this.rad : Math.min(this.rad, h * .05)) * sc; g0.copy(at).add(this.off.clone().applyQuaternion(this.iq).multiplyScalar(sc)).sub(H.offset(sd, rr, f, pm)); // 手腕去哪：让东西正好落在手心里
        this.reach2(A.arm, A.fore, A.hand, g0, bendy); H.turn(sd, f, pm); H.open(sd, w * (1 - grip) * .8); H.grip(sd, rr, w * grip);
      }
      if (w < 1) [A.arm, A.fore, A.hand].forEach((b, i) => { const q = b.quaternion.clone(); b.quaternion.copy(q0[i]).slerp(q, w); }); A.arm.updateWorldMatrix(false, true);
      // 抓住以后，东西老老实实待在手心里，跟着手转
      if (near && !this.two && t >= T1 + T.grab * .5) { const P = V(), X = V(), rr = (this.rod ? this.rad : Math.min(this.rad, h * .05)) * sc, k = ease((t - T1 - T.grab * .5) / .14); H.bar(sd, rr, P, X); if (this.rod) { if (!this.sign) this.sign = X.dot(this.long) >= 0 ? 1 : -1; const q0 = Q().setFromUnitVectors(this.long.clone().multiplyScalar(this.sign), X), b = this.bend.clone().applyQuaternion(q0), c = F.clone().addScaledVector(o2, .25); c.addScaledVector(X, -c.dot(X)).normalize(); /* 弯的那一头朝前：人侧对镜头，钩子的弯正好看得清 */ q0.premultiply(Q().setFromAxisAngle(X, Math.atan2(V().crossVectors(b, c).dot(X), b.dot(c)))); this.iq.copy(Q().slerp(q0, k)); } P.sub(this.off.clone().applyQuaternion(this.iq).multiplyScalar(sc)); at.lerp(P, k); }
    }
    if (t >= T2 && !this.rod && !this.two) this.iq.slerp(Q().setFromAxisAngle(UP, Math.sin(t * 2.2) * .5), Math.min(1, dt * 4)); if (this.heldN) { at.lerp(this.held.multiplyScalar(1 / this.heldN), ease((t - T1 - T.grab * .4) / .2) * (1 - bag)); } /* 手臂不够长时东西跟着手走，手和东西之间不留空 */ this.item.position.copy(at); this.item.quaternion.copy(this.iq);
    // ---- 眼睛看着东西 ----
    if (this.head) { this.keep(this.head); const n = V().setFromMatrixPosition(this.head.matrixWorld).addScaledVector(UP, h * .10), d = at.clone().sub(n), k = w * (t > T4 ? 1 - bag : 1), yaw = clamp(Math.atan2(d.dot(L), Math.max(.02, d.dot(F))), -.7, .7), pit = clamp(Math.atan2(-d.y, Math.hypot(d.dot(L), d.dot(F))) - lean, -.3, .62); this.spin(this.head, Q().setFromAxisAngle(UP, yaw * k * .75).multiply(Q().setFromAxisAngle(L, pit * k * .75))); }
  }
  /** 另一只手搭在膝盖上 */
  private rest(A: Hold['arms'][number], c: number, F: THREE.Vector3, L: THREE.Vector3, h: number) {
    const o = L.clone().multiplyScalar(A.side), g = this.legs[A.side > 0 ? 0 : 1], knee = V().setFromMatrixPosition(g.leg.matrixWorld).addScaledVector(UP, h * .055).addScaledVector(F, -h * .035).addScaledVector(o, h * .02); for (const b of [A.arm, A.fore]) this.keep(b); const q0 = [A.arm.quaternion.clone(), A.fore.quaternion.clone()];
    this.reach2(A.arm, A.fore, A.hand, knee, UP.clone().multiplyScalar(-.6).addScaledVector(o, 1).addScaledVector(F, -.5)); [A.arm, A.fore].forEach((b, i) => { const q = b.quaternion.clone(); b.quaternion.copy(q0[i]).slerp(q, c); }); A.arm.updateWorldMatrix(false, true);
  }
}
