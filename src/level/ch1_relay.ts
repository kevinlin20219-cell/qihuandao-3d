// 滚木接力（第一章，三人配合）：汤团推配重石，石头往前滚一段，后面滚出一根圆木；派派或涵涵抱起来，跑到前面放下，石头接着滚。
// 孩子操作谁，就由谁来做，另外两个自己跟上。石头前面有人，汤团就不推。没有倒计时，慢了只是停一停。
// 圆木怎么滚是照真的来：石头走 1 米，压着的圆木只滚 0.5 米，所以它们会一根根从后面掉出来。
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch1Extra } from './ch1_extra';
import { along, GY, SEAT, STONE0, STOPS, TOTAL, TURN } from './ch1_spots';
import { arrow, LOG_R, slotMark } from './ch1_props';
import { gripBar, reach, squat } from './ch3_pose';

const AHEAD = .76, HALF = .45, OUT = .52, STANCE = .95, LANE = 1.22, SIDE = 1.0, STEP = Math.PI / 8, DETOUR = .62;
export interface Log { m: THREE.Object3D; /** 在路线上的位置、往左偏几米、斜几度 */ g: number; lat: number; ang: number; st: 'under' | 'front' | 'out' | 'held' | 'spare' | 'off'; by: CharId | null; /** 给第几段用的 */ j: number; roll: number; /** 拿起、放下、滚到旁边的过渡 0..1 */ k: number; from: THREE.Vector3; fy: number }
interface Ai { st: 'wait' | 'go' | 'lift' | 'carry' | 'drop' | 'fix'; t: number; u: number; log: Log | null; age: number }
const V = () => new THREE.Vector3(), ease = (k: number) => k * k * (3 - 2 * k), wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

export class Relay {
  s = 0; v = 0; logs: Log[] = []; near = false; stone = new THREE.Group(); private col: any = null; private slot = slotMark(); private pick = slotMark(); private arrows: THREE.Mesh[];
  /** 正在摆拐弯那根：n = 往右斜几格（-2..2） */ aim: { log: Log; n: number; t: number } | null = null; /** 摆歪了：石头往错的方向滚一点，再退回来 */ detour: { t: number; turn: number } | null = null; /** 要重新摆的那根 */ redo: Log | null = null; miss = 0;
  /** 第 4 段以后停过几次 */ stops = 0; private ai: Partial<Record<CharId, Ai>> = {}; private turn: CharId = 'paipai'; private idle = 0; private blockT = 0; private dip = new Map<Actor, number>(); private skin = false; private shake = 0; private yaw = -Math.PI / 2; pushing = false; private lostT = 0;
  constructor(private x: Ch1Extra) {
    for (let i = 0; i < 4; i++) { const m = new THREE.Object3D(); m.visible = false; this.logs.push({ m, g: 0, lat: 0, ang: 0, st: 'off', by: null, j: -9, roll: i, k: 1, from: V(), fy: 0 }); }
    const box = new THREE.Mesh(new THREE.BoxGeometry(.9, .7, .9), new THREE.MeshStandardMaterial({ color: 0xb09c78, roughness: .8, flatShading: true })); box.castShadow = box.receiveShadow = true; this.stone.add(box); this.stone.name = 'ch1x_stone'; x.root.add(this.stone, this.slot, this.pick);
    this.arrows = [-2, -1, 0, 1, 2].map((n) => { const a = arrow(n * STEP * 2, 1.5); x.root.add(a); return a; });
  }
  get g() { return this.x.g; }
  get on() { return this.x.s.weight === 3; }
  get seg() { return this.x.s.seg; }
  private dist(p: THREE.Vector3, q: { x: number; z: number }) { return Math.hypot(p.x - q.x, p.z - q.z); }

  // ---------- 摆好（开始、读档） ----------
  /** 从第 seg 段的起点摆起 */
  setup() {
    const k = this.seg, L = this.logs; this.s = STOPS[k]; this.v = 0; this.aim = this.detour = this.redo = null; this.ai = {}; this.idle = 0; this.stops = 0; this.miss = 0;
    const put = (l: Log, st: Log['st'], g: number, lat = 0, j = -9) => { l.st = st; l.g = g; l.lat = lat; l.ang = 0; l.j = j; l.by = null; l.k = 1; };
    put(L[0], 'under', this.s + (k ? .16 : .28), 0, k - 1); put(L[1], 'under', this.s - .20, 0, k - 2);
    if (k === 0) put(L[2], 'front', this.s + AHEAD, 0, 0); else put(L[2], 'out', this.s - .85, SIDE);
    if (k < 4) this.spareAt(L[3]); else put(L[3], 'out', this.s - 1.5, SIDE + .05);
    this.turn = this.kid() ?? 'paipai'; this.pose(0);
  }
  /** 第四根先放在拐弯外面 */
  private spareAt(l: Log) { l.st = 'spare'; l.g = STOPS[TURN] + .62; l.lat = 1.75; l.ang = .22; l.by = null; l.j = -9; l.k = 1; }
  /** 孩子操作的人会不会搬（汤团只管推） */
  private kid(): CharId | null { const a = this.g.active; return a === 'tangtuan' ? null : a; }
  private other(id: CharId): CharId { return id === 'paipai' ? 'hanhan' : 'paipai'; }

  // ---------- 石头 ----------
  /** 石头现在的位置和朝向（摆歪的时候会偏出去一点） */
  at(): { x: number; z: number; yaw: number } {
    const p = along(this.s), D = this.detour; if (!D) return p; const u = D.t < 1.3 ? ease(Math.min(1, D.t / 1.3)) : D.t < 2 ? 1 : 1 - ease(Math.min(1, (D.t - 2) / 1.1)), d = DETOUR * u, len = STOPS[TURN + 1] - STOPS[TURN], th = D.turn * d / len, r = Math.abs(D.turn) > .01 ? len / D.turn : 0, f = r ? Math.sin(th) * r : d, l = r ? -(1 - Math.cos(th)) * r : 0, hx = Math.sin(p.yaw), hz = Math.cos(p.yaw);
    return { x: p.x + hx * f + hz * l, z: p.z + hz * f - hx * l, yaw: p.yaw - th };
  }
  /** 第 j 段要用的圆木放好了没有 */
  private placed(j: number) { return this.logs.some((l) => l.j === j && l.st !== 'held' && l !== this.redo); }
  /** 下一根该给第几段用 */
  private free() { for (let j = this.seg; j < 8; j++) if (!this.logs.some((l) => l.j === j && l.st !== 'off')) return j; return 8; } // 8 = 够用了，不用再搬
  /** 第 j 段那根该放在哪。拐弯那根放在石头正前方，不放在弯道上 */
  slotAt(j: number, lat = 0) { if (j !== TURN) return along(STOPS[j] + AHEAD, lat); const p = along(STOPS[TURN], lat); return { x: p.x + Math.sin(p.yaw) * AHEAD, z: p.z + Math.cos(p.yaw) * AHEAD, yaw: p.yaw }; }
  /** 谁挡在石头前面 */
  private blocker(): Actor | null { const c = this.at(), hx = Math.sin(c.yaw), hz = Math.cos(c.yaw); for (const a of Object.values(this.g.actors)) { if (a.def.id === 'tangtuan') continue; const p = a.pos, dx = p.x - c.x, dz = p.z - c.z, f = dx * hx + dz * hz, l = dx * hz - dz * hx; if (f > HALF - .1 && f < HALF + .95 && Math.abs(l) < .74) return a; } return null; }
  private push(dt: number) {
    const X = this.x, k = this.seg, D = this.detour;
    if (k >= 8) { this.v = 0; return; }
    if (D) { const b = D.t; D.t += dt; if (b < 1.3 && D.t >= 1.3) { this.miss++; X.say('hanhan', Math.abs(D.turn) < .01 ? '走直了。让箭头对着架子。' : D.turn < 0 ? '反啦，往另一边斜。' : '还差一点，再斜一格。', 2); } if (D.t >= 3.1) { this.detour = null; this.redo = this.logs.find((l) => l.j === TURN) ?? null; X.err(); } return; }
    const goal = STOPS[k + 1], ready = this.placed(k) && !this.aim, who = ready ? this.blocker() : null, go = ready && this.pushing && !who;
    if (who && this.pushing && this.v < .05) { this.blockT += dt; if (this.blockT > .9) { X.once('block', () => X.say('tangtuan', '前面有人，先让一让！', 2)); } } else this.blockT = 0;
    if (go && k === TURN && this.v < .01) { const l = this.logs.find((q) => q.j === TURN)!; if (Math.abs(l.ang + STEP * 2) > .05 && l.st === 'front') { this.detour = { t: 0, turn: -2 * l.ang }; return; } }
    const top = k < 4 ? .46 : .35; this.v = go ? Math.min(top, this.v + dt * 1.1) : Math.max(0, this.v - dt * 2.4); if (this.v <= 0) return;
    const s0 = this.s, s = Math.min(goal, s0 + this.v * dt), ds = s - s0; this.s = s;
    for (const l of this.logs) { if (l.st === 'front' && l.g - s < HALF) l.st = 'under'; if (l.st !== 'under') continue; l.g += ds / 2; l.roll += ds / 2 / LOG_R; if (l.g - s < -OUT) { l.st = 'out'; l.g -= .12; l.k = 0; l.fy = 0; X.progress(); X.sfx('roll'); this.idle = 0; if (k === 0) X.once('out1', () => { X.say('paipai', '后面滚出来一根！', 1.8); X.then('hanhan', '抱到前面放下，石头就能接着走。', 2.6); }); } }
    if (s < goal - 1e-4) return;
    X.s.seg = k + 1; X.progress(); X.save(); if (k + 1 >= 8) { X.relayDone(); return; }
    if (!this.placed(k + 1)) { this.v = 0; if (k + 1 >= 5) this.stops++; } else if (k + 1 === 5) X.once('flow', () => X.say('hanhan', '接上了！石头没有停！', 2));
    if (k + 1 === TURN) X.once('turn', () => { X.then('hanhan', '要拐弯了，这根圆木得斜着放。', 2.6); });
  }

  // ---------- 圆木 ----------
  private take(l: Log, id: CharId) {
    const X = this.x, a = this.g.actors[id]; l.from.copy(l.m.position); l.fy = l.m.rotation.y; l.st = 'held'; l.by = id; l.j = this.free(); l.k = 0; l.ang = 0; this.dip.set(a, 0); this.idle = 0; X.progress(); X.sfx('pick');
    if (l.j > TURN) this.turn = this.other(id); // 前两根都让孩子来，拐弯以后两个人轮流
    if (l.j === TURN + 1) { const s = this.logs.find((q) => q.st === 'spare'); if (s) { s.st = 'out'; X.once('spare', () => X.then('paipai', '那边还有一根，也用上！', 2)); } }
  }
  private put(l: Log, ang: number) { const a = this.g.actors[l.by!]; l.from.copy(l.m.position); l.fy = l.m.rotation.y; l.st = 'front'; l.g = STOPS[l.j] + AHEAD; l.lat = 0; l.ang = ang; l.by = null; l.k = 0; if (a) this.dip.set(a, 0); if (this.redo === l) this.redo = null; this.idle = 0; this.x.progress(); this.x.sfx('drop'); }
  heldBy(id: CharId) { return this.logs.find((l) => l.st === 'held' && l.by === id) ?? null; }
  /** 地上能抱的圆木，由近到远 */
  private outs(p: THREE.Vector3) { return this.logs.filter((l) => l.st === 'out' && l.k > .55).map((l) => ({ l, d: this.dist(p, l.m.position) })).sort((a, b) => a.d - b.d); }

  // ---------- 孩子按键 ----------
  /** 现在按 E 会做什么；空 = 旁边没有能动的 */
  eDo(): string {
    if (!this.on || !this.near || this.detour) return ''; const id = this.g.active, p = this.g.leader.pos; if (this.aim) return '放好'; if (id === 'tangtuan') return this.atStance() ? '推石头' : ''; const h = this.heldBy(id);
    if (h) return this.dist(p, this.slotAt(h.j)) < 1.5 ? (h.j === TURN ? '斜着摆' : '放好') : ''; if (this.redo && this.dist(p, this.slotAt(TURN)) < 1.6) return '再摆一次'; const o = this.outs(p)[0]; return o && o.d < 1.45 && this.free() < 8 ? '抱起来' : '';
  }
  atStance() { const c = this.at(), p = this.g.leader.pos; return this.dist(p, { x: c.x - Math.sin(c.yaw) * STANCE, z: c.z - Math.cos(c.yaw) * STANCE }) < .75; }
  interact(): boolean {
    if (!this.on || !this.near) return false; const X = this.x, id = this.g.active, p = this.g.leader.pos; if (this.detour) return true;
    if (this.aim) return true;
    if (id === 'tangtuan') return this.atStance();
    const h = this.heldBy(id); if (h) { if (this.dist(p, this.slotAt(h.j)) < 1.5) { if (h.j === TURN) { this.aim = { log: h, n: 0, t: 0 }; X.once('aim', () => X.say('hanhan', '转一转，让箭头对着架子。', 2.4)); } else this.put(h, 0); } else X.say(id, '放到石头前面，黄色的地方。', 2, true); return true; }
    if (this.redo && this.dist(p, this.slotAt(TURN)) < 1.6) { this.aim = { log: this.redo, n: Math.round(-this.redo.ang / STEP), t: 0 }; return true; }
    const o = this.outs(p)[0]; if (o && o.d < 1.45 && this.free() < 8) { for (const q of Object.values(this.ai)) if (q?.log === o.l) { q.log = null; q.st = 'wait'; } this.take(o.l, id); return true; }
    return this.dist(p, this.at()) < 1.6;
  }
  /** 拐弯那根摆好了 */
  private aimed() { const X = this.x, { log, n } = this.aim!; this.aim = null; if (log.by) this.put(log, -n * STEP); else { log.ang = -n * STEP; this.redo = null; X.sfx('drop'); } if (n === 2) X.once('turnok', () => X.say('hanhan', '对，就这样斜着放！', 1.8)); }
  /** 换人：手上的圆木不掉，换下去的人自己接着搬 */
  switched(to: CharId) { delete this.ai[to]; this.aim = null; }

  /** 圆木摆好了、没人挡着，可以推了 */
  get canGo() { return this.placed(this.seg) && !this.aim && !this.detour && !this.blocker(); }
  /** 圆木都放够了，只剩推 */
  get enough() { return this.free() > 7 && !this.logs.some((l) => l.st === 'held'); }
  /** 他正挡在石头前面 */
  inWay(id: CharId) { return this.placed(this.seg) && this.blocker()?.def.id === id; }
  /** 有圆木等着，而且轮到孩子操作的这个人 */
  get mine() { const o = this.logs.filter((l) => l.st === 'out' && !Object.values(this.ai).some((q) => q?.log === l)); return o.length > 0 && this.free() < 8 && (this.turn === this.g.active || this.free() <= TURN || o.length > 1); }

  // ---------- 不归孩子操作的人 ----------
  private walk(a: Actor, dt: number, to: { x: number; z: number }, top: number, face?: { x: number; z: number }) {
    const p = a.pos, dx = to.x - p.x, dz = to.z - p.z, d = Math.hypot(dx, dz), v = d < .06 ? 0 : top * Math.min(1, d / .32); a.lockYaw = false; a.move(dt, new THREE.Vector3(d > .001 ? dx / d * v : 0, 0, d > .001 ? dz / d * v : 0), false);
    if (d < .28 && face) { const w = wrap(Math.atan2(face.x - p.x, face.z - p.z) - a.yaw); a.yaw += w * Math.min(1, dt * 9); } return d;
  }
  drive(a: Actor, dt: number): boolean {
    if (!this.on || !this.near) return false; const id = a.def.id; a.goal = null; a.holding = false; a.interWant = null; a.pose = 'idle'; const c = this.at();
    if (id === 'tangtuan') {
      const hx = Math.sin(c.yaw), hz = Math.cos(c.yaw), T = { x: c.x - hx * STANCE, z: c.z - hz * STANCE }, p = a.pos, f = (p.x - c.x) * hx + (p.z - c.z) * hz, l = (p.x - c.x) * hz - (p.z - c.z) * hx, d = this.dist(p, T);
      if (d < .16 || (d < .4 && this.pushing)) { this.pushing = true; this.lostT = 0; this.lean(a, c); return true; } this.pushing = false; this.lostT += dt; if (this.lostT > 7) { this.lostT = 0; a.teleport(new THREE.Vector3(T.x, GY + .05, T.z), c.yaw); return true; } // 绕不过去就直接站好
      const e = this.s < 1 ? -1 : l < 0 ? -1 : 1, Q = (F: number, k: number) => ({ x: c.x + hx * F + hz * LANE * k, z: c.z + hz * F - hx * LANE * k }); /* 起点左手边有块大石头，从另一边绕 */
      this.walk(a, dt, f < -.62 ? T : l * e > .7 ? Q(-1.35, e) : f < 1 ? Q(1.4, l < 0 ? -1 : 1) : Q(1.4, e), d > 3 ? 4 : 2.4, c); return true;
    }
    const q = (this.ai[id] ??= { st: this.heldBy(id) ? 'carry' : 'wait', t: 0, u: this.s, log: this.heldBy(id), age: 0 }); q.t += dt; q.age += dt; const go = (st: Ai['st']) => { q.st = st; q.t = 0; q.age = 0; };
    if (q.st === 'wait' && this.redo && !this.detour && !this.aim && (!this.kid() || this.idle > 24) && id === (this.kid() ? this.other(this.kid()!) : 'hanhan')) go('fix'); // 孩子在推石头，或者好一会儿没动：摆歪的那根由同伴摆正
    if (q.st === 'fix') {
      const l = this.redo; if (!l) { go('wait'); return true; } const P = this.slotAt(TURN, LANE), d = this.walk(a, dt, P, 3.2, this.slotAt(TURN)); if (d > .28 && q.age < 5) return true; if (d > .28) a.teleport(new THREE.Vector3(P.x, GY + .05, P.z));
      l.ang = -2 * STEP; this.redo = null; this.idle = 0; this.dip.set(a, 0); this.x.sfx('drop'); this.x.progress(); this.x.say(id, '我来摆：往架子那边斜。', 2); go('wait');
    } else if (q.st === 'wait') {
      const l = this.pickFor(id); if (l) { q.log = l; go('go'); } const w = along(Math.min(TOTAL - .6, this.s + (this.kid() ? .30 : id === 'paipai' ? .75 : -.25)), LANE + .85); this.walk(a, dt, w, 2.6, c);
    } else if (q.st === 'go') {
      const l = q.log!; if (l.st !== 'out') { q.log = null; go('wait'); this.walk(a, dt, a.pos, 0); return true; } const P = along(l.g, l.lat + .58); if (this.walk(a, dt, P, 3.4, l.m.position) < .24) go('lift'); else if (q.age > 5) a.teleport(new THREE.Vector3(P.x, GY + .05, P.z));
    } else if (q.st === 'lift') { this.walk(a, dt, a.pos, 0, q.log!.m.position); if (q.t > .12) { if (q.log!.st === 'out') { this.take(q.log!, id); q.u = q.log!.g; go('carry'); } else { q.log = null; go('wait'); } } }
    else if (q.st === 'carry') {
      const l = q.log ?? this.heldBy(id); if (!l) { go('wait'); return true; } q.log = l; const G = STOPS[l.j] + AHEAD; if (this.dist(a.pos, along(q.u, LANE)) < .75) q.u += THREE.MathUtils.clamp(G - q.u, -3.6 * dt, 3.6 * dt); const P = along(q.u, LANE); const d = this.walk(a, dt, P, 3.5, along(G)); if (Math.abs(q.u - G) < .02 && d < .22) go('drop'); else if (q.age > 6) { const Q = along(G, LANE); a.teleport(new THREE.Vector3(Q.x, GY + .05, Q.z)); q.u = G; }
    } else { const l = q.log; this.walk(a, dt, a.pos, 0, l ? along(STOPS[Math.max(0, l.j)] + AHEAD) : undefined); if (l && l.st === 'held' && q.t > .14) this.put(l, l.j === TURN ? -2 * STEP : 0); if (q.t > .42) { q.log = null; go('wait'); } }
    return true;
  }
  /** 这根归谁搬：轮到他，或者孩子好一会儿没动 */
  private pickFor(id: CharId): Log | null {
    const L = this.logs.filter((l) => l.st === 'out' && l.k > .7 && !Object.values(this.ai).some((q) => q?.log === l)).sort((a, b) => b.g - a.g); if (!L.length || this.free() > Math.min(7, this.seg + 2)) return null; const kid = this.kid();
    if (!kid) return this.turn === id || L.length > 1 ? L[0] : null; const mine = this.turn === id && this.free() > TURN; if (mine) return L[0]; if (L.length > 1 && this.heldBy(kid)) return L[1];
    if (this.idle > 24 && !this.heldBy(kid)) { this.x.say(id, '这根我来帮你！', 1.8); return L[0]; } return null;
  }
  /** 汤团贴在石头后面推 */
  private lean(a: Actor, c: { x: number; z: number; yaw: number }) { const T = { x: c.x - Math.sin(c.yaw) * STANCE, z: c.z - Math.cos(c.yaw) * STANCE }, v = this.v; a.lockYaw = true; a.yaw = c.yaw; a.pose = 'push'; a.pushMoving = v > .04; a.interWant = null; a.snapXZ(T.x, T.z, Math.sin(c.yaw) * v, Math.cos(c.yaw) * v); }
  /** 孩子操作汤团：贴着石头按住 E 就推；返回 true = 位置由这里管 */
  leadPush(dt: number): boolean {
    if (this.aim && this.near) { // 摆拐弯那根：人挪到圆木这一头，蹲着转
      const a = this.g.leader, P = this.slotAt(TURN, 1.02), Q = this.slotAt(TURN), p = a.pos, k = Math.min(1, dt * 8), w = wrap(Math.atan2(Q.x - P.x, Q.z - P.z) - a.yaw); a.snapXZ(p.x + (P.x - p.x) * k, p.z + (P.z - p.z) * k, 0, 0); a.lockYaw = true; a.yaw += w * k; a.pose = 'idle'; return true;
    }
    if (!this.on || !this.near || this.g.active !== 'tangtuan') { if (this.near && this.g.active !== 'tangtuan') this.g.leader.lockYaw = false; return false; } const a = this.g.leader, c = this.at(); if (this.x.lock || !this.g.input.down('KeyE') || !this.atStance()) { if (this.g.active === 'tangtuan') this.pushing = false; return false; }
    const T = { x: c.x - Math.sin(c.yaw) * STANCE, z: c.z - Math.cos(c.yaw) * STANCE }, d = this.dist(a.pos, T); this.pushing = d < .16; if (this.pushing) this.lean(a, c); else { const p = a.pos, k = Math.min(1, dt * 9); a.lockYaw = true; a.yaw = c.yaw; a.pose = 'push'; a.pushMoving = false; a.snapXZ(p.x + (T.x - p.x) * k, p.z + (T.z - p.z) * k, 0, 0); } return true;
  }

  // ---------- 每步 ----------
  update(dt: number) {
    const X = this.x, w = X.s.weight; this.dress(); if (!this.on) { if (this.near) for (const a of Object.values(this.g.actors)) a.lockYaw = false; this.near = this.pushing = false; this.rest(dt); return; }
    const p = this.g.leader.pos, d = this.dist(p, this.at()); const was = this.near; this.near = d < (this.near ? 8.5 : 6) && Math.abs(p.y - GY) < 1.2; if (!this.near) { this.slot.visible = this.pick.visible = false; this.pushing = false; this.v = 0; if (was) { for (const a of Object.values(this.g.actors)) a.lockYaw = false; this.ai = {}; } }
    if (this.near) {
      const id = this.g.active; if (this.aim) { const I = this.g.input; if (I.pressed('KeyA') || I.pressed('ArrowLeft')) { this.aim.n = Math.max(-2, this.aim.n - 1); X.sfx('tick'); } if (I.pressed('KeyD') || I.pressed('ArrowRight')) { this.aim.n = Math.min(2, this.aim.n + 1); X.sfx('tick'); } this.aim.t += dt; if (this.aim.t > .18 && (I.pressed('KeyE') || I.pressed('Enter'))) this.aimed(); else if (this.aim.log.by && this.aim.log.by !== id) this.aim = null; }
      this.idle += dt; this.push(dt);
    }
    void w; this.pose(dt);
  }
  /** 还没垫圆木：石头歪在草地里；推它的时候只抖一抖 */
  private rest(dt: number) { const w = this.x.s.weight, S = this.stone; S.visible = w < 3; for (const l of this.logs) if (w < 3) l.st = 'off'; this.slot.visible = this.pick.visible = false; this.arrows.forEach((a) => { a.visible = false; }); if (w < 3) { this.shake = Math.max(0, this.shake - dt); const q = this.shake > 0 ? Math.sin(this.shake * 60) * .012 : 0; S.position.set(STONE0[0] + q, GY + .30, STONE0[1]); S.rotation.set(.07, Math.PI / 2 + .16, -.10); this.collide(S.position.x, S.position.z, .16); } else { this.uncollide(); if (w === 4) for (const l of this.logs) l.m.visible = l.st !== 'off'; } if (w < 3) for (const l of this.logs) l.m.visible = false; }
  tremble() { this.shake = .9; }
  private collide(x: number, z: number, yaw: number) { if (!this.col) this.col = this.g.ph.box({ x, y: GY + .45, z }, { x: .92, y: 1.1, z: .92 }, yaw); this.col.setTranslation({ x, y: GY + .45, z }); this.col.setRotation({ x: 0, y: Math.sin(yaw / 2), z: 0, w: Math.cos(yaw / 2) }); }
  uncollide() { if (this.col) { this.g.ph.remove(this.col); this.col = null; } }
  /** 正式模型到了以后，滚的石头和架子上那块用同一个样子 */
  private dress() { const W = this.g.level.mechVis.weight; if (this.skin || !W) return; this.skin = true; const c = W.clone(true); c.position.set(0, 0, 0); c.visible = true; c.traverse((o) => { o.visible = true; if (/grip|lever|rope/i.test(o.name)) o.visible = false; }); this.stone.clear(); this.stone.add(c); }
  /** 摆模型：石头、圆木、地上的提示 */
  private pose(dt: number) {
    const c = this.at(), S = this.stone, Y = GY + LOG_R * 2 + .35; S.visible = true; S.position.set(c.x, Y, c.z); S.rotation.set(0, c.yaw + Math.PI, 0); this.collide(c.x, c.z, c.yaw); this.yaw = c.yaw; const b = this.detour ? along(this.s) : null, ox = b ? (c.x - b.x) / 2 : 0, oz = b ? (c.z - b.z) / 2 : 0, roll = b ? Math.hypot(c.x - b.x, c.z - b.z) / 2 / LOG_R : 0;
    for (const l of this.logs) {
      l.m.visible = l.st !== 'off'; if (l.st === 'off') continue; l.k = Math.min(1, l.k + dt / (l.st === 'out' ? .45 : .30));
      if (l.st === 'held') { const a = this.g.actors[l.by!]; if (this.aim?.log === l) { const P = this.slotAt(l.j); l.m.position.lerp(V().set(P.x, GY + LOG_R + .02, P.z), Math.min(1, dt * 14)); l.m.rotation.set(0, P.yaw - this.aim.n * STEP, 0, 'YXZ'); continue; } this.inHand(a, l); continue; }
      const lat = l.st === 'out' ? l.lat || SIDE : l.lat, P = along(l.g, l.st === 'out' ? lat * ease(l.k) : lat), roll2 = l.st === 'out' ? l.roll - (1 - ease(l.k)) * 4 : l.roll; if (l.st === 'out' && !l.lat && l.k >= 1) l.lat = SIDE; const mv = l.st === 'under' || l.st === 'front';
      let y = P.yaw + l.ang; const T = V().set(P.x + (mv ? ox : 0), GY + LOG_R - (l.st === 'out' ? .055 * l.k : 0), P.z + (mv ? oz : 0));
      if (l.j === TURN && mv && this.s < STOPS[TURN] + .5) { const Q = this.slotAt(TURN), u = ease(THREE.MathUtils.clamp((this.s - STOPS[TURN]) / .5, 0, 1)), y0 = Q.yaw + (this.aim?.log === l ? -this.aim.n * STEP : l.ang); T.set(Q.x + (P.x - Q.x) * u + ox, T.y, Q.z + (P.z - Q.z) * u + oz); y = y0 + wrap(P.yaw - y0) * u; } else if (l.j === TURN && mv) l.ang = 0; /* 石头压上来以后，跟着弯道走 */
      if (l.st === 'front' && l.k < 1) { l.m.position.lerpVectors(l.from, T, ease(l.k)); l.m.position.y += Math.sin(l.k * Math.PI) * .06; l.m.rotation.set(0, l.fy + wrap(y - l.fy) * ease(l.k), 0, 'YXZ'); } else { l.m.position.copy(T); l.m.rotation.set(roll2 + (mv ? roll : 0), y, 0, 'YXZ'); }
    }
    // 地上的黄色提示：手上有圆木时画出该放哪；拐弯那根多一个箭头
    const h = this.near ? this.heldBy(this.g.active) : null, A = this.aim, R = this.redo && !this.detour ? this.redo : null, show = !!(h || R) && !A, j = h ? h.j : TURN, T = performance.now() / 1000; this.slot.visible = show && this.near; if (this.slot.visible) { const P = this.slotAt(j); this.slot.position.set(P.x, GY + .075, P.z); this.slot.rotation.y = P.yaw + (j === TURN ? -Math.PI / 4 * 0 : 0); (this.slot.material as THREE.MeshBasicMaterial).opacity = .50 + .22 * Math.sin(T * 4.5); }
    const O = this.near && !h && !A && this.mine ? this.outs(this.g.leader.pos)[0]?.l : null; this.pick.visible = !!O; if (O) { this.pick.position.set(O.m.position.x, GY + .07, O.m.position.z); this.pick.rotation.y = O.m.rotation.y; (this.pick.material as THREE.MeshBasicMaterial).opacity = .42 + .24 * Math.sin(T * 4.5); }
    this.arrows.forEach((a, i) => { a.visible = !!A && A.n === i - 2; if (a.visible) { const q = along(STOPS[TURN]); a.position.set(q.x + Math.sin(q.yaw) * .56, GY + .085, q.z + Math.cos(q.yaw) * .56); a.rotation.y = q.yaw; (a.material as THREE.MeshBasicMaterial).color.setHex(A!.n === 2 ? 0x9be86a : 0xffd45a); } });
  }
  /** 抱在身前 */
  private hand = V();
  private inHand(a: Actor, l: Log) { const r = a.root.position, H = a.def.height, sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), k = ease(l.k); this.hand.set(r.x + sy * .34, r.y + H * .60, r.z + cy * .34); if (l.k < 1) { l.m.position.lerpVectors(l.from, this.hand, k); l.m.rotation.set(0, l.fy + wrap(a.yaw - l.fy) * k, 0, 'YXZ'); } else { l.m.position.copy(this.hand); l.m.rotation.set(l.roll, a.yaw, 0, 'YXZ'); } }
  /** 动画之后再摆的姿势：抱木头、弯腰、推石头的手 */
  bones(dt: number, keep: (a: Actor) => void) {
    for (const [a, t] of this.dip) { const n = t + dt / .42; if (n >= 1) this.dip.delete(a); else this.dip.set(a, n); }
    if (!this.on || !this.near) return;
    for (const a of Object.values(this.g.actors)) {
      const l = this.heldBy(a.def.id), t = this.dip.get(a), aim = this.aim?.log.by === a.def.id || (this.aim && a === this.g.leader); if (!a.model) continue;
      if (l || t !== undefined || aim) { keep(a); const q = aim ? .85 : t === undefined ? 0 : Math.sin(Math.min(1, t) * Math.PI); if (q > .02) squat(a, a.def.height * .20 * q, .62 * q, .05, .5); }
      if (l && !aim) { if (l.k >= 1) this.inHand(a, l); gripBar(a, l.m.position, .18, LOG_R); }
      if (a.def.id === 'tangtuan' && a.pose === 'push') { keep(a); const c = this.at(), hx = Math.sin(c.yaw), hz = Math.cos(c.yaw); for (const s of [1, -1]) reach(a, s > 0 ? 'Left' : 'Right', V().set(c.x - hx * .47 + hz * s * .24, GY + LOG_R * 2 + .56, c.z - hz * .47 - hx * s * .24)); }
    }
  }
  /** 固定镜头看的地方 */
  focus() { const c = this.at(), t = along(Math.min(TOTAL, this.s + (this.seg === TURN && this.aim ? 1.1 : .62))); return { x: t.x, z: t.z, yaw: c.yaw }; }
  /** 装进架子以后，圆木摞在架子左边 */
  stack() { const P: [number, number, number][] = [[3.62, 0, 0], [3.62, 0, .27], [3.62, 0, .54], [3.62, .21, .27]]; this.logs.forEach((l, i) => { l.st = 'spare'; l.by = null; l.k = 1; l.m.visible = true; l.m.position.set(P[i][0], GY + LOG_R + P[i][1], SEAT[2] + .1 + P[i][2]); l.m.rotation.set(l.roll, .1, 0, 'YXZ'); }); }
  get aiState() { return Object.fromEntries(Object.entries(this.ai).map(([k, q]) => [k, q!.st])); }
}
