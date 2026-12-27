// 开头：佑佑提灯带路（用户 12-26 加，约 2 分钟，全程操作佑佑）。夜里下山起了雾，小苗的叶子朝大树那边歪：看叶子选岔路 → 点亮路灯，后面七个人才跟得上 → 等人到齐再走。
// 三个岔口、三盏灯。第三个岔口有风，一阵一阵的，要等风停了再看叶子（给后面「雾在呼吸」埋伏笔）。走错只是到一小块死路，叶子会往回歪。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Play } from './chapter7_play';
import { edge, EDGES, ENTRY, LEGS, TRAIL, TRAIL_W, TREE_Y, type XZ } from './ch7_layout';
import type { Part, Step } from './ch7_state';
import { reach } from './ch3_pose';

/** 后面七个人；甲溯腿最短，排在最后 */
const REST: CharId[] = ['hanhan', 'tangtuan', 'paipai', 'beibei', 'oudi', 'jiaxun', 'jiashuo'];
/** 每块死路上有一样小东西 */
const DEAD: Record<number, string> = { 3: '水渠断在这里，没有路了。', 6: '一只刺猬在睡觉。嘘……', 9: '一圈小蘑菇！可是没有路。', 10: '好多萤火虫！可是没有路。' };
const LAMP_OFF: XZ[] = [[-1.9, -0.9], [1.9, 0.9], [-1.9, 0.6]], GATES: [number, number][] = [[2, 4], [5, 7], [8, -1]];
export class Lead implements Part {
  stages: Part['stages'] = ['lead']; private lit = false; private queued = false; private came = 0; private gates: (RAPIER.Collider | null)[] = [null, null, null]; private back: RAPIER.Collider | null = null; private bulbs: THREE.MeshBasicMaterial[] = []; private halo: THREE.Mesh[] = []; private pools: THREE.Mesh[] = []; private glowK = [0, 0, 0]; private mine: THREE.Mesh; private sparks: THREE.InstancedMesh; private o = new THREE.Object3D(); private v = new THREE.Vector3(); peek = 0; private dir: XZ = [0, -1]; private dead = -1; private sayT = 0; private wind = false; private blew = false; private bugs: THREE.InstancedMesh; private sparkT = 0; private bright = 0;
  constructor(private P: Ch7Play) {
    const land = P.group('land'), soft = P.tex((c) => { const g = c.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(255,214,120,.95)'); g.addColorStop(0.45, 'rgba(255,190,90,.38)'); g.addColorStop(1, 'rgba(255,180,80,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }, 128, 128);
    const pool = (r: number) => { const o = P.mesh(new THREE.PlaneGeometry(r * 2, r * 2), P.track(new THREE.MeshBasicMaterial({ map: soft, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, fog: false })), 0, 0.035, 0, land); o.rotation.x = -Math.PI / 2; o.renderOrder = 2; return o; };
    LEGS.forEach((l, i) => { const [x, z] = this.lampAt(i); void l; P.still(P.mesh(new THREE.CylinderGeometry(0.07, 0.11, 2.3, 8), P.std(0x59656e), x, 1.15, z, land)); P.still(P.box(x, 0.12, z, 0.5, 0.24, 0.5, 0x8d968c, 0, land)); P.still(P.mesh(new THREE.ConeGeometry(0.36, 0.26, 6), P.std(0x59656e), x, 2.78, z, land)); const m = P.track(new THREE.MeshBasicMaterial({ color: 0x55606c })); this.bulbs.push(m); this.halo.push(P.mesh(new THREE.SphereGeometry(0.2, 12, 10), m, x, 2.48, z, land)); P.col(x, 1, z, 0.5, 2, 0.5); const o = pool(5.2); o.position.set(x, 0.035, z); this.pools.push(o); });
    this.mine = pool(3.4); this.sparks = new THREE.InstancedMesh(P.track(new THREE.SphereGeometry(0.022, 14, 10)), P.track(new THREE.MeshBasicMaterial({ color: new THREE.Color(1.25, 1.9, 0.62), fog: false })), 9); this.sparks.frustumCulled = false; P.root.add(this.sparks);
    // 死路上的小东西：断掉的水渠、刺猬、蘑菇圈、一群萤火虫
    const at = (i: number) => TRAIL[i].at; { const [x, z] = at(3); for (const s of [-1, 1]) P.still(P.box(x + 0.6 + s * 0.5, 0.18, z - 1.2, 0.18, 0.36, 1.6, 0x98a3ac, 0, land)); P.still(P.box(x + 0.6, 0.06, z - 0.9, 0.9, 0.08, 2, 0x3f9ad4, 0x1c5f8c, land)); }
    { const [x, z] = at(6); const b = P.still(P.mesh(new THREE.SphereGeometry(0.32, 10, 8, 0, Math.PI * 2, 0, Math.PI / 2), P.std(0x6b4c3a), x - 0.5, 0, z - 0.8, land)); b.scale.set(1.25, 0.9, 1); for (let i = 0; i < 14; i++) { const a = i * 2.4, r = 0.26 * Math.sqrt(i / 14), o = P.still(P.mesh(new THREE.ConeGeometry(0.035, 0.16, 5), P.std(0xc9b08a), x - 0.5 + Math.sin(a) * r * 1.2, 0.3 - r * 0.5, z - 0.8 + Math.cos(a) * r, land)); o.rotation.set(Math.cos(a) * 0.7, 0, -Math.sin(a) * 0.7); } P.still(P.mesh(new THREE.ConeGeometry(0.1, 0.22, 8), P.std(0xd9b48a), x - 0.06, 0.12, z - 0.8, land)).rotation.z = -Math.PI / 2; }
    { const [x, z] = at(9); for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.283, X = x + Math.sin(a) * 1.15, Z = z + Math.cos(a) * 1.15; P.still(P.mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.24, 7), P.std(0xf4ead2), X, 0.12, Z, land)); P.still(P.mesh(new THREE.SphereGeometry(0.15, 9, 6, 0, 6.283, 0, Math.PI / 2), P.std(0xd0503c), X, 0.22, Z, land)); } }
    this.bugs = new THREE.InstancedMesh(P.track(new THREE.SphereGeometry(0.016, 12, 9)), P.track(new THREE.MeshBasicMaterial({ color: new THREE.Color(1.9, 1.45, 0.5), fog: false })), 40); this.bugs.frustumCulled = false; land.add(this.bugs);
  }
  private lampAt(i: number): XZ { const c = TRAIL[LEGS[i].lamp].at; return [c[0] + LAMP_OFF[i][0], c[1] + LAMP_OFF[i][1]]; }
  private get leg() { return Math.min(2, this.P.s.leg); }
  /** 现在该往哪走：下一盏路灯；三盏都亮了就是大圆坑 */
  private goal(): XZ { return this.P.s.leg >= 3 ? [0, 80] : TRAIL[LEGS[this.leg].lamp].at; }
  /** 三道看不见的门：灯没亮、人没到齐，先不往前走。进了大圆坑以后，回头的路也关上 */
  private doors() {
    const P = this.P, s = P.s, on = s.stage === 'lead'; GATES.forEach(([a, b], i) => { const shut = on && s.leg <= i, e = EDGES[edge(a, b)]; if (shut && !this.gates[i]) this.gates[i] = P.col(e.p[0] + e.u[0] * 0.5, 1.2, e.p[1] + e.u[1] * 0.5, TRAIL_W + 0.4, 3, 0.3, Math.atan2(e.u[0], e.u[1])); else if (!shut && this.gates[i]) { P.uncol(this.gates[i]); this.gates[i] = null; } });
    if (!on && !this.back) this.back = P.col(ENTRY[0], 1.2, ENTRY[1] + 0.1, 5, 3, 0.3); else if (on && this.back) { P.uncol(this.back); this.back = null; }
  }
  /** 七个人站在一块空地上，让开要走的方向 */
  private spots(node: number, out: XZ): XZ[] { const c = TRAIL[node].at, a0 = Math.atan2(-out[0], -out[1]); const li = LEGS.findIndex((l) => l.lamp === node), L = li < 0 ? null : this.lampAt(li);
    return REST.map((_, i) => { const a = a0 + (i - 3) * 0.62, r = 1.75 + (i % 2) * 0.45, p: XZ = [c[0] + Math.sin(a) * r, c[1] + Math.cos(a) * r]; if (L) { const dx = p[0] - L[0], dz = p[1] - L[1], d = Math.hypot(dx, dz); if (d < 0.95) { const k = 0.95 / Math.max(d, 0.05); p[0] = L[0] + dx * k; p[1] = L[1] + dz * k; } } return p; }); } // 别踩在灯座上
  /** 七个人排在岔口前面的小路上，等佑佑选路 */
  private line(leg: number): XZ[] { const e = EDGES[edge(LEGS[leg].from, LEGS[leg].fork)]; return REST.map((_, i) => { const d = 0.7 + i * 0.72, s = i % 2 ? 0.5 : -0.5; return [e.q[0] - e.u[0] * d + e.u[1] * s, e.q[1] - e.u[1] * d - e.u[0] * s]; }); }
  restore() {
    const P = this.P, s = P.s; this.lit = this.queued = false; this.came = 0; this.dead = -1; this.peek = 0; this.blew = false; this.glowK = [0, 1, 2].map((i) => (s.leg > i || s.stage !== 'lead' ? 1 : 0)); this.doors(); if (s.stage !== 'lead') return;
    P.sh.treeY(TREE_Y[0], true); P.setSquad(['youyou'], 'youyou'); const n = s.leg === 0 ? 0 : LEGS[s.leg - 1].lamp, out = EDGES[s.leg === 0 ? 0 : edge(...GATES[s.leg - 1])].u, c = TRAIL[n].at; P.place('youyou', [c[0] + out[0] * 1.2, c[1] + out[1] * 1.2], Math.atan2(out[0], out[1])); this.spots(n, out).forEach((p, i) => P.place(REST[i], p, Math.atan2(out[0], out[1]))); P.resetCam(Math.atan2(-out[0], -out[1]), 4.2); this.dir = out;
    P.sproutWho = s.given ? 'youyou' : 'beibei'; if (!s.given) this.open();
  }
  /** 开场：雾里看不见路，北北把小苗还给佑佑，叶子歪了 */
  private open() {
    const P = this.P, s = P.s; P.g.ui.clearLines(); P.place('beibei', [1.1, 150.6], -1.5); P.place('youyou', [0, 150.4], 1.4); P.shot([0.7, 2.2, 144.4], [0.5, 1.9, 145.6], [0.1, 0.85, 151], 7.6);
    P.play([[0.3, () => P.now('jiaxun', '水渠钻进雾里去了。', 1.8)], [2.1, () => P.now('hanhan', '雾好大，看不见路。', 1.8)], [4, () => P.now('beibei', '佑佑，小苗还给你。', 1.8)], [5.6, () => { P.sproutWho = 'youyou'; s.given = true; P.save(); P.snd.leaf(2); P.now('youyou', '叶子都挺起来了！', 1.8); }], [7.5, () => { P.g.actors.youyou.faceTo(P.W(0, 140)); P.shot([0.5, 1.75, 153.2], [0.35, 1.7, 152.7], [-0.4, 0.95, 146], 5.2); P.now('youyou', '咦？叶子往前面歪。', 2); }], [9.6, () => P.now('youyou', '它想回家，去找大树！', 2.2)], [11.8, () => P.now('hanhan', '那你来带路，好不好？', 1.9)], [13, () => { P.progress(); P.look(0); P.talk([['youyou', '好！这次我不乱跑。', 2], ['youyou', '我点亮路灯，你们再跟上来。', 2.4]]); }]]);
  }
  update(dt: number) {
    const P = this.P, s = P.s, p = P.local(), L = LEGS[this.leg]; this.sayT = Math.max(0, this.sayT - dt); this.peek = Math.max(0, this.peek - dt); if (P.busy) return;
    if (s.leg >= 3) { if (p.z < 81.6) { P.goto('pit'); this.doors(); P.pit.arrive(); } this.turn(dt, p); return; }
    const f = TRAIL[L.fork].at; if (!this.queued && !this.lit && P.dist(f) < 3.2) { this.queued = true; this.line(this.leg).forEach((q, i) => P.send(REST[i], q)); if (this.leg === 0) P.now('youyou', '有两条路。看看小苗！', 2); else if (this.leg === 1) P.now('youyou', '又分开了。小苗，走哪边？', 2.2); else P.now('youyou', '三条路！', 1.2); }
    // 走到死路：叶子会往回歪
    const d = L.dead.find((i) => P.dist(TRAIL[i].at) < 1.9) ?? -1; if (d !== this.dead) { this.dead = d; if (d >= 0) { P.now('youyou', DEAD[d], 1.9); P.then('youyou', '小苗往回歪，走过头啦。', 1.8); P.err(); } }
    // 第三个岔口的风：一阵一阵，和雾的呼吸一样
    this.wind = this.leg === 2 && !this.lit && P.dist(f) < 7; if (this.wind && !this.blew && !P.mist.inhale && P.dist(f) < 3.4) { this.blew = true; P.now('youyou', '好大的风！叶子乱晃。', 1.8); P.talk([['jiaxun', '风一阵有，一阵没有。', 1.8], ['youyou', '等风停了，再看叶子。', 2]]); }
    // 灯亮了：数一数到了几个
    if (this.lit) { const c = TRAIL[L.lamp].at, n = REST.filter((id) => { const q = P.local(P.g.actors[id]); return Math.hypot(q.x - c[0], q.z - c[1]) < TRAIL[L.lamp].r + 0.2; }).length; if (n > this.came) { this.came = n; P.snd.tick(); } if (n === 7) this.all(); }
    // 没点灯、人没到齐就想走：自己停下来
    const g = EDGES[edge(...GATES[this.leg])]; if (this.sayT <= 0 && Math.hypot(p.x - g.p[0], p.z - g.p[1]) < 1.1) { this.sayT = 4; P.now('youyou', this.lit ? '人还没到齐，等一等。' : '先点灯，他们才看得见。', 2); }
    this.turn(dt, p); if (this.peek > 0) { const e = EDGES[edge(L.from, L.fork)].u, a = this.atFork() ? e : ([Math.sin(P.g.leader.yaw), Math.cos(P.g.leader.yaw)] as XZ); P.view(new THREE.Vector3(p.x - a[0] * 2.3 + a[1] * 0.15, 1.95, p.z - a[1] * 2.3 - a[0] * 0.15), new THREE.Vector3(p.x + a[0] * 4, 0.95, p.z + a[1] * 4), Math.atan2(-a[0], -a[1])); }
  }
  /** 走在小路上时，镜头慢慢转到跟在身后，不然会钻进树里 */
  private turn(dt: number, p: THREE.Vector3) {
    const P = this.P, c = P.cam, v = P.g.leader.vel, sp = Math.hypot(v.x, v.z); if (!c || sp < 0.6) return; const e = EDGES.find((q) => { const a = (p.x - q.p[0]) * q.u[0] + (p.z - q.p[1]) * q.u[1], b = Math.abs((p.x - q.p[0]) * q.u[1] - (p.z - q.p[1]) * q.u[0]); return a > 0.2 && a < q.len - 0.2 && b < TRAIL_W / 2 + 0.2; }); if (!e) return;
    const s = v.x * e.u[0] + v.z * e.u[1] >= 0 ? 1 : -1, to = Math.atan2(-e.u[0] * s, -e.u[1] * s), d = Math.atan2(Math.sin(to - c.yaw), Math.cos(to - c.yaw)); c.yaw += d * Math.min(1, dt * 2.6);
  }
  private atFork() { return !this.lit && this.P.s.leg < 3 && this.P.dist(TRAIL[LEGS[this.leg].fork].at) < TRAIL[LEGS[this.leg].fork].r + 0.5; }
  private atLamp() { return !this.lit && this.P.s.leg < 3 && this.P.dist(this.lampAt(this.leg)) < 2.6; }
  /** 七个人都到了 */
  private all() {
    const P = this.P, s = P.s; s.leg++; this.lit = this.queued = false; this.came = 0; P.save(); P.progress(); P.snd.good(); this.doors();
    if (s.leg === 1) P.talk([['jiashuo', '我到啦！我最后一个！', 2], ['youyou', '都到了。走！', 1.5]]); else if (s.leg === 2) P.talk([['paipai', '有灯，我就不怕黑了。', 2.2], ['youyou', '都到了。走！', 1.5]]); else P.talk([['jiaxun', '你还是跑在最前面。', 2], ['youyou', '对呀。可是灯，是给你们点的。', 2.6]]);
  }
  q() { const P = this.P; if (P.s.leg >= 3) return false; if (this.peek > 0) return true; if (this.atFork()) { const f = TRAIL[LEGS[this.leg].fork].at, e = EDGES[edge(LEGS[this.leg].from, LEGS[this.leg].fork)].u; P.place('youyou', [f[0] - e[0] * 0.4, f[1] - e[1] * 0.4], Math.atan2(e[0], e[1])); } this.peek = this.wind ? 5.2 : 3.4; P.snd.tick(); if (this.wind && !P.mist.inhale) P.now('youyou', '等一等，等风停……', 1.8); return true; }
  e() {
    const P = this.P; if (!this.atLamp()) return false; this.lit = true; this.came = 0; P.snd.leaf(4 + this.leg); P.snd.good(); P.progress(); const L = LEGS[this.leg], out = EDGES[edge(...GATES[this.leg])].u; P.g.leader.faceTo(P.W(...this.lampAt(this.leg))); this.spots(L.lamp, out).forEach((p, i) => P.send(REST[i], p));
    P.now('youyou', ['灯亮了！你们来吧——！', '这边！看着灯走！', '最后一盏！大家快来！'][this.leg], 2); P.then('jiashuo', ['哥哥，等等我——', '我在跑啦！', '来啦来啦！'][this.leg], 1.6); return true;
  }
  /** 小苗拿在哪：平时托在左边，按 Q 就举到面前 */
  hold(o: THREE.Object3D) { const P = this.P, a = P.g.actors.youyou, p = P.local(a), h = a.def.height, y = a.yaw, k = this.peek > 0 ? 1 : 0; this.v.set(p.x + Math.sin(y) * (0.26 + k * 0.12) + Math.sin(y + 1.4) * 0.3 * (1 - k), p.y + h * (k ? 0.93 : 0.6), p.z + Math.cos(y) * (0.26 + k * 0.12) + Math.cos(y + 1.4) * 0.3 * (1 - k)); if (o.position.distanceTo(this.v) > 1.5) o.position.copy(this.v); else o.position.lerp(this.v, 0.35); o.rotation.y = y; o.scale.setScalar(k ? 1.35 : 1.15); }
  late() { const P = this.P, a = P.g.actors.youyou; if (P.s.stage !== 'lead' || P.sproutWho !== 'youyou' || !a.model) return; P.keepPose('youyou'); a.model.updateWorldMatrix(true, true); const g = P.sprout.g.position, x = g.x + P.O.x, z = g.z + P.O.z; reach(a, 'Left', new THREE.Vector3(x + Math.cos(a.yaw) * (this.peek > 0 ? 0.17 : 0.08), g.y + 0.04, z - Math.sin(a.yaw) * (this.peek > 0 ? 0.17 : 0.08))); if (this.peek > 0) reach(a, 'Right', new THREE.Vector3(x - Math.cos(a.yaw) * 0.17, g.y + 0.04, z + Math.sin(a.yaw) * 0.17)); }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, on = s.stage === 'lead', up = P.pit.upK; this.bright = Math.max(0, this.bright - dt);
    this.glowK.forEach((k, i) => { const w = !on || s.leg > i || (this.lit && s.leg === i) ? 1 : 0; this.glowK[i] = k + Math.max(-dt, Math.min(dt * 1.4, w - k)); const q = this.glowK[i], f = q * (0.94 + Math.sin(t * 5 + i * 2) * 0.06); this.bulbs[i].color.setHex(0x55606c).lerp(this.c.setHex(0xffd873), q); this.halo[i].scale.setScalar(1 + q * 0.35); (this.pools[i].material as THREE.MeshBasicMaterial).opacity = f * 0.85; this.pools[i].visible = q > 0.02 && on; });
    const me = P.local(P.g.actors.youyou); this.mine.visible = on; if (on) { this.mine.position.set(me.x, 0.04, me.z); (this.mine.material as THREE.MeshBasicMaterial).opacity = 0.5 + Math.sin(t * 6) * 0.04; }
    // 叶子朝哪歪：真的去找路，所以站在哪里都指得对
    const show = on || up > 0; this.sparks.visible = show && P.sproutAt === 'arms' && P.sproutWho === 'youyou'; if (on) { const g = this.goal(), w = P.wayTo(me, this.v.set(g[0], 0, g[1])); if (w) { const dx = w.x - me.x, dz = w.z - me.z, L = Math.hypot(dx, dz); if (L > 0.05) this.dir = [dx / L, dz / L]; } const blow = this.wind && !P.mist.inhale, a = Math.sin(t * 9) * 0.5; if (this.wind) P.snd.breath(blow ? 0.95 : 0.12, blow, 0); P.sprout.stretch(1); if (blow) P.sprout.lean(Math.sin(t * 7) * 0.9, 1, 0.75 + a * 0.35, P.sprout.g.rotation.y); else P.sprout.lean(this.dir[0], this.dir[1], (P.sproutWho === 'youyou' ? 0.82 : 0.25) + Math.sin(t * 2.2) * 0.06, P.sprout.g.rotation.y); }
    else { P.sprout.lean(0, 1, 0, 0); P.sprout.stretch(1 + up * 0.5); }
    if (this.sparks.visible) { this.sparkT += dt * (up > 0 ? 0.9 : 0.55); const tip = P.sprout.tip(new THREE.Vector3()).sub(P.O), far = up > 0 ? 3 : this.bright > 0 ? 3.4 : this.peek > 0 ? 1.7 : 1.15, blow = this.wind && !P.mist.inhale; for (let i = 0; i < 9; i++) { const u = (this.sparkT + i / 9) % 1, r = u * far; if (up > 0) this.o.position.set(tip.x + Math.sin(i * 2.4 + t) * 0.12, tip.y + r, tip.z + Math.cos(i * 2.4 + t) * 0.12); else this.o.position.set(tip.x + this.dir[0] * r + Math.sin(i * 3 + t * 2) * 0.06, tip.y + Math.sin(u * 3) * 0.12, tip.z + this.dir[1] * r); this.o.scale.setScalar(blow ? 0 : Math.sin(u * Math.PI) * (this.bright > 0 ? 1.7 : 1)); this.o.updateMatrix(); this.sparks.setMatrixAt(i, this.o.matrix); } this.sparks.instanceMatrix.needsUpdate = true; }
    this.bugs.visible = on; if (on) { for (let i = 0; i < 40; i++) { const c = i < 18 ? TRAIL[10].at : TRAIL[i % 9].at, R = i < 18 ? 1.7 : 3.6, a = i * 2.4 + t * (0.12 + (i % 5) * 0.03); this.o.position.set(c[0] + Math.sin(a) * R * (0.4 + (i % 7) * 0.1), 0.7 + (i % 6) * 0.26 + Math.sin(t * 0.8 + i) * 0.2, c[1] + Math.cos(a) * R * (0.4 + (i % 7) * 0.1)); this.o.scale.setScalar(Math.max(0, 0.6 + Math.sin(t * 1.7 + i * 1.3) * 0.6)); this.o.updateMatrix(); this.bugs.setMatrixAt(i, this.o.matrix); } this.bugs.instanceMatrix.needsUpdate = true; }
  }
  private c = new THREE.Color();
  help(st: Step) { if (st === 'l_look' || st === 'l_walk') this.bright = 12; }
  locked() { return this.peek > 0; }
  step(): Step { const s = this.P.s; return s.leg >= 3 ? 'l_out' : this.lit ? 'l_wait' : this.atLamp() ? 'l_lamp' : this.atFork() ? 'l_look' : 'l_walk'; }
  target(st: Step): XZ | null { return st === 'l_lamp' ? this.lampAt(this.leg) : st === 'l_out' ? [0, 82] : null; }
  task(st: Step): Task {
    const n = this.P.s.leg, L: [number, number, string] = [Math.min(3, n + (this.lit ? 1 : 0)), 3, '路灯']; if (st === 'l_wait') return { title: '等大家跟上来', tip: '站在路灯旁等一等', n: [this.came, 7, '到了'] }; if (st === 'l_lamp') return { title: '佑佑来带路', tip: '点亮路灯，按 [E]', n: L };
    if (st === 'l_look') return { title: '走哪一边？', tip: this.wind ? '风停了，再按 [Q] 看小苗' : '举起小苗看看，按 [Q]', n: L }; return st === 'l_out' ? { title: '佑佑来带路', tip: '沿着小路往前走', n: L } : { title: '佑佑来带路', tip: '叶子往哪边歪，就往哪边走', n: L };
  }
  keys(k: [string, string][]) { if (this.P.s.leg < 3 && !this.lit) k.push(['Q', '看小苗']); if (this.atLamp()) k.push(['E', '点灯']); }
  dispose() { this.sparks.dispose(); this.bugs.dispose(); }
}
