// T11：佑佑驾雪橇。出发先回头喊「你们准备好了吗？」→ 岔口一按图走 → 岔口二图过时了，要看路 → 坡顶不提醒，让孩子自己想起来再喊一次 → 大雪坡一口气滑下去。
// 先按哪个键都接得上：没喊就冲，欧弟滚进软软的雪里，佑佑自己停住；走错了绕一圈回来。不会翻，也不会冲出去。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { gripBar, sit, sitDrop } from './ch3_pose';
import { DEAD2, FORK, FOUR, HOME, HOME_G, LOOP1, SLED, SLED_STOP, type XZ } from './ch6_layout';
import { SledFx } from './ch6_sledfx';
import type { Part, Step } from './ch6_state';

type Mode = 'ask' | 'ride' | 'fork' | 'wrong' | 'top' | 'slide' | 'end';
const SEAT: Partial<Record<CharId, [number, number]>> = { youyou: [0, 0.92], hanhan: [-0.25, 0.10], beibei: [0.25, 0.10], oudi: [0, -0.56] }; // 右、前
/** 通关以后再滑一次：后排多坐甲溯，甲寻站在雪橇后面的踏板上 */
const SEAT2: Partial<Record<CharId, [number, number]>> = { ...SEAT, oudi: [0.26, -0.58], jiashuo: [-0.26, -0.58], jiaxun: [0, -1.42] }, CREW: CharId[] = [...HOME, 'jiashuo', 'jiaxun'];
// 用户 12-26 21:39：要快、要刺激、要留下痕迹。平路最快 6.2 米/秒（原来 2.5），大雪坡冲到 14；路上有雪坎，会腾空
const SPEED = 6.2, SLIDE = 14, UMAX = 1.05, LOOK = 0.62, LEAD = 2.9, FOV = 55, TAU = Math.PI * 2;
/** 雪坎：从 d 起跳，飞 l 米，最高 h 米；坎高 r */
interface Ramp { d: number; l: number; h: number; r: number }
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), sm = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export class Sled implements Part {
  stages: Part['stages'] = ['sled']; riding = false; mode: Mode = 'end'; d = 0; private u = 0; private v = 0; private t = 0; private body = new THREE.Group(); private fd: number[]; private len: number; private col: ReturnType<Ch6Play['col']> | null = null; private drifts: { d: number; u: number }[]; private bump = 0; private told = false; private read = false; private c = { idle: 9, yaw: 0, pitch: 0.3 }; private fk = 0; private bell = 0; private back = 1; private wrongD = 0; private ring: THREE.Mesh; private helpT = 0; private tilt = 0;
  private fx: SledFx; private ramps: Ramp[]; /** 鹿的步子：相位、跑得多欢（ch6_art 拿去动腿） */ gait = { ph: 0, k: 0 }; private yoff = 0; private lastYaw: number | null = null; private steer = 0; private dt = 0; private kick = 0; private at0 = new THREE.Vector3(); private fw = new THREE.Vector3(0, 0, 1); private skid = 0;
  constructor(private P: Ch6Play) {
    const R = P.sh.roads.main; this.len = R.getLength(); const L = R.getLengths(R.arcLengthDivisions), at = (k: number) => { const x = (k / (SLED.length - 1)) * (L.length - 1), i = Math.floor(x); return L[i] + ((L[i + 1] ?? L[i]) - L[i]) * (x - i); }; this.fd = FORK.map(at);
    const b = this.body, w = 0x8a5a38; P.root.add(b); b.name = 'ch6_sled'; P.box(0, 0.3, 0.05, 1.12, 0.09, 2.5, w, 0, b); for (const s of [-1, 1]) { P.box(s * 0.46, 0.07, 0.1, 0.08, 0.08, 2.8, 0x59656e, 0, b); const n = P.box(s * 0.46, 0.24, 1.6, 0.08, 0.5, 0.08, 0x59656e, 0, b); n.rotation.x = 0.5; for (const z of [-0.8, 0.1, 1]) P.box(s * 0.46, 0.18, z, 0.07, 0.2, 0.07, w, 0, b); P.box(s * 0.58, 0.5, -0.25, 0.06, 0.34, 1.9, 0xa5372b, 0, b); } P.box(0, 0.6, -1.17, 1.16, 0.54, 0.07, 0xa5372b, 0, b); P.box(0, 0.46, 1.27, 1.1, 0.32, 0.07, 0xa5372b, 0, b); P.box(0, 0.36, 0.05, 1, 0.05, 2.2, 0xe8c37a, 0, b); P.merge(b);
    this.drifts = [{ d: this.fd[0] * 0.55, u: -0.75 }, { d: this.fd[0] * 0.86, u: 0.8 }, { d: this.fd[0] + 13, u: 0.75 }, { d: this.fd[0] + 21, u: -0.8 }, { d: this.fd[1] + 10, u: -0.75 }, { d: this.fd[1] + 19, u: 0.75 }];
    const F = this.fd; this.ramps = [{ d: F[0] * 0.70, l: 2.9, h: 0.34, r: 0.16 }, { d: F[0] + 17, l: 3.1, h: 0.40, r: 0.18 }, { d: F[1] + 14.5, l: 3.1, h: 0.40, r: 0.18 }, { d: F[2] + 9, l: 6.2, h: 0.72, r: 0.28 }, { d: F[2] + 23.5, l: 7.6, h: 0.95, r: 0.32 }];
    this.fx = new SledFx(P, () => P.art?.trees() ?? []); this.fx.flock([[F[0] + 10, -2.1], [F[1] + 9, 2.1], [F[2] + 15, -2.2]].map(([d, u]) => this.at(d, u)));
    for (const q of this.ramps) { const p = this.at(q.d - 0.35), f = this.dir(q.d), o = P.mesh(new THREE.SphereGeometry(1, 14, 8), P.std(0xfafdff), p.x, p.y - q.r * 0.35, p.z); o.name = 'ch6_ramp'; o.scale.set(1.55, q.r * 1.35, 0.95); o.rotation.y = Math.atan2(f.x, f.z); }
    const m = P.std(0xfafdff); for (const q of this.drifts) { const p = this.at(q.d, q.u * 1.75); for (const [x, z, r] of [[0, 0, 0.62], [0.5, 0.3, 0.42], [-0.35, 0.45, 0.36]]) { const o = P.still(P.mesh(new THREE.SphereGeometry(r, 9, 7), m, p.x + x, p.y + 0.02, p.z + z)); o.scale.y = 0.62; } }
    { const g = new THREE.ConeGeometry(0.55, 1.5, 4); g.rotateX(Math.PI / 2); g.scale(1.5, 0.12, 1); this.ring = P.mesh(g, P.glow(0x2f9a40, 0.85), 0, -30, 0); this.ring.visible = false; }
  }
  // ---------- 路上的位置 ----------
  private R = () => this.P.sh.roads;
  at(d: number, u = 0, c = this.R().main) { const L = c.getLength(), k = Math.max(0, Math.min(1, d / L)), p = c.getPointAt(k), f = c.getTangentAt(k); p.x -= f.z * u; p.z += f.x * u; return p; }
  private dir(d: number, c = this.R().main) { return c.getTangentAt(Math.max(0, Math.min(1, d / c.getLength()))); }
  /** 雪橇、驯鹿、坐在上面的人，都摆到路上的这一点 */
  private pose(d: number, u: number, t: number, c = this.R().main, back = 1) {
    const P = this.P, p = this.at(d, u, c), f = this.dir(d, c).multiplyScalar(back), v = Math.abs(this.v), main = c === this.R().main, h0 = Math.hypot(f.x, f.z), yT = Math.atan2(f.x, f.z);
    // 掉头、换路的时候车头是转过去的，不是一下子跳过去
    if (this.lastYaw !== null) { const j = wrap(this.lastYaw - yT); if (Math.abs(j) > 0.3) this.yoff = wrap(this.yoff + j); } this.lastYaw = yT; this.yoff *= Math.exp(-this.dt * 4.2); const yaw = yT + this.yoff + this.skid, H = main ? this.hop(d) : { y: 0, s: 0, air: 0 }, HD = main ? this.hop(d + LEAD) : H;
    const pitch = -Math.atan2(f.y, h0) - Math.atan(H.s) * 0.75, fx = Math.sin(yaw), fz = Math.cos(yaw), rx = -fz, rz = fx, moving = v > 0.3, jog = moving && !H.air ? Math.sin(t * (11 + v * 1.4)) * Math.min(0.02, 0.005 + v * 0.0016) : 0; const gy = p.y; p.y += H.y; this.at0.copy(p); this.fw.set(fx, 0, fz);
    this.body.position.set(p.x, p.y + 0.022 + jog, p.z); this.body.rotation.set(pitch, yaw, this.tilt, 'YXZ'); const s = -Math.sin(pitch) , y0 = p.y + 0.485 + jog + H.air * 0.05;
    for (const id of this.crew) { if (P.isFlying(id) || (id === 'oudi' && this.fell)) continue; const [a, b] = (this.tour ? SEAT2 : SEAT)[id]!, A = P.g.actors[id], up = id === 'jiaxun', fy = yaw + (id === 'oudi' && this.mode === 'ask' && !P.s.asked && !this.turned ? Math.PI : 0); A.teleport(P.W(p.x + rx * a + fx * b, p.z + rz * a + fz * b, up ? p.y + 0.16 + b * s : y0 + b * s - sitDrop(A)), fy); A.root.rotation.y = fy; A.root.rotation.z = -this.tilt * 0.8; A.pose = 'idle'; A.interWant = null; A.goal = null; }
    // 鹿一直在车前面拉着（用户 21:41：滑大雪坡时鹿和车分开了——原来那段把鹿摆到了旁边，还收了缰绳）
    const D = P.arrive.deer, G = this.gait; G.ph = (G.ph + this.dt * (moving ? 5 + v * 1.15 : 0)) % TAU; G.k += ((moving ? Math.min(1, 0.35 + v / 8) : 0) - G.k) * Math.min(1, this.dt * 6); const w = Math.min(1, Math.abs(this.yoff + this.skid) * 3), q = this.at(d + LEAD * back, u * 0.75, c), e = this.dir(d + LEAD * back, c).multiplyScalar(back), dy = Math.atan2(e.x, e.z);
    q.y += (gy - q.y) * w * 0.5; q.x += (p.x + fx * LEAD - q.x) * w; q.z += (p.z + fz * LEAD - q.z) * w; const qy = q.y; D.position.set(q.x, q.y + HD.y + Math.abs(Math.sin(G.ph * 0.5)) * 0.07 * G.k, q.z); D.rotation.set(-Math.atan2(e.y, Math.hypot(e.x, e.z)) * 0.8 - Math.atan(HD.s) * 0.6 + Math.sin(G.ph + 0.6) * 0.075 * G.k, dy + wrap(yaw - dy) * w, 0, 'YXZ');
    if (moving) { const side = new THREE.Vector3(rx, 0, rz); p.y = gy; this.fx.track(0, p, side, H.air > 0); this.fx.track(1, p, side, H.air > 0); q.y = qy; if (!HD.air) this.fx.hoofs(q, D.rotation.y); }
  } private turned = false;
  /** 在 d 这个地方离地多高、坡度多少、是不是腾空（0…1）。慢慢走就只是颠一下 */
  private hop(d: number) { for (const r of this.ramps) { const x = d - r.d; if (x < -1.1 || x > r.l) continue; if (x < 0) { const s = (x + 1.1) / 1.1; return { y: r.r * s * s * (3 - 2 * s), s: (r.r * 6 * s * (1 - s)) / 1.1, air: 0 }; } const k = sm(2, 5, Math.abs(this.v)), h = r.h * k, s = x / r.l, dn = r.r * Math.max(0, 1 - (k > 0.3 ? s : (x / 0.9))); return { y: dn + 4 * h * s * (1 - s), s: (4 * h * (1 - 2 * s) - r.r) / r.l, air: k > 0.3 ? 4 * s * (1 - s) : 0 }; } return { y: 0, s: 0, air: 0 }; }
  /** 过了起跳点、落了地 */
  private jumps(d0: number, d1: number) { if (this.v < 2.6) return; for (const r of this.ramps) { if (d0 < r.d && d1 >= r.d) { this.P.snd.whoosh(); this.fx.burst(this.at(r.d), 6, 0.6); } if (d0 < r.d + r.l && d1 >= r.d + r.l) { const big = r.h > 0.5; this.fx.burst(this.at(r.d + r.l), big ? 34 : 16, big ? 1.5 : 1); this.P.snd.thump(big ? 1 : 0.6); this.kick = big ? 0.26 : 0.13; } } }
  /** 已经走过的路，沟先压好（读档、跳到后面的段落） */
  private lay(to: number) { const f = this.fx; f.wipe(); for (let x = 0; x <= to; x += 0.5) { const p = this.at(x), e = this.dir(x), h = Math.hypot(e.x, e.z), s = new THREE.Vector3(-e.z / h, 0, e.x / h), a = this.ramps.some((r) => x > r.d && x < r.d + r.l); f.track(0, p, s, a); f.track(1, p, s, a); f.hoofs(p, Math.atan2(e.x, e.z)); } f.lift(); }
  /** 车跑得有多快，风就从对面来多大；风雪、树枝、风声都用它 */
  rush() { const v = this.riding ? Math.abs(this.v) : 0; return v > 1 ? { x: -this.fw.x * v, z: -this.fw.z * v, k: Math.min(1, v / SLIDE) } : null; }
  private lens(k: number) { const c = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined; if (!c) return; const f = FOV + 15 * k; if (Math.abs(c.fov - f) > 0.02) { c.fov = f; c.updateProjectionMatrix(); } }
  private park(p: XZ, yaw: number) { const P = this.P, y = P.W(p[0], p[1]).y - 0.05; this.body.position.set(p[0], y, p[1]); this.body.rotation.set(0, yaw, 0); }
  restore() {
    const P = this.P, s = P.s; this.riding = false; this.mode = 'end'; this.v = 0; this.yoff = 0; this.skid = 0; this.lastYaw = null; this.steer = 0; this.tilt = 0; this.gait.k = 0; this.fk = 0; this.lens(0); for (const id of HOME) P.g.actors[id].root.rotation.z = 0; this.ring.visible = false; this.fx.reset(); if (this.col) { P.uncol(this.col); this.col = null; }
    if (s.stage === 'sled') { this.mount(); return; }
    if (P.past('sled')) { this.lay(this.len - LEAD); this.park(SLED_STOP, 1.9); P.arrive.deer.position.set(SLED_STOP[0] - 1.6, P.W(-10.6, -59).y - 0.05, SLED_STOP[1] + 1.9); P.arrive.deer.rotation.set(0, 1.9, 0); this.col = P.col(SLED_STOP[0], P.W(...SLED_STOP).y + 0.5, SLED_STOP[1], 1.3, 1, 2.8, 1.9); }
    else { this.fx.wipe(); const p = this.at(0.2), f = this.dir(0.2); this.park([-9.6, 46.2], Math.atan2(f.x, f.z)); void p; this.col = P.col(-9.6, 0.5, 46.2, 1.3, 1, 2.8, Math.atan2(f.x, f.z)); }
  }
  /** 云桥走完了：甲寻报平安，画面回到木屋 */
  begin() {
    const P = this.P; P.clearPosts(); P.goto('sled'); P.g.ui.clearLines(); P.shot([3.4, 4.9, -62.6], [2.8, 4.7, -61.8], [0, 3.8, -58.8], 4.4);
    P.play([[0.2, () => P.now('jiaxun', '走过来了……风也停了。', 1.8)], [2.1, () => { P.snd.horn(); P.now('jiaxun', '我们没事！你们快来！', 2); }], [3.9, () => P.g.ui.fade(true)], [4.7, () => { for (const id of FOUR) P.g.actors[id].goal = null; this.mount(); P.setSquad(['youyou'], 'youyou'); P.g.ui.fade(false); P.now('youyou', '听到了！我来驾雪橇！', 2); P.then('hanhan', '北北，你抱好小苗。', 1.8); }]]);
  }
  private mount() {
    const P = this.P, s = P.s; if (this.col) { P.uncol(this.col); this.col = null; } this.riding = true; this.turned = s.asked; this.told = false; this.read = false; this.u = 0; this.v = 0; this.t = 0; this.bump = 0; this.d = s.fork ? this.fd[s.fork - 1] : 0.4; this.mode = s.fork === 0 ? 'ask' : s.fork === 3 ? 'top' : 'fork'; if (s.fork === 0) s.asked = false; this.lay(this.d);
    this.pose(this.d, 0, 0); const f = this.dir(this.d + 1); P.look(Math.atan2(-f.x, -f.z)); if (P.cam) { P.cam.dist = 6.4; P.cam.pitch = 0.30; P.cam.target.copy(P.g.actors.youyou.pos).add(new THREE.Vector3(0, 1.2, 0)); } this.c.idle = 9; this.c.yaw = Math.atan2(-f.x, -f.z); this.c.pitch = 0.30;
  }
  locked() { return this.riding; }
  // ---------- 通关以后再滑一次（ch6_lamps.ts 用）----------
  /** 正在再滑一次；这时候坐在雪橇上的人 */
  tour = false; get crew() { return this.tour ? CREW : HOME; } rides(id: CharId) { return this.riding && this.crew.includes(id); } get side() { return this.u; }
  goTour() { const P = this.P; if (this.col) { P.uncol(this.col); this.col = null; } this.riding = this.tour = true; P.bag(); this.fell = false; this.turned = true; this.u = this.v = this.t = this.bump = this.steer = this.tilt = this.skid = this.yoff = 0; this.lastYaw = null; this.lastHit = -1; this.d = 0.4; this.mode = 'ride'; for (const id of CREW) P.unpost(id); this.lay(this.d); this.pose(this.d, 0, 0); const f = this.dir(1.4), y = Math.atan2(-f.x, -f.z); P.look(y); if (P.cam) { P.cam.dist = 6.4; P.cam.pitch = 0.3; P.cam.target.copy(P.g.actors.youyou.pos).add(new THREE.Vector3(0, 1.2, 0)); } this.c = { idle: 9, yaw: y, pitch: 0.3 }; }
  endTour() { const P = this.P; this.riding = this.tour = false; P.bag(); this.mode = 'end'; this.v = 0; for (const id of CREW) P.g.actors[id].root.rotation.z = 0; this.restore(); }
  /** 走一帧；到底了返回 true */
  tourTick(dt: number, t: number) {
    const P = this.P, i = P.g.input, free = !P.busy && !P.panelOpen, end = this.len - LEAD - 0.2, rest = end - this.d, d0 = this.d, hill = this.d > this.fd[2] + 1.5; this.dt = dt; this.t += dt; this.mode = hill ? 'slide' : 'ride'; this.bump = Math.max(0, this.bump - dt);
    const w = hill || (free && (i.down('KeyW') || i.down('ArrowUp') || !!(window as any).__qhdTestRow)), st = free ? (i.down('KeyA') || i.down('ArrowLeft') ? -1 : 0) + (i.down('KeyD') || i.down('ArrowRight') ? 1 : 0) + ((window as any).__qhdTestSteer ?? 0) : 0, want = w ? (this.bump > 0 ? 1.8 : hill ? SLIDE * 0.86 : SPEED * 1.12) : 0, air = this.hop(this.d).air > 0;
    if (!air) this.v += Math.max(-(this.bump > 0 ? 16 : 5) * dt, Math.min((hill ? 4.2 : 3.8) * dt, want - this.v)); this.v = Math.min(this.v, 1.4 + Math.sqrt(2 * 8.5 * Math.max(0, rest))); this.drive(dt, st, air); this.u = Math.max(-UMAX, Math.min(UMAX, this.u + this.steer * dt * (hill ? 3.4 : 2.7) * Math.min(1, this.v / 1.5))); this.d = Math.min(end, this.d + this.v * dt); this.jumps(d0, this.d);
    for (const q of this.drifts) if (d0 < q.d && this.d >= q.d - 0.7 && Math.abs(this.u - q.u) < 0.85 && this.bump <= 0 && this.lastHit !== q.d) { this.lastHit = q.d; this.bump = 0.5; this.kick = 0.12; this.fx.burst(this.at(q.d, q.u * 1.1), 26, 1.2); P.snd.puff(); }
    this.pose(this.d, this.u, t); this.camera(dt, this.dir(Math.min(this.len, this.d + 3 + this.v * 0.35))); if (!this.hop(this.d).air) this.fx.spray(dt, this.at0, this.fw, Math.abs(this.v), this.steer, P.arrive.deer.position); this.bell -= dt * Math.abs(this.v); if (this.bell < 0 && this.v > 0.5) { this.bell = 3.2; P.snd.bells({ vol: 0.5 }); } return rest < 0.15;
  }
  // ---------- 按键 ----------
  /** 从前面看佑佑回头、大家回答 */
  private face(dur: number) { this.fk = 0; this.lens(0); const p = this.at(this.d + 3.4, 1.7), l = this.at(this.d - 0.1); this.P.shot([p.x, p.y + 1.9, p.z], [p.x - (p.x - l.x) * 0.14, p.y + 1.7, p.z - (p.z - l.z) * 0.14], [l.x, l.y + LOOK + 0.3, l.z], dur); }
  private ask() {
    const P = this.P, s = P.s; P.g.ui.clearLines(); P.progress();
    if (this.mode === 'ask') { this.face(6.6); P.play([[0.2, () => P.now('youyou', '你们准备好了吗？', 1.6)], [1.9, () => P.now('oudi', '等等，我坐反了！', 1.5)], [3, () => { this.turned = true; }], [3.5, () => P.now('beibei', '小苗抱好了。', 1.3)], [4.9, () => P.now('hanhan', '好了！', 1.1)], [6.3, () => { s.asked = true; P.snd.bells(); P.save(); }]]); return; }
    this.face(3.8); P.play([[0.2, () => P.now('youyou', '你们准备好了吗？', 1.6)], [1.9, () => { P.now('oudi', '准备好了——！', 1.8); P.snd.good(); }], [3.7, () => { this.told = true; this.ready = true; }]]);
  } private ready = false;
  private rash() {
    const P = this.P; P.s.forgot++; P.save(); P.g.ui.clearLines();
    if (this.mode === 'top') { this.told = true; P.now('youyou', '等等……我还没问大家呢。', 2.2); return; }
    const p = this.at(this.d - 0.6, 1.9); P.snd.puff(); P.play([[0.1, () => { this.v = 1.4; this.fell = true; P.float('oudi', [p.x, p.z], 0.9, 0.7); }], [0.5, () => { this.v = 0; }], [1.1, () => { P.g.actors.oudi.faceTo(P.g.actors.youyou.pos); P.now('oudi', '哈哈哈，我掉进雪里啦！', 1.8); }], [3, () => P.now('youyou', '……我又忘了等大家。', 2)], [4.8, () => { this.told = true; this.fell = false; this.turned = false; }]]);
  } private fell = false;
  key(): boolean {
    const P = this.P, i = P.g.input, W = i.pressed('KeyW') || i.pressed('ArrowUp'), E = i.pressed('KeyE'), L = i.pressed('KeyA') || i.pressed('ArrowLeft'), D = i.pressed('KeyD') || i.pressed('ArrowRight'); if (!this.riding) return false;
    if (this.mode === 'ask') { if (E && !P.s.asked) this.ask(); else if (W) { if (P.s.asked) { this.mode = 'ride'; P.snd.bells(); P.progress(); P.now('youyou', '出发！', 1.2); } else this.rash(); } }
    else if (this.mode === 'top') { if (E && !this.ready) this.ask(); else if (W) { if (this.ready) this.go(); else this.rash(); } }
    else if (this.mode === 'fork') { if (i.pressed('KeyQ')) this.map(); else if (L || D) this.turn(L ? 'left' : 'right'); }
    return W || E || L || D || i.pressed('KeyQ') || i.pressed('KeyF') || i.pressed('Digit1');
  }
  private map() {
    const P = this.P; this.read = true; const tree = (x: number, y: number) => `<path d="M${x} ${y}l9 17h-18z" fill="#4e7a68"/><path d="M${x} ${y + 9}l11 18h-22z" fill="#4e7a68"/>`, on = P.s.fork;
    const svg = `<svg viewBox="0 0 330 230" width="100%"><rect width="330" height="230" rx="14" fill="#f3e3c0"/><path d="M8 40q12-6 0-18M322 190q-10 8 0 22" stroke="#d8bd8a" stroke-width="3" fill="none"/><path d="M292 214C250 212 214 214 196 190c-14-20-30-26-44-42-18-20-8-34-4-52 4-16-14-26-6-40 10-18 48-14 70-24 20-9 46-14 74-14" fill="none" stroke="#4d8fb8" stroke-width="8" stroke-linecap="round"/><path d="M196 190c18-14 34-22 32-42-2-14-20-16-28-4-8 14-6 30-4 46" fill="none" stroke="#a8c6d6" stroke-width="6" stroke-dasharray="3 10" stroke-linecap="round"/><path d="M148 96C120 88 104 66 92 40" fill="none" stroke="#4d8fb8" stroke-width="8" stroke-linecap="round"/><path d="M96 70l22-10M90 58l22-10" stroke="#8a5a38" stroke-width="6" stroke-linecap="round"/>${tree(176, 128)}${tree(190, 142)}${tree(166, 146)}<g fill="#7a5a32" font-size="17" font-weight="700" text-anchor="middle"><text x="292" y="200">红房子</text><text x="292" y="42">大石门</text><text x="58" y="58">小木桥</text><text x="230" y="118">绕回来</text></g>${on === 1 ? '<circle cx="196" cy="190" r="13" fill="none" stroke="#c0392b" stroke-width="5"/>' : '<circle cx="148" cy="96" r="13" fill="none" stroke="#c0392b" stroke-width="5"/>'}</svg>`;
    P.panel('旧水路图', `<p class="q">红圈就是我们现在的地方。</p><div class="fig">${svg}</div><p class="nt2">这张图，是很久以前画的。</p><div class="row end"><button data-a="close">合上</button></div>`, { close: () => { P.closePanel(); P.now('youyou', on === 1 ? '蓝线走在松树的哪一边？' : '图上，左边那条更近。', 2.4); if (on === 2) P.then('beibei', '看看路，桥还在吗？', 2); } }, 'water');
  }
  private turn(side: 'left' | 'right') {
    const P = this.P, k = P.s.fork, ok = k === 1 ? side === 'left' : side === 'right'; P.g.ui.clearLines(); this.helpT = 0; this.v = 0;
    if (ok) { this.mode = 'ride'; P.progress(); P.snd.bells(); if (k === 1) P.now('youyou', '从三棵松树的左边过！', 2); else { P.now('youyou', '桥断了。图是以前画的。', 2.2); P.then('youyou', '先看图，再看路！', 2); } return; }
    this.mode = 'wrong'; this.wrongD = 0; this.back = 1; P.err(); P.now('oudi', k === 1 ? '走这边走这边！' : '这边近！', 1.6);
  }
  private go() { const P = this.P; this.mode = 'slide'; this.t = 0; this.v = 2.4; this.kick = -0.12; P.g.ui.clearLines(); P.snd.bells(); P.snd.whoosh(); P.now('youyou', '冲呀——！', 0.9); P.then('oudi', '呜呼——！', 1); P.then('beibei', '小苗，抱紧我！', 1.5); }
  // ---------- 每帧 ----------
  update(dt: number, t: number) {
    const P = this.P, s = P.s; this.dt = dt; if (!this.riding) return; this.t += dt; if (this.fell) { const a = P.g.actors.oudi; a.vel.set(0, 0, 0); }
    if (this.mode === 'ride') {
      const i = P.g.input, free = !P.busy && !P.panelOpen, w = free && (i.down('KeyW') || i.down('ArrowUp') || !!(window as any).__qhdTestRow), st = free ? (i.down('KeyA') || i.down('ArrowLeft') ? -1 : 0) + (i.down('KeyD') || i.down('ArrowRight') ? 1 : 0) + ((window as any).__qhdTestSteer ?? 0) : 0; this.bump = Math.max(0, this.bump - dt);
      const next = [0, 1, 2].find((k) => this.fd[k] > this.d + 0.01 && k + 1 > s.fork) ?? 2, d0 = this.d, want = w ? (this.bump > 0 ? 1.6 : SPEED) : 0, air = this.hop(this.d).air > 0;
      if (!air) this.v += Math.max(-(this.bump > 0 ? 16 : 5) * dt, Math.min(3.6 * dt, want - this.v)); this.v = Math.min(this.v, 0.8 + Math.sqrt(2 * 3.4 * Math.max(0, this.fd[next] - this.d))); /* 到岔口前自己收住 */ this.drive(dt, st, air); this.u = Math.max(-UMAX, Math.min(UMAX, this.u + this.steer * dt * 2.7 * Math.min(1, this.v / 1.5))); this.d = Math.min(this.d + this.v * dt, this.fd[next]); this.jumps(d0, this.d);
      for (const q of this.drifts) if (d0 < q.d && this.d >= q.d - 0.7 && Math.abs(this.u - q.u) < 0.85 && this.bump <= 0 && this.lastHit !== q.d) { this.lastHit = q.d; this.bump = 0.7; this.kick = 0.12; this.fx.burst(this.at(q.d, q.u * 1.1), 26, 1.2); P.snd.puff(); P.now('hanhan', q.u < 0 ? '碰到雪堆啦，往右一点！' : '碰到雪堆啦，往左一点！', 1.8); }
      if (this.d > this.fd[next] - 2.4) this.u += -this.u * Math.min(1, dt * 2); if (this.d >= this.fd[next] - 0.02) this.reach(next);
    } else if (this.mode === 'wrong') this.astray(dt);
    else if (this.mode === 'slide') { // 大雪坡：越滑越快，飞两道坎，最后横过来刹住，溅起一大片雪
      const i = P.g.input, end = this.len - LEAD - 0.2, rest = end - this.d, d0 = this.d, air = this.hop(this.d).air > 0, st = (i.down('KeyA') || i.down('ArrowLeft') ? -1 : 0) + (i.down('KeyD') || i.down('ArrowRight') ? 1 : 0); this.v = Math.min(this.v + (air ? 0.6 : 4.2) * dt, SLIDE, 1.6 + Math.sqrt(2 * 8.5 * Math.max(0, rest))); this.drive(dt, st || Math.sin(this.t * 1.7) * 0.5, air); this.u = Math.max(-0.8, Math.min(0.8, this.u + this.steer * dt * 1.8)) + (-0.45 - this.u) * Math.min(1, dt * 2.4) * sm(13, 5, rest); this.skid = 0.26 * sm(9, 1, rest); this.d += this.v * dt; this.jumps(d0, this.d); if (rest < 9 && Math.random() < dt * 60) { const p = this.at(this.d, 0.5); this.fx.burst(p, 2, 1.1); } if (rest < 9 && d0 < end - 9 + 1e-6 && this.d >= end - 9) P.snd.thump(0.5); if (rest < 0.12 || this.t > 12) { this.land(); return; } }
    if (this.mode === 'wrong') { const c = s.fork === 1 ? this.R().loop : this.R().dead; this.drive(dt, 0, false); this.pose(this.wrongD, 0, t, c, this.back); this.camera(dt, this.dir(this.wrongD, c).multiplyScalar(this.back)); } else { if (this.mode !== 'ride' && this.mode !== 'slide') this.drive(dt, 0, false); this.pose(this.d, this.u, t); this.camera(dt, this.dir(Math.min(this.len, this.d + 3 + this.v * 0.35))); } if (!this.hop(this.d).air) this.fx.spray(dt, this.at0, this.fw, Math.abs(this.v), this.steer + this.skid * 4, P.arrive.deer.position);
    this.bell -= dt * Math.abs(this.v); if (this.bell < 0 && Math.abs(this.v) > 0.5) { this.bell = 3.2; P.snd.bells({ vol: 0.5 }); }
  } private lastHit = -1;
  /** 方向盘慢慢打过去；车身往弯里歪 */
  private drive(dt: number, st: number, air: boolean) { this.steer += (st - this.steer) * Math.min(1, dt * 7); const wr = this.mode === 'wrong', c = wr ? (this.P.s.fork === 1 ? this.R().loop : this.R().dead) : this.R().main, d = wr ? this.wrongD : this.d, a = this.dir(d, c), b = this.dir(d + 2.5, c), k = wrap(Math.atan2(b.x, b.z) - Math.atan2(a.x, a.z)) / 2.5, v = Math.abs(this.v), to = air ? this.tilt * 0.6 : Math.max(-0.22, Math.min(0.22, -this.steer * 0.10 * Math.min(1, v / 3) + k * v * 0.16)); this.tilt += (to - this.tilt) * Math.min(1, dt * 6); }
  private reach(k: number) {
    const P = this.P, s = P.s; s.fork = (k + 1) as 1 | 2 | 3; this.v = 0; this.read = false; this.told = false; this.ready = false; P.save(); P.progress(); P.g.ui.clearLines();
    if (k === 0) { this.mode = 'fork'; P.now('youyou', '有两条路！先看看图。', 2.2); } else if (k === 1) { this.mode = 'fork'; P.now('youyou', '又是两条路。', 1.8); } else { this.mode = 'top'; P.now('youyou', '哇！好大的雪坡！', 2.2); }
  }
  /** 走错了：岔口一绕一圈回来；岔口二到断桥前掉头 */
  private astray(dt: number) {
    const P = this.P, one = P.s.fork === 1, c = one ? this.R().loop : this.R().dead, L = c.getLength(); const rest = one ? L - this.wrongD : this.back > 0 ? L - 4.2 - this.wrongD : this.wrongD; this.v = Math.min(this.v + 5 * dt, one ? 8.4 : 7.4, 1 + Math.sqrt(2 * 6 * Math.max(0, rest))); this.wrongD += this.v * this.back * dt;
    if (one) { if (this.wrongD < L - 0.1) return; } else if (this.back > 0) { if (this.wrongD < L - 4.2) return; this.back = -1; this.v = 0; P.now('youyou', '停！桥断了！', 1.8); P.snd.soft(); return; } else if (this.wrongD > 0.1) return;
    this.v = 0; this.back = 1; this.mode = 'fork'; if (one) P.now('beibei', '咦，又绕回来了！', 2); else P.now('youyou', '图上有桥，可是桥已经断了。', 2.6);
  }
  private camera(dt: number, f: THREE.Vector3) {
    const cam = this.P.cam; if (!cam || this.P.g.cinematic) return; const v = Math.abs(this.v), k = Math.min(1, v / SLIDE); if (Math.abs(cam.yaw - this.c.yaw) > 8e-4 || Math.abs(cam.pitch - this.c.pitch) > 8e-4) this.c.idle = 0; else this.c.idle += dt;
    if (this.c.idle > 1.2 || this.mode === 'slide') { const d = wrap(Math.atan2(-f.x, -f.z) - cam.yaw), m = dt * (0.9 + v * 0.22); cam.yaw += Math.max(-m, Math.min(m, d * Math.min(1, dt * 5 + 0.02))); const back = this.mode === 'wrong' ? 0 : [2.5, 4.5, 6.5].reduce((m, x) => Math.max(m, (this.at(Math.max(0, this.d - x)).y - this.at(this.d).y - 0.35) / x), 0), wp = Math.max(0.30 - 0.12 * Math.min(1, v / 7), Math.atan(back) + 0.13, this.mode === 'slide' ? 0.50 * sm(116, 122, this.d) * (1 - sm(131, 135, this.d)) : 0); /* 往陡坡下冲的时候镜头抬高，别被身后的坡顶挡住 */ cam.pitch += (wp - cam.pitch) * Math.min(1, dt * (wp > cam.pitch ? 4.5 : 1.6)); cam.dist += (6.2 - 1.3 * k - cam.dist) * Math.min(1, dt * 1.4); }
    this.c.yaw = cam.yaw; this.c.pitch = cam.pitch; this.fk += (sm(1.5, SLIDE, v) - this.fk) * Math.min(1, dt * 2.6); this.lens(this.fk);
    // 快的时候镜头跟着轻轻颠；落地往下一沉
    this.kick *= Math.exp(-dt * 7); cam.target.y += (Math.sin(this.t * 37) * 0.010 + Math.sin(this.t * 23.3) * 0.008) * k - this.kick * dt * 9;
  }
  private land() {
    const P = this.P; this.riding = false; this.mode = 'end'; this.v = 0; this.tilt = 0; const st = SLED_STOP; P.goto('giant'); this.restore(); HOME.forEach((id, i) => { P.place(id, [st[0] + 1.4 + (i % 2) * 0.9, st[1] - 0.6 - (i >> 1) * 1.1], 1.6); });
    P.row([-3.6, -61.2], 'paipai', -1.6); P.setSquad(FOUR, 'paipai'); if (P.cam) { P.cam.dist = 4.2; P.cam.pitch = 0.3; } P.snd.good(); P.shot([-2.4, 5.6, -57.8], [-3, 5.2, -58.6], [-5.4, 3.8, -61.6], 12.5);
    P.play([[0.3, () => { P.float('jiashuo', [-5, -62.6], 0.9, 0.2, () => P.post('jiashuo', { at: [-5, -62.6], pose: 'idle', look: [-6.4, -61.8] }), false); P.now('jiashuo', '佑佑！你们都来了！', 1.8); }], [2.2, () => P.now('oudi', '坐雪橇滑下来，可好玩啦！', 1.9)], [4.2, () => P.now('jiashuo', '这么好玩，都不叫我！', 1.7)], [6, () => { P.float('jiashuo', [-5, -62.6], 0.34, 0.2, () => P.post('jiashuo', { at: [-5, -62.6], pose: 'idle', look: [-4.6, -59] }), false); P.now('jiashuo', '哼，你们太坏了！', 2); }], [8.2, () => P.now('jiaxun', '佑佑，你把大家都带来了！', 2)], [10.3, () => P.now('youyou', '少一个人，就不算到。', 2)], [12.6, () => { P.unpost('jiashuo'); HOME.forEach((id, i) => P.send(id, HOME_G[i])); P.look(-0.35); P.talk([['jiaxun', '你们看……那是什么？', 1.8], ['youyou', '是石巨人！好高好高！', 2.2], ['paipai', '大圆坑，就是它的脚印！', 2.2], ['jiaxun', '它在挥手。它要赶我们走！', 2.4]]); }]]);
  }
  help(st: Step) { if (st === 'fork1' || st === 'fork2') this.helpT = 10; if (st === 'top') this.told = true; }
  late() { this.fx.update(this.dt, this.riding ? this.at0 : null, Math.abs(this.v)); if (!this.riding) return; for (const id of this.crew) if (!this.P.isFlying(id) && !(id === 'oudi' && this.fell) && id !== 'jiaxun') sit(this.P.g.actors[id]); if (this.tour) { const a = this.P.g.actors.jiaxun, y = a.yaw; gripBar(a, new THREE.Vector3(a.pos.x + Math.sin(y) * 0.27, a.pos.y + 0.76, a.pos.z + Math.cos(y) * 0.27), 0.26); } }
  anim(dt: number, t: number) { this.dt = dt; this.helpT = Math.max(0, this.helpT - dt); const on = this.helpT > 0 && this.mode === 'fork'; this.ring.visible = on; if (on) { const d = this.fd[this.P.s.fork - 1] + 4.5 + Math.sin(t * 4) * 0.4, p = this.at(d), f = this.dir(d); this.ring.position.set(p.x, p.y + 0.5, p.z); this.ring.rotation.set(0, Math.atan2(f.x, f.z), 0); } }
  step(): Step { const s = this.P.s; return this.mode === 'ask' ? 'ask' : this.mode === 'top' ? 'top' : this.mode === 'fork' ? (s.fork === 1 ? 'fork1' : 'fork2') : this.mode === 'slide' || this.mode === 'end' ? 'slide' : 'ride'; }
  target(): XZ | null { return null; }
  task(st: Step): Task {
    const s = this.P.s; if (st === 'ask') return { title: '佑佑驾雪橇', tip: s.asked ? '大家坐好了，按 [W] 出发' : this.told ? '按 [E] 回头看看大家' : '[W] 冲！　[E] 回头看看' }; if (st === 'top') return { title: '好大的雪坡', tip: this.ready ? '大家准备好了，按 [W] 冲' : this.told ? '按 [E] 回头喊一声' : '下面就是大石门' };
    if (st === 'fork1' || st === 'fork2') return { title: '走哪条路？', tip: this.read ? '[A] 走左边　[D] 走右边' : '按 [Q] 看旧水路图' }; if (st === 'slide') return { title: '抓紧啦！', tip: '一口气滑下去' }; return { title: '去大石门', tip: this.mode === 'wrong' ? '咦，这条路对吗？' : '按住 [W] 往前，绕开雪堆' };
  }
  keys(k: [string, string][]) { const s = this.P.s; if (!this.riding) return; if (this.mode === 'ask') { if (!s.asked) k.push(['E', '回头看看']); k.push(['W', s.asked ? '出发' : '冲']); } else if (this.mode === 'top') { if (this.told && !this.ready) k.push(['E', '回头喊']); k.push(['W', '冲']); } else if (this.mode === 'fork') k.push(['Q', '看图'], ['A', '左边'], ['D', '右边']); else if (this.mode === 'ride') k.push(['W', '往前'], ['A D', '左右']); }
  dispose() { this.riding = false; this.lens(0); this.fx.dispose(); void LOOP1; void DEAD2; }
}
