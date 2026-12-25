// S8：实验二（灯怎样照得更远）→ 给三盏灯装反光碗 → 想好先点哪盏 → 涵涵喊口令，欧弟开球，三人接力传球点灯 → 湖灵回湖底、星光路。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Ch3Play } from './chapter3_play';
import { BENCH, EXIT_Z, KICK_ST, LAMPS, LAMP_ST, LAMP_WHO, LANDING, SPIRIT, STONE, type XZ } from './ch3_layout';
import type { Part, Step } from './ch3_state';
import { BACKS, beamTest } from './ch3_tests';

const V = THREE.Vector3, SW_Y = 2.1, NUM = ['1 号灯', '2 号灯', '3 号灯'];
interface Relay { phase: 'count' | 'leg'; t: number; beat: number; k: number; pressed: boolean; first: number }
export class Tower implements Part {
  stages: Part['stages'] = ['lamps', 'spirit', 'done'];
  relay: Relay | null = null; lamps: { bulb: THREE.Mesh; bowl: THREE.Mesh; beam: THREE.Mesh; on: number }[]; benchLamp: THREE.Mesh; boards: THREE.Mesh[]; spirit: THREE.Group; private sT = -1; bench: { bowl: THREE.Mesh; flat: THREE.Mesh }; private lost = 0;
  /** 三盏灯从开球到全亮用了几秒（测试看 5 秒内） */
  took = 0;
  constructor(private P: Ch3Play) {
    this.lamps = LAMPS.map(([x, z], i) => {
      P.box(x, 0.9, z, 0.3, 1.8, 0.3, 0x7a7f86); P.col(x, 1, z, 0.4, 2, 0.4); P.box(x, SW_Y, z + 0.18, 0.5, 0.5, 0.06, 0xd84a3a, 0x6a1a10); const to = SPIRIT[i], yaw = Math.atan2(to[0] - x, to[1] - z);
      const bulb = P.mesh(new THREE.SphereGeometry(0.28, 14, 10), P.std(0x9a8c6a, 0xffd070, 0.25), x, 2.65, z), bowl = P.mesh(new THREE.SphereGeometry(0.5, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2.2), P.track(new THREE.MeshStandardMaterial({ color: 0xcfe6ee, metalness: 0.6, roughness: 0.3, side: THREE.DoubleSide, emissive: 0x4a6a78, emissiveIntensity: 0.4 })), x - Math.sin(yaw) * 0.12, 2.65, z - Math.cos(yaw) * 0.12); bowl.rotation.set(-Math.PI / 2, 0, 0); bowl.rotation.order = 'YXZ'; bowl.rotation.y = yaw; bowl.visible = false;
      const len = 12, bg = new THREE.ConeGeometry(1.1, len, 40, 1, true); bg.translate(0, -len / 2, 0); bg.rotateX(-Math.PI / 2); const beam = P.mesh(bg, P.track(new THREE.MeshBasicMaterial({ color: 0xffe6a0, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })), x, 2.65, z); beam.rotation.y = yaw; beam.visible = false;
      return { bulb, bowl, beam, on: 0 };
    });
    // 实验台：一盏小灯、三块木牌
    P.box(BENCH[0] + 1.6, 0.4, BENCH[1], 5, 0.8, 0.9, 0x8a6a48); P.col(BENCH[0] + 1.6, 0.5, BENCH[1], 5, 1, 0.9); this.benchLamp = P.mesh(new THREE.SphereGeometry(0.12, 10, 8), P.glow(0xffe6a0), BENCH[0] - 0.4, 1.05, BENCH[1]); this.boards = [0.9, 2.3, 3.7].map((d) => P.box(BENCH[0] - 0.4 + d, 1.05, BENCH[1], 0.06, 0.5, 0.5, 0x7a6a4a, 0xffd060));
    this.bench = { flat: P.box(BENCH[0] - 0.7, 1.05, BENCH[1], 0.04, 0.5, 0.5, 0xcfe6ee, 0x4a6a78), bowl: P.mesh(new THREE.SphereGeometry(0.3, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2.2), P.track(new THREE.MeshStandardMaterial({ color: 0xcfe6ee, side: THREE.DoubleSide, emissive: 0x4a6a78 })), BENCH[0] - 0.5, 1.05, BENCH[1]) }; this.bench.bowl.rotation.z = Math.PI / 2; this.show(-1);
    // 湖灵：一只大水母
    const g = this.spirit = new THREE.Group(); g.name = 'ch3_spirit'; P.root.add(g); P.mesh(new THREE.SphereGeometry(1.5, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), P.track(new THREE.MeshStandardMaterial({ color: 0xb8a8ff, emissive: 0x8a78ff, emissiveIntensity: 0.9, transparent: true, opacity: 0.75, side: THREE.DoubleSide, depthWrite: false })), 0, 0, 0, g); const tm = P.std(0xcfc4ff, 0x9a88ff, 0.8); for (let i = 0; i < 9; i++) { const a = (i / 9) * Math.PI * 2; P.mesh(new THREE.CylinderGeometry(0.05, 0.02, 2.4, 5), tm, Math.cos(a) * 1.0, -1.1, Math.sin(a) * 1.0, g); }
    P.box(STONE[0], 0.45, STONE[1], 0.9, 0.9, 0.35, 0x9aa0a8, 0x3a4a6a); P.col(STONE[0], 0.5, STONE[1], 0.9, 1, 0.4);
  }
  /** 镜头转向要看的地方（之后孩子还是可以自己转） */
  private frame(at: XZ, dist: number, pitch: number) { const P = this.P, p = P.local(), c = P.cam; P.look(Math.atan2(p.x - at[0], p.z - at[1])); if (c) { c.dist = dist; c.pitch = pitch; } }
  private show(i: number) { this.bench.flat.visible = i === 1; this.bench.bowl.visible = i === 2; this.boards.forEach((b, k) => { (b.material as THREE.MeshStandardMaterial).emissiveIntensity = i >= k ? 0.9 : 0; }); }
  restore() { const s = this.P.s; if (s.stage === 'spirit' || s.stage === 'done') { this.lamps.forEach((l) => { l.on = 1; }); this.openRoad(); this.sT = 99; } if (s.stage === 'lamps' && s.order) this.guard(); }
  begin() { const P = this.P; P.then('hanhan', '灯能亮了！……咦，光怎么散开了，照不远？', 2.8); P.then('paipai', '你们看水里，那只大水母一直在撞岸边。', 2.6); P.then('paipai', '它不是生气……它是看不见路。', 2.8); P.then('oudi', '那边台子上有几样东西，试试怎么让灯照得更远！', 2.8); }
  private guard() { const P = this.P; LAMP_WHO.forEach((id, i) => P.post(id, { at: LAMP_ST[i], pose: 'hold', look: LAMPS[i] })); P.post('oudi', { at: KICK_ST, pose: 'hold', look: LAMPS[0] }); P.ball.foot(); }
  private ready() { const P = this.P; return ([...LAMP_WHO.map((id, i) => [id, LAMP_ST[i]]), ['oudi', KICK_ST]] as [CharId, XZ][]).every(([id, p]) => P.dist(p, P.g.actors[id]) < 0.8); }
  // ---------- 面板 ----------
  private backsPanel(msg = '') {
    const P = this.P; P.panel('给三盏灯装什么？', `<p>${msg || '湖灵离得很远，要让它看得见。'}</p>` + BACKS.map((t, i) => `<p><button data-a="b${i}">${t}</button></p>`).join(''), Object.fromEntries(BACKS.map((_, i) => ['b' + i, () => {
      if (i !== 2) { P.err(); this.backsPanel(i === 0 ? '光还是散开的，湖灵没有反应。换一样试试？' : '亮了一点，可是还照不到湖灵那里。想想刚才最远的木牌是怎么亮的。'); return; }
      P.s.backs = true; P.sfx('metal'); P.save(); P.progress(); P.closePanel(); P.now('tangtuan', '装好了！三盏灯都有反光碗了。', 2.2); P.then('oudi', '开关那么高，用球砸！我开球，大家接力传。', 2.8); P.then('hanhan', '先点哪一盏呢？想好了，我来喊口令（按 F）。', 2.8);
    }])));
  }
  private orderPanel(msg = '') {
    const P = this.P; P.panel('先点哪一盏？', `<p>${msg || '湖灵在西边撞岸。要用灯光一步一步，把它引回湖中心。第一盏点哪个？'}</p>` + ['1 号灯（最西边，离湖灵最近）', '2 号灯（西南角）', '3 号灯（南边，靠近湖中心）'].map((t, i) => `<p><button data-a="o${i}">${t}</button></p>`).join(''), Object.fromEntries([0, 1, 2].map((i) => ['o' + i, () => {
      if (i !== 0) { P.err(); this.orderPanel('这盏离它太远了，它看不见，还在原地打转。它现在离哪一盏最近？'); return; }
      P.s.order = true; P.save(); P.progress(); P.closePanel(); this.guard(); P.now('hanhan', '汤团守 1 号，佑佑守 2 号，北北守 3 号。欧弟开球！', 3); P.then('hanhan', '等大家站好，再按 F，我来喊。', 2.2);
    }])));
  }
  // ---------- 接力传球 ----------
  private get legT() { return this.P.s.lampFails >= 3 ? 1.7 : 1.2; }
  private get win() { return this.P.s.lampFails >= 3 ? 1.0 : 0.6; }
  private startLeg(k: number) { const R = this.relay!, P = this.P; R.phase = 'leg'; R.k = k; R.t = 0; R.pressed = false; P.ball.kick(new V(LAMPS[k][0], SW_Y, LAMPS[k][1] + 0.35), this.legT, k === 0 ? 1.4 : 1.1, null); if (k > 0) P.then(LAMP_WHO[k - 1], k === 1 ? '佑佑，接着！' : '北北，给你！', 0.9); }
  update(dt: number) {
    const P = this.P, s = P.s, R = this.relay; if (this.lost > 0) { this.lost -= dt; if (this.lost <= 0) P.ball.foot(); }
    if (s.stage === 'spirit') { if (P.local().z < EXIT_Z) P.finish(); return; } if (!R) return; R.t += dt;
    if (R.phase === 'count') {
      while (R.beat < 3 && R.t >= R.beat * 0.8) { P.g.ui.count(['三——', '二——', '开球！'][R.beat], R.beat, 0.8, true); P.sfx(R.beat < 2 ? 'beep' : 'go', { vol: 0.6 }); P.shout('hanhan', ['三', '二', '开球'][R.beat]); const h = document.querySelector('#count .hint') as HTMLElement | null; if (h) h.textContent = '球每飞到一盏灯，就按一次 F'; R.beat++; }
      if (R.t > 1.9) { P.g.ui.countEnd(); R.first = 0; this.startLeg(0); } return;
    }
    R.first += dt; const D = this.legT, W = this.win; P.bar(R.t < D ? `球飞向 ${NUM[R.k]}……到了按 F` : `${NUM[R.k]}：现在按 F！`, R.t < D ? R.t / D : 1 - (R.t - D) / W);
    if (R.t >= D && R.pressed) this.hit(); else if (R.t > D + W) this.miss('慢了一点，球掉下来了。没关系，再来一次（按 F）。');
  }
  private hit() { const R = this.relay!, P = this.P; this.lamps[R.k].on = 1; P.sfx('lamp', { n: R.k + 1, at: LAMPS[R.k] }); if (R.k < 2) { this.startLeg(R.k + 1); return; } this.took = R.first; this.relay = null; P.bar(null, 0); this.win3(); }
  private miss(line: string) { const P = this.P; this.relay = null; P.sfx('soft'); P.bar(null, 0); this.lamps.forEach((l) => { l.on = 0; }); P.s.lampFails++; P.save(); P.err(); P.ball.kick(new V(KICK_ST[0] + 2, 0.17, KICK_ST[1] + 3), 0.6, 0.5, null); this.lost = 1.4; P.now('hanhan', P.s.lampFails === 3 ? '我们传慢一点，看清楚了再按。再来一次（按 F）！' : line, 2.8); }
  private win3() {
    const P = this.P; for (const id of [...P.posts.keys()]) P.unpost(id); P.goto('spirit'); this.sT = 0; /* 镜头见 anim：站在岛上看灯光把湖灵送回湖心 */ P.sfx('spirit'); P.ball.kick(new V(KICK_ST[0], 0.17, KICK_ST[1] + 1), 0.7, 0.8, () => P.ball.foot());
    P.now('beibei', '三盏都亮了！', 1.8); P.giveLeaf('oudi'); P.then('jiaxun', '八片叶子……全都亮了！', 2.4); P.then('paipai', '它看见了。它跟着灯光回家了。', 2.8); P.then('hanhan', '湖面上……出现了一条路！', 2.4);
    const l = P.g.leader.pos; P.g.cinematic = { t: 0, dur: 7, from: l.clone().add(new V(3, 3.2, 3)), to: P.W(5, -40, 5.5), look: P.W(-8, -40, -0.2) };
  }
  private openRoad() { const P = this.P; if (!P.sh.starRoad.visible && this.sT > 0) P.sfx('road'); P.sh.starRoad.visible = true; P.sh.gates.star.setOpen(true); }
  e() {
    const P = this.P, s = P.s; if (s.stage === 'spirit') { if (P.dist(STONE) < 1.8) { s.stone = true; P.sfx('stone'); P.save(); P.progress(); P.now('tangtuan', '点灯人的笔记石：「最小的那个钻进去了。我们在外面一直喊他的名字。」', 5); P.then('jiashuo', '和我们一样！', 1.8); return true; } return false; }
    if (s.stage !== 'lamps' || this.relay) return false;
    if (P.dist([BENCH[0] + 0.4, BENCH[1] + 0.4]) < 2.4) { if (s.beam.done) { P.now(P.g.active, '试过了：弯的反光碗把光收成一束，照得最远。', 2.4); return true; } P.g.ui.clearLines(); beamTest(P, (i) => this.show(i), () => { P.now('oudi', '原来要把光收拢，别让它乱跑！', 2.2); P.then('hanhan', '去给三盏灯也装上。', 1.8); }); return true; }
    if (LAMPS.some((l) => P.dist(l) < 2.2)) { if (!s.beam.done) { P.now(P.g.active, '灯亮着，可是光散开了，照不远。先去台子那边试试办法。', 2.8); P.err(); } else if (!s.backs) this.backsPanel(); else P.now('hanhan', '开关太高了，要用球砸。按 F 我来喊口令。', 2.2); return true; }
    return false;
  }
  f() {
    const P = this.P, s = P.s, R = this.relay; if (s.stage !== 'lamps') return false;
    if (R) { if (R.phase === 'count') return true; if (R.pressed) return true; if (R.t < this.legT - this.win) this.miss('早了一点。等球飞到灯那里再按。再来一次（按 F）。'); else R.pressed = true; return true; }
    if (!s.backs) { P.now('hanhan', s.beam.done ? '先给三盏灯装上反光碗。' : '光照不远，先想办法让灯照得更远。', 2.2); P.err(); return true; }
    if (P.g.active !== 'hanhan') { P.now(P.g.active, '大家一起做的事，要涵涵来喊（按 2 换涵涵）。', 2.2); P.err(); return true; }
    if (!s.order) { P.g.ui.clearLines(); this.orderPanel(); return true; }
    if (!this.ready()) { this.guard(); P.now('hanhan', '等一等，还有人没站好。', 1.6); return true; }
    if (this.lost > 0) return true; P.g.ui.clearLines(); P.progress(); this.relay = { phase: 'count', t: -0.3, beat: 0, k: 0, pressed: false, first: 0 }; return true;
  }
  anim(dt: number, t: number) {
    const s = this.P.s; this.lamps.forEach((l) => { l.bowl.visible = s.backs; l.beam.visible = l.on > 0; const m = l.bulb.material as THREE.MeshStandardMaterial; m.emissiveIntensity = l.on ? 1.6 : ['lamps'].includes(s.stage) ? 0.5 : 0.05; (l.beam.material as THREE.MeshBasicMaterial).opacity = 0.14 + Math.sin(t * 2) * 0.03; });
    const P0 = this.P, g = this.spirit, bob = Math.sin(t * 1.2) * 0.18; if (this.relay) P0.direct([10.3, 6.9, -45.7], [-1.9, 0.4, -48.5]); if (this.sT >= 0 && this.sT < 8.6) P0.direct([g.position.x - 7.6, 2.7, g.position.z - 4.9], [g.position.x + 1.4, 1.5, g.position.z - 0.1]); /* 从湖面上看：湖灵在前，灯、灯塔在后 */ if (this.sT >= 0 && this.sT < 90) { this.sT += dt; if (this.sT > 9) { this.sT = 99; this.openRoad(); this.frame([8, -100], 5.4, 0.30); this.P.progress(); } }
    if (this.sT < 0) g.position.set(-11.5 + Math.sin(t * 0.8) * 2.6, 0.5 + bob, -55 + Math.sin(t * 0.37) * 2); // 看不见路，一下一下撞向岸边
    else { const u = Math.min(1, this.sT / 8) * (SPIRIT.length - 1), i = Math.min(SPIRIT.length - 2, Math.floor(u)), f = u - i; g.position.set(SPIRIT[i][0] + (SPIRIT[i + 1][0] - SPIRIT[i][0]) * f, 0.5 + bob - Math.max(0, u - 2) * 3.4, SPIRIT[i][1] + (SPIRIT[i + 1][1] - SPIRIT[i][1]) * f); }
    g.scale.set(1 + Math.sin(t * 2.4) * 0.05, 1 - Math.sin(t * 2.4) * 0.06, 1 + Math.sin(t * 2.4) * 0.05); g.visible = this.sT < 90;
  }
  step(): Step { const s = this.P.s; if (s.stage === 'done') return 'done'; if (s.stage === 'spirit') return this.sT < 90 ? 'watch' : 'exit'; return !s.beam.done ? 'beam' : !s.backs ? 'backs' : !s.order ? 'order' : 'relay'; }
  target(st: Step): XZ | null { return st === 'beam' ? BENCH : st === 'backs' ? LAMPS[2] : st === 'exit' ? STONE : st === 'order' || st === 'relay' ? LAMPS[0] : null; }
  objective(st: Step) { return { beam: '帮湖灵找到路：台子上有办法让灯照得更远', backs: '帮湖灵找到路：给灯台装上能照远的东西', order: '帮湖灵找到路：先点哪一盏？让涵涵来喊口令', relay: '接力传球点灯：涵涵喊口令，球飞到一盏灯就按一次 F', watch: '湖灵看见灯光了……', exit: '星光路通了：从岛的北边走过去', done: '第三章完成！' }[st as 'beam'] ?? ''; }
  keys(k: [string, string][]) { const s = this.P.s; if (this.relay) k.push(['F', '球到灯边就按']); else if (s.stage === 'lamps' && s.backs) k.push(['F', '涵涵喊口令']); k.push(['E', '看一看']); }
  safe(): XZ | null { return this.P.s.stage === 'lamps' ? LANDING : [8, -62]; }
}
