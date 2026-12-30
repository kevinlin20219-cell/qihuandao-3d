// T10：风暴云桥。看风从哪边来，躲到石墙背风的一边，按 F 蹲下。第一堵看旗子；第二堵的旗子冻住了，要看雪往哪边飘；第三堵后面甲溯滑出去，甲寻扔下掌机抓住他。
// 躲错只是滚成雪球，退回上一堵石墙。桥边有栏绳，不会掉下去。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { FOUR, WALLS, WALL_L, WIND, Y2, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { Grab } from './ch6_grab';

const CALM = 6, WARN = 2.6, GUST = 2.4;
export class Bridge implements Part {
  stages: Part['stages'] = ['bridge']; phase: 'calm' | 'warn' | 'gust' = 'calm'; t = 0; private cloth: THREE.Mesh[] = []; private poles: THREE.Group[] = []; private down = false; private told = false; private slip: { t: number; ok: boolean } | null = null; private spray: THREE.Mesh[] = []; private sprayT = 0; private toy: THREE.Mesh; private spot: THREE.Mesh; private helpT = 0;
  constructor(private P: Ch6Play) {
    WALLS.forEach((z, i) => { const g = new THREE.Group(); g.position.set(0, Y2 + 1.45, z); P.root.add(g); this.poles.push(g); P.box(0, 0.55, 0, 0.07, 1.1, 0.07, 0x5a4334, 0, g); P.merge(g); const c = P.box(0.42, 0.86, 0, 0.8, 0.42, 0.03, [0xd9382a, 0xd9382a, 0xd9382a][i], 0, g); this.cloth.push(c); if (i === 1) { for (let k = 0; k < 4; k++) P.mesh(new THREE.ConeGeometry(0.045, 0.3 + (k % 2) * 0.14, 5), P.std(0xd6eef8), 0.14 + k * 0.2, 0.52, 0, c.parent!).rotation.x = Math.PI; } });
    // 头顶的水管
    for (const s of [-1, 1]) { const o = P.still(P.mesh(new THREE.CylinderGeometry(0.17, 0.17, 32, 10), P.std(0x6f8390), s * 3.1, Y2 + 2.9, -41)); o.rotation.x = Math.PI / 2; for (let z = -27; z > -57; z -= 7) P.still(P.box(s * 3.1, Y2 + 1.2, z, 0.12, 3.4, 0.12, 0x5a4334)); }
    const m = P.std(0xe6f5fc); for (let i = 0; i < 14; i++) { const o = P.mesh(new THREE.ConeGeometry(0.1, 0.34, 5), m, 0, -50, 0); o.visible = false; this.spray.push(o); } this.toy = P.box(0, -50, 0, 0.24, 0.05, 0.14, 0x2b3540, 0x2f87c0, undefined); this.toy.visible = false;
    { const g = new THREE.PlaneGeometry(1.5, WALL_L); g.rotateX(-Math.PI / 2); this.spot = P.mesh(g, P.glow(0x2f9a40, 0.45), 0, Y2 + 0.03, 0); this.spot.visible = false; }
  }
  /** 现在的风由这一段管（天气、声音、雪往哪边飘） */
  get windy() { return this.P.s.stage === 'bridge' && !this.P.s.rescued && this.P.local().z < -22; }
  private get w() { return Math.min(2, this.P.s.wall); }
  private get dir() { return WIND[this.w]; }
  /** 这个位置躲不躲得住：在第 k 堵石墙旁边、背风的一边 */
  private safe(p: THREE.Vector3, k: number) { const d = p.x * WIND[k]; return Math.abs(p.z - WALLS[k]) < WALL_L / 2 + 0.25 && d > 0.3 && d < 2.1; }
  private back(): XZ { const s = this.P.s; return s.wall ? [WIND[s.wall - 1] * 1.15, WALLS[s.wall - 1]] : [0, -23.4]; }
  dispose() { this.grab.reset(); }
  restore() { this.grab.reset(); this.held = false; this.phase = 'calm'; this.t = 0; this.down = false; this.slip = null; this.toy.visible = false; this.told = this.P.s.wall > 0; }
  update(dt: number) {
    const P = this.P, s = P.s, p = P.local();
    if (s.rescued) { if (p.z < -58.4 && !P.busy) P.sled.begin(); return; }
    if (this.slip) { this.slide(dt); return; } if (P.busy) return;
    if (p.z > -24.6) { this.phase = 'calm'; this.t = 2; return; }
    if (!this.told) { this.told = true; P.now('jiaxun', '起风了！靠着石墙，按 F 蹲下！', 3); P.talk([['tangtuan', '躲左边还是右边？先看旗子！', 2.2]]); }
    if (p.z < WALLS[2] - 2.4 && s.wall < 3) { this.push('前面风太大了，先躲一躲！'); return; }
    this.t += dt; const L = this.phase === 'calm' ? CALM : this.phase === 'warn' ? WARN : GUST; if (this.phase === 'warn') P.bar('大风要来了！', this.t / WARN, null, 'F', false); if (this.t < L) { if (this.phase === 'gust') this.check(); return; }
    this.t = 0; if (this.phase === 'calm') { this.phase = 'warn'; P.snd.gust(); if (s.wall === 1 && !this.seen) { this.seen = true; P.now('paipai', '旗子一动也不动……它冻住了。', 2.4); P.then('tangtuan', '那它说的是昨天的风！看雪往哪边飘。', 2.8); } }
    else if (this.phase === 'warn') { this.phase = 'gust'; P.bar(null); P.snd.gust(); this.check(); } else { this.phase = 'calm'; this.pass(); }
  } private seen = false;
  /** 大风吹来的时候：躲好并且蹲下才没事；站在已经过了的那堵墙边上也没事 */
  private check() {
    const P = this.P, s = P.s, p = P.local(), old = s.wall > 0 && Math.abs(p.z - WALLS[s.wall - 1]) < WALL_L / 2 + 0.5; if (old || (this.safe(p, this.w) && this.down)) return;
    this.push(this.safe(p, this.w) ? '要按 F 蹲下，才抓得稳！' : Math.abs(p.z - WALLS[this.w]) < WALL_L / 2 + 0.6 ? '躲反了！要躲在吹不到的那一边。' : '哇——满头都是雪！');
  }
  private push(say: string) { const P = this.P, s = P.s, b = this.back(); s.bfails++; P.err(); P.save(); this.phase = 'calm'; this.t = 0; this.down = false; P.bar(null); P.snd.roll(); let i = 0; for (const id of FOUR) { P.unpost(id); P.float(id, [b[0] + (i % 2 ? 0.35 : -0.25), b[1] + (i - 1.5) * 0.75], 1.3 + i * 0.08, 0.5); i++; } P.now(P.g.active, say, 2.2); }
  /** 一阵风过去了，躲对了就算过了这一堵 */
  private pass() {
    const P = this.P, s = P.s, p = P.local(); if (!(this.down && this.safe(p, this.w)) || s.wall > this.w) { this.down = false; return; } this.down = false; s.wall = this.w + 1; if (s.wall < 3) for (const id of FOUR) P.unpost(id); P.save(); P.progress(); P.snd.good();
    if (s.wall === 1) P.now('tangtuan', '躲对了！快，去下一堵墙！', 2); else if (s.wall === 2) P.now('jiaxun', '雪不会骗人。还有最后一堵！', 2.2); else this.burst();
  }
  /** 水管爆开，甲溯滑出去 */
  private burst() {
    const P = this.P, z = WALLS[2]; P.g.ui.clearLines(); this.sprayT = 2.4; P.snd.crack(); P.setSquad(P.g.squad, 'jiaxun'); FOUR.forEach((id) => P.unpost(id)); P.place('jiaxun', [0.9, z + 0.6]); P.place('jiashuo', [1, z - 1.2]); P.place('tangtuan', [0.95, z + 1.4]); P.place('paipai', [1.7, z + 0.9]); P.post('tangtuan', { at: [0.95, z + 2.5], pose: 'brace', look: [2.1, z - 2] }); P.post('paipai', { at: [1.6, z + 2.9], pose: 'brace', look: [2.1, z - 2] }); P.shot([2.05, Y2 + 1.35, z + 2.2], [1.95, Y2 + 1.1, z + 1.7], [1.55, Y2 + 0.45, z - 2], 4.4); /* 从哥哥身后拍：看得见弟弟的脸和伸出来的手 */
    P.play([[0.2, () => P.now('paipai', '冰柱掉下来了！风转向了！', 1.6)], [1, () => { P.snd.crack(); P.snd.gust(); }], [1.9, () => { P.now('jiashuo', '哥哥——！', 1.6); P.float('jiashuo', [2.2, z - 2.2], 2.4, 0, () => P.post('jiashuo', { at: [2.2, z - 2.2], pose: 'brace', look: [0.9, z + 0.6] }), false); /* 滑到桥边就钉住，不然会当成跟班自己走开 */ }], [4.4, () => { this.slip = { t: 0, ok: false }; P.shot([1.95, Y2 + 1.1, z + 1.7], [1.8, Y2 + 0.9, z + 1.1], [1.7, Y2 + 0.4, z - 2], 3.8); }]]);
  }
  private slide(dt: number) {
    const P = this.P, S = this.slip!, z = WALLS[2]; S.t += dt; if (!S.ok) { P.bar('抓住弟弟！', 1 - S.t / 3.4, 'jiaxun', 'E', true); if (P.g.input.pressed('KeyE') || S.t > 3.4) { S.ok = true; S.t = 0; P.bar(null); this.toy.visible = true; const p = P.local(P.g.actors.jiaxun); this.toy.position.set(p.x - 0.3, Y2 + 0.5, p.z); P.float('jiaxun', [1.75, z - 2], 0.5, 0.1, undefined, false); P.shot([1.35, Y2 + 0.95, z - 4.5], [0.1, Y2 + 1.15, z - 3.35], [1.9, Y2 + 0.52, z - 2.1], 6.4); /* 先从侧面拍抓住的手，再慢慢绕到哥哥肩后，看得见弟弟的脸 */ P.play([[0.7, () => { P.snd.good(); P.g.actors.jiaxun.faceTo(P.W(2.2, z - 2.2)); P.g.actors.jiashuo.faceTo(P.W(1.75, z - 2)); P.now('jiaxun', '抓住了！', 1.4); }], [2.4, () => P.now('jiaxun', '……吓死我了。', 2.2)], [4.8, () => { P.shot([1.55, Y2 + 0.98, z - 4.5], [1.35, Y2 + 0.98, z - 4.4], [1.9, Y2 + 0.62, z - 2.1], 1.9); P.now('jiashuo', '哥哥，你的游戏机掉了。', 1.8); }], [6.5, () => { P.unpost('tangtuan'); P.unpost('paipai'); P.unpost('jiashuo'); P.s.rescued = true; this.held = true; this.slip = null; P.look6.set('dusk'); P.save(); P.progress(); P.look(0); P.now('jiaxun', '不管它。抓紧我的手，走！', 2.2); }]]); } } else if (this.toy.position.y > Y2 - 8) { this.toy.position.x -= dt * 2.4; this.toy.position.y -= dt * (this.toy.position.x < -2.4 ? 5 : 0.4); this.toy.rotation.x += dt * 8; }
  }
  private duck() { const P = this.P, p = P.local(); this.down = true; P.snd.puff(); const k = this.w, side = WIND[k]; if (!this.safe(p, k)) return; const z = Math.max(WALLS[k] - 1.1, Math.min(WALLS[k] + 1.1, p.z)); FOUR.filter((id) => id !== P.g.active).forEach((id, i) => { const q = WALLS[k] + [-1.15, 0, 1.15][i], at = Math.abs(q - z) < 0.5 ? q + (q < z ? -0.5 : 0.5) : q; P.post(id, { at: [side * (0.72 + (i % 2) * 0.55), at], pose: 'brace', look: [0, at] }); }); }
  f() { const P = this.P; if (P.s.rescued || this.slip || P.local().z > -24.6) return false; if (this.down) { this.down = false; for (const id of FOUR) P.unpost(id); } else this.duck(); return true; }
  help(st: Step) { if (st === 'hide') this.helpT = 10; }
  late() { const P = this.P; if (this.down) for (const id of FOUR) if (id === P.g.active || P.posts.has(id)) P.low.add(id); const s = P.s, A = P.g.actors; if (s.stage === 'bridge' || this.moving) this.grab.late(A.jiaxun, A.jiashuo, s.stage === 'bridge' && s.wall >= 3 && !s.rescued && !this.slip && P.isFlying('jiashuo'), this.slip, s.stage === 'bridge' && this.held, this.adt, this.toy.visible ? this.toy.getWorldPosition(new THREE.Vector3()) : null); this.moving = s.stage === 'bridge'; } /** 两个人抓住、抱住的动作在 ch6_grab.ts，只改骨头 */ private grab = new Grab(); private held = false; private moving = false; private adt = 0;
  anim(dt: number, t: number) {
    this.adt = dt; const P = this.P, on = this.windy, g = this.phase === 'gust' ? 1 : this.phase === 'warn' ? 0.55 : 0.3, d = this.dir; if (P.g.active && this.down && P.g.leader.vel.lengthSq() > 1.4 && this.phase !== 'gust') { this.down = false; for (const id of FOUR) P.unpost(id); }
    if (on) { P.fx.wind.set(d * (3 + g * 12), 0, 0.5); P.fx.amount = 0.55 + g * 0.45; const y = P.cam?.yaw ?? 0; P.snd.blow(0.35 + g * 0.65, -d * Math.cos(y)); }
    // 旗子：第二面冻住了，还指着第一次的方向
    this.cloth.forEach((c, i) => { const G = this.poles[i], live = i !== 1, dir = live ? (P.s.stage === 'bridge' && !P.s.rescued ? (i === 0 ? WIND[0] : WIND[2]) : 1) : WIND[0]; G.rotation.y = dir > 0 ? 0 : Math.PI; c.rotation.y = live ? Math.sin(t * (6 + g * 8) + i) * (0.12 + g * 0.16) : 0; c.position.y = live ? 0.84 + g * 0.04 : 0.78; });
    this.sprayT = Math.max(0, this.sprayT - dt); this.spray.forEach((o, i) => { const u = 1 - this.sprayT / 2.4; o.visible = this.sprayT > 0; if (!o.visible) return; const a = i * 2.4, r = u * (1.6 + (i % 3) * 0.7); o.position.set((i % 2 ? 3.1 : -3.1) * (1 - u * 0.5) + Math.cos(a) * r, Y2 + 2.9 + Math.sin(u * 3.1) * 1.2 - u * u * 3.2, WALLS[2] - 1 + Math.sin(a) * r + (i % 4 - 1.5)); o.rotation.set(t * 6 + i, i, 0); }); if (!this.slip && this.toy.visible && P.s.rescued) this.toy.visible = false;
    this.helpT = Math.max(0, this.helpT - dt); this.spot.visible = this.helpT > 0 && P.s.stage === 'bridge' && P.s.wall < 3; if (this.spot.visible) this.spot.position.set(d * 1.15, Y2 + 0.03, WALLS[this.w]);
  }
  step(): Step { const s = this.P.s; return this.slip || (s.wall >= 3 && !s.rescued) ? 'save' : s.rescued ? 'leave' : 'hide'; }
  target(st: Step): XZ | null { return st === 'leave' ? [0, -59] : st === 'hide' ? [0, WALLS[this.w]] : null; }
  task(st: Step): Task { const P = this.P, s = P.s; if (st === 'save') return { title: '抓住弟弟！', tip: '按 [E] 冲过去' }; if (st === 'leave') return { title: '风小了', tip: '一口气走过桥' }; const p = P.local(); return { title: '风暴云桥', tip: p.z > -24.6 ? '走上桥' : this.down ? '蹲好，等风过去' : this.phase === 'warn' ? '躲到吹不到的一边，按 [F] 蹲下' : '跑到下一堵石墙，看风往哪边吹', n: [s.wall, 3, '石墙'] }; }
  fNow() { return !this.down && this.phase !== 'calm'; }
  keys(k: [string, string][]) { const P = this.P; if (this.slip) k.push(['E', '抓住']); else if (!P.s.rescued && P.local().z < -24.6) k.push(['F', this.down ? '站起来' : '蹲下']); }
}
