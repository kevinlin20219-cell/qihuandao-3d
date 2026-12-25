// 第三章支线（用户 2026-12-25 要求加上）：六盏小路灯、四块岛之碎片、湖底沉船、甲寻的限时挑战，外加「坐船来回」（过了湖也能回岸上补支线）。
// 不挡主线：主线走到哪都能做，不做也能通关。比赛进行时主线先停一停（busy）。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Ch3Play } from './chapter3_play';
import { BOAT_E, FERRY_E, FLAG, SHARD_TREE, SHARD_1, SLAMPS, STARS, WRECK, WATER_Y, type XZ } from './ch3_layout';

export interface SideSave { lamps: number[]; shards: number[]; tree: 0 | 1 | 2; seen: string[]; wreck: boolean; best: number | null; races: number }
export const FRESH_SIDE = (): SideSave => ({ lamps: [], shards: [], tree: 0, seen: [], wreck: false, best: null, races: 0 });
const LIMIT = 36, EASY = 48, DOTS = 220;
interface Race { phase: 'look' | 'count' | 'run'; t: number; beat: number; got: boolean[]; squad: CharId[]; active: CharId; route: number }
interface Shard { o: THREE.Group; at: THREE.Vector3; show: boolean; fall: number }

export class Side {
  race: Race | null = null; private shards: Shard[] = []; private stars: THREE.Group[] = []; private glows: THREE.Mesh[] = []; private line: THREE.InstancedMesh; private near = 0; private stand: THREE.Mesh[] = []; ferryT = 0;
  /** 船停在湖岸这边（过湖以后又坐船回来） */
  ashore = false;
  constructor(private P: Ch3Play) {
    const crystal = P.track(new THREE.OctahedronGeometry(0.2, 0)), cm = P.track(new THREE.MeshStandardMaterial({ color: 0x9ff0e0, emissive: 0x35d0c0, emissiveIntensity: 1.1, roughness: 0.25, metalness: 0.1, flatShading: true })), ring = P.track(new THREE.TorusGeometry(0.36, 0.014, 6, 32)), rm = P.glow(0xffe08a, 0.9);
    const mk = (x: number, y: number, z: number): Shard => { const o = new THREE.Group(), a = new THREE.Mesh(crystal, cm), b = new THREE.Mesh(crystal, cm); a.scale.set(0.8, 1.45, 0.42); b.scale.set(0.4, 0.75, 0.24); b.position.set(0.17, -0.10, 0.04); b.rotation.z = -0.5; const r = new THREE.Mesh(ring, rm); r.rotation.x = 1.25; o.add(a, b, r); o.name = 'ch3_shard'; o.visible = false; P.root.add(o); return { o, at: new THREE.Vector3(x, y, z), show: false, fall: 0 }; };
    const L = SLAMPS[5]; this.shards = [mk(SHARD_1[0], 0.95, SHARD_1[1]), mk(SHARD_TREE[0], SHARD_TREE[2], SHARD_TREE[1]), mk(L[0], 1.0, L[1]), mk(WRECK[0], WATER_Y - 0.35, WRECK[1])];
    // 小路灯：灰盒时是小方块，正式模型由 ch3_art.ts 摆；亮起来的灯芯在这里
    for (const [x, z] of SLAMPS) { P.box(x, 0.35, z, 0.32, 0.7, 0.32, 0x8a8f96); P.col(x, 0.45, z, 0.42, 0.9, 0.42); const g = P.mesh(new THREE.BoxGeometry(0.25, 0.27, 0.25), P.glow(0xffe2a0), x, 0.81, z); g.rotation.y = this.glows.length * 0.7; g.visible = false; g.name = 'ch3_slamp_glow'; this.glows.push(g); }
    // 比赛：起点的小旗、八颗星星、甲寻画的路线
    P.box(FLAG[0], 0.8, FLAG[1], 0.08, 1.6, 0.08, 0x8a6038); this.stand.push(P.box(FLAG[0] + 0.28, 1.35, FLAG[1], 0.5, 0.36, 0.04, 0xe0a83c, 0x5a3a08)); P.col(FLAG[0], 0.8, FLAG[1], 0.2, 1.6, 0.2);
    const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = (i * Math.PI) / 5 + Math.PI / 2, r = i % 2 ? 0.15 : 0.34; sh[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } sh.closePath();
    const sg = P.track(new THREE.ExtrudeGeometry(sh, { depth: 0.09, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 1 })); sg.translate(0, 0, -0.045); const sm = P.track(new THREE.MeshStandardMaterial({ color: 0xffd45a, emissive: 0xffa820, emissiveIntensity: 1.0, roughness: 0.4 }));
    for (const [x, z] of STARS) { const o = new THREE.Group(), m = new THREE.Mesh(sg, sm), q = P.mesh(new THREE.RingGeometry(0.62, 0.78, 32), P.glow(0xffd060, 0.55), 0, -0.95, 0, o); q.rotation.x = -Math.PI / 2; o.add(m); o.position.set(x, 1.0, z); o.visible = false; o.name = 'ch3_star'; P.root.add(o); this.stars.push(o); }
    // 甲寻画的路线：草尖上一串发光的小箭头
    const as = new THREE.Shape(); ([[0, 0.24], [0.17, -0.10], [0.17, -0.22], [0, 0.04], [-0.17, -0.22], [-0.17, -0.10]] as const).forEach(([x, y], i) => as[i ? 'lineTo' : 'moveTo'](x, y)); as.closePath(); const arrow = new THREE.ExtrudeGeometry(as, { depth: 0.05, bevelEnabled: false }); arrow.rotateX(Math.PI / 2 - 0.35); // 尖朝 +z，微微翘起来，从后面看得见
    this.line = new THREE.InstancedMesh(P.track(arrow), P.glow(0xffd873, 0.95), DOTS); this.line.visible = false; this.line.frustumCulled = false; this.line.name = 'ch3_route'; P.root.add(this.line);
  }
  private get s() { return this.P.s.side; }
  /** 比赛或坐船时，主线的按键和触发都先停 */
  get busy() { return !!this.race && this.race.phase !== 'look' || this.ferryT > 0; }
  private once(k: string) { if (this.s.seen.includes(k)) return false; this.s.seen.push(k); this.P.save(); return true; }
  private late() { return ['maze', 'lamps', 'spirit', 'done'].includes(this.P.s.stage); }
  private here(id: CharId) { return this.P.g.squad.includes(id); }

  // ---------- 小路灯 ----------
  private lampNear() { const P = this.P; for (let i = 0; i < SLAMPS.length; i++) if (!this.s.lamps.includes(i) && P.dist(SLAMPS[i]) < 1.6) return i; return -1; }
  private light(i: number) {
    const P = this.P, s = this.s; if (P.s.flies.length < 3) { P.now('paipai', '灯还没亮。等捉到萤火虫，再来点它。', 2.2); return; }
    s.lamps.push(i); P.save(); P.progress(); const n = s.lamps.length; P.sfx('slamp', { at: SLAMPS[i], n }); P.g.ui.toast(`小路灯 ${n} / 6`, 2.4);
    const L: [CharId, string][] = [['paipai', '亮了！小路都看清楚了。'], ['tangtuan', '第二盏。湖边暖和多了。'], ['hanhan', '第三盏！还剩一半。'], ['hanhan', '第四盏。剩下的不在这一边，就在湖对面。'], ['hanhan', '就剩最后一盏啦！'], ['paipai', '六盏全亮了！……你们看，灯旁边有东西在发光！']];
    P.now(...L[n - 1], 2.6); if (n === 6) { const p = SLAMPS[i]; this.shards[2].at.set(p[0] + (p[0] > 0 ? -0.9 : 0.9), 1.0, p[1] + (p[1] < -50 ? 0.9 : -0.4)); s.seen.push('last_' + i); P.save(); }
  }
  // ---------- 碎片 ----------
  private got(k: number) {
    const P = this.P, s = this.s; if (s.shards.includes(k)) return; s.shards.push(k); P.save(); P.sfx('shard', { at: [this.shards[k].at.x, this.shards[k].at.z] }); const n = s.shards.length; P.g.ui.toast(`岛之碎片 ${n} / 4`, 2.6);
    P.then(n === 2 ? 'tangtuan' : 'hanhan', n === 1 ? '是岛之碎片！先收好，以后说不定用得上。' : n === 2 ? '又一块碎片，和刚才那块能拼上！' : n === 3 ? '第三块！拼起来像一片叶子……还缺一个角。' : '四块都齐了！', 3);
  }
  /** 欧弟对着树踢球：够得着就砸下来 */
  private treeOk() { return !this.s.tree && this.here('oudi') && !['lantern', 'meet'].includes(this.P.s.stage); } // 先把水泵的盖子踢开，再说树上的
  private kickTree() {
    const P = this.P, s = this.s, B = P.ball; if (P.g.active !== 'oudi' || !this.treeOk() || B.busy) return false; const d = P.dist([SHARD_TREE[0], SHARD_TREE[1]]); if (d > 12) return false;
    if (d > 9) { P.now('oudi', '太远了，走近一点再踢。', 1.6); return true; }
    const o = P.local(P.g.actors.oudi); P.g.actors.oudi.faceTo(P.W(SHARD_TREE[0], SHARD_TREE[1])); B.pos.set(o.x, 0.17, o.z); P.now('oudi', '走你！', 1);
    B.kick(this.shards[1].at.clone(), 0.7, 1.4, () => { s.tree = 1; this.shards[1].fall = 0.001; P.sfx('leafhit', { at: [SHARD_TREE[0], SHARD_TREE[1]] }); P.save(); B.kick(new THREE.Vector3(o.x, 0.17, o.z), 0.6, 0.8, () => B.foot()); P.now('oudi', '下来啦！', 1.4); });
    return true;
  }
  // ---------- 甲寻的挑战 ----------
  private canRace() { return this.here('jiaxun') && (this.P.s.stage === 'seat' || (this.late() && this.ashore)); }
  private openRace() {
    const P = this.P; if (!this.canRace()) { P.now(P.g.active, '一面小旗子，上面画着星星。等甲寻来了再问问他。', 2.4); return; }
    if (P.g.active !== 'jiaxun') P.sw('jiaxun');
    if (!this.race) { this.race = { phase: 'look', t: 0, beat: 0, got: STARS.map(() => false), squad: P.g.squad.slice(), active: 'jiaxun', route: 0 }; P.sfx('race_open'); P.now('jiaxun', '来比一比？八颗星星，先想好路线，再一口气跑完！', 3); P.then('jiaxun', '准备好了就再按一次 E。按 Q 看我画的路线。', 2.8); return; }
    const R = this.race; this.unview(); R.phase = 'count'; R.t = -0.4; R.beat = 0; R.got.fill(false); P.setSquad(['jiaxun'], 'jiaxun'); P.g.ui.clearLines(); P.place('jiaxun', [FLAG[0] - 0.9, FLAG[1]], Math.PI);
  }
  limit() { return this.s.races >= 3 && this.s.best === null ? EASY : LIMIT; }
  private endRace(win: boolean) {
    const P = this.P, R = this.race!, s = this.s; this.race = null; P.bar(null, 0); P.setSquad(R.squad, 'jiaxun'); if (!win) s.races++;
    if (win) { const first = s.best === null, rec = !first && R.t < s.best!; if (first || rec) s.best = Math.round(R.t * 10) / 10; P.sfx('win'); P.g.actors.jiaxun.playOnce('cheer'); P.now('jiaxun', first ? '八颗全拿到了！我就说我最会看路线。' : rec ? '比上次还快！' : '又拿全了！不过还是上次更快。', 2.8); if (first && this.here('jiashuo')) P.then('jiashuo', '哥哥跑得好快！', 1.8); P.g.ui.toast(`甲寻的挑战：${R.t.toFixed(1)} 秒${first ? '，得到星星徽章' : ''}`, 3.4); }
    else { P.sfx('soft'); P.now('jiaxun', s.races >= 3 && s.best === null ? '我把路线画出来了，时间也放长一点。再来！' : '时间到！没关系，换一条路线再试。', 2.8); }
    P.save(); P.progress();
  }
  /** 从现在的位置出发，把还没拿的星星一颗颗连起来（每次去最近的，再两两交换改短） */
  private plan(): THREE.Vector3[] {
    const P = this.P, p = P.local(P.g.actors.jiaxun), left = STARS.map((q, i) => ({ q, i })).filter((x) => !this.race!.got[x.i]).map((x) => x.q), D = (a: XZ, b: XZ) => Math.hypot(a[0] - b[0], a[1] - b[1]); const out: XZ[] = [[p.x, p.z]];
    while (left.length) { const c = out[out.length - 1]; left.sort((a, b) => D(a, c) - D(b, c)); out.push(left.shift()!); }
    for (let k = 0, ch = true; k < 30 && ch; k++) { ch = false; for (let i = 1; i < out.length - 1; i++) for (let j = i + 1; j < out.length; j++) { const a = out[i - 1], b = out[i], c = out[j], d = out[j + 1], now = D(a, b) + (d ? D(c, d) : 0), alt = D(a, c) + (d ? D(b, d) : 0); if (alt < now - 1e-3) { out.splice(i, j - i + 1, ...out.slice(i, j + 1).reverse()); ch = true; } } }
    return out.map((q) => new THREE.Vector3(q[0], 0.12, q[1]));
  }
  private draw() {
    const pts = this.plan(), m = new THREE.Matrix4(), e = new THREE.Euler(), Q = new THREE.Quaternion(), p = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1); let n = 0, left = 0.9;
    for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], d = a.distanceTo(b); Q.setFromEuler(e.set(0, Math.atan2(b.x - a.x, b.z - a.z), 0)); for (; left < d - 0.5 && n < DOTS; left += 0.95) this.line.setMatrixAt(n++, m.compose(p.set(a.x + (b.x - a.x) * left / d, 0.60, a.z + (b.z - a.z) * left / d), Q, one)); left = 0.9; }
    this.line.count = n; this.line.instanceMatrix.needsUpdate = true; this.race!.route = 6;
  }

  /** 看路线时镜头升高俯看，开跑或走开就放回去 */
  private view: [number, number] | null = null;
  private unview() { const c = this.P.cam; if (this.view && c) { c.dist = this.view[0]; c.pitch = this.view[1]; } this.view = null; }
  // ---------- 坐船来回 ----------
  private ferry() {
    const P = this.P, to = !this.ashore; this.ferryT = 1.3; P.g.ui.fade(true); P.sfx('oar'); P.now('hanhan', to ? '上船，回湖岸那边看看。' : '坐稳了，去灯塔岛。', 1.8);
    const go = () => { this.ashore = to; const ids = P.g.squad, c: XZ = to ? [BOAT_E[0], BOAT_E[1] + 4] : [FERRY_E[0], FERRY_E[1] - 1]; ids.forEach((id, i) => P.place(id, [c[0] + ((i % 3) - 1) * 1.0, c[1] + (to ? 1 : -1) * Math.floor(i / 3) * 1.1], to ? 0 : Math.PI)); P.g.crumbs = []; P.boat.moor(to); P.ball.foot(); P.look(to ? Math.PI : 0); P.g.ui.fade(false); };
    this.move = go;
  }
  private move: (() => void) | null = null;

  /** E：支线的东西离得更近就先处理支线，返回 true 主线就不再管 */
  e(): boolean {
    const P = this.P; if (this.race?.phase === 'run' || this.race?.phase === 'count' || this.ferryT > 0) return true;
    const L = this.lampNear(); if (L >= 0) { this.light(L); return true; }
    if (P.dist(FLAG) < 1.9 && P.s.stage !== 'lantern') { this.openRace(); return true; }
    if (this.late() && !P.boat.riding && !P.maze.inside && P.dist(this.ashore ? BOAT_E : FERRY_E) < 2.2 && !P.posts.size && !P.tower.relay) { if (P.g.active !== 'hanhan') { P.now(P.g.active, '开船的事，要涵涵来安排。', 2.2); return true; } this.ferry(); return true; }
    return false;
  }
  q(): boolean { const R = this.race; if (R && R.phase !== 'count' && this.P.g.active === 'jiaxun') { this.draw(); this.P.sfx('tick'); const c = this.P.cam; if (R.phase === 'look' && c) { this.view ??= [c.dist, c.pitch]; c.dist = 9.5; c.pitch = 0.62; } return true; } return this.kickTree(); }
  keys(k: [string, string][]) {
    const P = this.P, R = this.race; if (R) { k.push(['Q', '看路线']); if (R.phase === 'look') k.push(['E', '开始挑战']); return; }
    if (this.lampNear() >= 0) k.push(['E', '点小路灯']); else if (P.dist(FLAG) < 1.9 && P.s.stage !== 'lantern') k.push(['E', '甲寻的挑战']); else if (this.late() && !P.maze.inside && P.dist(this.ashore ? BOAT_E : FERRY_E) < 2.2) k.push(P.g.active === 'hanhan' ? ['E', this.ashore ? '坐船去灯塔岛' : '坐船回湖岸'] : [String(P.g.squad.indexOf('hanhan') + 1), '换涵涵来开船']);
    if (P.g.active === 'oudi' && this.treeOk() && P.dist([SHARD_TREE[0], SHARD_TREE[1]]) < 11) k.push(['Q', '踢球砸树上的碎片']);
  }
  update(dt: number, t: number) {
    const P = this.P, s = this.s, st = P.s.stage, ui = P.g.ui;
    if (this.ferryT > 0) { const b = this.ferryT; this.ferryT -= dt; if (b > 0.6 && this.ferryT <= 0.6) { this.move?.(); this.move = null; } }
    const R = this.race;
    if (R) {
      if (R.phase === 'look') { if (P.dist(FLAG) > 3.4 && R.route <= 0) { this.race = null; this.unview(); } }
      else if (R.phase === 'count') { R.t += dt; while (R.beat < 3 && R.t >= R.beat * 0.8) { ui.count(['三——', '二——', '跑！'][R.beat], R.beat, 0.8, true); P.sfx(R.beat < 2 ? 'beep' : 'go'); P.shout('jiaxun', ['三', '二', '跑'][R.beat]); R.beat++; } if (R.t > 1.8) { ui.countEnd(); R.phase = 'run'; R.t = 0; if (this.s.races >= 3 && this.s.best === null) this.draw(); } }
      else {
        R.t += dt; const p = P.local(P.g.actors.jiaxun), n0 = R.got.filter(Boolean).length; STARS.forEach((q, i) => { if (!R.got[i] && Math.hypot(p.x - q[0], p.z - q[1]) < 1.25) { R.got[i] = true; P.sfx('star', { n: R.got.filter(Boolean).length }); } });
        const n = R.got.filter(Boolean).length; if (n !== n0 && R.route > 0) { const k = R.route; this.draw(); R.route = k; } P.bar(`星星 ${n} / 8 · 还剩 ${Math.max(0, Math.ceil(this.limit() - R.t))} 秒`, 1 - R.t / this.limit()); if (n === 8) this.endRace(true); else if (R.t >= this.limit()) this.endRace(false);
      }
      if (this.race) R.route -= dt;
    }
    // 走近就捡到的碎片；走近小路灯、那棵树时，伙伴提一句
    if (!P.boat.riding && !P.maze.inside) {
      for (const k of [0, 1, 2]) { const h = this.shards[k]; if (h.show && !s.shards.includes(k) && (k !== 1 || (s.tree === 1 && h.fall >= 1)) && P.dist([h.at.x, h.at.z]) < 1.15) { if (k === 1) s.tree = 2; this.got(k); } }
      if ((this.near -= dt) <= 0 && !ui.busy() && st !== 'lantern') { this.near = 0.4;
        if (!s.lamps.length && SLAMPS.some((q) => P.dist(q) < 4) && this.once('lamp')) { P.then('paipai', '这里有一盏小路灯，没有亮。', 2.2); P.then('hanhan', '提灯里的萤火虫，能分几只给它吗？走过去按 E。', 3); }
        else if (!s.tree && P.dist([SHARD_TREE[0], SHARD_TREE[1]]) < 9 && this.once(this.treeOk() ? 'tree2' : 'tree')) { P.then('paipai', '樱花树上有东西在闪！', 2); if (this.treeOk()) P.then('oudi', '够不着？换我，按 Q 踢球！', 2.2); }
        else if (this.canRace() && P.dist(FLAG) < 6 && s.best === null && this.once('flag')) P.then('jiaxun', '这面小旗子是我插的！要不要来个挑战？', 2.4);
        else if (this.late() && !this.ashore && st !== 'lamps' && (s.lamps.length < 6 || s.shards.length < 3) && P.dist(FERRY_E) < 5 && this.once('ferry')) P.then('hanhan', '小船还在这儿。想回湖岸那边转转，换我到船边按 E。', 3); }
    }
    { // 沉船：第一条大鱼过去以后，它就在正前方；快到第四条时再补一句
      const B = P.boat.riding; if (B?.phase === 'row') { if (!s.wreck && B.k === 1 && B.d > 17) { s.wreck = true; P.save(); P.sfx('deep'); P.then('paipai', '你们看，那边有一条沉船！', 2.2); P.then('jiaxun', '一大群发光的小鱼围着它，船过不去。', 2.6); } else if (s.wreck && B.k === 3 && this.once('wreck2')) P.then('hanhan', '沉船里好像有东西在闪……先记下来，以后再来。', 2.8); } }
    this.anim(dt, t);
  }
  private anim(dt: number, t: number) {
    const s = this.s, inside = this.P.maze.inside; this.glows.forEach((g, i) => { g.visible = s.lamps.includes(i) && !inside; });
    this.shards.forEach((h, k) => {
      h.show = !s.shards.includes(k) && (k === 0 ? this.P.s.stage !== 'lantern' : k === 1 ? true : k === 2 ? s.lamps.length >= 6 : true);
      if (k === 1 && s.tree && !s.shards.includes(1)) { h.fall = Math.min(1, h.fall + dt * 1.4); const f = h.fall; h.at.set(SHARD_TREE[0] + (SHARD_TREE[3] - SHARD_TREE[0]) * f, SHARD_TREE[2] + (0.95 - SHARD_TREE[2]) * f * f, SHARD_TREE[1] + (SHARD_TREE[4] - SHARD_TREE[1]) * f); }
      h.o.visible = h.show && !inside; if (h.o.visible) { h.o.position.set(h.at.x, h.at.y + Math.sin(t * 1.7 + k) * 0.07, h.at.z); h.o.rotation.y = t * 1.1 + k; }
    });
    const R = this.race; this.stars.forEach((o, i) => { o.visible = !!R && !R.got[i]; if (o.visible) { (o.children[1] as THREE.Mesh).rotation.y = (this.P.cam?.yaw ?? 0) + Math.sin(t * 2.2 + i) * 0.45; /* 一直正对着孩子 */ (o.children[1] as THREE.Mesh).position.y = Math.sin(t * 2.4 + i) * 0.08; } }); this.line.visible = !!R && R.route > 0;
  }
  restore() { const s = this.s, m = s.seen.find((x) => x.startsWith('last_')); if (m) { const p = SLAMPS[+m.slice(5)]; this.shards[2].at.set(p[0] + (p[0] > 0 ? -0.9 : 0.9), 1.0, p[1] + (p[1] < -50 ? 0.9 : -0.4)); } if (s.tree === 1) this.shards[1].fall = 1; }
  shardAt(k: number) { return this.shards[k]; }
  starsOn() { return this.race ? this.stars.filter((o) => o.visible) : []; }
  /** 笔记第 3 页、通关面板用 */
  html() {
    const s = this.s, row = (icon: string, name: string, got: number, all: number, tip: string) => `<div style="display:flex;gap:10px;align-items:center;margin:8px 0"><span style="font-size:26px;width:34px;text-align:center">${icon}</span><div style="flex:1"><b>${name}</b> <span aria-label="${got} / ${all}">${Array.from({ length: all }, (_, i) => `<i style="display:inline-block;width:15px;height:15px;margin:0 2px;border-radius:4px;vertical-align:-2px;border:2px solid #7a5a32;background:${i < got ? '#f2b63c' : 'transparent'}"></i>`).join('')}</span><div style="font-size:.92em;opacity:.85">${tip}</div></div></div>`, n = s.shards;
    return row('<svg viewBox="0 0 26 30" width="26" height="30" style="vertical-align:middle"><path d="M13 1l2 3 9 6H2l9-6z" fill="#8d8a80"/><path d="M6 11h14v8H6z" fill="#ffd873" stroke="#6b5a42" stroke-width="1.6"/><path d="M13 11v8" stroke="#6b5a42" stroke-width="1.4"/><path d="M10 20h6v5h4v4H6v-4h4z" fill="#8d8a80"/></svg>', '小路灯', s.lamps.length, 6, s.lamps.length === 6 ? '全亮了！' : '湖岸 4 盏，灯塔岛 2 盏。') + row('💎', '岛之碎片', n.length, 4, !n.includes(1) ? '樱花树上有一块，欧弟的球够得着。' : !n.includes(0) ? '湖岸东边的灯笼旁有一块。' : !n.includes(2) ? '六盏小路灯都亮了，会出现一块。' : '最后一块在沉船里。') + row('⛵', '沉船', s.wreck ? 1 : 0, 1, s.wreck ? '小鱼围着它。等北北学会新的曲子（第五章）再来。' : '过湖的时候看看湖面。') + row('⭐', '甲寻的挑战', s.best !== null ? 1 : 0, 1, s.best !== null ? `最快 ${s.best} 秒，得到星星徽章。` : '找到小红旗，限时拿全八颗星星。');
  }
  dispose() { this.race = null; this.line.dispose(); }
}
