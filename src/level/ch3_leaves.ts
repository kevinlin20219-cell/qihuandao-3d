// S4：分队救援。岸上压泵 → 浮叶按顺序一起一沉 → 甲寻拉着甲溯走两段、每段扣住止回扣 → 码头上兄弟俩一起修连接扣。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { LAKE, SHORE, type Ch3Play } from './chapter3_play';
import { BOARD, CATCH, HATCH, LATCH_Z, LEAF_R, LEAF_X, LEAF_Z, PLAT, PUMP, PUMP_ST, type XZ } from './ch3_layout';
import type { Part, Step } from './ch3_state';

const T = 6, STEP = 0.8, UP = 3.5, UP_EASY = 4.8; // 一轮 6 秒；后一片比前一片晚 0.8 秒；每片浮起 3.5 秒（放宽后 4.8 秒）
interface Leaf { m: THREE.Mesh; mat: THREE.MeshStandardMaterial; col: RAPIER.Collider; seg: number; i: number; y: number; left: number }
export class Leaves implements Part {
  stages: Part['stages'] = ['leaf', 'latch'];
  leaves: Leaf[] = []; private clock = 0; private pumpT = 0; private eye = false; private reach = 0; hooks: THREE.Mesh[]; arm: THREE.Mesh; planks: THREE.Mesh[] = []; private fix = 0; private boardHeld = false;
  constructor(private P: Ch3Play) {
    const geo = P.track(new THREE.CylinderGeometry(LEAF_R, LEAF_R * 0.9, 0.16, 20));
    LEAF_Z.forEach((zs, seg) => zs.forEach((z, i) => { const mat = P.std(0x5f9a5a, 0x1a3a1a) as THREE.MeshStandardMaterial, m = new THREE.Mesh(geo, mat); m.position.set(LEAF_X, -1, z); m.receiveShadow = true; P.root.add(m);
      this.leaves.push({ m, mat, col: P.col(LEAF_X, -1, z, LEAF_R * 2, 0.16, 1.7), seg, i, y: -1, left: 0 }); }));
    this.hooks = CATCH.map(([x, z]) => { P.box(x, 0.45, z, 0.14, 0.9, 0.14, 0x6b7378); return P.box(x, 0.95, z, 0.5, 0.12, 0.12, 0xd8a03a, 0x704a10); });
    this.arm = P.box(PUMP[0], 1.12, PUMP[1], 3.3, 0.1, 0.1, 0xd8a03a, 0x40300a);
    for (let i = 0; i < 4; i++) this.planks.push(P.box(-21.0 + i * 0.66, 0.1, LATCH_Z - 0.4, 0.55, 0.1, 1.2, 0x8a6a48));
    P.box(HATCH[0], 0.04, HATCH[1], 0.8, 0.06, 0.8, 0x1c1410); P.box(BOARD[0] - 0.3, 0.6, BOARD[1] + 0.5, 0.3, 1.2, 0.12, 0xb98f5a, 0x40300a);
  }
  restore() {
    const P = this.P, st = P.s.stage; if (st === 'lantern' || st === 'meet') return;
    this.reach = P.s.segs; if (st === 'leaf' || st === 'latch') { P.place('oudi', [-10, 22], 0); SHORE.forEach((id, i) => P.place(id, [-11 + i * 1.2, 21], Math.PI)); LAKE.forEach((id, i) => P.place(id, [LEAF_X + i * 0.8, PLAT[P.s.segs][1] + 0.3], 0)); }
    if (st === 'leaf') this.begin(true); else if (st === 'latch') P.setTeam('lake'); else { P.sh.gates.latch.setOpen(true); this.settle(); }
  }
  private settle() { this.planks.forEach((p) => { p.position.y = 0.06; p.rotation.set(0, 0, 0); }); }
  begin(quiet = false) {
    const P = this.P; P.setSquad([...SHORE, 'oudi'], P.g.active); if (quiet) return;
    P.then('jiaxun', '喂——！我们在这儿！叶子一沉一浮的，过不去！', 3); P.then('hanhan', '甲寻他们在对面。我们压泵，他们看准了再走。', 3); P.then('hanhan', '按 G 可以换到湖心那边。', 2.2);
  }
  // ---------- 水泵 ----------
  private pumpers() { return [...this.P.posts.keys()].filter((id) => SHORE.includes(id) || id === 'oudi'); }
  /** 现在是谁在压、还能压几秒；没人压就是 null */
  private shift(): { who: CharId; frac: number } | null {
    const ps = this.pumpers().filter((id) => this.P.dist(this.P.posts.get(id)!.at, this.P.g.actors[id]) < 0.8); if (!ps.length) return null;
    ps.sort((a) => (a === 'tangtuan' ? -1 : 1)); const len = ps.map((id) => (id === 'tangtuan' ? 8 : 4)); const rest = ps.length > 1 ? 0 : 4; let t = this.pumpT % (len.reduce((a, b) => a + b, 0) + rest);
    for (let i = 0; i < ps.length; i++) { if (t < len[i]) return { who: ps[i], frac: 1 - t / len[i] }; t -= len[i]; } return null;
  }
  private pumpE() {
    const P = this.P, w = P.g.active;
    if (P.posts.has(w)) { P.unpost(w); P.now(w, '我歇一会儿。', 1.4); return true; }
    const ps = this.pumpers(); if (ps.length >= 2) { P.now(w, '已经有两个人在压了。', 1.8); return true; }
    const free = PUMP_ST.filter((p) => ![...P.posts.values()].some((q) => q.at === p)).sort((a, b) => P.dist(a) - P.dist(b))[0]; // 站到离自己近的那一头
    P.post(w, { at: free, pose: 'push', look: PUMP, inter: 'pump' }); P.progress();
    P.now(w, w === 'tangtuan' ? '我来压！一口气能压 8 秒。' : '我也来！不过我一次只能压 4 秒。', 2.4);
    if (ps.length === 0) P.then('hanhan', w === 'tangtuan' ? '汤团也要歇气，再来一个人接着压。' : '一个人压不久，再来一个人轮着压。', 2.6); else P.then('hanhan', '两个人轮着压，叶子就一直有劲。按 G 换到湖心！', 2.8);
    return true;
  }
  // ---------- 浮叶 ----------
  private leafUp(L: Leaf, on: boolean) { if (L.seg < this.P.s.segs) return { up: true, left: 99 }; if (!on) return { up: false, left: 0 }; const u = this.P.s.relaxed ? UP_EASY : UP, p = (((this.clock - L.i * STEP) % T) + T) % T; return { up: p < u, left: u - p }; }
  /** 自动测试用：现在上这一段的第一片，来不来得及 */
  goodStart() { const L = this.leaves.find((x) => x.seg === this.P.s.segs && x.i === 0); return !!L && L.y > -0.05 && L.left > 2.4; }
  handInHand() { const P = this.P; return P.s.stage === 'leaf' && P.team === 'lake' && P.g.active === 'jiaxun'; }
  /** 甲寻拉着弟弟：甲溯跟在身后 0.8 米，踩哥哥踩过的地方 */
  pull(dt: number) {
    const P = this.P, g = P.g, a = g.actors.jiashuo, lp = g.leader.pos, C = g.crumbs; if (!C.length || C[C.length - 1].distanceTo(lp) > 0.12) { C.push(lp.clone()); if (C.length > 60) C.shift(); }
    let acc = 0, to = lp, prev = lp; for (let k = C.length - 1; k >= 0; k--) { acc += C[k].distanceTo(prev); prev = C[k]; to = C[k]; if (acc > 0.8) break; }
    const d = to.clone().sub(a.pos); d.y = 0; const L = d.length(), v = L > 0.06 ? d.normalize().multiplyScalar(Math.min(6, L * 9)) : d.set(0, 0, 0); // 直接摆位：手拉着手，不会自己掉下去
    a.pose = 'idle'; if (acc > 0.8 && L > 0.06) { a.teleport(new THREE.Vector3(a.pos.x + v.x * dt, lp.y, a.pos.z + v.z * dt), Math.atan2(v.x, v.z)); a.vel.copy(v); } else a.vel.set(0, 0, 0);
  }
  wet() {
    const P = this.P, s = P.s; P.sfx('splash'); if (s.stage !== 'leaf' || P.team !== 'lake') { P.now('hanhan', '小心水！先回到岸上。', 2.2); return; }
    if (!this.pumpers().length) { P.now('jiaxun', '叶子都沉在水里……要岸上有人压泵才行（按 G 换过去）。', 2.8); return; } // 没人压泵不算失败
    s.fails++; if (s.fails >= 3 && !s.relaxed) { s.relaxed = true; P.now('tangtuan', '我再使点劲，让叶子多浮一会儿！', 2.6); } else P.now('jiaxun', s.fails % 2 ? '只是湿了脚。等第一片刚浮起来，马上走！' : '再来！跟着浮起来的顺序走，别停。', 2.6); P.save();
  }
  safe(a: Actor): XZ | null { const id = a.def.id; if (LAKE.includes(id)) return this.P.s.stage === 'latch' ? PLAT[2] : PLAT[Math.min(this.reach, 2)]; return [-10, 22]; }
  wetY(a: Actor) { return LAKE.includes(a.def.id) ? -0.42 : null; }
  update(dt: number) {
    const P = this.P, s = P.s; if (s.stage === 'leaf') { this.clock += dt; if (this.pumpers().length) this.pumpT += dt; }
    if (s.stage === 'leaf') {
      const z = P.local(P.g.actors.jiaxun).z; if (z > -1.9 && P.local(P.g.actors.jiaxun).y > -0.1) this.reach = Math.max(this.reach, 1); if (z > 9.1) this.reach = 2;
      const S = this.shift(); for (const id of this.pumpers()) P.posts.get(id)!.inter = S && S.who !== id ? null : 'pump'; { const ps = this.pumpers(); P.bar(S ? `${CHARS[S.who].name}在压水` : ps.length ? (ps.some((id) => P.g.actors[id].holding) ? '歇一口气，马上接着压' : '正往水泵走') : null, S?.frac ?? 0, S?.who ?? ps[0] ?? null); }
    } else if (s.stage === 'latch') {
      const near = P.dist(HATCH) < 1, on = near && P.g.active === 'jiashuo' && P.g.input.down('KeyE');
      if (this.boardHeld && P.g.active === 'jiashuo' && P.dist(HATCH) < 1.2) P.direct([-21.15, 1.5, 14.0], [-19.75, .40, 11.15]); // 绕到前面看：扣子、甲溯的手、甲寻按着板子
      if (on && this.boardHeld) { P.g.actors.jiashuo.faceTo(P.W(-19.38, 12.2)); if (Math.floor(this.fix / 0.42) !== Math.floor((this.fix + dt) / 0.42)) P.sfx('ratchet'); this.fix += dt; P.bar('甲溯在修扣子', this.fix / 3, 'jiashuo', 'E'); if (this.fix >= 3) this.fixed(); } else { if (this.fix > 0) this.fix = Math.max(0, this.fix - dt * 0.5); P.bar(this.fix > 0 ? '按住，继续修' : null, this.fix / 3, 'jiashuo', 'E', true); }
      this.boardHeld = P.posts.has('jiaxun') && P.dist(BOARD, P.g.actors.jiaxun) < 0.9;
    }
  }
  private fixed() {
    const P = this.P; P.bar(null, 0); P.sfx('fix'); P.sh.gates.latch.setOpen(true); this.settle(); for (const id of [...P.posts.keys()]) P.unpost(id); P.team = 'shore';
    P.now('jiashuo', '修好啦！哥哥你看！', 2.2); P.then('jiaxun', '……动作还挺快。手给我，别掉下去。', 2.8); P.then('hanhan', '太好了，大家都到齐了！', 2.2); P.goto('seat'); P.boat.begin();
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active;
    if (s.stage === 'latch') {
      const b = P.dist(BOARD), h = P.dist(HATCH); if (Math.min(b, h) > 1.2) return false;
      if (b < h) { if (w !== 'jiaxun') { P.now('jiashuo', '我力气小，推不动这块板子……', 2); P.err(); return true; } P.post('jiaxun', { at: [BOARD[0], BOARD[1] + .22], pose: 'hold', look: [BOARD[0] + .3, BOARD[1] + 2], inter: 'brace_plank' }); /* 蹲下来两手按住晃动的板子 */ P.sfx('creak'); P.now('jiaxun', '我顶住了。真麻烦……你快点修，小心手。', 2.6); P.progress(); return true; }
      if (w !== 'jiashuo') { P.now('jiaxun', '洞太小，我钻不进去……这个要让甲溯来。', 2.4); P.err(); return true; }
      if (!this.boardHeld) { P.now('jiashuo', '板子一直晃，我不敢钻……哥哥帮我顶住！', 2.4); P.err(); } else P.then('jiashuo', '我钻进来了！按住 E 不要松哦。', 2, 'crawl_fix'); return true;
    }
    if (P.team === 'shore' && P.dist(PUMP) < 2.8) return this.pumpE();
    if (P.team === 'lake') for (let k = 0; k < 2; k++) if (P.dist(CATCH[k]) < 1.7 && s.segs === k) {
      s.segs = k + 1; P.sfx('hook'); s.fails = 0; s.relaxed = false; this.reach = k + 1; P.save(); P.progress(); P.bar(null, 0); P.now('jiaxun', k === 0 ? '扣住了！这一段不会再沉了。' : '过来了！……别松手，前面的板子是坏的。', 2.6);
      if (k === 1) { P.goto('latch'); P.then('jiashuo', '我看见了，下面有个扣子松开了！', 2.4); } return true;
    }
    return false;
  }
  q() { const P = this.P; if (P.g.active !== 'jiaxun') return false; if (P.s.stage !== 'leaf') return false; this.eye = !this.eye; P.sfx(this.eye ? 'eye' : 'tick'); P.progress(); P.now('jiaxun', this.eye ? '看出来了！从第一片开始，一片接一片往前浮。绿的能踩，黄的快沉了。' : '先收起来。', this.eye ? 3.2 : 1.2); return true; }
  g() { const P = this.P; if (P.s.stage !== 'leaf') { P.now(P.g.active, '先把码头修好，大家就能会合了。', 1.8); return true; } if (P.team === 'lake' && P.local().z < 9 && P.local().y < -0.02) return true; P.setTeam(P.team === 'shore' ? 'lake' : 'shore'); P.now(P.g.active, P.team === 'lake' ? '甲溯，拉住我的手，别乱跑。' : '回到岸上这边。', 1.8); return true; }
  anim(dt: number, t: number) {
    const s = this.P.s, on = s.stage === 'leaf' && !!this.shift(), all = !['lantern', 'meet', 'leaf'].includes(s.stage), O = this.P.sh.world(0, 0, 0);
    for (const L of this.leaves) {
      const u = all ? { up: true, left: 99 } : this.leafUp(L, on), y0 = L.y; L.left = u.left; L.y += Math.max(-dt * 2, Math.min(dt * 2.4, (u.up ? 0.02 : -0.95) - L.y)); if (!all && y0 < -0.3 && L.y >= -0.3 && L.seg === s.segs) this.P.sfx('leafup', { at: [L.m.position.x, L.m.position.z], n: L.i + 1, vol: 0.55 });
      const y = L.y - 0.08; if (Math.abs(L.m.position.y - y) > 1e-4) { L.m.position.y = y; L.col.setTranslation({ x: O.x + L.m.position.x, y, z: O.z + L.m.position.z }); }
      const locked = u.left > 50; L.mat.emissive.setHex(locked ? 0x2a6a4a : this.eye && u.up ? (u.left > 1.1 ? 0x4ac86a : 0xd8a020) : 0x1a3a1a); L.mat.emissiveIntensity = locked || (this.eye && u.up) ? 0.8 : 0.5;
    }
    this.hooks.forEach((h, k) => { h.rotation.y = s.segs > k || all ? Math.PI / 2 : Math.sin(t * 2) * 0.1; }); { const a = on ? Math.sin(t * 5) * 0.16 : 0; if (on && a * this.arm.rotation.z < 0) this.P.sfx('pump', { at: PUMP, vol: 0.7 }); this.arm.rotation.z = a; }
    if (!all || s.stage === 'latch') this.planks.forEach((p, i) => { const k = this.boardHeld ? 0.15 : 1; p.position.y = 0.06 + Math.sin(t * 3 + i * 1.7) * 0.08 * k; p.rotation.z = Math.sin(t * 2.3 + i) * 0.14 * k; });
  }
  step(): Step {
    const P = this.P, s = P.s; if (s.stage === 'latch') return this.boardHeld || P.posts.has('jiaxun') ? 'latch' : 'board';
    if (!this.pumpers().length) return 'pump'; const j = P.g.actors.jiaxun; if (s.segs < 2 && P.dist(CATCH[s.segs], j) < 2.4) return 'catch'; return this.eye ? 'leaves' : 'eye';
  }
  target(st: Step): XZ | null { return st === 'pump' ? PUMP : st === 'catch' ? CATCH[Math.min(1, this.P.s.segs)] : st === 'board' ? BOARD : st === 'latch' ? HATCH : [LEAF_X, LEAF_Z[Math.min(1, this.P.s.segs)][0]]; }
  task(st: Step): Task {
    const P = this.P, s = P.s, ps = this.pumpers(), lake = P.team === 'lake', n: Task['n'] = [s.segs, 2, '叶子路'];
    const side: Task['side'] = lake ? { at: '岸上', who: ps, text: ps.length ? '在压水' : '没有人压水' } : { at: '湖心', who: ['jiaxun', 'jiashuo'], text: '等叶子浮起来' };
    const two: Task['list'] = [{ done: this.boardHeld || P.posts.has('jiaxun'), who: 'jiaxun', text: '甲寻顶住板子' }, { done: false, who: 'jiashuo', text: '甲溯修好扣子' }];
    return ({ pump: { title: '让叶子浮起来', tip: lake ? '按 [G] 换到岸上' : P.next('tangtuan', '走到水泵旁，按 [E] 压水'), n, side }, eye: { title: '叶子按什么顺序浮？', tip: P.next('jiaxun', '按 [Q] 打开游戏眼'), n, side }, leaves: { title: '踩着叶子过湖', tip: P.next('jiaxun', '第一片浮起来，就一直往前走'), n, side },
      catch: { title: '扣住叶子', tip: P.next('jiaxun', '走到黄色钩子旁，按 [E]'), n, side }, board: { title: '修好码头', list: two, tip: P.next('jiaxun', '走到晃动的板子旁，按 [E]') }, latch: { title: '修好码头', list: two, tip: P.next('jiashuo', '走到板子下的洞口，按住 [E]') } } as Partial<Record<Step, Task>>)[st] ?? { title: '踩着叶子过湖' };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s, w = P.g.active;
    if (s.stage === 'latch') { const b = P.dist(BOARD), h = P.dist(HATCH); if (Math.min(b, h) < 1.2) k.push(['E', b < h ? (w === 'jiaxun' ? '顶住板子' : '看看板子') : w === 'jiashuo' ? '修扣子（按住）' : '看看洞口']); return; }
    k.push(['G', P.team === 'shore' ? '换到湖心' : '换到岸上']); if (w === 'jiaxun') k.push(['Q', this.eye ? '收起游戏眼' : '游戏眼']);
    if (P.team === 'shore' ? P.dist(PUMP) < 2.8 : s.segs < 2 && P.dist(CATCH[s.segs]) < 1.7) k.push(['E', P.team === 'lake' ? '扣住叶子' : P.posts.has(w) ? '歇一会儿' : '压水']);
  }
}
