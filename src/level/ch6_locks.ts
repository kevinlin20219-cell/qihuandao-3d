// T12 中间：双锁石门。欧弟踢掉冰壳 → 派派哈气擦亮数字 → 甲寻在锁盘上一格一格走（和风口广场同一套规则）；甲溯钻矮洞扫雪、按住下锁 → 甲寻先问大家，再数 3、2、1，两把锁一起开。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { LOCK_D, LOCK_D_ST, LOCK_HOLE, LOCK_U, LOCK_U_ST, LOW_Y, Y2, type XZ } from './ch6_layout';
import { LOCK, N } from './ch6_grid';
import type { Part, Step } from './ch6_state';

const HOLD = 1.5, PY = Y2 + 1.62, SIZE = 1.9, FRONT: XZ = [-7.5, -72.3];
export class Locks implements Part {
  stages: Part['stages'] = ['locks']; on = false; private hold = 0; private shell: THREE.Mesh; private frost: THREE.Mesh; private tex: THREE.CanvasTexture; private cv: HTMLCanvasElement; private bits: THREE.Mesh[] = []; private snow: THREE.Mesh[] = []; private swept = 0; private btn: THREE.Mesh; private lamps: THREE.Mesh[] = []; private dirty = true; private flash = { c: -1, t: 0 }; private helpC: number | null = null; private helpT = 0; private kicking = false; private crash = 0; private plugged: ReturnType<Ch6Play['col']> | null = null; private asked = false; private taught = false;
  constructor(private P: Ch6Play) {
    const [x, z] = LOCK_U; P.still(P.box(x, PY, z - 0.32, SIZE + 0.36, SIZE + 0.36, 0.2, 0x59656e)); this.cv = document.createElement('canvas'); this.cv.width = this.cv.height = 640; this.tex = P.track(new THREE.CanvasTexture(this.cv)); this.tex.colorSpace = THREE.SRGBColorSpace; P.mesh(new THREE.PlaneGeometry(SIZE, SIZE), P.track(new THREE.MeshBasicMaterial({ map: this.tex })), x, PY, z - 0.21);
    this.frost = P.mesh(new THREE.PlaneGeometry(SIZE + 0.04, SIZE + 0.04), P.std(0xf2f8fc, 0x9fb8cc, 0.25), x, PY, z - 0.19); const ice = P.track(new THREE.MeshStandardMaterial({ color: 0xbfe3f4, roughness: 0.2, transparent: true, opacity: 0.92 })); this.shell = P.mesh(new THREE.DodecahedronGeometry(1.35, 1), ice, x, PY, z - 0.15); this.shell.scale.set(1.05, 1.05, 0.34); for (let i = 0; i < 9; i++) { const b = P.mesh(new THREE.TetrahedronGeometry(0.2 + (i % 3) * 0.07), ice, 0, -40, 0); b.visible = false; this.bits.push(b); }
    // 下锁：1.14 米高的矮洞
    const [x0, x1, z0, z1] = LOCK_HOLE, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; P.still(P.box(cx, Y2 + LOW_Y + 0.2, cz, x1 - x0 + 0.5, 0.4, z1 - z0, 0x7f8a93)); P.still(P.box(cx, Y2 + LOW_Y + 0.46, cz, x1 - x0 + 0.56, 0.14, z1 - z0 + 0.1, 0xf4f8fc)); for (const s of [x0, x1]) { P.still(P.box(s, Y2 + LOW_Y / 2, cz, 0.26, LOW_Y, z1 - z0, 0x7f8a93)); P.col(s, Y2 + 0.6, cz, 0.26, 1.4, z1 - z0); } P.col(cx, Y2 + LOW_Y + 0.6, cz, x1 - x0, 1.2, z1 - z0);
    P.still(P.box(LOCK_D[0], Y2 + 0.6, -74.94, 0.9, 0.9, 0.14, 0x59656e)); this.btn = P.mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.14, 18), P.std(0xd9382a, 0x5a1008, 0.4), LOCK_D[0], Y2 + 0.6, -74.8); this.btn.rotation.x = Math.PI / 2; for (const [a, b, r] of [[-0.55, 0, 0.52], [0.1, 0.14, 0.62], [0.62, 0, 0.5]]) { const o = P.mesh(new THREE.SphereGeometry(r, 10, 8), P.std(0xfafdff), cx + a, Y2 + 0.22, z1 - 0.2 + b); o.scale.y = 1.15; this.snow.push(o); }
    for (const [a, b] of [[x, PY + SIZE / 2 + 0.42], [LOCK_D[0], Y2 + LOW_Y + 0.95]]) this.lamps.push(P.mesh(new THREE.SphereGeometry(0.17, 12, 8), P.glow(0x9aa7b2), a, b, a === x ? z - 0.2 : z1 + 0.02));
  }
  restore() {
    const P = this.P, s = P.s; this.leave(); this.kicking = false; this.crash = 0; this.shell.visible = !s.ball; this.frost.visible = !s.wiped; if (!s.line.length) s.line = [LOCK.start]; this.swept = s.dug ? 3 : 0; this.plug(); if (s.stage === 'locks' && s.dug && !s.open) this.press(true); this.dirty = true; this.asked = false; this.taught = s.line.length > 1;
  }
  private plug() { const P = this.P; this.snow.forEach((o, i) => { o.visible = i >= this.swept; }); if (this.swept < 3 && !this.plugged) this.plugged = P.col(LOCK_D[0], Y2 + 0.5, LOCK_HOLE[3] - 0.15, 2, 1, 0.5); if (this.swept >= 3 && this.plugged) { P.uncol(this.plugged); this.plugged = null; } }
  private press(now = false) { const P = this.P; P.post('jiashuo', { at: LOCK_D_ST, pose: 'push', look: LOCK_D }); P.pins.set('jiashuo', '我按着下面的锁，不能松手！'); if (now) { P.place('jiashuo', LOCK_D_ST, Math.PI); P.g.actors.jiashuo.holding = true; } }
  // ---------- 上锁的线路 ----------
  /** 走过的格子；-(c+1) = 试出来冻住的格子 */
  private known() { return this.P.s.line.filter((c) => c >= 0); }
  private at() { const k = this.known(); return this.cur >= 0 && k.includes(this.cur) ? this.cur : k[k.length - 1]; } private cur = -1;
  private draw() {
    const s = this.P.s, c = this.cv.getContext('2d')!, u = 112, o = 40, k = this.known(), at = this.at(); c.fillStyle = '#4b5963'; c.fillRect(0, 0, 640, 640); c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const id = LOCK.id(i, j), x = o + i * u, y = o + (N - 1 - j) * u, on = k.includes(id), bad = s.line.includes(-(id + 1)); c.fillStyle = on ? '#fdf6e4' : bad ? '#7fb6d6' : '#93a9b8'; c.beginPath(); c.roundRect(x + 5, y + 5, u - 10, u - 10, 16); c.fill(); if (bad) { c.strokeStyle = '#ffffff'; c.lineWidth = 7; for (let q = 0; q < 3; q++) { const a = (q * Math.PI) / 3; c.beginPath(); c.moveTo(x + u / 2 - Math.cos(a) * 30, y + u / 2 - Math.sin(a) * 30); c.lineTo(x + u / 2 + Math.cos(a) * 30, y + u / 2 + Math.sin(a) * 30); c.stroke(); } } if (on) { c.fillStyle = '#19334d'; c.font = '700 66px "QHD Round", sans-serif'; c.fillText(String(LOCK.num(id)), x + u / 2, y + u / 2 + 4); }
      if (id === LOCK.goal && !on) { c.fillStyle = '#fff2c4'; c.beginPath(); c.arc(x + u / 2, y + u / 2, 22, 0, 7); c.fill(); } if (id === at && this.on) { c.strokeStyle = '#ff9020'; c.lineWidth = 11; c.beginPath(); c.roundRect(x + 5, y + 5, u - 10, u - 10, 16); c.stroke(); } if (id === this.helpC && this.helpT > 0) { c.strokeStyle = '#2f9a40'; c.lineWidth = 11; c.beginPath(); c.roundRect(x + 5, y + 5, u - 10, u - 10, 16); c.stroke(); } if (id === this.flash.c && this.flash.t > 0) { c.strokeStyle = '#ffffff'; c.lineWidth = 13; c.beginPath(); c.roundRect(x + 5, y + 5, u - 10, u - 10, 16); c.stroke(); } }
    c.fillStyle = '#ffd257'; for (const [x, y] of [[8, 1], [606, 1]]) { const Y = o + 2 * u + u / 2; c.beginPath(); c.moveTo(x, Y - 20 * y); c.lineTo(x + 26, Y); c.lineTo(x, Y + 20 * y); c.fill(); } this.tex.needsUpdate = true;
  }
  private enter() { const P = this.P; this.on = true; this.cur = -1; this.dirty = true; const c = new THREE.Vector3(LOCK_U[0], PY - 0.24, LOCK_U[1]); P.view(new THREE.Vector3(LOCK_U[0], PY - 0.1, LOCK_U[1] + 3.3), c); if (!this.taught) { this.taught = true; P.now('paipai', '有数字！和风口广场一样。', 2.2); P.talk([['tangtuan', '数字是几，旁边就有几格冻住。', 2.6], ['tangtuan', '这里是上下左右，斜着的不算。', 2.4], ['jiaxun', '我从左边，一格一格走到右边。', 2.4]]); } }
  private leave() { if (!this.on) return; const P = this.P; this.on = false; P.view(); this.dirty = true; }
  private go(dx: number, dy: number) {
    const P = this.P, s = P.s, [i, j] = LOCK.ij(this.at()), a = i + dx, b = j + dy; if (a < 0 || a >= N || b < 0 || b >= N) return; const c = LOCK.id(a, b); this.dirty = true;
    if (LOCK.isBad(c)) { if (!s.line.includes(-(c + 1))) { s.line.unshift(-(c + 1)); P.err(); P.now('jiaxun', '这一格冻住了，转不动。记下来！', 2); } this.flash = { c, t: 0.6 }; P.snd.soft(); P.save(); return; }
    this.cur = c; if (!s.line.includes(c)) { s.line.push(c); P.progress(); P.save(); } P.snd.ding(LOCK.num(c)); if (c === this.helpC) { this.helpC = null; this.helpT = 0; }
    if (c === LOCK.goal) { this.done = 0.9; }
  } private done = 0;
  key(): boolean { const P = this.P, i = P.g.input; if (!this.on) return false; if (this.done > 0) return true; if (i.pressed('KeyA') || i.pressed('ArrowLeft')) this.go(-1, 0); else if (i.pressed('KeyD') || i.pressed('ArrowRight')) this.go(1, 0); else if (i.pressed('KeyW') || i.pressed('ArrowUp')) this.go(0, 1); else if (i.pressed('KeyS') || i.pressed('ArrowDown')) this.go(0, -1); else if (i.pressed('KeyE')) this.leave(); return true; }
  locked() { return this.on; }
  late() { if (this.on) for (const id of this.P.g.squad) this.P.gone.add(id); }
  // ---------- 每帧 ----------
  update(dt: number) {
    const P = this.P, s = P.s; if (this.done > 0 && (this.done -= dt) <= 0) { s.upper = true; this.leave(); P.snd.good(); P.save(); P.progress(); P.now('jiaxun', '通了！上面的锁接好了。', 2.2); if (!s.dug) P.then('tangtuan', '下面还有一把锁，在矮洞里。', 2.2); }
    const on = !P.busy && !this.on && P.g.active === 'paipai' && s.ball && !s.wiped && P.dist(LOCK_U_ST) < 1.6 && P.g.input.down('KeyE');
    if (on) { if (this.hold === 0) P.snd.puff(); this.hold += dt; P.bar('哈——气', this.hold / HOLD, 'paipai', 'E'); P.g.leader.faceTo(P.W(...LOCK_U)); if (this.hold >= HOLD) { this.hold = 0; P.bar(null); s.wiped = true; this.frost.visible = false; P.snd.good(); P.save(); P.progress(); P.now('paipai', '擦亮了！里面有一格一格的小路。', 2.4); P.then('jiaxun', '找路，我来！', 1.6); } } else if (this.hold > 0) { this.hold = Math.max(0, this.hold - dt * 2); P.bar(this.hold > 0 ? '哈——气' : null, this.hold / HOLD, 'paipai', 'E'); }
  }
  private kick() {
    const P = this.P, [x, z] = LOCK_U_ST; this.kicking = true; P.g.ui.clearLines(); P.now(P.g.active, '这把锁结着好厚的冰壳！', 1.6); P.shot([3.6, 5.4, -66.4], [4.2, 5.2, -67], [7.6, 4.4, -74], 5); P.send('oudi', [5.6, -68.4]);
    P.play([[1.6, () => { P.place('oudi', [5.6, -68.4], 2.7); P.now('oudi', '看我的！球来啦！', 1.6); }], [2.7, () => { P.snd.kick(); P.ball.kick(new THREE.Vector3(LOCK_U[0], PY, LOCK_U[1] + 0.2), 0.7, 0.9, () => { P.snd.crack(); this.crash = 1.3; this.shell.visible = false; P.ball.kick(new THREE.Vector3(x - 1.6, Y2 + 0.17, z + 3), 0.8, 0.8, () => P.ball.foot()); }); }], [5, () => { P.s.ball = true; this.kicking = false; P.save(); P.progress(); P.send('oudi', [3.8, -65.8]); P.now('jiashuo', '冰壳掉了！里面还有霜。', 2); }]]);
  }
  private sweep() { const P = this.P; this.swept++; this.plug(); P.snd.puff(); if (this.swept < 3) return; P.s.dug = true; P.save(); P.progress(); P.snd.good(); this.press(); P.now('jiashuo', '扫干净了！我的手放在按钮上。', 2.4); if (P.s.upper) P.setSquad(P.g.squad, 'jiaxun'); }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (P.dist(LOCK_U_ST) < 1.7) {
      if (!s.ball) { if (!this.kicking) this.kick(); } else if (!s.wiped) { if (w !== 'paipai') { P.now(w, '这把锁全是霜，让派派来擦。', 2); P.err(); } } else if (!s.upper) { if (w !== 'jiaxun') { P.now(w, '找路，甲寻最会。', 1.8); P.err(); } else this.enter(); } else { if (s.dug && w === 'jiaxun') return this.f(); P.now(w, s.dug ? '两把锁都好了，甲寻来喊！' : '上面的锁好了，还有下面那把。', 2); } return true; }
    if (P.dist(FRONT) < 1.8 || P.dist(LOCK_D_ST) < 1.6) { if (s.dug) return true; if (w !== 'jiashuo') { P.now(w, '洞口好矮，小不点甲溯，看你的！', 2.2); P.g.ui.say('jiashuo', '哼，你们太坏了！', 2, 'c6_bad1'); P.g.ui.say('jiashuo', '不过，这里只有我钻得进去！', 2.2, 'c6_bad2'); P.err(); } else this.sweep(); return true; } return false;
  }
  f() {
    const P = this.P, s = P.s; if (!s.upper || !s.dug) { P.now(P.g.active, '两把锁都弄好，才能喊口令。', 2); return true; } if (P.g.active !== 'jiaxun') { P.now(P.g.active, '大家都看着甲寻。', 1.8); P.err(); return true; } if (P.dist(LOCK_U_ST) > 1.8) { P.now('jiaxun', '我得先扶好上面这把锁。', 1.8); return true; } if (!P.manned('jiashuo') || !P.manned('tangtuan')) { P.now('jiaxun', '等一等，还有人没站好。', 1.8); return true; }
    P.g.ui.clearLines(); const count = () => P.call('jiaxun', ['3', '2', '1'], s.lfails >= 3 ? 1 : 0.6, () => this.open(), (early) => { s.lfails++; P.err(); P.save(); P.snd.soft(); P.now('jiaxun', early ? '早了一点。没关系，再来！' : '慢了一点。没关系，再来！', 1.8); });
    if (this.asked) { count(); return true; } this.asked = true; P.shot([4.4, 5, -69.6], [4.9, 4.9, -70.2], [7.8, 4.1, -73.6], 4.6); P.play([[0.3, () => P.now('jiaxun', '……', 1)], [1.4, () => P.now('jiaxun', '你们准备好了吗？', 1.6)], [3.1, () => { P.now('hanhan', '准备好了——！', 1.4); P.snd.good(); }], [4.7, count]]); return true;
  }
  private open() {
    const P = this.P, s = P.s; s.open = true; P.save(); P.g.ui.clearLines(); P.snd.valve(); P.snd.good(); P.unpost('jiashuo'); P.shot([1.6, 6, -62], [0.6, 5.4, -64.6], [0, 5.2, -75], 8.4);
    P.play([[0.3, () => P.now('jiaxun', '开——！', 1.4)], [1.1, () => { P.giant.aside(); P.now('tangtuan', '慢慢来……一点一点让开。', 2.2); }], [3.2, () => { P.sh.gate('door', true); P.snd.water({ at: [0, -76] }); P.snd.thud({ at: [0, -76] }); }], [5.4, () => { P.snd.water({ at: [0, -70] }); P.now('jiashuo', '水来了！水来了！', 2); }], [8.4, () => { P.place('jiashuo', [-6.6, -71.6]); P.goto('water'); P.setSquad(P.g.squad, 'tangtuan'); P.look(0); P.talk([['jiaxun', '刚才……大家都听我的口令！', 2.4], ['hanhan', '甲寻，你喊得比我还好！', 2.2], ['tangtuan', '案子可以破了。我来讲给大家听。', 2.6]]); }]]);
  }
  help(st: Step) { if (st === 'line') { this.helpC = LOCK.next(this.known()); this.helpT = 9; this.dirty = true; } }
  anim(dt: number) {
    const P = this.P, s = P.s; if (this.flash.t > 0 && (this.flash.t -= dt) <= 0) this.dirty = true; if (this.helpT > 0 && (this.helpT -= dt) <= 0) this.dirty = true; if (this.dirty) { this.dirty = false; this.draw(); }
    this.crash = Math.max(0, this.crash - dt); this.bits.forEach((b, i) => { b.visible = this.crash > 0; if (!b.visible) return; const u = 1.3 - this.crash, a = i * 2.4; b.position.set(LOCK_U[0] + Math.cos(a) * (0.4 + u * 1.5), Math.max(Y2 + 0.08, PY + Math.sin(a) * 0.7 + u * 1.4 - u * u * 4.6), LOCK_U[1] + 0.2 + u * (0.7 + (i % 3) * 0.5)); b.rotation.set(u * 6 + i, u * 4, 0); });
    const pushed = s.open || (s.stage === 'locks' && P.manned('jiashuo')); this.btn.position.z += ((pushed ? -74.87 : -74.8) - this.btn.position.z) * Math.min(1, dt * 6); [s.upper, s.dug].forEach((v, i) => (this.lamps[i].material as THREE.MeshBasicMaterial).color.setHex(s.open ? 0x53d17a : v ? 0xffc838 : 0x9aa7b2));
  }
  step(): Step { const s = this.P.s; return !s.ball ? 'ball' : !s.wiped ? 'wipe' : !s.upper ? 'line' : !s.dug ? 'dig' : 'count'; }
  target(st: Step): XZ | null { return st === 'dig' ? FRONT : LOCK_U_ST; }
  task(st: Step): Task {
    const P = this.P, s = P.s, u = P.dist(LOCK_U_ST) < 1.7, d = P.dist(FRONT) < 1.8 || P.dist(LOCK_D_ST) < 1.6, list = [{ done: s.upper, who: 'jiaxun' as const, text: '打通上面的锁' }, { done: s.dug, who: 'jiashuo' as const, text: '按住下面的锁' }];
    if (d && !s.dug && !this.on) return { title: '下面的锁', tip: P.next('jiashuo', '按 [E] 扫雪'), n: [this.swept, 3, '雪堆'], list }; if (st === 'ball') return { title: '两把锁要一起开', tip: u ? '按 [E] 看看上面的锁' : '走到门右边，看上面的锁', list }; if (st === 'wipe') return { title: '两把锁要一起开', tip: P.next('paipai', u ? '按住 [E] 哈一口气' : '走到上面的锁旁边'), list };
    if (st === 'line') return { title: '上面的锁', tip: this.on ? '[W A S D] 一格一格走到右边' : P.next('jiaxun', u ? '按 [E] 开始找路' : '走到上面的锁旁边'), list }; if (st === 'dig') return { title: '下面的锁', tip: P.next('jiashuo', '走到门左边的矮洞'), list }; return { title: '两把锁一起开', tip: P.next('jiaxun', u ? '按 [F] 喊口令' : '走到上面的锁旁边'), list };
  }
  fNow() { const P = this.P, s = P.s; return s.upper && s.dug && P.g.active === 'jiaxun' && P.dist(LOCK_U_ST) < 1.8; }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s, w = P.g.active, u = P.dist(LOCK_U_ST) < 1.7; if (this.on) { k.push(['W A S D', '走一格'], ['E', '先离开']); return; } if (u && !s.ball) k.push(['E', '看看']); if (u && s.ball && !s.wiped && w === 'paipai') k.push(['E', '哈气']); if (u && s.wiped && !s.upper && w === 'jiaxun') k.push(['E', '找路']); if (!s.dug && w === 'jiashuo' && P.dist(FRONT) < 1.8) k.push(['E', '扫雪']); if (this.fNow()) k.push(['F', '喊口令']);
  }
  dispose() { this.leave(); }
}
