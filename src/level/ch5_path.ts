// Y8：花湖上的三段花瓣路。琴声一响，花瓣聚成路（12 秒），停 3 秒就散开；散之前两秒变黄。走完的一段，两岸树根伸过来搭成桥，永远固定。
// 小岛一：派派找反光、捡三块镜片、放回木框、转镜子把光照到对面的灯笼，欧弟踢开灯笼盖。没走完琴声就停了，花瓣像小船一样把人漂回刚才的岸边。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { ISLES, LAKE, LAMPS, MIRROR, onRoad, ROADS, roomsAt, SHARDS, type RoomId, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';

const BANK: XZ[] = [[2.2, -22.3], [10, -33.8], [-8, -46.6]], NEXT: RoomId[] = ['isle1', 'isle2', 'tree'];
/** 镜子能朝的四个方向（照到哪里），第 2 个是对面的灯笼 */
const AIMS: XZ[] = [[21, -44], [6, -58], LAMPS[2], [-14, -30]], RIGHT = 2;
export class Path implements Part {
  stages: Part['stages'] = ['path1', 'mirror', 'path2', 'path3']; private gather = 0; private lamps: { m: THREE.MeshStandardMaterial; lid: THREE.Mesh | null; k: number }[]; private shards: THREE.Mesh[]; private frame: THREE.Group; private glass: THREE.Mesh[]; private beamA: THREE.Mesh; private beamB: THREE.Mesh; private aim = 0; private kicking = false; private told = ''; /** 已经给孩子看过的那条路 */ private shown = -1;
  constructor(private P: Ch5Play) {
    this.lamps = LAMPS.map(([x, z], i) => { const g = new THREE.Group(); g.position.set(x, 0, z); P.root.add(g); P.box(0, 0.5, 0, 0.14, 1, 0.14, 0x6b4a34, 0, g); const m = P.std(0xfff3d8, 0xffb648, 0) as THREE.MeshStandardMaterial; P.mesh(new THREE.CylinderGeometry(0.26, 0.2, 0.44, 6), m, 0, 1.22, 0, g); P.mesh(new THREE.ConeGeometry(0.36, 0.2, 6), P.std(0x5e6f78), 0, 1.54, 0, g); P.col(x, 0.8, z, 0.3, 1.6, 0.3); P.merge(g); return { m, lid: i === 2 ? P.mesh(new THREE.BoxGeometry(0.62, 0.62, 0.62), P.std(0x4f8a3f), 0, 1.24, 0, g) : null, k: 0 }; });
    const sg = new THREE.OctahedronGeometry(0.2, 0); this.shards = SHARDS.map(([x, z], i) => { const o = P.mesh(sg, P.std(0xd6f4fa, 0x9fe8f6, 0.9), x, 0.22, z); o.scale.set(1.2, 0.35, 0.8); o.rotation.y = i * 2; return o; });
    this.frame = new THREE.Group(); this.frame.position.set(MIRROR[0], 0, MIRROR[1]); P.root.add(this.frame); P.box(0, 0.45, 0, 0.14, 0.9, 0.14, 0x7a5a45, 0, this.frame); const head = new THREE.Group(); head.name = 'head'; head.position.y = 1.35; this.frame.add(head); for (const [x, y, w, h] of [[0, 0.5, 1.1, 0.12], [0, -0.5, 1.1, 0.12], [-0.5, 0, 0.12, 1], [0.5, 0, 0.12, 1]]) P.box(x, y, 0, w, h, 0.12, 0x8a5a38, 0, head);
    this.glass = [[-0.2, 0.16, 0.44, 0.5], [0.22, 0.12, 0.4, 0.56], [0, -0.24, 0.8, 0.34]].map(([x, y, w, h]) => P.mesh(new THREE.BoxGeometry(w, h, 0.03), P.std(0xd6f4fa, 0x8fdcee, 0.6), x, y, 0, head)); P.merge(head); P.merge(this.frame, head); P.col(MIRROR[0], 0.8, MIRROR[1], 0.5, 1.6, 0.4);
    const bm = () => { const g = new THREE.CylinderGeometry(0.09, 0.16, 1, 8, 1, true); g.translate(0, 0.5, 0); g.rotateX(Math.PI / 2); const o = P.mesh(g, P.track(new THREE.MeshBasicMaterial({ color: 0xffe28a, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide })), 0, 0, 0); o.visible = false; return o; }; this.beamA = bm(); this.beamB = bm();
  }
  /** 现在这一段是哪条路；拼镜子的时候没有 */
  private get k() { const st = this.P.s.stage; return st === 'path1' ? 0 : st === 'path2' ? 1 : st === 'path3' ? 2 : -1; }
  restore() { const s = this.P.s; this.aim = s.mirror === 2 ? RIGHT : 0; this.gather = 0; for (let k = 0; k < 3; k++) if (k >= s.roads) { this.P.sh.road(k, 'none'); this.P.sh.petals(k, 0, false); } }
  // ---------- 掉进湖里 ----------
  inLake(id: CharId) { const p = this.P.local(this.P.g.actors[id]); return p.x > LAKE[0] - 1 && p.x < LAKE[1] + 1 && p.z > LAKE[2] - 0.3 && p.z < LAKE[3] + 0.6; }
  private drift() {
    const P = this.P, k = Math.max(0, this.k >= 0 ? this.k : Math.min(2, P.s.roads)); let wet = 0;
    P.g.squad.forEach((id, i) => { if (P.isFlying(id) || !this.inLake(id) || P.local(P.g.actors[id]).y > -0.24) return; const b = BANK[k]; P.float(id, [b[0] + (i % 2 ? 0.7 : -0.6), b[1] + (i > 1 ? 0.6 : 0)], 1.7, 0.45, undefined, 'idle'); if (id === P.g.active) wet = 2; else wet ||= 1; });
    if (wet) { P.snd.splash(); if (wet === 2) { P.err(); P.now(P.g.active, '花瓣像小船一样，把我送回来了！', 2.2); P.then('hanhan', '等琴声再响，一口气走过去！', 2.2, 'again' + k); } }
  }
  // ---------- 每一帧 ----------
  update(dt: number) {
    const P = this.P, s = P.s, k = this.k, st = s.stage; if (st !== this.told) { this.told = st; this.greet(st); } if (k < 0 || P.sh.roadState(k) === 'root') return;
    const on = P.harp.on && !P.harp.covered, warn = on && P.harp.left < 2.1; this.gather = Math.max(0, Math.min(1, this.gather + (on ? dt * 1.15 : -dt * 2.4))); if (on && this.gather > 0.5 && this.shown !== k && P.dist(ROADS[k].a) < 7 && P.g.active !== 'beibei' && !P.busy) { this.shown = k; const { a, b } = ROADS[k]; P.turn(Math.atan2(a[0] - b[0], a[1] - b[1])); P.fx.ring(a[0], a[1], 0, { k: 1.6 }); } P.sh.petals(k, this.gather, warn); if (this.gather > 0.6) P.sh.road(k, 'petal'); else if (this.gather < 0.3) P.sh.road(k, 'none');
    const p = P.local(), q = onRoad(k, p.x, p.z), here = P.sh.roadState(k) === 'petal' && q.off < 1.4 && q.u > 0; if (on && !P.quietBar && P.g.active !== 'beibei') P.bar(warn ? '快停了！' : '北北在弹琴，花瓣聚成路', P.harp.left / 12, 'beibei'); else if (!P.quietBar) P.bar(P.manned('beibei') ? '北北歇一口气……' : null, 0, 'beibei');
    if (k === 1 && here && q.u > 0.48 && !P.busy) { this.drown(); return; }
    if (here && (q.u > 0.975 || roomsAt(p.x, p.z, 0).includes(NEXT[k])) && p.y > -0.2) this.fix(k);
  }
  private greet(st: string) { const P = this.P; if (st === 'path1') { P.then('paipai', '花瓣聚起来就走，变黄了就快上岸！', 2.8, 'p1'); P.then('oudi', '琴声停了就安静地等。Silence！', 2.6, 'p1b'); } }
  /** 走完一段：树根伸过来，永远固定 */
  private fix(k: number) {
    const P = this.P, s = P.s; s.roads = k + 1; P.sh.road(k, 'root'); P.sh.petals(k, 1, false); P.bar(null); this.gather = 0; const b = ROADS[k].b; P.fx.ring(b[0], b[1], 1, { k: 1.5 }); P.snd.good(); P.g.ui.clearLines();
    if (k === 0) { P.goto('mirror'); P.now('oudi', '树根伸过来了！这一段再也不会散啦！', 2.6); P.talk([['paipai', '这盏灯笼的光，到这里就断了……镜子碎了。', 3]]); }
    if (k === 1) P.goto('drum'); if (k === 2) { P.goto('chorus'); P.tree.arrive(); }
  }
  /** 第二段走到一半：前面的咚咚声盖住琴声，花瓣散开，把人漂到小岛二（剧情，不用重来） */
  private drown() {
    const P = this.P, s = P.s, big = P.isle.big; P.harp.covered = true; big.mode = 'thump'; P.bar(null); P.g.ui.clearLines(); P.now(null, '（咚！咚！咚！）', 1.4); P.snd.drum({ at: big.at });
    P.play([[0.7, () => { P.sh.petals(1, 0.25, false); this.gather = 0; P.now('hanhan', '鼓声把琴声盖住了！', 1.8); }], [1.2, () => { P.snd.splash(); P.fx.gust([-0.6, -0.8], 1.2); P.g.squad.forEach((id, i) => { if (id === 'beibei') return; P.float(id, [-6.4 - (i % 3) * 0.9, -44.4 - (i % 2) * 0.8], 2.2, 0.5, undefined, 'idle'); }); }],
      [3.7, () => { s.roads = 2; P.sh.road(1, 'root'); P.sh.petals(1, 1, false); P.goto('drum'); P.now('oudi', '呼……漂到岸边了！', 1.6); P.talk([['paipai', '好大一只噪音兽！它一直在拍肚皮……', 2.6], ['hanhan', '它停不下来，眼圈都黑了。', 2.4]]); }]]);
  }
  // ---------- 小岛一：镜子 ----------
  private get near() { return this.P.dist(MIRROR) < 2; }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (P.harp.resume()) return true; if (s.stage !== 'mirror') return false;
    const i = SHARDS.findIndex((q, k) => s.spied && !s.shards.includes(k) && P.dist(q) < 1.3); if (i >= 0) { P.g.leader.pickUp(this.shards[i]); s.shards.push(i); P.save(); P.progress(); P.bag(); P.snd.glint({ at: SHARDS[i] }); P.fx.ring(SHARDS[i][0], SHARDS[i][1], 2, { color: 0xbfeaf2 }); P.now(w, s.shards.length < 3 ? '捡到一块镜子！' : '三块都找到了！', 1.6); return true; }
    if (!this.near) return false;
    if (s.mirror === 0) { if (s.shards.length < 3) { P.now(w, s.spied ? `还差${['', '一', '两', '三'][3 - s.shards.length]}块碎片。` : '木框空了，镜子掉到哪里去了？', 2); P.err(); return true; } s.mirror = 1; P.save(); P.progress(); P.bag(); P.snd.glint({ at: MIRROR }); P.now(w, '拼好了！光照过来啦！', 2); P.then('hanhan', '转一转镜子，让光照到对面的灯笼！', 2.8); return true; }
    if (s.mirror === 1) { this.aim = (this.aim + 1) % AIMS.length; P.snd.mute(); if (this.aim === RIGHT) { s.mirror = 2; P.save(); P.progress(); P.snd.good(); P.now(w, '照到对面的灯笼了！', 1.8); P.then('oudi', '可是灯笼盖着盖子……看我的！', 2.4); } else P.now(w, ['照到水里去了。', '照到远处的大树了。', '', '照回来啦，不是这边。'][this.aim], 1.6); return true; }
    if (!s.lantern) { P.now(w, '光照对了。灯笼的盖子还没打开。', 2); return true; } return false;
  }
  q() {
    const P = this.P, s = P.s, w = P.g.active; if (s.stage !== 'mirror') return false; const on = Math.hypot(P.local().x - ISLES[0].at[0], P.local().z - ISLES[0].at[1]) < 4.2; if (!on) return false;
    if (w === 'paipai' && !s.spied) { s.spied = true; P.save(); P.progress(); P.g.leader.playOnce?.('observe'); P.snd.glint({}); SHARDS.forEach(([x, z]) => P.fx.ring(x, z, 2, { color: 0xbfeaf2, k: 0.7 })); P.now('paipai', '我看见了！有三个地方在反光！', 2.4); return true; }
    if (w === 'oudi') { if (s.mirror < 2) { P.now('oudi', '光还没照到灯笼上，先把镜子弄好。', 2.2); return true; } if (this.kicking || P.ball.busy) return true; this.kicking = true; const L = LAMPS[2], f = P.local(P.g.actors.oudi); P.ball.foot(); P.g.leader.faceTo(P.W(L[0], L[1])); P.snd.kick(); P.now('oudi', '看我的！', 1.2); P.ball.kick(new THREE.Vector3(L[0], 1.3, L[1]), 1.15, 3.2, () => { this.kicking = false; s.lantern = true; P.snd.drum({ at: L, vol: 0.6 }, false); P.snd.good(); P.fx.ring(L[0], L[1], 1, { k: 1.3 }); P.ball.kick(new THREE.Vector3(f.x, 0.17, f.z), 1.1, 3, () => P.ball.foot()); P.goto('path2'); P.now('oudi', '盖子开啦！灯笼亮了！', 2); P.then('paipai', '花瓣往那边聚了，走！', 2); }); return true; }
    return false;
  }
  private aimBeam(o: THREE.Mesh, a: XZ, b: XZ, on: boolean, y0 = 1.25, y1 = 1.35) { o.visible = on; if (!on) return; const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz); o.position.set(a[0], y0, a[1]); o.scale.set(1, 1, L); o.rotation.set(-Math.atan2(y1 - y0, L), Math.atan2(dx, dz), 0, 'YXZ'); }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s; if (!P.busy) this.drift(); const glow = P.s.sung ? 1 : P.harp.on ? 1 : 0.12, lit = [P.past('play'), s.roads > 0, s.lantern, s.roads > 2]; this.lamps.forEach((l, i) => { l.k += ((lit[i] ? glow : 0) - l.k) * Math.min(1, dt * 3); l.m.emissiveIntensity = l.k * 1.5; if (l.lid) l.lid.visible = !s.lantern; });
    this.shards.forEach((o, i) => { o.visible = s.spied && !s.shards.includes(i) && s.mirror === 0 && P.past('path1'); const k = 1 + Math.max(0, Math.sin(t * 4 + i * 2)) * 0.35; o.scale.set(1.2 * k, 0.35 * k, 0.8 * k); }); this.glass.forEach((g) => { g.visible = s.mirror > 0; });
    const head = this.frame.getObjectByName('head')!, to = AIMS[this.aim], in_ = Math.atan2(LAMPS[0][0] - MIRROR[0], LAMPS[0][1] - MIRROR[1]), out = Math.atan2(to[0] - MIRROR[0], to[1] - MIRROR[1]), want = in_ + Math.atan2(Math.sin(out - in_), Math.cos(out - in_)) / 2; /* 镜面朝着来光和去光的正中间，和真的镜子一样；站在岸上也看得见镜面 */ let d = want - head.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); head.rotation.y += d * Math.min(1, dt * 6);
    const day = s.roads > 0 && !s.sung; this.aimBeam(this.beamA, LAMPS[0], MIRROR, day); this.aimBeam(this.beamB, MIRROR, to, day && s.mirror > 0, 1.35, this.aim === RIGHT ? 1.25 : 0.2);
  }
  step(): Step { const P = this.P, s = P.s; if (!P.posts.has('beibei')) return 'back'; if (s.stage !== 'mirror') return 'road'; return !s.spied ? 'spy' : s.shards.length < 3 && s.mirror === 0 ? 'shards' : s.mirror === 0 ? 'fix' : s.mirror === 1 ? 'turn' : 'lantern'; }
  target(st: Step): XZ | null { const s = this.P.s; return st === 'back' ? [0, 0.3] : st === 'road' ? ROADS[Math.max(0, this.k)].a : st === 'shards' || st === 'spy' ? SHARDS[[0, 1, 2].find((i) => !s.shards.includes(i)) ?? 0] : st === 'lantern' ? LAMPS[2] : MIRROR; }
  task(st: Step): Task {
    const P = this.P, s = P.s, k = this.k, title = '走过花瓣路';
    if (st === 'road') { const on = P.harp.on && this.gather > 0.6, p = P.local(), q = onRoad(Math.max(0, k), p.x, p.z), w = P.g.active; return { title, tip: w === 'beibei' ? P.next('paipai', '') : q.u > 0.02 && q.u < 1 && q.off < 1.6 ? '琴声没停，快走！' : on && P.harp.left > 6 ? '花瓣聚好了，走上去' : '走到花瓣路口，等琴声响', n: [s.roads, 3, '走过'] }; }
    return ({ back: { title: '琴声停了', tip: P.next('beibei', '回到石头琴旁，按 [E]') }, spy: { title: '找镜子碎片', tip: P.next('paipai', '按 [Q] 找反光') }, shards: { title: '找镜子碎片', tip: '走到发亮的碎片旁，按 [E]', n: [s.shards.length, 3, '捡到'] }, fix: { title: '拼好镜子', tip: this.near ? '按 [E]，把碎片放回木框' : '走到空木框旁边' }, turn: { title: '转镜子', tip: this.near ? '按 [E]，让光照到对面的灯笼' : '走到镜子旁边' }, lantern: { title: '打开灯笼盖', tip: P.next('oudi', '按 [Q]，把球踢过去') } } as Partial<Record<Step, Task>>)[st] ?? { title };
  }
  keys(k: [string, string][]) { const P = this.P, s = P.s, w = P.g.active; if (!P.posts.has('beibei') && w === 'beibei' && P.dist([0, 0.3]) < 2.2) k.push(['E', '弹琴']); if (s.stage !== 'mirror') return; if (w === 'paipai' && !s.spied) k.push(['Q', '找反光']); if (w === 'oudi' && s.mirror === 2) k.push(['Q', '踢球']); if (s.spied && SHARDS.some((q, i) => !s.shards.includes(i) && P.dist(q) < 1.3)) k.push(['E', '捡碎片']); else if (this.near && s.shards.length === 3 && s.mirror === 0) k.push(['E', '拼镜子']); else if (this.near && s.mirror === 1) k.push(['E', '转镜子']); }
}
