// 第五章支线（用户 2026-12-27 要求加上）：四块岛之碎片、七块音符石和「森林之歌」、鼓肚兽宝宝的窝（三个人一起）、叶笛、石头琴自由弹。
// 不挡主线：不做也能通关；唱完歌以后可以慢慢逛。剧情依据：大纲 v0.2 第五章「探索」、Codex 关卡稿第五章「探索与收尾」。答错不惩罚。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { CharId } from '../data/characters';
import type { Ch5Play } from './chapter5_play';
import { DRUM2, HARP, HARP2, SEATS, floorY, type XZ } from './ch5_layout';
import { Beast } from './ch5_beast';
import { FREE_KEYS, fluteTest, SONGS, songPanel } from './ch5_side_ui';
import { FOREST7 } from './ch5_state';
import { NoteGlow } from './ch5_glow';

// ---------- 坐标（离主线的机关都在 2.6 米以上） ----------
export const ROOT_GAP: XZ = [-5.05, 44.6], MIRROR_BACK: XZ = [7.25, -35.75], LEAF_PILE: XZ = [-18.6, -5.6];
export const NEST: XZ = [-10.6, -83.2], LOOKOUT: XZ = [-6.9, -81.0], NEST_BACK: XZ = [-7.7, -76.4], MOM: XZ = [-9.0, -80.5], MOM_DANCE: XZ = [-2.7, -67.9], ZONE_R = 7.2;
/** 七块音符石，从低到高（越大的声音越低）：在哪里、多大 */
export const NOTES: { at: XZ; r: number }[] = [{ at: [7.6, -10.2], r: 0.44 }, { at: [-22.4, 5.6], r: 0.41 }, { at: [4.8, 47.6], r: 0.38 }, { at: [-11.5, -47.2], r: 0.35 }, { at: [-15.6, 17.4], r: 0.32 }, { at: [12.7, -69.6], r: 0.29 }, { at: [22.5, -5.6], r: 0.26 }];
/** 沙圈前面半圈小坑 */
export const ARC: XZ[] = NOTES.map((_, i) => { const a = Math.PI * (1 - i / 6); return [HARP[0] + Math.cos(a) * 3.05, HARP[1] + Math.sin(a) * 3.05]; });
/** 还没找到的东西在哪（按 H 时谁说什么，有配音：voice_ch5g_v001）：只用孩子见过的地标 */
const NOTE_SAY: [CharId, string][] = [['beibei', '沙圈去湖边的路上，有一块音符石。'], ['hanhan', '大鼓后面的樱花树旁，有一块音符石。'], ['paipai', '茶亭旁边，有一块音符石。'], ['hanhan', '大鼓肚兽睡觉的小岛上，有一块音符石。'], ['oudi', '木门外面，竹林边上，有一块音符石。'], ['beibei', '大树旁边，红伞那里，有一块音符石。'], ['paipai', '盖子很高的那棵樱花树后面，有一块音符石。']];
const SHARD_SAY: [CharId, string][] = [['paipai', '老树根底下，有一块岛之碎片。'], ['oudi', '小岛上的镜子后面，有一块岛之碎片。'], ['paipai', '大树后面，一个小小的窝里，有一块岛之碎片。']];
const RING_SAY: [CharId, string][] = [['beibei', '沙圈中间，有一块岛之碎片。'], ['beibei', '去沙圈，把音符石放进小坑。'], ['beibei', '回沙圈，先踩最大的那块音符石。']];
const BABY: XZ[] = [[-0.42, 0.1], [0.36, 0.22], [0.02, -0.34]];
/** 找到音符石时谁说什么 */
const GOT: [CharId, string][] = [['oudi', '咚——好低呀！它是最大的一块。'], ['hanhan', '这一块躲在草里唱歌呢。'], ['beibei', '它的声音，圆圆的。'], ['paipai', '敲一下，它就亮一下！'], ['oudi', '雾散了，它才露出来。'], ['hanhan', '大树边上也有一块！'], ['paipai', '叮！最小的，声音最高。']];
const TUNE = [440, 440, 493.88, 440, 440, 493.88, 440, 493.88, 523.25, 493.88, 440, 493.88, 440, 349.23];

export class Side5 {
  stones: { g: THREE.Group; m: THREE.MeshStandardMaterial; lit: number }[] = []; shards: { o: THREE.Group; at: THREE.Vector3 }[] = []; pits: THREE.Group; pile = new THREE.Group(); nest = new THREE.Group(); stump = new THREE.Group(); root = new THREE.Group(); mom: Beast; babies: Beast[]; blade: THREE.Mesh;
  /** 换给宝宝的花瓣团 */ ball: THREE.Mesh; private glow: NoteGlow;
  /** 叶笛还举在嘴边几秒 */ fluteT = 0; /** 正式美术接管了吹叶笛的动作（ch5_flute.ts） */ handled = false;
  /** 刚吹的那一下还剩多少（1 → 0） */ get puffK() { return this.blow / 0.55; }
  private ring: THREE.Mesh; private callT = 1; private near = 0; private under = -1; private laying = -1; private layT = 0; private q = 0; private qT = 9; private blow = 0; private stir = new Map<Beast, number>(); private echo: { t: number; i: number } | null = null;
  /** 偷偷走过去：宝宝睡着 / 要抬头了 / 抬着头 */
  phase: 'sleep' | 'warn' | 'peek' = 'sleep'; private phT = 0; private phN = 2.6; private lift = 0; private drumT = 0; fails = 0; private hintN = 0;
  /** 自由弹：哪一首、弹到第几个 */
  song = -1; private songI = 0;
  constructor(private P: Ch5Play) {
    const hold = <T extends THREE.Object3D>(o: T) => { P.root.add(o); return o; };
    // 七块音符石、七个小坑
    NOTES.forEach((n, i) => { const g = hold(new THREE.Group()), m = P.std(0x7f8a8c, 0xffb0cc, 0.2) as THREE.MeshStandardMaterial; g.name = 'ch5_note' + i; const o = P.mesh(new THREE.CylinderGeometry(n.r, n.r * 1.08, 0.13, 18), m, 0, 0.06, 0, g); o.name = 'gray'; g.position.set(n.at[0], floorY(...n.at), n.at[1]); this.stones.push({ g, m, lit: 0 }); });
    this.glow = new NoteGlow(NOTES.length); hold(this.glow.mesh); P.track(this.glow as unknown as THREE.BufferGeometry);
    this.pits = hold(new THREE.Group()); this.pits.name = 'ch5_pits'; ARC.forEach(([x, z], i) => { const o = P.mesh(new THREE.CircleGeometry(NOTES[i].r * 1.12, 18), P.std(0x5d4a3a), x, 0.012, z, this.pits); o.rotation.x = -Math.PI / 2; o.castShadow = false; });
    this.ring = P.mesh(new THREE.RingGeometry(0.5, 0.62, 30), P.glow(0xffc838, 0.85), 0, 0.05, 0); this.ring.rotation.x = -Math.PI / 2; this.ring.visible = false;
    // 四块碎片：和前几章同一个样子
    const cg = P.track(new THREE.OctahedronGeometry(0.2, 0)), cm = P.track(new THREE.MeshStandardMaterial({ color: 0x8ff0e4, emissive: 0x18a8a0, emissiveIntensity: 0.62, roughness: 0.18, metalness: 0, flatShading: true })), rg = P.track(new THREE.TorusGeometry(0.36, 0.018, 6, 36)), rm = P.glow(0xbffff0, 0.55);
    for (const [x, y, z] of [[ROOT_GAP[0], 0.44, ROOT_GAP[1]], [MIRROR_BACK[0], 0.85, MIRROR_BACK[1]], [NEST[0] + BABY[2][0] - 0.02, 0.55, NEST[1] + BABY[2][1] + 0.43], [HARP[0], 0.95, HARP[1]]]) { const o = hold(new THREE.Group()), a = new THREE.Mesh(cg, cm), b = new THREE.Mesh(cg, cm), r = new THREE.Mesh(rg, rm); a.scale.set(0.8, 1.45, 0.42); b.scale.set(0.4, 0.75, 0.24); b.position.set(0.17, -0.1, 0.04); b.rotation.z = -0.5; r.rotation.x = Math.PI / 2; r.position.y = -0.34; r.visible = z !== NEST[1] + BABY[2][1] + 0.43; /* 宝宝怀里那块不画光圈，会穿过身子 */ o.add(a, b, r); o.visible = false; this.shards.push({ o, at: new THREE.Vector3(x, y, z) }); }
    // 入口的老树根、叶子堆、窝、放哨的木桩
    this.root.position.set(ROOT_GAP[0], 0, ROOT_GAP[1]); this.root.name = 'ch5_rootgap'; hold(this.root); for (const s of [-1, 1]) { const o = P.mesh(new THREE.CylinderGeometry(0.12, 0.24, 1.1, 7), P.std(0x6b5146), s * 0.36, 0.34, -0.12, this.root); o.rotation.z = s * 0.6; } P.col(ROOT_GAP[0] - 0.25, 0.5, ROOT_GAP[1], 0.5, 1, 1.2);
    this.pile.position.set(LEAF_PILE[0], 0, LEAF_PILE[1]); this.pile.name = 'ch5_leafpile'; hold(this.pile); for (let i = 0; i < 7; i++) { const o = P.mesh(new THREE.SphereGeometry(0.17, 8, 5), P.std([0x8fbf4a, 0x5f8a3a, 0xb98a4a][i % 3]), Math.cos(i * 0.9) * 0.3, 0.05 + (i % 3) * 0.03, Math.sin(i * 0.9) * 0.24, this.pile); o.scale.set(1.3, 0.15, 0.7); o.rotation.y = i; }
    this.nest.position.set(NEST[0], 0, NEST[1]); this.nest.name = 'ch5_nest'; hold(this.nest); { const o = P.mesh(new THREE.TorusGeometry(0.95, 0.24, 8, 22), P.std(0xa58a5c), 0, 0.16, 0, this.nest); o.rotation.x = Math.PI / 2; const b = P.mesh(new THREE.CircleGeometry(0.9, 20), P.std(0xf3b7c9), 0, 0.06, 0, this.nest); b.rotation.x = -Math.PI / 2; } for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; P.col(NEST[0] + Math.cos(a) * 0.72, 0.4, NEST[1] + Math.sin(a) * 0.72, 0.6, 0.9, 0.6, -a); }
    this.stump.position.set(LOOKOUT[0], 0, LOOKOUT[1]); this.stump.name = 'ch5_stump'; hold(this.stump); P.mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.05, 14), P.std(0x9a7650), 0, 0.025, 0, this.stump); P.col(LOOKOUT[0] + 0.78, 0.3, LOOKOUT[1] - 0.16, 0.5, 0.6, 0.5, 0.6);
    this.babies = BABY.map(([x, z], i) => new Beast(P, [NEST[0] + x, NEST[1] + z], 0.5, [0.6, -0.5, 0.1][i])); this.mom = new Beast(P, MOM, 1.35, 0.35); for (const b of [...this.babies, this.mom]) { b.hears = false; b.base = b === this.mom ? 0 : 0.1; } P.beasts.push(...this.babies, this.mom);
    // 嘴边的叶笛
    { const s = new THREE.Shape(); s.moveTo(-0.1, 0); s.quadraticCurveTo(0, 0.07, 0.11, 0); s.quadraticCurveTo(0, -0.07, -0.1, 0); this.blade = P.mesh(new THREE.ShapeGeometry(s, 8), P.track(new THREE.MeshStandardMaterial({ color: 0x7fc04a, side: THREE.DoubleSide, roughness: 0.6 })), 0, 0, 0); this.blade.visible = false; this.blade.castShadow = false; }
    this.ball = P.mesh(new THREE.SphereGeometry(0.1, 12, 9), P.std(0xf3a3bd), 0, 0, 0); this.ball.visible = false;
  }
  private get s() { return this.P.s.side; }
  private once(k: string) { if (this.s.seen.includes(k)) return false; this.s.seen.push(k); this.P.save(); return true; }
  restore() { this.risen = this.s.sang; this.under = -1; this.laying = -1; this.phase = 'sleep'; this.lift = 0; this.stir.clear(); this.babies.forEach((b, i) => b.put([NEST[0] + BABY[i][0], NEST[1] + BABY[i][1]], 'calm')); this.mom.put(MOM, 'calm'); this.mom.face([MOM[0] + 1, MOM[1] + 4]); }
  /** 唱完歌、可以慢慢逛 */
  private get late() { return this.P.s.sung; } /** 沙圈中间的碎片冒出来了 */ private risen = false;
  /** 正在摆石头：先不能走动 */
  get hold() { return this.laying >= 0; }

  // ======================= 岛之碎片 =======================
  shardOn(k: number) { const P = this.P, s = this.s; if (s.shards.includes(k)) return false; return k === 0 ? P.s.woke : k === 1 ? P.s.mirror === 2 : k === 2 ? this.late : s.sang && this.risen; }
  private got(k: number) {
    const P = this.P, s = this.s; if (s.shards.includes(k)) return; P.g.leader.pickUp(this.shards[k].o); s.shards.push(k); P.save(); P.progress(); P.snd.glint(); const n = s.shards.length; P.g.ui.toast(`岛之碎片：找到 ${n} 块，一共 4 块`, 2.6);
    P.then((['hanhan', 'paipai', 'oudi', 'hanhan'] as CharId[])[n - 1], ['岛之碎片！先收进包里。', '又一块！和刚才那块能对上。', '第三块！只差一个角了。', '四块拼齐了，像一片叶子！'][n - 1], 2.4); this.all();
  }
  private all() { const s = this.s; if (s.shards.length === 4 && s.notes.length === 7 && s.flute && s.songs.length === 3 && this.once('all')) { this.P.then('hanhan', '樱花林的秘密，全都找到啦！', 2.8); } }

  // ======================= 音符石 =======================
  noteOn(i: number) { const S = this.P.s, s = this.s; if (s.notes.includes(i)) return false; return [this.P.past('gate'), S.pipes.includes('leaf'), S.woke, S.calm, this.P.past('bells'), S.sung, S.pipes.includes('moon')][i]; }
  private ringNote(i: number, vol = 0.8, k = 1) { const g = this.stones[i].g.position; this.stones[i].lit = 1; this.P.snd.stone(FOREST7[i], { at: [g.x, g.z], vol, far: 60 }); this.P.fx.ring(g.x, g.z, i / 3, { k: 0.8 * k, y: 0.25 }); }
  private pick(i: number) {
    const P = this.P, s = this.s; this.ringNote(i, 1); s.notes.push(i); P.save(); P.progress(); const n = s.notes.length; P.g.ui.toast(`音符石：找到 ${n} 块，一共 7 块`, 2.4); P.g.ui.clearLines();
    if (n === 1) { P.now('beibei', '一敲就响……是音符石！', 2.2); P.then('paipai', '前面空地上，好像有七个小坑。', 3); P.then('hanhan', '一定是给它们留的！一路找找看。', 2.6); } else P.now(...GOT[i], 2.2);
    if (n === 7) P.then('hanhan', '七块都齐了！回空地的沙圈去！', 2.6); this.all();
  }
  private get atArc() { return this.P.dist(HARP) < 5.2; } private get arcFree() { return this.P.past('path3') && this.P.s.root; }
  private lay() { const P = this.P; this.laying = 0; this.layT = 0.5; P.progress(); P.g.ui.clearLines(); P.now('hanhan', '大石头放大坑，小石头放小坑。', 2.4); }
  /** 走在石头上：踩到一块响一块；从最大的一块开始，一步一块走完 */
  private steps() {
    const P = this.P, s = this.s, p = P.local(); if (!s.laid) return; const i = ARC.findIndex(([x, z], k) => Math.hypot(p.x - x, p.z - z) < NOTES[k].r + 0.16); if (i === this.under) return; this.under = i; if (i < 0) return; this.ringNote(i, 1, 0.8); if (s.sang || P.busy) return; P.progress();
    if (i === s.step) { s.step++; if (s.step >= 7) this.sing(); } else if (i !== s.step - 1) { if (s.step > 0) { s.step = i === 0 ? 1 : 0; P.now('beibei', '没关系，从最大的重新走。', 2); } else if (this.once('step')) P.now('beibei', '先踩最大的那一块。', 1.8); }
  }
  private sing() {
    const P = this.P, s = this.s; s.sang = true; s.step = 7; P.save(); P.progress(); P.g.ui.clearLines(); const T = P.tree as unknown as { song: number; songN: number; band: number; lastQ: number };
    P.now(null, '（远处的大树听见了，跟着唱了起来。）', 3); P.shot([0, 2.6, 6.2], [2.6, 5.2, 7.4], [0, 0.6, -6], 8.5);
    P.play([[1, () => { T.song = 0; T.songN = 0; T.band = 0; T.lastQ = -1; P.fx.gust([0.2, 0.9], 2.4); for (const id of P.g.squad) P.g.actors[id].playOnce?.('cheer'); }], [3.4, () => P.now('paipai', '我们走出了一首歌！', 2)], [5.8, () => P.now('beibei', '这是大树的歌……森林之歌。', 2.6)], [8.6, () => { this.risen = true; P.look(0); P.snd.glint({ at: HARP }); P.now('oudi', '快看！沙圈中间冒出东西来了！', 2.4); P.then('beibei', '我想弹弹看。石头琴在大树下。', 2.6); }]]);
  }

  // ======================= 叶笛 =======================
  private get pileOn() { return this.P.s.pipes.includes('leaf') && !this.s.flute; }
  private gotFlute() { const P = this.P; this.s.flute = true; P.save(); P.progress(); P.now('oudi', '吱——！Cool！叶子也会唱歌！', 2); P.then('beibei', '叶子一抖，声音就出来了。', 2.2); P.then('hanhan', '按 Q 吹一吹，看石头答不答应。', 2.8); P.g.ui.toast('拿到叶笛了，按 Q 吹一吹', 3); this.all(); }
  /** 吹一下：一下一个音，连着吹就是《樱花》；小兽跟着跳，最近的音符石会答应 */
  private puff() {
    const P = this.P; if (this.qT > 3) this.q = 0; const f = TUNE[this.q++ % TUNE.length]; this.qT = 0; this.blow = 0.55; this.fluteT = 1.5; const p = P.local(); P.snd.flute(f * 2); P.fx.ring(p.x, p.z, 2, { k: 0.5, y: 1.1, color: 0xb9e08a });
    let danced = false, dozing = false; for (const b of P.beasts) { const d = Math.hypot(b.at[0] - p.x, b.at[1] - p.z); if (d > 8) continue; if (b.mode === 'calm' && !(this.on && (b === this.mom || this.babies.includes(b)))) { this.stir.set(b, 4.5); b.mode = 'dance'; danced = true; } else if (b.mode === 'dance' && this.stir.has(b)) this.stir.set(b, 4.5); else if (b.mode === 'sleep') { b.turnOver(); dozing = true; } }
    if (danced && this.once('dance')) P.now('paipai', '它们跟着叶笛跳起来了！', 2); else if (dozing && this.once('doze')) P.now(P.g.active === 'beibei' ? 'paipai' : 'beibei', '嘘……小兽动耳朵了，轻一点。', 2);
    if (this.echo) return; let k = -1, bd = 60; NOTES.forEach((n, i) => { const d = P.dist(n.at); if (this.noteOn(i) && d < bd) { bd = d; k = i; } }); if (k >= 0) this.echo = { t: 0.75, i: k }; else if (NOTES.some((_, i) => this.noteOn(i)) && this.once('far')) P.then('beibei', '没有石头答应……换个地方再吹。', 2.4);
  }

  // ======================= 宝宝的窝：涵涵敲鼓、派派放哨、北北悄悄走 =======================
  /** 妈妈被鼓声请走了 */
  get on() { return this.P.posts.has('hanhan') && this.drumming; } private drumming = false;
  private get watch() { const p = this.P.posts.get('paipai'); return !!p && p.at[0] === LOOKOUT[0] && this.P.manned('paipai'); }
  private get todo() { return this.late && !this.s.shards.includes(2); }
  private get inZone() { return this.P.dist(NEST) < ZONE_R; }
  private startDrum() { const P = this.P; P.post('hanhan', { at: SEATS.hanhan!, pose: 'hold', look: DRUM2 }); this.drumming = true; this.drumT = 0; this.mom.go(MOM_DANCE, 'dance'); P.holdBack.add('oudi'); P.progress(); P.g.ui.clearLines(); P.now('hanhan', '来，跟着我的鼓跳舞吧！', 2); P.sw(this.watch ? 'beibei' : 'paipai'); }
  private startWatch() { const P = this.P; P.post('paipai', { at: LOOKOUT, pose: 'hold', look: NEST }); P.holdBack.add('oudi'); P.progress(); P.g.ui.clearLines(); P.now('paipai', '我盯着它们。我喊停，你就停！', 2.4); this.phase = 'sleep'; this.phT = 0; P.sw(this.on ? 'beibei' : 'hanhan'); }
  private stopDrum() { this.drumming = false; this.lift = 0; if (this.mom.mode === 'dance' || this.mom.mode === 'walk') this.mom.go(MOM, 'calm'); }
  private endNest() { const P = this.P; P.holdBack.delete('oudi'); for (const id of ['hanhan', 'paipai'] as CharId[]) P.unpost(id); this.stopDrum(); P.bar(null); }
  private caught() {
    const P = this.P; this.fails++; P.err(); this.lift = 0; P.bar(null); P.snd.squeak({ at: NEST }); P.g.ui.clearLines(); P.now(null, '（宝宝抬起头：咕？）', 1.4); const w = P.g.active; P.fx.gust([0.1, 0.9], 1.1); P.snd.gust(); P.float(w, NEST_BACK, 1.15, 0.7, () => { P.then('beibei', this.fails === 3 ? '我再走慢一点……' : '它看见我了。再来一次。', 1.8); if (this.fails === 3) P.then('paipai', '下次我早点喊停！', 1.6); }, 'idle'); this.phase = 'sleep'; this.phT = -1.2;
  }
  private take() {
    const P = this.P; this.lift = 0; P.bar(null); P.g.ui.clearLines(); this.phase = 'sleep'; this.phT = -9; this.babies.forEach((b) => { b.mode = 'calm'; }); this.babies[2].turnOver(); P.now(null, '（宝宝抱着花瓣团，翻了个身。）', 2.2); this.got(2);
    P.play([[2.2, () => { this.endNest(); this.back = true; }]]);
  }
  private back = false;
  private sneak(dt: number) {
    const P = this.P; if (this.back && this.mom.mode === 'calm') { this.back = false; this.mom.face(NEST_BACK); P.then('hanhan', '妈妈回来了！它在跟我们点头。', 2.4); } if (this.drumming) { if (!P.posts.has('hanhan')) { this.stopDrum(); if (this.todo) P.now('hanhan', '妈妈回窝了，再敲一次鼓！', 2); } else if (P.manned('hanhan')) { const a = this.drumT; this.drumT += dt; if (Math.floor(a / 0.75) !== Math.floor(this.drumT / 0.75)) { P.snd.drum({ at: DRUM2, vol: 0.55 }, false); if (Math.floor(this.drumT / 0.75) % 2) P.fx.ring(DRUM2[0], DRUM2[1], 0, { k: 0.6, y: 0.9 }); } } }
    if (!this.todo || P.busy) return; const live = this.on && this.watch; if (!live) { if (this.phase !== 'sleep') { this.phase = 'sleep'; this.babies.forEach((b) => { b.mode = 'calm'; }); } if (this.bar) { this.bar = false; P.bar(null); } return; }
    const w = P.g.active, a = P.g.leader, v = Math.hypot(a.vel.x, a.vel.z), me = w === 'beibei' && this.inZone; this.phT += dt * (me ? 1 : 0.5); const W = this.fails >= 3 ? 1.5 : 1.0;
    if (this.phase === 'sleep' && (this.phT > this.phN || me && P.running && this.phT > 0.4)) { this.phase = 'warn'; this.phT = P.running && me ? W * 0.4 : 0; if (me) { P.now('paipai', '停！', 1.1); P.snd.soft(); } this.babies[1].turnOver(); }
    else if (this.phase === 'warn' && this.phT > W) { this.phase = 'peek'; this.phT = 0; this.babies.forEach((b) => { b.mode = 'peek'; }); if (me) P.snd.squeak({ at: NEST, vol: 0.5 }); }
    else if (this.phase === 'peek' && this.phT > 1.5) { this.phase = 'sleep'; this.phT = 0; this.phN = 2.2 + ((this.fails * 7 + Math.floor(this.drumT)) % 4) * 0.35; this.babies.forEach((b) => { b.mode = 'calm'; }); if (me) P.now('paipai', '好，走！', 0.9); }
    if (!me) { if (this.bar) { this.bar = false; P.bar(null); } return; }
    if (this.phase === 'peek' && this.phT > 0.2 && v > 0.35) { this.caught(); return; }
    this.bar = true; const by = P.dist(NEST) < 2.05, on = by && P.g.input.down('KeyE'); if (on || this.lift > 0) { this.lift = Math.max(0, this.lift + (on ? dt : -dt)); P.bar(on ? '北北在换碎片' : '按住，继续换', this.lift / 1.8, 'beibei', 'E', !on); if (this.lift >= 1.8) this.take(); return; }
    P.bar(this.phase === 'sleep' ? '宝宝睡着了，慢慢走' : this.phase === 'warn' ? '要抬头了，快停下！' : '别动！', this.phase === 'sleep' ? Math.max(0, this.phT) / this.phN : 1, 'paipai');
  }
  private bar = false;

  // ======================= 石头琴自由弹 =======================
  private openHarp(k = -1) { const P = this.P; this.song = k; this.songI = 0; songPanel(P, k, this.s.sang, this.s.songs, { note: (i) => this.play(i), song: (n) => this.openHarp(n), close: () => { this.song = -1; P.closePanel(); } }); }
  /** 面板开着时按 A S D J K L */
  panelKeys() { if (!document.querySelector('#ch5panel .c5free')) return; FREE_KEYS.forEach((k, i) => { if (this.P.g.input.pressed('Key' + k)) this.play(i); }); }
  private play(i: number) {
    const P = this.P, k = this.song, S = SONGS[Math.max(0, k)]; P.snd.stone(S.f[i], { vol: 0.9 }); const b = document.querySelector<HTMLElement>(`#ch5panel [data-a="s${i}"]`); if (b) { b.classList.remove('hit'); void b.offsetWidth; b.classList.add('hit'); } if (k < 0) return;
    if (S.n[this.songI] !== i) return; const L = document.querySelectorAll<HTMLElement>('#ch5panel .c5n'); L[this.songI]?.classList.replace('now', 'ok'); this.songI++; L[this.songI]?.classList.add('now'); document.querySelectorAll('#ch5panel .c5st').forEach((e, n) => e.classList.toggle('next', S.n[this.songI] === n)); if (this.songI < S.n.length) return;
    if (!this.s.songs.includes(k)) this.s.songs.push(k); P.save(); P.progress(); this.song = -1; window.setTimeout(() => { if (P.g.ch5Play !== P) return; P.closePanel(); P.snd.good(); P.fx.gust([0.3, 0.8], 1.6); for (const b of P.beasts) if (b.mode === 'calm' && Math.hypot(b.at[0] - HARP2[0], b.at[1] - HARP2[1]) < 16) { b.mode = 'dance'; this.stir.set(b, 6); } P.now(...([['paipai', '好像满天的星星都亮了！'], ['beibei', '这一首，花瓣也听过。'], ['oudi', '森林之歌！北北，再来一遍！']] as [CharId, string][])[k], 2.4); this.all(); }, 700);
  }

  // ======================= 按键 =======================
  /** 主线这个键没事做的时候才轮到这里 */
  e(): boolean {
    const P = this.P, w = P.g.active, s = this.s; if (this.hold) return true;
    { const i = NOTES.findIndex((n, k) => this.noteOn(k) && P.dist(n.at) < 1.5); if (i >= 0) { this.pick(i); return true; } }
    if (this.pileOn && P.dist(LEAF_PILE) < 1.7) { fluteTest(P, () => this.gotFlute()); return true; }
    if (!s.laid && this.arcFree && this.atArc && s.notes.length) { if (s.notes.length < 7) P.now('beibei', '音符石还没找齐，再听听看。', 2.2); else this.lay(); return true; }
    if (this.todo && P.dist(SEATS.hanhan!) < Math.min(1.8, P.dist(HARP2)) && s.seen.includes('nest')) { if (this.on) return true; if (w !== 'hanhan') { P.now(w, '换涵涵来敲，妈妈才爱跳。', 2); return true; } this.startDrum(); return true; }
    if (this.todo && P.dist(LOOKOUT) < 1.5) { if (this.watch) { return true; } if (w !== 'paipai') { P.now(w, '派派的眼睛最尖，让她来看。', 2.2); return true; } this.startWatch(); return true; }
    if (this.todo && P.dist(NEST) < 2.6) { if (w !== 'beibei') P.now(w, '我的脚步太响了，让北北来。', 2.2); else if (!this.on) P.now(w, '妈妈守着窝。先请涵涵敲鼓。', 2); else if (!this.watch) P.now(w, '先让派派站上圆木片放哨。', 2); return true; }
    if (this.late && P.dist(HARP2) < 2.3) { if (w !== 'beibei') { P.now(w, '我不会弹。北北会！', 1.8); return true; } this.openHarp(); return true; }
    return false;
  }
  qKey(): boolean { if (!this.s.flute || this.hold) return false; this.puff(); return true; }
  keys(k: [string, string][]) {
    const P = this.P, w = P.g.active, s = this.s; if (this.hold || P.shout) return; const has = (key: string) => k.some(([a]) => a === key);
    if (!has('E')) {
      if (NOTES.some((n, i) => this.noteOn(i) && P.dist(n.at) < 1.5)) k.push(['E', '敲一敲']); else if (this.pileOn && P.dist(LEAF_PILE) < 1.7) k.push(['E', '挑叶子']); else if (!s.laid && this.arcFree && this.atArc && s.notes.length === 7) k.push(['E', '摆音符石']);
      else if (this.todo && w === 'hanhan' && !this.on && s.seen.includes('nest') && P.dist(SEATS.hanhan!) < 1.8) k.push(['E', '敲鼓']); else if (this.todo && w === 'paipai' && !this.watch && P.dist(LOOKOUT) < 1.5) k.push(['E', '放哨']); else if (this.todo && w === 'beibei' && this.on && this.watch && P.dist(NEST) < 2.05) k.push(['E', '换碎片']); else if (this.late && w === 'beibei' && P.dist(HARP2) < 2.3) k.push(['E', '弹琴']);
    }
    if (s.flute && !has('Q')) k.push(['Q', '吹叶笛']);
  }
  /** 正在做支线时，任务卡换成支线的 */
  task(): Task | null {
    const P = this.P, s = this.s, w = P.g.active; if (this.hold) return { title: '七块音符石', tip: '听，声音一块比一块高' };
    if (s.laid && !s.sang) return P.dist(HARP) < 9 ? { title: '走出一首歌', tip: '从最大的石头开始，一步一块', n: [s.step, 7, '踩响'] } : null;
    if (!s.laid && s.notes.length === 7 && this.arcFree && P.dist(HARP) < 9) return { title: '七块音符石', tip: this.atArc ? '按 [E] 把音符石摆进小坑' : '走到空地中间的沙圈' };
    if (this.todo && s.seen.includes('nest') && (this.on || this.watch || P.dist(NEST) < 9)) { const list = [{ done: this.on, who: 'hanhan' as CharId, text: '涵涵敲鼓' }, { done: this.watch, who: 'paipai' as CharId, text: '派派放哨' }, { done: false, who: 'beibei' as CharId, text: '北北悄悄走过去' }]; return { title: '宝宝抱着碎片', tip: !this.on ? P.next('hanhan', P.dist(SEATS.hanhan!) < 1.8 ? '按 [E] 敲鼓' : '走到大树前的鼓旁边') : !this.watch ? P.next('paipai', P.dist(LOOKOUT) < 1.5 ? '按 [E] 放哨' : '走到窝边的圆木片上') : w !== 'beibei' ? P.next('beibei', '') : P.dist(NEST) < 2.05 ? '按住 [E]，用花瓣团换碎片' : this.inZone ? '派派喊停，就站住别动' : '慢慢走到窝边', list }; }
    return this.guide();
  }
  /** 大树唱完歌、没在做哪一件支线时：任务卡写还剩几样；按 H 说离得最近的那一样在哪 */
  private guide(): Task | null {
    const s = this.s; if (!this.late || this.P.part().step() !== 'exit' || s.shards.length === 4 && s.notes.length === 7 && s.sang) return null;
    const tip = s.notes.length === 7 && !s.sang ? (s.laid ? '回沙圈，把音符石从大到小踩一遍' : '回木门里的沙圈，摆好音符石') : s.sang && !s.shards.includes(3) ? '沙圈中间，有东西冒出来了' : '按 [H]，问问下一个在哪';
    return { title: '樱花林的秘密', tip, list: [{ done: s.shards.length === 4, text: `岛之碎片 ${s.shards.length}/4` }, { done: s.notes.length === 7, text: `音符石 ${s.notes.length}/7` }, { done: false, text: '走树枝桥，去云上玩' }] };
  }
  private find(): { at: XZ; say: [CharId, string] } | null {
    const P = this.P, s = this.s, L: { at: XZ; say: [CharId, string] }[] = []; if (s.notes.length === 7 && !s.sang) return { at: HARP, say: RING_SAY[s.laid ? 2 : 1] }; if (s.sang && !s.shards.includes(3)) return { at: HARP, say: RING_SAY[0] };
    ([ROOT_GAP, MIRROR_BACK, NEST] as XZ[]).forEach((at, k) => { if (this.shardOn(k)) L.push({ at, say: SHARD_SAY[k] }); }); NOTES.forEach((n, i) => { if (this.noteOn(i)) L.push({ at: n.at, say: NOTE_SAY[i] }); });
    return L.sort((a, b) => P.dist(a.at) - P.dist(b.at))[0] ?? null;
  }
  /** 支线做到一半按 H：说支线的 */
  hint(): boolean { const T = this.task(); if (!T) return false; const P = this.P; if (T.title === '樱花林的秘密') { const f = this.find(); if (!f) return false; P.now(...f.say, 4.6); P.mark(f.at); P.fx.from(...f.at, 0xffd98a); P.progress(); return true; } const L: [CharId, string][] = T.title === '宝宝抱着碎片' ? (!this.on ? [['beibei', '它们的妈妈最爱听什么？'], ['paipai', '换涵涵，走到大树前的鼓旁按 E。']] : !this.watch ? [['hanhan', '谁的眼睛最尖？'], ['hanhan', '换派派，走到圆木片上按 E。']] : [['paipai', '听我的：喊停就停，喊走再走。'], ['hanhan', '换北北，悄悄走到窝边。']]) : this.s.laid ? [['paipai', '大石头声音低，小石头声音高。'], ['beibei', '踩那块一闪一闪的石头。']] : [['hanhan', '走到空地中间的沙圈，按 E。']]; P.now(...L[this.hintN++ % L.length], 3); P.progress(); return true; }

  // ======================= 每帧 =======================
  update(dt: number, t: number) {
    const P = this.P, s = this.s; this.look(dt, t); this.qT += dt; for (const [b, v] of [...this.stir]) { if (v - dt <= 0) { this.stir.delete(b); if (b.mode === 'dance') b.mode = 'calm'; } else this.stir.set(b, v - dt); }
    if (this.laying >= 0 && (this.layT -= dt) <= 0) { const i = this.laying; if (i < 7) { s.laid = i === 6; this.laid = i + 1; this.ringNote(i, 1); this.laying++; this.layT = i === 6 ? 0.9 : 0.42; } else { this.laying = -1; s.laid = true; s.step = 0; P.save(); P.now('beibei', '从最大的走起，一步踩一块。', 2.4); } }
    if (this.echo && (this.echo.t -= dt) <= 0) { const i = this.echo.i; this.echo = null; if (this.noteOn(i)) { this.stones[i].lit = 1; P.snd.stone(FOREST7[i], { at: NOTES[i].at, vol: 1, far: 140 }); P.fx.from(...NOTES[i].at, 0xffd98a); P.fx.ring(...NOTES[i].at, i / 3, { k: 1.1, y: 0.25 }); if (this.once('echo')) P.now('paipai', '那边有石头答应了！跟着花瓣走！', 2.6); } }
    this.sneak(dt); if (P.panelOpen || P.busy || this.hold) return; this.steps();
    for (const k of [0, 1, 3]) if (this.shardOn(k) && P.dist([this.shards[k].at.x, this.shards[k].at.z]) < 1.4) this.got(k);
    // 音符石隔一会儿自己轻轻响一声；听风铃、弹石头琴的时候不响，免得听错
    if ((this.callT -= dt) <= 0) { this.callT = 3.8; if (!['bells', 'play'].includes(P.s.stage) && !P.harp.playing && !this.on) { let k = -1, bd = 13; NOTES.forEach((n, i) => { const d = P.dist(n.at); if (this.noteOn(i) && d < bd) { bd = d; k = i; } }); if (k >= 0) { this.ringNote(k, 0.55, 0.7); if (bd < 8 && !P.g.ui.busy() && this.once('n0')) P.then('beibei', '听……有一块石头在唱歌。', 2.4); } } }
    if ((this.near -= dt) <= 0 && !P.g.ui.busy()) { this.near = 0.5;
      if (this.shardOn(0) && P.dist(ROOT_GAP) < 6 && this.once('s0')) P.then('paipai', '树根缝里，有东西一闪一闪的。', 2.4);
      else if (this.shardOn(1) && P.dist(MIRROR_BACK) < 4.6 && this.once('s1')) P.then('paipai', '镜子背后……怎么也亮亮的？', 2.4);
      else if (this.pileOn && P.dist(LEAF_PILE) < 5 && this.once('leaf')) P.then('oudi', '这堆叶子，有一片能吹响吧？', 2.4);
      else if (!s.laid && this.arcFree && s.notes.length === 7 && this.atArc && this.once('arc')) P.then('paipai', '一共七个坑，正好放七块！', 2.2);
      else if (this.P.past('path3') && !P.s.sung && P.dist(NEST) < 6.5 && this.once('early')) P.then('paipai', '嘘，宝宝刚睡着。先帮大树唱歌吧。', 2.8);
      else if (this.todo && P.dist(NEST) < 8 && this.once('nest')) { P.g.ui.clearLines(); P.then('paipai', '是一个窝！三只宝宝在睡觉。', 2.4); P.then('beibei', '最小的那只，抱着一块碎片。', 2.4); P.then('hanhan', '我敲鼓，请妈妈过来跳舞。', 2.4); P.then('paipai', '我来放哨，看宝宝有没有抬头。', 2.6); P.then('beibei', '我拿花瓣团，悄悄去换。', 2.4); } }
  }
  private laid = 0;
  /** 支线自己的东西摆在哪、亮不亮 */
  private look(dt: number, t: number) {
    const P = this.P, s = this.s; if (s.laid) this.laid = 7; else if (this.laying < 0) this.laid = 0;
    this.stones.forEach((q, i) => { const on = this.noteOn(i), set = i < this.laid; q.g.visible = on || set; const [x, z] = set ? ARC[i] : NOTES[i].at; q.lit = Math.max(0, q.lit - dt * 1.3); const next = s.laid && !s.sang && s.step === i; q.g.position.set(x, floorY(x, z) + (set ? 0.03 : -0.03), z); q.g.rotation.y = i * 1.3; q.m.emissiveIntensity = q.lit * 1.4 + (next ? 0.55 + Math.sin(t * 4) * 0.25 : on ? 0.7 + Math.sin(t * 2.1 + i) * 0.25 : 0.05); this.glow.set(i, x, floorY(x, z), z, on ? 0.95 + q.lit * 0.7 : 0); const b = 1 + q.lit * 0.06; q.g.scale.set(b, 1, b); });
    this.glow.tick(t, this.stones.some((_, i) => this.noteOn(i))); this.pits.visible = s.notes.length > 0 && !s.laid; { const n = s.laid && !s.sang && s.step < 7 && P.dist(HARP) < 16; this.ring.visible = n; if (n) { this.ring.position.set(ARC[s.step][0], 0.05, ARC[s.step][1]); this.ring.scale.setScalar((0.96 + Math.sin(t * 4) * 0.06) * NOTES[s.step].r / 0.42); } }
    this.shards.forEach((h, k) => { const on = this.shardOn(k); h.o.visible = on; if (!on) return; h.o.position.set(h.at.x, h.at.y + Math.sin(t * 1.7 + k) * (k === 2 || k === 0 ? 0.015 : 0.05), h.at.z); h.o.rotation.y = k === 2 ? 0.5 : t * 1.1 + k; h.o.scale.setScalar(k === 2 ? 0.62 : k === 0 ? 0.62 : 1); });
    { const on = this.lift > 0.05, a = P.g.leader, got = s.shards.includes(2); this.ball.visible = on || got; if (on) { const p = P.local(a), h = a.def.height, u = Math.min(1, this.lift / 1.8), x = p.x + Math.sin(a.yaw) * h * 0.3, z = p.z + Math.cos(a.yaw) * h * 0.3, q = this.shards[2].at; this.ball.position.set(x + (q.x - x) * u, p.y + h * 0.5 + (0.42 - h * 0.5) * u * u, z + (q.z - z) * u); } else if (got) this.ball.position.set(this.shards[2].at.x, 0.4, this.shards[2].at.z); }
    this.blow = Math.max(0, this.blow - dt); this.fluteT = Math.max(0, this.fluteT - dt); if (this.lift > 0 || P.panelOpen || P.busy) this.fluteT = 0; if (this.handled) return; this.blade.visible = this.blow > 0; if (this.blow > 0) { const a = P.g.leader, p = P.local(a), h = a.def.height; this.blade.position.set(p.x + Math.sin(a.yaw) * h * 0.2, p.y + h * 0.66, p.z + Math.cos(a.yaw) * h * 0.2); this.blade.rotation.set(-0.35, a.yaw, Math.sin(t * 60) * 0.05); }
  }
}
