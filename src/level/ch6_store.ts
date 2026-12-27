// 第六章支线·倒挂的旧仓库：汤团想「谁坐篮子、谁拉哪根绳」→ 甲寻喊口令，一格一格送过去 → 派派在上下颠倒的屋子里找对抽屉 → 八个小杯子、一个大杯子和第四页日记。
// 依据：《第六章支线设计 v0.1》3.3。只比力气，不说谁重谁轻；篮子有栏杆，不会掉下去；镜头不倒过来，倒的只有家具。
import * as THREE from 'three';
import { CHARS, type CharId } from '../data/characters';
import { ava as face, type Task } from '../ui2/ui2';
import { seen } from '../ui2/chapter_ui';
import { reach } from './ch3_pose';
import type { Ch6Play } from './chapter6_play';
import { FOUR, Y1, Y2, type XZ } from './ch6_layout';
import type { Bit, Side } from './ch6_side';
import type { Step } from './ch6_state';

/** 放在桥的东边：西边和北边有水渠斜着过去，篮子会撞上 */
const X = 8.2;
export const BASKET: XZ = [X, -18], ROPE: XZ[] = [[X - 2.2, -17.2], [X + 2.1, -16.9]], STAND: XZ = [X, -14.1], MID: XZ = [X, -16.4];
/** 拉一下，沙袋能升起几格 */
export const PULL: Partial<Record<CharId, number>> = { tangtuan: 4, jiaxun: 3, paipai: 2, jiashuo: 1 };
/** 篮子走的路：雪地上 → 三格 → 崖边 → 小木屋门口 */
const PATH = [[X, Y1 + 0.05, -18], [X, Y1 + 1.4, -21.8], [X, Y1 + 2.2, -26.2], [X, Y1 + 2.2, -30.5], [X, -3.05, -30.5]].map((p) => new THREE.Vector3(...(p as [number, number, number])));
/** 屋子里面单独放在天上，黑一下屏切过去 */
export const ROOM = new THREE.Vector3(0, 60, 10), HX = 3.6, HZ = 3, HY = 3.4;
export const CW = 0.44, CH = 0.29;
/** 两个柜子：几列几行、画上打星星的是哪个（从左数、从上数，都从 0 起）、挂在哪里 */
export const CABS: { n: number; m: number; star: [number, number]; at: [number, number, number] }[] = [{ n: 3, m: 3, star: [0, 0], at: [-1.85, 1.16, -2.66] }, { n: 4, m: 3, star: [1, 2], at: [1.35, 1.16, -2.66] }];
/** 屋子转了半圈：左右反，上下也反 */
export const flip = (k: number): [number, number] => [CABS[k].n - 1 - CABS[k].star[0], CABS[k].m - 1 - CABS[k].star[1]];
const DOOR: XZ = [2.7, 0.9], RACK: XZ = [-2.7, 0.3], JUNK = ['一团毛线。不是它。', '一只旧手套。不是它。', '一片干叶子。不是它。', '空的，什么也没有。'], JC = [0xc8402c, 0x3b6f96, 0x8a6a34];
const ava = (id: CharId) => face(id).replace('style="', 'style="display:block;flex:none;width:calc(46px*var(--u));height:calc(46px*var(--u));border-radius:50%;background-size:cover;background-position:center;');
const cells = (n: number) => `<span role="img" aria-label="力气 ${n} 格" style="display:block;white-space:nowrap">${Array.from({ length: 4 }, (_, i) => `<i style="display:inline-block;width:.62em;height:.62em;border-radius:.16em;margin:0 .09em;background:${i < n ? '#2f87c0' : '#d5dfe6'}"></i>`).join('')}</span>`;

export class Store implements Bit {
  inside = false; mode: 'none' | 'pull' | 'ride' = 'none'; rig = new THREE.Group(); basket = new THREE.Group(); sack = new THREE.Group(); room = new THREE.Group(); drw: THREE.InstancedMesh; box = new THREE.Group(); key_: THREE.Mesh;
  private mist: THREE.InstancedMesh; private cord: THREE.Mesh; private cart: THREE.Mesh; private p = 0; private to = 0; private tilt = 0; private tiltTo = 0; private sackT = 0; private sackN = 0; private rider: CharId | null = null; private left: CharId[] = []; private open_: number[] = []; private cur: [number, number] = [1, 1]; cab = -1; private wait = 0; private after: (() => void) | null = null; private aim: THREE.Mesh; private good: THREE.Mesh; private helpT = 0; private back: THREE.Vector3 | null = null; private turnable = false; private turned = 0; private card: { o: THREE.Mesh; cv: HTMLCanvasElement; t: THREE.CanvasTexture; ang: number }; private junk: { o: THREE.Mesh; t: number; v: THREE.Vector3 }; private bad = 0; private keyT = 0; private M = new THREE.Matrix4();
  constructor(private S: Side, private P: Ch6Play) {
    window.addEventListener('keydown', this.digit); const R = P.root, wood = 0x7a5a40, dark = 0x5a4334, red = 0xa5372b;
    // 雪地上的吊架、伸出去的长木梁、倒挂的小木屋（灰盒；正式模型由 ch6_art.ts 换上）
    const g = this.rig; R.add(g); for (const [z, y0] of [[-20, Y1], [-27, Y2]]) for (const s of [-1, 1]) { const o = P.box(X + s * 0.8, (y0 + 6.3) / 2, z, 0.2, 6.3 - y0, 0.2, wood, 0, g); o.rotation.z = s * 0.12; } P.box(X, 6.3, -27.5, 0.24, 0.24, 17, dark, 0, g); P.box(X, -2.2, -33.3, 4.2, 2.4, 3.6, red, 0, g); P.box(X, -4.2, -33.3, 3, 1.6, 4, 0x7f9a5c, 0, g); P.box(STAND[0], Y1 + 1.1, STAND[1] - 0.25, 1.1, 0.12, 0.16, wood, 0, g); for (const s of [-1, 1]) P.box(STAND[0] + s * 0.5, Y1 + 0.55, STAND[1] - 0.25, 0.12, 1.1, 0.12, wood, 0, g); P.merge(g);
    P.col(STAND[0], Y1 + 1, STAND[1] - 0.3, 1.3, 2, 0.5); for (const s of [-1, 1]) P.col(X + s * 1.15, Y1 + 1, -19.9, 0.3, 2, 0.3);
    R.add(this.basket); P.box(0, 0.05, 0, 1.0, 0.1, 0.9, 0xb98a4e, 0, this.basket); for (const s of [-1, 1]) { P.box(s * 0.48, 0.4, 0, 0.06, 0.7, 0.9, 0xb98a4e, 0, this.basket); P.box(0, 0.4, s * 0.43, 1, 0.7, 0.06, 0xb98a4e, 0, this.basket); } P.merge(this.basket);
    this.cord = P.mesh(new THREE.CylinderGeometry(0.022, 0.022, 1, 6).translate(0, 0.5, 0), P.std(0xb99a66), 0, 0, 0); this.cart = P.box(X, 6.12, -18, 0.34, 0.16, 0.3, 0x59646c);
    R.add(this.sack); this.sack.position.set(STAND[0], Y1 + 0.25, STAND[1] - 0.25); P.mesh(new THREE.SphereGeometry(0.22, 12, 8), P.std(0xcbb088), 0, 0, 0, this.sack);
    // 小木屋底下漫上来的雾：一团团软的，朝着镜头
    { const t = P.tex((c) => { const r = c.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,.62)'); r.addColorStop(0.45, 'rgba(255,255,255,.30)'); r.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = r; c.fillRect(0, 0, 128, 128); }, 128, 128); this.mist = new THREE.InstancedMesh(P.track(new THREE.PlaneGeometry(1, 1)), P.track(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: false })), 22); this.mist.frustumCulled = false; this.mist.renderOrder = 5; this.mist.name = 'ch6_mist'; R.add(this.mist); }
    // 倒过来的屋子
    const H = this.room; H.position.copy(ROOM); R.add(H); H.visible = false; P.box(0, -0.1, 0, HX * 2, 0.2, HZ * 2, 0xa9805a, 0, H); for (const c of CABS) P.box(c.at[0], c.at[1], c.at[2] - 0.16, c.n * CW + 0.16, c.m * CH + 0.16, 0.3, dark, 0, H); P.box(-3.4, 1.4, 0.3, 0.3, 0.1, 2.4, wood, 0, H); P.merge(H);
    const wl = (x: number, z: number, sx: number, sz: number) => P.col(ROOM.x + x, ROOM.y + 1.6, ROOM.z + z, sx, 3.4, sz); P.col(ROOM.x, ROOM.y - 0.25, ROOM.z, HX * 2 + 1, 0.5, HZ * 2 + 1); wl(-HX - 0.1, 0, 0.4, HZ * 2); wl(HX + 0.1, 0, 0.4, HZ * 2); wl(0, -HZ + 0.2, HX * 2, 0.5); wl(0, HZ + 0.1, HX * 2, 0.4); P.col(ROOM.x, ROOM.y + 0.6, ROOM.z + 0.5, 0.5, 1.2, 0.5);
    this.drw = new THREE.InstancedMesh(P.track(new THREE.BoxGeometry(CW - 0.05, CH - 0.05, 0.28)), P.std(0xb98a5a), 21); this.drw.name = 'ch6_drawers'; this.drw.frustumCulled = false; H.add(this.drw); this.open_ = Array(21).fill(0);
    { const fr = (c: number) => { const s = new THREE.Shape(), a = CW / 2 + 0.005, b = CH / 2 + 0.005; s.moveTo(-a, -b); s.lineTo(a, -b); s.lineTo(a, b); s.lineTo(-a, b); s.closePath(); const h = new THREE.Path(), k = 0.024; h.moveTo(-a + k, -b + k); h.lineTo(-a + k, b - k); h.lineTo(a - k, b - k); h.lineTo(a - k, -b + k); h.closePath(); s.holes.push(h); const o = P.mesh(new THREE.ShapeGeometry(s), P.track(new THREE.MeshBasicMaterial({ color: c, fog: false })), 0, 0, 0, H); o.visible = false; return o; }; this.aim = fr(0xff9020); this.good = fr(0x3fbf5a); }
    this.junk = { o: P.mesh(new THREE.IcosahedronGeometry(0.075, 1), P.std(0xc8402c), 0, 0, 0, H), t: 9, v: new THREE.Vector3() }; this.junk.o.visible = false; this.key_ = P.mesh(new THREE.TorusGeometry(0.05, 0.016, 6, 14), P.std(0xe0b030, 0x7a5200, 0.4), 0, 0, 0, H); this.key_.visible = false; H.add(this.box); this.box.visible = false; P.box(0, 0, 0, 0.3, 0.16, 0.2, 0x8a5a34, 0, this.box);
    { const cv = document.createElement('canvas'); cv.width = 400; cv.height = 460; const t = P.track(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace; const o = P.mesh(new THREE.PlaneGeometry(400 / 460, 1), P.track(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false })), 0, 0, 0); o.renderOrder = 30; o.visible = false; this.card = { o, cv, t, ang: 0 }; }
  }
  /** 能玩的时候：三座塔都开好、还没上桥；或者通关以后 */
  get ok() { const P = this.P, s = P.s, q = P.local(); return !P.sled.riding && ((s.stage === 'bridge' && !s.wall) || s.stage === 'done') && !this.inside && q.z > -20.5 && q.z < 0 && q.y < 8; }
  get busyNow() { return this.mode !== 'none' || this.inside; }
  private nearB() { return this.P.dist(BASKET) < 2; } private nearS() { return this.P.dist(STAND) < 1.6; }
  private get all() { return FOUR.every((id) => this.S.s.pulled.includes(id)); }
  on() { return this.busyNow || (this.ok && this.S.s.room < 3 && this.P.dist(MID) < 4.6); }
  away(id: CharId) { return (this.inside && id === 'paipai') || (this.busyNow && id === this.rider); }
  locked() { return this.mode !== 'none' || this.cab >= 0; }
  // ---------- 试力气 ----------
  private pull() {
    const P = this.P, w = P.g.active, n = PULL[w] ?? 2, s = this.S.s, first = !s.pulled.includes(w); P.g.leader.faceTo(P.W(...STAND)); P.g.leader.playOnce?.('push'); this.sackN = n; this.sackT = 1.8; P.snd.valve({ vol: 0.5 }); P.now(w, `我能拉起 ${n} 格！`, 1.6); if (!first) return; s.pulled.push(w); this.S.save(); P.progress(); if (this.all) P.then('tangtuan', '四个人的力气，都知道了。', 2.2);
  }
  // ---------- 推理本：谁坐、谁拉 ----------
  private think(msg = '') {
    const P = this.P, card = (id: CharId, a: string, no: number) => `<button data-a="${a}"><kbd class="kn">${no}</kbd>${ava(id)}<span>${CHARS[id].name}</span><span style="display:flex;align-items:center;gap:.4em">力气${cells(PULL[id]!)}</span></button>`;
    P.panel('推理本：谁坐，谁拉', `<p class="q">${msg || '谁坐进篮子里？'}</p>${seen('篮子只坐得下一个人，另外三个人拉绳。')}${seen('两边的力气一样大，篮子才是平的。')}<div class="cards" style="grid-template-columns:repeat(4,1fr)">${FOUR.map((id, i) => card(id, 'r' + i, i + 1)).join('')}</div><div class="row end"><button class="alt" data-a="close">先不选</button></div>`, { close: () => P.closePanel(), ...Object.fromEntries(FOUR.map((id, i) => ['r' + i, () => { P.snd.tick(); this.rider = id; this.left = []; this.sides(); }])) });
  }
  private sides() {
    const P = this.P, r = this.rider!, rest = FOUR.filter((id) => id !== r), col = (ids: CharId[], name: string) => `<div style="min-height:7.2em;min-width:0;display:grid;justify-content:center;align-content:start;justify-items:center;gap:.3em"><b style="justify-self:center">${name}</b>${ids.length ? '' : '<span style="display:grid;place-items:center;width:7.2em;height:3em;border:2px dashed var(--acc);border-radius:.8em;opacity:.7">还没有人</span>'}${ids.map((id) => `<button data-a="m${rest.indexOf(id)}" data-no6="${FOUR.indexOf(id) + 1}" class="alt" style="display:flex;align-items:center;gap:.5em"><kbd class="kn" style="position:static">${FOUR.indexOf(id) + 1}</kbd>${ava(id)}<span>${CHARS[id].name}${cells(PULL[id]!)}</span></button>`).join('')}</div>`;
    const L = rest.filter((id) => this.left.includes(id)), R = rest.filter((id) => !this.left.includes(id));
    P.panel('推理本：谁坐，谁拉', `<p class="q">点一个人，换到另一边。</p><div class="trio" style="--n:3">${col(L, '左边的绳')}<div style="min-width:0;display:grid;justify-content:center;align-content:start;justify-items:center;gap:.3em"><b style="justify-self:center">篮子</b>${ava(r)}<span>${CHARS[r].name}</span></div>${col(R, '右边的绳')}</div><div class="row end"><button class="alt" data-a="back">换人坐</button><button data-a="ok" ${L.length && R.length ? '' : 'disabled'}>${L.length && R.length ? '试一试' : '两边都要有人'}</button></div>`, { back: () => this.think(), ok: () => this.test(), ...Object.fromEntries(rest.map((id, i) => ['m' + i, () => { P.snd.tick(); this.left = this.left.includes(id) ? this.left.filter((x) => x !== id) : [...this.left, id]; this.sides(); }])) });
  }
  /** 照本子上的站好，看篮子平不平 */
  test() {
    const P = this.P, r = this.rider!, L = this.left, R = FOUR.filter((id) => id !== r && !L.includes(id)), sum = (a: CharId[]) => a.reduce((n, id) => n + PULL[id]!, 0), d = sum(R) - sum(L); P.closePanel(); P.g.ui.clearLines(); this.mode = 'ride'; this.stand(L, R); P.shot([X + 4.6, Y1 + 2.9, -13.6], [X + 4.2, Y1 + 2.7, -14.0], [X, Y1 + 0.9, -17.9], d || r === 'tangtuan' ? 4 : 5.4);
    if (r === 'tangtuan') { P.play([[0.5, () => { P.snd.soft(); this.tiltTo = 0.06; P.now('tangtuan', '嘎吱——我坐不进去！', 1.9); }], [2.5, () => P.now('jiashuo', '哈哈哈，这个篮子太小啦！', 1.8)], [4.2, () => this.reset(true)]]); return; }
    if (d) { P.play([[0.5, () => { this.tiltTo = d > 0 ? -0.32 : 0.32; P.snd.puff(); P.snd.soft(); }], [1.1, () => P.now('jiaxun', d > 0 ? '右边的力气大，篮子歪了！' : '左边的力气大，篮子歪了！', 2)], [3.2, () => { P.now('tangtuan', '没关系，换一换，再来一次。', 2); }], [4.2, () => this.reset(true)]]); return; }
    P.play([[0.5, () => { P.snd.good(); P.now('tangtuan', '平了！两边一样大！', 1.8); }], [2.4, () => P.now('jiashuo', '我和哥哥的力气，加起来和汤团一样！', 2)], [4.5, () => P.now('jiaxun', '我来喊口令，大家一起放绳子！', 1.6)], [5.4, () => { this.S.s.lift = true; this.S.save(); this.mode = 'pull'; P.progress(); P.setSquad(['jiaxun'], 'jiaxun'); P.look(0); }]]);
  }
  /** 拉绳的人站到两边，坐的人进篮子 */
  private stand(L: CharId[], R: CharId[]) { const P = this.P; for (const id of FOUR) P.unpost(id); [L, R].forEach((g, k) => g.forEach((id, i) => { const [x, z] = ROPE[k], at: XZ = [x + (k ? 0.95 : -0.95) * i, z + 0.32 * i]; P.place(id, at, Math.PI); P.post(id, { at, pose: 'hold', look: [X + (k ? 1 : -1) * 1.2, -20] }); P.g.actors[id].holding = true; P.pins.set(id, '我拉着绳子，不能松手！'); })); }
  private reset(err = false) { const P = this.P; P.view(); for (const id of FOUR) P.unpost(id); this.tiltTo = 0; this.mode = 'none'; const r = this.rider; this.rider = null; if (r) P.place(r, [BASKET[0], BASKET[1] + 1.5], 0); if (err) P.err(); P.progress(); }
  // ---------- 喊口令，一格一格送过去 ----------
  private call() { const P = this.P; P.call('jiaxun', ['3', '2', '1'], 0.55, () => { this.to++; P.snd.valve(); P.snd.good(); P.progress(); if (this.to < 3) P.now('jiaxun', this.to === 1 ? '好！再放一格！' : '还有最后一格！', 1.5); else this.descend(); }, (early) => { P.err(); P.snd.soft(); P.now('jiaxun', early ? '早了一点。没关系，再来！' : '慢了一点。没关系，再来！', 1.8); }); }
  private descend() {
    const P = this.P; this.mode = 'ride'; P.view(); P.g.ui.clearLines(); P.shot([X + 6.6, 2.0, -38.4], [X + 6.2, -1.6, -37.6], [X, -1.7, -31.8], 6.2);
    P.play([[0.3, () => P.now('paipai', '出来啦！我不怕，篮子好稳。', 2)], [1.4, () => { this.to = 4; }], [2.6, () => P.now('paipai', '小房子越来越近了！', 1.9)], [4.9, () => P.g.ui.fade(true)], [5.8, () => this.enter()]]);
  }
  /** 早就想明白了，再下去就不用重来 */
  private again() { const P = this.P; P.g.ui.clearLines(); this.rider = 'paipai'; this.left = ['tangtuan']; this.mode = 'ride'; this.stand(['tangtuan'], ['jiaxun', 'jiashuo']); this.p = this.to = 0; P.shot([X + 4.6, Y1 + 2.9, -13.6], [X + 4.2, Y1 + 2.8, -14.0], [X, Y1 + 1.5, -20], 3.4); P.play([[0.2, () => { this.to = 3; P.now('jiaxun', '拉好了！再送派派下去！', 1.8); }], [2.4, () => P.g.ui.fade(true)], [3.2, () => { this.p = this.to = 4; this.enter(); }]]); }
  private enter() {
    const P = this.P; this.inside = true; this.mode = 'none'; this.rider = null; P.setSquad(['paipai'], 'paipai'); P.g.actors.paipai.teleport(this.G(1.2, 0.05, 1.1), -Math.PI / 2 - 0.4); P.look6.set('room', true); P.art?.indoor(true); this.room.visible = true; P.look(0.35); if (P.cam) { P.cam.pitch = 0.2; P.cam.dist = 3.7; P.cam.target.copy(P.g.actors.paipai.pos).add(new THREE.Vector3(0, 1.1, 0)); } P.g.ui.fade(false);
    if (this.S.once('room')) P.talk([['paipai', '整间小房子……翻了个跟头！', 2.2], ['paipai', '桌子和椅子，都在我头顶上。', 2.4], ['paipai', '墙上有两个柜子，还有一张画。', 2.4]]);
  }
  private leave() {
    const P = this.P, w = P.s.stage; this.close(); P.g.ui.clearLines(); P.g.ui.fade(true); this.mode = 'ride'; P.play([[0.9, () => {
      this.inside = false; this.room.visible = false; P.art?.indoor(false); P.look6.set(w === 'done' ? 'night' : 'day', true); for (const id of FOUR) P.unpost(id); this.p = this.to = 0; this.mode = 'none'; P.row([BASKET[0] - 1.7, BASKET[1] + 2.0], 'paipai', 0.6); P.setSquad(FOUR, 'paipai'); P.look(-0.15); if (P.cam) P.cam.dist = 4.2; if (P.cam) P.cam.target.copy(P.g.actors.paipai.pos).add(new THREE.Vector3(0, 1.1, 0)); P.g.ui.fade(false); P.now('jiaxun', '拉上来了！', 1.4); if (this.S.s.room >= 3 && this.S.once('told')) P.talk([['jiashuo', '那八个小朋友，后来去哪儿了？', 2.4], ['paipai', '写日记的人，还在等他们呢。', 2.4]]); }]]);
  }
  G(x: number, y: number, z: number) { return this.P.sh.world(ROOM.x + x, ROOM.y + y, ROOM.z + z); }
  private L() { const q = this.P.local(); return [q.x - ROOM.x, q.z - ROOM.z] as XZ; } private din(p: XZ) { const q = this.L(); return Math.hypot(q[0] - p[0], q[1] - p[1]); }
  // ---------- 柜子 ----------
  private cabAt() { return CABS.findIndex((c) => this.din([c.at[0], -1.9]) < 1.05); }
  /** 第 k 个柜子、左起第 c 个、上起第 r 个抽屉在哪里 */
  spot(k: number, c: number, r: number) { const C = CABS[k]; return new THREE.Vector3(C.at[0] + (c - (C.n - 1) / 2) * CW, C.at[1] - (r - (C.m - 1) / 2) * CH, C.at[2]); }
  private look(k: number) { const P = this.P; this.cab = k; this.back = P.g.actors.paipai.pos.clone(); P.bag(); this.cur = [Math.floor(CABS[k].n / 2), 1]; this.bad = 0; this.wait = 0; P.g.ui.clearLines(); this.turned = 0; this.card.ang = 0; this.draw(); if (this.S.once('cab' + k)) P.talk(k ? [['paipai', '这个柜子更大。画上也有一颗星星。', 2.6]] : [['paipai', '画的是小房子以前的样子。', 2.4], ['paipai', '画上有个抽屉，画着一颗星星。', 2]]); }
  private close() { if (this.cab < 0) return; this.cab = -1; this.P.bag(); if (this.back) this.P.g.actors.paipai.teleport(this.back, Math.PI); this.back = null; this.after = null; this.wait = 0; this.P.view(); this.card.o.visible = this.aim.visible = this.good.visible = false; }
  /** 旁边那张画：屋子正着时的样子 */
  private draw() {
    const c = this.card.cv.getContext('2d')!, C = CABS[this.cab]; c.clearRect(0, 0, 400, 460); c.fillStyle = '#b98f58'; c.beginPath(); c.roundRect(6, 12, 388, 444, 26); c.fill(); c.fillStyle = '#fdf6e4'; c.beginPath(); c.roundRect(6, 4, 388, 440, 26); c.fill();
    c.strokeStyle = '#a8392c'; c.lineWidth = 9; c.lineJoin = 'round'; c.beginPath(); c.moveTo(36, 118); c.lineTo(200, 26); c.lineTo(364, 118); c.stroke(); c.lineWidth = 6; c.beginPath(); c.moveTo(52, 112); c.lineTo(52, 414); c.lineTo(348, 414); c.lineTo(348, 112); c.stroke(); c.fillStyle = '#7a5a3a'; c.font = '700 30px "QHD Round", sans-serif'; c.textAlign = 'center'; c.fillText('以前的小房子', 200, 104);
    const w = Math.min(64, 256 / C.n), h = 46, x0 = 200 - (w * C.n) / 2, y0 = 150; c.fillStyle = '#8a6446'; c.fillRect(x0 - 12, y0 - 12, w * C.n + 24, h * C.m + 24); for (let r = 0; r < C.m; r++) for (let k = 0; k < C.n; k++) { c.fillStyle = '#e2c49a'; c.fillRect(x0 + k * w + 3, y0 + r * h + 3, w - 6, h - 6); if (k === C.star[0] && r === C.star[1]) { c.fillStyle = '#e8862a'; c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, q = i % 2 ? 8 : 18; c.lineTo(x0 + (k + 0.5) * w + Math.cos(a) * q, y0 + (r + 0.5) * h + Math.sin(a) * q); } c.fill(); } else { c.fillStyle = '#8a6446'; c.beginPath(); c.arc(x0 + (k + 0.5) * w, y0 + (r + 0.5) * h, 4.5, 0, 7); c.fill(); } }
    c.fillStyle = '#7a5a3a'; c.fillRect(110, 344, 96, 9); c.fillRect(120, 353, 8, 58); c.fillRect(188, 353, 8, 58); c.fillRect(240, 372, 40, 8); c.fillRect(272, 330, 8, 48); c.fillRect(242, 380, 7, 32); c.fillRect(272, 380, 7, 32); this.card.t.needsUpdate = true;
  }
  private open() {
    const P = this.P, k = this.cab, [c, r] = this.cur, i = k * 9 + r * CABS[k].n + c, g = flip(k), hit = c === g[0] && r === g[1]; P.snd.puff({ vol: 0.6 }); this.open_[i] = 1; this.wait = hit ? 1.5 : 1.25; P.g.ui.clearLines();
    if (!hit) { this.bad++; P.err(); const j = (c + r * 2 + k) % 4; if (j < 3) { this.junk.t = 0; this.junk.o.position.copy(this.spot(k, c, r)).add(new THREE.Vector3(0, 0.02, 0.2)); this.junk.v.set((c % 2 ? 0.3 : -0.3), 0.9, 0.9); (this.junk.o.material as THREE.MeshStandardMaterial).color.setHex(JC[j]); } P.snd.soft(); P.now('paipai', JUNK[j], 1.6); const s = CABS[k].star; if (c === s[0] && r === s[1]) P.then('paipai', '画是正着的，柜子是倒着的……', 2.2); this.after = () => { this.open_[i] = 0; }; return; }
    P.snd.good(); P.progress(); if (k === 0) { this.key_.visible = true; this.keyT = 0; this.key_.position.copy(this.spot(k, c, r)).add(new THREE.Vector3(0, 0.05, 0.24)); P.now('paipai', '找到了！一把小钥匙！', 1.8); this.after = () => { this.open_[i] = 0; this.S.s.room = 1; this.S.save(); this.close(); P.then('paipai', '左右反了，上下也反了。', 2.2); }; }
    else { this.box.visible = true; this.box.position.copy(this.spot(k, c, r)).add(new THREE.Vector3(0, 0.02, 0.26)); P.now('paipai', '一个小木盒！用钥匙试试。', 1.8); this.after = () => { this.close(); this.S.s.room = 2; this.S.save(); P.bag(); this.S.got(2, ['paipai', '打开了！里面有东西在闪！']); P.talk([['paipai', '还有一页日记，字好大。', 2.2], ['paipai', '「他们走了。我把灯点着，等他们回来。」', 3.8]]); }; }
  }
  key(): boolean {
    const P = this.P, i = P.g.input; if (this.mode === 'pull') { if (i.pressed('KeyF')) this.call(); else if (i.pressed('KeyQ') && this.to === 0) { this.home(); } return true; } if (this.cab < 0) return false; if (this.wait > 0) return true; const C = CABS[this.cab], go = (x: number, y: number) => { this.cur = [Math.max(0, Math.min(C.n - 1, this.cur[0] + x)), Math.max(0, Math.min(C.m - 1, this.cur[1] + y))]; P.snd.tick(); };
    if (i.pressed('KeyA') || i.pressed('ArrowLeft')) go(-1, 0); else if (i.pressed('KeyD') || i.pressed('ArrowRight')) go(1, 0); else if (i.pressed('KeyW') || i.pressed('ArrowUp')) go(0, -1); else if (i.pressed('KeyS') || i.pressed('ArrowDown')) go(0, 1);
    else if (i.pressed('KeyE')) this.open(); else if (i.pressed('KeyR') && this.turnable) { this.turned ^= 1; P.snd.tick(); } else if (i.pressed('KeyQ')) this.close(); return true;
  }
  /** 口令还没开始，先不玩了 */
  private home() { const P = this.P; this.reset(); P.setSquad(FOUR, 'jiaxun'); }
  private rack() {
    const P = this.P, s = this.S.s; P.now('paipai', '杯子架上有八个小杯子，一个大杯子。', 2.6); if (s.room < 2) return; P.then('paipai', '挂钩也是！八个小的，一个大的。', 2.6); if (s.room >= 3) return; s.room = 3; this.S.save(); P.progress(); const done = P.s.stage === 'done'; P.talk([['tangtuan', '（上面）八个小的，一个大的……', 2.4], ['tangtuan', done ? '这里住过八个孩子，还有石巨人！' : '这里住过八个孩子，还有写日记的人！', 2.8], ['jiashuo', '（上面）和我们一样多！', 2]]);
  }
  e() {
    const P = this.P, s = this.S.s; if (this.mode !== 'none') return true;
    if (this.inside) { const k = this.cabAt(); if (this.din(DOOR) < 1.2) { this.leave(); return true; } if (k >= 0) { if (s.room > k) P.now('paipai', '这个柜子找过了。', 1.6); else if (k > s.room) { P.now('paipai', '先看那个小一点的柜子。', 2); } else this.look(k); return true; } if (this.din(RACK) < 1.5) { this.rack(); return true; } return true; }
    if (!this.ok) { if (P.dist(BASKET) < 2 && P.local().y < 4 && !P.sled.riding) { P.now(P.g.active, '一个大篮子。等三座塔开好再来玩。', 2.2); return true; } return false; } if (this.nearS()) { this.pull(); return true; }
    if (this.nearB()) { if (s.lift) { this.again(); return true; } if (!this.all) { P.now(P.g.active, '篮子只坐得下一个人。谁坐，谁拉？', 2.4); P.then('tangtuan', '先去木架子那里，试试力气。', 2.2); P.err(); } else if (P.g.active !== 'tangtuan') { P.now(P.g.active, '让汤团想一想，谁坐，谁拉。', 2); P.err(); } else this.think(); return true; } return false;
  }
  q() { const P = this.P; if (!this.ok || P.g.active !== 'tangtuan' || this.S.s.lift || P.dist(MID) > 4.6) return false; if (!this.all) { P.now('tangtuan', '先去木架子那里，试试力气。', 2.4); P.err(); } else this.think(); return true; }
  f() { return false; }
  // ---------- 每帧 ----------
  update(dt: number, t: number) {
    const P = this.P; void t; this.sackT = Math.max(0, this.sackT - dt); this.helpT = Math.max(0, this.helpT - dt); if (this.wait > 0 && (this.wait -= dt) <= 0) { const f = this.after; this.after = null; f?.(); }
    if (this.ok && P.dist(BASKET) < 9 && this.S.quiet() && !this.S.s.seen.includes('store') && this.S.once('store')) { P.g.ui.clearLines(); P.shot([X + 7.6, 3.4, -42], [X + 5.6, -2.6, -40.6], [X - 0.2, -2.0, -32.6], 7.6); P.play([[0.5, () => P.now('paipai', '快看下面！倒挂着一间小房子！', 2.2)], [2.9, () => P.now('jiashuo', '它翻了个跟头，屋顶朝下！', 2.1)], [5.2, () => P.now('jiaxun', '铁链好粗，挂得很牢。', 2)], [7.7, () => { P.look(-0.6); P.talk([['tangtuan', '那边有个篮子，可以送人下去。', 2.4]]); }]]); }
  }
  /** 篮子、坐篮子的人、沙袋、抽屉 */
  late() {
    const P = this.P, r = this.rider; if (r && this.mode !== 'none' && !this.inside) { const b = this.basket.position, a = P.g.actors[r], low = r === 'tangtuan' ? 0.35 : 0.1; a.teleport(P.sh.world(b.x, b.y + low, b.z), this.to > 2 ? Math.PI : 0); a.pose = 'idle'; }
    if (this.mode !== 'none' && !this.inside) for (const [k, x, z] of [[0, ...ROPE[0]], [1, ...ROPE[1]]] as [number, number, number][]) for (const id of FOUR) { const p = P.posts.get(id); if (!p || Math.abs(p.at[0] - x) > 0.05 || Math.abs(p.at[1] - z) > 0.05) continue; /* 站在最前面的人，两只手抓着绷直的绳子 */ const a = P.g.actors[id], h = a.def.height, y = Y1 + h * 0.62 + Math.sin(performance.now() * 0.002) * 0.02; const A = new THREE.Vector3(X + (k ? 1.25 : -1.25), 4.21, -19.53), B = new THREE.Vector3(x, 1.25, z - 0.45), on = (yy: number) => { const u = (yy - B.y) / (A.y - B.y); return P.sh.world(B.x + (A.x - B.x) * u, yy, B.z + (A.z - B.z) * u); }; reach(a, 'Right', on(y + h * 0.10)); reach(a, 'Left', on(y - h * 0.06)); }
    if (this.cab >= 0 && this.inside) { P.gone.add('paipai'); P.g.actors.paipai.teleport(this.G(CABS[this.cab].at[0], 0.05, HZ - 0.35), Math.PI); /* 站到镜头后面去，说的话落到屏幕下方，不挡抽屉 */ }
  }
  anim(dt: number, t: number) {
    const P = this.P, sp = this.p >= 3 ? 0.42 : 0.75; this.p += Math.max(-dt * sp, Math.min(dt * sp, this.to - this.p)); this.tilt += (this.tiltTo - this.tilt) * Math.min(1, dt * 4); const i = Math.min(3, Math.floor(this.p)), f = this.p - i, e = f * f * (3 - 2 * f), sw = this.p > 0.02 ? Math.sin(t * 1.3) * 0.035 : 0; this.basket.position.lerpVectors(PATH[i], PATH[i + 1], e); this.basket.rotation.set(0, 0, this.tilt + sw); { const b = this.basket.position, a = this.tilt + sw, tx = b.x - Math.sin(a) * 2.68, ty = b.y + Math.cos(a) * 2.68, L = Math.max(0.05, 6.08 - ty); this.cord.position.set(tx, ty, b.z); this.cord.scale.y = Math.hypot(L, X - tx); this.cord.rotation.z = Math.atan2(tx - X, L); this.cart.position.z = b.z; }
    { const u = this.sackT > 0 ? Math.min(1, (1.8 - this.sackT) * 3) * Math.min(1, this.sackT * 2.5) : 0; this.sack.position.y = Y1 + 0.26 + this.sackN * 0.33 * u; }
    this.fog(t); if (this.mode === 'pull' && !P.g.cinematic) P.view(new THREE.Vector3(X + 4.9, Y1 + 3.2, -12.6), new THREE.Vector3(X - 0.3, Y1 + 1.5 + this.p * 0.35, -20.5 - this.p * 1.2)); if (!this.inside) return; const sd = this.S.s;
    // 抽屉
    CABS.forEach((C, k) => { for (let r = 0; r < C.m; r++) for (let c = 0; c < C.n; c++) { const j = k * 9 + r * C.n + c, q = this.spot(k, c, r), o = this.pull_[j] = (this.pull_[j] ?? 0) + ((this.open_[j] ? 0.24 : 0) - (this.pull_[j] ?? 0)) * Math.min(1, dt * 8); this.drw.setMatrixAt(j, this.M.makeTranslation(q.x, q.y, q.z + o)); } }); this.drw.instanceMatrix.needsUpdate = true;
    { const J = this.junk; J.t += dt; J.o.visible = J.t < 1.6; if (J.o.visible) { J.v.y -= 6 * dt; J.o.position.addScaledVector(J.v, dt); J.o.rotation.x += dt * 7; if (J.o.position.y < 0.08) { J.o.position.y = 0.08; J.v.set(J.v.x * 0.5, 0, J.v.z * 0.5); } } }
    if (this.key_.visible) { this.keyT += dt; this.key_.position.y += dt * 0.12; this.key_.rotation.y += dt * 4; if (this.keyT > 1.6) this.key_.visible = false; } if (this.box.visible && this.cab < 0) this.box.visible = false; void sd;
    const on = this.cab >= 0; this.aim.visible = on; this.card.o.visible = on; this.good.visible = on && this.helpT > 0; if (!on) return;
    const C = CABS[this.cab], q = this.spot(this.cab, ...this.cur), zf = 0.155 + (this.pull_[this.cab * 9 + this.cur[1] * C.n + this.cur[0]] ?? 0); this.aim.position.set(q.x, q.y, q.z + zf); if (this.good.visible) { const g = this.spot(this.cab, ...flip(this.cab)); this.good.position.set(g.x, g.y, g.z + 0.158); this.good.scale.setScalar(1.02 + Math.sin(t * 8) * 0.05); }
    // 自己摆镜头：柜子在右，画在左
    const c = new THREE.Vector3(ROOM.x + C.at[0] - 0.55, ROOM.y + C.at[1] + 0.02, ROOM.z + C.at[2]), pos = c.clone().add(new THREE.Vector3(0, 0.05, 2.35)); P.view(pos, c); const cam = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined, hh = Math.tan(((cam?.fov ?? 50) * Math.PI) / 360), asp = cam?.aspect ?? 1.7; this.card.ang += (this.turned * Math.PI - this.card.ang) * Math.min(1, dt * 6); const K = this.card.o; K.scale.setScalar(hh * 1.06); K.position.set(pos.x - hh * Math.min(asp * 0.52, 0.86), pos.y + hh * 0.04, pos.z - 1); K.rotation.set(0, 0, this.card.ang);
  } private pull_: number[] = [];
  private mv = new THREE.Vector3(); private ms = new THREE.Vector3();
  private fog(t: number) {
    const P = this.P, cam = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined, m = this.mist, on = !!cam && !this.inside && Math.hypot(cam.position.x - P.O.x - X, cam.position.z - P.O.z + 34) < 26; m.visible = on; if (!on || !cam) return; (m.material as THREE.MeshBasicMaterial).color.setHex(P.look6.sky === 'night' ? 0x6f8fbd : P.look6.sky === 'storm' ? 0xc3cfdc : 0xf6f1ee);
    for (let i = 0; i < 22; i++) { const a = i * 2.399, r = 1.5 + Math.sqrt(i) * 2.1; m.setMatrixAt(i, this.M.compose(this.mv.set(X + Math.cos(a) * r + Math.sin(t * 0.12 + i) * 0.7, -8.3 + (i % 5) * 0.42 + Math.sin(t * 0.2 + i * 2) * 0.25, -40.5 + Math.sin(a) * r * 0.5), cam.quaternion, this.ms.setScalar(Math.min(4.2 + (i % 4) * 0.8, 1.7 * Math.hypot(Math.max(0, Math.abs(this.mv.x - X) - 2.7), Math.max(0, -5.4 - this.mv.y), Math.max(0, Math.abs(this.mv.z + 33.3) - 2.4)))))); } /* 雾绕开小屋：离屋子多近就缩多小，不会插进屋檐里 */ m.instanceMatrix.needsUpdate = true;
  }
  restore() { this.close(); if (this.inside) this.P.art?.indoor(false); this.inside = false; this.room.visible = false; this.mode = 'none'; this.rider = null; this.p = this.to = 0; this.tilt = this.tiltTo = 0; this.turnable = false; }
  step(): Step { const s = this.S.s; if (this.mode !== 'none') return 'sPull'; if (this.inside) return this.cab >= 0 ? 'sDraw' : s.room < 2 ? 'sRoom' : s.room < 3 ? 'sCups' : 'sOut'; return s.lift ? 'sDown' : !this.all ? 'sTry' : 'sPlan'; }
  target(st: Step): XZ | null { return st === 'sTry' ? STAND : st === 'sPlan' || st === 'sDown' ? BASKET : null; }
  help(st: Step) { if (st === 'sDraw') this.helpT = 9; } /** 提示到了第二级：可以把画转过来看 */ tier(n: number, st: Step) { if (st === 'sDraw' && n >= 1) this.turnable = true; }
  task(st: Step): Task {
    const P = this.P, s = this.S.s; if (this.mode === 'ride') return { title: '倒挂的小房子' }; if (st === 'sPull') return { title: '送派派下去', tip: '按 [F] 喊口令，数到 1 再按 [F]', n: [this.to, 3, '放绳子'] }; if (st === 'sTry') return { title: '倒挂的小房子', tip: this.nearS() ? (s.pulled.includes(P.g.active) ? '按 [1] [2] [3] [4] 换个人' : '按 [E] 拉一下') : '走到木架子旁，试试力气', n: [s.pulled.length, 4, '试过的人'] };
    if (st === 'sPlan') return { title: '谁坐，谁拉？', tip: P.next('tangtuan', '按 [Q] 打开推理本') }; if (st === 'sDown') return { title: '倒挂的小房子', tip: this.nearB() ? '按 [E] 再送派派下去' : '走到篮子旁边' }; if (st === 'sDraw') return { title: '画上的星星，在哪个抽屉？', tip: '[W] [A] [S] [D] 选，按 [E] 拉开' };
    if (st === 'sRoom') return { title: '倒过来的小房子', tip: this.cabAt() === s.room ? '按 [E] 看柜子和画' : s.room ? '去看大一点的柜子' : '去看小一点的柜子', list: [{ done: s.room > 0, who: 'paipai', text: '小柜子' }, { done: s.room > 1, who: 'paipai', text: '大柜子' }] }; if (st === 'sCups') return { title: '谁住过这里？', tip: this.din(RACK) < 1.5 ? '按 [E] 看看杯子架' : '看看墙边的杯子架' }; return { title: '回到上面去', tip: this.din(DOOR) < 1.2 ? '按 [E] 坐篮子上去' : '走到门口' };
  }
  fNow() { return this.mode === 'pull'; }
  keys(k: [string, string][]) {
    const P = this.P, s = this.S.s; if (this.mode === 'pull') { k.push(['F', '喊口令']); if (!this.to) k.push(['Q', '先不送']); return; } if (this.cab >= 0) { k.push(['W A S D', '选抽屉'], ['E', '拉开']); if (this.turnable) k.push(['R', '把画转半圈']); k.push(['Q', '先离开']); return; }
    if (this.inside) { const c = this.cabAt(); if (this.din(DOOR) < 1.2) k.push(['E', '坐篮子上去']); else if (c >= 0 && c === s.room) k.push(['E', '看柜子']); else if (this.din(RACK) < 1.5) k.push(['E', '看杯子架']); return; }
    if (!this.ok) return; if (this.nearS()) { if (!s.pulled.includes(P.g.active)) k.push(['E', '拉一下']); } else if (this.nearB() && s.lift) k.push(['E', '送派派下去']); if (this.all && !s.lift && P.g.active === 'tangtuan') k.push(['Q', '想一想']);
  }
  /** 分两边那一页：号码跟着人走，和右上角的一样 */
  private digit = (e: KeyboardEvent) => { const d = /^(?:Digit|Numpad)([1-4])$/.exec(e.code); if (d && !e.repeat) document.querySelector<HTMLElement>(`button[data-no6="${d[1]}"]`)?.click(); };
  dispose() { window.removeEventListener('keydown', this.digit); this.close(); this.drw.dispose(); this.mist.dispose(); }
}
