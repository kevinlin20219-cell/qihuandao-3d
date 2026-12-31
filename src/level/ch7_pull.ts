// L11：八叶环和一起拉。从树根滑回地面 → 每人把一件一路用过的东西放上石座 → 涵涵一个一个问「准备好了吗」 → 三、二、一，拉！一共三次，大树回到圆坑里。
import * as THREE from 'three';
import { CHARS, type CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { ALL, ROUND, HOLD_ST, PIT, SEATS, SEAT_OF, SEAT_ST, SLIDE, SLIDE_SIGN, TREE, TREE_Y, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { ITEM } from './ch7_hud';

/** 放东西时说的话 */
export const PUT: Record<CharId, string> = { tangtuan: '我的钩绳，拉开过好多门。', youyou: '我的船桨，划过大河。', jiashuo: '我的检修员徽章！', hanhan: '鼓槌，是大家的拍子。', beibei: '花铃，里面有大树的歌。', paipai: '我的画本，上面画着冰窗。', jiaxun: '我的掌机，石巨人帮我捡回来的。', oudi: '足球！它可厉害了！' };
export class Ring implements Part {
  stages: Part['stages'] = ['ring']; private items: THREE.Sprite[] = []; private slide: THREE.Mesh; private hintT = 0; private ringM: THREE.Mesh; /** 弯树根旁的木牌：顺着树根滑下去 */ post = new THREE.Group(); board: THREE.Mesh; private beam: THREE.Sprite;
  constructor(private P: Ch7Play) {
    SEAT_OF.forEach((id, i) => this.items.push(P.picSign([ITEM[id][0]], 0.8, SEATS[i][0], 1.05, SEATS[i][1], P.group('land')))); const pts = Array.from({ length: 9 }, (_, i) => new THREE.Vector3(SLIDE[0] + 0.5 + Math.sin(i * 0.9) * 0.9 + i * 0.25, 0.5 - i * i * 0.32, SLIDE[1] + 1.2 + i * 1.1)); this.slide = P.mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.42, 9), P.std(0x7a5638), 0, 0, 0); const g = new THREE.RingGeometry(0.75, 0.95, 32); g.rotateX(-Math.PI / 2); this.ringM = P.mesh(g, P.glow(0xffb020, 0.85), SLIDE[0], 0.17, SLIDE[1]); this.slide.position.set(-0.35, 0.16, -0.75);
    // 木牌：画着弯树根、滑下去的小人、向下的箭头（用户 2026-12-30：滑下去的地方没有明显的标志）
    const tex = P.tex((c) => {
      c.translate(512, 0); c.scale(-1, 1); c.lineCap = 'round'; c.lineJoin = 'round'; c.fillStyle = '#fbf3dc'; c.beginPath(); c.roundRect(6, 6, 500, 244, 34); c.fill(); c.lineWidth = 8; c.strokeStyle = '#6b4a2c'; c.stroke();
      const root = () => { c.beginPath(); c.moveTo(44, 78); c.bezierCurveTo(150, 66, 170, 118, 226, 146); c.bezierCurveTo(276, 172, 300, 206, 356, 204); }; c.lineWidth = 40; c.strokeStyle = '#6b4526'; root(); c.stroke(); c.lineWidth = 26; c.strokeStyle = '#a8713f'; root(); c.stroke(); c.lineWidth = 5; c.strokeStyle = '#d9a86a'; c.save(); c.translate(0, -7); root(); c.stroke(); c.restore();
      c.strokeStyle = '#2f7d4a'; c.lineWidth = 24; c.beginPath(); c.moveTo(176, 74); c.lineTo(194, 104); c.stroke(); c.strokeStyle = '#3a4a63'; c.lineWidth = 19; c.beginPath(); c.moveTo(196, 108); c.lineTo(246, 126); c.stroke(); c.strokeStyle = '#f0bf94'; c.lineWidth = 13; c.beginPath(); c.moveTo(180, 78); c.lineTo(140, 48); c.moveTo(186, 78); c.lineTo(222, 46); c.stroke(); c.fillStyle = '#f5c9a2'; c.beginPath(); c.arc(172, 42, 23, 0, 7); c.fill(); c.fillStyle = '#4a2f1e'; c.beginPath(); c.arc(170, 36, 24, Math.PI * 0.95, Math.PI * 2.02); c.fill();
      c.fillStyle = '#f08a24'; c.strokeStyle = '#8a4a10'; c.lineWidth = 7; c.beginPath(); c.moveTo(406, 44); c.lineTo(454, 44); c.lineTo(454, 128); c.lineTo(486, 128); c.lineTo(430, 204); c.lineTo(374, 128); c.lineTo(406, 128); c.closePath(); c.fill(); c.stroke();
    }, 512, 256);
    const [px, pz] = SLIDE_SIGN; this.post.position.set(px, 0, pz); this.post.rotation.y = Math.atan2(TREE[0] - px, TREE[1] - pz); P.group('sky').add(this.post); P.box(0, 0.75, 0, 0.14, 1.5, 0.14, 0x8a6446, 0, this.post); P.col(px, 0.8, pz, 0.3, 1.6, 0.3);
    const pl = P.track(new THREE.PlaneGeometry(1.42, 0.71)), bm = P.track(new THREE.MeshBasicMaterial({ map: tex, transparent: true, color: 0xe6e0d2, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -24 })); this.board = new THREE.Mesh(pl, bm); this.board.position.set(0, 1.52, 0.1); this.post.add(this.board); { const o = new THREE.Mesh(pl, bm); o.position.set(0, 1.52, -0.1); o.rotation.y = Math.PI; this.board.userData.back = o; this.post.add(o); }
    this.beam = new THREE.Sprite(P.track(new THREE.SpriteMaterial({ map: P.tex((c) => { const im = c.createImageData(64, 256); for (let y = 0; y < 256; y++) for (let x = 0; x < 64; x++) { const u = (x - 31.5) / 31.5, v = 1 - y / 255, k = Math.pow(Math.max(0, 1 - u * u), 2.4) * Math.min(1, v / 0.06) * Math.pow(1 - v, 1.5), i = (y * 64 + x) * 4; im.data[i] = 255; im.data[i + 1] = 214; im.data[i + 2] = 120; im.data[i + 3] = 255 * k; } c.putImageData(im, 0, 0); }, 64, 256), transparent: true, depthWrite: false, fog: false }))); this.beam.center.set(0.5, 0); this.beam.scale.set(2.1, 6.4, 1); this.beam.position.set(SLIDE[0], 0.05, SLIDE[1]); this.beam.renderOrder = 6; this.beam.visible = false; P.group('sky').add(this.beam);
  }
  restore() {
    const P = this.P, s = P.s, st = s.stage; SEAT_OF.forEach((_, i) => P.sh.seat(i, P.past('ring') || s.seats.includes(i) ? 2 : st === 'ring' ? 1 : 0)); if (st !== 'ring') return; P.clearPosts(); for (const id of ALL) P.g.actors[id].goal = null;
    if (!s.slid) { P.sproutAt = 'bed'; P.sprout.bare(true); P.gather(ALL, ROUND); P.place('oudi', [2.2, -20.9]); P.setSquad(['oudi'], 'oudi'); P.resetCam(0.5); P.talk([['jiaxun', '大树有力气了，可它还在天上。', 2.4], ['jiaxun', '欧弟，你怎么想？', 1.8], ['oudi', '我？……从树根上滑下去！', 2.2], ['oudi', '在下面，大家一起拉它！', 2]]); }
    else { P.world('ground'); P.sproutAt = 'off'; P.sh.treeY(TREE_Y[1], true); ALL.forEach((id, i) => { const k = SEAT_OF.indexOf(id), p = s.seats.includes(k) ? SEAT_ST[k] : ([(i - 3.5) * 1.2, 75.4 + (i % 2) * 0.9] as XZ); P.place(id, p, Math.PI); }); P.setSquad(['hanhan'], 'hanhan'); P.place('hanhan', [0, 74.2]); P.resetCam(0, 5); }
  }
  update() {}
  private near() { const P = this.P; let b = -1, d = 2.1; SEATS.forEach((q, i) => { const v = P.dist(q); if (v < d && !P.s.seats.includes(i)) { d = v; b = i; } }); return b; }
  e() {
    const P = this.P, s = P.s; if (!s.slid) { if (P.dist(SLIDE) > 1.9) return false; this.down(); return true; } const i = this.near(); if (i < 0) return false; this.put(i); return true;
  }
  private down() {
    const P = this.P, s = P.s; P.g.ui.clearLines(); P.shot([11, 4.4, -20], [13, 1, -14], [6.5, -1, -17], 4.6); ALL.forEach((id, i) => { P.place(id, [SLIDE[0] - (i % 2) * 0.9, SLIDE[1] - 0.5 - (i >> 1) * 0.8]); }); ['oudi', 'jiashuo', 'jiaxun', 'youyou', 'beibei', 'paipai', 'hanhan', 'tangtuan'].forEach((id, i) => P.fly(id as CharId, [SLIDE[0] + 2.6, -17, SLIDE[1] + 10], 2.7, 0, undefined, 0.3 + i * 0.28)); P.snd.puff();
    P.play([[0.3, () => P.now('oudi', '呀——吼——！', 1.6)], [2.1, () => P.now('jiashuo', '哥哥，等等我——！', 1.6)], [3.9, () => P.g.ui.fade(true)], [4.7, () => { s.slid = true; P.save(); P.progress(); this.restore(); P.g.ui.fade(false); P.talk([['jiashuo', '八个石座，都在等我们。', 2.2], ['tangtuan', '上面刻着东西的样子。', 2], ['hanhan', '把一路用过的东西，放上去吧。', 2.6]]); }]]);
  }
  private put(i: number) {
    const P = this.P, s = P.s, id = SEAT_OF[i], a = P.g.actors[id], me = id === 'hanhan', done = () => { s.seats.push(i); P.sh.seat(i, 2); P.snd.leaf(s.seats.length - 1); P.save(); P.progress(); a.faceTo(P.W(...SEATS[i])); P.now(id, PUT[id], 2); };
    P.g.ui.clearLines(); if (!me) { const to = SEAT_ST[i]; if (P.dist(to, a) > 5) { const q = [to[0] + (to[0] - PIT[0]) * 0.22, to[1] + (to[1] - PIT[1]) * 0.22] as XZ; P.place(id, [Math.max(-16, Math.min(16, q[0])), Math.max(44, Math.min(82, q[1]))]); } P.send(id, to); }
    P.play([[0.1, () => P.now('hanhan', me ? '这一块，是我的。' : `${CHARS[id].name}，这一块是你的！`, 1.2)], [1.3, done], [2.9, () => { if (s.seats.length >= 8) { P.goto('pull'); P.pull.restore(); P.talk([['paipai', '八块都亮了！', 1.6], ['jiaxun', '快看，树根垂下来了！', 2], ['hanhan', '东西先放这儿，手要空出来。', 2.2]]); } }]]);
  }
  anim(dt: number, t: number) { const P = this.P, s = P.s, on = P.sh.place === 'ground'; this.hintT = Math.max(0, this.hintT - dt); this.items.forEach((o, i) => { const lit = s.seats.includes(i); o.visible = on && s.stage === 'ring'; o.position.y = lit ? 1.25 + Math.sin(t * 2 + i) * 0.07 : 0.75; (o.material as THREE.SpriteMaterial).opacity = lit ? 1 : 0.42; o.scale.setScalar(lit ? 0.95 : 0.7); }); { const main = s.stage === 'ring' && !s.slid, tour = P.dawn.tour && !P.side.busy; this.slide.visible = this.post.visible = main || tour; this.ringM.visible = (main || tour) && !P.busy; this.beam.visible = !P.busy && (main || (tour && s.side.shards.length > 3)); if (this.beam.visible) { this.beam.scale.x = 2.1 + Math.sin(t * 2) * 0.2; this.beam.material.opacity = 0.8 * P.beamK(SLIDE); } } this.ringM.scale.setScalar(1 + Math.sin(t * 3) * 0.07); }
  step(): Step { return this.P.s.slid ? 's_place' : 's_slide'; }
  target(st: Step): XZ | null { const P = this.P; if (st === 's_slide') return SLIDE; const L = SEATS.filter((_, i) => !P.s.seats.includes(i)); return L.length ? L.reduce((a, b) => (P.dist(a) < P.dist(b) ? a : b)) : null; }
  task(st: Step): Task { const P = this.P; return st === 's_slide' ? { title: '回到地面上', tip: P.dist(SLIDE) < 1.9 ? '滑下去，按 [E]' : '走到弯弯的树根旁' } : { title: '放上一路用过的东西', tip: this.near() >= 0 ? '叫这块的主人来，按 [E]' : '绕着圆坑，走到石座旁', n: [P.s.seats.length, 8, '亮了'] }; }
  keys(k: [string, string][]) { const P = this.P; if (!P.s.slid) { if (P.dist(SLIDE) < 1.9) k.push(['E', '滑下去']); } else if (this.near() >= 0) k.push(['E', '放上去']); }
}

const ASK: [CharId, string][] = [['tangtuan', '准备好了！'], ['paipai', '我好了。'], ['youyou', '好了！'], ['jiashuo', '抓紧了！'], ['jiaxun', '好了，弟弟也好了。'], ['beibei', '我听你的拍子。'], ['oudi', '好了好了！']];
export class Pull implements Part {
  stages: Part['stages'] = ['pull']; private lean = 0; private shake = 0;
  constructor(private P: Ch7Play) {}
  restore() {
    const P = this.P, s = P.s; if (s.stage !== 'pull') return; P.world('ground'); P.sproutAt = 'off'; P.sh.treeY(TREE_Y[1 + s.pulls], true); SEAT_OF.forEach((_, i) => P.sh.seat(i, 2)); SEAT_OF.forEach((id, i) => { P.post(id, { at: HOLD_ST[i], pose: 'hold', look: PIT }); if (P.g.actors[id].def) P.place(id, HOLD_ST[i], Math.PI); P.g.actors[id].holding = true; P.g.actors[id].faceTo(P.W(...PIT)); }); P.setSquad(['hanhan'], 'hanhan'); P.pins.set('hanhan', '我抓着树根呢。');
  }
  /** 镜头固定：看得见八个人围着圆坑，也看得见大树一截一截下来 */
  update() { const P = this.P; if (!P.g.cinematic && P.s.stage === 'pull') P.view(new THREE.Vector3(6.4, 2.7, 49.4), new THREE.Vector3(-0.9, 4.3, 61)); }
  locked() { return true; }
  private ask() {
    const P = this.P, s = P.s; P.g.ui.clearLines(); P.play([[0.1, () => P.now('hanhan', '这次，我先问。准备好了吗？', 2.2)], ...ASK.map(([id, t], i): [number, () => void] => [2.3 + i * 0.85, () => { P.now(id, t, 0.84); P.snd.tick(); }]), [8.5, () => { s.asked = true; P.save(); P.progress(); P.now('hanhan', '好，听我数。数到「一」就拉！', 2.4); }]]);
  }
  e() { if (!this.P.s.asked) { this.ask(); return true; } return false; }
  f() { const P = this.P, s = P.s; if (!s.asked) { P.now('hanhan', '等一下，我先问问大家。', 1.8); return true; } P.call('hanhan', ['三！', '二！', '一！'], s.pfails >= 3 ? 1 : 0.6, () => this.ok(), (early) => { s.pfails++; P.err(); P.save(); this.shake = 0.5; P.snd.soft(); P.now('hanhan', early ? '早了一点点。没关系，再来！' : '慢了一点点。没关系，再来！', 1.8); }); return true; }
  private ok() {
    const P = this.P, s = P.s, n = ++s.pulls; this.lean = 1.6; P.snd.creak(); P.snd.drum(); P.sh.treeY(TREE_Y[1 + n]); P.save(); P.progress(); P.now(null, '「拉——！」', 1.2);
    if (n < 3) { P.shot([15, 3.2, 76], [14, 2.8, 75], [0, TREE_Y[1 + n] * 0.6 + 2.5, 62], 3.4); P.play([[1.6, () => P.now(n === 1 ? 'jiashuo' : 'oudi', n === 1 ? '动了！它下来了一点！' : '快到了！再来一次！', 2)], [3.4, () => { /* 镜头还回来 */ }]]); return; }
    P.shot([16, 4, 78], [15, 5, 77], [0, 4, 62], 6.4); P.play([[2.6, () => { P.snd.thud(); this.shake = 1.4; P.now(null, '咚——！大树的根，扎进了土里。', 2.4); }], [5, () => { P.now('tangtuan', '第一次，我没等大家就拉。', 1.8); }], [6.8, () => P.now('tangtuan', '这次，我们是一起的。', 1.8)], [8.6, () => { P.clearPosts(); P.goto('done'); P.dawn.restore(); }]]);
  }
  late() { const P = this.P; if (P.s.stage !== 'pull') return; for (const id of ALL) { const a = P.g.actors[id]; a.root.rotation.x = 0; if (this.lean > 0) P.low.add(id); } }
  anim(dt: number, t: number) { this.lean = Math.max(0, this.lean - dt); this.shake = Math.max(0, this.shake - dt); if (this.P.s.stage === 'pull' || this.shake > 0) this.P.root.position.y = this.shake > 0 ? Math.sin(t * 40) * 0.03 * Math.min(1, this.shake) : 0; }
  step(): Step { return this.P.s.asked ? 'u_pull' : 'u_ask'; }
  target(): XZ | null { return null; }
  task(st: Step): Task { return st === 'u_ask' ? { title: '一个人拉不住的树', tip: '问大家准备好没有，按 [E]' } : { title: '一起把大树拉回来', tip: '喊口令，按 [F]', n: [this.P.s.pulls, 3, '拉动'] }; }
  fNow() { return this.P.s.asked; }
  keys(k: [string, string][]) { if (!this.P.s.asked) k.push(['E', '问大家']); else k.push(['F', '喊口令']); }
}
