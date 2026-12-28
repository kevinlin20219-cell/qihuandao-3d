// 真的把东西捡起来（八个孩子通用，按身高和骨头长度自己算）：
//   走到东西旁边（侧身对着镜头，后背不挡手）→ 蹲下、手伸到东西上 → 手指合拢 → 站起来举到胸前看一眼 → 放进书包。
// 怎么用：在把原来的东西藏起来「之前」调一次 actor.pickUp(东西)。这里会照样子复制一份，从原地一直跟着手走，原来那份照旧由关卡自己藏。
//   半空里的东西（碎片）不用蹲，伸手接住；大件（浮木、船桨）自动用两只手。
// 只在动作算完以后改骨头，下一帧先还原，走路、跑步那些动作照旧。
import * as THREE from 'three';
import { Hold } from './level/ch5_hold';
import type { Actor } from './actor';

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
  private item = new THREE.Group(); private home = V(); private home_q = Q(); private rad = .1; private wide = .1; private half = .1; private k1 = 1; private clock = -1; private walkT = 0; private stand = V(); private gap = .3; private near = 9; private stall = 0; private tries = 0; private face = 0; side: 1 | -1 = 1; private two = false; private low = 1; private saved: [THREE.Object3D, THREE.Quaternion, THREE.Vector3][] = []; private hips: THREE.Object3D | null = null; private spine: THREE.Object3D[] = []; private head: THREE.Object3D | null = null; private legs: Leg[] = []; private from = V(); active = false; private iq = Q(); private to: (() => THREE.Vector3) | null = null; private toss = false; private speed = 1; private fly: THREE.Vector3 | null = null; /** keep 的时候，东西这一刻该在哪；不在捡就是空 */ bring: THREE.Vector3 | null = null;
  constructor(private a: Actor) { super(new THREE.Group()); }

  start(src: THREE.Object3D | null, scene: THREE.Object3D, o: PickOpts = {}): boolean {
    const a = this.a, m = a.model as THREE.Object3D | null; if (!m) return false; this.cancel(); if (m !== this.model) this.rig(m); if (this.arms.length < 2 || !this.hips || this.legs.length < 2) return false;
    this.to = o.keep ?? null; this.toss = !!o.toss; this.speed = o.speed ?? 1; this.bring = null; this.fly = null; const c = src ? src.clone(true) : new THREE.Group(); src?.updateWorldMatrix(true, true); c.visible = true; const drop: THREE.Object3D[] = []; if (src) this.bake(src, c);
    c.traverse((n) => { const q = n as THREE.Mesh; if ((n as THREE.Sprite).isSprite || (n as THREE.Points).isPoints || (n as THREE.Light).isLight || (q.isMesh && SKIP.test(q.geometry?.type ?? '')) || /glow|halo|ring|COL_|MK_/i.test(n.name)) drop.push(n); }); drop.forEach((n) => n !== c && n.removeFromParent());
    src?.matrixWorld.decompose(c.position, c.quaternion, c.scale); c.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(c, true); if (box.isEmpty()) { if (!o.at) return false; box.setFromCenterAndSize(o.at, V(.5, .2, .2)); }
    const mid = box.getCenter(V()), size = box.getSize(V()); if (o.at) mid.copy(o.at); this.wide = Math.max(size.x, size.y, size.z); this.two = o.hands ? o.hands === 2 : this.wide > .55;
    const h = a.def.height, cap = o.max ?? (this.two ? (mid.y - a.pos.y > h * .34 ? h * .38 : h * .62) : h * .25); this.k1 = Math.min(this.two ? 1 : 1.35, cap / this.wide); // 太小的拿到眼前放大一点点，远远也看得清
    this.rad = clamp(Math.min(size.x, size.y, size.z) / 2, .02, .16); this.half = this.wide / 2; if (this.to) { this.k1 = 1; this.two = true; this.half = Math.min(this.half, .3); }
    // 东西挂在一个空架子上，架子原点就是东西的中心
    this.item = new THREE.Group(); this.item.name = 'pickup_item'; this.item.position.copy(mid); this.item.updateMatrixWorld(true); this.item.add(c); c.position.sub(mid); this.home.copy(mid); this.home_q.identity(); this.iq.identity(); scene.add(this.item); this.item.visible = !this.to; c.traverse((n) => { (n as THREE.Mesh).frustumCulled = false; });
    const p = a.pos; // 太高、太远够不着的：自己飘到面前来，伸手接住
    if (!this.to && (mid.y - p.y > h * 1.02 || mid.y - p.y < -.6 || Math.hypot(mid.x - p.x, mid.z - p.z) > (o.stay ? h * .35 : 1.9))) { this.fly = mid.clone(); const d = V(mid.x - p.x, 0, mid.z - p.z); if (d.length() < .1) d.set(Math.sin(a.yaw), 0, Math.cos(a.yaw)); d.normalize(); mid.set(p.x + d.x * h * .3, p.y + h * .62, p.z + d.z * h * .3); this.home.copy(mid); }
    this.low = clamp(1 - (mid.y - p.y - h * .10) / (h * .46), .12, 1); this.plan(p, mid, o.stay || !!this.fly); if (this.fly) { this.turnSide(); mid.set(p.x + Math.sin(this.face) * h * .3, mid.y, p.z + Math.cos(this.face) * h * .3); this.home.copy(mid); } if (this.to) this.bring = mid.clone(); this.clock = -1; this.walkT = this.stall = this.tries = 0; this.near = 9; this.active = true; return true;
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
    let yaw = y0; const look = V(); if (cam) { look.set(mid.x - cam.position.x, 0, mid.z - cam.position.z).normalize(); const cy = Math.atan2(look.x, look.z); let u = y0 - cy; u = Math.atan2(Math.sin(u), Math.cos(u)); const s = a.rightBusy > 0 || (a as any).obs?.o > .3 ? 1 : u >= 0 ? 1 : -1; this.side = s; if (!stay && u * s < 1.15) yaw = cy + s * 1.15; }
    const gap = this.two ? h * .20 + Math.min(.12, this.rad) : h * (.17 + .07 * this.low) + Math.min(.10, this.rad); this.gap = gap; const at = (y: number) => V(mid.x - Math.sin(y) * gap, p.y, mid.z - Math.cos(y) * gap);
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
    const lean = c * .62 + (this.low < .35 ? 0 : 0); for (const b of this.spine) { this.keep(b); if (lean > .002) this.spin(b, Q().setFromAxisAngle(L, lean / this.spine.length)); }
    if (t < T3 && c > .01 && !this.two) this.spin(this.spine[this.spine.length - 1], Q().setFromAxisAngle(UP, -side * .30 * c)); // 肩膀跟着手送出去一点
    // ---- 东西在哪 ----
    const chest = V().setFromMatrixPosition(this.chest!.matrixWorld), show = this.two ? chest.clone().addScaledVector(F, h * .20 + this.rad).addScaledVector(UP, -h * .035) : chest.clone().addScaledVector(F, h * .205).addScaledVector(out, h * .085).addScaledVector(UP, h * (.055 + .012 * Math.sin(t * 5)));
    const pack = chest.clone().addScaledVector(F, -h * .115).addScaledVector(out, h * .125).addScaledVector(UP, -h * .13), over = chest.clone().addScaledVector(F, h * .06).addScaledVector(out, h * .20).addScaledVector(UP, -h * .09); // 从身边绕到后面，塞进书包侧袋
    const at = V(); if (this.to) show.copy(this.to()); if (t < T2) { at.copy(this.home); if (this.fly) { const k = ease(t / T1); at.lerpVectors(this.fly, this.home, k); at.y += Math.sin(Math.PI * k) * .15; } this.from.copy(this.home); } else if (t < T4) { at.lerpVectors(this.from, show, up); at.addScaledVector(F, Math.sin(Math.PI * up) * h * .03); } else { const A = show.clone().lerp(over, bag), B = over.clone().lerp(pack, bag); at.copy(A.lerp(B, bag)); }
    const sc = (1 + (this.k1 - 1) * up) * (t > T4 ? Math.max(.02, 1 - ease((bag - .55) / .45)) : 1); this.item.scale.setScalar(sc); this.item.visible = !this.to && t < T5 - .02;
    if (this.toss && t >= T4) { at.copy(show).addScaledVector(out, h * .55 * bag).addScaledVector(F, h * .1 * bag); at.y += h * (.10 * Math.sin(Math.PI * bag) - .30 * bag * bag); } if (this.to) (this.bring ??= V()).copy(at);
    // ---- 手臂 ----
    const g0 = new THREE.Vector3(), r = Math.min(this.rad, .16) * sc + h * .004;
    for (const A of this.arms) {
      const near = A.side === side; if (!near && !this.two) { if (c > .02) this.rest(A, c, F, L, h); continue; }
      for (const b of [A.arm, A.fore, A.hand]) this.keep(b); const o2 = L.clone().multiplyScalar(A.side), q0 = [A.arm.quaternion.clone(), A.fore.quaternion.clone(), A.hand.quaternion.clone()];
      // 手指往哪、手心朝哪：地上的从上面抓，举起来以后手心朝上托着
      const f0 = F.clone().multiplyScalar(.62).addScaledVector(UP, -.72).addScaledVector(o2, -.22).normalize(), p0 = UP.clone().multiplyScalar(-.80).addScaledVector(F, -.55).addScaledVector(o2, -.35), f1 = F.clone().multiplyScalar(.80).addScaledVector(o2, -.42).addScaledVector(UP, .10).normalize(), p1 = UP.clone().addScaledVector(F, -.30).addScaledVector(o2, -.12), air = 1 - ease((this.low - .25) / .3), v = clamp(Math.max(up, air), 0, 1);
      const f = f0.clone().lerp(f1, v).normalize(), pm = p0.clone().lerp(p1, v); if (this.two) { f.copy(F).multiplyScalar(.75).addScaledVector(UP, -.35 * (1 - up)).addScaledVector(o2, -.25).normalize(); pm.copy(UP).multiplyScalar(.75 * up + .1).addScaledVector(o2, -1); } if (bag > 0) { f.lerp(F.clone().multiplyScalar(-.45).addScaledVector(UP, -.85).addScaledVector(o2, -.1), bag).normalize(); pm.lerp(o2.clone().multiplyScalar(-1), bag); } pm.addScaledVector(f, -pm.dot(f)).normalize();
      const grab = at.clone(); if (this.two) grab.addScaledVector(o2, Math.min(h * .15, this.half * sc * .8)); g0.copy(grab).addScaledVector(pm, -(r + h * .010)).addScaledVector(f, -h * .052); // 手腕的位置
      this.reach2(A.arm, A.fore, A.hand, g0, UP.clone().multiplyScalar(-1 + .8 * bag).addScaledVector(o2, .75).addScaledVector(F, -.55 + .3 * down - .5 * bag)); const tn = V().crossVectors(pm, f).multiplyScalar(A.side).normalize(), B = new THREE.Matrix4().makeBasis(f, tn, V().crossVectors(f, tn)); A.hand.quaternion.copy(A.hand.parent!.getWorldQuaternion(Q()).invert().multiply(Q().setFromRotationMatrix(B).multiply(A.grip)));
      const tips = A.tips; for (const q of tips) { this.keep(q.b); q.b.quaternion.slerp(q.q, w * (.25 + .75 * grip)); }
      if (w < 1) [A.arm, A.fore, A.hand].forEach((b, i) => { const q = b.quaternion.clone(); b.quaternion.copy(q0[i]).slerp(q, w); }); A.arm.updateWorldMatrix(false, true);
      // 抓住以后，东西老老实实待在手心里（手没够到的那一点也不会露馅）
      if (near && !this.two && t >= T1 + T.grab * .5) { const hp = V().setFromMatrixPosition(A.hand.matrixWorld), hq = A.hand.getWorldQuaternion(Q()).multiply(A.grip.clone().invert()), fx = V(1, 0, 0).applyQuaternion(hq), n = V().crossVectors(fx, V(0, 1, 0).applyQuaternion(hq)).multiplyScalar(A.side), pal = n.dot(pm) < 0 ? n.negate() : n, inHand = hp.addScaledVector(fx, h * .052).addScaledVector(pal, r + h * .010); at.lerp(inHand, ease((t - T1 - T.grab * .5) / .14)); }
    }
    if (t >= T2) this.iq.slerp(Q().setFromAxisAngle(UP, Math.sin(t * 2.2) * .5), Math.min(1, dt * 4)); this.item.position.copy(at); this.item.quaternion.copy(this.iq);
    // ---- 眼睛看着东西 ----
    if (this.head) { this.keep(this.head); const n = V().setFromMatrixPosition(this.head.matrixWorld).addScaledVector(UP, h * .10), d = at.clone().sub(n), k = w * (t > T4 ? 1 - bag : 1), yaw = clamp(Math.atan2(d.dot(L), Math.max(.02, d.dot(F))), -.7, .7), pit = clamp(Math.atan2(-d.y, Math.hypot(d.dot(L), d.dot(F))) - lean, -.3, .62); this.spin(this.head, Q().setFromAxisAngle(UP, yaw * k * .75).multiply(Q().setFromAxisAngle(L, pit * k * .75))); }
  }
  /** 另一只手搭在膝盖上 */
  private rest(A: Hold['arms'][number], c: number, F: THREE.Vector3, L: THREE.Vector3, h: number) {
    const o = L.clone().multiplyScalar(A.side), g = this.legs[A.side > 0 ? 0 : 1], knee = V().setFromMatrixPosition(g.leg.matrixWorld).addScaledVector(UP, h * .055).addScaledVector(F, -h * .035).addScaledVector(o, h * .02); for (const b of [A.arm, A.fore]) this.keep(b); const q0 = [A.arm.quaternion.clone(), A.fore.quaternion.clone()];
    this.reach2(A.arm, A.fore, A.hand, knee, UP.clone().multiplyScalar(-.6).addScaledVector(o, 1).addScaledVector(F, -.5)); [A.arm, A.fore].forEach((b, i) => { const q = b.quaternion.clone(); b.quaternion.copy(q0[i]).slerp(q, c); }); A.arm.updateWorldMatrix(false, true);
  }
}
