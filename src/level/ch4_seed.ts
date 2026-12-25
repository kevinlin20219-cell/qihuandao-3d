// W6：活种子和旅行幼苗。北北摸出还活着的种子 → 实验二（发芽要什么）→ 选花盆、拨催芽钟罩 → 上面拉开遮光帘，黄黄的小芽变绿。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch4Play } from './chapter4_play';
import { ALIVE, NURSERY, SHADE, TABLE2, TRAYS, UP_Y, type XZ } from './ch4_layout';
import type { Part, Step, Team } from './ch4_state';
import { sproutTest } from './ch4_tests';

const POTS = ['干裂的土', '湿湿软软的土', '泡在水里的土'];
export class Seeds implements Part {
  stages: Part['stages'] = ['seed', 'plant'];
  private ring: THREE.Mesh; private ringT = 9; seed: THREE.Mesh; bell: THREE.Mesh; private bellT = -1; plant = new THREE.Group(); private leaf: THREE.MeshStandardMaterial; beam: THREE.Mesh; cloth: THREE.Mesh; private green = 0; light = 0; private carry = 0; cups: THREE.Mesh[] = [];
  constructor(private P: Ch4Play) {
    for (let k = 0; k < 3; k++) for (let i = 0; i < 6; i++) P.box(15.2 + i * 1.5, 0.45 + k * 0.62, -3.75, 1.3, 0.5, 0.4, [0xa87a48, 0x98703f, 0xb58a56][(i + k) % 3]);
    TRAYS.forEach(([x, z], i) => { P.box(x, 0.35, z, 1.4, 0.7, 0.8, 0x8a6a48); P.box(x, 0.74, z, 1.2, 0.08, 0.6, 0x5a4630); for (let j = 0; j < 5; j++) if (i !== ALIVE || j !== 2) P.box(x - 0.44 + j * 0.22, 0.81, z, 0.1, 0.06, 0.14, 0x4a4436); });
    this.seed = P.mesh(new THREE.SphereGeometry(0.09, 10, 8), P.std(0xd8a860, 0x6a4410), TRAYS[ALIVE][0], 0.84, TRAYS[ALIVE][1]); P.col(19.5, 0.4, -3.3, 9, 0.9, 1);
    this.ring = P.mesh(new THREE.TorusGeometry(0.4, 0.035, 6, 32), P.glow(0x8fe0ff, 0.9), 0, 0.95, 0); P.keep(this.ring).rotation.x = -Math.PI / 2; this.ring.visible = false;
    // 实验二的桌子：四杯豆子、一个钟罩
    P.box(TABLE2[0], 0.4, TABLE2[1] + 0.5, 3, 0.8, 0.9, 0x8a6a48); P.col(TABLE2[0], 0.5, TABLE2[1] + 0.5, 3, 1, 0.9); [0xc9a878, 0x7a5636, 0x2c3136, 0x8fcbe0].forEach((c, i) => this.cups.push(P.mesh(new THREE.CylinderGeometry(0.18, 0.14, 0.36, 14), P.std(c), TABLE2[0] - 1.05 + i * 0.7, 0.98, TABLE2[1] + 0.5)));
    // 中央苗床
    P.mesh(new THREE.CylinderGeometry(1.5, 1.7, 0.45, 24), P.std(0xa58a6c), NURSERY[0], 0.22, NURSERY[1]); P.col(NURSERY[0], 0.3, NURSERY[1], 2.4, 0.6, 2.4); P.mesh(new THREE.CylinderGeometry(1.35, 1.35, 0.06, 24), P.std(0x6a4c30), NURSERY[0], 0.46, NURSERY[1]);
    this.bell = P.mesh(new THREE.SphereGeometry(0.42, 18, 12, 0, Math.PI * 2, 0, Math.PI / 1.7), P.track(new THREE.MeshStandardMaterial({ color: 0xdff4f8, transparent: true, opacity: 0.32, depthWrite: false, side: THREE.DoubleSide })), NURSERY[0], 0.85, NURSERY[1]); P.keep(this.bell).visible = false;
    const g = this.plant; g.name = 'ch4_sprout'; P.root.add(g); P.mesh(new THREE.CylinderGeometry(0.17, 0.12, 0.24, 14), P.std(0xc0683a), 0, 0.12, 0, g); this.leaf = P.std(0xd8cf6a, 0x3a3408, 0.4) as THREE.MeshStandardMaterial; const lg = new THREE.SphereGeometry(0.11, 10, 6); P.mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.3, 6), this.leaf, 0, 0.38, 0, g).name = 'stem'; P.keep(g.children[g.children.length - 1]); for (const s of [-1, 1]) { const o = P.mesh(lg, this.leaf, s * 0.1, 0.54, 0, g); o.scale.set(1.1, 0.25, 0.6); o.rotation.z = s * 0.35; o.name = 'leaf'; P.keep(o); }
    // 遮光帘和阳光
    this.cloth = P.box(NURSERY[0], 6.4, NURSERY[1], 5, 0.08, 5, 0x7a6a52); P.box(SHADE[0], UP_Y + 0.8, SHADE[1], 0.12, 1.6, 0.12, 0x6b7378); P.box(SHADE[0] + 0.12, UP_Y + 1.1, SHADE[1], 0.07, 0.8, 0.07, 0xd84a3a, 0x5a1408);
    this.beam = P.mesh(new THREE.CylinderGeometry(0.9, 1.3, 6, 20, 1, true), P.track(new THREE.MeshBasicMaterial({ color: 0xfff0b0, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })), NURSERY[0], 3.4, NURSERY[1]); P.keep(this.beam);
  }
  restore() { const P = this.P; if (P.past('plant')) { this.green = this.light = 1; this.carry = 9; } if (P.s.stage === 'plant' && P.s.bell) this.bellT = 9; }
  private potPanel(msg = '', tried = -1) {
    const P = this.P, ART = ['#c9a878', '#7a5636', '#7a5636'];
    P.panel('种在哪个花盆里？', `<p class="q">${msg || '想想刚才哪一杯发芽了'}</p><div class="cards">${POTS.map((t, i) => `<button data-a="p${i}" class="${tried === i ? 'tried' : ''}"><kbd class="kn">${i + 1}</kbd><svg viewBox="0 0 120 90"><defs><linearGradient id="pot" x2="1" y2="0"><stop stop-color="#d98452"/><stop offset=".35" stop-color="#cb7040"/><stop offset="1" stop-color="#9c4a22"/></linearGradient></defs><path d="M22 26L31 80q1 5 6 5h46q5 0 6-5l9-54z" fill="url(#pot)"/><path class="nf" d="M31 34l7 44" stroke="#f0ae84" stroke-width="4" stroke-linecap="round" opacity=".75"/><path class="nf" d="M27 58q33 9 66 0" stroke="#8a3f1c" stroke-width="2" fill="none" opacity=".55"/><path d="M14 20q0-9 46-9t46 9v5q0 9-46 9t-46-9z" fill="url(#pot)"/><ellipse class="nf" cx="60" cy="20" rx="42" ry="7.500" fill="#7a3a1c"/><ellipse class="nf" cx="60" cy="21.500" rx="39" ry="6" fill="${ART[i]}"/>${i === 0 ? '<path class="nf" d="M34 22l9-3 8 5 12-5 9 5 9-3M51 24l-3 3M63 19l4-3" stroke="#6a4a22" stroke-width="2" fill="none"/>' : i === 2 ? '<ellipse class="nf" cx="60" cy="20.500" rx="39" ry="6.500" fill="#6fb6d6"/><path class="nf" d="M40 19h16M64 22h14" stroke="#fff" stroke-width="2" stroke-linecap="round"/>' : ''}</svg>${t}</button>`).join('')}</div>`, Object.fromEntries(POTS.map((_, i) => ['p' + i, () => {
      if (i !== 1) { P.err(); this.potPanel(i === 0 ? '土干得裂开了，像刚才哪一杯？' : '都是水，像刚才哪一杯？', i); return; }
      P.s.pot = true; P.bag(); P.save(); P.progress(); P.closePanel(); P.now('beibei', '湿湿的、软软的。小种子，住这里吧。', 2.4); P.then('jiashuo', '罩上玻璃罩，拨一圈就过三天！', 2.4);
    }])));
  }
  update(dt: number) { if (this.bellT >= 0 && this.bellT < 5) this.bellT += dt; }
  e() {
    const P = this.P, s = P.s, w = P.g.active;
    if (s.stage === 'seed') {
      const k = TRAYS.findIndex((p) => P.dist(p) < 1.7); if (k >= 0 && !s.felt.includes(ALIVE)) { P.now(w, w === 'beibei' ? '按 Q，我把手放上去摸摸看。' : '看不出来……北北的手最灵，让她摸摸看。', 2.4); if (w !== 'beibei') P.err(); return true; }
      if (P.dist(TABLE2) < 2.2) { if (!s.felt.includes(ALIVE)) { P.now(w, '桌上有四杯豆子。先找找活着的种子。', 2.4); return true; } P.g.ui.clearLines(); sproutTest(P, () => {}, () => { P.goto('plant'); P.now('jiashuo', '那机器人一直浇水，种子都喘不过气了！', 2.8); P.then('beibei', '水不是越多越好……去苗床，给它找个花盆。', 3); }); return true; }
      return false;
    }
    if (P.team === 'down' && P.dist(NURSERY) < 3) {
      if (!s.pot) { P.g.ui.clearLines(); this.potPanel(); return true; }
      if (!s.bell) { s.bell = true; this.bellT = 0; P.save(); P.progress(); P.now(null, '（咔啦咔啦……玻璃罩里，三天过去了）', 2.2); P.then('beibei', '发芽了！……可是，怎么黄黄的？', 2.6); P.then('hanhan', '头顶有块布挡着太阳。拉绳在我们上面。', 2.8); return true; }
      P.now(w, '小芽黄黄的……头顶那块布挡住了太阳。', 2.4); return true;
    }
    if (P.team === 'up' && P.dist(SHADE) < 1.8) {
      if (!s.bell) { P.now(w, '一根拉绳，连着头顶的布。现在还用不上。', 2.4); return true; }
      P.goto('flower'); P.bag(); P.now(w, '拉开啦！', 1.4); P.shot([-2.5, 3.4, 5], [0.4, 2.2, 2.4], [NURSERY[0], 0.9, NURSERY[1]], 4.2); P.then('beibei', '太阳照下来了……叶子变绿了！', 2.4); P.then('beibei', '发芽不一定要光，可是长叶子要光。', 2.8); P.then('youyou', '（隔着玻璃）标签上说，旅行树喜欢跟着朋友走！', 2.8); P.then('beibei', '那我抱着它，带它一起走。', 2.2); P.then('jiaxun', '你们怎么上来？楼梯断了……', 2.2); P.then('oudi', '那边！那边有好大的喷嚏花！', 2.2); return true;
    }
    return false;
  }
  q() {
    const P = this.P, s = P.s; if (s.stage !== 'seed' || P.g.active !== 'beibei') return false; const k = TRAYS.findIndex((p) => P.dist(p) < 1.7); if (k < 0) return false;
    this.ring.position.set(TRAYS[k][0], 0.06, TRAYS[k][1]); this.ringT = 0; (this.ring.material as THREE.MeshBasicMaterial).color.setHex(k === ALIVE ? 0x8fffb0 : 0x9ab0b8); if (!s.felt.includes(k)) s.felt.push(k); P.save(); P.progress();
    if (k === ALIVE) { P.bag(); P.now('beibei', '……这一颗，里面有一点点在动。', 2.6); P.then('youyou', '（玻璃外面）我看得见抽屉上的字：「旅行树」！', 2.6); P.then('jiashuo', '它还活着！要怎么让它发芽呢？', 2.2); P.then('beibei', '桌上有四杯豆子，我们先试试，别伤到它。', 2.6); } else P.now('beibei', ['泡得软软的……没有动静了。', '这一盘也没有。它们在水里泡太久了。'][k] ?? '没有动静。', 2.2);
    return true;
  }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, after = P.past('plant'); this.ringT += dt; this.ring.visible = this.ringT < 2.4; if (this.ring.visible) this.ring.scale.setScalar(1.7 + (this.ringT % 0.8) * 1.5);
    this.seed.visible = !s.felt.includes(ALIVE) && !P.past('seed'); this.bell.visible = s.stage === 'plant' && s.pot; this.bell.rotation.y += this.bellT >= 0 && this.bellT < 1.6 ? dt * 8 : 0;
    this.light += ((after ? 1 : 0) - this.light) * Math.min(1, dt * 1.4); this.cloth.scale.x = Math.max(0.12, 1 - this.light * 0.88); this.cloth.position.x = NURSERY[0] - this.light * 2.2; const lit = after && this.carry < 12; (this.beam.material as THREE.MeshBasicMaterial).opacity = lit ? this.light * 0.09 : 0; this.beam.visible = lit;
    this.green += ((after ? 1 : 0) - this.green) * Math.min(1, dt * 0.9); this.leaf.color.setHex(0xd8cf6a).lerp(new THREE.Color(0x58b048), this.green); this.leaf.emissive.setHex(0x3a3408).lerp(new THREE.Color(0x124010), this.green);
    // 小花盆：先在苗床上，之后由北北抱着
    const g = this.plant, grown = after ? 1 : s.bell ? Math.max(0, Math.min(1, (this.bellT - 0.8) / 1.2)) : 0; g.visible = (s.stage === 'plant' && s.pot) || after; g.children.forEach((o) => { if (o.name) o.visible = grown > 0.05; if (o.name === 'leaf') o.position.y = 0.26 + 0.28 * grown; if (o.name === 'stem') { o.scale.y = Math.max(0.05, grown); o.position.y = 0.23 + 0.15 * grown; } });
    if (after) this.carry += dt; if (after && this.carry > 6) { const a = P.g.actors.beibei; if (a) { const p = P.local(a); g.position.set(p.x + Math.sin(a.yaw) * 0.3, p.y + 0.62 + Math.sin(t * 2) * 0.01, p.z + Math.cos(a.yaw) * 0.3); g.scale.setScalar(0.85); } } else { g.position.set(NURSERY[0], 0.48, NURSERY[1]); g.scale.setScalar(1.25); }
  }
  step(): Step { const s = this.P.s; if (s.stage === 'seed') return s.felt.includes(ALIVE) ? 'sprout' : 'touch'; return !s.pot ? 'pot' : !s.bell ? 'bell' : 'shade'; }
  target(st: Step): XZ | null { return st === 'touch' ? TRAYS[1] : st === 'sprout' ? TABLE2 : st === 'shade' ? SHADE : NURSERY; }
  task(st: Step): Task {
    const P = this.P, s = P.s; return ({ touch: { title: '找到活着的种子', tip: P.next('beibei', '走到种子盘旁，按 [Q] 摸一摸'), n: [s.felt.length, 3, '种子盘'] }, sprout: { title: '种子发芽要什么？', tip: P.on('down', '到桌子旁按 [E]，做实验') }, pot: { title: '种下旅行树', tip: P.on('down', '到中间的圆苗床，按 [E]') }, bell: { title: '种下旅行树', tip: P.on('down', '在苗床旁按 [E]，拨玻璃罩') }, shade: { title: '小芽怎么黄了？', tip: P.on('up', '走到红拉绳旁，按 [E]') } } as Partial<Record<Step, Task>>)[st] ?? { title: '种下旅行树' };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s, w = P.g.active;
    if (s.stage === 'seed') { const n = TRAYS.some((p) => P.dist(p) < 1.7); if (n && w === 'beibei') k.push(['Q', '摸一摸']); else if (n && !s.felt.includes(ALIVE)) k.push(['E', '看看种子']); else if (P.dist(TABLE2) < 2.2) k.push(['E', s.felt.includes(ALIVE) ? '做实验' : '看看桌子']); return; }
    if (P.team === 'down' && P.dist(NURSERY) < 3) k.push(['E', !s.pot ? '选花盆' : !s.bell ? '拨玻璃罩' : '看看小芽']); else if (P.team === 'up' && P.dist(SHADE) < 1.8) k.push(['E', s.bell ? '拉绳子' : '看看拉绳']);
  }
  other(t: Team) { const s = this.P.s; return t === 'up' && s.stage === 'plant' && s.bell ? '旁边有根红拉绳' : null; }
}
