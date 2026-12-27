// Y5、Y6：三棵樱花树上的三根竹管，先后随便。每打开一根，树开花，树干上亮出一页谱子。
// 叶管（最长）：三只小兽围着树睡 → 涵涵敲大鼓把它们引开（一口气 10 秒）→ 北北悄悄走进去开叶盖。连着 3 次没赶上，派派发现苔藓小路，从背后绕，不用抢时间。
// 月管（中等）：盖子在高处，欧弟踢球；球声会吵醒小兽，要趁呼噜最响的时候踢。
// 星管（最短）：三根竹管掉在地上，先做实验一，再按叶、月、星挂回去。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { BEASTS_E, BEASTS_W, DANCE, DRUM, DRUM_ST, KICK, LEAF_TREE, MOON_LID, MOON_TREE, MOSS, RING, STAR_TREE, STOP_W, TABLE1, type XZ } from './ch5_layout';
import type { Part, PipeId, Step } from './ch5_state';
import { Beast } from './ch5_beast';
import { PIPES } from './ch5_sound';
import { pitchTest } from './ch5_tests';
import { pageSprite, symbol } from './ch5_hud';
import { option } from '../ui2/ui2';

export const PIPE_NAME: Record<PipeId, string> = { leaf: '叶管', moon: '月管', star: '星管' };
const IDS: PipeId[] = ['leaf', 'moon', 'star'], AT: Record<PipeId, XZ> = { leaf: LEAF_TREE, moon: MOON_TREE, star: STAR_TREE }, LEN = [3, 2.2, 1.5];
const DRUM_T = 10, TAP = 0.8, SNORE = 3.2, LOUD = 0.95;

export class Pipes implements Part {
  stages: Part['stages'] = ['pipes']; west: Beast[]; east: Beast[]; private pipe: Record<PipeId, { g: THREE.Group; lid: THREE.Mesh | null; m: THREE.MeshStandardMaterial; page: THREE.Sprite; sing: number }>; private ring: (RAPIER.Collider | null)[] = []; private moss: THREE.Group; private ground: THREE.Group; drum: THREE.Group; private hit = 0;
  /** 涵涵：敲对了几下；鼓声还剩几秒 */
  private taps = -1; private tapT = 0; private drumT = 0; private lift = 0; private snoreT = 0; private order: number[] = []; private snapped = false;
  constructor(private P: Ch5Play) {
    this.west = BEASTS_W.map((h) => new Beast(P, h, 1.1, Math.atan2(h[0] - LEAF_TREE[0] + 1.7, h[1] - LEAF_TREE[1]))); this.east = BEASTS_E.map((h) => new Beast(P, h, 1.05, Math.atan2(h[0] - MOON_TREE[0] - 3.4, h[1] - MOON_TREE[1]))); P.beasts.push(...this.west, ...this.east);
    const mk = (id: PipeId, i: number, dx: number, dz: number, y: number) => { const g = new THREE.Group(), [x, z] = AT[id]; g.position.set(x + dx, y, z + dz); P.root.add(g); const m = P.std(0xa9c06a, 0x86a84a, 0) as THREE.MeshStandardMaterial, o = P.mesh(new THREE.CylinderGeometry(0.16, 0.16, LEN[i], 12), m, 0, -LEN[i] / 2, 0, g); for (let k = 1; k < 4; k++) P.mesh(new THREE.TorusGeometry(0.165, 0.02, 6, 14), P.std(0x7f9a4a), 0, -LEN[i] * (k / 4), 0, g).rotation.x = Math.PI / 2; void o; const lid = id === 'star' ? null : P.mesh(new THREE.SphereGeometry(0.26, 10, 6, 0, 6.3, 0, 1.4), P.std(0x4f8a3f), 0, 0.02, 0, g); P.merge(g, lid); const page = pageSprite(P, i, x - Math.sign(dx) * 0.15, 3.05, z + 1.5); return { g, lid, m, page, sing: 0 }; };
    this.pipe = { leaf: mk('leaf', 0, 0.95, 0, 3.7), moon: mk('moon', 1, MOON_LID[0] - MOON_TREE[0], 0, MOON_LID[1]), star: mk('star', 2, 0.9, 0.35, 3.1) };
    // 大鼓
    this.drum = new THREE.Group(); this.drum.position.set(DRUM[0], 0, DRUM[1]); P.root.add(this.drum); const body = P.mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.95, 22), P.std(0xb5493a), 0, 1.15, 0, this.drum); body.rotation.x = Math.PI / 2; for (const s of [-1, 1]) { const f = P.mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.03, 22), P.std(0xf3e3c0), 0, 1.15, s * 0.49, this.drum); f.rotation.x = Math.PI / 2; P.box(s * 0.62, 0.4, 0, 0.14, 0.9, 0.9, 0x6b4a34, 0, this.drum); } P.merge(this.drum); P.col(DRUM[0], 1, DRUM[1], 1.6, 2, 1.1);
    this.moss = new THREE.Group(); P.root.add(this.moss); for (const [x, z] of MOSS) { const o = P.mesh(new THREE.CylinderGeometry(0.72, 0.8, 0.08, 12), P.std(0x6fae4a, 0x3f7a28, 0.5), x, 0.03, z, this.moss); o.castShadow = false; } this.moss.visible = false;
    P.still(P.box(STOP_W[0], 0.12, STOP_W[1], 0.9, 0.24, 0.7, 0xb9b4a4));
    // 星管树：地上三根竹管、三个钩子、实验的竹架
    this.ground = new THREE.Group(); P.root.add(this.ground); [[-2.6, -15.4, 0.6, 1], [-3.2, -19.6, 2.2, 0], [-7.6, -15.2, 1.4, 2]].forEach(([x, z, a, i]) => { const o = P.mesh(new THREE.CylinderGeometry(0.15, 0.15, LEN[i], 12), P.std(0xb9b48a), x, 0.16, z, this.ground); o.rotation.set(Math.PI / 2, 0, a); }); P.merge(this.ground);
    const [tx, tz] = TABLE1; P.still(P.box(tx, 0.72, tz, 1.9, 0.08, 0.7, 0x9a744e)); for (const s of [-1, 1]) P.still(P.box(tx + s * 0.8, 0.36, tz, 0.08, 0.72, 0.6, 0x7a5a45)); [0.8, 0.6, 0.4].forEach((h, i) => P.still(P.mesh(new THREE.CylinderGeometry(0.075, 0.075, h, 12), P.std(0xa9c06a), tx - 0.5 + i * 0.5, 0.76 + h / 2, tz))); P.col(tx, 0.6, tz, 1.9, 1.2, 0.7);
  }
  private has(id: PipeId) { return this.P.s.pipes.includes(id); }
  /** 被花瓣风送回哪里 */
  back(): XZ { return this.P.local().x < 0 ? STOP_W : [9.6, 0.4]; }
  /** 正在忙哪棵树 */
  private zone(): PipeId | null { const p = this.P.local(), z: PipeId | null = p.x < -8 ? 'leaf' : p.x > 8 ? 'moon' : p.z < -8 ? 'star' : null; if (z && !this.has(z)) return z; if (this.taps >= 0 || this.drumT > 0) return 'leaf'; return null; }
  /** 围着叶管树的一圈：小兽在，谁也挤不进去；苔藓路发现以后背后有个口子 */
  private fence(on: boolean) { if (on === this.ring.length > 0) return; for (const c of this.ring) this.P.uncol(c); this.ring = []; if (!on) return; const N = 16; for (let i = 0; i < N; i++) { const a = ((i + 0.5) / N) * Math.PI * 2, x = LEAF_TREE[0] + Math.cos(a) * RING, z = LEAF_TREE[1] + Math.sin(a) * RING; if (this.P.s.moss && Math.abs(a - Math.PI / 2) < 0.45) continue; this.ring.push(this.P.col(x, 1, z, 0.3, 2.4, ((2 * Math.PI) / N) * RING + 0.1, -a)); } }
  restore() {
    const s = this.P.s, on = !this.has('leaf'); this.west.forEach((b, i) => { b.put(on ? BEASTS_W[i] : [BEASTS_W[i][0], BEASTS_W[i][1]], on ? 'sleep' : 'calm'); b.hears = on; }); this.east.forEach((b, i) => { b.put(BEASTS_E[i], this.has('moon') ? 'calm' : 'sleep'); b.hears = !this.has('moon'); }); this.fence(false); this.fence(on); this.moss.visible = s.moss && on; this.taps = -1; this.drumT = 0;
    if (s.pipes.length >= 3 && s.stage === 'pipes') this.P.goto('play');
  }
  private open(id: PipeId) {
    const P = this.P, s = P.s, i = IDS.indexOf(id), [x, z] = AT[id]; s.pipes.push(id); P.save(); P.progress(); P.bag(); P.bar(null); this.pipe[id].sing = 2.4; P.snd.pipe(PIPES[i], 2.2, { at: AT[id], vol: 1.2 }); P.fx.ring(x, z, i, { k: 1.8, y: 1 }); P.fx.ring(x, z, i, { k: 1.2, y: 2.4 }); P.sh.bloom(4 + i, 1); P.snd.bloom({ at: AT[id] }); P.holdBack.clear();
    P.g.ui.clearLines(); const page: [Parameters<Ch5Play['now']>[0], string, number] = ['paipai', ['树干上亮出图案了！……是谱子！', '这棵树上也有一页谱子！', '又亮出一页谱子！'][s.pipes.length - 1], 2.6]; const say: Record<PipeId, [Parameters<Ch5Play['now']>[0], string, number][]> = { leaf: [['beibei', '呜——好低、好低的声音。', 2.4], page], moon: [['oudi', '进啦！它们一点也没听见！', 2.2], page], star: [['beibei', '最短的那根，声音最高。', 2.4], page] }; P.talk(say[id]);
    if (s.pipes.length >= 3) { P.then('paipai', '三页都齐了！这是石头琴的谱子！', 2.6); P.goto('play'); } else P.then('hanhan', `还差${['', '一', '两'][3 - s.pipes.length]}棵樱花树，去看看！`, 2.4);
  }
  // ---------- 叶管 ----------
  private stopDrum(back = true) { const P = this.P; this.taps = -1; this.drumT = 0; this.lift = 0; if (back) this.west.forEach((b, i) => b.go(BEASTS_W[i], 'sleep')); this.fence(true); P.holdBack.clear(); }
  private missed(why: string) { const P = this.P, s = P.s; this.stopDrum(); s.lfails++; P.err(); P.now(P.g.active, why, 2.4); const p = P.local(); if (Math.hypot(p.x - LEAF_TREE[0], p.z - LEAF_TREE[1]) < RING + 0.6) P.gustBack(STOP_W, () => P.then('hanhan', '我歇一下，再来！', 1.6)); if (s.lfails >= 3 && !s.moss) { s.moss = true; this.moss.visible = true; this.fence(false); this.fence(true); P.then('paipai', '地上有一条软软的青苔路！踩上去没有声音。', 3); P.then('beibei', '我从它们背后绕过去。', 2); } P.save(); }
  private leaf(dt: number) {
    const P = this.P, w = P.g.active, p = P.local(), dT = Math.hypot(p.x - LEAF_TREE[0], p.z - LEAF_TREE[1]); if (this.has('leaf')) return;
    if (this.taps >= 0) { if (!P.manned('hanhan') && w === 'hanhan' && !P.posts.has('hanhan')) { this.taps = -1; P.bar(null); return; } this.tapT += dt; if (w === 'hanhan') { const c = this.tapT % TAP; P.bar(this.tapNow ? '敲！' : '跟着拍子……', c / TAP, 'hanhan', 'F', this.tapNow); } else P.bar(null); return; }
    if (this.drumT > 0) {
      this.drumT -= dt; if (Math.floor((this.drumT + dt) / 0.5) !== Math.floor(this.drumT / 0.5)) { this.hit = 1; P.snd.drum({ at: DRUM }); if (Math.floor(this.drumT / 0.5) % 2) P.fx.ring(DRUM[0], DRUM[1], 0, { k: 0.8 }); }
      if (!P.posts.has('hanhan')) { this.missed('鼓声停了，它们回来了！'); return; }
      if (this.lift <= 0) P.bar(this.drumT < 3 ? '快没力气了！' : '涵涵在敲鼓，快去开盖子', this.drumT / DRUM_T, 'hanhan'); if (dT < 4.6 && w !== 'beibei' && w !== 'hanhan') { this.missed('咔嚓！踩到树枝了……要脚步最轻的人来。'); return; } if (this.drumT <= 0) { this.missed('涵涵没力气了，它们回来了！'); return; }
    }
    const inR = dT < RING + 0.4, away = this.drumT > 0 || P.s.moss; if (w === 'beibei' && inR && away) { const on = P.g.input.down('KeyE') && !P.busy; if (on || this.lift > 0) { this.lift = Math.max(0, this.lift + (on ? dt : -dt)); P.bar(on ? '北北在开叶子盖' : '按住，继续开', this.lift / 2, 'beibei', 'E', !on); if (this.lift >= 2) { this.lift = 0; this.drumT = 0; this.taps = -1; P.unpost('hanhan'); this.fence(false); this.west.forEach((b) => { b.hears = false; const c = b.mode !== 'sleep'; if (c) b.go([b.at[0] - 0.4, b.at[1] + 0.5], 'calm'); else b.mode = 'calm'; }); this.moss.visible = false; this.open('leaf'); } } }
    // 北北往里走时，别人在外面等
    P.holdBack.clear(); if (p.x < -13.5 || this.drumT > 0) for (const id of P.g.squad) if (id !== w) P.holdBack.add(id); if (w !== 'beibei' && !this.snapped && dT < RING + 1.2 && this.drumT <= 0) { this.snapped = true; P.then(w, '围得紧紧的，谁也挤不进去。', 2.2); }
  }
  private get tapNow() { const c = this.tapT % TAP; return c > TAP - 0.24 || c < 0.16 && this.tapT > TAP * 0.6; }
  // ---------- 月管 ----------
  private get snoreNow() { return this.snoreT % SNORE > SNORE - this.loud; } private get loud() { return this.P.s.mfails >= 3 ? 1.5 : LOUD; }
  private moon(dt: number) { const P = this.P, was = this.snoreNow; this.snoreT += dt; if (this.snoreNow && !was) for (const b of this.east) if (b.mode === 'sleep') { P.snd.snore({ at: b.at, vol: 1.2 }); P.fx.ring(b.at[0], b.at[1], 0, { k: 0.6, color: 0xc8c4d8 }); } if (P.g.active === 'oudi' && this.zone() === 'moon' && !P.ball.busy && !P.quietBar) P.bar(this.snoreNow ? '呼噜——！现在踢！' : '听它们打呼噜……', Math.min(1, (this.snoreT % SNORE) / (SNORE - this.loud)), 'oudi', 'Q', this.snoreNow); }
  update(dt: number) { const z = this.zone(); if (this.P.busy) return; this.leaf(dt); if (z === 'moon' && !this.has('moon')) this.moon(dt); else if (z === null && this.lift <= 0 && this.taps < 0 && this.drumT <= 0 && !this.P.quietBar) this.P.bar(null); if (z !== this.was) { this.was = z; if (z) this.greet(z); if (this.drumT <= 0 && this.taps < 0 && !this.P.quietBar) this.P.bar(null); } }
  private was: PipeId | null = null;
  private greet(z: PipeId) { const P = this.P; if (z === 'leaf') { P.then('paipai', '三只小兽围着树睡觉，中间有一根长竹管。', 3, 'in_leaf'); P.then('hanhan', '那边有一面大鼓。它们最爱跟着鼓点拍肚皮！', 3.2, 'in_leaf2'); } else if (z === 'moon') { P.then('oudi', '竹管的盖子好高！我一脚就能踢开。', 2.6, 'in_moon'); P.then('beibei', '可是球一响，它们就醒了……', 2.4, 'in_moon2'); } else { P.then('paipai', '三根竹管都掉在地上了，记号也磨掉了。', 3, 'in_star'); P.then('beibei', '哪一根的声音最高呢？架子上有三根小的，试试看。', 3.2, 'in_star2'); } }
  e() {
    const P = this.P, w = P.g.active;
    if (!this.has('leaf') && P.dist(DRUM_ST) < 1.9) { if (w !== 'hanhan') { P.now(w, '这面鼓好大。涵涵最会敲鼓，让她来！', 2.4); P.err(); return true; } if (this.taps >= 0 || this.drumT > 0) return true; P.post('hanhan', { at: DRUM_ST, pose: 'hold', look: DRUM }); this.taps = 0; this.tapT = 0; P.progress(); P.now('hanhan', '横条一变红就敲。一共敲三次！', 2.2); return true; }
    if (!this.has('leaf') && P.dist(LEAF_TREE) < RING + 0.5) { if (w !== 'beibei') P.now(w, '我一走近，它们的耳朵就动。北北脚步最轻。', 2.6); else if (this.drumT <= 0 && !P.s.moss) P.now(w, '它们围着树，我挤不进去。', 2); return true; }
    if (!this.has('star') && P.dist(TABLE1) < 2 && !P.s.pitch.done) { pitchTest(P, (i) => { P.snd.pipe([329.63, 440, 659.25][i], 1.2); P.fx.ring(TABLE1[0], TABLE1[1], i); }, () => { P.snd.good(); P.now('beibei', '我懂了！管子越短，声音越高。', 2.4); P.then('paipai', '那边树上有三个钩子，把竹管挂回去吧。', 2.6); }); return true; }
    if (!this.has('star') && P.dist(STAR_TREE) < 2.7) { if (!P.s.pitch.done) { P.now(w, '记号都磨掉了，不知道哪根挂哪里。先去架子那边试试。', 3); P.err(); return true; } this.order = []; this.hang(); return true; }
    return false;
  }
  /** 把三根竹管挂回叶、月、星三个钩子 */
  private hang(oops = false) {
    const P = this.P, k = this.order.length, want = ['声音最低', '声音不高也不低', '声音最高'][k], L = [1, 2, 0].filter((i) => !this.order.includes(i)), len = ['最长的', '不长不短的', '最短的'];
    P.panel('把竹管挂回去', `<p class="q">${oops ? '呜？声音不对。再想想刚才的三根管子。' : `${['叶子', '月亮', '星星'][k]}钩子：要${want}的。挂哪一根？`}</p><div class="fig">${hookSvg(this.order, k)}</div>` + L.map((i, n) => option('h' + i, n + 1, `${len[i]}竹管`)).join('') + '<div class="row end"><button class="alt" data-a="close">先不挂</button></div>', { close: () => P.closePanel(), ...Object.fromEntries(L.map((i) => ['h' + i, () => {
      P.snd.pipe(PIPES[i], 1, {}); if (i !== k) { P.err(); this.hang(true); return; } this.order.push(i); if (this.order.length < 2) { this.hang(); return; } this.order.push([0, 1, 2].find((q) => !this.order.includes(q))!); P.closePanel(); this.open('star');
    }])) });
  }
  q() {
    const P = this.P; if (P.g.active !== 'oudi' || this.has('moon') || P.local().x < 8) return false; if (P.ball.busy) return true; if (P.dist(KICK) > 7.5) return false; const ok = this.snoreNow; P.ball.foot(); P.g.leader.faceTo(P.W(MOON_LID[0], MOON_LID[2])); P.snd.kick(); P.bar(null);
    P.ball.kick(new THREE.Vector3(MOON_LID[0], MOON_LID[1], MOON_LID[2]), 0.85, 2, () => {
      const b = P.local(P.g.actors.oudi), home = () => P.ball.kick(new THREE.Vector3(b.x, 0.17, b.z), 0.8, 1.4, () => P.ball.foot()); P.snd.drum({ at: MOON_TREE, vol: 0.5 }, false); home();
      if (ok) { this.east.forEach((x) => { x.mode = 'calm'; x.hears = false; }); this.open('moon'); return; } P.s.mfails++; P.save(); P.err(); this.east.forEach((x) => x.turnOver()); P.snd.soft(); P.now('oudi', P.s.mfails === 3 ? '它们翻了个身。……呼噜变长了，再来！' : '砰！它们翻了个身，差点醒了。等呼噜最响再踢！', 2.8);
    }); return true;
  }
  f() {
    const P = this.P; if (this.taps < 0 || P.g.active !== 'hanhan') return false; this.hit = 1; P.snd.drum({ at: DRUM }); P.fx.ring(DRUM[0], DRUM[1], 0, { k: 0.8 }); if (!this.tapNow) { P.now('hanhan', '不急，等横条变红。', 1.4); return true; } this.tapT = 0.2; this.taps++;
    if (this.taps >= 3) { this.taps = -1; this.drumT = DRUM_T; this.fence(false); this.west.forEach((b, i) => b.go(DANCE[i], 'dance')); P.progress(); P.bar(null); P.now('hanhan', '它们跟过来了！北北，快去！', 2); } return true;
  }
  fNow() { return this.taps >= 0 && this.tapNow; }
  anim(dt: number, t: number) {
    for (const [i, id] of IDS.entries()) { const q = this.pipe[id], on = this.has(id); q.sing = Math.max(0, q.sing - dt); q.m.emissiveIntensity = (on ? 0.5 : 0) + q.sing * 0.4; q.g.rotation.z = Math.sin(t * 3 + i) * 0.02 * (1 + q.sing * 3); if (q.lid) { q.lid.visible = !on; } q.page.visible = on && !this.P.past('play'); q.page.position.y = 3.05 + Math.sin(t * 1.5 + i) * 0.08; } this.pipe.star.g.visible = this.has('star'); this.ground.visible = !this.has('star');
    this.hit = Math.max(0, this.hit - dt * 6); this.drum.scale.set(1 + this.hit * 0.05, 1, 1 - this.hit * 0.04);
  }
  step(): Step { const P = this.P, z = this.zone(); if (!z) return 'trees'; if (z === 'moon') return 'moon'; if (z === 'star') return P.s.pitch.done ? 'hang' : 'pitch'; return P.s.moss ? 'sneak' : this.taps >= 0 ? 'beat' : this.drumT > 0 ? 'sneak' : 'drum'; }
  target(st: Step): XZ | null { return st === 'trees' ? AT[IDS.find((i) => !this.has(i)) ?? 'leaf'] : st === 'drum' || st === 'beat' ? DRUM_ST : st === 'sneak' ? (this.P.s.moss ? MOSS[4] : LEAF_TREE) : st === 'moon' ? MOON_TREE : st === 'pitch' ? TABLE1 : STAR_TREE; }
  help(st: Step) { if (st === 'moon') this.P.s.mfails = Math.max(3, this.P.s.mfails); }
  task(st: Step): Task {
    const P = this.P, list = IDS.map((id) => ({ done: this.has(id), text: { leaf: '小兽围着的樱花树', moon: '盖子很高的樱花树', star: '竹管掉下来的樱花树' }[id] })), near = P.dist(LEAF_TREE) < RING + 0.4;
    return ({ trees: { title: '让三棵樱花树唱歌', tip: '三棵樱花树，先去哪棵都行', list }, drum: { title: '把小兽引开', tip: P.next('hanhan', P.dist(DRUM_ST) < 1.9 ? '按 [E] 站到大鼓前' : '走到大鼓旁边') }, beat: { title: '把小兽引开', tip: P.next('hanhan', '等横条变红，按 [F] 敲鼓'), n: [Math.max(0, this.taps), 3, '敲对'] },
      sneak: { title: '打开叶子盖', tip: P.next('beibei', near ? '按住 [E]，打开叶子盖' : P.s.moss ? '踩着青苔，绕到树背后' : '快走到樱花树下面') }, moon: { title: '踢开高处的盖子', tip: P.next('oudi', P.dist(KICK) > 7.5 ? '走近一点' : '等呼噜最响，按 [Q]') }, pitch: { title: '哪根声音最高', tip: P.dist(TABLE1) < 2 ? '按 [E] 试试三根竹管' : '走到竹架旁边' }, hang: { title: '把竹管挂回去', tip: P.dist(STAR_TREE) < 2.7 ? '按 [E] 挂竹管' : '走到挂竹管的樱花树下' } } as Partial<Record<Step, Task>>)[st] ?? { title: '' };
  }
  keys(k: [string, string][]) {
    const P = this.P, w = P.g.active; if (this.taps >= 0 && w === 'hanhan') { k.push(['F', '敲鼓']); return; } if (!this.has('leaf') && w === 'hanhan' && P.dist(DRUM_ST) < 1.9 && this.drumT <= 0) k.push(['E', '敲大鼓']); if (!this.has('leaf') && w === 'beibei' && P.dist(LEAF_TREE) < RING + 0.4 && (this.drumT > 0 || P.s.moss)) k.push(['E', '打开叶子盖']);
    if (!this.has('moon') && w === 'oudi' && P.local().x > 8 && P.dist(KICK) < 7.5) k.push(['Q', '踢球']); if (!this.has('star')) { if (P.dist(TABLE1) < 2 && !P.s.pitch.done) k.push(['E', '做实验']); else if (P.s.pitch.done && P.dist(STAR_TREE) < 2.7) k.push(['E', '挂竹管']); }
  }
}
/** 三个钩子：挂好的画上竹管，现在这个钩子亮着 */
function hookSvg(done: number[], k: number) { return `<svg viewBox="0 0 270 150" width="250"><path d="M12 16H258" stroke="#7a5a45" stroke-width="9" stroke-linecap="round"/>${[0, 1, 2].map((i) => { const x = 48 + i * 87, L = [104, 78, 54]; return `<path d="M${x} 18v14" stroke="#5b7680" stroke-width="5"/>${done.includes(i) ? `<rect x="${x - 10}" y="32" width="20" height="${L[i]}" rx="5" fill="#a9c06a" stroke="#6b7f3a" stroke-width="3"/>` : `<rect x="${x - 10}" y="32" width="20" height="60" rx="5" fill="none" stroke="${i === k ? '#cb8a00' : '#b9ad94'}" stroke-width="3" stroke-dasharray="6 5"/>`}<g transform="translate(${x + 14} 26) scale(.95)">${symbol(i, i === k ? '#cb8a00' : '#2f7a40')}</g>`; }).join('')}</svg>`; }
