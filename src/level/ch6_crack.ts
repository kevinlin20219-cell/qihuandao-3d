// T5：裂开的水管。派派看清线索 → 汤团一个个排除（踩坏、压坏、冻裂）→ 实验一：水结冰会变大。「不是它弄坏的，先别怪它。」
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { PIPE, TABLE1, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { PIC, pickPanel } from './ch6_reason';
import { freezeTest } from './ch6_tests';

export class Crack implements Part {
  stages: Part['stages'] = ['crack']; private jars: THREE.Group[] = []; private ice: THREE.Mesh[] = []; private pop = 0;
  constructor(private P: Ch6Play) {
    const [x, z] = PIPE, m = P.std(0x6f8390); for (const s of [-1, 1]) { const o = P.still(P.mesh(new THREE.CylinderGeometry(0.24, 0.24, 1.5, 14), m, x + s * 0.98, 0.3, z)); o.rotation.z = Math.PI / 2; } P.col(x, 0.4, z, 3.6, 0.9, 0.5);
    // 裂口往外翻：几片铁皮朝外，中间鼓出冰
    for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2; for (const s of [-1, 1]) { const o = P.still(P.box(x + s * 0.24, 0.3 + Math.sin(a) * 0.34, z + Math.cos(a) * 0.34, 0.24, 0.03, 0.16, 0x59707e)); o.rotation.set(-a + Math.PI / 2, 0, s * 0.5); } } const ice = P.still(P.mesh(new THREE.IcosahedronGeometry(0.3, 1), P.std(0xcfeaf8), x, 0.32, z)); ice.scale.set(0.9, 1, 1);
    const [a, b] = TABLE1; P.still(P.box(a, 0.72, b, 1.9, 0.08, 0.8, 0x8a6446)); for (const [p, q] of [[-0.85, -0.3], [0.85, -0.3], [-0.85, 0.3], [0.85, 0.3]]) P.still(P.box(a + p, 0.36, b + q, 0.09, 0.72, 0.09, 0x6b4c3a)); P.col(a, 0.5, b, 1.9, 1.2, 0.8);
    const glass = P.track(new THREE.MeshStandardMaterial({ color: 0xdff1f8, transparent: true, opacity: 0.42, roughness: 0.2 })); for (let i = 0; i < 3; i++) { const g = new THREE.Group(); g.position.set(a - 0.55 + i * 0.55, 0.76, b); P.root.add(g); P.mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.32, 14), glass, 0, 0.16, 0, g); P.mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.08, 10), P.std(0xb98324), 0, 0.37, 0, g); const h = [0.3, 0.2, 0.001][i], w = P.mesh(new THREE.CylinderGeometry(0.115, 0.115, h, 14), P.std(0x7cc3e0), 0, h / 2 + 0.01, 0, g); w.visible = i < 2; this.ice.push(w); this.jars.push(g); }
  }
  restore() { /* 都是固定的 */ }
  update() { /* 只等按键 */ }
  private freeze(i: number) { const P = this.P, w = this.ice[i]; if (i < 2) { (w.material as THREE.MeshStandardMaterial).color.setHex(0xdaf0fa); w.scale.y = 1.12; } if (i === 0) { P.snd.crack({ at: TABLE1 }); this.pop = 0.6; } else P.snd.tick(); }
  private think() {
    const P = this.P, s = P.s; pickPanel(P, { name: '推理本：谁弄坏了水管', ask: '把对不上的划掉。', clues: ['水管旁边的雪上，没有大圆坑。', '裂口往外翻，没有往里凹。', '裂口里面，还鼓着一块冰。'], tried: s.why, right: 2, opts: [{ svg: PIC.foot, name: '大家伙踩坏的' }, { svg: PIC.snow, name: '雪压坏的' }, { svg: PIC.ice, name: '里面的水冻裂的' }], bad: { 0: [0, '它没有走到这边来。'], 1: [1, '要是压坏的，裂口会往里凹。'] },
      done: () => { s.whyOk = true; P.save(); P.now('tangtuan', '只剩下「里面的水冻裂的」。', 2); P.talk([['jiaxun', '水那么软，怎么弄得裂铁管？', 2.4], ['tangtuan', '桌上有三个瓶子，试一试。', 2.2]]); } });
  }
  private after() { const P = this.P; P.goto('windows'); P.snd.good(); P.now('tangtuan', '水管里也装满水，和裂开的瓶子一样。', 2.8); P.talk([['tangtuan', '水结成冰会变大，就把水管撑裂了。', 2.8], ['tangtuan', '不是它弄坏的。先别怪它。', 2.2], ['jiaxun', '……好吧，算我说早了。', 2], ['jiashuo', '那我们把水管补好！', 1.8], ['paipai', '坏掉的水管，一直通到石头房子里。', 2.6], ['paipai', '要先知道它怎么拐弯，才能补。', 2.6], ['paipai', '房子上有三扇小冰窗。我去看看。', 2.6]]); }
  q() {
    const P = this.P, s = P.s, w = P.g.active; if (!s.clue && P.dist(PIPE) < 2.7) { if (w !== 'paipai') { P.now(w, '裂得好厉害。让派派仔细看看。', 2.2); P.err(); return true; } s.clue = true; P.save(); P.progress(); P.snd.good(); P.g.leader.faceTo(P.W(...PIPE)); P.g.leader.lookT = 7.6; P.shot([PIPE[0] + 1.3, 1.9, PIPE[1] - 2.3], [PIPE[0] + 0.7, 1.4, PIPE[1] - 1.7], [PIPE[0], 0.35, PIPE[1]], 8); P.play([[0.3, () => P.now('paipai', '放大镜里看，裂口是往外翻的。', 2.6)], [3, () => P.now('paipai', '裂口里面，还鼓着一块冰。', 2.2)], [5.4, () => P.now('paipai', '旁边的雪很平，没有大圆坑。', 2.4)], [8, () => P.then('tangtuan', '线索够了，我来想一想。', 2.2)]]); return true; }
    if (w === 'tangtuan' && !s.whyOk) { if (s.clue) this.think(); else { P.now(w, '先让派派看看裂开的水管。', 2.2); P.err(); } return true; } return false;
  }
  e() {
    const P = this.P, s = P.s; if (P.dist(TABLE1) < 2) { if (!s.whyOk) P.now(P.g.active, '三个一样的瓶子。先看看水管吧。', 2.2); else if (!s.freeze.done) freezeTest(P, (i) => this.freeze(i), () => this.after()); return true; }
    return !s.clue && P.dist(PIPE) < 2.7 ? this.q() : false;
  }
  anim(dt: number) { if (this.pop > 0) { this.pop -= dt; this.jars[0].rotation.z = Math.sin(this.pop * 60) * 0.08 * this.pop; } }
  step(): Step { const s = this.P.s; return !s.clue ? 'spot' : !s.whyOk ? 'why' : 'freeze'; }
  target(st: Step): XZ | null { return st === 'spot' ? [PIPE[0], PIPE[1] + 1.4] : st === 'freeze' ? [TABLE1[0], TABLE1[1] + 1.2] : null; }
  task(st: Step): Task { const P = this.P; return st === 'spot' ? { title: '裂开的水管', tip: P.next('paipai', P.dist(PIPE) < 2.7 ? '按 [Q] 仔细看' : '走到裂开的水管旁边') } : st === 'why' ? { title: '谁弄坏了水管？', tip: P.next('tangtuan', '按 [Q] 打开推理本') } : { title: '水能弄裂铁管吗？', tip: P.dist(TABLE1) < 2 ? '按 [E] 冻一冻瓶子' : '走到摆瓶子的桌边' }; }
  keys(k: [string, string][]) { const P = this.P, s = P.s, w = P.g.active; if (!s.clue && w === 'paipai' && P.dist(PIPE) < 2.7) k.push(['Q', '仔细看']); if (s.clue && !s.whyOk && w === 'tangtuan') k.push(['Q', '想一想']); if (s.whyOk && !s.freeze.done && P.dist(TABLE1) < 2) k.push(['E', '做实验']); }
}
