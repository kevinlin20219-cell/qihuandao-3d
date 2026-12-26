// L7：樱花石琴（派派、北北）。前一半：派派看出先后和符号，北北贴着树根听敲几下，合起来是大树的歌 → 歌声飘向齿轮小门。后一半：灯光照过来 → 派派喊哪一枝在抖，北北敲那块石头。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { BRIDGE, DOOR, HARP, LAMP, PETAL, PULSE, SAKURA, WATCH, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';

/** 0 叶 1 月 2 星：和第五章一样，J 叶、K 月、L 星 */
export const KEYS = ['KeyJ', 'KeyK', 'KeyL'], SEE = [1, 0, 2, 1], FEEL = [1, 2, 1, 2], ROUNDS3 = [[0], [2, 1], [1, 0, 2]], SHAPE = ['叶子', '月亮', '星星'], SIDE = ['左边', '中间', '右边'], COL = [0x6fae5a, 0xf2d27a, 0x9fc4ee];
export const shape = (c: CanvasRenderingContext2D, k: number, x: number, y: number, r: number) => { c.save(); c.translate(x, y); c.scale(r, r); c.beginPath(); c.fillStyle = ['#3c8d4c', '#e0a21c', '#4f7fc8'][k] ?? '#c8552a'; if (k === 0) { c.moveTo(-0.7, 0.8); c.bezierCurveTo(-1.1, -0.5, 0, -1, 0.95, -0.95); c.bezierCurveTo(0.95, 0.3, 0.2, 1, -0.7, 0.8); } else if (k === 1) { c.arc(0, 0, 0.95, 0.9, 5.4); c.bezierCurveTo(-0.35, -0.5, -0.35, 0.5, 0.59, 0.74); } else for (let i = 0; i < 10; i++) { const a = (i * Math.PI) / 5 - Math.PI / 2, q = i % 2 ? 0.45 : 1; c.lineTo(Math.cos(a) * q, Math.sin(a) * q); } c.closePath(); c.fill(); c.restore(); };
const petals = (c: CanvasRenderingContext2D, n: number, x: number, y: number, r: number) => { for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 - Math.PI / 2; c.save(); c.translate(x + Math.cos(a) * r * (n > 1 ? 0.95 : 0), y + Math.sin(a) * r * (n > 1 ? 0.95 : 0)); c.rotate(a + Math.PI / 2); c.fillStyle = '#f08ab4'; c.strokeStyle = '#b8406f'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, r * 0.75); c.bezierCurveTo(r * 0.75, 0, r * 0.5, -r * 0.8, 0, -r * 0.5); c.bezierCurveTo(-r * 0.5, -r * 0.8, -r * 0.75, 0, 0, r * 0.75); c.fill(); c.stroke(); c.restore(); } };
export class Cherry implements Part {
  stages: Part['stages'] = ['isles']; private bars: THREE.Mesh[] = []; private barM: THREE.MeshStandardMaterial[] = []; /** 石琴上的小圆牌（正式美术把图案刻在石头上，就不用它） */ tags3: THREE.Sprite[] = []; private hit = [0, 0, 0]; private twigs: THREE.Group[] = []; private shake = [0, 0, 0]; private blooms: THREE.InstancedMesh; private bm: THREE.MeshStandardMaterial; private signs: THREE.Sprite[] = []; private pulse: THREE.Mesh; private pulseT = 0; private cnt = 0; private showT = -1; private show: number[] = []; private got = 0; private hintT = 0; private hintK = 0; private beam: THREE.Mesh; private quiet = 0; private petals: THREE.InstancedMesh; private fly = -1; private open = 0; private M = new THREE.Matrix4();
  constructor(private P: Ch7Play) {
    // 樱花树：树干、三根大枝（左中右），花
    const [x, z] = SAKURA, bark = 0x6b4438; P.still(P.mesh(new THREE.CylinderGeometry(0.4, 0.62, 3, 9), P.std(bark), x, 1.5, z)); P.col(x, 1.3, z, 1.1, 2.6, 1.1); this.bm = P.std(0xf4b6cb, 0xe86a9a, 0.12); const n = 14, bg = P.track(new THREE.IcosahedronGeometry(1, 1)); this.blooms = new THREE.InstancedMesh(bg, this.bm, n); this.blooms.castShadow = true; P.group('sky').add(this.blooms); for (let i = 0; i < n; i++) { const a = i * 2.4, r = 1.9 * Math.sqrt(i / n), s = 0.75 + ((i * 7) % 5) * 0.1; this.blooms.setMatrixAt(i, this.M.makeScale(s, s * 0.8, s).setPosition(x + Math.sin(a) * r + 0.3, 4.3 + (1 - i / n) * 0.9, z - 0.7 + Math.cos(a) * r)); }
    for (let i = 0; i < 3; i++) { const g = new THREE.Group(); g.position.set(x - 0.2, 2.5 + (i === 1 ? 0.35 : 0), z + 0.2); P.group('sky').add(g); this.twigs.push(g); const dx = [-1.9, -0.55, 0.95][i], dy = [0.35, 0.55, 0.35][i], dz = [0.9, 1.7, 1.7][i], L = Math.hypot(dx, dy, dz), o = P.mesh(new THREE.CylinderGeometry(0.06, 0.12, L, 6), P.std(bark), dx / 2, dy / 2, dz / 2, g); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(dx, dy, dz).normalize()); for (let k = 0; k < 4; k++) P.mesh(new THREE.IcosahedronGeometry(0.34, 1), this.bm, dx * (0.75 + k * 0.1) + (k % 2) * 0.24, dy + 0.1 + (k >> 1) * 0.2, dz * (0.8 + k * 0.07), g); }
    // 三块石琴：叶、月、星
    const [hx, hz] = HARP; for (let i = 0; i < 3; i++) { const m = P.std(0x8b97a1, COL[i], 0.05), a = (i - 1) * 0.85, o = P.mesh(new THREE.BoxGeometry(0.72, 0.9 + i * 0.16, 0.42), m, hx + a, 0.45 + i * 0.08, hz + 0.1 - Math.abs(i - 1) * 0.12); o.rotation.y = -(i - 1) * 0.3; this.bars.push(o); this.barM.push(m); this.tags3[i] = P.sign((c) => { c.fillStyle = '#fdf6e4'; c.beginPath(); c.arc(64, 64, 60, 0, 7); c.fill(); c.lineWidth = 6; c.strokeStyle = '#b98f58'; c.stroke(); shape(c, i, 64, 64, 36); }, 128, 128, 0.42, hx + a, 1.35 + i * 0.16, hz + 0.1); } P.col(hx, 0.6, hz, 2.7, 1.2, 0.6);
    // 四块花瓣石：花瓣几片就是第几个；派派看过才显出来
    const pos = [2, 0, 3, 1]; pos.forEach((k, i) => { const px = PETAL[0] - 1.35 + i * 0.9, pz = PETAL[1] - Math.abs(i - 1.5) * 0.12; P.still(P.mesh(new THREE.DodecahedronGeometry(0.42, 0), P.std(0x9aa39c), px, 0.3, pz)); this.signs.push(P.sign((c) => { c.fillStyle = '#fdf6e4'; c.beginPath(); c.roundRect(4, 4, 152, 212, 26); c.fill(); c.lineWidth = 6; c.strokeStyle = '#e07aa0'; c.stroke(); petals(c, k + 1, 80, 66, 25); shape(c, SEE[k], 80, 158, 38); }, 160, 220, 1.05, px, 1.3, pz)); }); P.col(PETAL[0], 0.4, PETAL[1], 3.4, 0.9, 0.7);
    // 会跳的树根
    this.pulse = P.mesh(new THREE.TorusGeometry(0.62, 0.17, 8, 18, Math.PI), P.std(0x8a5a3c, 0xff8a3c, 0.1), PULSE[0], 0.05, PULSE[1]); P.col(PULSE[0], 0.4, PULSE[1], 1.3, 0.9, 0.3);
    // 大灯照过来的光
    { const a = new THREE.Vector3(LAMP[0], 2, LAMP[1]), b = new THREE.Vector3(SAKURA[0] - 0.6, 3.2, SAKURA[1]), d = b.clone().sub(a), L = d.length(), g = new THREE.CylinderGeometry(2.3, 0.35, L, 18, 1, true); this.beam = P.mesh(g, P.track(new THREE.MeshBasicMaterial({ color: 0xffe9a8, transparent: true, opacity: 0.13, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false })), 0, 0, 0); this.beam.position.copy(a).addScaledVector(d, 0.5); this.beam.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); this.beam.visible = false; }
    this.petals = new THREE.InstancedMesh(P.track(new THREE.CircleGeometry(0.13, 5)), P.track(new THREE.MeshBasicMaterial({ color: 0xffa9c6, side: THREE.DoubleSide })), 60); this.petals.frustumCulled = false; this.petals.visible = false; P.group('sky').add(this.petals);
  }
  restore() { this.cnt = 0; this.showT = -1; this.got = 0; this.quiet = 0; this.open = this.P.s.half.cherry === 2 ? 1 : 0; }
  /** 弹一块石头；返回第几块，没按就是 -1 */
  tap(): number { const P = this.P; if (P.g.active !== 'beibei' || P.dist(HARP) > 2.4) return -1; const i = KEYS.findIndex((k) => P.pressed(k)); if (i >= 0) this.ring(i); return i; }
  private ring(i: number) { this.hit[i] = 1; this.P.snd.harp(i, { at: HARP }); }
  key() {
    const P = this.P, s = P.s, st = this.step(), i = this.tap(); if (i < 0) return false;
    if (st === 'c_play') { const k = s.note; if (i !== SEE[k]) { this.cnt = 0; P.err(); P.snd.soft(); P.now('beibei', '不是这块。这一个，再来。', 1.8); return true; } this.cnt++; P.progress(); if (this.cnt < FEEL[k]) return true; this.cnt = 0; s.note = k + 1; P.save(); if (s.note === 4) this.sung(); return true; }
    if (st === 'c_see' || st === 'c_hear') { P.now('beibei', '还不知道该怎么弹呢。', 1.6); return true; }
    if (st === 'c_find' && this.showT < 0) { this.quiet = 0; const want = ROUNDS3[s.round]; if (i !== want[this.got]) { P.err(); P.snd.soft(); P.now('paipai', '不是那枝。再看一次！', 1.8); this.begin(1.6); return true; } this.shake[i] = 0.5; if (++this.got < want.length) return true; s.round++; P.save(); P.progress(); this.got = 0; P.snd.good(); if (s.round >= 3) this.bloom(); else { P.now('paipai', s.round === 1 ? '对了！这次有两枝。' : '最后一次，有三枝！', 1.8); this.begin(1.9); } }
    return true;
  }
  /** 大树的歌弹完了，花瓣飘向齿轮小门 */
  private sung() { const P = this.P; this.fly = 0; P.shot([12.5, 3.4, -5.4], [11.4, 5, -9], [20, 1.6, -20], 3.6); P.play([[0.3, () => { [1, 0, 0, 2, 1, 1].forEach((k, i) => setTimeout(() => this.P.g.ch7Play === P && P.snd.harp(k), i * 260)); P.now('beibei', '这就是大树的歌！', 1.8); }], [2.2, () => P.now('paipai', '花瓣飞过去了，往齿轮小门。', 2)], [3.7, () => P.teams.sent('cherry')]]); }
  private bloom() { const P = this.P; P.play([[0.6, () => { this.open = Math.max(this.open, 0.01); P.now('paipai', '全都开了！', 1.6); P.snd.glow(); }], [2.2, () => P.teams.finish('cherry', [['beibei', '我来打拍子，大家就不会乱。', 2.6]])]]); }
  /** 派派看着花枝，一枝一枝喊 */
  private begin(wait = 0.6) { this.show = ROUNDS3[this.P.s.round].slice(); this.got = 0; this.showT = -0.001 + 100; this.wait = wait; this.idx = 0; }
  private wait = 0; private idx = 0;
  q() {
    const P = this.P, s = P.s, w = P.g.active, st = this.step(); if (w !== 'paipai') return false;
    if (s.half.cherry === 0 && P.dist(PETAL) < 2.4) { if (!s.seen) { s.seen = true; P.save(); P.progress(); P.snd.good(); P.talk([['paipai', '石头上有花瓣，一片到四片。', 2.6], ['paipai', '几片，就是第几个！', 2], ['paipai', '月亮、叶子、星星、月亮。', 2.6]]); } else P.now('paipai', '月亮、叶子、星星、月亮。', 2.6); return true; }
    if (st === 'c_look') { if (P.dist(WATCH) > 1.7) { P.now('paipai', '站到树下面，才看得清。', 1.8); return true; } P.post('paipai', { at: WATCH, pose: 'observe', look: SAKURA }); P.g.actors.paipai.holding = true; P.progress(); P.now('paipai', '我看着！哪枝在抖，我就喊。', 2); P.then('beibei', '我听你的，敲那一块。', 1.8); this.begin(3.6); return true; }
    if (st === 'c_find') { this.begin(0.4); return true; } if (s.half.cherry === 0) { P.now('paipai', '那边有几块石头，我去看看。', 2); return true; } return false;
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (P.dist(PULSE) < 2) { if (w !== 'beibei') { P.now(w, '树根好像在动……让北北来听。', 2.2); P.err(); return true; } this.pulseT = 0.01; P.now('beibei', '嘘……我数一数。', 1.4); P.g.actors.beibei.faceTo(P.W(...PULSE)); let t = 1.5; const L: [number, () => void][] = []; FEEL.forEach((n) => { for (let i = 0; i < n; i++) { L.push([t, () => { P.snd.pulse(); this.beat = 1; }]); t += 0.42; } const txt = n === 1 ? '一下。' : '两下。'; L.push([t, () => P.now('beibei', txt, 0.9)]); t += 0.85; }); L.push([t, () => { if (!s.heard) { s.heard = true; P.save(); P.progress(); P.snd.good(); P.talk([['beibei', '一下，两下，一下，两下。', 2.4], ['beibei', '像心跳，也像拍子。', 1.8]]); } }]); P.play(L); return true; }
    if (P.dist(HARP) < 2.4) { P.now(w, w === 'beibei' ? '按 J、K、L，敲三块石头。' : '北北敲得最好听，让她来。', 2.2); return true; } if (P.dist(PETAL) < 2.4) { P.now(w, w === 'paipai' ? '按 Q，仔细看看。' : '让派派来看，她眼睛尖。', 2); return true; } return false;
  }
  private beat = 0; private faced = false;
  update(dt: number) {
    const P = this.P, st = this.step(); if (st !== 'c_find') { this.showT = -1; return; } if (P.busy || P.panelOpen) return; if (this.show.length === 0) this.begin(0.8);
    if (!this.faced && P.near('beibei', HARP, 2.4)) { this.faced = true; P.look(-0.75); } if (P.g.active !== 'beibei') this.faced = false; // 走到石琴旁：镜头转向樱花树
    if (this.showT >= 0) { if ((this.wait -= dt) <= 0) { if (this.idx < this.show.length) { const k = this.show[this.idx++]; this.shake[k] = 1.1; P.snd.tick({ at: SAKURA }); P.now('paipai', `${SIDE[k]}那枝！`, 1.1); this.wait = 1.25; } else { this.showT = -1; this.quiet = 0; } } } else if (P.near('beibei', HARP, 2.4) && (this.quiet += dt) > 9) this.begin(0.2);
  }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, here = s.stage === 'isles' && s.isle === 'cherry', dark = s.stage === 'fog' && P.fogPart.dark === 'cherry'; this.hintT = Math.max(0, this.hintT - dt); this.beat = Math.max(0, this.beat - dt * 3.4);
    this.hit.forEach((h, i) => { this.hit[i] = Math.max(0, h - dt * 2.2); const hint = this.hintT > 0 && this.hintK === i ? 0.6 + Math.sin(t * 6) * 0.35 : 0; this.barM[i].emissiveIntensity = Math.max(0.05, this.hit[i] * 1.2, hint, dark ? 0.25 + Math.sin(t * 5 + i) * 0.2 : 0); this.bars[i].scale.y = 1 - this.hit[i] * 0.06; });
    if (this.hintT > 0) this.hintK = this.wantKey(); this.signs.forEach((o, i) => { o.visible = s.seen && s.half.cherry === 0; o.position.y = 1.3 + Math.sin(t * 2 + i) * 0.04; }); this.pulse.scale.setScalar(1 + this.beat * 0.16 + (s.heard ? 0 : Math.max(0, Math.sin(t * 2.2)) * 0.03)); (this.pulse.material as THREE.MeshStandardMaterial).emissiveIntensity = 0.1 + this.beat * 1.1;
    this.shake.forEach((v, i) => { this.shake[i] = Math.max(0, v - dt); const k = Math.min(1, this.shake[i] * 2); this.twigs[i].rotation.set(Math.sin(t * 22) * 0.1 * k, Math.sin(t * 17) * 0.06 * k, Math.sin(t * 25 + 1) * 0.1 * k); this.twigs[i].scale.setScalar(1 + k * 0.08); });
    this.beam.visible = s.half.gear >= 1 && s.half.cherry < 2 && P.sh.place === 'sky' && s.stage === 'isles'; if (this.open > 0) this.open = Math.min(1, this.open + dt * 0.6); this.bm.emissiveIntensity = dark ? 0.02 : 0.12 + this.open * 0.42 + (this.beam.visible ? 0.15 : 0);
    if (this.fly >= 0) { this.fly += dt * 0.24; this.petals.visible = this.fly < 1.4; for (let i = 0; i < 60; i++) { const u = Math.max(0, Math.min(1, this.fly * 1.3 - (i / 60) * 0.55)), a = i * 2.4 + t * 2; const o = new THREE.Object3D(); o.position.set(HARP[0] + (DOOR[0] - HARP[0]) * u + Math.sin(a) * (0.6 + u * 1.1), 1.4 + Math.sin(u * Math.PI) * 4 + Math.cos(a) * 0.5, HARP[1] + (DOOR[1] - HARP[1]) * u); o.rotation.set(a, a * 0.7, 0); o.scale.setScalar(u > 0 && u < 1 ? 1 : 0); o.updateMatrix(); this.petals.setMatrixAt(i, o.matrix); } this.petals.instanceMatrix.needsUpdate = true; if (this.fly > 1.4) this.fly = -1; } void here;
  }
  /** 现在该敲哪一块（第三级提示用） */
  wantKey() { const s = this.P.s; return this.step() === 'c_play' ? SEE[Math.min(3, s.note)] : ROUNDS3[Math.min(2, s.round)][Math.min(this.got, ROUNDS3[Math.min(2, s.round)].length - 1)]; }
  help(st: Step) { if (st === 'c_play' || st === 'c_find') { this.hintT = 12; this.hintK = this.wantKey(); } }
  step(): Step { const P = this.P, s = P.s; return P.teams.idle('cherry') ?? (s.half.cherry === 0 ? (!s.seen ? 'c_see' : !s.heard ? 'c_hear' : 'c_play') : P.manned('paipai') ? 'c_find' : 'c_look'); }
  target(st: Step): XZ | null { return st === 'c_see' ? [PETAL[0], PETAL[1] + 1.3] : st === 'c_hear' ? [PULSE[0], PULSE[1] - 1] : st === 'c_play' || st === 'c_find' ? [HARP[0], HARP[1] - 1.1] : st === 'c_look' ? WATCH : st === 'fin' ? BRIDGE.cherry.q : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'wait' || st === 'fin') return P.teams.idleTask('cherry', st); const at = P.dist(HARP) < 2.4;
    if (st === 'c_see') return { title: '找出大树的歌', tip: P.next('paipai', P.dist(PETAL) < 2.4 ? '按 [Q] 仔细看石头' : '走到四块小石头旁') }; if (st === 'c_hear') return { title: '找出大树的歌', tip: P.next('beibei', P.dist(PULSE) < 2 ? '按 [E] 贴着树根听' : '走到会动的树根旁') };
    if (st === 'c_play') return { title: '弹出大树的歌', tip: P.next('beibei', at ? 'J 叶子　K 月亮　L 星星' : '走到三块石琴旁'), n: [s.note, 4, '弹对'] }; if (st === 'c_look') return { title: '哪一枝花在抖？', tip: P.next('paipai', P.dist(WATCH) < 1.7 ? '按 [Q] 看着花枝' : '走到樱花树下') };
    return { title: '听派派喊，敲石头', tip: P.next('beibei', at ? 'J 左边　K 中间　L 右边' : '走到三块石琴旁'), n: [s.round, 3, '轮'] };
  }
  keys(k: [string, string][]) { const P = this.P, st = this.step(), w = P.g.active; if (w === 'paipai' && ((st === 'c_see' && P.dist(PETAL) < 2.4) || (st === 'c_look' && P.dist(WATCH) < 1.7))) k.push(['Q', '仔细看']); if (w === 'beibei' && st === 'c_hear' && P.dist(PULSE) < 2) k.push(['E', '听']); if (w === 'beibei' && P.dist(HARP) < 2.4 && (st === 'c_play' || st === 'c_find')) k.push(['J K L', st === 'c_play' ? '叶 月 星' : '左 中 右']); }
}
