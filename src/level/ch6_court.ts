// T8：风口广场。5×5 冰砖，有的底下是风口。汤团最重，踩到风口只滑回上一格；别人会被吹回起点，滚成小雪球。
// 每块安全的砖上有小风车，转几个 = 上下左右有几个风口。汤团按 Q 在想好的地方插小红旗。踩错不扣东西，那一格自己插上旗。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { CharId } from '../data/characters';
import type { Ch6Play } from './chapter6_play';
import { CELL, cellAt, cellOf, COURT_BACK, HANDLE, Y1, type XZ } from './ch6_layout';
import { COURT, N } from './ch6_grid';
import type { Part, Step } from './ch6_state';

export class Court implements Part {
  stages: Part['stages'] = ['court']; private tiles: THREE.InstancedMesh; private blades: THREE.InstancedMesh; private poles: THREE.InstancedMesh; private flags: THREE.InstancedMesh; private nums: THREE.InstancedMesh[] = []; private aim: THREE.Mesh; private lever: THREE.Mesh; private puffs: THREE.Mesh[] = []; private puffT = 0; private puffAt: XZ = [0, 0];
  private M = new THREE.Matrix4(); private qt = new THREE.Quaternion(); private v = new THREE.Vector3(); private dirty = true; private demoed = false; private helpC: number | null = null; private helpT = 0; private pull = 0; private slides = 0;
  constructor(private P: Ch6Play) {
    const inst = (g: THREE.BufferGeometry, m: THREE.Material, n: number, name: string) => { const o = new THREE.InstancedMesh(P.track(g), m, n); o.name = 'ch6_' + name; o.receiveShadow = true; o.frustumCulled = false; P.root.add(o); return o; };
    this.tiles = inst(new THREE.BoxGeometry(CELL - 0.09, 0.05, CELL - 0.09), P.std(0xffffff), 25, 'tiles'); this.poles = inst(new THREE.CylinderGeometry(0.018, 0.018, 0.42, 5), P.std(0x8a6446), 75, 'pin_poles');
    // 小风车：四片叶子
    { const g = new THREE.BufferGeometry(), p: number[] = []; for (let k = 0; k < 4; k++) { const a = (k / 4) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), r = 0.17; p.push(0, 0, 0, c * r, s * r, 0.02, c * r * 0.72 - s * r * 0.62, s * r * 0.72 + c * r * 0.62, 0); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); this.blades = inst(g, P.track(new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 0.8 })), 75, 'pinwheels'); }
    { const pole = new THREE.CylinderGeometry(0.025, 0.025, 0.9, 6).toNonIndexed(), cloth = new THREE.BoxGeometry(0.4, 0.26, 0.02).toNonIndexed(); pole.translate(0, 0.45, 0); cloth.translate(0.21, 0.74, 0); const a = [...pole.getAttribute('position').array, ...cloth.getAttribute('position').array], n = [...pole.getAttribute('normal').array, ...cloth.getAttribute('normal').array], g = new THREE.BufferGeometry(); pole.dispose(); cloth.dispose(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); this.flags = inst(g, P.std(0xd9382a), 25, 'flags'); this.flags.castShadow = true; }
    for (let d = 0; d < 4; d++) { const t = P.tex((c) => { c.fillStyle = 'rgba(255,254,248,.95)'; c.beginPath(); c.arc(64, 64, 58, 0, 7); c.fill(); c.fillStyle = '#19334d'; c.font = '700 88px "QHD Round", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(d), 64, 70); }, 128, 128), g = new THREE.PlaneGeometry(0.72, 0.72); g.rotateX(-Math.PI / 2); this.nums.push(inst(g, P.track(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })), 25, 'num' + d)); }
    { const g = new THREE.RingGeometry(0.78, 0.94, 4, 1, Math.PI / 4); g.rotateX(-Math.PI / 2); this.aim = P.mesh(g, P.glow(0xd9382a, 0.75), 0, Y1 + 0.07, 0); this.aim.visible = false; }
    P.still(P.box(HANDLE[0] + 0.9, Y1 + 0.3, HANDLE[1], 0.3, 0.6, 0.3, 0x59656e)); this.lever = P.box(HANDLE[0] + 0.9, Y1 + 0.85, HANDLE[1], 0.08, 0.7, 0.08, 0xd9382a);
    const pm = P.track(new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); for (let i = 0; i < 5; i++) this.puffs.push(P.mesh(new THREE.TorusGeometry(0.5, 0.07, 6, 20), pm, 0, 0, 0)); for (const o of this.puffs) { o.rotation.x = Math.PI / 2; o.visible = false; }
  }
  get done() { return this.P.past('court'); }
  restore() { const s = this.P.s; if (!s.known.length) { s.known = [COURT.start]; s.at = COURT.start; } this.dirty = true; if (s.stage === 'court' && s.known.length > 1) { const c = cellAt(...COURT.ij(s.at)); this.P.place('tangtuan', c); this.demoed = true; } }
  /** 哪一格（-1 = 不在广场里）；只算格子中间那一块，擦边不算 */
  private cell(p: THREE.Vector3, m = 0.24) { const [i, j] = cellOf(p.x, p.z); if (i < 0 || i >= N || j < 0 || j >= N) return -1; const c = cellAt(i, j); return Math.abs(p.x - c[0]) < CELL / 2 - m && Math.abs(p.z - c[1]) < CELL / 2 - m ? COURT.id(i, j) : -1; }
  private draw() {
    const P = this.P, s = P.s, c = new THREE.Color(), cnt = [0, 0, 0, 0], one = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
    let f = 0, b = 0; for (let k = 0; k < 25; k++) { const [x, z] = cellAt(...COURT.ij(k)), known = s.known.includes(k), bad = COURT.isBad(k), seen = bad && (this.done || s.flags.includes(k)); this.tiles.setMatrixAt(k, this.M.makeTranslation(x, Y1 + 0.03, z)); this.tiles.setColorAt(k, c.setHex(known ? 0xe9f6fd : 0x9cc3dc)); void seen;
      if (known) { const n = COURT.num(k); this.nums[n].setMatrixAt(cnt[n]++, this.M.makeTranslation(x, Y1 + 0.062, z + 0.42)); for (let i = 0; i < 3; i++) { const px = x + (i - 1) * 0.55, pz = z - 0.72; this.poles.setMatrixAt(b, this.M.makeTranslation(px, Y1 + 0.24, pz)); b++; } }
      if (s.flags.includes(k)) this.flags.setMatrixAt(f++, this.M.compose(this.v.set(x, Y1 + 0.04, z), this.qt.setFromAxisAngle(up, 0), one)); }
    this.nums.forEach((o, i) => { o.count = cnt[i]; o.instanceMatrix.needsUpdate = true; }); this.flags.count = f; this.poles.count = this.blades.count = b; for (const o of [this.tiles, this.poles, this.flags]) o.instanceMatrix.needsUpdate = true; if (this.tiles.instanceColor) this.tiles.instanceColor.needsUpdate = true;
  }
  private blow(at: XZ, id: CharId, to: XZ, roll: boolean) { const P = this.P; this.puffT = 1; this.puffAt = at; P.snd.gust(); if (roll) P.snd.roll(); P.float(id, to, roll ? 1.2 : 0.7, roll ? 1.3 : 0.25, undefined, roll); }
  update() {
    const P = this.P, s = P.s, a = P.g.leader, p = P.local();
    if (!this.demoed && !P.busy && p.z < 13.4) { this.demo(); return; } if (P.busy) return;
    const c = this.cell(p); if (c < 0) return;
    if (a.def.id !== 'tangtuan') { if (c === COURT.start) return; const at = cellAt(...COURT.ij(c)); this.blow(at, a.def.id, COURT_BACK, true); P.err(); P.now('tangtuan', '你太轻了，会被吹走。让我先走。', 2.4); return; }
    if (c === s.at) return;
    if (COURT.isBad(c)) { this.slides++; if (!s.flags.includes(c)) s.flags.push(c); this.dirty = true; P.save(); P.err(); this.blow(cellAt(...COURT.ij(c)), 'tangtuan', cellAt(...COURT.ij(s.at)), false); P.now('tangtuan', this.slides === 1 ? '哇！还好我重，只滑回来一格。' : '这里也有风口，记下来了。', 2); return; }
    s.at = c; if (!s.known.includes(c)) {
      s.known.push(c); s.flags = s.flags.filter((k) => k !== c); this.dirty = true; P.snd.ding(COURT.num(c)); P.save(); P.progress(); const n = COURT.num(c);
      if (c === COURT.goal) P.now('tangtuan', '走到头了！这里有一个把手。', 2.2); else if (s.known.length === 2) P.now('tangtuan', n === 3 ? '三个风车都在转！前面、左边、右边都有风口。' : n ? `转了 ${n} 个，旁边有 ${n} 个风口。` : '风车一个也没转，旁边都没有风口。', 3); else if (n === 3) P.now('tangtuan', '三个都在转！得退回去绕路。', 2.4); else if (n === 0) P.now('tangtuan', '一个也没转，旁边都能走。', 2);
    }
  }
  /** 甲溯先跑上去，被吹回来，滚成雪球 */
  private demo() {
    const P = this.P, [x, z] = cellAt(2, 0), v = cellAt(1, 1); this.demoed = true; P.g.ui.clearLines(); P.row([0, 13.8], 'tangtuan'); P.place('jiashuo', [0.9, 11.8]); P.shot([4.6, 4.8, 15.6], [3.4, 4.4, 14.6], [-0.6, 1.4, 8.6], 5.6);
    P.play([[0.3, () => { P.now('jiashuo', '我先过去看看！', 1.4); P.float('jiashuo', [x, z], 0.9, 0, undefined, false); }], [1.4, () => P.float('jiashuo', v, 0.8, 0, undefined, false)], [2.3, () => { this.blow(v, 'jiashuo', [1.4, 13], true); P.now('jiashuo', '哇啊啊——！', 1.2); }], [3.9, () => P.now('jiashuo', '呸呸，满嘴都是雪。', 1.8)],
      [5.7, () => { const s = P.s; if (!s.flags.includes(COURT.id(1, 1))) s.flags.push(COURT.id(1, 1)); this.dirty = true; P.look(0); P.talk([['paipai', '有的冰砖底下，是出风口。', 2.2], ['tangtuan', '我最重，吹不远。我一格一格想。', 2.6], ['jiaxun', '看小风车！转几个，旁边就有几个风口。', 3]]); }]]);
  }
  /** 汤团面前的那一格 */
  private front() { const P = this.P, a = P.g.leader, [i, j] = COURT.ij(P.s.at), x = Math.sin(a.yaw), z = Math.cos(a.yaw), di = Math.abs(x) > Math.abs(z) ? Math.sign(x) : 0, dj = di ? 0 : -Math.sign(z), a1 = i + di, b1 = j + dj; return a1 < 0 || a1 >= N || b1 < 0 || b1 >= N ? -1 : COURT.id(a1, b1); }
  private inside() { const P = this.P; return P.g.active === 'tangtuan' && this.cell(P.local(), 0) >= 0; }
  q() {
    const P = this.P, s = P.s; if (P.g.active !== 'tangtuan' || !this.inside()) return false; const c = this.front(); if (c < 0 || s.known.includes(c)) { P.now('tangtuan', '这一格我走过，没有风口。', 1.8); return true; }
    if (s.flags.includes(c)) s.flags = s.flags.filter((k) => k !== c); else s.flags.push(c); this.dirty = true; P.snd.tick(); P.save(); return true;
  }
  e() {
    const P = this.P, s = P.s; if (P.dist(HANDLE) > 1.7) return false; if (P.g.active !== 'tangtuan' || !s.known.includes(COURT.goal)) return true;
    this.pull = 1; P.snd.valve(); P.sh.gate('court', true); P.goto('towers'); this.dirty = true; P.snd.good(); P.now('tangtuan', '风停了！大家都过来吧！', 2.2); P.talk([['jiashuo', '汤团，你一步都没有乱猜！', 2.2], ['tangtuan', '每一步，都是数字告诉我的。', 2.4], ['jiaxun', '前面有三座塔，水要一座一座流过去。', 2.8]]); return true;
  }
  help() { this.helpC = COURT.next(this.P.s.known); this.helpT = 9; }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s; if (this.dirty) { this.dirty = false; this.draw(); } const run = !this.done;
    // 小风车：转的几个是彩色的，不转的是灰的
    let b = 0; const c = new THREE.Color(), one = new THREE.Vector3(1, 1, 1); for (let k = 0; k < 25; k++) if (s.known.includes(k)) { const [x, z] = cellAt(...COURT.ij(k)), n = run ? COURT.num(k) : 0; for (let i = 0; i < 3; i++) { const spin = i < n; this.blades.setMatrixAt(b, this.M.compose(this.v.set(x + (i - 1) * 0.55, Y1 + 0.46, z - 0.69), this.qt.setFromAxisAngle(new THREE.Vector3(0, 0, 1), spin ? -t * 9 + i : 0.4), one)); this.blades.setColorAt(b, c.setHex(spin ? [0xd9382a, 0xf0a030, 0x2f87c0][i] : 0xb9c4cc)); b++; } }
    this.blades.instanceMatrix.needsUpdate = true; if (this.blades.instanceColor) this.blades.instanceColor.needsUpdate = true;
    this.helpT = Math.max(0, this.helpT - dt); const show = s.stage === 'court' && this.inside() && !P.busy, f = this.helpT > 0 && this.helpC !== null ? this.helpC : show ? this.front() : -1; this.aim.visible = f >= 0 && (this.helpT > 0 || !s.known.includes(f)); if (this.aim.visible) { const [x, z] = cellAt(...COURT.ij(f)); this.aim.position.set(x, Y1 + 0.07, z); (this.aim.material as THREE.MeshBasicMaterial).color.setHex(this.helpT > 0 ? 0x2f9a40 : 0xd9382a); this.aim.scale.setScalar(this.helpT > 0 ? 1 + Math.sin(t * 6) * 0.08 : 1); } if (this.helpC !== null && s.known.includes(this.helpC)) { this.helpC = null; this.helpT = 0; }
    this.puffT = Math.max(0, this.puffT - dt * 1.1); this.puffs.forEach((o, i) => { const u = 1 - this.puffT - i * 0.1; o.visible = this.puffT > 0 && u > 0; o.position.set(this.puffAt[0], Y1 + u * 2.6, this.puffAt[1]); o.scale.setScalar(0.6 + u * 0.7); (o.material as THREE.MeshBasicMaterial).opacity = this.puffT * 0.7; });
    this.pull = this.done ? 1 : this.pull; this.lever.rotation.x += ((this.pull ? 0.9 : -0.5) - this.lever.rotation.x) * Math.min(1, dt * 5);
  }
  step(): Step { return this.P.s.known.includes(COURT.goal) ? 'handle' : this.demoed ? 'court' : 'enter'; }
  target(st: Step): XZ | null { return st === 'enter' ? [0, 12.4] : st === 'handle' ? HANDLE : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'enter') return { title: '栅门升起来了', tip: '往坡上走' }; if (st === 'handle') return { title: '关掉风口', tip: P.next('tangtuan', P.dist(HANDLE) < 1.7 ? '按 [E] 扳下把手' : '走到红色把手旁边') };
    const n = s.known.includes(s.at) ? COURT.num(s.at) : 0; return { title: '走过风口广场', tip: P.next('tangtuan', this.inside() ? '看小风车，想好再走下一格' : '走上冰砖'), ...(this.inside() ? { n: [n, 3, '个风口在旁边'] as [number, number, string] } : {}) };
  }
  keys(k: [string, string][]) { const P = this.P; if (this.inside()) k.push(['Q', '插小旗']); if (P.s.known.includes(COURT.goal) && P.dist(HANDLE) < 1.7 && P.g.active === 'tangtuan') k.push(['E', '扳把手']); }
  dispose() { for (const o of [this.tiles, this.blades, this.poles, this.flags, ...this.nums]) o.dispose(); }
}
