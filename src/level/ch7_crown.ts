// 第七章支线最后一处：树冠观景台。四块碎片齐了，树根下面的树洞亮起来，走进去就到了树顶。
// 六个望远孔，看一路走过的地方 → 再拍一张合影 → 投影灯放进中间的圆孔，八个人坐下来，天黑了，八张图案映在云上 → 海那边很远的地方，也有一盏灯亮了一下。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Art } from './ch7_art';
import { ALL, CROWN, PIT, type XZ } from './ch7_layout';
import type { Side7 } from './ch7_side';
import type { Step } from './ch7_state';
import type { Actor } from '../actor';
import { Ending } from './ch7_end';
import { Far7 } from './ch7_far';

const FOUR: CharId[] = ['tangtuan', 'paipai', 'hanhan', 'jiaxun'], C = CROWN.at, dirOf = (a: number): XZ => [Math.sin(a), Math.cos(a)], ARCH_A = Math.PI * 0.75, ARCH: XZ = [PIT[0] + Math.sin(ARCH_A) * 7.9, PIT[1] + Math.cos(ARCH_A) * 7.9], DOWN: XZ = [C[0] - 1.75, C[1] + 2.3], VIEW: XZ = [C[0] + 1.5, C[1] + 2.3];
/** 六个望远孔朝哪边（和 side7.py 的 EYES 一样），从右往左 */
export const EYE = [-1.35, -0.81, -0.27, 0.27, 0.81, 1.35].map((d) => Math.PI + d);
/** 每个孔看哪里：镜头位置、看着哪里、谁说一句 */
const SEE: { pos: [number, number, number]; look: [number, number, number]; who: CharId; say: string }[] = [
  { pos: [58.6, 16.6, -5.6], look: [68, 12.4, -20], who: 'jiashuo', say: '温室里，机器人还在浇花呢！' },
  { pos: [28.4, 14.9, -27.6], look: [32, 11.1, -36], who: 'youyou', say: '那条河，我们划着木筏过来的。' },
  { pos: [62, 34, -98], look: [118, 44, -246], who: 'jiaxun', say: '弟弟，那次是你修好的。' },
  { pos: [12, 40, -110], look: [40, 92, -560], who: 'oudi', say: '雪山好高，我们真的走过来了！' },
  { pos: [-13.9, 22.5, -16.2], look: [-25, 12.6, -30], who: 'tangtuan', say: '我们是从那座吊桥出发的。' },
  { pos: [-69.3, 23, -20.5], look: [-59, 14, -35], who: 'beibei', say: '大树还在唱歌，我听得见。' },
];
const EYE_NAME = ['温室', '河岸', '灯塔', '雪山', '吊桥', '樱花林'];
/** 坐在地板上：屁股着地，膝盖弯起来 */
const legs = new WeakMap<THREE.Object3D, { u: THREE.Object3D; l: THREE.Object3D; f: THREE.Object3D; s: number; a: number; b: number }[]>();
const A0 = new THREE.Vector3(), B0 = new THREE.Vector3(), V0 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion();
function aim(b: THREE.Object3D, child: THREE.Object3D, d: THREE.Vector3) { b.getWorldPosition(A0); child.getWorldPosition(B0).sub(A0).normalize(); Q1.setFromUnitVectors(B0, V0.copy(d).normalize()); b.getWorldQuaternion(Q2).premultiply(Q1); b.parent!.getWorldQuaternion(Q1).invert(); b.quaternion.copy(Q1.multiply(Q2)); b.updateWorldMatrix(false, true); }
function floorSit(a: Actor, floor: number) {
  const m = a.model; if (!m) return; let L = legs.get(m); if (!L) { const g: Record<string, THREE.Object3D> = {}; m.traverse((o) => { if ((o as THREE.Bone).isBone) g[o.name.replace(/^mixamorig:?/, '')] = o; }); L = (['Left', 'Right'] as const).filter((k) => g[k + 'UpLeg'] && g[k + 'Leg'] && g[k + 'Foot']).map((k) => ({ u: g[k + 'UpLeg'], l: g[k + 'Leg'], f: g[k + 'Foot'], s: k === 'Left' ? 1 : -1, a: 0, b: 0 })); legs.set(m, L); } if (!L.length) return;
  const h = a.def.height, sy = Math.sin(a.yaw), cy = Math.cos(a.yaw), d = new THREE.Vector3(); m.updateWorldMatrix(true, true); L[0].u.getWorldPosition(A0); a.root.position.y -= A0.y - (floor + h * 0.085); m.updateWorldMatrix(true, true);
  for (const q of L) { const e = 0.16 * q.s; d.set(sy * 0.84 + cy * e, 0.46, cy * 0.84 - sy * e); aim(q.u, q.l, d); q.l.getWorldPosition(A0); const len = q.f.getWorldPosition(B0).distanceTo(A0), dy = Math.max(-0.92, (floor + h * 0.045 - A0.y) / len), f = Math.sqrt(1 - dy * dy); aim(q.l, q.f, d.set(sy * f, dy, cy * f)); }
}

/** 还没看完、还没拍照时，按到了后面的东西 */
const MORE: Partial<Record<CharId, string>> = { tangtuan: '还有望远孔没看呢。', paipai: '先去看别的望远孔吧。', hanhan: '六个都看完，再来拍照。', jiaxun: '六个地方，还没看完。' }, HOLE: Partial<Record<CharId, string>> = { tangtuan: '这个圆孔，是放什么的？', paipai: '圆圆的，像灯的底。', hanhan: '先拍照，再来看圆孔。', jiaxun: '先拍照，再放投影灯。' };

export class Crown {
  up = false; lampOn = false; /** 正在演点灯这一段：手里的灯先不管 */ show_ = false; y = CROWN.y; private g = new THREE.Group(); private arch = new THREE.Group(); private cols: { c: ReturnType<Side7['P']['col']> }[] = []; private eye = -1; private eyeT = 0; private sitK = 0; private pics: THREE.Mesh[] = []; private picK: number[] = []; private far: THREE.Sprite; private farT = -1; private halo: THREE.Mesh; private showT = 0; private hatch: THREE.Group; /** 整个旅途的结束动画 */ end: Ending;
  constructor(private S: Side7) {
    const P = S.P, land = P.group('land'); this.g.position.set(C[0], CROWN.y, C[1]); this.g.visible = false; land.add(this.g); P.mesh(new THREE.CylinderGeometry(3.7, 3.7, 0.14, 40), P.std(0xb08a5c), 0, -0.07, 0, this.g); for (const y of [0.5, 0.95]) P.mesh(new THREE.TorusGeometry(3.62, 0.05, 6, 48), P.std(0x7a5a40), 0, y, 0, this.g).rotation.x = Math.PI / 2;
    this.arch.position.set(PIT[0] + Math.sin(ARCH_A) * 6.35, 0, PIT[1] + Math.cos(ARCH_A) * 6.35); this.arch.rotation.y = ARCH_A; land.add(this.arch); P.mesh(new THREE.TorusGeometry(1, 0.2, 8, 20, Math.PI), P.std(0x7a5638), 0, 0.6, 0, this.arch); const gt = P.tex((c) => { const g = c.createRadialGradient(64, 78, 6, 64, 72, 64); g.addColorStop(0, 'rgba(255,250,214,1)'); g.addColorStop(0.5, 'rgba(255,214,120,.92)'); g.addColorStop(0.85, 'rgba(236,150,60,.55)'); g.addColorStop(1, 'rgba(200,110,40,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }, 128, 128);
    this.halo = P.mesh(new THREE.CircleGeometry(0.98, 28), P.track(new THREE.MeshBasicMaterial({ map: gt, transparent: true, depthWrite: false, fog: false })), 0, 0.86, -0.12, this.arch); this.halo.scale.set(0.86, 1.12, 1);
    // 下去的地方：地板上一个亮着的圆洞
    this.hatch = new THREE.Group(); this.hatch.position.set(DOWN[0] - C[0], 0.012, DOWN[1] - C[1]); this.g.add(this.hatch); { const o = P.mesh(new THREE.CircleGeometry(0.42, 28), P.track(new THREE.MeshBasicMaterial({ map: P.tex((c) => { const g = c.createRadialGradient(64, 64, 2, 64, 64, 63); g.addColorStop(0, '#ffd894'); g.addColorStop(0.24, '#cf8c42'); g.addColorStop(0.55, '#6e421f'); g.addColorStop(0.85, '#33200f'); g.addColorStop(1, '#22150b'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }, 128, 128), color: 0xd8c8b0, fog: false })), 0, 0, 0, this.hatch); o.rotation.x = -Math.PI / 2; const r = P.mesh(new THREE.TorusGeometry(0.5, 0.05, 8, 28), P.std(0x7a5638), 0, 0.01, 0, this.hatch); r.rotation.x = Math.PI / 2; }
    // 点灯时映在云上的八张图案，围成一圈
    for (let i = 0; i < 8; i++) { const a = Math.PI + (i - 3.5) * 0.235, R = 92, o = P.mesh(new THREE.PlaneGeometry(1, 1), P.track(new THREE.MeshBasicMaterial({ map: S.slides[i], transparent: true, opacity: 0, depthWrite: false, fog: false, blending: THREE.AdditiveBlending })), C[0] + Math.sin(a) * R, CROWN.y + 36 + (i % 2) * 12, C[1] + Math.cos(a) * R, land); o.rotation.set(0.34, a + Math.PI, 0, 'YXZ'); o.scale.setScalar(21); o.visible = false; o.frustumCulled = false; o.renderOrder = 6; this.pics.push(o); this.picK.push(0); }
    // 海那边很远的地方
    { const m = P.track(new THREE.SpriteMaterial({ map: P.tex((c) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 62); g.addColorStop(0, 'rgba(255,255,240,1)'); g.addColorStop(0.12, 'rgba(255,238,170,.95)'); g.addColorStop(0.4, 'rgba(255,196,90,.30)'); g.addColorStop(1, 'rgba(255,170,60,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }, 128, 128), transparent: true, depthWrite: false, depthTest: false, fog: false, blending: THREE.AdditiveBlending })); this.far = new THREE.Sprite(m); this.far.position.set(-278, 34, -330); this.far.visible = false; this.far.renderOrder = 8; land.add(this.far); }
    this.end = new Ending(this);
  }
  get P() { return this.S.P; }
  get s() { return this.S.s; }
  skin(A: Ch7Art) { A.skin(this.g, [['v_deck', 'solid'], ['v_deck_leaf', 'leaf']], [this.hatch]); A.skin(this.arch, [['v_arch', 'solid']]); A.skin(this.hatch, []); }
  restore() { if (this.end.on) this.end.close(); this.leave(); this.show_ = false; this.lampOn = false; this.farT = -1; this.eye = -1; this.S.round(0); this.pics.forEach((o, i) => { o.visible = false; this.picK[i] = 0; }); }
  /** 站在亮着的树洞前 */
  door() { return this.S.open && !this.up && !this.S.tour && this.s.shards.length === 4 && this.P.dist(ARCH) < 1.6; }
  free() { return this.up && this.eye < 0 && !this.show_ && !this.S.P.dawn.locked(); }
  locked() { return this.eye >= 0 || this.show_; }
  /** 八个人在树顶站成一圈 */
  private stand() { const P = this.P; ALL.forEach((id, i) => { const k = FOUR.indexOf(id), at: XZ = k >= 0 ? [C[0] + [0, 0.9, -0.9, 0.2][k], C[1] + [0.7, 1.4, 1.5, 2][k]] : [C[0] + Math.sin(EYE[[0, 0, 0, 1, 4, 3, 0, 5][i]] + 0.27) * 2.5, C[1] + Math.cos(EYE[[0, 0, 0, 1, 4, 3, 0, 5][i]] + 0.27) * 2.5]; P.unpost(id); P.place(id, at, k >= 0 ? Math.PI : Math.atan2(at[0] - C[0], at[1] - C[1])); }); }
  private far_: Far7 | null = null; private get far7() { return (this.far_ ??= new Far7(this.P)); }
  private floor(on: boolean) { if (on) { this.end.preload(); this.far7.build(); }
    const P = this.P; for (const q of this.cols) P.uncol(q.c); this.cols = []; CROWN.on = on; if (!on) return; const add = (...a: Parameters<typeof P.col>) => this.cols.push({ c: P.col(...a) }); add(C[0], CROWN.y - 0.5, C[1], 8.4, 1, 8.4); for (let i = 0; i < 20; i++) { const a = (i / 20) * Math.PI * 2; add(C[0] + Math.sin(a) * 3.36, CROWN.y + 1.2, C[1] + Math.cos(a) * 3.36, 1.12, 2.6, 0.2, a); }
  }
  go() {
    const P = this.P, s = this.s, first = !s.up; if (this.S.light) this.S.toggle(); P.g.ui.clearLines(); P.snd.glow(); P.play([[0.1, () => { if (first) P.now('jiashuo', '里面有楼梯！一直往上！', 1.8); }], [first ? 1.9 : 0.4, () => P.g.ui.fade(true)], [first ? 2.5 : 1, () => { P.snd.creak(); this.floor(true); this.up = true; this.g.visible = true; s.up = true; P.save(); P.progress(); P.clearPosts(); this.stand(); P.setSquad(FOUR, 'tangtuan'); P.resetCam(0, 5); if (first) P.shot([4.6, 31.4, 73.5], [2.6, 30, 70.4], [0, 26.6, 56], 5.6); }], [first ? 3 : 1.5, () => P.g.ui.fade(false)], ...(first ? [[3.6, () => P.now('oudi', '哇——我们在树顶上！', 2)], [5.8, () => P.now('youyou', '风轻轻的，整座岛都看得见。', 2.4)], [8.3, () => P.then('hanhan', '栏杆上有望远孔，去看看吧。', 2.4)]] as [number, () => void][] : [])]);
  }
  private leave() { if (this.up || this.cols.length) this.floor(false); CROWN.on = false; this.up = false; this.g.visible = false; this.S.markAt = null; }
  private down() { const P = this.P; if (this.S.light) this.S.toggle(); P.g.ui.fade(true); P.g.ui.clearLines(); P.snd.creak(); P.play([[0.7, () => { this.leave(); P.dawn.land(); P.g.ui.fade(false); P.then('jiashuo', '哇——好快！', 2); }]]); }
  private at(): number { const P = this.P; let b = -1, d = 1.05; EYE.forEach((a, i) => { const [x, z] = dirOf(a), k = P.dist([C[0] + x * 3.05, C[1] + z * 3.05]); if (k < d) { d = k; b = i; } }); return b; }
  private get ready() { return this.s.eyes.length === 6; }
  e() {
    const P = this.P, s = this.s; if (this.end.on) { this.end.key(); return true; } if (this.eye >= 0) { if (this.eyeT > 0.8) this.shut(); return true; } if (this.show_) return true; const i = this.at(); if (i >= 0) { this.peep(i); return true; } if (P.dist(DOWN) < 0.95) { this.down(); return true; }
    if (P.dist(VIEW) < 0.95) { if (!this.ready) { P.now(P.g.active, MORE[P.g.active] ?? MORE.hanhan!, 2); return true; } P.dawn.shoot('crown'); return true; } if (P.dist(C) < 1.2) { if (!s.pic) { P.now(P.g.active, HOLE[P.g.active] ?? HOLE.hanhan!, 2); return true; } this.night(); return true; } if (this.S.light) { this.S.next(); return true; } return true;
  }
  /** 凑到望远孔上看 */
  private peep(i: number) { const P = this.P, q = SEE[i]; this.eye = i; this.eyeT = 0; P.g.ui.clearLines(); P.snd.tick(); this.S.round(40); P.now(q.who, q.say, 3); }
  private shut() { const P = this.P, s = this.s, i = this.eye; this.eye = -1; this.S.round(0); if (!s.eyes.includes(i)) { s.eyes.push(i); P.save(); P.progress(); P.snd.leaf(s.eyes.length); if (this.ready) { P.now('jiaxun', '六个地方，都是我们走过的。', 2.4); P.then('hanhan', '在这里，再拍一张吧。', 2); } } }
  /** 投影灯放进圆孔：天黑了，八张图案一起映在云上 */
  private night() {
    const P = this.P, s = this.s; if (this.S.light) this.S.toggle(); this.show_ = true; this.lampOn = true; this.showT = 0; P.g.ui.clearLines(); P.g.ui.fade(true); const sitAt = (i: number): XZ => { const a = Math.PI + (i - 3.5) * 0.52; return [C[0] - Math.sin(a) * 1.75, C[1] - Math.cos(a) * 1.75]; }, R: CharId[] = ['oudi', 'beibei', 'jiaxun', 'jiashuo', 'youyou', 'hanhan', 'tangtuan', 'paipai'];
    const y = CROWN.y; P.play([[0.6, () => { P.clearPosts(); R.forEach((id, i) => { const at = sitAt(i), look: XZ = [C[0], C[1] - 7]; P.post(id, { at, pose: 'idle', look }); P.place(id, at, Math.atan2(look[0] - at[0], look[1] - at[1])); P.g.actors[id].holding = true; }); this.sitK = 1; P.shot([1.2, y + 2.7, C[1] + 6.4], [0.5, y + 2.1, C[1] + 5.4], [0, y + 1.6, C[1] - 3], 9); P.g.ui.fade(false); }], [1.4, () => P.now('jiashuo', '放好了，刚刚好！', 1.8)], [3, () => { P.look7.set('night'); P.snd.glow(); }], [4.6, () => P.now('hanhan', '天黑了，大家坐近一点。', 2)],
      [6.6, () => { this.showT = 0.01; P.snd.leaf(0); }], [7.4, () => P.now('oudi', '看！云上有我的足球！', 2)], [9.5, () => { P.shot([0.5, y + 2.1, C[1] + 5.4], [0, y + 3.1, C[1] + 6.6], [0, y + 9.5, C[1] - 14], 8.6); P.now('paipai', '八个人的图案，都在上面。', 2); }], [12, () => P.now('jiashuo', '点灯人以前，也坐在这里吗？', 2.6)],
      [16.6, () => { P.shot([-1, y + 2.6, C[1] + 3.2], [-2.2, y + 2.5, C[1] + 1], [-112, y + 1, C[1] - 160], 7.4); }], [18.6, () => { this.farT = 0; P.snd.leaf(7); }], [21, () => P.now('oudi', '……你们看见了吗？', 2.2)], [23.4, () => { s.lit = true; P.save(); P.progress(); P.snd.glow(); P.shot([0.5, y + 2.1, C[1] + 5.4], [0.5, y + 2.1, C[1] + 5.4], [0, y + 3.4, C[1] - 6], 4); P.g.ui.toast('树冠观景台：灯点亮了！', 3); }], [26.8, () => this.end.start()]]);
  }
  /** 再看一遍：回到夜里，大家坐着看图案 */
  film() { const P = this.P; this.farT = -1; this.floor(true); this.up = this.g.visible = this.show_ = this.lampOn = true; this.pics.forEach((o, i) => { o.visible = true; this.picK[i] = 1; }); this.showT = 9; this.sitDown(); P.look7.set('night', true); this.end.start(); }
  private sitDown() { const P = this.P, R: CharId[] = ['oudi', 'beibei', 'jiaxun', 'jiashuo', 'youyou', 'hanhan', 'tangtuan', 'paipai']; P.clearPosts(); R.forEach((id, i) => { const a = Math.PI + (i - 3.5) * 0.52, at: XZ = [C[0] - Math.sin(a) * 1.75, C[1] - Math.cos(a) * 1.75], look: XZ = [C[0], C[1] - 7]; P.post(id, { at, pose: 'idle', look }); P.place(id, at, Math.atan2(look[0] - at[0], look[1] - at[1])); P.g.actors[id].holding = true; }); this.sitK = 1; }
  /** 结束动画离开树顶以后：图案和灯收起来 */
  showOff() { this.lampOn = false; this.farT = -1; this.far.visible = false; this.showT = 0; this.pics.forEach((o, i) => { o.visible = false; this.picK[i] = 0; }); }
  /** 八个人回到地面 */
  /** 结束动画换地方：天上的小岛／从树顶往远处看／回到大树前面 */
  scene(w: 'sky' | 'far' | 'land') { const P = this.P; this.showOff(); this.sitK = 0; P.clearPosts(); this.leave(); P.world(w === 'sky' ? 'sky' : 'ground'); if (w === 'far') { this.floor(true); this.up = this.g.visible = true; this.stand(); } else if (w === 'land') P.look7.set('gold', true); }
  toGround() { this.showOff(); this.sitK = 0; this.P.clearPosts(); this.leave(); this.P.world('ground'); this.P.look7.set('gold', true); }
  /** 看完了：在大树前面，接着逛 */
  filmOver() { const P = this.P; this.toGround(); this.show_ = false; P.clearPosts(); for (const id of ALL) P.g.actors[id].holding = false; P.dawn.land(); P.save(); P.progress(); P.g.ui.toast('想再看一遍，就去树顶点灯。', 4); }
  /** 门口在哪里（提示用） */
  get gate() { return ARCH; }
  step(): Step { const s = this.s; return this.show_ ? 'watch' : !this.ready ? 'v_eye' : !s.pic ? 'v_pic' : !s.lit ? 'v_light' : 'v_top'; }
  target(st: Step): XZ | null { if (st === 'v_eye') { const i = [4, 1, 0, 5, 2, 3].find((k) => !this.s.eyes.includes(k)) ?? 0, [x, z] = dirOf(EYE[i]); return [C[0] + x * 2.85, C[1] + z * 2.85]; } return st === 'v_pic' ? VIEW : st === 'v_light' ? C : st === 'v_top' ? DOWN : null; }
  task(st: Step): Task {
    const P = this.P, s = this.s, i = this.at(), n: [number, number, string] = [s.eyes.length, 6, '看过']; if (st === 'watch') return { title: '点灯', tip: '和大家坐一会儿' }; if (this.eye >= 0) return { title: `望远孔：${EYE_NAME[this.eye]}`, tip: '看好了，按 [E]', n };
    if (i >= 0) return { title: '树冠观景台', tip: '往外面看，按 [E]', n }; if (st === 'v_eye') return { title: '看看走过的地方', tip: '走到栏杆的望远孔前面', n }; if (st === 'v_pic') return { title: '再拍一张合影', tip: P.dist(VIEW) < 0.95 ? '拍照，按 [E]' : '走到亮圈里' }; if (st === 'v_light') return { title: '木台中间有个圆孔', tip: P.dist(C) < 1.2 ? '把投影灯放上去，按 [E]' : '走到木台正中间' }; return { title: '树冠观景台', tip: P.dist(DOWN) < 0.95 ? '滑下去，按 [E]' : '想下去，就走到发亮的圆洞' };
  }
  keys(k: [string, string][]) { const P = this.P; if (this.eye >= 0) { k.push(['E', '看好了']); return; } if (this.show_) return; if (this.at() >= 0) k.push(['E', '往外看']); else if (P.dist(DOWN) < 0.95) k.push(['E', '滑下去']); else if (P.dist(VIEW) < 0.95 && this.ready) k.push(['E', '拍照']); else if (P.dist(C) < 1.2 && this.s.pic) k.push(['E', '点灯']); }
  update(dt: number) { if (this.end.on) { this.S.markAt = null; this.end.update(dt); return; } this.S.markAt = this.locked() || this.P.dawn.locked() ? null : this.target(this.step()); if (this.eye >= 0) { const q = SEE[this.eye]; this.eyeT += dt; const k = Math.min(1, this.eyeT / 6) * 0.05; this.P.view(new THREE.Vector3(...q.pos).lerp(new THREE.Vector3(...q.look), k), new THREE.Vector3(...q.look), 0); if (this.eyeT > 14) this.shut(); } }
  late() { this.end.late(); if (this.sitK > 0) for (const id of ALL) { const a = this.P.g.actors[id]; this.P.keepPose(id); floorSit(a, CROWN.y); } }
  anim(dt: number, t: number) {
    const P = this.P, on = this.S.open, four = this.s.shards.length === 4; this.arch.visible = on; this.end.rest(this.up, t); if (this.up) { this.far7.build(); this.far7.update(t); } this.halo.visible = four; this.halo.scale.set(0.86 + Math.sin(t * 2) * 0.03, 1.12 + Math.sin(t * 2) * 0.03, 1);
    if (this.lampOn) { const G = this.S.lampG; G.visible = true; G.position.set(C[0], CROWN.y + 0.06, C[1]); G.rotation.set(0, Math.PI / 2, 0); G.scale.setScalar(0.95); }
    if (this.showT > 0) { this.showT += dt; this.pics.forEach((o, i) => { const k = Math.max(0, Math.min(1, this.showT - 0.3 - i * 0.55)); o.visible = k > 0 && this.show_; (o.material as THREE.MeshBasicMaterial).opacity = k * 0.8 * (0.94 + Math.sin(t * 5 + i) * 0.04); if (k > 0 && !this.picK[i]) { this.picK[i] = 1; P.snd.leaf(i); } }); if (!this.show_) this.showT = 0; }
    if (this.farT >= 0) { this.farT += dt; const u = this.farT, k = Math.max(0, Math.sin(Math.min(1, u / 2.1) * Math.PI)); this.far.visible = k > 0.01; this.far.scale.setScalar(24 + 90 * k); this.far.material.opacity = k; }
  }
  dispose() { this.end.dispose(); this.S.round(0); CROWN.on = false; }
}
