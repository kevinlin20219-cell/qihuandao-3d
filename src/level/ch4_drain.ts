// W4：排水口。下面：甲溯钻到花台底下清落叶、捡刷头；上面：汤团抽出长铁管，从护栏缺口递下去。两样合成疏通刷，捅开排水口。先做哪边都行。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { BED, BED_IN, BED_Y, CATCH, DRAIN, GAP, HEAD, PILES, RACK, UP_Y, WATER, type XZ } from './ch4_layout';
import type { Part, Step, Team } from './ch4_state';

export class Drain implements Part {
  stages: Part['stages'] = ['drain'];
  slab: THREE.MeshStandardMaterial; bush: THREE.MeshStandardMaterial; piles: THREE.Group[]; head: THREE.Group; rack: THREE.Group; pipe: THREE.Mesh; brush: THREE.Group; private lift = 0; private poke = 0;
  constructor(private P: Ch4Play) {
    const [x0, x1, z0, z1] = BED, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, w = x1 - x0, d = z1 - z0;
    this.slab = P.track(new THREE.MeshStandardMaterial({ color: 0x9a7a52, roughness: 0.95, transparent: true })); P.keep(P.mesh(new THREE.BoxGeometry(w, 0.4, d), this.slab, cx, BED_Y + 0.2, cz)); P.col(cx, BED_Y + 0.5, cz, w, 1, d, false);
    for (const [x, z] of [[x0 + 0.15, z0 + 0.15], [x1 - 0.15, z0 + 0.15], [x0 + 0.15, z1 - 0.15], [x1 - 0.15, z1 - 0.15]]) { P.box(x, BED_Y / 2, z, 0.3, BED_Y, 0.3, 0x7a5a38); P.col(x, BED_Y / 2, z, 0.3, BED_Y, 0.3, false); }
    this.bush = P.track(new THREE.MeshStandardMaterial({ color: 0x4c8a3f, roughness: 0.95, transparent: true })); const bg = new THREE.ConeGeometry(0.4, 0.7, 6); for (let i = 0; i < 9; i++) P.keep(P.mesh(bg, this.bush, x0 + 0.7 + (i % 3) * 2, BED_Y + 0.7, z0 + 0.8 + Math.floor(i / 3) * 1.4));
    const lm = P.std(0xa8682a, 0x3a1c08), lg = new THREE.IcosahedronGeometry(0.2, 0); this.piles = PILES.map(([x, z], k) => { const g = new THREE.Group(); g.position.set(x, 0, z); P.root.add(g); for (let i = 0; i < 9; i++) { const a = i * 2.3 + k, o = P.mesh(lg, lm, Math.cos(a) * 0.12 * (i % 4), 0.12 + (i % 3) * 0.12, Math.sin(a) * 0.12 * (i % 4), g); o.scale.set(1.3, 0.4, 0.9); o.rotation.set(a, a * 2, 0); } return g; });
    this.head = new THREE.Group(); this.head.position.set(HEAD[0], 0.35, HEAD[1]); P.root.add(this.head); P.box(0, 0, 0, 0.34, 0.1, 0.14, 0x8a5f38, 0, this.head); P.box(0, -0.1, 0, 0.3, 0.12, 0.12, 0xf0c040, 0x8a5a08, this.head);
    // 上面：倒下的铁架子、长铁管
    this.rack = new THREE.Group(); this.rack.position.set(RACK[0], UP_Y, RACK[1]); P.root.add(this.rack); for (const s of [-1, 1]) P.box(0, 0.45, s * 0.9, 1.3, 0.08, 0.08, 0x6b7378, 0, this.rack); for (const y of [0.2, 0.55, 0.9]) P.box(0, y, 0, 0.08, 0.06, 1.9, 0x6b7378, 0, this.rack); P.col(RACK[0] - 0.3, UP_Y + 0.5, RACK[1], 0.8, 1, 1.9, false);
    this.pipe = P.mesh(new THREE.CylinderGeometry(0.05, 0.05, 3.2, 8), P.std(0xc8d0d4, 0x3a4a50), 0, 0, 0);
    P.box(GAP[0] + 0.5, UP_Y + 0.95, GAP[1], 0.14, 0.14, 1.1, 0xf0c040, 0x6a4a08); P.box(CATCH[0], 0.02, CATCH[1], 1, 0.04, 1, 0xf0c040, 0x6a4a08);
    // 排水口
    P.mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.06, 20), P.std(0x3a4248), DRAIN[0], 0.03, DRAIN[1]); for (let i = -2; i <= 2; i++) P.box(DRAIN[0] + i * 0.24, 0.08, DRAIN[1], 0.06, 0.05, 1.3, 0x8a949a);
    this.brush = new THREE.Group(); P.root.add(this.brush); P.mesh(new THREE.CylinderGeometry(0.05, 0.05, 3, 8), P.std(0xc8d0d4, 0x3a4a50), 0, 1.6, 0, this.brush); P.box(0, 0.08, 0, 0.4, 0.2, 0.2, 0xf0c040, 0x6a4a08, this.brush); this.brush.visible = false;
  }
  private get leavesDone() { return this.P.s.piles.length >= PILES.length; }
  private get tool() { return this.P.s.head && this.P.s.pipe === 3; }
  restore() { /* 都从存档里照着画，见 anim */ }
  private made() { const P = this.P; if (!this.tool) return; P.g.ui.toast('长刷子做好了！', 3); P.then('beibei', '刷头绑到铁管上……成了一把长长的刷子！', 2.8); }
  update(dt: number) {
    const P = this.P, g = P.g, s = P.s, [x0, x1, z0, z1] = BED;
    // 花台底下只有甲溯进得去：别人被挤进来就轻轻推出去
    for (const id of ['beibei', 'oudi'] as CharId[]) { const a = g.actors[id], p = P.local(a); if (p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1) { const out: XZ[] = [[x0 - 0.35, p.z], [x1 + 0.35, p.z], [p.x, z0 - 0.35], [p.x, z1 + 0.35]]; out.sort((a, b) => Math.hypot(a[0] - p.x, a[1] - p.z) - Math.hypot(b[0] - p.x, b[1] - p.z)); P.place(id, out[0], a.yaw); if (id === g.active) P.then(id, '太矮了，我钻不进去……', 1.8, 'low_' + id); } }
    if (s.pipe === 0) { const on = P.team === 'up' && P.dist(RACK) < 2 && g.active === 'tangtuan' && g.input.down('KeyE'); this.lift = Math.max(0, this.lift + (on ? dt : -dt * 0.6)); P.bar(this.lift > 0 ? (on ? '汤团在抬铁架子' : '按住，继续抬') : null, this.lift / 1.6, 'tangtuan', 'E', this.lift > 0 && !on); if (this.lift >= 1.6) { this.lift = 0; P.bar(null, 0); s.pipe = 1; P.bag(); P.save(); P.progress(); P.now('tangtuan', '抽出来了！好长的一根铁管。', 2.2); P.then('jiaxun', '那边护栏有个缺口，从那里递下去。', 2.4); } }
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active, small = w === 'jiashuo', pile = small ? PILES.findIndex((p, i) => !s.piles.includes(i) && P.dist(p) < 1.15) : -1;
    if (pile >= 0) { P.g.leader.pickUp(this.piles[pile], { hands: 2, toss: true }); s.piles.push(pile); P.save(); P.progress(); const n = PILES.length - s.piles.length; P.now('jiashuo', n ? `扒拉扒拉……还有 ${n} 堆！` : '落叶清完啦！', 1.6); if (!n) P.then('jiashuo', '咦，里面还有个黄黄的东西。', 1.8); return true; }
    if (small && !s.head && P.dist(HEAD) < 1.1) { P.g.leader.pickUp(this.head); s.head = true; P.bag(); P.save(); P.progress(); P.now('jiashuo', '是个刷子头！', 1.8); this.made(); return true; }
    if (P.dist(DRAIN) < 1.9) return this.jab();
    if (P.dist(BED_IN) < 1.6 && !(this.leavesDone && s.head)) { if (w === 'jiashuo') P.now('jiashuo', '我钻得进去！走进去就行。', 1.8); else { P.now(w, '花台底下好矮，我钻不进去。', 2); P.err(); } return true; }
    if (P.dist(RACK) < 2 && s.pipe === 0) { if (w !== 'tangtuan') { P.now(w, '铁架子好重，我抬不动……', 1.8); P.err(); } else P.then('tangtuan', '按住 E，我把架子抬起来！', 1.6, 'lift'); return true; }
    if (P.dist(GAP) < 1.5 && s.pipe === 1) { s.pipe = 2; P.bag(); P.save(); P.progress(); P.now(w, '铁管放下去了！下面的接一下！', 2.2); P.then('hanhan', '按 G 换到下面，在黄格子那里接住。', 2.6); return true; }
    if (P.dist(GAP) < 1.5 && s.pipe === 0) { P.now(w, '护栏断了一截，刚好能递东西下去。', 2.2); return true; }
    if (P.dist(CATCH) < 1.6) { if (s.pipe === 2) { P.g.leader.pickUp(this.pipe, { hands: 2, max: 1.6 }); s.pipe = 3; P.bag(); P.save(); P.progress(); P.now(w, '接住啦！', 1.6); this.made(); } else P.now(w, '上面有个缺口。要是能递点什么下来……', 2.4); return true; }
    return false;
  }
  private jab() {
    const P = this.P, s = P.s, w = P.g.active;
    if (!this.tool) { P.now(w, this.leavesDone ? '里面还有一团硬泥，手够不到。' : '堵住了。落叶是从花台底下漂来的。', 2.4); P.then('beibei', '要一根长长的东西，前面还要有刷子。', 2.4, 'need_tool'); P.err(); return true; }
    if (!this.leavesDone) { P.now(w, '花台底下还有落叶，会再堵上的。先清干净。', 2.4); P.err(); return true; }
    if (this.poke > 0) return true; s.pokes++; this.poke = 0.45; P.progress(); P.now(w, ['嘿——', '再来——', '通了！！'][Math.min(2, s.pokes - 1)], 1.2);
    if (s.pokes >= 3) { P.sh.setWater(WATER[1]); P.goto('level'); P.bag(); P.then('jiashuo', '水在往下流！咕噜咕噜！', 2); P.then('oudi', '……咦，怎么又不流了？', 2.2); P.then('jiaxun', '外面那个水池，水面和你们脚下的一样高。', 3.2); P.then('beibei', '通了为什么不流呢？桌上有两个水罐，试试看。', 3.2); } return true;
  }
  anim(dt: number) {
    const P = this.P, s = P.s, past = P.past('drain'), j = P.g.actors.jiashuo, p = P.local(j), [x0, x1, z0, z1] = BED, c = (window as any).__qhd?.camera?.position as THREE.Vector3 | undefined, O = P.sh.world(0, 0, 0), inBed = !!c && c.x - O.x > x0 - 0.8 && c.x - O.x < x1 + 0.8 && c.z - O.z > z0 - 0.8 && c.z - O.z < z1 + 0.8 && c.y < 3, under = inBed || P.g.active === 'jiashuo' && !P.robot.inside && p.x > x0 - 0.6 && p.x < x1 + 0.6 && p.z > z0 - 0.6 && p.z < z1 + 0.9;
    this.slab.opacity += ((under ? 0.22 : 1) - this.slab.opacity) * Math.min(1, dt * 8); this.slab.depthWrite = this.slab.opacity > 0.9; this.bush.opacity = this.slab.opacity; this.bush.depthWrite = this.slab.depthWrite;
    this.piles.forEach((g, i) => { g.visible = !past && !s.piles.includes(i); }); this.head.visible = !past && !s.head; this.head.rotation.y += dt;
    this.rack.rotation.z = s.pipe > 0 || past ? -0.12 : 0.35 + this.lift * 0.25;
    const m = this.pipe; m.visible = !past && s.pipe < 3; m.rotation.set(0, 0, 0); if (s.pipe === 0) { m.position.set(RACK[0] + 0.45, UP_Y + 0.12, RACK[1]); m.rotation.x = Math.PI / 2; } else if (s.pipe === 1) { const a = P.g.actors.tangtuan, q = P.local(a); m.position.set(q.x + Math.cos(a.yaw) * 0.35, q.y + 1.1, q.z - Math.sin(a.yaw) * 0.35); m.rotation.set(Math.PI / 2 - 0.35, a.yaw, 0, 'YXZ'); } else m.position.set((GAP[0] + CATCH[0]) / 2 + 1.3, 1.9, GAP[1]);
    this.poke = Math.max(0, this.poke - dt); this.brush.visible = !past && this.tool && P.dist(DRAIN) < 2.6 && P.team === 'down'; { const q = P.local(P.g.leader), dx = q.x - DRAIN[0], dz = q.z - DRAIN[1], d = Math.max(0.3, Math.hypot(dx, dz)), h = Math.max(0.3, d - 0.1), v = new THREE.Vector3(dx / d * h + dz / d * 0.34, 0.74, dz / d * h - dx / d * 0.34).normalize(), in_ = 0.05 - Math.sin((this.poke / 0.45) * Math.PI) * 0.4; this.brush.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v); this.brush.position.set(DRAIN[0], 0.1, DRAIN[1]).addScaledVector(v, in_); }
  }
  step(): Step {
    const s = this.P.s, low = !this.leavesDone || !s.head; if (this.tool && !low) return 'brush';
    if (this.P.team === 'down') return low ? 'leaves' : s.pipe === 2 ? 'catch' : s.pipe === 1 ? 'pass' : 'rack'; return s.pipe === 0 ? 'rack' : s.pipe === 1 ? 'pass' : low ? 'leaves' : 'catch';
  }
  target(st: Step): XZ | null { return st === 'leaves' ? BED_IN : st === 'rack' ? RACK : st === 'pass' ? GAP : st === 'catch' ? CATCH : DRAIN; }
  task(st: Step): Task {
    const P = this.P, s = P.s, L: Task['list'] = P.team === 'up' ? [{ done: s.pipe > 0, who: 'tangtuan', text: '汤团抬起铁架子' }, { done: s.pipe > 1, who: 'tangtuan', text: '把长铁管递下去' }]
      : [{ done: this.leavesDone, who: 'jiashuo', text: `清落叶 ${s.piles.length}/${PILES.length}` }, { done: this.tool, who: 'jiashuo', text: this.tool ? '长刷子做好了' : s.head ? '还差一根长铁管' : s.pipe === 3 ? '还差一个刷子头' : '做一把长刷子' }, { done: false, text: `通开排水口 ${s.pokes}/3` }];
    const pile = P.g.active === 'jiashuo' && PILES.some((p, i) => !s.piles.includes(i) && P.dist(p) < 1.15), tip = { leaves: P.next('jiashuo', this.leavesDone ? '捡起黄色的刷子头，按 [E]' : pile ? '按 [E] 清掉落叶' : '钻进花台底下，找落叶'), rack: P.next('tangtuan', '走到倒下的铁架子旁，按住 [E]'), pass: P.on('up', '走到黄色缺口，按 [E] 递下去'), catch: P.on('down', '站到黄格子上，按 [E] 接住'), brush: P.on('down', '走到排水口旁，按 [E] 三下') }[st as 'rack'] ?? '';
    return { title: '让水流走', list: L, tip };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s, w = P.g.active, small = w === 'jiashuo', a = (t: string) => k.push(['E', t]);
    if (small && PILES.some((p, i) => !s.piles.includes(i) && P.dist(p) < 1.15)) a('清落叶'); else if (small && !s.head && P.dist(HEAD) < 1.1) a('捡起刷子头'); else if (P.dist(DRAIN) < 1.9) a(this.tool && this.leavesDone ? '通一下' : '看看排水口'); else if (P.dist(RACK) < 2 && s.pipe === 0) a(w === 'tangtuan' ? '抬起来（按住）' : '看看铁架子');
    else if (P.dist(GAP) < 1.5 && s.pipe < 2) a(s.pipe === 1 ? '递下去' : '看看缺口'); else if (P.dist(CATCH) < 1.6 && s.pipe !== 3) a(s.pipe === 2 ? '接住铁管' : '看看上面');
  }
  other(t: Team) { const s = this.P.s; return t === 'up' ? (s.pipe === 0 ? '汤团能抬起铁架子' : s.pipe === 1 ? '拿着长铁管' : s.pipe === 2 ? '铁管递下去了，等人接' : null) : this.tool ? '长刷子做好了' : s.piles.length < 3 ? '花台底下还有落叶' : s.head ? '拿着刷子头在等' : null; }
}
