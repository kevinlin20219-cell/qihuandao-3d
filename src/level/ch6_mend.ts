// T7：补水管。实验二：冰里掺细木屑更结实 → 往模子里倒水，留一点空（用上实验一）→ 汤团抱去装好（演出）→ 水一通，前面的栅门升起来。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { HOUSE, TABLE2, VAT, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { pickPanel, type Card } from './ch6_reason';
import { sawTest } from './ch6_tests';
import { PIPES } from './ch6_windows';

const cup = (y: number, crack = false) => `<svg viewBox="0 0 120 84"><rect width="120" height="84" rx="10" fill="#e4eef7"/><path d="M34 ${y}h52v${74 - y}h-52z" fill="#7cc3e0"/><path d="M34 10v64h52V10" fill="none" stroke="#8a6446" stroke-width="7" stroke-linejoin="round"/><path d="M28 ${y}h64" stroke="#c8552a" stroke-width="3" stroke-dasharray="6 4"/>${crack ? '<path d="M40 74l6-14-6-10" stroke="#c0392b" stroke-width="4" fill="none"/>' : ''}</svg>`;
export class Mend implements Part {
  stages: Part['stages'] = ['mend']; private pipe = new THREE.Group(); private carry = false; private bars: THREE.Mesh[] = []; private snap = 0;
  constructor(private P: Ch6Play) {
    const [a, b] = TABLE2; P.still(P.box(a, 0.72, b, 2, 0.08, 0.9, 0x8a6446)); for (const [p, q] of [[-0.9, -0.35], [0.9, -0.35], [-0.9, 0.35], [0.9, 0.35]]) P.still(P.box(a + p, 0.36, b + q, 0.09, 0.72, 0.09, 0x6b4c3a)); P.col(a, 0.5, b, 2, 1.2, 0.9);
    for (let i = 0; i < 3; i++) { const z = b - 0.27 + i * 0.27; for (const s of [-1, 1]) P.still(P.box(a + s * 0.62, 0.84, z, 0.09, 0.18, 0.1, 0x6b4c3a)); this.bars.push(P.box(a, 0.97, z, 1.4, 0.1, 0.12, [0xd6eef8, 0xd2d3bf, 0xc7b48c][i])); }
    const [x, z] = VAT; P.still(P.mesh(new THREE.CylinderGeometry(0.5, 0.42, 0.75, 16, 1, true), P.track(new THREE.MeshStandardMaterial({ color: 0x8a6446, side: THREE.DoubleSide })), x, 0.38, z)); P.still(P.mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.04, 16), P.std(0x7cc3e0), x, 0.6, z)); P.col(x, 0.5, z, 0.95, 1.2, 0.95);
    // 做好的木屑冰水管
    const g = this.pipe; P.root.add(g); const m = 0xcdbf9a; PIPES[1].forEach((c) => P.box((c[0] - 1) * 0.3, c[1] * 0.3, -(c[2] - 1) * 0.3, 0.29, 0.29, 0.29, m, 0, g)); P.merge(g); g.visible = false;
  }
  restore() { const s = this.P.s; this.carry = false; this.pipe.visible = false; if (s.stage === 'mend' && s.mended) s.stage = 'court'; }
  update() { /* 只等按键 */ }
  private hang(i: number) { const P = this.P; this.snap = 0.5; P.snd.crack({ at: TABLE2, vol: 0.6 }); this.bars[i].rotation.x = 0.1; }
  private pour() {
    const P = this.P, s = P.s, opts: Card[] = [{ svg: cup(10), name: '倒满' }, { svg: cup(24), name: '留一点空' }, { svg: cup(46), name: '只倒一半' }];
    pickPanel(P, { name: '往模子里倒木屑水', ask: '木屑水装到哪条线，冻好正合适？', clues: ['水结成冰，会变大。', '太短了，就接不上。'], tried: s.pour, right: 1, opts, bad: { 0: [0, '模子会撑裂，水要少一点。'], 2: [1, '冻出来太短了，再试一次。'] }, done: () => this.fit() });
  }
  /** 装上去：约 8 秒的演出 */
  private fit() {
    const P = this.P, [hx, hz] = HOUSE; P.g.ui.clearLines(); this.carry = true; this.pipe.visible = true; P.now('tangtuan', '冻好了！好沉，我来抱。', 1.8); P.g.ui.fade(true);
    P.play([[0.5, () => { P.place('tangtuan', [hx - 2.6, hz + 2.9], 2.2); P.place('paipai', [hx + 0.4, hz + 3], Math.PI); P.place('jiaxun', [hx - 4.2, hz + 3.6], 2); P.place('jiashuo', [hx - 3.4, hz + 4.3], 2.2); P.shot([hx - 4.4, 2.3, hz + 6.4], [hx - 2.8, 2, hz + 5.8], [hx - 0.6, 0.8, hz + 1.4], 7.6); P.send('tangtuan', [hx - 1, hz + 2.4]); P.g.ui.fade(false); }],
      [1.4, () => P.now('paipai', '往左一点……再往前一点……', 2)], [3.6, () => { this.carry = false; this.pipe.visible = false; P.snd.valve({ at: HOUSE }); P.now('paipai', '好！装上了！', 1.6); }], [5, () => { P.snd.water({ at: HOUSE }); P.arrive.wheel(4); P.now('jiashuo', '听，水咕噜咕噜地流过去了！', 2.2); }],
      [7.6, () => { P.s.mended = true; P.g.actors.tangtuan.goal = null; P.sh.gate('wheel1', true); P.goto('court'); P.setSquad(P.g.squad, 'tangtuan'); P.look(1); P.now('jiaxun', '你们看！水一流，栅门就开了！', 2.2); P.talk([['jiashuo', '咦，怎么又没水了？', 1.8], ['tangtuan', '山上的水没下来。我们上去看看。', 2.4]]); }]]);
  }
  e() {
    const P = this.P, s = P.s, near = P.dist(VAT) < P.dist(TABLE2); if (!near && P.dist(TABLE2) < 2.1) { if (!s.saw.done) sawTest(P, (i) => this.hang(i), () => { P.snd.good(); P.now('tangtuan', '加很多细木屑，冰就结实了！', 2.4); P.talk([['paipai', '木屑像小绳子，把冰拉住了。', 2.4], ['jiashuo', '那我们做一段木屑冰水管！', 2]]); }); else P.now(P.g.active, '木屑冰最结实。去倒木屑水吧。', 2.4); return true; }
    if (near && P.dist(VAT) < 1.8) { if (!s.saw.done) { P.now(P.g.active, '先弄明白，哪种冰才结实。', 2); P.err(); } else this.pour(); return true; } return false;
  }
  anim(dt: number) {
    this.snap = Math.max(0, this.snap - dt); if (this.snap <= 0) for (const b of this.bars) b.rotation.x = 0;
    if (this.carry) { const a = this.P.g.actors.tangtuan, p = this.P.local(a); this.pipe.position.set(p.x + Math.sin(a.yaw) * 0.48, p.y + 0.72, p.z + Math.cos(a.yaw) * 0.48); this.pipe.rotation.y = a.yaw; }
  }
  late() { /* 手的姿势等做美术时再调 */ }
  step(): Step { return this.P.s.saw.done ? 'pour' : 'saw'; }
  target(st: Step): XZ | null { return st === 'saw' ? [TABLE2[0], TABLE2[1] + 1.3] : [VAT[0] + 1.2, VAT[1] + 0.6]; }
  task(st: Step): Task { const P = this.P; return st === 'saw' ? { title: '什么冰不容易断？', tip: P.dist(TABLE2) < 2.1 ? '按 [E] 挂石头试试' : '走到红棚子前的长桌边' } : { title: '做一段木屑冰水管', tip: P.dist(VAT) < 1.8 && P.dist(VAT) < P.dist(TABLE2) ? '按 [E] 往模子里倒木屑水' : '走到红棚子边的水桶旁' }; }
  keys(k: [string, string][]) { const P = this.P, s = P.s; if (!s.saw.done && P.dist(TABLE2) < 2.1) k.push(['E', '做实验']); if (s.saw.done && P.dist(VAT) < 1.8 && P.dist(VAT) < P.dist(TABLE2)) k.push(['E', '倒木屑水']); }
}
