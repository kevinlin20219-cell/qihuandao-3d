// Y10：回声巨树（很老的垂枝樱花）。撒花瓣找出还在轻轻动的那条树根 → 四个声部一个一个加进来：涵涵敲鼓、北北弹琴、欧弟和派派吹竹管 → 涵涵把「带头」交给北北，北北敲石头数 3、2、1 → 花全开。
// 错一拍，树枝晃一下，只补这一个声部；已经加进来的会自己一直响。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { ALL, BIGTREE, DRUM2, HARP2, LIVE_ROOT, MAT, PIPE_L, PIPE_R, ROOTS, SEATS, STONE, SUIKIN, TEA, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';
import { PIPES, STONES } from './ch5_sound';
import { ZONES } from './chapter5_shell';

const ORDER: CharId[] = ['hanhan', 'beibei', 'oudi', 'paipai'], WHAT: Partial<Record<CharId, string>> = { hanhan: '涵涵敲鼓', beibei: '北北弹琴', oudi: '欧弟吹竹管', paipai: '派派吹竹管' }, Q = 0.75, LAST = [0, 1, 2, 1];
/** 自己写的「森林之歌」：[第几拍, 频率] */
const SONG: [number, number][] = [[0, 659.25], [1, 523.25], [1.5, 493.88], [2, 440], [3, 493.88], [4, 523.25], [5, 440], [6, 349.23], [7, 329.63], [8, 440], [9, 493.88], [10, 523.25], [11, 659.25], [12, 493.88], [13, 523.25], [14, 440], [15, 440]];
/** 唱完歌，鼓肚兽们歇在大树左边的草地上（彼此隔开，不挤在一起） */
const REST: XZ[] = [[-12.5, -68.4], [-9.8, -69.7], [-7.3, -68.3], [-4.8, -69.6], [-13.2, -71.6], [-10.3, -73.1], [-4.5, -72.0]];
export class BigTree implements Part {
  stages: Part['stages'] = ['chorus', 'done']; private roots: { g: THREE.Group; p: THREE.Mesh[]; k: number; on: boolean }[]; private pipes: THREE.Group[]; private pm: THREE.MeshStandardMaterial[] = []; private sprout: THREE.Group; /** 正式模型套好以后，花盆由 ch5_hold.ts 放到佑佑手里 */ held = false; private seat: THREE.Mesh; private band = 0; private lastQ = -1; private game: { who: CharId; n: number; fails: number } | null = null; private shake = 0; private carry = false; private song = -1; private songN = 0; private chime: THREE.Group; private stoneM: THREE.MeshStandardMaterial;
  constructor(private P: Ch5Play) {
    const pg = new THREE.CircleGeometry(0.09, 5); pg.rotateX(-Math.PI / 2);
    this.roots = ROOTS.map(([x, z], i) => { const g = new THREE.Group(); g.position.set(x, 0, z); P.root.add(g); const a = Math.atan2(BIGTREE[0] - x, BIGTREE[1] - z), r = P.mesh(new THREE.CylinderGeometry(0.34, 0.55, 5.2, 9), P.std(0x6b5146), 0, 0.05, 0, g); r.rotation.set(Math.PI / 2, 0, 0); g.rotation.y = a; r.position.z = 2.2; P.still(r); const p: THREE.Mesh[] = []; for (let k = 0; k < 14; k++) { const o = P.mesh(pg, P.glow(k % 3 ? 0xf59ab8 : 0xf7bccd), ((k * 37) % 10) / 10 * 0.6 - 0.3, 0.44, (k / 14) * 2.6 - 0.2, g); o.visible = false; p.push(o); } P.col(x + Math.sin(a) * 2.6, 0.4, z + Math.cos(a) * 2.6, 0.9, 1, 3.6, a); return { g, p, k: 0, on: false, i }; });
    this.pipes = [PIPE_L, PIPE_R].map(([x, z], i) => { const g = new THREE.Group(); g.position.set(x, 0, z); P.root.add(g); const m = P.std(0xa9c06a, 0x86a84a, 0) as THREE.MeshStandardMaterial; this.pm.push(m); P.mesh(new THREE.CylinderGeometry(0.17, 0.17, i ? 1.7 : 2.6, 12), m, 0, i ? 1.1 : 1.5, 0, g); P.still(P.box(0, 0.15, 0, 0.7, 0.3, 0.5, 0x7a5a45, 0, g)); P.col(x, 0.8, z, 0.6, 1.6, 0.5); return g; });
    // 水琴窟、赏花席、笔记石、花铃
    P.still(P.mesh(new THREE.CylinderGeometry(0.5, 0.6, 0.3, 14), P.std(0x9aa09c), SUIKIN[0], 0.15, SUIKIN[1])); P.still(P.mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.04, 14), P.std(0x5a5f5c), SUIKIN[0], 0.31, SUIKIN[1])); P.still(P.mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.1, 8), P.std(0xa9c06a), SUIKIN[0] + 0.5, 0.5, SUIKIN[1])).rotation.z = 0.5;
    P.still(P.box(MAT[0], 0.02, MAT[1], 4, 0.04, 3, 0xd8485a)); P.still(P.box(MAT[0], 0.045, MAT[1], 3.5, 0.02, 2.5, 0xf3e3c0)); P.still(P.box(MAT[0], 0.14, MAT[1], 0.8, 0.16, 0.5, 0x8a5a38)); [0xf59ab8, 0xfffef8, 0x9fc06a].forEach((c, i) => { for (const s of [-1, 1]) P.still(P.mesh(new THREE.SphereGeometry(0.06, 8, 6), P.std(c), MAT[0] + s * 0.18, 0.28 + i * 0.1, MAT[1])); });
    this.stoneM = P.std(0x9aa09c, 0xffc04a, 0) as THREE.MeshStandardMaterial; const st = P.mesh(new THREE.BoxGeometry(1.1, 1.3, 0.35), this.stoneM, STONE[0], 0.6, STONE[1]); st.rotation.y = -0.5; P.col(STONE[0], 0.6, STONE[1], 1, 1.2, 0.8);
    this.seat = P.mesh(new THREE.RingGeometry(0.42, 0.62, 28), P.glow(0xffc838, 0.85), 0, 0.04, 0); this.seat.rotation.x = -Math.PI / 2; this.seat.visible = false;
    this.chime = new THREE.Group(); P.root.add(this.chime); P.mesh(new THREE.SphereGeometry(0.2, 12, 8, 0, 6.3, 0, 1.9), P.std(0xf7bccd, 0xf28ab0, 0.8), 0, 0, 0, this.chime); this.chime.visible = false;
    // 旅行幼苗：佑佑一直抱着
    this.sprout = new THREE.Group(); P.root.add(this.sprout); P.mesh(new THREE.CylinderGeometry(0.13, 0.1, 0.16, 10), P.std(0xc8693a), 0, 0, 0, this.sprout); P.mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.18, 5), P.std(0x2f7a40), 0, 0.16, 0, this.sprout); for (const s of [-1, 1, 0]) { const l = P.mesh(new THREE.SphereGeometry(0.07, 8, 5), P.std(0x6fae4a), s * 0.07, 0.25 + (s ? 0 : 0.07), 0, this.sprout); l.scale.set(1.2, 0.35, 0.7); l.rotation.z = s * 0.4; if (!s) l.name = 'third'; } P.merge(this.sprout, this.sprout.getObjectByName('third')!);
  }
  restore() {
    const P = this.P, s = P.s; this.carry = false; this.game = null; this.song = -1; this.roots.forEach((r) => { r.on = false; r.p.forEach((o) => { o.visible = false; }); }); if (!P.past('path3')) return;
    if (s.root) { P.harp.put(HARP2); P.isle.drum.position.set(DRUM2[0], 0, DRUM2[1]); this.show(LIVE_ROOT); } else this.lift();
    if (!s.sung) for (const id of s.voices) { const p = SEATS[id]!; P.place(id, p); this.stand(id); } else this.after(true);
  }
  /** 汤团背石琴，涵涵抱小鼓 */
  private lift() { this.carry = true; this.P.harp.put(this.P.harp.at, false); }
  /** 三段路都固定了：北北和茶亭的四个人走过来 */
  arrive() {
    const P = this.P; P.unpost('beibei'); P.clearPosts(); P.harp.stop(); P.harp.covered = false; P.g.ui.clearLines(); P.g.ui.fade(true); P.sh.bloom(7, 1);
    P.play([[0.5, () => { this.lift(); P.g.squad.forEach((id, i) => P.place(id, [-2.6 + (i % 2) * 1.2, -64 - Math.floor(i / 2) * 1.1])); TEA.forEach((id, i) => P.place(id, [-5.4 + (i % 2) * 1.1, -63.6 - Math.floor(i / 2) * 1.2])); P.setSquad(P.g.squad, 'beibei'); P.look(0); }],
      [1, () => { P.g.ui.fade(false); P.shot([-3, 2.4, -61.6], [3, 5.6, -61], [0, 6.5, -77], 5.6); P.now('tangtuan', '石头琴背来了，好沉……北北也来啦！', 2.8); P.talk([['paipai', '这棵树好大……可是一朵花都没开。', 2.8], ['jiaxun', '我们也来啦！小心，树枝在乱甩！', 2.4]]); }],
      [6.8, () => { P.now('beibei', '树根在抖。它想唱，只是忘了怎么开头。', 3); P.talk([['hanhan', '哪条树根里还有声音？撒把花瓣看看！', 3]]); }]]);
  }
  private show(i: number) { this.roots[i].on = true; this.roots[i].p.forEach((o) => { o.visible = true; }); }
  private stand(id: CharId) { const at = SEATS[id]!, look: XZ = { hanhan: DRUM2, beibei: HARP2, oudi: PIPE_L, paipai: PIPE_R }[id as 'hanhan'] as XZ; this.P.post(id, { at, pose: 'hold', look }); }
  private get cur(): CharId | null { return ORDER.find((id) => !this.P.s.voices.includes(id)) ?? null; }
  // ---------- 树根 ----------
  private feel(i: number) {
    const P = this.P, s = P.s, [x, z] = ROOTS[i]; this.show(i); P.snd.leaves({ at: ROOTS[i] }); if (i !== LIVE_ROOT) { P.now(P.g.active, '花瓣一动也不动。', 1.8); return; }
    s.root = true; P.save(); P.progress(); P.snd.pipe(PIPES[0], 1.6, { at: ROOTS[i] }); P.fx.ring(x, z, 0, { k: 1.4 }); P.g.ui.clearLines(); P.now(P.g.active, '花瓣在跳！声音在这条树根里！', 2.4); P.send('tangtuan', [HARP2[0] + 0.4, HARP2[1] + 1.8]);
    P.play([[2.4, () => { this.carry = false; P.harp.put(HARP2); P.isle.drum.position.set(DRUM2[0], 0, DRUM2[1]); P.snd.drum({ at: HARP2, vol: 0.6 }); P.g.squad.forEach((id, i) => { const a = P.g.actors[id]; if (P.dist(DRUM2, a) < 1.3 || P.dist(HARP2, a) < 1.7) P.float(id, [0.6 + i * 1.1, -67.4], 0.7, 0.4, undefined, 'idle'); }); P.send('tangtuan', [-3.4, -65.2]); P.now('tangtuan', '石头琴放这里！', 1.6); P.talk([['hanhan', '我先敲鼓，你们一个一个加进来。', 3]]); }]]);
  }
  // ---------- 四个声部 ----------
  private phase(id: CharId) { return id === 'hanhan' ? [2 * Q, 0] : id === 'oudi' ? [4 * Q, 0] : [4 * Q, 2 * Q]; }
  /** 离这个声部该响的那一拍还有多远（秒，0 = 正好） */
  private off(id: CharId) { const [per, at] = this.phase(id), c = (((this.band - at) % per) + per) % per; return Math.min(c, per - c); }
  private get win() { return (this.game?.fails ?? 0) >= 3 ? 0.5 : 0.34; }
  private join(id: CharId) {
    const P = this.P, s = P.s; s.voices.push(id); this.game = null; P.save(); P.progress(); P.bar(null); P.snd.good(); this.stand(id); const c = this.cur; P.g.ui.clearLines();
    P.now(id, { hanhan: '鼓声稳住了！', beibei: '……我也加进来了。', oudi: '呜——！我是最低的那根！', paipai: '呜！我是最高的那根！' }[id as 'hanhan'], 2); if (c) P.then('hanhan', { beibei: '下一个，北北的石头琴。', oudi: '下一个，欧弟的竹管。', paipai: '最后，派派的竹管。' }[c as 'beibei'], 2);
    else P.talk([['hanhan', '四个声音都有了！大家准备——', 2.2], [null, '（大家都看着涵涵。涵涵转过头，看着北北。）', 3], ['hanhan', '北北，这次听你的。', 2.2], ['beibei', '……好。我来数。', 1.8]]);
  }
  private strike(id: CharId, vol = 0.8) { const P = this.P; if (id === 'hanhan') { P.snd.drum({ at: DRUM2, vol }); P.fx.ring(DRUM2[0], DRUM2[1], 0, { k: 0.6, y: 0.9 }); } else { const i = id === 'oudi' ? 0 : 1, at = i ? PIPE_R : PIPE_L; P.snd.pipe(i ? PIPES[2] : PIPES[0], 1.1, { at, vol }); P.fx.ring(at[0], at[1], i ? 2 : 0, { k: 0.8, y: i ? 2 : 2.8 }); this.pm[i].emissiveIntensity = 1.2; } }
  /** 已经加进来的声部跟着拍子自己响 */
  private tickBand(dt: number) {
    const P = this.P, s = P.s; if (!s.root || s.sung && this.song < 0) return; this.band += dt; const q = Math.floor(this.band / (Q / 2)); if (q === this.lastQ) return; this.lastQ = q; const b = (q % 16) / 2, full = this.song >= 0;
    if (s.voices.includes('hanhan') && b % 2 === 0) this.strike('hanhan', full ? 0.9 : 0.5); if (s.voices.includes('oudi') && b % 4 === 0) this.strike('oudi', full ? 0.8 : 0.45); if (s.voices.includes('paipai') && b % 4 === 2) this.strike('paipai', full ? 0.8 : 0.45);
    if (s.voices.includes('beibei') && !P.harp.playing && !full && Number.isInteger(b)) { const i = [0, 0, 1, -1, 0, 1, 2, 1][b]; if (i >= 0) P.snd.stone(STONES[i], { at: HARP2, vol: 0.4 }); }
  }
  update(dt: number) {
    const P = this.P, s = P.s, G = this.game; if (P.busy) return;
    if (G) { if (P.g.active !== G.who || !P.posts.has(G.who)) { this.game = null; P.bar(null); } else { const [per] = this.phase(G.who), d = this.off(G.who); P.bar(d < this.win ? (G.who === 'hanhan' ? '敲！' : '吹！') : '听着拍子……', 1 - d / (per / 2), G.who, 'F', d < this.win); } }
    if (P.harp.playing && !P.posts.has('beibei')) P.harp.stop(); if (s.sung && s.stage === 'chorus') { const p = P.local(); if (p.x > 12.4 && p.z < -82) P.finish(); } else if (s.stage === 'done') { const p = P.local(); if (p.x > 13.4 && p.z < -83 && !P.panelOpen && !this.shown) { this.shown = true; P.finish(); } else if (p.x < 11) this.shown = false; }
  }
  private shown = false;
  e() {
    const P = this.P, s = P.s, w = P.g.active, c = this.cur; if (s.sung) return false;
    if (!s.root) { const i = ROOTS.findIndex((r) => P.dist(r) < 2.3); if (i >= 0) { this.feel(i); return true; } return false; }
    if (this.game) return true; if (!c) return false; const at = ORDER.find((id) => P.dist(SEATS[id]!) < 1.7); if (!at) return false;
    if (at !== c) { P.now(w, s.voices.includes(at) ? '这里已经有人了。' : '先等等，还没轮到这里。', 1.8); return true; } if (w !== c) { P.now(w, `这个圈是${WHAT[c]!.slice(0, 2)}的。`, 1.8); P.err(); return true; }
    this.stand(c); P.progress(); if (c === 'beibei') { P.now('beibei', '叶、月、星、月……', 1.6); P.harp.begin(LAST, () => this.join('beibei')); } else { this.game = { who: c, n: 0, fails: 0 }; P.now(c, c === 'hanhan' ? '横条变红就敲，敲两下！' : '横条变红就吹，吹两下！', 1.8); } return true;
  }
  q() { const P = this.P; if (P.g.active !== 'beibei' || P.s.root) return false; const i = ROOTS.findIndex((r) => P.dist(r) < 2.3); if (i < 0) return false; P.now('beibei', i === LIVE_ROOT ? '这一条……里面有一点点动静。' : '这一条很安静。', 2.2); return true; }
  f() {
    const P = this.P, s = P.s, G = this.game, w = P.g.active;
    if (G) { const d = this.off(G.who); this.strike(G.who, 1); if (d > this.win) { G.fails++; this.shake = 1; P.err(); P.now(G.who, G.fails === 3 ? '我跟着涵涵的鼓，慢一点。' : '没关系，再听一听鼓声。', 1.8); return true; } if (++G.n >= 2) this.join(G.who); return true; }
    if (s.sung || this.cur || !s.root) return false; if (w !== 'beibei') { P.now(w, '这次听北北的。', 1.6); return true; } if (P.shout) return true;
    P.call('beibei', ['3', '2', '1'], s.cfails >= 3 ? 1.1 : 0.8, () => this.bloom(), (early) => { s.cfails++; this.shake = 1; P.save(); P.err(); P.now('beibei', s.cfails === 3 ? '我数慢一点。再来。' : early ? '早了一点点。再来一次。' : '慢了一点点。再来一次。', 2); }); return true;
  }
  fNow() { const G = this.game; return G ? this.off(G.who) < this.win : !this.cur && this.P.s.root && !this.P.s.sung; }
  // ---------- 花全开了 ----------
  private bloom() {
    const P = this.P, s = P.s; s.sung = true; P.save(); P.progress(); P.bag(); this.song = 0; this.songN = 0; this.band = 0; this.lastQ = -1; P.g.ui.clearLines(); for (let z = 0; z < ZONES; z++) P.sh.bloom(z, 1); P.fx.gust([0.3, 0.9], 3); for (const id of ALL) P.g.actors[id].playOnce?.('cheer'); [...P.pipes.west, ...P.pipes.east, P.isle.big, P.arrive.beast].forEach((b, i) => { b.hears = false; b.put([-9.5 + i * 2.6 + (i > 2 ? 2.4 : 0), -65.2 - (i % 2) * 0.9], 'dance'); b.face([0, -56]); });
    P.now(null, '（八个人一起唱起来。鼓肚兽们跟着鼓声拍肚皮。）', 3.4); P.shot([0, 2.2, -61.4], [-9, 9, -58], [0, 6, -77], 6.5);
    P.play([[6.6, () => P.shot([9, 7, -60], [12, 14, -40], [0, 3, -20], 5)], [7, () => P.now('paipai', '花开了……整片林子都开了！', 2.6)], [10, () => P.now('oudi', 'Open！花都 open 了！', 2)], [11.8, () => { this.after(false); P.look(0); P.now('beibei', '大树的歌……找回来了。', 2.4); P.talk([['beibei', '下次……我还想数拍子。', 2.4], ['hanhan', '好呀！', 1.2], ['tangtuan', '先吃团子再走！', 1.8], ['youyou', '你们看，小苗又长出一片叶子！', 2.4], [null, '（大树轻轻唱着：水……被锁在云上了……）', 3.4], ['jiashuo', '哥哥，快看！石头上有字！', 2]]); }]]);
  }
  /** 歌唱完以后大家站在哪里：茶亭四个人在赏花席上，队里四个人在树前 */
  private after(now: boolean) {
    const P = this.P; P.clearPosts(); this.song = now ? -1 : this.song; TEA.forEach((id, i) => P.place(id, [MAT[0] - 1.2 + (i % 2) * 2.4, MAT[1] - 0.8 + (i >> 1) * 1.6], i % 2 ? -1.2 : 1.2)); P.place('beibei', [2.6, -65.2]); (['hanhan', 'oudi', 'paipai'] as const).forEach((id, i) => P.place(id, [[1.2, -64.6], [3.9, -64.5], [5.1, -65]][i] as XZ)); P.setSquad(P.g.squad, 'beibei'); P.sh.openExit(true); this.chime.visible = true;
    [...P.pipes.west, ...P.pipes.east, P.isle.big, P.arrive.beast].forEach((b, i) => { b.hears = false; b.put(REST[i % REST.length], i % 3 ? 'calm' : 'dance'); b.face([-1, -58]); });
  }
  /** 不挡主线的小东西：水琴窟、笔记石 */
  free() {
    const P = this.P, s = P.s; if (!P.past('path3')) return false;
    if (P.dist(STONE) < 2 && s.sung) { s.stone = true; P.save(); P.progress(); P.snd.good(); P.g.ui.clearLines(); P.now('jiaxun', '石头上写着：', 1.4); P.talk([[null, '「她不太说话。可是她一弹琴，我们就能一起走。」', 5], ['paipai', '北北，跟你好像呀。', 2.2], ['youyou', '树下开出一朵会响的花！叫它花铃吧！', 2.8], ['youyou', '树枝弯下来，搭成一座桥了！', 2.2]]); return true; }
    if (P.dist(SUIKIN) < 1.8) { P.now(P.g.active, '地下埋着一个大瓦缸。', 2); P.then('youyou', '水滴进去，叮咚叮咚，像弹琴！', 2.4); P.then('beibei', '可是现在没有声音……里面没有水了。', 2.8); return true; } return false;
  }
  freeKeys(k: [string, string][]) { const P = this.P; if (!P.past('path3')) return; if (P.s.sung && P.dist(STONE) < 2) k.push(['E', '看石头上的字']); else if (P.dist(SUIKIN) < 1.8) k.push(['E', '听一听']); }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s; if (!P.busy || this.song >= 0) this.tickBand(dt); if (this.song >= 0) { this.song += dt; while (this.songN < SONG.length && SONG[this.songN][0] * Q * 0.9 <= this.song) P.snd.stone(SONG[this.songN++][1], { vol: 0.7 }); if (this.song > 13) this.song = -1; }
    this.roots.forEach((r, i) => { if (!r.on) return; const live = i === LIVE_ROOT ? 1 : 0; r.p.forEach((o, k) => { o.position.y = 0.44 + live * Math.abs(Math.sin(t * 7 + k * 0.9)) * 0.26; }); }); for (const m of this.pm) m.emissiveIntensity = Math.max(s.sung ? 0.4 : 0, m.emissiveIntensity - dt * 1.4);
    this.shake = Math.max(0, this.shake - dt * 1.4); const w = P.sh.root.getObjectByName('ch5_weeping'); if (w) { const wild = !s.sung && P.past('path3') ? 0.35 - s.voices.length * 0.07 : 0.05; w.rotation.y = Math.sin(t * 1.7) * 0.012 * (1 + wild * 9) + Math.sin(t * 9) * 0.02 * this.shake; w.position.x = Math.sin(t * 2.3) * wild * 0.7 + Math.sin(t * 14) * 0.2 * this.shake; }
    if (this.carry) { const p = P.local(P.g.actors.tangtuan), y = P.g.actors.tangtuan.yaw; P.harp.g.position.set(p.x - Math.sin(y) * 0.34, 0.75, p.z - Math.cos(y) * 0.34); P.harp.g.rotation.y = y; P.harp.g.scale.setScalar(0.5); const q = P.local(P.g.actors.hanhan), h = P.g.actors.hanhan.yaw; P.isle.drum.position.set(q.x + Math.sin(h) * 0.42, 0.35, q.z + Math.cos(h) * 0.42); P.isle.drum.scale.setScalar(0.7); } else { P.harp.g.rotation.y = 0; if (s.root) P.isle.drum.scale.setScalar(1.15); }
    { const a = P.g.actors.youyou; if (a) { const p = P.local(a), y = a.yaw; this.sprout.visible = a.root.visible; if (!this.held) this.sprout.position.set(p.x + Math.sin(y) * 0.3, p.y + 0.66, p.z + Math.cos(y) * 0.3); const l = this.sprout.getObjectByName('third'); if (l) l.visible = s.sung; } }
    { const c = this.cur, on = !!c && s.root && s.stage === 'chorus' && !P.posts.has(c); this.seat.visible = on; if (on) { const q = SEATS[c!]!; this.seat.position.set(q[0], 0.05, q[1]); this.seat.scale.setScalar(1 + Math.sin(t * 4) * 0.08); } } this.chime.position.set(BIGTREE[0] + 1.6, 2.6 + Math.sin(t * 1.6) * 0.1, BIGTREE[1] + 3.6); this.stoneM.emissiveIntensity = s.sung && !s.stone ? 0.35 + Math.sin(t * 3) * 0.2 : 0;
  }
  step(): Step { const s = this.P.s; return s.stage === 'done' ? 'done' : !s.root ? 'root' : this.cur ? 'voice' : !s.sung ? 'count' : !s.stone ? 'stone' : 'exit'; }
  target(st: Step): XZ | null { return st === 'root' ? ROOTS[LIVE_ROOT] : st === 'voice' ? SEATS[this.cur!]! : st === 'count' ? HARP2 : st === 'stone' ? STONE : [11, -82.8]; }
  task(st: Step): Task {
    const P = this.P, s = P.s, c = this.cur, list = ORDER.map((id) => ({ done: s.voices.includes(id), who: id, text: WHAT[id]! })), G = this.game;
    if (st === 'voice' && c) { if (P.harp.playing) return P.harp.line(); return { title: '一个一个加进来', tip: G ? '横条变红，就按 [F]' : P.next(c, P.dist(SEATS[c]!) < 1.7 ? '按 [E] 开始' : '走到亮着的圈里'), list, ...(G ? { n: [G.n, 2, '对了'] as Task['n'] } : {}) }; }
    return ({ root: { title: '找还有声音的树根', tip: ROOTS.some((r) => P.dist(r) < 2.3) ? '按 [E] 撒花瓣' : '走到一条大树根旁边', n: [this.roots.filter((r) => r.on).length, 3, '试过'] }, count: { title: '大家一起唱', tip: P.next('beibei', '按 [F] 敲石头数拍子'), list }, stone: { title: '花全开了', tip: P.dist(STONE) < 2 ? '按 [E] 看石头上的字' : '去看看那块有字的石头' }, exit: { title: '去云上', tip: '走上树枝搭的桥' }, done: { title: '第五章完成', tip: '再走走，看看樱花' } } as Partial<Record<Step, Task>>)[st] ?? { title: '' };
  }
  keys(k: [string, string][]) { const P = this.P, s = P.s, c = this.cur; if (s.sung) return; if (!s.root) { if (ROOTS.some((r) => P.dist(r) < 2.3)) k.push(['E', '撒花瓣']); return; } if (this.game) k.push(['F', this.game.who === 'hanhan' ? '敲鼓' : '吹竹管']); else if (P.harp.playing) P.harp.keys(k); else if (c && P.g.active === c && P.dist(SEATS[c]!) < 1.7) k.push(['E', WHAT[c]!.slice(2)]); else if (!c && P.g.active === 'beibei') k.push(['F', '数拍子']); }
  help(st: Step) { if (st === 'voice' && this.game) this.game.fails = Math.max(3, this.game.fails); }
  locked() { return !!this.game || this.P.harp.playing && this.P.g.active === 'beibei'; }
}
