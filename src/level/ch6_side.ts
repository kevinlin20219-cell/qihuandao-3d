// 第六章支线（用户 2026-12-27 13:02「六题都按推荐（全选 A）开工」）：总管、四块碎片、水车里的碎片、小风车和藏起来的风口。
// 倒挂的旧仓库在 ch6_store.ts，夜里点灯在 ch6_lamps.ts。依据：项目文档《第六章支线设计 v0.1》。
// 不挡主线：不做、做一半、以后再来都行；答错不惩罚。进度单独存一份（SIDE_KEY），从头再玩也不丢。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import { addPic, pic, type Task } from '../ui2/ui2';
import { phrases } from '../ui2/chapter_ui';
import { reach } from './ch3_pose';
import type { Ch6Play } from './chapter6_play';
import { FOUR, WHEEL, Y1, type XZ } from './ch6_layout';
import { Lamps } from './ch6_lamps';
import { Store } from './ch6_store';
import type { Step } from './ch6_state';

export const SIDE_KEY = 'qhd3d_ch6_side_v1';
export interface Side6Save { v: 1; shards: number[]; seen: string[]; toy: boolean; dug: number[]; fails: number; pulled: CharId[]; lift: boolean; room: 0 | 1 | 2 | 3; lamps: number[] }
export const FRESH_SIDE6 = (): Side6Save => ({ v: 1, shards: [], seen: [], toy: false, dug: [], fails: 0, pulled: [], lift: false, room: 0, lamps: [] });
export const readSide = (): Side6Save => { try { const r = JSON.parse(localStorage.getItem(SIDE_KEY) ?? 'null'); return Object.assign(FRESH_SIDE6(), r && r.v === 1 ? r : {}); } catch { return FRESH_SIDE6(); } };
export const writeSide = (s: Side6Save) => { try { localStorage.setItem(SIDE_KEY, JSON.stringify(s)); } catch { /* 存储满或被禁用：不保存 */ } };
/** 一处支线。on = 孩子正在做这一处：任务卡、提示换成它的 */
export interface Bit { on(): boolean; step(): Step; task(st: Step): Task; target(st: Step): XZ | null; keys(k: [string, string][]): void; fNow?(): boolean; help?(st: Step): void; locked?(): boolean }

// ---------- 坐标 ----------
/** 五个小雪堆，第 0 个下面是风口 */
export const MOUNDS: XZ[] = [[-10.2, -9.3], [-17.6, -15.2], [11.8, -4.3], [-4.6, -15.6], [17.6, -15.4]], VENT = MOUNDS[0];
export const DECK: XZ = [-7.5, -10.2], DECK_Y = Y1 + 3.02, TOY_AT: XZ = [1.0, -2.5], SLIDE_TO: XZ = [-5.6, -3.9], TOY_HOME: XZ = [-4.05, 43.75];
const ICE = new THREE.Vector3(8.02, 0.98, 43.25), PERIOD = 3.4, PEAK = 2.35, HOLD = 1.5;
const FINDS: [CharId, string][] = [['jiaxun', '呼——风往上吹！找到了！'], ['paipai', '嘘——小雪兔在睡觉。'], ['jiaxun', '好大的旧帽子！是谁的？'], ['jiashuo', '里面……还是雪！'], ['tangtuan', '一颗松果。松鼠藏的吧。']];

class Mill implements Bit {
  private hold = 0; ice: THREE.Mesh; private melt = 0;
  constructor(private S: Side, private P: Ch6Play) { const g = new THREE.IcosahedronGeometry(0.33, 2), p = g.getAttribute('position'); for (let i = 0; i < p.count; i++) { const k = 1 + Math.sin(p.getX(i) * 11 + p.getY(i) * 8) * 0.13 + Math.sin(p.getZ(i) * 15 + p.getY(i) * 6) * 0.10; p.setXYZ(i, p.getX(i) * k * 0.95, p.getY(i) * k * 0.95 - (p.getY(i) < -0.1 ? 0.05 : 0), p.getZ(i) * k * 1.12); } g.computeVertexNormals(); this.ice = P.mesh(g, P.track(new THREE.MeshStandardMaterial({ color: 0xa9d6ee, roughness: 0.62, transparent: true, opacity: 0.66, depthWrite: false })), ICE.x, ICE.y, ICE.z); this.ice.castShadow = false; this.ice.renderOrder = 5; }
  get got() { return this.S.s.shards.includes(0); }
  /** 派派学会哈气了 */
  get learned() { const P = this.P; return P.s.frost.length > 0 || P.past('windows'); }
  near() { return this.P.dist(WHEEL) < 2.7 && this.P.local().y < 3; }
  on() { return !this.got && this.learned && this.near() && !this.P.sled.riding; }
  update(dt: number) {
    const P = this.P; if (this.got) return; const w = this.on() && !P.busy && !P.panelOpen && !P.shout && P.g.active === 'paipai' && P.g.input.down('KeyE');
    if (w) { if (!this.hold) P.snd.puff(); this.hold += dt; P.bar('哈——气', this.hold / HOLD, 'paipai', 'E'); P.g.leader.faceTo(P.W(ICE.x, ICE.z)); if (this.hold >= HOLD) { this.hold = 0; P.bar(null); this.melt = 0.01; P.snd.crack(); P.progress(); } } else if (this.hold > 0) { this.hold = Math.max(0, this.hold - dt * 2); P.bar(this.hold > 0 ? '哈——气' : null, this.hold / HOLD, 'paipai', 'E'); }
    if (this.melt > 0 && (this.melt += dt) > 1.1) { this.melt = 0; this.S.got(0, ['paipai', '化开一个小洞，掉出来了！']); }
  }
  e() { const P = this.P; if (!this.on()) return false; if (P.g.active !== 'paipai') { P.now(P.g.active, '冰里有东西。让派派来哈气！', 2.2); P.err(); } return true; }
  anim(t: number) { const k = this.got ? 0 : 1 - Math.min(1, this.melt / 0.7) * 0.75; this.ice.visible = k > 0.01; this.ice.scale.setScalar(Math.max(0.01, k)); const o = this.S.shards[0]; o.visible = !this.got; if (o.visible) { o.position.set(ICE.x - 0.30 - (this.melt ? 0.20 * Math.min(1, this.melt) : 0) /* 露在冰窝前面，不让木撑挡住 */, ICE.y + 0.05 - (this.melt ? Math.min(0.5, this.melt * this.melt * 1.4) : 0), ICE.z); o.rotation.y = t * (this.melt ? 3 : 0.35); o.scale.setScalar(this.melt ? 1 : 0.82); } }
  step(): Step { return 'sMill'; } target(): XZ { return [WHEEL[0] - 1.6, WHEEL[1]]; }
  task(): Task { return { title: '冻在冰里的东西', tip: this.P.next('paipai', '按住 [E] 哈一口气') }; }
  keys(k: [string, string][]) { if (this.P.g.active === 'paipai') k.push(['E', '哈气']); }
}

/** 小风车 → 找风口 → 甲溯飘上检修台 */
class Wind implements Bit {
  out = false; up = false; t = 0; spin = 0; lv = 0; private bar = false; private lit = 0; private tipT = 0;
  mounds: THREE.Mesh[] = []; finds: THREE.Group[] = []; vent = new THREE.Group(); toy = new THREE.Group(); blades = new THREE.Group(); deck = new THREE.Group(); private puffs = new THREE.Group(); /** 被风吹上去的雪粒 */ private bits!: THREE.Points; private ring: THREE.Mesh; private k: number[] = [];
  constructor(private S: Side, private P: Ch6Play) {
    const wh = P.std(0xfafdff); MOUNDS.forEach(([x, z], i) => { const o = P.mesh(new THREE.SphereGeometry(0.62, 14, 9), wh, x, Y1 + 0.02, z); o.scale.set(1, 0.62, 0.92); o.name = 'ch6_mound'; this.mounds.push(o); this.k.push(1); void i; });
    for (const i of [1, 2, 4]) { const g = new THREE.Group(); g.position.set(MOUNDS[i][0], Y1 + 0.02, MOUNDS[i][1]); P.root.add(g); P.mesh(new THREE.SphereGeometry(0.22, 10, 8), P.std([0, 0xf2f0ec, 0x6b4c3a, 0, 0x8a5a38][i]), 0, 0.18, 0, g); this.finds.push(g); }
    { const g = this.vent; g.position.set(VENT[0], Y1, VENT[1]); P.root.add(g); P.mesh(new THREE.CylinderGeometry(0.62, 0.7, 0.12, 18), P.std(0x7f8a93), 0, 0.03, 0, g); }
    { const g = this.toy; P.root.add(g); g.add(this.blades); P.mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.42, 6), P.std(0x9a7350), 0, -0.2, 0, g); this.blades.position.set(0, 0.02, 0.03); for (let i = 0; i < 4; i++) { const b = P.box(0, 0, 0, 0.16, 0.09, 0.012, [0xd23a2a, 0xf0b52a, 0x3f8f5a, 0x3b7fb8][i], 0, this.blades); const a = (i * Math.PI) / 2; b.position.set(Math.cos(a) * 0.09, Math.sin(a) * 0.09, 0); b.rotation.z = a; } }
    { const g = this.deck; g.position.set(DECK[0], DECK_Y, DECK[1]); P.root.add(g); P.box(0, -0.05, 0, 1.7, 0.1, 1.5, 0x8a6446, 0, g); }
    { // 往上卷的风：四条软软的风线（转到背面的淡掉，不交叉），卷着雪粒和几片落叶往上转
      const pos: number[] = [], col: number[] = [], idx: number[] = [], n = 26; for (let k = 0; k < 4; k++) for (let i = 0; i <= n; i++) { const u = i / n, a = (k * Math.PI) / 2 + u * 4.4, r = 0.34 + 0.24 * u, w = 0.062 * Math.sin(Math.PI * u), y = 0.12 + u * (2.3 + (k % 2) * 0.5); for (const s of [-1, 1]) { pos.push(Math.cos(a) * r, y + s * w, Math.sin(a) * r); col.push(s, 0, 0, Math.pow(Math.sin(Math.PI * u), 0.8)); } if (i < n) { const b = k * (n + 1) * 2 + i * 2; idx.push(b, b + 2, b + 1, b + 1, b + 2, b + 3); } }
      const g = P.track(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4)); g.setIndex(idx); const m = P.track(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, vertexShader: `attribute vec4 color; varying vec2 vA; varying float vF; void main(){ vec4 w=modelMatrix*vec4(position,1.); vec3 o=modelMatrix[3].xyz; vF=dot(normalize(w.xz-o.xz),normalize(cameraPosition.xz-o.xz)); vA=color.xw; gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying vec2 vA; varying float vF; void main(){ float e=1.-vA.x*vA.x; gl_FragColor=vec4(vec3(.56,.77,.96),.75*e*e*vA.y*smoothstep(-.35,.25,vF)); }` })), o = new THREE.Mesh(g, m); o.renderOrder = 7; this.puffs.add(o); { const q: number[] = []; for (let i = 0; i < 150; i++) { const u = (i * 0.618) % 1, a = i * 2.399, r = 0.10 + 0.30 * u + 0.22 * ((i * 0.37) % 1); q.push(Math.cos(a) * r, 0.1 + u * 2.9, Math.sin(a) * r); } const pg = P.track(new THREE.BufferGeometry()); pg.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); this.bits = new THREE.Points(pg, P.track(new THREE.PointsMaterial({ color: 0xffffff, size: 0.085, map: P.tex((c) => { const r = c.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.5, 'rgba(255,255,255,.75)'); r.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = r; c.fillRect(0, 0, 64, 64); }, 64, 64), transparent: true, opacity: 0.95, depthWrite: false, fog: false }))); this.puffs.add(this.bits); const s = new THREE.Shape(); s.moveTo(0, -0.10); s.quadraticCurveTo(0.075, -0.01, 0, 0.11); s.quadraticCurveTo(-0.075, -0.01, 0, -0.10); this.leaves = new THREE.InstancedMesh(P.track(new THREE.ShapeGeometry(s, 5)), P.track(new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 0.8 })), 9); for (let i = 0; i < 9; i++) this.leaves.setColorAt(i, new THREE.Color([0xc8642a, 0xa8482a, 0xb98a3a][i % 3])); this.leaves.frustumCulled = false; this.puffs.add(this.leaves); } this.puffs.position.set(VENT[0], Y1, VENT[1]); this.puffs.visible = false; P.root.add(this.puffs); }
    { const g = new THREE.RingGeometry(0.72, 0.86, 32); g.rotateX(-Math.PI / 2); this.ring = P.mesh(g, P.glow(0x2f9a40, 0.85), VENT[0], Y1 + 0.06, VENT[1]); this.ring.visible = false; }
  }
  get got() { return this.S.s.shards.includes(1); } get found() { return this.S.s.dug.includes(0); }
  /** 三座塔开始喊口令以后，大家都站着岗，不去玩 */
  get ok() { const P = this.P, st = P.s.stage; return !P.sled.riding && !this.S.store.busyNow && ((st === 'towers' && !P.s.order) || (st === 'bridge' && !P.s.wall && P.local().z > -21) || st === 'done') && this.terrace(); }
  private terrace() { const p = this.P.local(); return p.z < 0 && p.z > -20.5 && Math.abs(p.x) < 20.5 && p.y < 9; }
  private at() { return this.ok ? MOUNDS.findIndex((m, i) => !this.S.s.dug.includes(i) && this.P.dist(m) < 1.7) : -1; }
  private onVent(id: CharId = this.P.g.active) { return this.found && this.P.dist(VENT, this.P.g.actors[id]) < 0.62 && this.P.local(this.P.g.actors[id]).y < Y1 + 1; }
  on() { return this.up || (this.ok && ((this.found && !this.got && this.P.dist(VENT) < 3) || (this.out && !this.found))); }
  locked() { return this.up; }
  // ---------- 小风车 ----------
  q() { const P = this.P; if (!this.S.s.toy || P.g.active !== 'jiaxun' || P.posts.has('jiaxun')) return false; this.out = !this.out; P.snd.tick(); if (this.out && this.S.once('toyq')) P.now('jiaxun', '跑起来，它就转！', 1.8); return true; }
  private take() { const P = this.P, s = this.S.s; P.g.leader.pickUp(this.toy); s.toy = true; this.S.save(); P.bag(); P.snd.good(); P.now('jiaxun', '冰砖上掉下来的小风车！归我了！', 2.4); P.talk([['jiashuo', '哥哥，也给我玩一玩！', 1.8], ['paipai', '这边没有风，它怎么自己在转？', 2.4], ['tangtuan', '附近一定还藏着一个风口！', 2.4]]); P.g.ui.toast('换甲寻，按 Q 拿出小风车', 3); }
  // ---------- 雪堆 ----------
  private dig(i: number) {
    const P = this.P, s = this.S.s; s.dug.push(i); this.S.save(); P.snd.puff({ at: MOUNDS[i] }); P.g.leader.faceTo(P.W(...MOUNDS[i])); if (i) { P.now(...FINDS[i], 2.2); return; }
    P.progress(); P.g.ui.clearLines(); this.out = false; P.snd.gust({ at: VENT }); const [x, z] = VENT; P.shot([x - 3.6, Y1 + 2.3, z + 4.2], [x - 3.1, Y1 + 2.1, z + 3.8], [x + 0.2, Y1 + 0.9, z - 0.2], 8.6);
    P.place('jiashuo', [x + 1.5, z + 0.9], -2.2); P.place('jiaxun', [x - 1.5, z + 0.5], 2.2); P.place('paipai', [x + 1.3, z - 0.9], -0.9); P.place('tangtuan', [x - 1.1, z - 1.0], 0.8);
    P.play([[0.3, () => P.now('jiaxun', FINDS[0][1], 2)], [2.4, () => { P.now('tangtuan', '能飞吗？我来试试。', 1.7); P.float('tangtuan', VENT, 0.7, 0.2, () => P.g.actors.tangtuan.faceTo(P.W(x - 2, z + 4)), false); }], [4.4, () => P.now('tangtuan', '……一动也不动。', 1.7)], [6.2, () => P.now('jiashuo', '我！我最轻！让我来！', 1.9)], [8.4, () => { P.float('tangtuan', [x - 1.5, z - 0.8], 0.6, 0.1, undefined, false); P.sw('jiashuo'); P.look(-2.5); if (P.cam) P.cam.pitch = 0.05; }]]);
  }
  // ---------- 飘上去 ----------
  private win() { return this.S.s.fails >= 3 ? 0.55 : 0.34; }
  private red() { return Math.abs((this.t % PERIOD) - PEAK) < this.win(); }
  fNow() { return this.onVent('jiashuo') && this.red(); }
  f() {
    const P = this.P, w = P.g.active; if (!this.ok || !this.found || !this.onVent()) return false; if (w !== 'jiashuo') { P.now(w, '头发都吹起来了，可是飞不起来。', 2); P.err(); return true; } if (this.got && !this.red()) { P.float(w, VENT, 0.6, 0.45, undefined, false); return true; }
    if (!this.red()) { this.S.s.fails++; this.S.save(); P.err(); P.snd.soft(); const early = (this.t % PERIOD) < PEAK; P.float(w, VENT, 0.6, 0.45, undefined, false); P.now(w, early ? '早了一点！等风最大的时候。' : '慢了一点！等下一阵风。', 1.8); return true; }
    this.up = true; P.bar(null); this.bar = false; P.progress(); P.snd.gust(); P.now(w, '飞起来啦——！', 1.6); P.shot([VENT[0] - 2.4, Y1 + 2.4, VENT[1] + 7.2], [VENT[0] - 1.6, Y1 + 3.5, VENT[1] + 7.6], [DECK[0] - 0.6, DECK_Y + 0.2, DECK[1]], 6.2);
    P.fly(w, P.sh.world(DECK[0] - 0.2, DECK_Y + 0.03, DECK[1]), 1.9, 1.5, () => { P.snd.thump(0.4); P.g.actors.jiashuo.faceTo(P.W(-9, -2)); if (!this.got) this.S.got(1, ['jiashuo', '哥哥你看！我比你高！']); else P.now('jiashuo', '又上来啦！', 1.4); P.g.actors.jiaxun.faceTo(P.W(...DECK)); P.then('jiaxun', '站稳！……看见了，看见了。', 2.4); }); return true;
  }
  /** 坐着雪滑梯下来，滚成一个小雪球 */
  private down() { const P = this.P; P.g.ui.clearLines(); P.snd.roll(); P.now('jiashuo', '滑下去喽——！', 1.4); P.fly('jiashuo', P.W(...SLIDE_TO), 1.8, 0.35, () => { this.up = false; P.snd.puff(); P.look(0.4); P.now('jiashuo', '哈哈哈，我变成雪球啦！', 2); }, true); }
  e() {
    const P = this.P; if (this.up) { if (!P.isFlying('jiashuo')) this.down(); return true; } if (!this.ok) { const i = P.s.stage === 'towers' && P.s.order ? MOUNDS.findIndex((m) => P.dist(m) < 1.35) : -1; if (i >= 0 && !this.S.s.dug.includes(i)) { P.now(P.g.active, '先把三座塔开好，再来玩。', 2); return true; } return false; }
    const i = this.at(); if (i >= 0) { this.dig(i); return true; } if (this.found && P.dist(VENT) < 1.5) return this.onVent() ? this.f() : (P.now(P.g.active, P.g.active === 'jiashuo' ? '我站到风口上试试！' : '风往上吹。谁最轻？', 1.8), true); return false;
  }
  update(dt: number) {
    const P = this.P, s = this.S.s; this.t += dt; if (P.g.active !== 'jiaxun' && this.out) this.out = false;
    if (!s.toy && P.past('court') && !P.sled.riding && P.dist(TOY_AT) < 1.3 && this.S.quiet()) this.take();
    // 走近滑梯、碎片还没拿到：告诉孩子从这里爬不上去，要先做什么（只有提示条，不用配音）
    if (this.ok && !this.got && !this.up && this.S.quiet() && (this.tipT -= dt) <= 0 && Math.min(P.dist(SLIDE_TO), P.dist(DECK)) < 2.6) { this.tipT = 25; P.g.ui.toast(!s.toy ? '从这里爬不上去。先去广场门外找小风车！' : !this.found ? '从这里爬不上去。换甲寻，拿小风车找风口！' : '从这里爬不上去。让甲溯站到风口上！', 3.6); }
    let show = false; if (!P.busy && !P.shout && !P.panelOpen) {
      if (this.ok && this.onVent('jiashuo') && P.g.active === 'jiashuo') { const u = (this.t % PERIOD) / PERIOD, r = this.red(); P.bar(r ? '风最大了，快按！' : '风一阵大，一阵小', 0.15 + 0.85 * Math.max(0, 1 - Math.abs(this.t % PERIOD - PEAK) / PEAK), 'jiashuo', 'F', r); void u; show = true; }
      else if (this.out && this.ok && !this.found) { P.bar('风车' + ['慢慢地转', '转起来了', '越转越快', '转得好快', '转得飞快！'][this.lv - 1], this.lv / 5, 'jiaxun'); show = true; }
    } if (this.bar && !show) P.bar(null); this.bar = show;
  }
  /** 手里拿着、躺在地上、插在木屋门口 */
  late(dt: number) {
    const P = this.P, s = this.S.s, d = P.dist(VENT), L = P.local(), run = P.running ? 1 : 0; this.lv = this.ok && !this.found ? (d < 1.7 ? 5 : d < 4 ? 4 : d < 8 ? 3 : d < 13 ? 2 : 1) : 1 + run; void L;
    const T = this.toy, a = P.g.actors.jiaxun, held = this.out && !P.gone.has('jiaxun') && !P.isFlying('jiaxun'), lie = !s.toy && P.past('court'), home = s.shards.length === 4 && !held; T.visible = held || lie || home; const v = held ? [0, 3, 7, 12, 19, 28][Math.min(5, this.lv + run)] : lie ? 2.5 : 5; this.spin += dt * v; this.blades.rotation.z = -this.spin;
    if (held) { const y = a.yaw, h = a.def.height, sy = Math.sin(y), cy = Math.cos(y), H = new THREE.Vector3(a.pos.x + sy * h * 0.27 - cy * h * 0.16, a.pos.y + h * 0.70, a.pos.z + cy * h * 0.27 + sy * h * 0.16); reach(a, 'Right', H); T.position.set(H.x - P.O.x + sy * 0.05, H.y + 0.26, H.z - P.O.z + cy * 0.05); T.rotation.set(-0.15, y, 0, 'YXZ'); T.scale.setScalar(1.15); }
    else if (lie) { T.position.set(TOY_AT[0], Y1 + 0.42, TOY_AT[1]); T.rotation.set(0.1, 0.3, 0.2); T.scale.setScalar(1.25); } else if (home) { T.position.set(TOY_HOME[0], 1.15, TOY_HOME[1]); T.rotation.set(0, 1.1, 0); T.scale.setScalar(1.6); }
  }
  clear() { this.leaves.dispose(); } private leaves!: THREE.InstancedMesh; private lm = new THREE.Matrix4(); private lp = new THREE.Vector3(); private lq = new THREE.Quaternion(); private le = new THREE.Euler(); private ls = new THREE.Vector3();
  anim(dt: number, t: number) {
    const s = this.S.s; this.mounds.forEach((o, i) => { const to = s.dug.includes(i) ? 0 : 1; this.k[i] += (to - this.k[i]) * Math.min(1, dt * 5); o.visible = this.k[i] > 0.03; o.scale.set(this.k[i] * (1 + (1 - this.k[i]) * 0.6), 0.62 * this.k[i], 0.92 * this.k[i] * (1 + (1 - this.k[i]) * 0.6)); });
    this.finds.forEach((g, i) => { g.visible = s.dug.includes([1, 2, 4][i]); }); this.vent.visible = this.found; this.finds[0].scale.set(1.5, 1.5 * (1 + Math.sin(t * 1.6) * 0.03), 1.5);
    const near = this.found && this.P.dist(VENT) < 26 && this.P.local().y < 20; { const g = Math.max(0, 1 - Math.abs(this.t % PERIOD - PEAK) / PEAK), o = this.puffs; o.visible = near; o.rotation.y = -t * 3.4; if (near) { const a = this.bits.geometry.getAttribute('position') as THREE.BufferAttribute; for (let i = 0; i < a.count; i++) { let y = a.getY(i) + dt * (1.2 + (i % 5) * 0.3 + g * 1.6); if (y > 3) y -= 2.9; a.setY(i, y); } a.needsUpdate = true; for (let i = 0; i < 9; i++) { const u = (t * (0.26 + (i % 3) * 0.05) + i * 0.111) % 1, q = i * 2.399 + u * 5, r = 0.30 + 0.32 * u; this.leaves.setMatrixAt(i, this.lm.compose(this.lp.set(Math.cos(q) * r, 0.15 + u * 2.8, Math.sin(q) * r), this.lq.setFromEuler(this.le.set(t * 3 + i, t * 2.2 + i * 2, i)), this.ls.setScalar(1.25 * Math.min(1, 6 * u, 6 * (1 - u))))); } this.leaves.instanceMatrix.needsUpdate = true; } o.scale.set(0.9 + g * 0.25, 0.55 + g * 0.6, 0.9 + g * 0.25); ((o.children[0] as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = 0.45 + 0.5 * g; }
    this.lit = Math.max(0, this.lit - dt); this.ring.visible = this.lit > 0; this.ring.scale.setScalar(1.1 + Math.sin(t * 5) * 0.12); const o = this.S.shards[1]; o.visible = !this.got; o.position.set(DECK[0] + 0.45, DECK_Y + 0.55 + Math.sin(t * 1.7) * 0.05, DECK[1] - 0.1); o.rotation.y = t * 1.1;
  }
  step(): Step { return this.found ? 'sVent' : 'sWind'; } target(st: Step): XZ | null { return st === 'sVent' || this.lit > 0 ? VENT : null; }
  help(st: Step) { if (st === 'sWind') this.lit = 10; }
  task(st: Step): Task { const P = this.P; if (this.up) return { title: '高高的检修台', tip: '按 [E] 顺着雪滑下去' }; if (st === 'sVent') return { title: '风口上面有什么？', tip: P.next('jiashuo', this.onVent() ? '横条变红，就按 [F]' : '站到风口上') }; return { title: '藏起来的风口', tip: this.at() >= 0 ? '按 [E] 拨开雪堆' : '风车转得越快，风口越近' }; }
  keys(k: [string, string][]) { const P = this.P; if (this.up) { k.push(['E', '滑下去']); return; } if (this.at() >= 0) k.push(['E', '拨开雪堆']); if (this.ok && this.onVent() && P.g.active === 'jiashuo') k.push(['F', '飘起来']); }
}

export class Side {
  s = readSide(); shards: THREE.Group[] = []; mill: Mill; wind: Wind; store: Store; lamps: Lamps; bits: Bit[]; private near = 1; private mote: THREE.Mesh;
  constructor(public P: Ch6Play) {
    addPic({ c6toy: '<path d="M24 22v16" stroke="#8a5a38" stroke-width="3.500" stroke-linecap="round"/><path d="M24 18L24 3q11 2 11 9z" fill="#d23a2a"/><path d="M24 18l15 0q-2 11-9 11z" fill="#f0b52a"/><path d="M24 18l0 15q-11-2-11-9z" fill="#3f8f5a"/><path d="M24 18l-15 0q2-11 9-11z" fill="#3b7fb8"/><circle cx="24" cy="18" r="3" fill="#fff6e8"/>', c6house: '<path d="M8 6h32v18H8z" fill="#a8392c"/><path d="M4 24h40L24 39z" fill="#7f9a5c"/><rect x="19" y="10" width="10" height="9" fill="#ffd98a"/><path d="M12 6V0M36 6V0" stroke="#59656e" stroke-width="3"/>', c6lamp: '<path d="M24 14v24" stroke="#6b4c3a" stroke-width="4" stroke-linecap="round"/><rect x="16" y="4" width="16" height="16" rx="3" fill="#ffd257" stroke="#3c444b" stroke-width="3"/>' });
    // 碎片：和前几章同一种水晶
    const cg = P.track(new THREE.OctahedronGeometry(0.2, 0)), cm = P.track(new THREE.MeshStandardMaterial({ color: 0x9ff0e0, emissive: 0x35d0c0, emissiveIntensity: 1.1, roughness: 0.25, metalness: 0.1, flatShading: true }));
    for (let i = 0; i < 4; i++) { const o = new THREE.Group(), a = new THREE.Mesh(cg, cm), b = new THREE.Mesh(cg, cm); a.scale.set(0.8, 1.45, 0.42); b.scale.set(0.4, 0.75, 0.24); b.position.set(0.17, -0.1, 0.04); b.rotation.z = -0.5; o.add(a, b); o.visible = false; P.root.add(o); this.shards.push(o); }
    { const s = new THREE.Shape(); s.moveTo(0, -0.2); s.quadraticCurveTo(0.2, -0.02, 0, 0.26); s.quadraticCurveTo(-0.2, -0.02, 0, -0.2); this.mote = new THREE.Mesh(P.track(new THREE.ShapeGeometry(s, 10)), P.track(new THREE.MeshBasicMaterial({ color: new THREE.Color(1.05, 0.8, 0.16), side: THREE.DoubleSide, transparent: true, opacity: 0.95 }))); this.mote.visible = false; P.root.add(this.mote); }
    this.mill = new Mill(this, P); this.wind = new Wind(this, P); this.store = new Store(this, P); this.lamps = new Lamps(this, P); this.bits = [this.lamps, this.store, this.wind, this.mill];
  }
  save() { if (!this.P.g.noSave) writeSide(this.s); }
  once(k: string) { if (this.s.seen.includes(k)) return false; this.s.seen.push(k); this.save(); return true; }
  /** 没有人在说话、没有演出、没有面板 */
  quiet() { const P = this.P; return !P.busy && !P.panelOpen && !P.shout && !P.g.ui.busy(); }
  /** 孩子正在做的那一处；没有就是 null，照主线来 */
  cur(): Bit | null { return this.P.busy && !this.locked() ? null : this.bits.find((b) => b.on()) ?? null; }
  locked() { return this.bits.some((b) => b.locked?.()); }
  /** 这个人不在雪地上：在倒过来的屋子里、在篮子里、在检修台上 */
  away(id: CharId) { return this.store.away(id) || (id === 'jiashuo' && this.wind.up); }
  e() { return this.lamps.e() || this.store.e() || this.wind.e() || this.mill.e(); }
  q() { return this.store.q() || this.wind.q(); }
  f() { return this.store.f() || this.wind.f(); }
  key() { return this.lamps.key() || this.store.key(); }
  got(k: number, first: [CharId, string]) {
    const P = this.P, s = this.s; if (s.shards.includes(k)) return; { const a = P.g.actors[first[0]]; (a && a.pos.distanceTo(this.shards[k].getWorldPosition(new THREE.Vector3())) < 2.2 ? a : P.g.leader).pickUp(this.shards[k]); } s.shards.push(k); this.save(); P.progress(); P.snd.good(); const n = s.shards.length; P.g.ui.toast(`岛之碎片：找到 ${n} 块，一共 4 块`, 2.6); P.now(first[0], first[1], 2.2);
    P.then(n % 2 ? 'paipai' : 'tangtuan', ['是岛之碎片！先收好。', '又一块！和刚才那块能拼上。', '第三块！还缺一个角。', '四块都齐了！拼成一片叶子啦！'][n - 1], 2.6); if (n === 4 && this.once('all')) { P.then('jiaxun', '再把小风车插在红房子门口吧！', 2.4); P.g.ui.toast('雪山的秘密，全都找到了！', 4); }
  }
  update(dt: number, t: number) {
    const P = this.P, s = this.s; this.mill.update(dt); this.wind.update(dt); this.store.update(dt, t); this.lamps.update(dt, t);
    if ((this.near -= dt) > 0 || !this.quiet() || P.sled.riding || this.store.inside) return; this.near = 0.4;
    if (!s.shards.includes(0) && P.s.met && P.dist(WHEEL) < 3.4 && P.local().y < 3 && !this.mill.learned && this.once('mill')) P.talk([['paipai', '冰里有个东西，一闪一闪的！', 2.2], ['paipai', '可是冻得好厚，拿不出来。', 2.2]]);
    else if (!s.shards.includes(0) && this.mill.learned && s.seen.includes('mill') && P.s.stage === 'court' && P.local().z > 13.6 && this.once('mill2')) P.then('jiashuo', '水车里那个亮亮的，拿到了吗？', 2.6);
    else if (P.s.stage === 'giant' && s.room >= 2 && P.dist([0, -69]) < 12 && this.once('giant')) P.then('paipai', '日记里说，有人点着灯，在等孩子们。', 2.8);
  }
  /** 动作都算好以后 */
  late(dt: number) { this.wind.late(dt); this.store.late(); }
  anim(dt: number, t: number) {
    this.mill.anim(t); this.wind.anim(dt, t); this.store.anim(dt, t); this.lamps.anim(dt, t);
    // 光之叶（第四章得到的）：附近有拿得到的碎片，就朝那边飘
    const P = this.P, p = P.local(), m = this.mote, L: [number, XZ][] = []; if (this.quiet() && !P.sled.riding && !this.store.inside && !this.wind.up) { if (this.mill.learned) L.push([0, WHEEL]); if (this.wind.ok) L.push([1, this.wind.found ? VENT : [99, 99]]); }
    let best: XZ | null = null, bd = 12; for (const [k, q] of L) if (!this.s.shards.includes(k)) { const d = P.dist(q); if (d < bd) { bd = d; best = q; } } m.visible = !!best; if (best) { const a = Math.atan2(best[0] - p.x, best[1] - p.z), b = 1 + Math.max(0, Math.sin(t * (3 + 40 / (bd + 3)))) * 0.45; m.position.lerp(new THREE.Vector3(p.x + Math.sin(a) * 0.75, p.y + 1.75 + Math.sin(t * 2) * 0.06, p.z + Math.cos(a) * 0.75), Math.min(1, dt * 5)); m.rotation.set(0.9, a, 0); m.scale.setScalar(b * 0.42); }
  }
  restore() { this.wind.up = false; this.wind.out = false; this.store.restore(); this.lamps.restore(); }
  /** 笔记第 4 页 */
  html() {
    const s = this.s, n = s.shards, row = (p: string, name: string, got: number, all: number, tip: string) => `<div class="col">${pic(p)}<div><b>${name}</b><span class="pp2" role="img" aria-label="${got}/${all}">${Array.from({ length: all }, (_, i) => `<i class="${i < got ? 'on' : ''}"></i>`).join('')}</span><div>${phrases(tip)}</div></div></div>`;
    return row('gem', '岛之碎片', n.length, 4, n.length === 4 ? '四块拼成了一片叶子！' : !n.includes(0) ? '水车的冰里，有东西在闪。' : !n.includes(1) ? '有一块在高高的水渠边上。' : !n.includes(2) ? '有一块在倒挂的房子里。' : '有一块在山路上。')
      + row('c6toy', '小风车', s.toy ? 1 : 0, 1, !s.toy ? '风口广场的门外，有个小东西在转。' : s.dug.includes(0) ? '找到了藏起来的风口。' : '换甲寻，按 Q 拿出来。') + row('c6page', this.P.past('giant') ? '石巨人的四页日记' : '四页日记', this.P.s.pages.length + (s.room >= 2 ? 1 : 0), 4, s.room >= 2 ? '「他们走了。我把灯点着，等他们回来。」' : '三页在塔边，还有一页藏得很深。') + row('c6lamp', '山路上的灯', s.lamps.length, 8, s.lamps.length === 8 ? '整条山路都亮了！' : '等水又流起来，再坐一次雪橇。');
  }
  dispose() { this.store.dispose(); this.lamps.dispose(); this.wind.clear(); void FOUR; }
}
