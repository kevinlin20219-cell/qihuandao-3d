// L6：雪地水车（汤团、甲寻）。前一半：甲寻站高处看水路，汤团推石水槽（推一下转 90 度）→ 水流向小温室。后一半：长藤来了 → 实验二 → 拉紧三根松的 → 汤团拉水车。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { BRIDGE, ROPE, slab, SLAB_S, STAKE, STRAND, STRAND_Z, TEST2, TOWER, TOWER_H, WHEEL, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { strandTest } from './ch7_tests';

type D = 'U' | 'D' | 'L' | 'R'; const DIR: Record<D, [number, number]> = { U: [-1, 0], D: [1, 0], L: [0, -1], R: [0, 1] }, OPP: Record<D, D> = { U: 'D', D: 'U', L: 'R', R: 'L' };
export const GRID = 'LILLLIILL', SH: Record<string, string[]> = { I: ['LR', 'UD'], L: ['UR', 'RD', 'DL', 'LU'] }, SOLVED: Record<number, number> = { 0: 2, 3: 0, 4: 2, 7: 0, 8: 2 };
/** 水从左上角的左边进来，能流到哪几块；ok = 从右下角下边流出去了 */
export function flow(rot: number[]) { let r = 0, c = 0, f: D = 'L'; const path: number[] = []; for (;;) { const i = r * 3 + c; if (r < 0 || r > 2 || c < 0 || c > 2 || path.includes(i)) return { path, ok: false }; const s = SH[GRID[i]], o = s[rot[i] % s.length]; if (!o.includes(f)) return { path, ok: false }; path.push(i); const to = o.replace(f, '') as D; if (i === 8 && to === 'D') return { path, ok: true }; r += DIR[to][0]; c += DIR[to][1]; f = OPP[to]; } }
const LOOSE = [1, 4, 6], HGT = 1.15, ANG = Math.PI / 2;
export class Wheel implements Part {
  stages: Part['stages'] = ['isles']; private blocks: THREE.Group[] = []; private lit: THREE.Mesh[][] = []; private turn: number[]; private ringM: THREE.Mesh; private rim = new THREE.Group(); private spin = 0; private strands: THREE.Mesh[] = []; private bundle: THREE.Mesh; haul = 0; /** 支线：水车停在这个角度；null = 照常转 */ stop: number | null = null; private out: THREE.Mesh[] = []; private up: THREE.Mesh; private rise = 0; private hintI = -1; private hintT = 0; private pushT = 0; private camT = 0; private easeT = 0; done1 = 0;
  constructor(private P: Ch7Play) {
    // 九块石水槽：直的画一条，弯的画一个角；水流到的那块变蓝
    this.turn = P.s.rot.slice(); const st = P.std(0xaab6c0), dry = P.std(0x333d47), wet = P.std(0x4fb0e4, 0x2a86c0, 1);
    for (let i = 0; i < 9; i++) { const [x, z] = slab(Math.floor(i / 3), i % 3), g = new THREE.Group(); g.position.set(x, 0, z); P.group('sky').add(g); this.blocks.push(g); P.mesh(new THREE.BoxGeometry(SLAB_S, HGT, SLAB_S), st, 0, HGT / 2, 0, g); const arms = GRID[i] === 'I' ? 'LR' : 'UR', L: THREE.Mesh[] = [];
      for (const d of arms) { const [dz, dx] = DIR[d as D]; const geo = new THREE.BoxGeometry(dx ? SLAB_S / 2 + 0.1 : 0.22, 0.05, dz ? SLAB_S / 2 + 0.1 : 0.22); P.mesh(geo, dry, dx * (SLAB_S / 4), HGT + 0.02, dz * (SLAB_S / 4), g); const w = P.mesh(new THREE.BoxGeometry(dx ? SLAB_S / 2 + 0.5 : 0.17, 0.05, dz ? SLAB_S / 2 + 0.5 : 0.17), wet, dx * (SLAB_S / 4 + 0.16), HGT + 0.05, dz * (SLAB_S / 4 + 0.16), g); L.push(w); } this.lit.push(L); P.merge(g, ...L); P.col(x, 0.7, z, SLAB_S, 1.4, SLAB_S); }
    // 进水口、出水槽
    const [ax, az] = slab(0, 0), [bx, bz] = slab(2, 2); P.still(P.box(ax - 1.25, 0.55, az, 1.3, 1.1, 0.5, 0x7f8a93)); P.mesh(new THREE.BoxGeometry(1.5, 0.06, 0.2), wet, ax - 1.15, 1.18, az); P.col(ax - 1.25, 0.6, az, 1.3, 1.2, 0.5); P.sign((c) => { c.fillStyle = '#3f9ad4'; c.beginPath(); c.moveTo(20, 44); c.lineTo(76, 44); c.lineTo(76, 20); c.lineTo(120, 64); c.lineTo(76, 108); c.lineTo(76, 84); c.lineTo(20, 84); c.closePath(); c.fill(); c.lineWidth = 7; c.strokeStyle = '#fdf6e4'; c.stroke(); }, 140, 128, 0.55, ax - 1.2, 1.75, az);
    P.still(P.box(bx, 0.2, bz + 1.3, 0.5, 0.4, 1.7, 0x7f8a93)); for (const q of [[bx, bz + 1.3, 0.24, 1.7], [bx - 1.7, bz + 2.05, 3.4, 0.24]]) { const o = P.mesh(new THREE.BoxGeometry(q[2], 0.06, q[3]), wet, q[0], 0.44, q[1]); o.visible = false; this.out.push(o); } P.still(P.box(bx - 1.7, 0.2, bz + 2.05, 3.4, 0.4, 0.5, 0x7f8a93));
    { const g = new THREE.TorusGeometry(SLAB_S * 0.72, 0.05, 6, 4); g.rotateX(Math.PI / 2); g.rotateY(Math.PI / 4); this.ringM = P.mesh(g, P.glow(0xff9020, 0.9), 0, HGT + 0.12, 0); this.ringM.visible = false; }
    // 木水车
    const [x, z] = WHEEL, wood = 0x7a5a40; P.group('sky').add(this.rim); this.rim.position.set(x, 1.75, z); for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2, o = P.box(Math.cos(a) * 1.4, Math.sin(a) * 1.4, 0, 0.12, 0.5, 0.8, wood, 0, this.rim); o.rotation.z = a; const s = P.box(Math.cos(a) * 0.7, Math.sin(a) * 0.7, 0, 1.4, 0.09, 0.09, wood, 0, this.rim); s.rotation.z = a; } P.merge(this.rim); for (const s of [-1, 1]) P.still(P.box(x, 0.9, z + s * 0.62, 0.3, 1.8, 0.16, 0x5a4334)); P.col(x, 1.3, z, 2.9, 2.6, 1.4);
    // 八根细藤：从水车拉到前面的横木
    P.still(P.box(-24.6, 0.55, STRAND_Z, 3.5, 0.14, 0.14, 0x5a4334)); for (const s of [-26.3, -22.9]) P.still(P.box(s, 0.3, STRAND_Z, 0.14, 0.6, 0.14, 0x5a4334)); P.col(-24.6, 0.5, STRAND_Z, 3.6, 1, 0.24); const m = P.std(0x9a7a3c, 0x5a4010, 0.25); for (let i = 0; i < 8; i++) { const o = new THREE.Mesh(this.curve(i, 1), m); o.castShadow = true; P.group('sky').add(o); this.strands.push(o); }
    // 接藤的木桩、藤捆、实验二的架子
    P.still(P.box(STAKE[0], 0.7, STAKE[1], 0.3, 1.4, 0.3, 0x6b4c3a)); P.col(STAKE[0], 0.8, STAKE[1], 0.4, 1.6, 0.4); this.bundle = P.mesh(new THREE.TorusGeometry(0.3, 0.1, 8, 18), P.std(0x7a5a32), STAKE[0], 1.15, STAKE[1] + 0.05); for (const s of [-1, 1]) P.still(P.box(TEST2[0] + s * 0.8, 0.8, TEST2[1], 0.12, 1.6, 0.12, 0x8a6446)); P.still(P.box(TEST2[0], 1.6, TEST2[1], 1.8, 0.12, 0.14, 0x8a6446)); for (let i = 0; i < 3; i++) { P.still(P.box(TEST2[0] - 0.5 + i * 0.5, 1.2, TEST2[1], 0.05, 0.75, 0.05, 0x9a7a3c)); P.still(P.box(TEST2[0] - 0.5 + i * 0.5, 0.75, TEST2[1], 0.22, 0.2, 0.22, 0x76828c)); } P.col(TEST2[0], 0.8, TEST2[1], 1.8, 1.6, 0.4);
    // 水车转起来以后，往大树上送的水
    const a: XZ = [WHEEL[0] + 1.4, WHEEL[1] + 0.6], b: XZ = [-2.6, -31.4], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz, 5.6); this.up = P.mesh(new THREE.BoxGeometry(0.3, 0.08, L), P.std(0x4fb0e4, 0x2a86c0, 0.9), (a[0] + b[0]) / 2, 5.6, (a[1] + b[1]) / 2); this.up.rotation.order = 'YXZ'; this.up.rotation.y = Math.atan2(dx, dz); this.up.rotation.x = -Math.asin(5.6 / L); this.up.visible = false;
  }
  /** 一根细藤的形状：k = 1 拉紧、0 松松地垂着 */
  private curve(i: number, k: number) { const x = STRAND[i], a = new THREE.Vector3(x, 0.62, STRAND_Z), b = new THREE.Vector3(-24.6 + (i - 3.5) * 0.12, 2.2, WHEEL[1] + 0.85), m = a.clone().lerp(b, 0.5); m.y -= (1 - k) * 1.05; m.z += (1 - k) * 0.35; const c = new THREE.QuadraticBezierCurve3(a, m, b); return this.P.track(new THREE.TubeGeometry(c, 8, 0.03, 5)); }
  private redraw() { const s = this.P.s; this.strands.forEach((o, i) => { const want = LOOSE.includes(i) && !s.tight.includes(i) ? 0 : 1; if (o.userData.k !== want) { o.userData.k = want; o.geometry = this.curve(i, want); } }); }
  restore() { const s = this.P.s; this.turn = s.rot.slice(); this.haul = 0; this.done1 = s.half.wheel >= 1 ? 9 : 0; this.rise = s.half.wheel === 2 ? 1 : 0; this.redraw(); if (s.up && s.stage === 'isles' && s.half.wheel === 0) this.climb(true); }
  gotVine() { this.P.snd.good(); }
  private climb(now = false) { const P = this.P; if (now) { P.place('jiaxun', TOWER, -2.2); P.post('jiaxun', { at: TOWER, pose: 'observe', look: slab(1, 1) }); P.g.actors.jiaxun.holding = true; return; } P.fly('jiaxun', [TOWER[0], TOWER_H + 0.05, TOWER[1]], 0.8, 0.9, () => { P.s.up = true; P.save(); P.progress(); P.post('jiaxun', { at: TOWER, pose: 'observe', look: slab(1, 1) }); P.talk([['jiaxun', '我看见了！水从左上角进来。', 2.4], ['jiaxun', '要让它从右下角流出去。', 2.4], ['jiaxun', '汤团，你推，我来看！', 2]]); }); }
  /** 汤团身边最近的那块石头 */
  private at(): number { const P = this.P, p = P.local(), yaw = P.g.actors.tangtuan.yaw; let b = -1, d = 1.35; for (let i = 0; i < 9; i++) { const q = slab(Math.floor(i / 3), i % 3), dx = q[0] - p.x, dz = q[1] - p.z, L = Math.hypot(dx, dz), f = (dx * Math.sin(yaw) + dz * Math.cos(yaw)) / Math.max(0.1, L), v = L - f * 0.28; if (L < 1.5 && v < d) { d = v; b = i; } } return b; }
  private push(i: number) {
    const P = this.P, s = P.s, was = flow(s.rot).path.length; P.g.actors.tangtuan.faceTo(P.W(...slab(Math.floor(i / 3), i % 3))); this.pushT = 0.45; s.rot[i] = (s.rot[i] + 1) % 4; this.turn[i]++; P.snd.stone({ at: slab(1, 1) }); P.save(); if (this.hintI === i) this.hintT = 0; const f = flow(s.rot);
    if (f.ok) { this.done1 = 0.01; this.camT = 0; P.snd.water({ at: slab(2, 2) }); P.now('jiaxun', '通了！全都通了！', 1.8); P.shot([-13.2, 5.4, -46.4], [-14.5, 4.6, -43.4], [-20.4, 0.4, -48.4], 3.6); P.play([[1.9, () => P.now('tangtuan', '水往小温室那边流过去了！', 2)], [3.7, () => { P.unpost('jiaxun'); P.place('jiaxun', [-15.6, -47.6]); P.resetCam(); P.teams.sent('wheel'); P.then('tangtuan', '先想好往哪边推，再动手。', 2.2); }]]); return; }
    if (f.path.length > was) { P.progress(); P.snd.tick(); P.now('jiaxun', ['好，又通了一块！', '对，就是这样！', '水往前走了！'][f.path.length % 3], 1.5); } else if (f.path.length < was) P.now('jiaxun', '哎，水又断了。', 1.4);
  }
  e() {
    const P = this.P, s = P.s, st = this.step(), w = P.g.active; if (st === 'w_up' || st === 'w_push') {
      if (w === 'jiaxun' && P.dist(TOWER) < 2.3 && !P.manned('jiaxun')) { this.climb(); return true; }
      const i = w === 'tangtuan' ? this.at() : -1; if (i >= 0) { if (!s.up) { P.now(w, '石头比我还高，上面看不见。', 2.2); P.then('jiaxun', '我去高处看！', 1.4); P.err(); return true; } this.push(i); return true; } if (w === 'jiaxun' && P.dist(slab(1, 1)) < 3.2) { P.now(w, '好重！这个得让汤团来推。', 2); P.err(); return true; } if (P.dist(TOWER) < 1.6 && w === 'tangtuan') { P.now(w, '甲寻站上去吧，他会看路。', 2); return true; } return false; }
    if (P.dist(TEST2) < 2.2 && (st === 'w_test' || s.strand.done)) { if (s.strand.done) { P.now(w, '八根一样紧，才最结实。', 1.8); return true; } strandTest(P, () => {}, () => { P.talk([['jiaxun', '八根一起使劲，才最结实。', 2.4], ['tangtuan', '那我去看看，哪几根是松的。', 2.4]]); this.redraw(); }); return true; }
    if (P.dist(TEST2) < 2.2 && st === 'wait') { P.now(w, '绳子断了。要是有长藤就好了。', 2.2); return true; }
    if (st === 'w_tight') { const p = P.local(); if (Math.abs(p.z - STRAND_Z) > 1.5 || p.x < -27.2 || p.x > -22.2) return false; const i = STRAND.reduce((a, x, k) => (Math.abs(x - p.x) < Math.abs(STRAND[a] - p.x) ? k : a), 0), j = LOOSE.filter((k) => !s.tight.includes(k)).find((k) => Math.abs(STRAND[k] - p.x) < 0.42); if (j === undefined) { void i; P.now(w, '这根已经很紧了。', 1.4); P.err(); return true; } s.tight.push(j); this.redraw(); P.snd.creak({ at: ROPE }); P.progress(); P.save(); P.now(w, ['拉紧了一根！', '又紧了一根！', '八根一样紧了！'][s.tight.length - 1], 1.6); return true; }
    if (st === 'w_haul' && P.dist(ROPE) < 2.1) { if (w !== 'tangtuan') { P.now(w, '水车太重，让汤团来拉。', 1.8); P.err(); } return true; } return false;
  }
  /** 汤团按住 E 拉水车；雾吹暗的时候也用它。sec = 要拉几秒 */
  pullUp(dt: number, sec: number): boolean { const P = this.P, on = P.near('tangtuan', ROPE, 2.1) && P.down('KeyE') && !P.panelOpen && !P.busy; if (on) { P.g.actors.tangtuan.pose = 'push'; P.g.actors.tangtuan.faceTo(P.W(WHEEL[0], WHEEL[1])); if (Math.floor(this.haul * 6) !== Math.floor((this.haul + dt / sec) * 6)) P.snd.creak({ at: WHEEL }); this.haul += dt / sec; } else this.haul = Math.max(0, this.haul - dt * 0.35); if (this.haul > 0.01) P.bar('拉——水车', this.haul, 'tangtuan', 'E'); else P.bar(null); if (this.haul >= 1) { this.haul = 0; P.bar(null); this.spinUp(); return true; } return false; }
  spinUp() { this.spin = 2.4; this.P.snd.water({ at: WHEEL }); }
  update(dt: number) {
    const P = this.P, st = this.step(); if (st === 'w_haul' && !P.busy && this.pullUp(dt, 2.8)) P.teams.finish('wheel', [['tangtuan', '一个人拉不动。八根一起，就行。', 2.6]]);
    // 走到石水槽中间：镜头自己抬高一点，看得见上面
    if ((st === 'w_push' || st === 'w_up') && P.cam) { const inIt = P.g.active === 'tangtuan' && P.dist(slab(1, 1)) < 3.6; if (inIt && this.camT === 0) { this.camT = 1; } else if (!inIt) { if (this.camT) { P.cam.dist = 4.4; this.easeT = 1; } this.camT = 0; } if (this.camT === 1) { P.cam.pitch += (0.98 - P.cam.pitch) * Math.min(1, dt * 3); P.cam.dist += (6.4 - P.cam.dist) * Math.min(1, dt * 3); if (Math.abs(P.cam.pitch - 0.98) < 0.03) this.camT = 2; } } if (this.easeT > 0 && P.cam) { this.easeT -= dt; P.cam.pitch += (0.32 - P.cam.pitch) * Math.min(1, dt * 5); }
  }
  late() { if (this.pushT > 0) this.P.g.actors.tangtuan.pose = 'push'; }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, f = flow(s.rot), here = s.stage === 'isles' && s.isle === 'wheel'; this.pushT = Math.max(0, this.pushT - dt); this.hintT = Math.max(0, this.hintT - dt); if (this.done1 > 0) this.done1 += dt * 3;
    this.blocks.forEach((g, i) => { const to = -this.turn[i] * ANG; g.rotation.y += (to - g.rotation.y) * Math.min(1, dt * 9); const on = s.up && f.path.includes(i) && Math.abs(to - g.rotation.y) < 0.25; for (const o of this.lit[i]) o.visible = on; });
    this.out.forEach((o, i) => { o.visible = f.ok && this.done1 > 1 + i; }); this.bundle.visible = s.half.glass >= 1 && s.half.wheel < 2 && !s.strand.done; this.strands.forEach((o) => { o.visible = s.half.wheel === 2 || s.strand.done; });
    const st = here ? this.step() : null, i = st === 'w_push' && P.g.active === 'tangtuan' ? this.at() : -1, show = this.hintT > 0 ? this.hintI : i; this.ringM.visible = show >= 0; if (show >= 0) { const q = slab(Math.floor(show / 3), show % 3); this.ringM.position.set(q[0], HGT + 0.12, q[1]); (this.ringM.material as THREE.MeshBasicMaterial).color.setHex(this.hintT > 0 ? 0xffe04a : 0xff9020); }
    this.spin = Math.max(s.half.wheel === 2 && !(s.stage === 'fog' && P.fogPart.dark === 'wheel') ? 0.7 : 0, this.spin - dt * 0.6); if (this.stop !== null) this.rim.rotation.z = this.stop; else this.rim.rotation.z -= dt * (this.spin + (this.haul > 0 ? this.haul * 0.8 : 0)); this.rise += Math.max(-dt, Math.min(dt * 0.5, (s.half.wheel === 2 ? 1 : 0) - this.rise)); this.up.visible = this.rise > 0.5 && P.sh.place === 'sky'; void t;
  }
  help(st: Step) { const P = this.P; if (st === 'w_push') { const p = flow(P.s.rot).path, i = [0, 3, 4, 7, 8].find((k) => P.s.rot[k] % 4 !== SOLVED[k]) ?? 0; void p; this.hintI = i; this.hintT = 14; } }
  step(): Step { const P = this.P, s = P.s; return P.teams.idle('wheel') ?? (s.half.wheel === 0 ? (s.up ? 'w_push' : 'w_up') : !s.strand.done ? 'w_test' : s.tight.length < 3 ? 'w_tight' : 'w_haul'); }
  target(st: Step): XZ | null { const s = this.P.s; if (st === 'w_up') return [TOWER[0] - 0.9, TOWER[1] + 0.9]; if (st === 'w_push') { const i = [0, 3, 4, 7, 8].find((k) => s.rot[k] % 4 !== SOLVED[k]) ?? 0; return slab(Math.floor(i / 3), i % 3); } if (st === 'w_test') return [TEST2[0], TEST2[1] + 1]; if (st === 'w_tight') return [STRAND[LOOSE.find((k) => !s.tight.includes(k)) ?? 1], ROPE[1]]; return st === 'w_haul' ? ROPE : st === 'fin' ? BRIDGE.wheel.q : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'wait' || st === 'fin') return P.teams.idleTask('wheel', st); if (st === 'w_up') return { title: '把水路接通', tip: P.next('jiaxun', P.dist(TOWER) < 2.3 ? '站到高处看，按 [E]' : '走到木头看台旁') };
    if (st === 'w_push') return { title: '把水路接通', tip: P.next('tangtuan', this.at() >= 0 ? '推石头，让它转，按 [E]' : '走到石头旁边') }; if (st === 'w_test') return { title: '怎样绑才最结实？', tip: P.dist(TEST2) < 2.2 ? '做实验，按 [E]' : '走到挂石头的架子旁' };
    if (st === 'w_tight') return { title: '八根藤要一样紧', tip: '走到弯弯的那根前面按 [E]', n: [s.tight.length, 3, '拉紧'] }; return { title: '让水车转起来', tip: P.next('tangtuan', P.dist(ROPE) < 2.1 ? '用力拉，按住 [E]' : '走到水车前面') };
  }
  keys(k: [string, string][]) { const P = this.P, st = this.step(), w = P.g.active; if ((st === 'w_up' || st === 'w_push') && w === 'jiaxun' && P.dist(TOWER) < 2.3 && !P.manned('jiaxun')) k.push(['E', '站上去']); if (st === 'w_push' && w === 'tangtuan' && this.at() >= 0) k.push(['E', '推一下']); if (st === 'w_test' && P.dist(TEST2) < 2.2) k.push(['E', '做实验']); if (st === 'w_tight') k.push(['E', '拉紧']); if (st === 'w_haul' && w === 'tangtuan' && P.dist(ROPE) < 2.1) k.push(['E', '按住拉']); }
}
