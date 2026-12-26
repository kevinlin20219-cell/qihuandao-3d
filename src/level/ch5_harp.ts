// Y7：石琴。北北独奏：石头先亮一遍，再照着敲 J K L（叶、月、星），只看顺序，不看快慢；三句弹完，远处的巨树把第四句接上。
// 弹成以后北北留下来一直弹：《樱花》开头四小节正好 12 秒，歇 3 秒。曲子是日本江户时代的民歌，声音现场合成。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { BIGTREE, HARP, HARP_ST, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';
import { STONES } from './ch5_sound';
import { BARS, KEYS, stoneSprite, SYM } from './ch5_hud';

const B = 0.75, F4 = 349.23, ON = 12, REST = 3;
/** 《樱花》前四小节：[第几拍, 哪块石头（3 = 巨树那边低一点的音）] */
const TUNE: [number, number][] = [[0, 0], [1, 0], [2, 1], [4, 0], [5, 0], [6, 1], [8, 0], [9, 1], [10, 2], [11, 1], [12, 0], [13, 1], [13.5, 0], [14, 3]];
interface Seq { bar: number[]; i: number; mode: 'show' | 'input' | 'wait'; t: number; k: number; fails: number; idle: number; done: () => void }
const COL = [0x3c8d4c, 0x3b78b2, 0xe0a020];

export class Harp implements Part {
  stages: Part['stages'] = ['play']; g = new THREE.Group(); at: XZ = HARP; private m: THREE.MeshStandardMaterial[] = []; private marks: THREE.Sprite[] = []; private lit = [0, 0, 0]; private seq: Seq | null = null; private collider: RAPIER.Collider | null = null; private seated = false;
  /** 自动弹：这一轮弹到第几秒 */
  clock = 0; private n = 0;
  /** 琴声被咚咚声盖住了 */
  covered = false;
  constructor(private P: Ch5Play) {
    P.root.add(this.g); P.box(0, 0.28, 0, 2, 0.12, 0.7, 0x8a5a38, 0, this.g); for (const s of [-1, 1]) P.box(s * 0.85, 0.12, 0, 0.12, 0.24, 0.6, 0x6b4a34, 0, this.g);
    [0.62, 0.52, 0.42].forEach((d, i) => { const m = P.std(0x5f6c74, COL[i], 0) as THREE.MeshStandardMaterial; this.m.push(m); P.mesh(new THREE.BoxGeometry(0.52, 0.12, d * 1.1), m, (i - 1) * 0.62, 0.42, 0, this.g); this.marks.push(stoneSprite(P, i, (i - 1) * 0.62, 1.62, -0.1, this.g)); }); P.merge(this.g);
  }
  /** 石琴搬到哪里（null = 有人背着，没有碰撞） */
  put(at: XZ, solid = true) { this.at = at; this.g.position.set(at[0], 0, at[1]); this.g.scale.setScalar(1); this.P.uncol(this.collider); this.collider = solid ? this.P.col(at[0], 0.6, at[1], 2, 1.2, 0.6) : null; }
  restore() { const P = this.P, st = P.s.stage; this.put(HARP); if (['path1', 'mirror', 'path2', 'drum', 'path3'].includes(st)) { P.place('beibei', HARP_ST); P.post('beibei', { at: HARP_ST, pose: 'hold', look: HARP }); this.clock = 0; } }
  /** 琴声正响着（北北坐在琴前，这一轮还没歇） */
  get on() { return this.auto && this.clock < ON; } get left() { return ON - this.clock; }
  private get auto() { return ['path1', 'mirror', 'path2', 'drum', 'path3'].includes(this.P.s.stage) && this.P.manned('beibei'); }
  private strike(i: number, vol = 1) { const P = this.P; if (i < 3) this.lit[i] = 1; P.snd.stone(i < 3 ? STONES[i] : F4, { at: this.at, vol }); P.fx.ring(this.at[0] + (Math.min(i, 2) - 1) * 0.62, this.at[1], i < 3 ? i : 0, { y: 0.7, k: 0.8 }); }
  // ---------- 照着敲一句 ----------
  begin(bar: number[], done: () => void) { this.seq = { bar, i: 0, mode: 'show', t: -0.5, k: 0, fails: 0, idle: 0, done }; this.P.progress(); }
  stop() { this.seq = null; this.seated = false; }
  get playing() { return !!this.seq; }
  /** 按了 J、K、L */
  note(i: number): boolean {
    const P = this.P, S = this.seq; if (!S || P.g.active !== 'beibei') { return false; } if (S.mode !== 'input') return true; S.idle = 0; this.strike(i);
    if (S.bar[S.i] === i) { if (++S.i >= S.bar.length) { S.mode = 'wait'; S.t = 0; P.progress(); } return true; }
    S.fails++; S.i = 0; S.mode = 'show'; S.t = -1.3; S.k = 0; P.err(); P.snd.soft(); P.now(S.fails % 2 ? 'beibei' : 'paipai', S.fails % 2 ? '不是这个……再听一次。' : '没关系，我陪着你，慢慢来。', 1.8); return true;
  }
  tick(dt: number) {
    const S = this.seq; if (!S) return; S.t += dt;
    if (S.mode === 'show') { while (S.k < S.bar.length && S.t >= S.k * 0.62) this.strike(S.bar[S.k++], 0.9); if (S.t > S.bar.length * 0.62 + 0.25) { S.mode = 'input'; S.idle = 0; } }
    else if (S.mode === 'input') { S.idle += dt; if (S.idle > (S.fails >= 2 ? 0.6 : 6)) this.lit[S.bar[S.i]] = Math.max(this.lit[S.bar[S.i]], 0.45 + Math.sin(S.t * 6) * 0.25); }
    else if (S.t > 0.9) { this.seq = null; S.done(); }
  }
  // ---------- 独奏这一段 ----------
  private sit() {
    const P = this.P, s = P.s; this.seated = true; P.post('beibei', { at: HARP_ST, pose: 'hold', look: HARP }); P.holdBack.clear(); for (const [id, p] of [['paipai', [1.7, 0.7]], ['hanhan', [-2, 2]], ['oudi', [2.6, 2.2]]] as ['paipai' | 'hanhan' | 'oudi', XZ][]) P.post(id, { at: p, pose: 'hold', look: HARP }); P.look(0);
    P.g.ui.clearLines(); if (s.bars === 0) { P.now(null, '（北北的手在发抖。）', 1.6); P.talk([['beibei', '大家都看着我……', 2], ['paipai', '我也害怕。我陪着你。', 2.4], ['beibei', '……嗯。', 1.2]]); P.play([[7, () => this.bar()]]); } else this.bar();
  }
  private bar() {
    const P = this.P, s = P.s, k = s.bars; if (P.s.stage !== 'play') return; P.then('paipai', ['石头亮了，看好顺序，照着敲。', '第二页！', '最后一页，有四下。'][k], 2.2);
    this.begin(BARS[k], () => { s.bars++; P.save(); P.progress(); P.snd.good(); if (s.bars === 1) P.now('beibei', '我弹出来了……', 1.8); if (s.bars === 2) P.now('oudi', '咦，这两句是一样的！', 2); if (s.bars < 3) { P.play([[1.5, () => this.bar()]]); return; } this.answer(); });
  }
  /** 巨树应了一声，把第四句接上 */
  private answer() {
    const P = this.P, T: [number, number][] = [[0, 0], [0.75, 1], [1.12, 0], [1.5, 3]]; this.seated = false; P.g.ui.clearLines(); P.now(null, '（……远处，有声音应了一声。）', 2.2); P.shot([0.6, 2.6, 5.4], [1.6, 4.6, -6], [2, 0, -40], 6.6);
    P.play([...T.map(([t, i]) => [1 + t, () => { P.snd.stone(i < 3 ? STONES[i] / 2 : F4 / 2, { at: BIGTREE, far: 200, vol: 1.2 }); P.fx.from(BIGTREE[0], BIGTREE[1]); }] as [number, () => void]), [3.6, () => { for (const id of ['paipai', 'hanhan', 'oudi'] as const) P.unpost(id); this.clock = 0; this.n = 0; P.goto('path1'); P.setSquad(P.g.squad, 'paipai'); P.now('paipai', '是那棵大树！它把第四句接上了！', 2.6); P.talk([['beibei', '我一弹，湖上的花瓣就动了。', 2.4], ['beibei', '我留在这里弹，你们快走。', 2.4]]); }], [6.5, () => P.look(-0.25)]]);
  }
  update() { const P = this.P; if (this.seated && !P.posts.has('beibei')) this.stop(); }
  locked() { return this.seated && this.P.g.active === 'beibei'; }
  e() {
    const P = this.P, w = P.g.active; if (this.seated && w === 'beibei') { if (P.busy) return true; this.stop(); for (const id of P.g.squad) P.unpost(id); P.now('beibei', '我先站起来。', 1.4); return true; } if (P.dist(this.at) > 2.6) return false;
    if (w !== 'beibei') { P.now(w, '我不会弹。北北会！', 1.8); P.err(); return true; } this.sit(); return true;
  }
  /** 花瓣路那几段：北北走开过，再坐回来 */
  resume() { const P = this.P; if (P.dist(HARP_ST) > 2.2 || P.posts.has('beibei')) return false; if (P.g.active !== 'beibei') { P.now(P.g.active, '让北北来弹。', 1.6); return true; } P.post('beibei', { at: HARP_ST, pose: 'hold', look: HARP }); this.clock = 0; this.n = 0; P.now('beibei', '我接着弹。', 1.4); return true; }
  anim(dt: number, t: number) {
    const P = this.P; this.tick(dt);
    if (this.auto && !P.busy) { const was = this.clock; this.clock += dt; if (this.clock >= ON + REST) { this.clock = 0; this.n = 0; } else if (was < 0.02) this.n = 0; while (this.n < TUNE.length && TUNE[this.n][0] * B <= this.clock) { this.strike(TUNE[this.n][1], this.covered ? 0.12 : 0.75); this.n++; } }
    const show = this.seated || !!this.seq || (P.s.stage === 'play' && P.dist(this.at) < 6); this.lit = this.lit.map((v, i) => { this.m[i].emissiveIntensity = v * 1.5; this.marks[i].position.y = 1.02 + v * 0.12 + Math.sin(t * 2 + i) * 0.015; this.marks[i].visible = show; return Math.max(0, v - dt * 2.6); });
  }
  step(): Step { return this.seated ? 'play' : 'sit'; }
  target(): XZ | null { return this.at; }
  /** 任务卡：这一句的记号和按键，敲过的变成进度 */
  line(): Task { const S = this.seq; if (!S) return { title: '北北弹琴', tip: '听一听……' }; return { title: S.mode === 'show' ? '先看石头怎么亮' : '照着敲', tip: S.mode === 'show' ? '听一听，记住顺序' : S.bar.map((i) => `${SYM[i]}[${KEYS[i]}]`).join(' '), n: [S.mode === 'show' ? 0 : S.i, S.bar.length, '敲对'] }; }
  task(st: Step): Task { const P = this.P; return st === 'play' ? this.line() : { title: '弹石头琴', tip: P.next('beibei', P.dist(HARP) < 2.6 ? '按 [E] 坐到石头琴前' : '走到石头琴旁边') }; }
  keys(k: [string, string][]) { const P = this.P; if (this.seq && P.g.active === 'beibei') SYM.forEach((n, i) => k.push([KEYS[i], n])); if (P.s.stage === 'play') { if (this.seated) k.push(['E', '站起来']); else if (P.g.active === 'beibei' && P.dist(HARP) < 2.6) k.push(['E', '弹琴']); } }
}
