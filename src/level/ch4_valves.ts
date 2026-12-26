// W5：实验一（水往哪边流）→ 上下排水阀。第一轮只练「一起转」；第二轮要先选水往哪里去：水位尺只有上面看得见，转盘只有下面够得着。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import { seen, DEFS, vessel } from '../ui2/chapter_ui';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { DIAL, GAUGE, PONDS, TABLE1, UP_Y, VALVE_D, VALVE_D_ST, VALVE_U, VALVE_U_ST, WATER, type XZ } from './ch4_layout';
import type { Part, Step, Team } from './ch4_state';
import { levelTest } from './ch4_tests';

const LOW: CharId[] = ['beibei', 'oudi'], HERE = 0.5, LEVELS = [0.86, HERE, 0.14]; // 三个地方的水面（占水位尺的几成）；温室里的水面在 HERE
export class Valves implements Part {
  stages: Part['stages'] = ['level', 'valves'];
  wu: THREE.Mesh; wd: THREE.Mesh; private spin = 0; needle: THREE.Group; tubes: THREE.Mesh[] = []; private seen = false; private back = 0; tank: { a: THREE.Mesh; b: THREE.Mesh };
  constructor(private P: Ch4Play) {
    const brass = () => P.std(0xd8a03a, 0x6a4408), tor = new THREE.TorusGeometry(0.55, 0.07, 8, 24);
    P.box(VALVE_U[0], UP_Y + 0.55, VALVE_U[1], 0.16, 1.1, 0.16, 0x6b7378); this.wu = P.mesh(tor, brass(), VALVE_U[0] + 0.14, UP_Y + 1.1, VALVE_U[1]); this.wu.rotation.y = Math.PI / 2; P.box(0, 0, 0, 1.05, 0.07, 0.05, 0xd8a03a, 0, this.wu); P.box(0, 0, 0, 0.07, 1.05, 0.05, 0xd84a3a, 0, this.wu);
    P.box(VALVE_D[0], 0.4, VALVE_D[1], 0.3, 0.8, 0.3, 0x6b7378); P.col(VALVE_D[0], 0.5, VALVE_D[1], 0.6, 1, 0.5); this.wd = P.mesh(tor, brass(), VALVE_D[0], 0.95, VALVE_D[1] + 0.2); this.wd.scale.setScalar(1.35); P.box(0, 0, 0, 1.05, 0.07, 0.05, 0xd8a03a, 0, this.wd); P.box(0, 0, 0, 0.07, 1.05, 0.05, 0xd84a3a, 0, this.wd);
    // 三向转盘：指针指着三根粗管中的一根
    P.mesh(new THREE.CylinderGeometry(0.7, 0.8, 0.7, 20), P.std(0x6f8f86), DIAL[0], 0.35, DIAL[1]); P.col(DIAL[0], 0.4, DIAL[1], 1.2, 0.8, 1.2); this.needle = new THREE.Group(); this.needle.position.set(DIAL[0], 0.76, DIAL[1]); P.root.add(this.needle); P.box(0, 0, -0.32, 0.1, 0.06, 0.62, 0xd84a3a, 0x5a1408, this.needle);
    [0x7ab0e0, 0x8ac08a, 0xb090d0].forEach((c, i) => { const a = (i - 1) * 1.1; P.keep(P.mesh(new THREE.CylinderGeometry(0.17, 0.2, 0.2, 16), P.std(c, c, 0.35), DIAL[0] - Math.sin(a) * 1.15, 0.34, DIAL[1] - Math.cos(a) * 1.15)); });
    // 水位尺：三根玻璃管，绿线是温室里的水面
    P.box(GAUGE[0] - 0.1, UP_Y + 1.15, GAUGE[1], 0.08, 1.9, 2.6, 0xe9e2cf); for (let i = 0; i < 3; i++) { const z = GAUGE[1] + 0.8 - i * 0.8, w = [0.14, 0.3, 0.56][i], h = LEVELS[i] * 1.5; this.tubes.push(P.keep(P.box(GAUGE[0], UP_Y + 0.4 + h / 2, z, 0.1, h, w, 0x4f9fd0, 0x1a4a70))); } P.keep(P.box(GAUGE[0] + 0.06, UP_Y + 0.4 + HERE * 1.5, GAUGE[1], 0.04, 0.05, 2.5, 0x3aa04a, 0x1a6a2a));
    // 实验一的桌子：细高管和大宽盆
    P.box(TABLE1[0], 0.4, TABLE1[1], 2, 0.8, 1, 0x8a6a48); P.col(TABLE1[0], 0.5, TABLE1[1], 2, 1, 1); const gl = P.track(new THREE.MeshStandardMaterial({ color: 0xdff2f6, transparent: true, opacity: 0.35, depthWrite: false })), wa = P.std(0x5fb0d8, 0x1a4a60); P.keep(P.mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.9, 18), gl, TABLE1[0] - 0.6, 1.26, TABLE1[1])); P.keep(P.mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.6, 28), gl, TABLE1[0] + 0.35, 1.1, TABLE1[1])); this.tank = { a: P.mesh(new THREE.CylinderGeometry(0.09, 0.09, 1, 12), wa, 0, 0, 0), b: P.mesh(new THREE.CylinderGeometry(0.4, 0.4, 1, 20), wa, 0, 0, 0) }; P.keep(this.tank.a); P.keep(this.tank.b); this.fill(0.75, 0.25);
  }
  private fill(a: number, b: number) { const s = (m: THREE.Mesh, h: number, x: number) => { m.scale.y = h; m.position.set(TABLE1[0] + x, 0.82 + h / 2, TABLE1[1]); }; s(this.tank.a, a, -0.6); s(this.tank.b, b, 0.35); }
  private get easy() { return this.P.s.vfails >= 3; }
  restore() { const n = this.P.s.pond; this.needle.rotation.y = (n - 1) * 1.1; if (this.P.s.level.done) this.fill(0.4, 0.4); }
  update(dt: number) { if (this.back > 0) { this.back -= dt; if (this.back <= 0) this.P.sh.setWater(WATER[2]); } }
  private ready() { const P = this.P; return P.manned('tangtuan') && LOW.every((id) => P.manned(id)); }
  private gaugePanel(pick = -1) {
    const P = this.P, X = [66, 190, 314], W = [22, 56, 104], Y = (h: number) => 196 - h * 176, G = Y(0.34), B = [Y(0.72), G, Y(0) + 8], T = [Y(0.72) - 46, G - 62, G]; this.seen = true; P.progress(); // 水塔架高、水池在地面上、地下水池在地面下
    const box = PONDS.map((n, i) => { const x = X[i] - W[i] / 2, y = Y(LEVELS[i]); return `<rect class="nf" x="${x}" y="${T[i]}" width="${W[i]}" height="${B[i] - T[i]}" fill="#eef7f6"/><rect class="nf" x="${x}" y="${y}" width="${W[i]}" height="${B[i] - y}" fill="url(#wtr)"/><path class="nf" d="M${x} ${y}h${W[i]}" stroke="#14586a" stroke-width="4"/>${vessel(`M${x} ${T[i]}V${B[i]}H${x + W[i]}V${T[i]}`)}${i === 0 ? `<path d="M${x + 1} ${B[0] + 2}L${x - 7} ${G}M${x + W[0] - 1} ${B[0] + 2}L${x + W[0] + 7} ${G}M${x - 3} ${(B[0] + G) / 2}h${W[0] + 6}" stroke="#8a5526" stroke-width="4"/>` : ''}`; }).join('');
    P.panel('水位尺', `<p class="q">${pick < 0 ? '哪个地方的水面最低？' : pick === 2 ? '对！水会往最低的地方流' : '再看看，还有更低的'}</p><div class="fig"><svg viewBox="0 0 380 214">${DEFS}<path d="M0 ${G}H262V${B[2]}H366V${G}H380V214H0z" fill="#e3cfa2"/><path d="M0 ${G}H262M366 ${G}H380" stroke="#7fa65a" stroke-width="6"/>${box}<path d="M6 ${Y(HERE)}H374" stroke="#2f7a40" stroke-width="4" stroke-dasharray="9 6"/></svg></div>`
      + `<div class="cards tx">${PONDS.map((n, i) => `<button data-a="a${i}" class="${pick === i ? 'on' : ''}"><kbd class="kn">${i + 1}</kbd>${n}</button>`).join('')}</div>${seen('绿线是温室里的水面。比谁的水面低，不比谁的水多。')}<div class="row end"><button data-a="close" class="${pick === 2 ? '' : 'alt'}">${pick === 2 ? '去转转盘' : '先不看了'}</button></div>`, { ...Object.fromEntries(PONDS.map((_, i) => ['a' + i, () => { if (i !== 2) P.err(); this.gaugePanel(i); }])), close: () => P.closePanel() }, 'water');
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active;
    if (s.stage === 'level') {
      if (P.dist(TABLE1) < 2.2) { P.g.ui.clearLines(); levelTest(P, (i) => this.fill([0.66, 0.42, 0.45][i], [0.3, 0.46, 0.45][i]), () => { this.fill(0.4, 0.4); P.goto('valves'); P.now('jiaxun', '我懂了！外面的水面和我们一样高，所以不流。', 3); P.then('hanhan', '水要去水面更低的地方。上面下面各有一个阀门，要一起转。', 3.4); P.then('hanhan', '汤团转上面的，北北和欧弟转下面的。站好了我来喊口令。', 3.4); }); return true; }
      if (P.dist(VALVE_U) < 2 || P.dist(VALVE_D) < 2.2) { P.now(w, '先弄明白水为什么不流，再来转阀门。', 2.2); P.err(); return true; } return false;
    }
    const du = P.dist(VALVE_U), dg = P.dist(GAUGE), dd = P.dist(VALVE_D), dl = P.dist(DIAL), m = Math.min(du, dg, dd, dl); if (m > 2.3) return false;
    if (m === du) { if (w !== 'tangtuan') { P.now(w, '这个阀门好紧，我转不动。让汤团来！', 2); P.err(); return true; } P.post('tangtuan', { at: VALVE_U_ST, pose: 'push', look: VALVE_U }); P.progress(); P.now('tangtuan', '我抓住上面的阀门了！', 1.8); return true; }
    if (m === dg) { P.g.ui.clearLines(); this.gaugePanel(); return true; }
    if (m === dd) {
      if (!LOW.includes(w)) { P.now(w, '我太轻了，转不动……让北北和欧弟一起来。', 2.2); P.err(); return true; }
      const used = [...P.posts.values()].map((p) => p.at), free = VALVE_D_ST.filter((p) => !used.includes(p) || P.posts.get(w)?.at === p).sort((a, b) => P.dist(a) - P.dist(b))[0]; P.post(w, { at: free, pose: 'push', look: VALVE_D }); P.progress(); const other = LOW.find((id) => id !== w)!;
      if (P.posts.has(other)) P.now(w, '我们两个加起来，正好和汤团一样重！', 2.2); else P.now(w, w === 'beibei' ? '我一个人转不动。欧弟，你也来！' : '嘿——转不动！北北，一起来！', 2.2); return true;
    }
    if (!s.round) { P.now(w, '一个三向转盘，锈住了，转不动。', 2); return true; }
    s.pond = (s.pond + 1) % 3; P.save(); P.now(w, `转盘指着${PONDS[s.pond]}。${this.seen ? '' : '从这里看不见那边的水面……'}`, 2.4); return true;
  }
  f() {
    const P = this.P, s = P.s; if (s.stage !== 'valves') return false;
    if (P.g.active !== 'hanhan') { P.now(P.g.active, P.team === 'up' ? '口令要涵涵来喊，换她吧。' : '口令要涵涵来喊，她在上面，按 G 换过去。', 2.4); P.err(); return true; }
    if (!this.ready()) { P.now('hanhan', P.manned('tangtuan') ? '下面还没站好：北北和欧弟都要抓住阀门。' : '汤团还没抓住上面的阀门。', 2.4); P.err(); return true; }
    if (P.s.round && !this.seen && !s.vfails) P.then('hanhan', '转盘现在指着' + PONDS[s.pond] + '，试试看！', 1.4);
    P.call(['3', '2', '转'], this.easy ? 1.1 : 0.8, () => this.turned(), (early) => { s.vfails++; P.save(); P.err(); P.now('hanhan', s.vfails === 3 ? '我喊慢一点，大家听清楚。再来！' : early ? '早了一点，阀门弹回来了。再来一次！' : '慢了一点，阀门弹回来了。再来一次！', 2.4); }); return true;
  }
  private turned() {
    const P = this.P, s = P.s; this.spin = 1.2; P.progress();
    if (!s.round) { s.round = 1; s.vfails = 0; P.save(); P.sh.setWater(WATER[2]); P.now('hanhan', '转动了！水退下去一半！', 2.2); P.then('beibei', '水里露出一个转盘，能选水往哪里流。', 3); P.then('jiaxun', '上面有水位尺，看得见三个地方的水面。', 2.8); P.then('hanhan', '甲寻看尺子，下面的人转转盘。选好了我再喊。', 2.8); return; }
    if (s.pond === 2) { P.sh.setWater(WATER[3]); P.goto('seed'); P.sh.gates.seed.setOpen(true); P.clearPosts(); P.now('tangtuan', '哗——！水全流走了！', 2.2); P.then('jiaxun', '地下水池水很多，水面却最低。看高低就对了！', 3); P.then('oudi', '那边的门开了！里面全是小抽屉！', 2.4); return; }
    s.vfails++; P.save(); P.err();
    if (s.pond === 0) { P.sh.setWater(WATER[2] + 0.07); this.back = 2.6; P.now('jiashuo', '呀！水反而流进来了！', 1.8); P.then('jiaxun', '高水塔水很少，可是水面比我们高。再看看水位尺。', 3); } else { P.now('beibei', '一动也不动……', 1.8); P.then('jiaxun', '门前水池和我们一样高，所以不流。再看看水位尺。', 3); }
  }
  anim(dt: number) {
    this.spin = Math.max(0, this.spin - dt); if (this.spin > 0) { this.wu.rotation.order = 'YXZ'; this.wu.rotation.z += dt * 2.6; this.wd.rotation.z -= dt * 2.6; }
    const to = (this.P.s.pond - 1) * 1.1; this.needle.rotation.y += (to - this.needle.rotation.y) * Math.min(1, dt * 8);
  }
  step(): Step { const P = this.P, s = P.s; if (s.stage === 'level') return 'level'; if (s.round && !this.seen) return 'gauge'; if (s.round && s.pond !== 2) return 'dial'; return this.ready() ? 'call' : 'man'; }
  target(st: Step): XZ | null { return st === 'level' ? TABLE1 : st === 'gauge' ? GAUGE : st === 'dial' ? DIAL : st === 'man' ? (this.P.manned('tangtuan') ? VALVE_D : VALVE_U) : null; }
  task(st: Step): Task {
    const P = this.P, m = (id: CharId) => P.manned(id), L: Task['list'] = [{ done: m('tangtuan'), who: 'tangtuan', text: '汤团抓住上面的阀门' }, { done: m('beibei'), who: 'beibei', text: '北北抓住下面的阀门' }, { done: m('oudi'), who: 'oudi', text: '欧弟抓住下面的阀门' }], go = '走到黄色大轮子旁，按 [E]';
    return ({ level: { title: '水为什么不流了？', tip: P.on('down', '走到木桌旁按 [E]，做实验') }, man: { title: '一起转阀门', list: L, tip: !m('tangtuan') ? P.next('tangtuan', go) : P.team === 'down' && LOW.includes(P.g.active) && !m(P.g.active) ? go : P.next(m('beibei') ? 'oudi' : 'beibei', go) }, call: { title: '一起转阀门', list: L, tip: P.next('hanhan', '都好了！按 [F] 喊口令') },
      gauge: { title: '水往哪里流？', tip: P.next('jiaxun', '走到墙上的水位尺旁，按 [E]') }, dial: { title: '水往哪里流？', tip: P.on('down', '到转盘旁按 [E]，选水面最低的') } } as Partial<Record<Step, Task>>)[st] ?? { title: '一起转阀门' };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s, w = P.g.active; if (s.stage === 'level') { if (P.dist(TABLE1) < 2.2) k.push(['E', '做实验']); else if (P.dist(VALVE_U) < 2 || P.dist(VALVE_D) < 2.2) k.push(['E', '看看阀门']); return; }
    const du = P.dist(VALVE_U), dg = P.dist(GAUGE), dd = P.dist(VALVE_D), dl = P.dist(DIAL), m = Math.min(du, dg, dd, dl);
    if (m <= 2.3 && !P.posts.has(w)) k.push(['E', m === du ? (w === 'tangtuan' ? '抓住阀门' : '看看阀门') : m === dg ? '看水位尺' : m === dd ? (LOW.includes(w) ? '抓住阀门' : '看看阀门') : s.round ? '转转盘' : '看看转盘']); if (w === 'hanhan') k.push(['F', '喊口令']);
  }
  other(t: Team) { const P = this.P; if (P.s.stage !== 'valves') return null; if (t === 'up') return P.manned('tangtuan') ? '汤团抓着阀门' : '阀门还没人抓'; const n = LOW.filter((id) => P.manned(id)).length; return P.s.round ? `转盘指着${PONDS[P.s.pond]}` : n === 2 ? '都抓住阀门了' : n ? '还差一个人抓阀门' : '阀门那里还没有人'; }
}
