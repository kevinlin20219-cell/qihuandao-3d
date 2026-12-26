// W3：温室门口。足球滚到小喷嚏花上被喷上天 → 看准时机挠花，让球砸开高处的门闩 → 走上楼梯，水冲断楼梯，分成上下两队。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch4Play } from './chapter4_play';
import { DOOR, DOWN, DROP, FLOWER0, LATCH, OUT, STAIRS, UP, WATER, type XZ } from './ch4_layout';
import type { Part, Step } from './ch4_state';
import { Sneeze } from './ch4_sneeze';

export class Gate implements Part {
  stages: Part['stages'] = ['gate', 'flood'];
  flower: Sneeze; latch: THREE.Mesh; wave: THREE.Mesh; waveT = -1; private miss = 0; private going = false;
  constructor(private P: Ch4Play) {
    this.flower = new Sneeze(P, FLOWER0, 0.75); this.latch = P.box(LATCH[0], LATCH[1], LATCH[2], 1.5, 0.22, 0.2, 0xd8903a, 0x5a2a08); P.box(LATCH[0], LATCH[1] + 0.32, LATCH[2] - 0.15, 3.4, 0.4, 0.3, 0x6f8f86);
    this.wave = P.mesh(new THREE.BoxGeometry(1.6, 1.5, 3), P.track(new THREE.MeshStandardMaterial({ color: 0x6fb6cc, transparent: true, opacity: 0.75, roughness: 0.3 })), 0, 0, 28); P.keep(this.wave).visible = false;
  }
  private get easy() { return this.miss >= 3; }
  restore() {
    const P = this.P, s = P.s; if (s.stage !== 'gate') { this.open(); return; }
    if (s.demo) P.ball.rest(FLOWER0[0], this.flower.top - 0.1, FLOWER0[1]);
    else P.talk([['hanhan', '嗡嗡声就是从这座旧温室里传出来的。', 2.6], ['paipai', '门被藤蔓缠住了……上面那根门闩好高。', 2.6], ['oudi', '咦，那边有一朵好胖的花！', 2.2]]);
  }
  private open() { this.latch.rotation.z = 1.1; this.latch.position.x = LATCH[0] + 1; this.P.sh.gates.door.setOpen(true); }
  private demo() {
    const P = this.P, F = FLOWER0, top = this.flower.top; this.going = true; P.ball.foot(); P.now('oudi', '哎呀，我的球！', 1.6);
    P.play([[0.1, () => P.ball.kick(new THREE.Vector3(F[0], top, F[1]), 0.9, 0.5)], [1.4, () => { this.flower.burst(); P.now(null, '（阿——嚏！）', 1.6); P.ball.kick(new THREE.Vector3(1.4, 3.5, 37), 0.9, 1.2, () => P.ball.kick(new THREE.Vector3(F[0], top, F[1]), 1, 1)); }],
      [3.6, () => { P.s.demo = true; this.going = false; P.save(); P.progress(); P.ball.rest(F[0], top - 0.1, F[1]); P.now('oudi', '哇！它打喷嚏了！球飞得好高！', 2.4); P.then('tangtuan', '就差一点点，就砸到门闩了。', 2.2); P.then('beibei', '它的花心一碰就痒……鼓到最大再挠它，喷嚏才最响。', 3.2); }]]);
  }
  private flood() {
    const P = this.P; this.going = true; P.now(null, '（轰——！里面的水一下子冲了出来！）', 2.4); P.shot([3.6, 2.6, 33.8], [2.4, 3.4, 33], [-7.5, 1.6, 28], 3.4); this.waveT = 0;
    P.play([[1.3, () => { P.sh.breakStairs(); P.then('hanhan', '楼梯断了！大家抓紧！', 1.8); }], [2.4, () => P.g.ui.fade(true)], [3.2, () => {
      UP.forEach((id, i) => P.place(id, [-13.6 - (i % 2) * 1.2, 20 + i * 1.2], 0)); DOWN.forEach((id, i) => P.place(id, [DROP[0] + (i - 1) * 1.3, DROP[1] + (i % 2) * 0.9], Math.PI)); OUT.forEach((id, i) => P.place(id, [26, 1 + i * 2], -Math.PI / 2));
      this.waveT = -1; this.wave.visible = false; this.going = false; P.sh.setWater(WATER[0], true); P.goto('drain'); P.team = 'down'; P.setSquad(P.members('down'), 'beibei'); P.look(0); P.ball.foot(); P.g.ui.fade(false); P.g.ui.clearLines();
      P.talk([['jiashuo', '哥哥——！', 1.6], ['jiaxun', '你站着别动！……算了，你别怕，我看得见你。', 3], ['beibei', '我们没事，水只到小腿。墙上有出水口，不会再涨了。', 3], ['hanhan', '你们在下面，我们在上面。按 G 就能换队。', 3], ['youyou', '（玻璃外面）我和派派绕到外面去找别的门！', 2.6], ['tangtuan', '水排不出去，先看看排水口怎么了。', 2.6]]);
    }]]);
  }
  update(dt: number) {
    const P = this.P, s = P.s; if (this.going) return;
    if (s.stage === 'flood') { const p = P.local(); if (p.x < -7.2 && p.z > STAIRS[2] - 0.5 && p.z < STAIRS[3] + 0.5) this.flood(); return; }
    if (!s.demo) { if (P.dist(FLOWER0) < 4.6 || P.dist(DOOR) < 2.6) this.demo(); return; }
    this.flower.tick(dt, this.easy); if (P.dist(FLOWER0) < 2.8 && !P.ball.busy) P.bar(...this.flower.label(this.easy)); else P.bar(null, 0);
  }
  e() { const P = this.P; if (P.s.stage === 'gate' && P.dist(DOOR) < 2.4) { P.now(P.g.active, '门闩在上面，跳起来也够不着。', 2); P.err(); return true; } return false; }
  q() { const P = this.P; if (P.s.stage !== 'gate' || !P.s.demo || P.g.active !== 'oudi') return false; P.now('oudi', '球在花上呢！让花把它喷上去，比我踢得还高！', 2.4); return true; }
  f() {
    const P = this.P, F = FLOWER0; if (P.s.stage !== 'gate' || !P.s.demo || P.ball.busy) return P.s.stage === 'gate'; if (P.dist(F) > 2.8) { P.now(P.g.active, '走到花旁边，才挠得到它。', 1.8); return true; }
    const r = this.flower.judge(this.easy), back = () => P.ball.rest(F[0], this.flower.top - 0.1, F[1]);
    if (r !== 'ok') { this.miss++; P.err(); this.flower.burst(0.3); P.ball.kick(new THREE.Vector3(F[0], this.flower.top, F[1]), 0.7, 0.8, back); P.now('oudi', this.miss === 3 ? '我看懂了，它鼓得慢一点了。再来！' : r === 'early' ? '早了一点，它还没鼓够。' : '晚了一点，喷嚏已经打完了。', 2); return true; }
    this.flower.burst(); P.bar(null, 0); P.now(null, '（阿————嚏！！）', 1.4); P.ball.kick(new THREE.Vector3(...LATCH), 0.8, 1.6, () => { this.open(); P.ball.foot(); P.goto('flood'); P.now('oudi', '砸中啦！门开了！', 2); P.then('hanhan', '里面好吵……是机器的声音。我们上楼梯看看。', 2.8); P.then('paipai', '我和佑佑先看着门口，你们小心。', 2.4); }); return true;
  }
  anim(dt: number, t: number) {
    this.flower.anim(dt, this.easy); if (this.waveT >= 0) { this.waveT += dt; this.wave.visible = true; this.wave.position.set(-12 + this.waveT * 5, 2.2 - this.waveT * 0.8 + Math.sin(t * 20) * 0.05, 28); }
  }
  step(): Step { const s = this.P.s; return s.stage === 'flood' ? 'hall' : s.demo ? 'sneeze' : 'door'; }
  target(st: Step): XZ | null { return st === 'hall' ? [-6, 28] : FLOWER0; }
  fNow() { return this.flower.now(this.easy); }
  task(st: Step): Task { const P = this.P; return st === 'hall' ? { title: '进温室看看', tip: '走进大门，上左边的楼梯' } : { title: '打开温室的门', tip: st === 'door' ? '门开不了，去看看粉色的大花' : P.dist(FLOWER0) < 2.8 ? '花鼓到最大，按 [F] 挠它' : '走到粉色的大花旁边' }; }
  keys(k: [string, string][]) { const P = this.P; if (P.s.stage !== 'gate') return; if (P.s.demo && P.dist(FLOWER0) < 2.8) k.push(['F', '挠花']); else if (P.dist(DOOR) < 2.4) k.push(['E', '看看门闩']); }
}
