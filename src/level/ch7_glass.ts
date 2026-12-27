// L5：小温室（佑佑、欧弟）。前一半：翻书认藤 → 踢下来 → 等雾吸气，把长藤踢到雪地水车。后一半：水来了 → 实验一 → 给小苗浇水。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { BRIDGE, HOUSE, KICK, POT, RACK, RACK_DX, SPOUT, STAKE, TEST1, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { vineBook } from './ch7_tests';
import { rootTest } from './ch7_tests';

/** 三种藤：0 牵牛花 1 葛藤 2 常春藤 */
const GOOD = 1; export const VINE = ['牵牛花', '葛藤', '常春藤'];
const leafDraw = (c: CanvasRenderingContext2D, k: number, x: number, y: number, s: number) => {
  c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = ['#5fa84a', '#2f7a40', '#3c6b4c'][k]; c.strokeStyle = '#1f3d24'; c.lineWidth = 0.07; c.lineJoin = 'round'; const oval = (a: number, l: number) => { c.save(); c.rotate(a); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(0.55, -0.25, 0.5, -0.95, 0, -l); c.bezierCurveTo(-0.5, -0.95, -0.55, -0.25, 0, 0); c.fill(); c.stroke(); c.restore(); };
  if (k === 0) { c.beginPath(); c.moveTo(0, 0.85); c.bezierCurveTo(-1.1, 0.1, -0.95, -0.85, -0.42, -0.85); c.bezierCurveTo(-0.15, -0.85, 0, -0.65, 0, -0.5); c.bezierCurveTo(0, -0.65, 0.15, -0.85, 0.42, -0.85); c.bezierCurveTo(0.95, -0.85, 1.1, 0.1, 0, 0.85); c.fill(); c.stroke(); } else if (k === 1) { oval(0, 1.15); oval(1.75, 1); oval(-1.75, 1); } else { c.beginPath(); c.moveTo(0, 0.7); for (const [a, b] of [[-0.35, 0.45], [-0.95, 0.35], [-0.6, -0.1], [-0.75, -0.65], [-0.28, -0.45], [0, -1], [0.28, -0.45], [0.75, -0.65], [0.6, -0.1], [0.95, 0.35], [0.35, 0.45]]) c.lineTo(a, b); c.closePath(); c.fill(); c.stroke(); } c.restore();
};
export class Glass implements Part {
  stages: Part['stages'] = ['isles']; private vines: THREE.Group[] = []; private fall = [0, 0, 0]; private bundle: THREE.Group; private glowL: THREE.Mesh[] = []; private water: THREE.Mesh; private pipeOn: THREE.Mesh; private flow = 0; private tied = false; private back = 0; private pour = 0;
  constructor(private P: Ch7Play) {
    // 玻璃小温室：白木框
    const [x, z] = HOUSE, w = 0xf6f3ea; for (const a of [-1.5, 0, 1.5]) for (const b of [-1.3, 1.3]) P.still(P.box(x + a, 1.1, z + b, 0.12, 2.2, 0.12, w)); for (const b of [-1.3, 1.3]) for (const y of [0.1, 1.1, 2.2]) P.still(P.box(x, y, z + b, 3.1, 0.1, 0.1, w)); for (const a of [-1.5, 1.5]) for (const y of [0.1, 1.1, 2.2]) P.still(P.box(x + a, y, z, 0.1, 0.1, 2.6, w)); for (const s of [-1, 1]) { const o = P.still(P.box(x + s * 0.76, 2.65, z, 1.8, 0.08, 2.8, 0xdfeee9)); o.rotation.z = -s * 0.55; } P.mesh(new THREE.BoxGeometry(3, 2.1, 2.5), P.glow(0xfff0c4, 0.22), x, 1.15, z); for (const [dx, dz, sx, sz] of [[0, -1.12, 3.3, 0.6], [-1.6, 0, 0.16, 2.8], [1.6, 0, 0.16, 2.8], [-1.1, 1.38, 1.1, 0.16], [1.1, 1.38, 1.1, 0.16]]) P.col(x + dx, 1.2, z + dz, sx, 2.4, sz); /* 四面是玻璃墙，拱门开着，走得进去（用户 12-27 16:06） */ for (let i = 0; i < 5; i++) P.still(P.mesh(new THREE.SphereGeometry(0.22, 7, 6), P.std(0x5fa84a), x - 1 + i * 0.5, 0.4 + (i % 2) * 0.16, z + 0.4));
    // 藤架和三种藤
    const [rx, rz] = RACK; for (const a of [-2.5, -0.8, 0.8, 2.5]) P.still(P.box(rx + a, 1.3, rz, 0.12, 2.6, 0.12, 0x8a6446)); for (const y of [2.55, 1.9]) P.still(P.box(rx, y, rz, 5.2, 0.1, 0.12, 0x8a6446)); P.col(rx, 1.3, rz, 5.2, 2.6, 0.3);
    RACK_DX.forEach((dx, i) => { const g = new THREE.Group(); g.position.set(rx + dx, 2.5, rz + 0.12); P.group('sky').add(g); this.vines.push(g); const m = P.std([0x7cb45c, 0x7a5a32, 0x4f7a55][i]), r = [0.02, 0.05, 0.035][i], n = [2, 4, 3][i]; for (let k = 0; k < n; k++) { const o = P.mesh(new THREE.CylinderGeometry(r, r, 2, 6), m, (k - (n - 1) / 2) * 0.16, -1, 0, g); o.rotation.z = Math.sin(k * 2) * 0.08; } P.sign((c) => { c.fillStyle = '#fdf6e4'; c.beginPath(); c.arc(80, 80, 76, 0, 7); c.fill(); c.lineWidth = 6; c.strokeStyle = '#b98f58'; c.stroke(); leafDraw(c, i, 80, i === 1 ? 92 : 82, i === 1 ? 46 : 52); }, 160, 160, 0.95, 0, -0.75, 0.25, g); P.merge(g);
      const q = new THREE.RingGeometry(0.42, 0.55, 24); q.rotateX(-Math.PI / 2); const o = P.mesh(q, P.glow(0xffb020, 0.8), rx + dx, 0.03, rz + 1.5); o.visible = false; this.glowL.push(o); });
    // 绑在球上的藤
    this.bundle = new THREE.Group(); P.root.add(this.bundle); const t = new THREE.Mesh(P.track(new THREE.TorusGeometry(0.2, 0.05, 6, 16)), P.std(0x7a5a32)); this.bundle.add(t); const t2 = t.clone(); t2.rotation.y = 1.4; this.bundle.add(t2);
    { const g = new THREE.RingGeometry(0.55, 0.72, 30); g.rotateX(-Math.PI / 2); const o = P.mesh(g, P.glow(0xffb020, 0.8), KICK[0], 0.03, KICK[1]); o.visible = false; this.glowL.push(o); }
    // 从雪地水车通过来的空心老树根，和出水口
    const a: XZ = [-22.6, -41.4], b: XZ = [-25.6, -17.6], L = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[0] - a[0], b[1] - a[1]), pm = P.mesh(new THREE.CylinderGeometry(0.42, 0.52, L, 10), P.std(0x6f4c33), (a[0] + b[0]) / 2, -0.5, (a[1] + b[1]) / 2); pm.rotation.set(Math.PI / 2, 0, -rot); this.pipeOn = P.mesh(new THREE.BoxGeometry(0.42, 0.1, L), P.std(0x4fb0e4, 0x2a86c0, 0.8), (a[0] + b[0]) / 2, 0.02, (a[1] + b[1]) / 2); this.pipeOn.rotation.y = rot;
    P.still(P.box(SPOUT[0], 0.45, SPOUT[1], 0.8, 0.9, 0.8, 0x98a3ac)); P.col(SPOUT[0], 0.5, SPOUT[1], 0.8, 1, 0.8); this.water = P.mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.08, 16), P.std(0x4fb0e4, 0x2a86c0, 0.6), SPOUT[0], 0.9, SPOUT[1]);
    P.still(P.mesh(new THREE.CylinderGeometry(0.42, 0.5, 0.7, 10), P.std(0x9aa39c), POT[0], 0.35, POT[1])); P.col(POT[0], 0.4, POT[1], 0.7, 0.9, 0.7);
    // 实验桌：两只斜木盘
    P.still(P.box(TEST1[0], 0.7, TEST1[1], 1.7, 0.1, 0.8, 0xb58a58)); for (const s of [-1, 1]) P.still(P.box(TEST1[0] + s * 0.7, 0.35, TEST1[1], 0.1, 0.7, 0.6, 0x8a6446)); for (const s of [-1, 1]) { const o = P.box(TEST1[0] + s * 0.42, 0.88, TEST1[1], 0.62, 0.12, 0.6, s < 0 ? 0x6fa84e : 0x7a5638); o.rotation.x = 0.35; P.still(o); } P.col(TEST1[0], 0.6, TEST1[1], 1.7, 1.2, 0.8);
  }
  restore() { const P = this.P, s = P.s; this.fall = [0, s.vine ? 1 : 0, 0]; this.tied = s.vine && s.half.glass === 0; this.flow = s.half.wheel >= 1 ? 1 : 0; this.back = 0; if (this.tied) P.ball.foot(); }
  private near(): number { const P = this.P, p = P.local(); if (p.z < RACK[1] || p.z > RACK[1] + 3.6) return -1; let b = -1, d = 0.85; RACK_DX.forEach((dx, i) => { const q = Math.abs(p.x - RACK[0] - dx); if (q < d && this.fall[i] < 0.1) { d = q; b = i; } }); return b; }
  q() {
    const P = this.P, s = P.s, w = P.g.active, st = this.step(); if (w === 'youyou' && s.half.glass === 0) { vineBook(P, () => { if (!s.booked) { s.booked = true; P.save(); P.progress(); P.talk([['youyou', '要长，还要韧。', 1.8], ['youyou', '韧，就是用力拉也不断。', 2.4], ['youyou', '欧弟，看准叶子，把藤踢下来！', 2.4]]); } }); return true; }
    if (w !== 'oudi' || s.half.glass !== 0) return false; if (P.ball.busy) return true; if (st === 'g_kick') { this.pass(); return true; } const i = this.near(); if (i < 0) { P.now('oudi', '站到藤的前面，我才踢得准。', 2.2); return true; }
    const p = P.g.actors.oudi; p.faceTo(P.W(RACK[0] + RACK_DX[i], RACK[1])); P.snd.kick(); P.ball.kick(new THREE.Vector3(RACK[0] + RACK_DX[i], 1.9, RACK[1] + 0.3), 0.45, 0.3, () => { P.ball.foot(); this.hit(i); }); return true;
  }
  private hit(i: number) {
    const P = this.P, s = P.s; P.snd.snap({ at: RACK }); if (i !== GOOD) { this.fall[i] = 0.02; P.now('youyou', i === 2 ? '这根常春藤太短了。' : `轻轻一拉，${VINE[i]}就断了。`, 2.2); P.then('youyou', '再看看书吧。', 1.6); P.err(); return; }
    this.fall[i] = 0.02; s.vine = true; this.tied = true; P.save(); P.progress(); P.bag(); P.snd.good(); P.talk([['youyou', '就是它！三片叶子一组。', 2.2], ['oudi', '雪地水车那边正缺长藤！', 2.2], ['oudi', '绑在球上，我踢过去！', 2]]);
  }
  /** 等雾吸气的时候踢，风就把球带过去 */
  private pass() {
    const P = this.P, s = P.s, a = P.g.actors.oudi; if (P.dist(KICK) > 1.7) { P.now('oudi', '站到亮圈里，那边才没有东西挡着。', 2.4); return; } const ok = this.red(); a.faceTo(P.W(STAKE[0], STAKE[1])); P.snd.kick();
    if (!ok) { this.back = 1; P.ball.kick(new THREE.Vector3(KICK[0] - 0.6, 3.4, KICK[1] - 8), 0.7, 0.6, () => { P.snd.puff(); P.ball.kick(new THREE.Vector3(KICK[0], 0.2, KICK[1]), 0.8, 0.8, () => { P.ball.foot(); this.back = 0; }); }); s.kfails++; P.err(); P.save(); P.now('oudi', '呼——被它吹回来了！', 1.6); P.then('youyou', '等它吸气的时候再踢。', 2); return; }
    P.bar(null); P.shot([-13, 3.6, -11], [-13.5, 4.6, -14], [-20.6, 1.6, -30], 2.9); P.ball.kick(new THREE.Vector3(STAKE[0], 1, STAKE[1]), 2.3, 4.2, () => { this.tied = false; P.ball.foot(); P.snd.good(); }); P.play([[0.3, () => P.now('oudi', '去吧——！', 1.2)], [2.7, () => { P.isle.wheel.gotVine(); P.now('oudi', '进了！', 1.2); P.teams.sent('glass'); P.bag(); }]]);
  }
  private red() { const P = this.P, u = P.mist.phase, w = P.s.kfails >= 3 ? 0.95 : 0.82; return u >= 1.02 && u <= 1 + w; }
  e() {
    const P = this.P, s = P.s, st = this.step(), w = P.g.active; if (P.dist(TEST1) < 2.3 && (st === 'g_test' || s.root.done)) { if (s.root.done) { P.now(w, '根把土抓得紧紧的。', 1.8); return true; } rootTest(P, () => {}, () => { P.talk([['youyou', '根抓住土，土就不容易冲走。', 2.6], ['youyou', '大树的根松开了，抓不住土。', 2.4], ['youyou', '别的树会倒，奇幻岛的树会飘。', 2.8], ['oudi', '那，给它一条新的根！', 2.2]]); }); return true; }
    if (P.dist(TEST1) < 2.3 && s.half.glass === 1 && !P.teams.got('glass')) { P.now(w, '没有水，还做不了。', 1.8); return true; }
    if (P.dist(POT) < 2) { if (st !== 'g_pour') { P.now(w, st === 'fin' ? '喝饱啦。' : '小苗有点渴。', 1.6); return true; } if (w !== 'youyou') { P.now('oudi', '佑佑来吧，它认得你。', 2); P.err(); return true; } this.pour = 1.8; P.snd.water({ at: POT }); P.now('youyou', '慢慢喝，不多也不少。', 1.8); P.play([[1.8, () => P.teams.finish('glass')]]); return true; }
    return false;
  }
  update(dt: number) {
    const P = this.P, st = this.step(), show = st === 'g_kick' && P.g.active === 'oudi' && P.dist(KICK) < 1.7 && !P.ball.busy && !P.busy && !this.back; if (show) { const u = P.mist.phase, r = this.red(); P.bar(r ? '它在吸气，踢！' : '雾在呼气', u < 1 ? 1 - u : u - 1, 'oudi', 'Q', r); this.shown = true; } else if (this.shown) { P.bar(null); this.shown = false; } this.pour = Math.max(0, this.pour - dt);
  }
  private shown = false;
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, here = s.stage === 'isles' && s.isle === 'glass'; this.vines.forEach((g, i) => { if (this.fall[i] > 0 && this.fall[i] < 1) this.fall[i] = Math.min(1, this.fall[i] + dt * 1.4); const f = this.fall[i]; if (i !== GOOD && f >= 1) this.fall[i] = 0; g.position.y = 2.5 - f * f * 2.2; g.visible = f < 1; g.rotation.z = Math.sin(t * 0.9 + i) * 0.03 + f * 0.6; });
    this.bundle.visible = this.tied; if (this.tied) { this.bundle.position.copy(P.ball.pos); this.bundle.rotation.copy(P.ball.mesh.rotation); } const st = here ? this.step() : null, id = P.g.active; this.glowL.forEach((o, i) => { o.visible = i < 3 ? (st === 'g_pick' && id === 'oudi' && i === this.near()) || (this.hintT > 0 && i === GOOD) : st === 'g_kick' && P.dist(KICK) > 0.8; o.scale.setScalar(1 + Math.sin(t * 4) * 0.06); }); this.hintT = Math.max(0, this.hintT - dt);
    const w = s.half.wheel >= 1 ? 1 : 0; this.flow += Math.max(-dt, Math.min(dt * 0.6, w - this.flow)); this.pipeOn.visible = this.flow > 0.02; this.pipeOn.scale.z = Math.max(0.01, this.flow); this.water.visible = this.flow > 0.95; this.water.position.y = 0.9 + Math.sin(t * 3) * 0.015;
  }
  private hintT = 0;
  help(st: Step) { const P = this.P; if (st === 'g_pick') this.hintT = 8; else if (st === 'g_book') P.now('oudi', '佑佑，翻开书，按 [Q]！', 2.4); }
  step(): Step { const P = this.P, s = P.s; return P.teams.idle('glass') ?? (s.half.glass === 0 ? (!s.booked && !s.vine ? 'g_book' : !s.vine ? 'g_pick' : 'g_kick') : !s.root.done ? 'g_test' : 'g_pour'); }
  target(st: Step): XZ | null { return st === 'g_book' || st === 'g_pick' ? [RACK[0] + RACK_DX[GOOD], RACK[1] + 1.6] : st === 'g_kick' ? KICK : st === 'g_test' ? [TEST1[0], TEST1[1] + 1.2] : st === 'g_pour' ? [POT[0], POT[1] - 1.1] : st === 'fin' ? BRIDGE.glass.q : null; }
  task(st: Step): Task {
    const P = this.P; if (st === 'wait' || st === 'fin') return P.teams.idleTask('glass', st);
    if (st === 'g_book') return { title: '找又长又韧的藤', tip: P.next('youyou', '翻开植物书，按 [Q]') }; if (st === 'g_pick') return { title: '找又长又韧的藤', tip: P.next('oudi', this.near() >= 0 ? '对准它踢下来，按 [Q]' : '走到藤架前面，看叶子') };
    if (st === 'g_kick') return { title: '把长藤送给雪地水车', tip: P.next('oudi', P.dist(KICK) > 1.7 ? '站到亮圈里' : '横条变红就按 [Q]') }; if (st === 'g_test') return { title: '大树为什么会飘走？', tip: P.dist(TEST1) < 2.3 ? '做实验，按 [E]' : '走到木盘旁边' }; return { title: '给小苗喝水', tip: P.next('youyou', P.dist(POT) < 2 ? '浇一点水，按 [E]' : '走到小苗旁边') };
  }
  keys(k: [string, string][]) { const P = this.P, st = this.step(), w = P.g.active; if (P.s.half.glass === 0) { if (w === 'youyou') k.push(['Q', '看书']); else if (st === 'g_kick' ? P.dist(KICK) < 1.7 : this.near() >= 0) k.push(['Q', '踢']); } if (st === 'g_test' && P.dist(TEST1) < 2.3) k.push(['E', '做实验']); if (st === 'g_pour' && P.dist(POT) < 2) k.push(['E', '浇水']); }
}
