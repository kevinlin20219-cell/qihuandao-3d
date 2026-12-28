// T4 前半：木屋营地。八个人走上云层 → 佑佑第一个冲过去推门，发现旧水路图 → 汤团拿到推理本 → 涵涵把喊口令交给甲寻，四个人出发。
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { ALL, BOOK, BOOK_ST, DEER, HOME, HOME_AT, WHEEL, floorY, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import * as THREE from 'three';

export class Arrive implements Part {
  stages: Part['stages'] = ['arrive']; private t = 0; private rim = new THREE.Group(); private book: THREE.Mesh; private spin = 0; private kick = 0; deer = new THREE.Group(); private joked = false; private head: THREE.Mesh | null = null;
  constructor(private P: Ch6Play) {
    const [x, z] = WHEEL, wood = 0x7a5a40; P.root.add(this.rim); this.rim.position.set(x, 1.35, z); for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, o = P.box(0, Math.sin(a) * 1.05, Math.cos(a) * 1.05, 0.7, 0.1, 0.42, wood, 0, this.rim); o.rotation.x = -a; const s = P.box(0, Math.sin(a) * 0.5, Math.cos(a) * 0.5, 0.09, 0.09, 1.05, wood, 0, this.rim); s.rotation.x = -a; } P.merge(this.rim); for (const s of [-1, 1]) P.still(P.box(x + s * 0.5, 0.7, z, 0.14, 1.4, 0.3, 0x5a4334)); P.col(x, 1, z, 1.2, 2.2, 2.4);
    for (let i = 0; i < 7; i++) P.still(P.mesh(new THREE.ConeGeometry(0.07, 0.5 + (i % 3) * 0.18, 6), P.std(0xcfeaf8), x - 0.3 + (i % 2) * 0.6, 0.62 - (i % 3) * 0.05, z - 0.9 + i * 0.3)).rotation.x = Math.PI;
    this.book = P.box(BOOK[0] + 0.05, 1.05, BOOK[1], 0.08, 0.42, 0.32, 0x2f6f96); P.still(P.box(BOOK[0], 0.82, BOOK[1], 0.26, 0.06, 0.5, wood));
    // 驯鹿：先用简单形状
    const d = this.deer; P.root.add(d); const fur = 0x9a7354, legs = 0x6b4c3a; P.box(0, 0.92, 0, 0.5, 0.5, 1.15, fur, 0, d); for (const [a, b] of [[-0.17, 0.42], [0.17, 0.42], [-0.17, -0.42], [0.17, -0.42]]) P.box(a, 0.36, b, 0.11, 0.72, 0.11, legs, 0, d); P.box(0, 1.25, 0.6, 0.24, 0.62, 0.26, 0xd9c7b0, 0, d).rotation.x = 0.35; P.box(0, 1.6, 0.86, 0.24, 0.24, 0.46, fur, 0, d); P.box(0, 1.55, 1.1, 0.13, 0.12, 0.08, 0x3a2a22, 0, d); for (const s of [-1, 1]) { const a = P.box(s * 0.2, 1.98, 0.72, 0.05, 0.62, 0.05, 0xe4d3b8, 0, d); a.rotation.z = -s * 0.4; const b = P.box(s * 0.4, 2.12, 0.78, 0.05, 0.34, 0.05, 0xe4d3b8, 0, d); b.rotation.z = -s * 1.1; } P.box(0, 1.16, -0.02, 0.56, 0.07, 0.5, 0xc0392b, 0, d); P.merge(d); this.home();
  }
  home() { this.deer.position.set(DEER[0], floorY(...DEER), DEER[1]); this.deer.rotation.set(0, 2.4, 0); }
  restore() {
    const P = this.P, s = P.s; this.book.visible = !s.book; this.home(); if (s.stage !== 'arrive') return;
    if (!s.met) P.talk([['hanhan', '我们走到云上面来了！', 2.2], ['paipai', '是一座雪山。好安静啊。', 2.2], ['oudi', '那边有一间红房子！', 2]]);
  }
  /** 水车转起来几圈 */
  wheel(sec: number) { this.kick = sec; }
  update(dt: number) {
    const P = this.P, s = P.s, p = P.local();
    if (!s.met) { if (p.z < 45.6 && !P.busy) this.meet(); else if (!P.busy && (this.t -= dt) <= 0) { this.t = 0.4; HOME.forEach((id, i) => P.send(id, [Math.max(-9, Math.min(9, p.x + (i % 2 ? 1.7 : -1.7) * (1 + (i >> 1) * 0.5))), Math.min(49.3, p.z + 0.3 + (i >> 1) * 1.1)])); } return; }
    if (s.book && p.z < 35.3 && !P.busy) { P.goto('tracks'); P.now('paipai', '你们看，走过的地方都有脚印。', 2.4); P.talk([['paipai', '汤团的脚印，踩在我的上面。', 2.4], ['tangtuan', '在上面的，就是后来的。', 2.2]]); }
  }
  private meet() {
    const P = this.P; P.g.ui.clearLines(); P.send('youyou', [-3.6, 43]); P.shot([2.4, 2.6, 48.4], [1.2, 2.1, 46.4], [-4.6, 1.2, 42.4], 6.2);
    P.play([[0.2, () => P.now('youyou', '我先去看看！', 1.6)], [1.7, () => P.now('tangtuan', '佑佑，等等我们！', 1.6)], [3.3, () => P.now('youyou', '炉火和灯都亮着，可是没有人！', 2)], [5.4, () => P.now('youyou', '墙上有一张旧水路图，我收好了。', 2.4)],
      [6.4, () => { P.s.met = true; P.save(); P.progress(); for (const id of ALL) P.g.actors[id].goal = null; HOME.forEach((id, i) => P.send(id, HOME_AT[i])); P.look(0.9); P.talk([['beibei', '小苗又冷又渴，叶子垂下来了。', 2.4], ['beibei', '用我的围巾包着它。', 2], ['jiashuo', '水车冻住了，一滴水也没有。', 2.4], ['hanhan', '墙边还有一本空白的本子。', 2.2]]); }]]);
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (!s.met || s.book || P.dist(BOOK_ST) > 1.7) return false;
    if (w !== 'tangtuan') { P.now(w, '一本空白的本子……让汤团来看看。', 2.2); P.err(); return true; }
    P.g.leader.pickUp(this.book, { stay: true }); /* 书靠在柴棚里面的墙上，人别走进柴堆 */ s.book = true; this.book.visible = false; P.snd.good(); P.save(); P.bag(); P.sh.gate('yard', true); P.now('tangtuan', '封面写着「推理本」？我只会推东西。', 2.4);
    P.talk([['hanhan', '你推东西，都先想好往哪边推。', 2.6], ['hanhan', '想事情也一样。这本给你！', 2.2], ['hanhan', '我和佑佑、北北、欧弟守着小苗。', 2.6], ['oudi', '我来守铜喇叭！有事就喊一声！', 2.4], ['jiashuo', '哥哥，先把游戏机收起来！', 2], ['jiaxun', '知道啦，这关快过了。', 1.8], ['hanhan', '甲寻，你最会看路，口令你来喊。', 2.8], ['jiaxun', '……我？', 1.6], ['tangtuan', '走，去看看水去哪儿了！', 2.2]]); return true;
  }
  /** 别的阶段里，走到水车、驯鹿旁边按 E */
  free() {
    const P = this.P, w = P.g.active; if (P.dist(WHEEL) < 2.4) { if (w === 'tangtuan' && !this.joked) { this.joked = true; P.now('tangtuan', '嘿——推不动，冻得好紧！', 2); P.talk([['jiashuo', '哥哥说，要用推理！', 2], ['tangtuan', '我在推啊。', 1.4], ['jiaxun', '是推理，不是推力！', 2]]); } else P.now(w, '水车冻住了，转不动。', 1.8); return true; }
    if (P.dist(DEER) < 2.2 && this.deer.visible && P.s.stage !== 'sled' && !P.past('sled')) { P.now(w, '驯鹿的鼻子暖暖的。', 1.8); P.snd.bells(); return true; } return false;
  }
  anim(dt: number) { this.kick = Math.max(0, this.kick - dt); this.spin += ((this.kick > 0 ? 1.4 : 0) - this.spin) * Math.min(1, dt * 1.2); this.rim.rotation.x -= this.spin * dt; void this.head; }
  step(): Step { const s = this.P.s; return !s.met ? 'walk' : !s.book ? 'book' : 'go'; }
  target(st: Step): XZ | null { return st === 'walk' ? [-1, 44] : st === 'book' ? BOOK_ST : [0, 34.6]; }
  task(st: Step): Task { const P = this.P; return st === 'walk' ? { title: '去红房子看看', tip: '往红房子走' } : st === 'book' ? { title: '看看墙边的本子', tip: P.next('tangtuan', P.dist(BOOK_ST) < 1.7 ? '按 [E] 拿起本子' : '走到红房子的墙边') } : { title: '水去哪儿了？', tip: '往雪地里走' }; }
  keys(k: [string, string][]) { const P = this.P; if (P.s.met && !P.s.book && P.dist(BOOK_ST) < 1.7) k.push(['E', '拿本子']); }
}
