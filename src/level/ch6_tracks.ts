// T4 后半：雪地里的三种印子（雪橇线、大圆坑、驯鹿蹄印）。派派按 Q 看清两处交叉 → 汤团按 Q 打开推理本，排出先后。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { CROSS, HOOF, PITS, SLED_LINE, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { orderPanel, PIC } from './ch6_reason';

export class Tracks implements Part {
  stages: Part['stages'] = ['tracks']; private rings: THREE.Mesh[] = [];
  constructor(private P: Ch6Play) {
    const flat = (g: THREE.BufferGeometry) => { g.rotateX(-Math.PI / 2); return g; }, pit = flat(new THREE.CircleGeometry(0.72, 20)), inner = flat(new THREE.CircleGeometry(0.55, 20)), rim = flat(new THREE.RingGeometry(0.7, 0.95, 20)), M1 = P.std(0x9db6cc), M2 = P.std(0x7f9cb6), M3 = P.std(0xffffff);
    // 雪橇线在最下面，大圆坑压在上面，蹄印踩在坑里
    { const { a, b } = SLED_LINE, L = Math.hypot(b[0] - a[0], b[1] - a[1]), r = Math.atan2(b[0] - a[0], b[1] - a[1]), n = [Math.cos(r), -Math.sin(r)]; for (const s of [-0.28, 0.28]) { const o = P.still(P.box((a[0] + b[0]) / 2 + n[0] * s, 0.006, (a[1] + b[1]) / 2 + n[1] * s, 0.1, 0.02, L, 0x8fa9c0)); o.rotation.y = r; } }
    const at = (i: number): XZ => { const u = i / (PITS.n - 1); return [PITS.a[0] + (PITS.b[0] - PITS.a[0]) * u, PITS.a[1] + (PITS.b[1] - PITS.a[1]) * u]; };
    for (let i = 0; i < PITS.n; i++) { const [x, z] = at(i); P.still(P.mesh(pit, M1, x, 0.022, z)); P.still(P.mesh(inner, M2, x, 0.026, z)); P.still(P.mesh(rim, M3, x, 0.03, z)); } for (const [x, z] of CROSS) { P.still(P.mesh(pit, M1, x, 0.023, z)); P.still(P.mesh(inner, M2, x, 0.027, z)); P.still(P.mesh(rim, M3, x, 0.031, z)); }
    { const { a, b } = HOOF, n = 22, r = Math.atan2(b[0] - a[0], b[1] - a[1]), g = flat(new THREE.CircleGeometry(0.075, 8)); g.scale(0.62, 1, 1.35); const m = P.std(0x6b5340); for (let i = 0; i < n; i++) { const u = i / (n - 1), s = i % 2 ? 0.13 : -0.13, x = a[0] + (b[0] - a[0]) * u + Math.cos(r) * s, z = a[1] + (b[1] - a[1]) * u - Math.sin(r) * s; for (const k of [-0.055, 0.055]) { const o = P.still(P.mesh(g, m, x + Math.cos(r) * k, 0.036, z - Math.sin(r) * k)); o.rotation.y = r; } } const [cx, cz] = CROSS[1]; for (const k of [-0.055, 0.055]) { const o = P.still(P.mesh(g, m, cx + Math.cos(r) * k, 0.036, cz - Math.sin(r) * k)); o.rotation.y = r; } }
    const rg = flat(new THREE.RingGeometry(1.15, 1.32, 32)); for (const [x, z] of CROSS) { const o = P.mesh(rg, P.glow(0xff9020, 0.8), x, 0.05, z); o.visible = false; this.rings.push(o); }
  }
  restore() { /* 印子一直在 */ }
  update() { /* 只等按键 */ }
  private near() { return CROSS.findIndex((c) => this.P.dist(c) < 2.6); }
  private look(i: number) {
    const P = this.P, s = P.s, [x, z] = CROSS[i]; if (!s.cross.includes(i)) s.cross.push(i); P.snd.good(); P.save(); P.progress(); P.shot([x + 0.6, 2.2, z + 2.5], [x + 0.2, 2, z + 1.7], [x, 0, z], 3.4); P.play([[0.3, () => P.now('paipai', i === 0 ? '大圆坑把雪橇线压断了。' : '驯鹿的蹄印，踩在大圆坑里面。', 2.6)], [3.3, () => {
      if (s.cross.length === 2) P.talk([['jiashuo', '这个坑，比我还大！', 1.8], ['tangtuan', '我有点想明白了。让我排一排。', 2.4]]); else P.then('paipai', '那边还有一处叠在一起的。', 2.2);
    }]]);
  }
  private think() {
    const P = this.P; orderPanel(P, { name: '推理本：谁先谁后', ask: '踩在上面的，是后来的。谁先来，谁后来？', clues: ['大圆坑把雪橇线压断了。', '驯鹿的蹄印，踩在大圆坑里面。'], cards: [{ svg: PIC.pits, name: '大圆坑' }, { svg: PIC.hoof, name: '驯鹿' }, { svg: PIC.sled, name: '雪橇' }], slots: ['最先', '然后', '最后'], right: [2, 0, 1],
      why: (p) => (p.indexOf(0) < p.indexOf(2) ? '大圆坑压断了雪橇线，雪橇要更早。' : '蹄印踩在坑里面，驯鹿要更晚。'), done: () => {
        P.goto('crack'); P.now('tangtuan', '雪橇先来，然后是大圆坑，最后是驯鹿。', 3); P.talk([['jiashuo', '大圆坑只有往上走的，没有回来的。', 2.8], ['tangtuan', '有个又大又重的家伙上去了。', 2.4], ['tangtuan', '它还没下来。', 1.6], ['jiaxun', '水一定是它锁的！', 1.8], ['tangtuan', '可能是。可是，为什么？', 2.2], ['paipai', '那边有一段水管裂开了。', 2.2]]);
      } });
  }
  q() {
    const P = this.P, s = P.s, w = P.g.active, i = this.near(); if (w === 'paipai' && i >= 0) { this.look(i); return true; }
    if (w === 'tangtuan') { if (s.cross.length === 2) this.think(); else { P.now('tangtuan', '线索还不够。让派派再看看脚印。', 2.4); P.err(); } return true; }
    if (i >= 0) { P.now(w, '两种印子叠在一起了。派派看得清！', 2.4); P.err(); return true; } return false;
  }
  e() { return this.near() >= 0 && this.P.s.cross.length < 2 ? this.q() : false; }
  anim(_dt: number, t: number) { const P = this.P, on = P.s.stage === 'tracks'; this.rings.forEach((r, i) => { r.visible = on && !P.s.cross.includes(i); r.scale.setScalar(1 + Math.sin(t * 3) * 0.05); }); }
  step(): Step { return this.P.s.cross.length < 2 ? 'cross' : 'order'; }
  target(st: Step): XZ | null { const s = this.P.s; return st === 'cross' ? CROSS[s.cross.includes(0) ? 1 : 0] : null; }
  task(st: Step): Task { const P = this.P, s = P.s; return st === 'cross' ? { title: '雪地里的怪印子', tip: P.next('paipai', this.near() >= 0 ? '按 [Q] 仔细看' : '走到发光的圈里'), list: [{ done: s.cross.includes(0), who: 'paipai', text: '雪橇线和大圆坑' }, { done: s.cross.includes(1), who: 'paipai', text: '大圆坑和蹄印' }] } : { title: '谁先来，谁后来？', tip: P.next('tangtuan', '按 [Q] 打开推理本') }; }
  keys(k: [string, string][]) { const P = this.P, w = P.g.active; if (w === 'paipai' && this.near() >= 0) k.push(['Q', '仔细看']); if (w === 'tangtuan' && P.s.cross.length === 2) k.push(['Q', '想一想']); }
}
