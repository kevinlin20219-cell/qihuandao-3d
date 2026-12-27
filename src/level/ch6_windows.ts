// T6：派派的三扇冰窗。按住 E 哈气擦亮三扇窗 → 正面、侧面、上面各看到一个样子 → 在模子前从进水口一格一格接出立体水管 → 按 F 点灯，影子和画本对得上才算好。
// 两轮：5 格热身，7 格正式。脚本核对过（tests/ch6_puzzles.py）：两轮都只有一种接法，少看任何一扇窗，至少有两种。凡是三个影子都对的接法都算对。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { HOUSE, HOUSE_H, HOUSE_S, MOULD, MOULD_ST, WINS, type XZ } from './ch6_layout';
import type { Cell3, Part, Step } from './ch6_state';

/** [左右, 高低, 前后]，都从 0 数起；第一格是进水口，最后一格是出水口 */
export const PIPES: Cell3[][] = [[[0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 1], [2, 1, 1]], [[0, 0, 0], [1, 0, 0], [1, 1, 0], [2, 1, 0], [2, 1, 1], [2, 1, 2], [2, 0, 2]]];
export const VIEW = ['正面', '侧面', '上面'];
/** 从第 v 扇窗看过去，这一格落在平面的哪里 */
export const flat = (v: number, c: Cell3): [number, number] => (v === 0 ? [c[0], c[1]] : v === 1 ? [c[2], c[1]] : [c[0], c[2]]);
const key = (a: [number, number]) => a[0] + a[1] * 3, same = (a: Cell3, b: Cell3) => a[0] === b[0] && a[1] === b[1] && a[2] === b[2];
export const shade = (v: number, p: Cell3[]) => new Set(p.map((c) => key(flat(v, c))));
const DIRS: Cell3[] = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], S = 0.34, BASE = 0.86, HOLD = 1.4;

/** 画一个 3×3 的样子。mine = 自己接出来的影子：对的蓝色，多出来、缺掉的橙色 */
export function drawView(c: CanvasRenderingContext2D, v: number, want: Set<number>, x: number, y: number, s: number, mine?: Set<number>) {
  void v; for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) { const k = i + j * 3, w = want.has(k), m = mine?.has(k), px = x + i * s, py = y + (2 - j) * s; c.fillStyle = !mine ? (w ? '#2f87c0' : '#eef6fb') : w && m ? '#2f87c0' : w || m ? '#ff9a3c' : '#eef6fb'; c.fillRect(px, py, s, s); if (mine && w && !m) { c.fillStyle = '#ffe3c4'; c.fillRect(px + s * 0.16, py + s * 0.16, s * 0.68, s * 0.68); } c.strokeStyle = '#8fb0c8'; c.lineWidth = 3; c.strokeRect(px, py, s, s); }
}
export class Windows implements Part {
  stages: Part['stages'] = ['windows']; on = false; lit = false; private hold = 0; private holdI = -1; private win: THREE.Mesh[] = []; private frost: THREE.Mesh[] = [];
  private g = new THREE.Group(); private cubes: THREE.InstancedMesh; private out: THREE.Mesh; private ghosts: THREE.Mesh[] = []; private nums: THREE.Sprite[] = []; private inS: THREE.Sprite; private outS: THREE.Sprite; private cards: { o: THREE.Mesh; cv: HTMLCanvasElement; t: THREE.CanvasTexture }[] = []; private helpT = 0; private yaw = 0; private pitch = 0.5; private wins = 0; private M = new THREE.Matrix4(); private tipped = false; private dirty = true;
  constructor(private P: Ch6Play) {
    const [hx, hz] = HOUSE, h = HOUSE_S / 2, ice = (v: number) => P.track(new THREE.MeshBasicMaterial({ map: P.tex((c) => { c.fillStyle = '#22455f'; c.fillRect(0, 0, 256, 256); drawView(c, v, shade(v, PIPES[1]), 32, 32, 64); }, 256, 256) })), fm = P.std(0xf2f8fc, 0x9fb8cc, 0.25), pg = new THREE.PlaneGeometry(0.9, 0.9), fg = new THREE.BoxGeometry(1.08, 1.08, 0.1);
    const put = (o: THREE.Object3D, v: number, k: number) => { if (v === 0) o.position.set(hx, 0.8, hz + h + k); else if (v === 1) { o.position.set(hx + h + k, 0.8, hz); o.rotation.y = Math.PI / 2; } else { o.position.set(hx - 0.85, HOUSE_H + 0.06 + k, hz - 0.1); o.rotation.set(-Math.PI / 2, 0, 0); } };
    for (let v = 0; v < 3; v++) { const f = P.still(P.mesh(fg, P.std(0x59656e), 0, 0, 0)); put(f, v, 0.03); const w = P.mesh(pg, ice(v), 0, 0, 0); put(w, v, 0.09); this.win.push(w); const r = P.mesh(new THREE.PlaneGeometry(0.92, 0.92), fm, 0, 0, 0); put(r, v, 0.1); this.frost.push(r); }
    // 模子台：三面有灯，中间一个 3×3×3 的框
    const [x, z] = MOULD; P.still(P.box(x, BASE / 2 - 0.02, z, 1.5, BASE - 0.04, 1.5, 0x8a6446)); P.col(x, 0.5, z, 1.6, 1.4, 1.6); const g = this.g; P.root.add(g); g.position.set(x, BASE, z);
    { const pts: number[] = [], a = 1.5 * S; for (let i = 0; i <= 3; i++) for (let j = 0; j <= 3; j++) { const u = (i - 1.5) * S, w = j * S; if ((i % 3 === 0 || j % 3 === 0)) { pts.push(u, w, -a, u, w, a); pts.push(-a, w, u, a, w, u); pts.push(u, 0, (j - 1.5) * S, u, 3 * S, (j - 1.5) * S); } } const lg = P.track(new THREE.BufferGeometry()); lg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); const l = new THREE.LineSegments(lg, P.track(new THREE.LineBasicMaterial({ color: 0x5f86a4, transparent: true, opacity: 0.55 }))); g.add(l); }
    const cg = new THREE.BoxGeometry(S * 0.94, S * 0.94, S * 0.94); this.cubes = new THREE.InstancedMesh(P.track(cg), P.track(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 })), 27); this.cubes.count = 0; this.cubes.castShadow = true; this.cubes.frustumCulled = false; g.add(this.cubes);
    this.out = P.mesh(cg, P.track(new THREE.MeshBasicMaterial({ color: 0xe2553a, transparent: true, opacity: 0.3, depthWrite: false })), 0, 0, 0, g);
    const tag = (t: string, bg: string) => P.sign((c) => { c.fillStyle = '#fffef8'; c.beginPath(); c.arc(64, 64, 60, 0, 7); c.fill(); c.fillStyle = bg; c.beginPath(); c.arc(64, 64, 50, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = '700 62px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, 64, 68); }, 128, 128, 0.19, 0, 0, 0, g);
    const gm = P.track(new THREE.MeshBasicMaterial({ color: 0xffc838, transparent: true, opacity: 0.26, depthWrite: false })); for (let i = 0; i < 6; i++) { this.ghosts.push(P.mesh(cg, gm, 0, 0, 0, g)); const n = tag(String(i + 1), '#14342a'); (n.material as THREE.SpriteMaterial).depthTest = false; n.renderOrder = 20; this.nums.push(n); } this.inS = tag('进', '#c0392b'); this.outS = tag('出', '#c0392b');
    for (const s of [this.inS, this.outS]) { (s.material as THREE.SpriteMaterial).depthTest = false; s.renderOrder = 19; }
    for (let v = 0; v < 3; v++) { const cv = document.createElement('canvas'); cv.width = 220; cv.height = 264; const t = P.track(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace; const o = P.mesh(new THREE.PlaneGeometry(220 / 264, 1), P.track(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false })), 0, 0, 0); o.renderOrder = 30; o.visible = false; this.cards.push({ o, cv, t }); }
  }
  /** 现在是第几轮的题目 */
  get goal() { return PIPES[Math.min(1, this.P.s.round)]; }
  private pos(c: Cell3) { return new THREE.Vector3((c[0] - 1) * S, (c[1] + 0.5) * S, -(c[2] - 1) * S); }
  restore() { const s = this.P.s; this.leave(); if (!s.pipe.length || !same(s.pipe[0], this.goal[0])) s.pipe = [this.goal[0]]; if (s.round === 2) s.pipe = PIPES[1].slice(); this.frost.forEach((f, i) => { f.visible = !s.frost.includes(i); }); this.dirty = true; }
  /** 接下来能接的格子 */
  next(): Cell3[] { const p = this.P.s.pipe, e = p[p.length - 1]; if (same(e, this.goal[this.goal.length - 1])) return []; return DIRS.map((d) => [e[0] + d[0], e[1] + d[1], e[2] + d[2]] as Cell3).filter((c) => c.every((n) => n >= 0 && n < 3) && !p.some((q) => same(q, c))); }
  private redraw() {
    const P = this.P, s = P.s, p = s.pipe, G = this.goal, c = new THREE.Color(), show = s.stage === 'windows' && s.frost.length === 3; this.g.visible = true; this.cubes.count = show || P.past('windows') ? (P.past('windows') ? 0 : p.length) : 0;
    const bad = this.lit ? p.map((q) => [0, 1, 2].some((v) => !shade(v, G).has(key(flat(v, q))))) : []; p.forEach((q, i) => { this.M.setPosition(this.pos(q)); this.cubes.setMatrixAt(i, this.M); this.cubes.setColorAt(i, c.setHex(bad[i] ? 0xff9a3c : i === 0 ? 0xe2553a : 0x8fcdea)); }); this.cubes.instanceMatrix.needsUpdate = true; if (this.cubes.instanceColor) this.cubes.instanceColor.needsUpdate = true;
    const o = G[G.length - 1]; this.out.position.copy(this.pos(o)); this.out.visible = show && this.on && !p.some((q) => same(q, o)); this.inS.position.copy(this.pos(G[0])).add(new THREE.Vector3(-S * 0.75, 0, 0)); this.outS.position.copy(this.pos(o)).add(new THREE.Vector3(o[0] === 2 ? S * 0.75 : 0, 0, 0)); this.inS.visible = this.outS.visible = show && this.on;
    const N = this.on && !this.lit ? this.next() : []; this.ghosts.forEach((g, i) => { g.visible = this.nums[i].visible = !!N[i]; if (N[i]) { g.position.copy(this.pos(N[i])); this.nums[i].position.copy(g.position); } });
    this.cards.forEach((k, v) => { const x = k.cv.getContext('2d')!; x.clearRect(0, 0, 220, 264); x.fillStyle = '#b98f58'; x.beginPath(); x.roundRect(4, 8, 212, 254, 20); x.fill(); x.fillStyle = '#fdf6e4'; x.beginPath(); x.roundRect(4, 2, 212, 250, 20); x.fill(); x.fillStyle = '#19334d'; x.font = '700 32px "QHD Round", sans-serif'; x.textAlign = 'center'; x.fillText(VIEW[v] + (this.lit ? '的影子' : ''), 110, 40); drawView(x, v, shade(v, G), 20, 56, 60, this.lit ? shade(v, p) : undefined); k.t.needsUpdate = true; });
  }
  /** 三个影子都对得上、水也通到了出水口 */
  fits() { const p = this.P.s.pipe, G = this.goal; return same(p[p.length - 1], G[G.length - 1]) && [0, 1, 2].every((v) => { const a = shade(v, p), b = shade(v, G); return a.size === b.size && [...a].every((k) => b.has(k)); }); }
  private enter() {
    const P = this.P; this.on = true; this.lit = false; this.dirty = true; this.yaw = 0.5; this.pitch = 0.5; if (P.cam) { P.cam.yaw = 0.5; P.cam.pitch = 0.5; }
    if (!this.tipped) { this.tipped = true; P.now('paipai', P.s.round === 0 ? '先拿一小段练一练。' : '这一段拐了好多弯。', 2); P.talk([['paipai', '三个样子，其实是同一根水管。', 2.4], ['tangtuan', '你慢慢说，我们听。', 1.8]]); }
  }
  private leave() { if (!this.on) return; const P = this.P; this.on = false; this.lit = false; P.view(); if (P.cam) { P.cam.yaw = 0; P.cam.pitch = 0.3; } this.dirty = true; }
  private lamp() {
    const P = this.P, s = P.s; if (this.lit) { this.lit = false; this.dirty = true; return; } this.lit = true; this.dirty = true; P.snd.valve(); P.g.ui.clearLines();
    if (this.fits()) { this.wins = 1.5; P.snd.good(); P.now('paipai', '三个影子，全都对上了！', 2); return; }
    P.err(); P.now('paipai', same(s.pipe[s.pipe.length - 1], this.goal[this.goal.length - 1]) ? '橙色的地方，影子对不上。' : '水还没接到出水口。', 2.4);
  }
  private win_() {
    const P = this.P, s = P.s; if (s.round === 0) { s.round = 1; s.pipe = [PIPES[1][0]]; this.lit = false; this.dirty = true; P.save(); P.progress(); P.now('tangtuan', '派派，你真会想！', 1.8); P.talk([['paipai', '现在，来接石头房子里的那一段。', 2.4]]); return; }
    s.round = 2; this.leave(); P.goto('mend'); P.now('paipai', '接出来了！里面就是这个样子。', 2.4); P.talk([['jiaxun', '可是用什么做呢？这里没有铁管。', 2.6], ['jiashuo', '红棚子里有水，还有一堆木屑。', 2.6], ['tangtuan', '水冻成冰，不就能做水管了？', 2.6], ['jiaxun', '冰一敲就断啊。', 1.6], ['jiashuo', '水里加点木屑再冻，会不会更结实？', 2.6], ['tangtuan', '那就试一试！', 1.6]]);
  }
  key(): boolean {
    const P = this.P, i = P.g.input, s = P.s; if (!this.on) return false; if (this.wins > 0) return true;
    for (let k = 0; k < 6; k++) if (i.pressed('Digit' + (k + 1))) { if (this.lit) { this.lit = false; this.dirty = true; } const c = this.next()[k]; if (c) { s.pipe.push(c); P.snd.ding(s.pipe.length); P.save(); this.dirty = true; } return true; }
    if (i.pressed('Backspace') || i.pressed('KeyZ')) { this.lit = false; if (s.pipe.length > 1) { s.pipe.pop(); P.snd.tick(); P.save(); } this.dirty = true; return true; }
    if (i.pressed('KeyF')) { this.lamp(); return true; } if (i.pressed('KeyE')) { this.leave(); return true; } return i.pressed('KeyQ');
  }
  locked() { return this.on; }
  private at() { return WINS.findIndex((w, i) => this.P.dist(w) < (i === 2 ? 1 : 1.3) && (i !== 2 || this.P.local().y > 0.6)); }
  update(dt: number) {
    const P = this.P, s = P.s, i = this.at(), on = !P.busy && P.g.active === 'paipai' && i >= 0 && !s.frost.includes(i) && P.g.input.down('KeyE'); if (i !== this.holdI) { if (this.hold > 0) P.bar(null); this.hold = 0; this.holdI = i; }
    if (on) { if (this.hold === 0) P.snd.puff(); this.hold += dt; P.bar('哈——气', this.hold / HOLD, 'paipai', 'E'); P.g.leader.faceTo(P.W(HOUSE[0], HOUSE[1])); if (this.hold >= HOLD) { this.hold = 0; P.bar(null); s.frost.push(i); this.frost[i].visible = false; P.snd.good(); P.save(); P.bag(); P.progress(); this.dirty = true; P.now('paipai', ['从正面看，是这个样子。', '从侧面看，又不一样了！', '从上面看，是第三个样子。'][i], 2.2); if (s.frost.length === 3) P.talk([['paipai', '三个样子都画进画本了。', 2.2], ['paipai', '可是只有一根水管……去木台那里想。', 2.8]]); } }
    else if (this.hold > 0) { this.hold = Math.max(0, this.hold - dt * 2); P.bar(this.hold > 0 ? '哈——气' : null, this.hold / HOLD, 'paipai', 'E'); }
    if (this.wins > 0 && (this.wins -= dt) <= 0) this.win_();
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active, i = this.at(); if (i >= 0 && !s.frost.includes(i)) { if (w !== 'paipai') { P.now(w, '窗上全是霜，里面看不清。让派派来！', 2.6); P.err(); } return true; }
    if (P.dist(MOULD_ST) < 1.7 || P.dist(MOULD) < 1.9) { if (s.frost.length < 3) { P.now(w, '三扇小冰窗都要先看一看。', 2); P.err(); } else if (w !== 'paipai') { P.now(w, '派派看过里面，让她来接。', 2); P.err(); } else this.enter(); return true; } return false;
  }
  late() { if (this.on) for (const id of this.P.g.squad) this.P.gone.add(id); }
  help(st: Step) { if (st === 'build') this.helpT = 7; }
  anim(dt: number, t: number) {
    const P = this.P; if (this.on) {
      const c = P.cam, i = P.g.input; if (c) { this.yaw = c.yaw; this.pitch = c.pitch; } if (i.down('KeyA')) this.yaw -= dt * 1.7; if (i.down('KeyD')) this.yaw += dt * 1.7; if (i.down('KeyW')) this.pitch += dt; if (i.down('KeyS')) this.pitch -= dt; this.pitch = Math.max(0.05, Math.min(1.35, this.pitch)); if (c) { c.yaw = this.yaw; c.pitch = Math.min(1.1, this.pitch); }
      const C = new THREE.Vector3(MOULD[0], BASE + 1.32 * S + 0.28 * Math.cos(this.pitch), MOULD[1]), D = new THREE.Vector3(Math.sin(this.yaw) * Math.cos(this.pitch), Math.sin(this.pitch), Math.cos(this.yaw) * Math.cos(this.pitch)), pos = C.clone().addScaledVector(D, 2.95); P.view(pos, C);
      const cam = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined, f = D.clone().negate(), r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), hh = Math.tan(((cam?.fov ?? 50) * Math.PI) / 360), asp = cam?.aspect ?? 1.7, q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(r, u, D)), sz = hh * 0.56, gap = Math.min(0.5, asp * 0.3) * hh;
      this.cards.forEach((k, v) => { k.o.visible = true; k.o.quaternion.copy(q); k.o.scale.setScalar(sz); k.o.position.copy(pos).addScaledVector(f, 1).addScaledVector(r, (v - 1) * gap).addScaledVector(u, hh * 0.66); });
    } else if (this.cards[0].o.visible) for (const k of this.cards) k.o.visible = false;
    if (this.dirty) { this.dirty = false; this.redraw(); }
    // 第三级提示：对的下一格一闪一闪；已经接歪了，就让多出来的那几格闪
    this.helpT = Math.max(0, this.helpT - dt); const p = P.s.pipe, G = this.goal; let k = 0; while (k < p.length && k < G.length && same(p[k], G[k])) k++; const N = this.on && !this.lit ? this.next() : [];
    this.ghosts.forEach((g, i) => { const good = this.helpT > 0 && k === p.length && N[i] && G[k] && same(N[i], G[k]); g.scale.setScalar(good ? 1.02 + Math.sin(t * 9) * 0.1 : 0.96); this.nums[i].scale.setScalar(good ? 0.27 : 0.19); });
    if (this.helpT > 0 && this.on && k < p.length && Math.sin(t * 9) > 0.9 && !P.g.ui.busy()) { P.now('paipai', '后面几格接歪了，按退格键收回来。', 2.6); this.helpT = 0; }
  }
  step(): Step { const s = this.P.s; return s.frost.length < 3 ? 'frost' : this.on ? 'build' : 'mould'; }
  target(st: Step): XZ | null { const s = this.P.s; return st === 'frost' ? WINS[[0, 1, 2].find((i) => !s.frost.includes(i)) ?? 0] : st === 'mould' ? MOULD_ST : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'frost') { const i = this.at(); return { title: '三扇小冰窗', tip: P.next('paipai', i >= 0 && !s.frost.includes(i) ? '按住 [E] 哈一口气' : '走到有霜的小冰窗前'), list: VIEW.map((n, k) => ({ done: s.frost.includes(k), who: 'paipai' as const, text: k === 2 ? '上面窗（走上台阶）' : n + '窗' })) }; }
    if (st === 'mould') return { title: '把水管想出来', tip: P.next('paipai', P.dist(MOULD_ST) < 1.7 || P.dist(MOULD) < 1.9 ? '按 [E] 开始接水管' : '走到有方框的木台前') };
    const end = this.next().length === 0; return { title: s.round === 0 ? '先接一小段' : '接出石头房子里的水管', tip: this.lit ? '橙色的对不上，按 [F] 关灯再改' : end ? '接到头了，按 [F] 点灯看影子' : '按数字，从「进」接到「出」', n: [s.pipe.length, this.goal.length, '水管'] };
  }
  fNow() { return this.on && this.next().length === 0; }
  keys(k: [string, string][]) { const P = this.P, s = P.s, i = this.at(); if (this.on) { k.push(['A D', '转着看'], ['退格', '收回一格'], ['F', this.lit ? '关灯' : '点灯'], ['E', '先离开']); return; } if (i >= 0 && !s.frost.includes(i) && P.g.active === 'paipai') k.push(['E', '哈气']); if (s.frost.length === 3 && P.g.active === 'paipai' && P.dist(MOULD_ST) < 1.7) k.push(['E', '接水管']); }
  dispose() { this.leave(); this.cubes.dispose(); }
}
