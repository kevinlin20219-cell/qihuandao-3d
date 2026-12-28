// 第六章支线·再坐一次雪橇：通关以后，佑佑再驾一次雪橇，从旁边滑过就点亮路灯。没有时间限制，没点到的下次再来。八盏都亮，最后一盏灯下面是第四块碎片。
// 这次甲溯、甲寻也坐上来（主线里没叫上他）。雪橇怎么跑在 ch6_sled.ts 的 tour。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { FOUR, HOME, HOME_G, SLED_STOP, Y2, type XZ } from './ch6_layout';
import type { Bit, Side } from './ch6_side';
import type { Step } from './ch6_state';

/** 八盏灯：占整条路的几分之几、在哪一边（-1 左、1 右）。和雪堆、雪坎错开 */
export const LAMPS: [number, number][] = [[0.085, 1], [0.185, -1], [0.305, -1], [0.41, 1], [0.52, 1], [0.635, -1], [0.775, 1], [0.965, -1]];
export class Lamps implements Bit {
  posts: THREE.InstancedMesh; bulbs: THREE.InstancedMesh; halo: THREE.InstancedMesh; pool: THREE.InstancedMesh; piles: THREE.Mesh[] = []; private at: THREE.Vector3[]; private d: number[]; private k: number[]; private old = 0; private leaving = false; private c = new THREE.Color(); private M = new THREE.Matrix4(); private q = new THREE.Quaternion(); private v = new THREE.Vector3(); private q2 = new THREE.Quaternion();
  private cand: { d: number; p: THREE.Vector3; y: number; tilt: number; s: number }[] = []; private ice: THREE.InstancedMesh; private glow: THREE.InstancedMesh; private eu = new THREE.Euler();
  constructor(private S: Side, private P: Ch6Play) {
    const R = P.sh.roads.main, L = R.getLength(); this.d = LAMPS.map(([f]) => f * L); this.at = LAMPS.map(([, s], i) => P.sled.at(this.d[i], s * 2.0)); this.at[7].set(SLED_STOP[0] + 0.9, Y2, SLED_STOP[1] - 2.1); this.k = LAMPS.map((_, i) => (S.s.lamps.includes(i) ? 1 : 0));
    this.posts = new THREE.InstancedMesh(P.track(new THREE.CylinderGeometry(0.05, 0.06, 1.5, 6).translate(0, 0.75, 0)), P.std(0x5a4334), 8); this.posts.name = 'ch6_lamps'; this.posts.castShadow = true;
    this.bulbs = new THREE.InstancedMesh(P.track(new THREE.LatheGeometry([[0, -0.13], [0.062, -0.125], [0.082, -0.06], [0.078, 0.02], [0.05, 0.10], [0.018, 0.135], [0, 0.14]].map(([a, b]) => new THREE.Vector2(a, b)), 12)), P.track(new THREE.MeshBasicMaterial({ color: 0xffffff })), 8); { const g = P.track(new THREE.PlaneGeometry(1, 1)), m = P.track(new THREE.MeshBasicMaterial({ map: P.tex((c) => { const r = c.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,226,150,.95)'); r.addColorStop(0.12, 'rgba(255,208,124,.52)'); r.addColorStop(0.32, 'rgba(255,200,118,.17)'); r.addColorStop(0.62, 'rgba(255,196,120,.05)'); r.addColorStop(1, 'rgba(255,196,120,0)'); c.fillStyle = r; c.fillRect(0, 0, 128, 128); }, 128, 128), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); this.halo = new THREE.InstancedMesh(g, m, 8); this.halo.renderOrder = 6; const m2 = P.track(m.clone()); m2.polygonOffset = true; m2.polygonOffsetFactor = -1.5; m2.polygonOffsetUnits = -6; /* 雪坡起伏切不出硬边 */ m2.map = P.tex((c) => { const r = c.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,208,130,.40)'); r.addColorStop(0.35, 'rgba(255,200,122,.25)'); r.addColorStop(0.7, 'rgba(255,194,116,.07)'); r.addColorStop(1, 'rgba(255,190,110,0)'); c.fillStyle = r; c.fillRect(0, 0, 128, 128); }, 128, 128); /* 光圈抬高一点：雪坡切不出硬边，人和雪橇也挡得住它 */ this.pool = new THREE.InstancedMesh(g, m2, 9); this.pool.renderOrder = 5; for (let i = 0; i < 9; i++) this.pool.setColorAt(i, new THREE.Color().setScalar(i === 8 ? 0.42 : 1)); /* 雪橇底下的淡一半，免得像着火 */ }
    for (const o of [this.posts, this.bulbs, this.halo, this.pool]) { o.frustumCulled = false; P.root.add(o); } const wh = P.std(0xfafdff);
    { // 沿着雪橇路一串小冰灯：前一盏路灯亮了，后面那一段就跟着亮，八盏全亮就连成一条光
      const n = Math.floor((L - 4) / 2.2); for (let i = 0; i < n; i++) { const d = 2 + i * 2.2; this.cand.push({ d, p: P.sled.at(d, (i % 2 ? 1 : -1) * 1.45), y: Math.atan2(P.sled.dir(d).x, P.sled.dir(d).z), tilt: Math.atan2(P.sled.at(Math.max(0, d - 2), 0).y - P.sled.at(Math.min(L, d + 2), 0).y, 4), s: Math.max(0, this.d.findIndex((q) => q > d)) }); }
      this.ice = new THREE.InstancedMesh(P.track(new THREE.CylinderGeometry(0.10, 0.13, 0.26, 7).translate(0, 0.11, 0)), P.track(new THREE.MeshBasicMaterial({ color: 0xffffff })), n); this.ice.name = 'ch6_icelamps'; this.glow = new THREE.InstancedMesh(this.pool.geometry, this.pool.material, n * 2); this.glow.renderOrder = 5; }
    for (const o of [this.ice, this.glow]) { o.frustumCulled = false; P.root.add(o); }
    // 走错路的两个口子，用雪堆挡住
    for (const [c, a] of [[P.sh.roads.loop, 5.2], [P.sh.roads.dead, 4.6]] as const) { const n = c.getLength(), p = c.getPointAt(a / n); for (const [dx, dz, r] of [[0, 0, 1], [1.1, 0.4, 0.8], [-1.05, -0.3, 0.85]]) { const o = P.mesh(new THREE.SphereGeometry(r, 12, 8), wh, p.x + dx, p.y - 0.05, p.z + dz); o.scale.y = 0.62; o.visible = false; this.piles.push(o); } }
  }
  get tour() { return this.P.sled.tour; }
  private near() { const P = this.P; return P.s.stage === 'done' && !P.sled.riding && P.dist(SLED_STOP) < 3.6; }
  on() { return this.tour || (this.near() && this.S.s.lamps.length < 8); }
  locked() { return this.tour || this.leaving; }
  /** 路灯那里的光：不算灯泡，只是一圈光晕 */
  private start() {
    const P = this.P; P.g.ui.clearLines(); this.old = this.S.s.lamps.length; this.leaving = true; if (this.S.once('tour')) P.now('jiashuo', '这次要叫上我！', 1.6); else P.now('youyou', '好，大家都上来！', 1.4); P.play([[1.5, () => P.g.ui.fade(true)], [2.3, () => { this.leaving = false; P.clearPosts(); P.sled.goTour(); P.setSquad(['youyou'], 'youyou'); P.g.ui.fade(false); P.now('youyou', '你们准备好了吗？', 1.6); P.talk([['jiashuo', '准备好了——！', 1.4], ['hanhan', '路边有灯。靠近一点，灯就亮了。', 2.8]]); }]]);
  }
  /** 滑到底了，或者先不坐了 */
  finish() {
    const P = this.P, n = this.S.s.lamps.length, all = n === 8; P.sled.endTour(); HOME.forEach((id, i) => P.place(id, HOME_G[i], Math.PI)); P.setSquad(FOUR, 'tangtuan'); P.row([-6.2, -61.4], 'tangtuan', -1.7); P.look(1.4); if (P.cam) { P.cam.dist = 4.2; P.cam.pitch = 0.3; } P.snd.good();
    if (all && !this.S.s.shards.includes(3)) { P.shot([-9, 20, -58], [-9, 24, -52], [-29, 2, -6], 5); P.play([[0.3, () => P.now('youyou', '八盏都亮了！整条山路都在发光！', 2.4)], [2.9, () => P.now('hanhan', '回家的路，看得清清楚楚。', 2)], [5.1, () => this.S.got(3, ['jiashuo', '最后一盏灯下面，有东西在闪！'])]]); }
    else P.now('youyou', n > this.old ? `又亮起来了！还差 ${8 - n} 盏。` : all ? '真好玩！想坐随时叫我！' : '灯还没亮。再靠近一点试试！', 2.4);
  }
  e() { if (!this.near()) return false; this.start(); return true; }
  key(): boolean { const P = this.P; if (!this.tour) return false; if (P.g.input.pressed('KeyQ')) { this.leaving = true; P.g.ui.fade(true); P.play([[0.8, () => { this.leaving = false; this.finish(); P.g.ui.fade(false); }]]); } return true; }
  update(dt: number, t: number) {
    const P = this.P, S = P.sled; if (!this.tour) return; if (S.tourTick(dt, t)) { this.finish(); return; }
    this.d.forEach((d, i) => { if (this.S.s.lamps.includes(i) || Math.abs(S.d - d) > 0.9 || S.side * LAMPS[i][1] < 0.28) return; this.S.s.lamps.push(i); this.S.save(); P.snd.ding(this.S.s.lamps.length); P.snd.good(); P.progress(); const n = this.S.s.lamps.length; if (n === 1 || n === 4) P.now(n === 1 ? 'beibei' : 'oudi', n === 1 ? '亮了！小苗也看见了。' : '一半啦！再来再来！', 1.6); });
  }
  anim(dt: number, t: number) {
    const P = this.P, s = this.S.s, show = P.s.stage === 'done'; for (const o of [this.posts, this.bulbs, this.halo, this.pool, this.ice, this.glow]) o.visible = show; for (const o of this.piles) o.visible = this.tour; const sh = this.S.shards[3]; sh.visible = show && s.lamps.length === 8 && !s.shards.includes(3); if (sh.visible) { sh.position.set(this.at[7].x - 0.2, Y2 + 0.6 + Math.sin(t * 1.7) * 0.05, this.at[7].z + 0.55); sh.rotation.y = t * 1.1; } if (!show) return;
    const cam = (window as any).__qhd?.camera as THREE.PerspectiveCamera | undefined; if (cam) this.q.copy(cam.quaternion); const flat = this.flat;
    this.at.forEach((p, i) => { const on = s.lamps.includes(i); this.k[i] += ((on ? 1 : 0) - this.k[i]) * Math.min(1, dt * 3); const k = this.k[i], blink = !on && this.tour ? 0.50 + 0.26 * Math.sin(t * 5 + i) : 0, y = 1.17; this.posts.setMatrixAt(i, this.M.compose(this.v.copy(p), flat.i, flat.one)); this.bulbs.setMatrixAt(i, this.M.compose(this.v.set(p.x, p.y + y, p.z), flat.i, flat.s.set(1, 1.15, 1))); this.c.setRGB(0.10 + 1.35 * k + blink, 0.14 + 0.78 * k + blink * 0.8, 0.22 + 0.08 * k + blink * 0.4); this.bulbs.setColorAt(i, this.c); const f = (k + blink * 0.4) * (0.94 + 0.06 * Math.sin(t * 7 + i)); const far = cam ? Math.min(6, Math.max(0, cam.position.distanceTo(this.v.set(p.x + P.O.x, p.y + y, p.z + P.O.z)) - 14) * 0.08) : 0; /* 远处的灯也看得见一团光 */ this.halo.setMatrixAt(i, this.M.compose(this.v.set(p.x, p.y + y, p.z), this.q, flat.s.setScalar(0.01 + (2.6 + far) * f))); this.pool.setMatrixAt(i, this.M.compose(this.v.set(p.x, p.y + 0.22, p.z), flat.g, flat.s.setScalar(far > 2.4 ? 0.01 : 0.01 + 5.2 * f))); });
    this.cand.forEach((g, i) => { const k = this.k[g.s], f = 0.93 + 0.07 * Math.sin(t * 6 + i * 1.7), far = cam ? Math.min(1, Math.max(0, (cam.position.distanceTo(this.v.set(g.p.x + P.O.x, g.p.y, g.p.z + P.O.z)) - 16) / 40)) : 0; this.ice.setMatrixAt(i, this.M.compose(this.v.set(g.p.x, g.p.y - 0.02, g.p.z), flat.i, flat.s.setScalar(0.001 + (1 + far * 0.9) * Math.min(1, k * 2.5)))) /* 没点亮的先不摆出来，不然像一个个白杯子 */; this.c.setRGB(0.34 + 1.05 * k * f, 0.46 + 0.42 * k * f, 0.62 - 0.22 * k); this.ice.setColorAt(i, this.c);
      this.glow.setMatrixAt(i * 2, this.M.compose(this.v.set(g.p.x, g.p.y + 0.24, g.p.z), this.q2.setFromEuler(this.eu.set(g.tilt, g.y, 0, 'YXZ')).multiply(flat.g), flat.s.set(3.0, 4.8, 1).multiplyScalar(k + 0.001))); this.glow.setMatrixAt(i * 2 + 1, this.M.compose(this.v.set(g.p.x, g.p.y + 0.18, g.p.z), this.q, flat.s.setScalar((0.9 + far * 1.5) * k * f + 0.001))); });
    this.ice.instanceMatrix.needsUpdate = this.glow.instanceMatrix.needsUpdate = true; if (this.ice.instanceColor) this.ice.instanceColor.needsUpdate = true;
    { const b = P.sled as unknown as { body: THREE.Group }, q = b.body.position; const r = b.body.rotation, fx = Math.sin(r.y), fz = Math.cos(r.y); this.pool.setMatrixAt(8, this.M.compose(this.v.set(q.x + fx * 1.0, q.y + 0.17, q.z + fz * 1.0), this.q2.setFromEuler(r).multiply(flat.g), flat.s.setScalar(this.tour ? 7.5 : 0.01))); } /* 雪橇上的灯笼，在雪地上照出一圈暖光 */
    for (const o of [this.posts, this.bulbs, this.halo, this.pool]) o.instanceMatrix.needsUpdate = true; if (this.bulbs.instanceColor) this.bulbs.instanceColor.needsUpdate = true;
  } private flat = { i: new THREE.Quaternion(), one: new THREE.Vector3(1, 1, 1), s: new THREE.Vector3(), g: new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2) };
  restore() { this.leaving = false; if (this.tour) this.P.sled.endTour(); }
  step(): Step { return 'sLamp'; } target(): XZ | null { return null; }
  task(): Task { const n: [number, number, string] = [this.S.s.lamps.length, 8, '灯']; return this.tour ? { title: '点亮山路上的灯', tip: '靠近没亮的灯，按 [A] 或 [D]', n } : { title: '再坐一次雪橇？', tip: '按 [E] 坐上雪橇', n }; }
  keys(k: [string, string][]) { if (this.tour) k.push(['W', '往前'], ['A D', '左右'], ['Q', '先不坐了']); else if (this.near()) k.push(['E', '再坐一次']); }
  dispose() { this.posts.dispose(); this.bulbs.dispose(); this.halo.dispose(); this.pool.dispose(); this.ice.dispose(); this.glow.dispose(); }
}
