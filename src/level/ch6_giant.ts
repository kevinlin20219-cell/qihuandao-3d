// T12 前半：石巨人。它在挥手，看起来像赶人。派派先走近，看见它的手在发抖 → 甲溯看门缝，北北听门后面 → 汤团想通：它在顶门 → 汤团也用背顶上去。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { BRACE, EAR, GIANT, HANDS, SEEP, Y2, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { PIC, pickPanel } from './ch6_reason';

const CLUES: Record<string, string> = { hands: '它的手在发抖，脚下踩出两道深沟。', seep: '门底下流出水，冻成了冰条。', ear: '门后面咚一响，它就往后顶一下。' };
export class Giant implements Part {
  stages: Part['stages'] = ['giant']; body = new THREE.Group(); private arms: THREE.Group[] = []; private head = new THREE.Group(); private col: ReturnType<Ch6Play['col']> | null = null; private beat = 2; private jolt = 0; private side = 0; private wary = 0; private lean = 0; private rest = 0; private shaken = false; private snow: THREE.Mesh[] = [];
  constructor(private P: Ch6Play) {
    const b = this.body, st = 0x8f9a8b, dk = 0x7a8579, moss = 0x6f8a55, wh = 0xf4f8fc; P.root.add(b); b.name = 'ch6_giant'; const m = P.std(st), md = P.std(dk), ball = (r: number, x: number, y: number, z: number, sx: number, sy: number, sz: number, mt: THREE.Material, p: THREE.Object3D) => { const o = P.mesh(new THREE.DodecahedronGeometry(r, 1), mt, x, y, z, p); o.scale.set(sx, sy, sz); return o; };
    // 身子、腿
    ball(1.2, 0, 1.75, 0, 1.02, 1.28, 0.86, m, b); for (const s of [-1, 1]) { ball(0.5, s * 0.72, 0.5, 0.95, 0.95, 0.85, 1.7, md, b); ball(0.4, s * 0.75, 0.34, 1.75, 1.05, 0.9, 1.2, m, b); ball(0.52, s * 1.06, 2.55, 0, 1, 0.9, 1, m, b); const c = ball(0.42, s * 1.02, 2.98, -0.05, 1.3, 0.42, 1.1, P.std(wh), b); void c; } ball(0.5, 0.45, 2.7, 0.42, 1.1, 0.5, 0.5, P.std(moss), b); ball(0.4, -0.62, 1.5, 0.82, 1, 0.9, 0.35, P.std(moss), b); P.merge(b);
    const h = this.head; h.position.set(0, 3.2, 0.12); b.add(h); ball(0.62, 0, 0.32, 0, 1.05, 0.95, 0.95, m, h); ball(0.2, 0, 0.26, 0.62, 1, 1.15, 0.9, md, h); ball(0.42, 0, 0.86, -0.02, 1.35, 0.42, 1.2, P.std(wh), h); for (const s of [-1, 1]) { P.mesh(new THREE.SphereGeometry(0.085, 10, 8), P.std(0x23343a), s * 0.25, 0.42, 0.55, h); const br = P.box(s * 0.25, 0.6, 0.56, 0.26, 0.07, 0.08, dk, 0, h); br.rotation.z = -s * 0.32; } P.merge(h);
    for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 1.15, 2.5, 0.1); b.add(a); ball(0.36, s * 0.12, -0.55, 0.08, 0.95, 1.75, 0.95, m, a); ball(0.36, s * 0.16, -1.4, 0.24, 0.95, 1.4, 0.95, md, a); ball(0.36, s * 0.16, -2, 0.36, 1.15, 0.85, 0.85, m, a); P.merge(a); this.arms.push(a); }
    // 两道深沟
    for (const s of [-1, 1]) P.still(P.box(GIANT[0] + s * 0.75, Y2 + 0.012, GIANT[1] + 2.5, 0.5, 0.02, 2.1, 0x8fa9c0));
    const ice = P.std(0xcfeaf8, 0x5a9cc0, 0.2); for (let i = 0; i < 6; i++) { const o = P.still(P.mesh(new THREE.ConeGeometry(0.09 + (i % 2) * 0.04, 0.5 + (i % 3) * 0.2, 5), ice, SEEP[0] - 0.7 + i * 0.28, Y2 + 0.2, SEEP[1] - 0.7)); o.rotation.x = 0; } { const o = P.still(P.mesh(new THREE.CircleGeometry(0.95, 18), P.std(0xbfe0f0), SEEP[0], Y2 + 0.015, SEEP[1] - 0.1)); o.rotation.x = -Math.PI / 2; o.scale.y = 0.6; }
    for (let i = 0; i < 6; i++) { const o = P.mesh(new THREE.SphereGeometry(0.06, 6, 5), P.std(wh), 0, -40, 0); o.visible = false; this.snow.push(o); }
  }
  restore() { const s = this.P.s; this.side = s.open ? 1 : 0; this.rest = s.thanked ? 1 : 0; this.lean = s.braced && !s.open ? 1 : 0; this.solid(); if (s.stage === 'locks' && s.braced) this.brace(true); this.put(); }
  private solid() { const P = this.P; if (this.col) P.uncol(this.col); const x = this.x; this.col = P.col(x, Y2 + 1.5, GIANT[1] + 0.3, 2.7, 3.4, 2.6); }
  private get x() { return GIANT[0] - this.side * 5; }
  private put() { this.body.position.set(this.x, Y2, GIANT[1] - this.jolt * 0.1 + 0.05); }
  /** 汤团也用背顶住门 */
  brace(now = false) { const P = this.P; P.post('tangtuan', { at: BRACE, pose: 'brace', look: [BRACE[0], BRACE[1] + 3] }); P.pins.set('tangtuan', '我顶着门呢，走不开。'); if (now) { P.place('tangtuan', BRACE, 0); P.g.actors.tangtuan.holding = true; } }
  /** 门开了：石巨人和汤团往旁边让 */
  aside() { const P = this.P; this.sliding = true; if (this.col) { P.uncol(this.col); this.col = null; } P.unpost('tangtuan'); P.send('tangtuan', [4.6, -72.4]); }
  private sliding = false;
  private near() { return this.P.dist(HANDS) < 2.1; }
  update(dt: number) {
    const P = this.P, s = P.s; if (P.busy) return; this.wary = Math.max(0, this.wary - dt);
    if (!s.gsaw.includes('hands')) { if (this.near() && P.g.active === 'paipai') this.hands(); else if (P.dist(GIANT) < 5.2 && P.g.active !== 'paipai' && this.wary <= 0) { this.wary = 9; P.err(); P.now(P.g.active, '它一直挥手，我不敢过去……', 2); } }
  }
  private hands() { const P = this.P; P.g.ui.clearLines(); P.shot([2.6, 4.9, -66.6], [1.7, 4.7, -67.8], [-0.6, 4, -72], 9); P.play([[0.2, () => P.now('paipai', '等一等……你们看它的手。', 1.9)], [2.3, () => P.now('paipai', '它的手，在发抖。', 2)], [4.4, () => P.now('jiaxun', '赶人的时候，手会发抖吗？', 2.2)], [6.7, () => P.now('paipai', '脚下，还踩出两道深沟。', 2.2)], [9, () => { this.saw('hands'); P.talk([['tangtuan', '再找找，还有什么奇怪的？', 2.2]]); }]]); }
  private saw(k: string) { const P = this.P, s = P.s; if (!s.gsaw.includes(k)) s.gsaw.push(k); P.snd.good(); P.save(); P.progress(); if (s.gsaw.length === 3) P.then('tangtuan', '等一下……这个样子，我见过。', 2.4); }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (!s.gsaw.includes('hands')) return false;
    if (P.dist(SEEP) < 1.9 && !s.gsaw.includes('seep')) { if (w !== 'jiashuo') { P.now(w, '门缝好低，让甲溯来看。', 2); P.err(); return true; } P.g.ui.clearLines(); P.now('jiashuo', '门底下流出水，冻成冰条了！', 2.4); this.saw('seep'); return true; }
    if (P.dist(EAR) < 1.9 && !s.gsaw.includes('ear')) { P.g.ui.clearLines(); P.now('beibei', '嘘……让我听一听。', 1.6); P.send('beibei', [EAR[0] - 0.4, EAR[1] + 0.5]); P.play([[2, () => { this.beat = 0; }], [2.8, () => P.now('beibei', '咚一响，它就往后顶一下！', 2.4)], [4.6, () => { this.beat = 0; }], [5.4, () => P.now('paipai', '日记里说的门，就是这扇门！', 2.4)], [7.8, () => { this.saw('ear'); P.send('beibei', [2.6, -65]); }]]); return true; }
    if (P.dist(GIANT) < 3.4) { P.now(w, s.gsaw.length === 3 ? (w === 'tangtuan' ? '等一等，让我想一想。' : '汤团，你想到什么了？') : '它不说话，只是挥手。', 1.8); return true; } return false;
  }
  q() {
    const P = this.P, s = P.s; if (P.g.active !== 'tangtuan') return false; if (s.gsaw.length < 3) { P.now('tangtuan', '线索还不够，再看看它。', 2); P.err(); return true; }
    pickPanel(P, { name: '推理本：它为什么挥手', ask: '三条线索，都要对得上。', clues: [CLUES.hands, CLUES.seep, CLUES.ear], tried: s.gwhy, right: 2, opts: [{ svg: PIC.shoo, name: '它在赶人' }, { svg: PIC.gold, name: '它在守宝贝' }, { svg: PIC.brace, name: '它在顶门' }], bad: { 0: [2, '要赶人，就不会往后顶门。'], 1: [2, '宝贝不会咚咚地撞门。'] }, done: () => this.solve() }); return true;
  }
  private solve() {
    const P = this.P; P.g.ui.clearLines(); P.shot([3.9, 5, -66.9], [3.4, 4.8, -68], [1, 3.9, -73], 12); P.place('tangtuan', [2.4, -69.6]); P.place('jiaxun', [-2.6, -68.4]); P.place('paipai', [-1.4, -67.9]); P.place('jiashuo', [-3.4, -67.6]);
    P.play([[0.2, () => P.now('tangtuan', '它在顶门！', 1.6)], [2, () => P.now('tangtuan', '我顶过好多次门，认得这个样子。', 2.6)], [4.7, () => P.now('tangtuan', '它挥手，是叫我们别靠近。', 2.4)], [5.6, () => P.send('tangtuan', BRACE)], [7.4, () => P.now('tangtuan', '你累了吧。我来帮你！', 2)], [8.2, () => { P.s.braced = true; P.snd.hum({ at: GIANT }); }], [9.9, () => P.now('paipai', '它不挥手了。', 1.8)], [12, () => { P.goto('locks'); this.brace(true); P.setSquad(P.g.squad, 'jiaxun'); P.look(0); P.talk([['jiaxun', '是我想错了，它是好人。', 2.2], ['tangtuan', '水全挤在门后面。得慢慢放。', 2.4], ['tangtuan', '山下的水管通了，可以开门了。', 2.4], ['jiashuo', '门上有两把锁，一高一低。', 2.2], ['tangtuan', '我走不开。你们说，我来想！', 2.4]]); }]]);
  }
  help() { /* 光柱就够了 */ }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, here = s.stage === 'giant' || s.stage === 'locks'; if (here && !s.open && P.local().z < -52) { this.beat -= dt; if (this.beat <= 0) { this.beat = 3.4; this.jolt = 1; P.snd.thud({ at: [0, -76], vol: 0.8 }); } } this.jolt = Math.max(0, this.jolt - dt * 2.2);
    if (this.sliding) { this.side = Math.min(1, this.side + dt * 0.45); if (this.side >= 1) { this.sliding = false; this.solid(); } } this.put();
    const wave = s.braced ? 0 : 1; this.lean += ((s.braced && !s.open ? 1 : 0) - this.lean) * Math.min(1, dt * 2); this.rest += ((s.thanked ? 1 : 0) - this.rest) * Math.min(1, dt * 1.5); const tremble = Math.sin(t * 31) * 0.022 * (s.open ? 0 : 1);
    this.arms.forEach((a, i) => { const k = i ? 1 : -1, up = wave * (2.15 + Math.sin(t * 3.4 + i * 0.7) * 0.42), down = 0.18 + this.lean * 0.32; a.rotation.set(-0.35 * wave - this.lean * 0.45 + tremble, 0, k * (up + (1 - wave) * down) + tremble); });
    this.body.rotation.x = -0.014 * (s.open ? 0 : 1) - this.jolt * 0.05; this.head.rotation.set(0.06 + Math.sin(t * 0.8) * 0.04 + this.rest * 0.16, s.open ? 0.5 + Math.sin(t * 0.5) * 0.1 : Math.sin(t * 0.6) * 0.14 * (1 - this.lean), 0);
    this.snow.forEach((o, i) => { o.visible = this.jolt > 0.02; if (o.visible) { const u = 1 - this.jolt; o.position.set((i - 2.5) * 0.9, Y2 + 5.4 - u * 3.4 - (i % 3) * 0.3, -74.4 + (i % 2) * 0.2); } }); void this.shaken;
  }
  step(): Step { const s = this.P.s; return !s.gsaw.includes('hands') ? 'near' : s.gsaw.length < 3 ? 'clues' : 'guess'; }
  target(st: Step): XZ | null { const s = this.P.s; return st === 'near' ? HANDS : st === 'clues' ? (s.gsaw.includes('seep') ? EAR : SEEP) : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'near') return { title: '石巨人在挥手', tip: P.next('paipai', '慢慢走到它面前') }; if (st === 'guess') return { title: '它为什么挥手？', tip: P.next('tangtuan', '按 [Q] 打开推理本') };
    const a = !s.gsaw.includes('seep') && P.dist(SEEP) < 1.9, b = !s.gsaw.includes('ear') && P.dist(EAR) < 1.9; return { title: '再找两条线索', tip: a ? P.next('jiashuo', '按 [E] 看门缝') : b ? '按 [E] 听听门后面' : '去门的左边和右边看看', list: [{ done: s.gsaw.includes('seep'), who: 'jiashuo', text: '看门缝底下' }, { done: s.gsaw.includes('ear'), who: 'beibei', text: '听门后面' }] };
  }
  keys(k: [string, string][]) { const P = this.P, s = P.s; if (s.gsaw.length === 3 && P.g.active === 'tangtuan') k.push(['Q', '想一想']); if (s.gsaw.includes('hands')) { if (!s.gsaw.includes('seep') && P.dist(SEEP) < 1.9) k.push(['E', '看门缝']); if (!s.gsaw.includes('ear') && P.dist(EAR) < 1.9) k.push(['E', '听一听']); } }
}
