// S8：实验二（灯怎样照得更远）→ 给三盏灯装反光碗 → 想好先点哪盏 → 涵涵喊口令，欧弟开球，三人接力传球点灯 → 湖灵回湖底、星光路。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import { CHARS, type CharId } from '../data/characters';
import type { Ch3Play } from './chapter3_play';
import { BENCH, EXIT_Z, KICK_ST, LAMPS, LAMP_ST, LAMP_WHO, LANDING, SPIRIT, STONE, type XZ } from './ch3_layout';
import type { Part, Step } from './ch3_state';
import { BACKS, beamTest } from './ch3_tests';

const V = THREE.Vector3, SW_Y = 2.1;
const BACK_ART = ['', '<path d="M34 12v56" stroke="#8fdbe6" stroke-width="8" stroke-linecap="round"/><path d="M34 12v56" stroke="#5f8c98" stroke-width="2" stroke-linecap="round"/>', '<path d="M56 8Q18 40 56 72" fill="none" stroke="#8f9a9c" stroke-width="11" stroke-linecap="round"/><path d="M57 12Q24 40 57 68" fill="none" stroke="#dff3f7" stroke-width="4" stroke-linecap="round"/>']; // 灯后面：什么都没有 / 平镜子 / 弯的反光碗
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
    const P = this.P; P.panel('给三盏灯装什么？', `<p class="q">${msg || '湖灵离得很远，要让它看得见'}</p><div class="cards">${BACKS.map((t, i) => `<button data-a="b${i}"><kbd class="kn">${i + 1}</kbd><svg viewBox="0 0 120 80">${BACK_ART[i]}<circle cx="66" cy="40" r="13" fill="#ffd873" stroke="#b97a00" stroke-width="2.500"/></svg>${t}</button>`).join('')}</div>`, Object.fromEntries(BACKS.map((_, i) => ['b' + i, () => {
      if (i !== 2) { P.err(); this.backsPanel(i === 0 ? '光还是散开的。换一样试试？' : '亮了一点，还是照不到湖灵那里'); return; }
      P.s.backs = true; P.sfx('metal'); P.save(); P.progress(); P.closePanel(); P.now('tangtuan', '装好了！三盏灯都有反光碗了。', 2.2); P.then('oudi', '开关那么高，用球砸！我开球，大家接力传。', 2.8); P.then('hanhan', '先点哪一盏呢？想好了，我来喊口令（按 F）。', 2.8);
    }])), 'water');
  }
  private orderPanel(msg = '') {
    const P = this.P, X = (x: number) => 150 + (x + 4) * 11, Y = (z: number) => 34 + (z + 58) * 7.2;
    const map = `<svg viewBox="0 0 340 160"><rect width="340" height="160" rx="12" fill="#2b5f8c"/><path d="M${X(-1)} 160V${Y(-46)}q10-60 70-62h120V160z" fill="#7fb06a"/><circle cx="${X(8)}" cy="${Y(-54)}" r="17" fill="#fffaf0" stroke="#cb3c18" stroke-width="5"/>${[0, 1, 2].map((i) => { const x = X(LAMPS[i][0]), y = Y(LAMPS[i][1]); return `<circle cx="${x}" cy="${y}" r="14" fill="#ffd873" stroke="#8a5a00" stroke-width="3"/><text x="${x}" y="${y + 6}" font-size="17" font-weight="700" text-anchor="middle" fill="#3c2700">${i + 1}</text>`; }).join('')}<g transform="translate(${X(-12.500)} ${Y(-55)})"><path d="M-17 2a17 17 0 0 1 34 0z" fill="#b8f0ff"/><path d="M-11 3v12M-4 3v16M4 3v13M11 3v15" stroke="#b8f0ff" stroke-width="3.500" stroke-linecap="round"/><circle cx="-5" cy="-5" r="2.200" fill="#14342a"/><circle cx="5" cy="-5" r="2.200" fill="#14342a"/><text y="37" font-size="15" text-anchor="middle" fill="#fff">湖灵</text></g><text x="${X(8)}" y="${Y(-54) + 36}" font-size="15" text-anchor="middle" fill="#14342a">灯塔</text></svg>`;
    P.panel('先点哪一盏？', `<p class="q">${msg || '要把湖灵一步一步引到灯塔来'}</p><div class="fig big">${map}</div><div class="cards tx">${[0, 1, 2].map((i) => `<button data-a="o${i}"><kbd class="kn">${i + 1}</kbd>${i + 1} 号灯</button>`).join('')}</div>`, Object.fromEntries([0, 1, 2].map((i) => ['o' + i, () => {
      if (i !== 0) { P.err(); this.orderPanel('这盏太远了，它看不见。哪盏离它最近？'); return; }
      P.s.order = true; P.save(); P.progress(); P.closePanel(); this.guard(); P.now('hanhan', '汤团守 1 号，佑佑守 2 号，北北守 3 号。欧弟开球！', 3); P.then('hanhan', '等大家站好，再按 F，我来喊。', 2.2);
    }])), 'water');
  }
  // ---------- 接力传球 ----------
  private get legT() { return this.P.s.lampFails >= 3 ? 1.7 : 1.2; }
  private get win() { return this.P.s.lampFails >= 3 ? 1.1 : 0.8; }
  private startLeg(k: number) { const R = this.relay!, P = this.P; R.phase = 'leg'; R.k = k; R.t = 0; R.pressed = false; P.ball.kick(new V(LAMPS[k][0], SW_Y, LAMPS[k][1] + 0.35), this.legT, k === 0 ? 1.4 : 1.1, null); if (k > 0) P.then(LAMP_WHO[k - 1], k === 1 ? '佑佑，接着！' : '北北，给你！', 0.9); }
  update(dt: number) {
    const P = this.P, s = P.s, R = this.relay; if (this.lost > 0) { this.lost -= dt; if (this.lost <= 0) P.ball.foot(); }
    if (s.stage === 'spirit') { if (P.local().z < EXIT_Z) P.finish(); return; } if (!R) return; R.t += dt;
    if (R.phase === 'count') {
      while (R.beat < 3 && R.t >= R.beat * 0.8) { P.g.ui.shout({ who: 'hanhan', words: ['3', '2', '开球'], step: 0.8, win: 0.8, to: 'oudi', tip: '看好球往哪里飞', now: '球飞到灯边，按 [F]' }, R.beat); P.sfx(R.beat < 2 ? 'beep' : 'go', { vol: 0.6 }); P.shout('hanhan', ['三', '二', '开球'][R.beat]); R.beat++; }
      if (R.t > 1.9) { P.g.ui.countEnd(); R.first = 0; this.startLeg(0); } return;
    }
    R.first += dt; const D = this.legT, W = this.win; P.bar(R.t < D ? `球飞向${CHARS[LAMP_WHO[R.k]].name}` : '现在按！', R.t < D ? R.t / D : 1 - (R.t - D) / W, LAMP_WHO[R.k], 'F', R.t >= D);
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
    if (R) { if (R.phase === 'count') return true; if (R.pressed) return true; if (R.t < this.legT - 0.6) this.miss('早了一点。等球飞到灯那里再按。再来一次（按 F）。'); else R.pressed = true; return true; }
    if (!s.backs) { P.now('hanhan', s.beam.done ? '先给三盏灯装上反光碗。' : '光照不远，先想办法让灯照得更远。', 2.2); P.err(); return true; }
    if (P.g.active !== 'hanhan') { P.now(P.g.active, '大家一起做的事，要涵涵来喊（按 2 换涵涵）。', 2.2); P.err(); return true; }
    if (!s.order) { P.g.ui.clearLines(); this.orderPanel(); return true; }
    if (!this.ready()) { this.guard(); P.now('hanhan', '等一等，还有人没站好。', 1.6); return true; }
    if (this.lost > 0) return true; P.g.ui.clearLines(); P.progress(); this.relay = { phase: 'count', t: -0.3, beat: 0, k: 0, pressed: false, first: 0 }; return true;
  }
  anim(dt: number, t: number) {
    const s = this.P.s; this.lamps.forEach((l) => { l.bowl.visible = s.backs; l.beam.visible = l.on > 0; const m = l.bulb.material as THREE.MeshStandardMaterial; m.emissiveIntensity = l.on ? 1.6 : 0.05; (l.beam.material as THREE.MeshBasicMaterial).opacity = 0.14 + Math.sin(t * 2) * 0.03; });
    const P0 = this.P, g = this.spirit, bob = Math.sin(t * 1.2) * 0.18; if (this.relay) P0.direct([10.9, 6.5, -45.3], [-1.9, 0.5, -47.7]); if (this.sT >= 0 && this.sT < 8.6) P0.direct([g.position.x - 7.9, 2.5, g.position.z - 5.3], [g.position.x + 1.5, 1.6, g.position.z - 0.1]); /* 从湖面上看：湖灵在前，灯、灯塔在后 */ if (this.sT >= 0 && this.sT < 90) { this.sT += dt; if (this.sT > 9) { this.sT = 99; this.openRoad(); this.frame([8, -100], 5.4, 0.30); this.P.progress(); } }
    if (this.sT < 0) g.position.set(-11.5 + Math.sin(t * 0.8) * 2.6, 0.5 + bob, -55 + Math.sin(t * 0.37) * 2); // 看不见路，一下一下撞向岸边
    else { const u = Math.min(1, this.sT / 8) * (SPIRIT.length - 1), i = Math.min(SPIRIT.length - 2, Math.floor(u)), f = u - i; g.position.set(SPIRIT[i][0] + (SPIRIT[i + 1][0] - SPIRIT[i][0]) * f, 0.5 + bob - Math.max(0, u - 2) * 3.4, SPIRIT[i][1] + (SPIRIT[i + 1][1] - SPIRIT[i][1]) * f); }
    g.scale.set(1 + Math.sin(t * 2.4) * 0.05, 1 - Math.sin(t * 2.4) * 0.06, 1 + Math.sin(t * 2.4) * 0.05); g.visible = this.sT < 90;
  }
  step(): Step { const s = this.P.s; if (s.stage === 'done') return 'done'; if (s.stage === 'spirit') return this.sT < 90 ? 'watch' : 'exit'; return !s.beam.done ? 'beam' : !s.backs ? 'backs' : !s.order ? 'order' : 'relay'; }
  target(st: Step): XZ | null { return st === 'beam' ? BENCH : st === 'backs' ? LAMPS[2] : st === 'exit' ? STONE : st === 'order' || st === 'relay' ? LAMPS[0] : null; }
  /** 球已经飞到灯边：就是现在按 */
  get fNow() { const R = this.relay; return !!R && R.phase !== 'count' && R.t >= this.legT; }
  task(st: Step): Task {
    const P = this.P, R = this.relay, n: Task['n'] = [this.lamps.filter((l) => l.on).length, 3, '灯'];
    return ({ beam: { title: '让灯照得更远', tip: '到台子旁边按 [E]，做实验' }, backs: { title: '让灯照得更远', tip: '走到一盏灯旁边，按 [E]' }, order: { title: '点亮三盏灯', tip: P.next('hanhan', '按 [F]，想想先点哪一盏') },
      relay: { title: '传球点灯', tip: R ? '球飞到灯边，就按 [F]' : !this.ready() ? '等大家站好' : P.next('hanhan', '按 [F] 喊口令'), n }, watch: { title: '湖灵看见灯光了', tip: '看湖面' }, exit: { title: '星光路亮了', tip: '绕过灯塔，沿着亮亮的路走' }, done: { title: '第三章完成！' } } as Partial<Record<Step, Task>>)[st] ?? { title: '点亮灯塔' };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s; if (this.relay) { k.push(['F', '传球']); return; }
    if (s.stage === 'lamps') { if (s.backs && P.g.active === 'hanhan') k.push(['F', s.order ? '喊口令' : '先点哪一盏']); if (P.dist([BENCH[0] + 0.4, BENCH[1] + 0.4]) < 2.4) k.push(['E', s.beam.done ? '看看台子' : '做实验']); else if (LAMPS.some((l) => P.dist(l) < 2.2)) k.push(['E', s.beam.done && !s.backs ? '装到灯上' : '看看灯']); }
    else if (P.dist(STONE) < 1.8) k.push(['E', '看石头上的字']);
  }
  safe(): XZ | null { return this.P.s.stage === 'lamps' ? LANDING : [8, -62]; }
}
