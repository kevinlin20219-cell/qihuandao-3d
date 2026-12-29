// T8：风口广场。5×5 冰砖，有的底下是风口。汤团最重，踩到风口只滑回上一格；别人会被吹回起点，滚成小雪球。
// 两轮：第一轮 5×5，走到红把手，学会规则；扳下去冰砖翻面，变成 6×6，风更大（踩错滑回三格），要走回朋友这边扳黄把手，有两处得把两个数字合起来想。
// 每块安全的砖上有小风车，转几个 = 上下左右有几个风口。汤团按 Q 在想好的地方插小红旗。踩错不扣东西，那一格自己插上旗，走过的格子都留着。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { CharId } from '../data/characters';
import type { Ch6Play } from './chapter6_play';
import { CELL, COURT_BACK, HANDLE, HANDLE2, Y1, type XZ } from './ch6_layout';
import { COURT, COURT2 } from './ch6_grid';
import type { Part, Step } from './ch6_state';

const SIZE = 11, FLIP = 1.8, MAX = 36;
export class Court implements Part {
  stages: Part['stages'] = ['court']; private tiles: THREE.InstancedMesh; private blades: THREE.InstancedMesh; private poles: THREE.InstancedMesh; private flags: THREE.InstancedMesh; private nums: THREE.InstancedMesh[] = []; private aim: THREE.Mesh; private lever: THREE.Mesh; private lever2: THREE.Mesh; private puffs: THREE.Mesh[] = []; private puffT = 0; private puffAt: XZ = [0, 0];
  private M = new THREE.Matrix4(); private qt = new THREE.Quaternion(); private v = new THREE.Vector3(); private dirty = true; private demoed = false; private helpC: number | null = null; private helpT = 0; private slides = 0; private trail: number[] = []; private flip = 0; private old: { known: number[]; flags: number[] } | null = null; private vague = 0; private zoomed = false; private tilt = 0; private tilted = -1;
  constructor(private P: Ch6Play) {
    const inst = (g: THREE.BufferGeometry, m: THREE.Material, n: number, name: string) => { const o = new THREE.InstancedMesh(P.track(g), m, n); o.name = 'ch6_' + name; o.receiveShadow = true; o.frustumCulled = false; P.root.add(o); return o; };
    this.tiles = inst(new THREE.BoxGeometry(CELL - 0.09, 0.05, CELL - 0.09), P.std(0xffffff), MAX, 'tiles'); this.poles = inst(new THREE.CylinderGeometry(0.022, 0.075, 0.56, 7), P.std(0x8a6446), MAX * 3, 'pin_poles');
    // 小风车：四片叶子
    { const g = new THREE.BufferGeometry(), p: number[] = []; for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), r = 0.25; p.push(0, 0, 0, c * r, s * r, 0.02, c * r * 0.72 - s * r * 0.62, s * r * 0.72 + c * r * 0.62, 0); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); this.blades = inst(g, P.track(new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 0.8 })), MAX * 3, 'pinwheels'); }
    { const pole = new THREE.CylinderGeometry(0.025, 0.025, 0.9, 6).toNonIndexed(), cloth = new THREE.BoxGeometry(0.4, 0.26, 0.02).toNonIndexed(); pole.translate(0, 0.45, 0); cloth.translate(0.21, 0.74, 0); const a = [...pole.getAttribute('position').array, ...cloth.getAttribute('position').array], n = [...pole.getAttribute('normal').array, ...cloth.getAttribute('normal').array], g = new THREE.BufferGeometry(); pole.dispose(); cloth.dispose(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); this.flags = inst(g, P.std(0xd9382a), MAX, 'flags'); this.flags.castShadow = true; }
    for (let d = 0; d < 4; d++) { const t = P.tex((c) => { c.fillStyle = 'rgba(255,254,248,.95)'; c.beginPath(); c.arc(64, 64, 58, 0, 7); c.fill(); c.fillStyle = '#19334d'; c.font = '700 88px "QHD Round", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(d), 64, 70); }, 128, 128), g = new THREE.PlaneGeometry(1.05, 1.05); g.rotateX(-Math.PI / 2); this.nums.push(inst(g, P.track(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })), MAX, 'num' + d)); }
    { const g = new THREE.RingGeometry(0.78, 0.94, 4, 1, Math.PI / 4); g.rotateX(-Math.PI / 2); this.aim = P.mesh(g, P.glow(0xd9382a, 0.75), 0, Y1 + 0.07, 0); this.aim.visible = false; }
    P.still(P.box(HANDLE[0] + 0.9, Y1 + 0.3, HANDLE[1], 0.3, 0.6, 0.3, 0x59656e)); this.lever = P.box(HANDLE[0] + 0.9, Y1 + 0.85, HANDLE[1], 0.08, 0.7, 0.08, 0xd9382a);
    P.still(P.box(HANDLE2[0] - 0.65, Y1 + 0.3, HANDLE2[1] + 0.6, 0.3, 0.6, 0.3, 0x59656e)); this.lever2 = P.box(HANDLE2[0] - 0.65, Y1 + 0.85, HANDLE2[1] + 0.6, 0.08, 0.7, 0.08, 0xffc21a, 0x7a5200);
    const pm = P.track(new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); for (let i = 0; i < 5; i++) this.puffs.push(P.mesh(new THREE.TorusGeometry(0.5, 0.07, 6, 20), pm, 0, 0, 0)); for (const o of this.puffs) { o.rotation.x = Math.PI / 2; o.visible = false; }
  }
  get done() { return this.P.past('court'); }
  /** 这一轮的题 */
  private get G() { return this.P.s.cround ? COURT2 : COURT; }
  /** 第 k 格的中心 */
  at(k: number, G = this.G): XZ { const c = SIZE / G.n, [i, j] = G.ij(k); return [-SIZE / 2 + c * (i + 0.5), SIZE - c * (j + 0.5)]; }
  restore() {
    const P = this.P, s = P.s, G = this.G; if (!s.known.length) { s.known = [G.start]; s.at = G.start; }
    // 换过图（12-29）：旧存档里走过的格子，在新图里是风口、或者和起点连不上的，都不算
    { const old = new Set(s.known), L = G.isBad(G.start) ? [] : [G.start]; for (const c of L) for (const q of G.near(c)) if (old.has(q) && !G.isBad(q) && !L.includes(q)) L.push(q); if (L.length !== s.known.length) { s.known = L; s.flags = s.flags.filter((k) => !L.includes(k)); if (!L.includes(s.at)) s.at = G.start; } }
    this.dirty = true; this.flip = 0; this.old = null; this.trail = [s.at];
    if (s.stage === 'court' && (s.cround || s.known.length > 1)) { P.place('tangtuan', this.at(s.at), s.cround ? 0 : Math.PI); this.demoed = true; if (s.cround) P.look(Math.PI); }
  }
  /** 哪一格（-1 = 不在广场里）；只算格子中间那一块，擦边不算 */
  private cell(p: THREE.Vector3, m = 0.24) { const G = this.G, c = SIZE / G.n, i = Math.floor((p.x + SIZE / 2) / c), j = Math.floor((SIZE - p.z) / c); if (i < 0 || i >= G.n || j < 0 || j >= G.n) return -1; const q = this.at(G.id(i, j)); return Math.abs(p.x - q[0]) < c / 2 - m && Math.abs(p.z - q[1]) < c / 2 - m ? G.id(i, j) : -1; }
  /** ang：翻面的时候冰砖转到哪里；第二轮往回走，数字和风车都转过来朝着镜头 */
  private draw(G = this.G, known = this.P.s.known, flags = this.P.s.flags, ang = 0) {
    const c = new THREE.Color(), cnt = [0, 0, 0, 0], one = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0), ax = new THREE.Vector3(1, 0, 0), sz = SIZE / G.n, k1 = (sz - 0.09) / (CELL - 0.09), o = G === COURT2 ? -1 : 1, sc = new THREE.Vector3(k1, 1, k1), nk = new THREE.Vector3(sz / CELL, 1, sz / CELL), nq = new THREE.Quaternion().setFromAxisAngle(up, o < 0 ? Math.PI : 0); let f = 0, b = 0;
    for (let k = 0; k < G.n * G.n; k++) { const [x, z] = this.at(k, G), on = known.includes(k); this.tiles.setMatrixAt(k, this.M.compose(this.v.set(x, Y1 + 0.03 + Math.abs(Math.sin(ang)) * sz * 0.42, z), this.qt.setFromAxisAngle(ax, ang), sc)); this.tiles.setColorAt(k, c.setHex(on ? 0xe9f6fd : o < 0 ? 0x86b2d6 : 0x9cc3dc)); if (ang) continue;
      if (on) { const n = G.num(k); this.nums[n].setMatrixAt(cnt[n]++, this.M.compose(this.v.set(x, Y1 + 0.062, z + 0.14 * sz * o), nq, nk)); for (let i = 0; i < 3; i++) this.poles.setMatrixAt(b++, this.M.makeTranslation(x + (i - 1) * 0.44 * sz, Y1 + 0.31, z - 0.33 * sz * o)); }
      if (flags.includes(k)) this.flags.setMatrixAt(f++, this.M.compose(this.v.set(x, Y1 + 0.04, z), nq, one)); }
    this.tiles.count = G.n * G.n; this.nums.forEach((q, i) => { q.count = cnt[i]; q.instanceMatrix.needsUpdate = true; }); this.flags.count = f; this.poles.count = this.blades.count = b; for (const q of [this.tiles, this.poles, this.flags]) q.instanceMatrix.needsUpdate = true; if (this.tiles.instanceColor) this.tiles.instanceColor.needsUpdate = true;
  }
  private blow(at: XZ, id: CharId, to: XZ, roll: boolean) { const P = this.P; this.puffT = 1; this.puffAt = at; P.snd.gust(); if (roll) P.snd.roll(); P.float(id, to, roll ? 1.2 : 0.7, roll ? 1.3 : 0.25, undefined, roll); }
  update() {
    const P = this.P, s = P.s, a = P.g.leader, p = P.local();
    if (!this.demoed && !P.busy && p.z < 13.4) { this.demo(); return; } if (P.busy) { this.last = null; return; }
    // 沿着上一帧到这一帧走过的线，一小步一小步地看踩到了哪一格：跑得快、电脑卡的时候也不会跨过去
    const q0 = this.last, D = q0 ? Math.hypot(p.x - q0[0], p.z - q0[1]) : 0, n = q0 && D < 4 ? Math.max(1, Math.ceil(D / 0.12)) : 1; if (D >= 4) this.edge = 0; this.last = [p.x, p.z];
    for (let i = 1; i <= n; i++) { const k = i / n, x = q0 && n > 1 ? q0[0] + (p.x - q0[0]) * k : p.x, z = q0 && n > 1 ? q0[1] + (p.z - q0[1]) * k : p.z, c = this.tread(x, z, D < 4 ? D / n : 0); if (c >= 0 && this.enter(c, a.def.id)) return; }
  }
  private last: XZ | null = null; private edge = 0;
  /** 脚踩在哪一格。擦个边不算；可是沿着砖缝一直走，走满大半步就算踩上了，不能从缝里溜过去 */
  private tread(x: number, z: number, step: number) {
    const v = this.v.set(x, 0, z), c = this.cell(v); if (c >= 0) { this.edge = 0; return c; } const r = this.cell(v, 0); if (r < 0) { this.edge = 0; return -1; }
    this.edge += step; if (this.edge < 0.8) return -1; this.edge = 0; return r;
  }
  /** 踩上第 c 格；被风吹走了就回 true */
  private enter(c: number, who: CharId): boolean {
    const P = this.P, s = P.s, G = this.G;
    if (who !== 'tangtuan') { if (!s.cround && c === G.start) return false; this.blow(this.at(c), who, COURT_BACK, true); P.err(); P.now('tangtuan', '你太轻了，会被吹走。让我先走。', 2.4); return true; }
    if (c === s.at) return false;
    if (G.isBad(c)) {
      this.slides++; if (!s.flags.includes(c)) s.flags.push(c); const T = this.trail, L0 = T.length, to = T[Math.max(0, T.length - (s.cround ? 3 : 1))] ?? s.at; T.length = Math.max(1, T.indexOf(to) + 1); s.at = to; const back = L0 - T.length + 1; this.dirty = true; P.save(); P.err(); this.blow(this.at(c), 'tangtuan', this.at(to), false);
      P.now('tangtuan', s.cround ? `风好大！滑回来${['', '一', '两', '三', '四'][Math.min(4, back)]}格。这里记下来。` : this.slides === 1 ? '哇！还好我重，只滑回来一格。' : '这里也有风口，记下来了。', 2.2); return true;
    }
    s.at = c; { const k = this.trail.indexOf(c); if (k >= 0) this.trail.length = k + 1; else this.trail.push(c); } if (s.known.includes(c)) return false;
    s.known.push(c); s.flags = s.flags.filter((k) => k !== c); this.dirty = true; P.snd.ding(G.num(c)); P.save(); P.progress(); const n = G.num(c);
    if (s.cround) {
      if (c === G.goal) P.now('tangtuan', '走到头了！黄把手就在旁边。', 2.2);
      else { const S = G.sure(s.known), u = G.near(c).filter((k) => !s.known.includes(k) && !s.flags.includes(k)); if (n && u.length > 1 && !u.some((k) => S.includes(k)) && this.vague++ < 3) P.now(this.vague === 1 ? 'jiaxun' : 'tangtuan', this.vague === 1 ? '光看一个数字不够，再找一个！' : '这里分不清。绕过去再看一个数字。', 2.6); } return false;
    }
    if (c === G.goal) P.now('tangtuan', '走到头了！这里有个红把手。', 2.2); else if (s.known.length === 2) P.now('tangtuan', n === 3 ? '三个风车都在转！前面、左边、右边都有风口。' : n ? `转了 ${n} 个，旁边有 ${n} 个风口。` : '风车一个也没转，旁边都没有风口。', 3); else if (n === 3) P.now('tangtuan', '三个都在转！得退回去绕路。', 2.4); else if (n === 0) P.now('tangtuan', '一个也没转，旁边都能走。', 2); return false;
  }
  /** 甲溯先跑上去，被吹回来，滚成雪球 */
  private demo() {
    const P = this.P, [x, z] = this.at(COURT.id(2, 0), COURT), v = this.at(COURT.id(1, 1), COURT); this.demoed = true; P.g.ui.clearLines(); P.row([0, 13.8], 'tangtuan'); P.place('jiashuo', [0.9, 11.8]); P.shot([4.6, 4.8, 15.6], [3.4, 4.4, 14.6], [-0.6, 1.4, 8.6], 3.9);
    P.play([[0.3, () => { P.now('jiashuo', '我先过去看看！', 1.4); P.float('jiashuo', [x, z], 0.9, 0, undefined, false); }], [1.4, () => P.float('jiashuo', v, 0.8, 0, undefined, false)], [2.3, () => { this.blow(v, 'jiashuo', [1.4, 13], true); P.now('jiashuo', '哇啊啊——！', 1.2); }], [3.9, () => { P.place('jiashuo', [1.4, 13], -1.9); P.place('tangtuan', [-0.6, 14.8], 2.5); P.place('jiaxun', [1.35, 14.5], 3.1); P.place('paipai', [0.4, 15.2], 2.8); P.shot([-2.5, 3.1, 10.5], [-2, 2.8, 10.9], [0.9, 1.55, 13.7], 3.5); P.now('jiashuo', '呸呸，满嘴都是雪。', 1.8); }], [5.7, () => P.now('jiaxun', '哈哈，变成小雪人啦！', 1.7)],
      // 甲溯的口头禅（用户 12-26 18:30）：镜头推近，跺两下脚，这一句单独说
      [7.4, () => { P.shot([-1, 2.2, 11.9], [-0.35, 2, 12.15], [1.45, 1.62, 13.1], 4.6); P.now('jiashuo', '哼，你们太坏了！', 2.4); this.stomp(); }], [7.95, () => this.stomp()], [9.9, () => { P.float('jiaxun', [1.35, 13.85], 0.6, 0, () => P.post('jiaxun', { at: [1.35, 13.85], pose: 'hold', look: [1.4, 13] }), false); P.now('jiaxun', '好啦，哥哥帮你拍雪。', 2); }],
      [12, () => { P.unpost('jiashuo'); P.unpost('jiaxun'); const s = P.s; if (!s.flags.includes(COURT.id(1, 1))) s.flags.push(COURT.id(1, 1)); this.dirty = true; P.look(0); P.talk([['paipai', '有的冰砖底下，藏着风口。', 2.2], ['tangtuan', '我最重，吹不远。我一格一格想。', 2.6], ['jiaxun', '看小风车！转几个，旁边就有几个风口。', 3], ['jiaxun', '旁边是前后左右，斜着的不算。', 2.6], ['paipai', '冰砖上的数字，也是这个意思。', 2.4]]); }]]);
  }
  private stomp() { const P = this.P; P.float('jiashuo', [1.4, 13], 0.34, 0.2, () => { P.snd.puff({ at: [1.4, 13] }); P.snd.soft(); P.post('jiashuo', { at: [1.4, 13], pose: 'idle', look: [-1, 12] }); }, false); }
  /** 汤团面前的那一格 */
  private front() { const P = this.P, a = P.g.leader, G = this.G, [i, j] = G.ij(P.s.at), x = Math.sin(a.yaw), z = Math.cos(a.yaw), di = Math.abs(x) > Math.abs(z) ? Math.sign(x) : 0, dj = di ? 0 : -Math.sign(z), a1 = i + di, b1 = j + dj; return a1 < 0 || a1 >= G.n || b1 < 0 || b1 >= G.n ? -1 : G.id(a1, b1); }
  /** 汤团站在冰砖上的时候，换成别人操作他也不动（不然会自己穿过风口跑回来） */
  stays() { const P = this.P; return P.s.stage === 'court' && this.cell(P.local(P.g.actors.tangtuan), 0) >= 0; }
  private inside() { const P = this.P; return P.g.active === 'tangtuan' && this.cell(P.local(), 0) >= 0; }
  q() {
    const P = this.P, s = P.s; if (P.g.active !== 'tangtuan' || !this.inside()) return false; const c = this.front(); if (c < 0) { P.now('tangtuan', '那边没有冰砖了。', 1.6); return true; } if (s.known.includes(c)) { P.now('tangtuan', '这一格我走过，没有风口。', 1.8); return true; }
    if (s.flags.includes(c)) s.flags = s.flags.filter((k) => k !== c); else s.flags.push(c); this.dirty = true; P.snd.tick(); P.save(); return true;
  }
  e() {
    const P = this.P, s = P.s, me = P.g.active === 'tangtuan', end = s.known.includes(this.G.goal);
    if (!s.cround) { if (P.dist(HANDLE) < 1.7) { if (me && end) this.turn(); return true; } if (me && P.dist(HANDLE2) < 1.4) { P.now('tangtuan', '黄把手冻住了，先去扳红的。', 2); return true; } return false; }
    if (P.dist(HANDLE2) > 1.4) return false; if (me && end) this.finish(); return true;
  }
  /** 第一轮走完，扳下红把手：冰砖翻面，换成第二轮 */
  private turn() {
    const P = this.P, s = P.s; this.old = { known: s.known, flags: s.flags }; s.cround = 1; s.known = [COURT2.start]; s.at = COURT2.start; s.flags = []; this.trail = [s.at]; this.vague = 0; P.save(); P.progress(); P.g.ui.clearLines(); P.snd.valve(); this.flip = FLIP + 1.7; P.shot([7.4, 8.6, 16.4], [6.6, 8, 15.2], [-0.4, 1.2, 5.2], 7.4); P.float('tangtuan', [4.2, 1], 0.7, 0.2, undefined, false);
    P.play([[0.2, () => P.now('tangtuan', '扳下来了！风小了……咦？', 1.4)], [1.7, () => { P.snd.gust(); P.snd.crack({ at: [0, 5] }); P.now('paipai', '快看，冰砖翻过来了！', 1.8); }], [3.8, () => { P.snd.gust(); P.now('jiaxun', '冰砖变多了，风也更大了！', 1.8); }], [5.8, () => P.now('jiashuo', '角落里还有一个黄把手！', 1.8)],
      [7.5, () => { P.g.actors.tangtuan.teleport(P.W(4.2, 1), 0); P.look(Math.PI); P.talk([['tangtuan', '那我走回去，再扳黄把手。', 2.4], ['jiaxun', '想好是风口，就按 Q 插小旗。', 2.6]]); }]]);
  }
  private finish() { const P = this.P; P.snd.valve(); P.sh.gate('court', true); P.goto('towers'); this.dirty = true; P.snd.good(); P.look(0); P.now('tangtuan', '风全停了！我们一起过去！', 2.2); P.talk([['jiashuo', '汤团，你是想出来的，不是猜的！', 2.2], ['tangtuan', '一个数字不够，就看两个。', 2.4], ['jiaxun', '前面有三座塔，水要一座一座流过去。', 2.8]]); }
  help() { this.helpC = this.G.next(this.P.s.known); this.helpT = 9; }
  /** 站上冰砖：镜头拉远、抬高，看得见整片数字；走下来再还原。抬高只在每轮第一次做，之后鼠标随便转 */
  private eye(dt: number) {
    const P = this.P, c = P.cam; if (!c) return; const on = P.s.stage === 'court' && this.inside(); if (on) this.zoomed = true; if (!this.zoomed || P.busy) return;
    if (on && this.tilted !== P.s.cround) { this.tilted = P.s.cround; this.tilt = 1.4; } const want = on ? 7.6 : 4.2; c.dist += (want - c.dist) * Math.min(1, dt * 2.6); if (!on && c.dist < 4.25) { c.dist = 4.2; this.zoomed = false; }
    if (this.tilt > 0) { this.tilt -= dt; c.pitch += (0.86 - c.pitch) * Math.min(1, dt * 3.4); } else if (!on && c.pitch > 0.45) c.pitch += (0.4 - c.pitch) * Math.min(1, dt * 2);
  }
  anim(dt: number, t: number) {
    this.eye(dt); const P = this.P, s = P.s; const run = !this.done, G = this.G, sz = SIZE / G.n, o = G === COURT2 ? -1 : 1;
    if (this.flip > 0) { this.flip = Math.max(0, this.flip - dt); const u = 1 - Math.min(1, this.flip / FLIP), O = this.old; if (u <= 0 && O) this.draw(COURT, O.known, O.flags); else if (u < 0.5 && O) this.draw(COURT, O.known, O.flags, Math.max(1e-3, u * Math.PI)); else this.draw(G, s.known, s.flags, u < 1 ? (u - 1) * Math.PI : 0); if (this.flip <= 0) { this.old = null; this.dirty = true; } }
    else if (this.dirty) { this.dirty = false; this.draw(); }
    // 小风车：转的几个是彩色的，不转的是灰的
    let b = 0; const c = new THREE.Color(), nk = new THREE.Vector3(sz / CELL, sz / CELL, 1); if (!this.flip) for (const k of s.known.slice().sort((x, y) => x - y)) { const [x, z] = this.at(k), n = run ? G.num(k) : 0; for (let i = 0; i < 3; i++) { const spin = i < n; this.blades.setMatrixAt(b, this.M.compose(this.v.set(x + (i - 1) * 0.44 * sz * o, Y1 + 0.60, z - (0.33 * sz - 0.03) * o), this.qt.setFromAxisAngle(new THREE.Vector3(0, 0, 1), (spin ? -t * 9 + i : 0.4) * o), nk)); this.blades.setColorAt(b, c.setHex(spin ? [0xd9382a, 0xf0a030, 0x2f87c0][i] : 0xb9c4cc)); b++; } }
    this.blades.instanceMatrix.needsUpdate = true; if (this.blades.instanceColor) this.blades.instanceColor.needsUpdate = true;
    this.helpT = Math.max(0, this.helpT - dt); const show = s.stage === 'court' && this.inside() && !P.busy, f = this.helpT > 0 && this.helpC !== null ? this.helpC : show ? this.front() : -1; this.aim.visible = f >= 0 && (this.helpT > 0 || !s.known.includes(f)); if (this.aim.visible) { const [x, z] = this.at(f); this.aim.position.set(x, Y1 + 0.07, z); (this.aim.material as THREE.MeshBasicMaterial).color.setHex(this.helpT > 0 ? 0x2f9a40 : 0xd9382a); this.aim.scale.setScalar((sz / CELL) * (this.helpT > 0 ? 1 + Math.sin(t * 6) * 0.08 : 1)); } if (this.helpC !== null && s.known.includes(this.helpC)) { this.helpC = null; this.helpT = 0; }
    this.puffT = Math.max(0, this.puffT - dt * 1.1); this.puffs.forEach((o, i) => { const u = 1 - this.puffT - i * 0.1; o.visible = this.puffT > 0 && u > 0; o.position.set(this.puffAt[0], Y1 + u * 2.6, this.puffAt[1]); o.scale.setScalar(0.6 + u * 0.7); (o.material as THREE.MeshBasicMaterial).opacity = this.puffT * 0.7; });
    for (const [l, on] of [[this.lever, this.done || !!s.cround], [this.lever2, this.done]] as [THREE.Mesh, boolean][]) l.rotation.x += ((on ? 0.9 : -0.5) - l.rotation.x) * Math.min(1, dt * 5);
  }
  step(): Step { const s = this.P.s; return s.known.includes(this.G.goal) ? 'handle' : s.cround ? 'court2' : this.demoed ? 'court' : 'enter'; }
  private get lv(): XZ { return this.P.s.cround ? HANDLE2 : HANDLE; }
  private get byLever() { return this.P.dist(this.lv) < (this.P.s.cround ? 1.4 : 1.7); }
  target(st: Step): XZ | null { return st === 'enter' ? [0, 12.4] : st === 'handle' ? this.lv : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'enter') return { title: '栅门打开了', tip: '往坡上走' }; if (st === 'handle') return { title: '关掉风口', tip: P.next('tangtuan', this.byLever ? '按 [E] 扳下把手' : `走到${s.cround ? '黄' : '红'}色把手旁边`) };
    const n = this.G.num(s.at); return { title: s.cround ? '风口广场：第二轮' : '风口广场：第一轮', tip: P.next('tangtuan', this.inside() ? (n ? `旁边有 ${n} 个风口，想好再走` : '旁边没有风口，都能走') : '走上冰砖') };
  }
  keys(k: [string, string][]) { const P = this.P; if (this.inside()) k.push(['Q', '插小旗']); if (P.s.known.includes(this.G.goal) && this.byLever && P.g.active === 'tangtuan') k.push(['E', '扳把手']); }
  dispose() { for (const o of [this.tiles, this.blades, this.poles, this.flags, ...this.nums]) o.dispose(); }
}
