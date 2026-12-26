// L8：齿轮小门（甲溯、涵涵）。前一半：涵涵敲三下定鼓点，甲溯跟着鼓声过三个齿轮，点亮大灯 → 灯光照向樱花石琴。后一半：歌声来了，门松了 → 涵涵顶门 12 秒，甲溯进去转两个转盘（答案画在门外面）→ 八块石座升起来。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { BRIDGE, CAVE, CELLS, COGS, DEN, DIALS, DOOR, DRUM, HORN, HUT, LAMP, LEVER, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { shape } from './ch7_cherry';

const BEAT = 0.62, CYC = 3, REST = 1.75, PERIOD = BEAT * CYC + REST, HOLD = 12; // 齿轮：跟着鼓转三下，停一会儿
/** 转盘上的五个图案：0 月亮 1 叶子 2 星星 3 水滴 4 太阳；左边要月亮，右边要叶子 */
export const RIGHT: [number, number] = [0, 1], N = 5; const NAME = ['月亮', '叶子', '星星', '水滴', '太阳'];
const draw5 = (c: CanvasRenderingContext2D, k: number, x: number, y: number, r: number) => { if (k < 3) shape(c, [1, 0, 2][k], x, y, r); else if (k === 3) { c.fillStyle = '#2f9fc0'; c.beginPath(); c.moveTo(x, y - r); c.bezierCurveTo(x + r * 1.1, y + r * 0.2, x + r * 0.7, y + r, x, y + r); c.bezierCurveTo(x - r * 0.7, y + r, x - r * 1.1, y + r * 0.2, x, y - r); c.fill(); } else { c.fillStyle = '#e8512b'; c.beginPath(); c.arc(x, y, r * 0.55, 0, 7); c.fill(); for (let i = 0; i < 8; i++) { const a = (i * Math.PI) / 4; c.save(); c.translate(x, y); c.rotate(a); c.fillRect(-r * 0.09, -r, r * 0.18, r * 0.32); c.restore(); } } };
export class Gear implements Part {
  stages: Part['stages'] = ['isles']; private cogs: THREE.Group[] = []; private leaf: THREE.Group; private open = 0; private skin: THREE.Mesh; private lampM: THREE.MeshBasicMaterial; private lamp = 0; private dials: THREE.Group[] = []; private rot: [number, number]; private drumT: number | null = null; private hits = 0; private skinK = 0; private clock = 0; private lastB = -1; private lever: THREE.Group; private lev = 0; hold = 0; private press = 0; private back = 0; inside: 'cave' | 'den' | null = null; private okM: THREE.MeshBasicMaterial[] = [];
  constructor(private P: Ch7Play) {
    // 石头小屋、小门、铜喇叭
    const [x, z] = HUT, st = P.std(0xa9a08c); P.still(P.mesh(new THREE.CylinderGeometry(2, 2.15, 1.9, 14), st, x, 0.95, z)); P.still(P.mesh(new THREE.SphereGeometry(2.05, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), st, x, 1.85, z)); P.col(x, 1.5, z, 3.4, 3.2, 3.4); P.col(x, 1.5, z, 3.4, 3.2, 3.4, Math.PI / 4);
    const face = Math.atan2(DOOR[0] - x, DOOR[1] - z), fx = x + Math.sin(face) * 2.05, fz = z + Math.cos(face) * 2.05; const fr = new THREE.Group(); fr.position.set(fx, 0, fz); fr.rotation.y = face; P.group('sky').add(fr); P.box(0, 0.62, -0.1, 1.05, 1.24, 0.2, 0x2f2620, 0, fr); for (const s of [-1, 1]) P.box(s * 0.6, 0.65, 0, 0.16, 1.3, 0.4, 0x7d6e58, 0, fr); P.box(0, 1.34, 0, 1.4, 0.2, 0.42, 0x7d6e58, 0, fr); this.leaf = new THREE.Group(); fr.add(this.leaf); P.box(0, 0.62, 0.1, 1.02, 1.22, 0.1, 0x8a6446, 0, this.leaf); P.merge(this.leaf);
    // 门外面画着的答案：左边月亮，右边叶子
    const pic = P.tex((c) => { c.fillStyle = '#b98f58'; c.beginPath(); c.roundRect(2, 6, 316, 152, 22); c.fill(); c.fillStyle = '#fdf6e4'; c.beginPath(); c.roundRect(2, 0, 316, 150, 22); c.fill(); c.fillStyle = '#6b4c3a'; c.font = '700 30px "QHD Round", sans-serif'; c.textAlign = 'center'; c.fillText('左', 82, 38); c.fillText('右', 238, 38); draw5(c, 0, 82, 92, 42); draw5(c, 1, 238, 92, 42); }, 320, 160); P.mesh(new THREE.PlaneGeometry(1.7, 0.85), P.track(new THREE.MeshBasicMaterial({ map: pic, transparent: true })), 0, 1.95, 0.42, fr); P.merge(fr, this.leaf);
    P.still(P.mesh(new THREE.CylinderGeometry(0.06, 0.09, 1.3, 8), P.std(0x8a6446), HORN[0], 0.65, HORN[1])); P.still(P.mesh(new THREE.ConeGeometry(0.36, 0.7, 14, 1, true), P.std(0xc98f3e), HORN[0], 1.45, HORN[1])).rotation.x = -1.9; P.col(HORN[0], 0.7, HORN[1], 0.5, 1.4, 0.5);
    // 大鼓
    P.still(P.mesh(new THREE.CylinderGeometry(0.72, 0.6, 0.72, 18), P.std(0xc8432f), DRUM[0], 0.42, DRUM[1])); this.skin = P.mesh(new THREE.CylinderGeometry(0.68, 0.68, 0.06, 18), P.std(0xfdf1d8), DRUM[0], 0.81, DRUM[1]); P.col(DRUM[0], 0.5, DRUM[1], 1.2, 1, 1.2);
    // 大灯：对着樱花石琴
    P.still(P.box(LAMP[0], 0.7, LAMP[1], 0.5, 1.4, 0.5, 0x59656e)); { const o = P.still(P.mesh(new THREE.CylinderGeometry(0.62, 0.46, 0.8, 16), P.std(0x7c8a8c), LAMP[0], 1.75, LAMP[1])); o.rotation.x = Math.PI / 2; } this.lampM = P.track(new THREE.MeshBasicMaterial({ color: 0x4a545e })); { const o = P.mesh(new THREE.CircleGeometry(0.56, 20), this.lampM, LAMP[0], 1.75, LAMP[1] + 0.42); void o; } P.col(LAMP[0], 0.9, LAMP[1], 0.9, 1.8, 0.9);
    // 齿轮房：三个齿轮、拉杆、停脚的亮格子
    COGS.forEach((cx, i) => { const g = new THREE.Group(); g.position.set(cx, 1.05, CAVE[2] - 0.05); P.sky.add(g); this.cogs.push(g); const m = P.std([0xb98324, 0x8b97a1, 0xa5672b][i]); P.mesh(new THREE.CylinderGeometry(0.78, 0.78, 0.24, 20), m, 0, 0, 0, g).rotation.x = Math.PI / 2; for (let k = 0; k < 10; k++) { const a = (k / 10) * Math.PI * 2, o = P.mesh(new THREE.BoxGeometry(0.26, 0.3, 0.24), m, Math.cos(a) * 0.9, Math.sin(a) * 0.9, 0, g); o.rotation.z = a + Math.PI / 2; } P.merge(g); const c = P.glow(0x53d17a, 0.5), o = P.mesh(new THREE.PlaneGeometry(1.5, 2.1), c, cx, 0.03, 0); o.rotation.x = -Math.PI / 2; this.okM.push(c); });
    CELLS.forEach((cx) => { const o = P.mesh(new THREE.CircleGeometry(0.5, 20), P.glow(0xffe0a0, 0.35), cx, 0.025, 0); o.rotation.x = -Math.PI / 2; }); this.lever = new THREE.Group(); this.lever.position.set(LEVER[0], 0.3, CAVE[2] + 0.2); P.sky.add(this.lever); P.box(0, 0.4, 0, 0.09, 0.8, 0.09, 0x59656e, 0, this.lever); P.mesh(new THREE.SphereGeometry(0.14, 10, 8), P.std(0xe8512b, 0xe8512b, 0.4), 0, 0.85, 0, this.lever);
    // 小间：两个转盘
    this.rot = P.s.dials.slice() as [number, number]; DIALS.forEach(([dx, dz]) => { const g = new THREE.Group(); g.position.set(dx, 1.15, dz - 0.35); P.sky.add(g); const t = P.tex((c) => { c.fillStyle = '#c98f4e'; c.fillRect(0, 0, 512, 512); c.fillStyle = '#fdf6e4'; c.beginPath(); c.arc(256, 256, 236, 0, 7); c.fill(); for (let k = 0; k < N; k++) { const a = (k / N) * Math.PI * 2 - Math.PI / 2; draw5(c, k, 256 + Math.cos(a) * 158, 256 + Math.sin(a) * 158, 58); } c.fillStyle = '#6b4c3a'; c.beginPath(); c.arc(256, 256, 30, 0, 7); c.fill(); }, 512, 512); P.mesh(new THREE.CircleGeometry(0.82, 32), P.track(new THREE.MeshBasicMaterial({ map: t })), 0, 0, 0, g); this.dials.push(g); const tri = new THREE.ConeGeometry(0.12, 0.24, 3); const o = P.mesh(tri, P.glow(0xe8512b), dx, 2.12, dz - 0.3); o.rotation.x = Math.PI; });
  }
  restore() { const P = this.P, s = P.s; this.inside = null; this.hold = 0; this.drumT = null; this.rot = s.dials.slice() as [number, number]; this.lamp = s.half.gear >= 1 ? 1 : 0; this.lev = this.lamp; if (s.stage === 'isles' && s.drum && s.half.gear === 0) this.keepBeat(true); }
  /** 涵涵留在大鼓旁边一直敲 */
  private keepBeat(now = false) { const P = this.P, at: XZ = [DRUM[0] + 0.2, DRUM[1] + 1.15]; P.post('hanhan', { at, pose: 'push', look: DRUM }); if (now) { P.place('hanhan', at, Math.PI); P.g.actors.hanhan.holding = true; } }
  /** 齿轮现在转不转 */
  get turning() { return this.clock % PERIOD < BEAT * CYC; }
  private exit(yaw = 0) { this.inside = null; this.P.place('jiashuo', [DOOR[0] - 0.5, DOOR[1] + 0.9], yaw); if (this.P.g.active === 'jiashuo') this.P.snapCam(); }
  f() {
    const P = this.P, s = P.s; if (this.step() !== 'r_drum') return false; if (P.g.active !== 'hanhan') { P.now('jiashuo', '涵涵姐姐敲鼓，我听着走。', 2); P.err(); return true; } if (P.dist(DRUM) > 2.3) return false;
    if (this.drumT === null) { this.drumT = 0; this.hits = 0; P.now('hanhan', '甲溯，你准备好了吗？', 1.6); P.then('jiashuo', '准备好了！', 1.2); return true; } if (P.g.ui.busy() && this.hits === 0 && this.drumT < 0.05) return true;
    const u = this.drumT % 1; if (u > 0.6) { this.hits++; this.drumT = Math.ceil(this.drumT); P.snd.drum(); this.skinK = 1; P.progress(); if (this.hits >= 3) { P.bar(null); this.drumT = null; s.drum = true; P.save(); this.keepBeat(); P.talk([['hanhan', '好，我就这样一直敲。', 2], ['hanhan', '鼓响三下，停一下。停了你就走。', 2.6]]); } } else { P.snd.soft(); P.err(); P.now('hanhan', '早了一点，等横条变红。', 1.4); } return true;
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active, st = this.step(); if (this.inside === 'cave') { if (P.dist(LEVER) < 1.5) { this.pull(); return true; } return true; }
    if (this.inside === 'den') { const i = P.dist(DIALS[0]) < P.dist(DIALS[1]) ? 0 : 1; if (P.dist(DIALS[i]) > 1.9) { P.now('jiashuo', '走到转盘前面。', 1.2); return true; } s.dials[i] = (s.dials[i] + 1) % N; this.rot[i]++; P.snd.cog(); P.save(); if (s.dials[i] === RIGHT[i]) { P.progress(); P.snd.tick(); } if (s.dials[0] === RIGHT[0] && s.dials[1] === RIGHT[1]) this.solved(); return true; }
    if (P.dist(DRUM) < 2.3 && st === 'r_drum') return this.f(); if (P.dist(DOOR) > 2.4) return false;
    if (s.half.gear === 0) { if (w !== 'jiashuo') { P.now(w, '洞太矮了，我进不去。', 1.8); return true; } if (!s.drum) { P.now(w, '齿轮乱转，要先有鼓声。', 2); P.err(); return true; } this.inside = 'cave'; P.place('jiashuo', [CELLS[Math.min(3, s.gate)], 0], Math.PI / 2); P.snd.tick(); P.progress(); P.now('jiashuo', '鼓停的时候，齿轮也停！', 2.2); return true; }
    if (st === 'wait') { P.now(w, '里面还有一扇门，写着字。', 1.8); P.then('jiashuo', '「它只听大家一起唱的歌。」', 2.4); return true; }
    if (st === 'r_hold' || st === 'r_in') { if (w === 'jiashuo') { if (this.hold > 0) { this.inside = 'den'; P.place('jiashuo', [(DEN[0] + DEN[1]) / 2, 0.7], Math.PI); P.snd.tick(); return true; } P.now(w, '门好重，我推不动。', 1.6); P.then('hanhan', '洞我钻不进，门我来顶！', 1.2); P.err(); } return true; } return false;
  }
  private pull() { const P = this.P; P.s.gate = 3; P.snd.cog(); P.play([[0.1, () => { this.lev = 0.01; P.now('jiashuo', '转好了！涵涵姐姐，成啦！', 1.6); }], [1.5, () => { this.exit(Math.PI); P.s.half.gear = 1; this.lamp = 0.01; P.shot([15.6, 3.6, -38.4], [15, 3.4, -36.4], [20.4, 2.2, -30], 3.6); P.snd.glow(); P.now('hanhan', '大灯亮了！照到樱花那边了！', 2.2); }], [5, () => { P.unpost('hanhan'); P.teams.sent('gear'); P.then('jiashuo', '哥哥，不用你指路，我也行！', 2.4); }]]); }
  private solved() { const P = this.P; this.hold = 99; P.g.ui.timed(null, null, 0, 0); P.snd.good(); P.play([[0.7, () => { P.now('jiashuo', '转好了！下面亮了！', 1.6); P.snd.stone(); P.snd.creak(); }], [2.4, () => { this.exit(0); this.hold = 0; P.unpost('hanhan'); P.teams.finish('gear', [['jiashuo', '我看见地面上有八个石座！', 2.4], ['hanhan', '八个……正好是我们。', 2]]); }]]); }
  update(dt: number) {
    const P = this.P, s = P.s, st = this.step(), w = P.g.active; if (st === 'r_drum' && this.drumT !== null) { if (P.near('hanhan', DRUM, 2.6)) { if (!P.g.ui.busy() || this.drumT > 0.01) this.drumT += dt / 0.95; const u = this.drumT % 1; P.bar(u > 0.6 ? '敲！' : '等它变红', u, 'hanhan', 'F', u > 0.6); } else { this.drumT = null; P.bar(null); } }
    // 过齿轮：转的时候碰到就被推回上一格
    if (this.inside === 'cave' && w === 'jiashuo' && !P.busy) { const p = P.local(), i = COGS.findIndex((c) => Math.abs(p.x - c) < 0.62); if (i >= 0 && this.turning && this.back <= 0) { this.back = 0.6; P.snd.cog(); P.err(); P.fly('jiashuo', [CELLS[i], 0.06, 0], 0.55, 0.35); P.now('jiashuo', '哎呀，被推回来了。', 1.4); } const g = COGS.filter((c) => p.x > c + 0.7).length; if (g > s.gate) { s.gate = g; P.save(); P.progress(); P.snd.tick(); P.now('jiashuo', ['过了一个！', '过了两个！', '都过来啦！'][g - 1], 1.2); } } this.back = Math.max(0, this.back - dt);
    if (this.inside && w === 'jiashuo') { if (this.inside === 'cave') { const x = Math.max(CAVE[0] + 3.1, Math.min(CAVE[1] - 3.1, P.local().x + 0.9)); P.view(new THREE.Vector3(x, 1.6, 4.5), new THREE.Vector3(x, 1.28, -0.4)); } else P.view(new THREE.Vector3((DEN[0] + DEN[1]) / 2, 1.8, 5.2), new THREE.Vector3((DEN[0] + DEN[1]) / 2, 1.15, -1)); }
    // 涵涵顶门：按住 E 一秒就顶住了，之后能换人；最多 12 秒
    if (st === 'r_hold' && !P.busy && !P.panelOpen) { const on = P.near('hanhan', DOOR, 2.4) && P.down('KeyE'); this.press = on ? this.press + dt : Math.max(0, this.press - dt * 2); if (this.press > 0.02) { P.g.actors.hanhan.pose = 'push'; P.bar('把门顶开', this.press / 0.9, 'hanhan', 'E'); this.shown = true; } else if (this.shown) { P.bar(null); this.shown = false; } if (this.press >= 0.9) { this.press = 0; this.shown = false; P.bar(null); this.hold = HOLD; const at: XZ = [DOOR[0] - 0.75, DOOR[1] + 0.35]; P.post('hanhan', { at, pose: 'push', look: HUT }); P.pins.set('hanhan', '我顶着门呢，走不开！'); P.place('hanhan', at, Math.PI * 0.8); P.g.actors.hanhan.holding = true; P.snd.creak({ at: DOOR }); P.now('hanhan', '顶住了！甲溯，快进去！', 1.8); P.progress(); } }
    if (this.hold > 0 && this.hold < 90 && !P.busy) { if (!P.panelOpen) this.hold -= dt; P.g.ui.timed('hanhan', '我顶着门呢', this.hold / HOLD, Math.ceil(this.hold)); if (this.hold <= 0) { this.hold = 0; P.g.ui.timed(null, null, 0, 0); P.unpost('hanhan'); P.snd.creak({ at: DOOR }); if (this.inside === 'den') this.exit(0); P.now('hanhan', '呼……歇一下，再来一次。', 1.8); P.then('jiashuo', '刚才转好的，还在呢！', 1.8); } }
  }
  private shown = false;
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, on = s.drum && s.stage === 'isles' && s.half.gear === 0; if (on) { this.clock += dt; const c = this.clock % PERIOD, b = c < BEAT * CYC ? Math.floor(c / BEAT) : -1; if (b !== this.lastB) { this.lastB = b; if (b >= 0 && P.s.isle === 'gear') { P.snd.drum(this.inside ? { vol: 0.6 } : { at: DRUM }); this.skinK = 1; } } }
    const turn = on && this.turning; this.cogs.forEach((g, i) => { if (turn) g.rotation.z += dt * (i % 2 ? -2.6 : 2.6); }); this.okM.forEach((m) => { m.color.setHex(!on || turn ? 0xe8512b : 0x53d17a); m.opacity = turn ? 0.4 : 0.6; }); this.skinK = Math.max(0, this.skinK - dt * 4); this.skin.position.y = 0.81 - this.skinK * 0.05;
    const od = this.hold > 0 || (this.inside === 'cave') ? 1 : 0; this.open += Math.max(-dt * 2, Math.min(dt * 2, od - this.open)); this.leaf.position.y = this.open * 1.05; if (this.lamp > 0) this.lamp = Math.min(1, this.lamp + dt); this.lampM.color.setHex(0x4a545e).lerp(this.c.setHex(0xffe9a8), this.lamp); if (this.lev > 0) this.lev = Math.min(1, this.lev + dt * 2); this.lever.rotation.z = -0.5 + this.lev;
    this.dials.forEach((g, i) => { const to = (this.rot[i] / N) * Math.PI * 2; g.rotation.z += (to - g.rotation.z) * Math.min(1, dt * 9); }); void t;
  }
  private c = new THREE.Color();
  help(st: Step) { const P = this.P; if (st === 'r_dial' || st === 'r_in' || st === 'r_hold') P.then('hanhan', '左边是月亮，右边是叶子！', 2.6); }
  step(): Step { const P = this.P, s = P.s; return this.hold > 90 ? 'watch' : P.teams.idle('gear') ?? (s.half.gear === 0 ? (!s.drum ? 'r_drum' : this.inside === 'cave' ? (s.gate >= 3 ? 'r_lever' : 'r_run') : 'r_go') : this.inside === 'den' ? 'r_dial' : this.hold > 0 ? 'r_in' : 'r_hold'); }
  target(st: Step): XZ | null { return st === 'r_drum' ? [DRUM[0], DRUM[1] + 1.2] : st === 'r_go' || st === 'r_hold' || st === 'r_in' ? [DOOR[0] - 0.4, DOOR[1] + 0.7] : st === 'r_lever' ? LEVER : st === 'fin' ? BRIDGE.gear.q : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'wait' || st === 'fin') return P.teams.idleTask('gear', st); if (st === 'watch') return { title: '石座升起来了', tip: '看看发生了什么' }; const at = P.dist(DOOR) < 2.4;
    if (st === 'r_drum') return { title: '给齿轮定一个鼓点', tip: P.next('hanhan', P.dist(DRUM) > 2.3 ? '走到大鼓旁边' : this.drumT === null ? '开始敲鼓，按 [F]' : '横条变红就按 [F]'), n: [this.hits, 3, '鼓点'] }; if (st === 'r_go') return { title: '点亮大灯', tip: P.next('jiashuo', at ? '钻进小门，按 [E]' : '走到小门前') };
    if (st === 'r_run') return { title: '听着鼓声往前走', tip: P.next('jiashuo', '齿轮停了，就往前走，按住 [D]'), n: [s.gate, 3, '齿轮'] }; if (st === 'r_lever') return { title: '点亮大灯', tip: P.next('jiashuo', P.dist(LEVER) < 1.5 ? '拉下拉杆，按 [E]' : '走到红色拉杆旁') };
    if (st === 'r_hold') return { title: '打开里面的门', tip: P.next('hanhan', at ? '把门顶开，按住 [E]' : '走到小门前'), list: this.dialList() }; if (st === 'r_in') return { title: '快进去转转盘', tip: P.next('jiashuo', at ? '钻进去，按 [E]' : '走到小门前'), list: this.dialList() };
    return { title: '照着门外的画转', tip: P.next('jiashuo', '走到转盘前，按 [E] 转'), list: this.dialList() };
  }
  private dialList() { const s = this.P.s; return [0, 1].map((i) => ({ done: s.dials[i] === RIGHT[i], text: `${i ? '右边' : '左边'}：现在是${NAME[s.dials[i]]}` })); }
  fNow() { return this.drumT === null ? this.P.near('hanhan', DRUM, 2.3) : this.drumT % 1 > 0.6; }
  keys(k: [string, string][]) { const P = this.P, st = this.step(), w = P.g.active, at = P.dist(DOOR) < 2.4; if (st === 'r_drum' && w === 'hanhan' && P.dist(DRUM) < 2.3) k.push(['F', '敲鼓']); if (st === 'r_go' && w === 'jiashuo' && at) k.push(['E', '钻进去']); if (st === 'r_lever' && w === 'jiashuo' && P.dist(LEVER) < 1.5) k.push(['E', '拉下来']); if (st === 'r_hold' && w === 'hanhan' && at) k.push(['E', '按住顶门']); if (st === 'r_in' && w === 'jiashuo' && at) k.push(['E', '钻进去']); if (st === 'r_dial' && w === 'jiashuo') k.push(['E', '转一下']); }
}
