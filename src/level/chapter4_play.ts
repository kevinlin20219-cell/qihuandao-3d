// 第四章·种子温室的秘密：整章流程（灰盒）。只管流程、上下两队、移动、存档、面板；每段怎么玩写在各自的文件里（见 ch4_state.ts 的 Part）。
// 依据：项目文档《第四章设计与任务单 v0.1》（用户 2026-12-25 确认，5 件事全按推荐）。已定：队伍固定；喷嚏花是会合的唯一办法；答错不惩罚；全队口令由涵涵喊。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Game } from '../game';
import { Ch4Art } from './ch4_art';
import { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { readChapter, writeChapter } from '../runtime/chapter_save';
import { NO_CAM, type Ch4Shell } from './chapter4_shell';
import { DOWN, floorY, LAND, OUT, SIX, SPAWN, UP, WATER, type XZ } from './ch4_layout';
import { FRESH4, ORDER, type Ch4Save, type Ch4Stage, type Part, type Step, type Team } from './ch4_state';
import { applyGreenhouse } from './ch4_look';
import { Ball } from './ch4_ball';
import { Gate } from './ch4_gate';
import { Drain } from './ch4_drain';
import { Valves } from './ch4_valves';
import { Seeds } from './ch4_seed';
import { Flower } from './ch4_flower';
import { Robot } from './ch4_robot';
import { HINTS } from './ch4_hints';
import { notesPage } from './ch4_notes';
import { jumpList } from './ch4_hud';
import { closePanel, finale, MAP_BTN, openPanel, type Task } from '../ui2/ui2';
import { buildTools, chapterOpen, dropTools, hotKeys, jumpHtml, Tags } from '../ui2/chapter_ui';
import { Follow } from './ch4_follow';
import { Side4 } from './ch4_side';
import { Ch4Audio, type SfxOpt } from './ch4_audio';

const NEW: CharId[] = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'];
const BEAT = 0.9;
interface Post { at: XZ; pose: 'push' | 'hold'; look?: XZ }
interface Flight { from: THREE.Vector3; to: THREE.Vector3; t: number; dur: number; h: number; done?: () => void }
interface Shout { t: number; beat: number; words: string[]; win: number; ok: () => void; miss: (early: boolean) => void }

export class Ch4Play {
  root: THREE.Group; sh: Ch4Shell; s: Ch4Save; ball: Ball;
  gate: Gate; drain: Drain; valves: Valves; seeds: Seeds; flower: Flower; robot: Robot; side: Side4; audio: Ch4Audio; parts: Part[];
  team: Team | null = null;
  /** 守岗位的人：换成别人操作时留在原地；自己走开 1.3 米就算离岗 */
  posts = new Map<CharId, Post>();
  /** 站在花上的人：每帧钉在这个位置 */
  pins = new Map<CharId, { p: THREE.Vector3; yaw: number }>();
  /** 正在天上飞的人 */
  private flights = new Map<CharId, Flight>(); get flying() { return this.flights.size; }
  private lastActive: Record<Team, CharId> = { up: 'hanhan', down: 'beibei' };
  private follow = new Follow(this);
  /** 口令倒数（涵涵喊「三、二、一」），喊到最后一拍按 F */
  shout: Shout | null = null;
  private script: { t: number; steps: [number, () => void][] } | null = null;
  private extras: Actor[] = []; private geos = new Set<THREE.BufferGeometry>(); private mats = new Set<THREE.Material>(); private cols = new Set<RAPIER.Collider>();
  private hud: HTMLElement; private tip = ''; private tags: Tags; private panelEl: HTMLDivElement | null = null; private beacon: THREE.Mesh; private beaconT = 0; private unlook: () => void;
  private stepNow: Step = 'door'; private tier = 0; private idle = 0; private errs = 0; private lastObj = ''; private yaw0: number | null = 0;
  lastHint: { step: Step; tier: number } | null = null;

  constructor(public g: Game) {
    this.sh = g.ch4!; this.root = this.sh.root;
    const raw = readChapter('ch4') as unknown as Ch4Save | null; this.s = Object.assign(FRESH4(), raw && raw.v === 1 && ORDER.includes(raw.stage) ? raw : {}); this.s.side = Object.assign(FRESH4().side, this.s.side); this.audio = new Ch4Audio(this);
    this.unlook = applyGreenhouse(); this.ball = new Ball(this);
    this.beacon = new THREE.Mesh(this.track(new THREE.CylinderGeometry(0.35, 0.35, 6, 12, 1, true)), this.track(new THREE.MeshBasicMaterial({ color: 0xffb040, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }))); this.root.add(this.beacon);
    for (const id of NEW) { const a = new Actor(CHARS[id], g.ph, g.scene, this.W(0, 44)); g.actors[id] = a; this.extras.push(a); (g as unknown as { loadCharModel?: (id: string) => void }).loadCharModel?.(id); } // 地址里没有模型就保持灰盒小人
    this.gate = new Gate(this); this.drain = new Drain(this); this.valves = new Valves(this); this.seeds = new Seeds(this); this.flower = new Flower(this); this.robot = new Robot(this); this.side = new Side4(this);
    this.parts = [this.gate, this.drain, this.valves, this.seeds, this.flower, this.robot];
    g.ui.theme(true); this.hud = buildTools('ch4hud', { notes: () => this.openNotes(), hint: () => this.hint(), jump: () => this.openJump() }); this.tags = new Tags(() => Object.values(g.actors));
    this.restore(); this.art = Ch4Art.start(this);
  }

  // ======================= 给各段用的小工具 =======================
  track<T extends THREE.BufferGeometry | THREE.Material>(x: T): T { if ((x as THREE.Material).isMaterial) this.mats.add(x as THREE.Material); else this.geos.add(x as THREE.BufferGeometry); return x; }
  std(c: number, em = 0, k = 0.5) { return this.track(new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, ...(em ? { emissive: em, emissiveIntensity: k } : {}) })); }
  glow(c: number, opacity = 1) { return this.track(new THREE.MeshBasicMaterial({ color: c, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 })); }
  /** 灰盒零件：有正式美术时由 ch4_art.ts 全部藏起来；keep() 标过的留着 */
  gray: THREE.Mesh[] = []; art: Ch4Art | null = null; private kept = new Set<THREE.Object3D>(); keep<T extends THREE.Object3D>(o: T): T { this.kept.add(o); return o; } isKept(o: THREE.Object3D) { for (let q: THREE.Object3D | null = o; q && q !== this.root; q = q.parent) if (this.kept.has(q)) return true; return false; }
  mesh(geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = this.root) { const o = new THREE.Mesh(this.track(geo), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = !(m as THREE.MeshBasicMaterial).isMeshBasicMaterial; parent.add(o); this.gray.push(o); return o; }
  box(x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number, em = 0, parent?: THREE.Object3D) { return this.mesh(new THREE.BoxGeometry(sx, sy, sz), this.std(c, em), x, y, z, parent); }
  /** 碰撞盒；cam = false 时只挡人、不挡镜头 */
  col(x: number, y: number, z: number, sx: number, sy: number, sz: number, cam = true) { const c = this.g.ph.box(this.sh.world(x, y, z), { x: sx, y: sy, z: sz }); if (!cam) c.setCollisionGroups(NO_CAM); this.cols.add(c); return c; }
  uncol(c: RAPIER.Collider | null) { if (c && this.cols.delete(c)) this.g.ph.remove(c); }
  /** 局部坐标 → 世界坐标；不给高度就按那里的地面 */
  W(x: number, z: number, y = floorY(x, z) + 0.05) { return this.sh.world(x, y, z); }
  local(a: Actor = this.g.leader) { const O = this.sh.world(0, 0, 0), q = a.pos; return new THREE.Vector3(q.x - O.x, q.y, q.z - O.z); }
  dist(p: XZ, a: Actor = this.g.leader) { const q = this.local(a); return Math.hypot(q.x - p[0], q.z - p[1]); }
  place(id: CharId, p: XZ, yaw = Math.PI) { this.g.actors[id]?.teleport(this.W(p[0], p[1]), yaw); }
  /** 立刻说（打断前面的） */
  now(who: CharId | null, text: string, dur = 2.6) { this.g.ui.say(who, text, dur, undefined, true); }
  /** 接着说；key 不为空时只说一次 */
  then(who: CharId | null, text: string, dur = 2.6, key?: string) { this.g.ui.say(who, text, dur, key && 'ch4_' + key); }
  talk(lines: [CharId | null, string, number][]) { for (const [w, t, d] of lines) this.then(w, t, d); }
  /** 进度条：谁在做、做什么、做了多少；key = 要按的键，now = 就是现在按 */
  bar(text: string | null, frac = 0, who: CharId | null = null, key = '', now = false) { this.g.ui.gauge(who, text, Math.max(0, Math.min(1, frac)), key, now); }
  /** 任务卡用：这件事该 id 来做。在另一队就先换队，不是现在这个人就先换人，就是他就说怎么做 */
  next(id: CharId, go: string) { const i = this.g.squad.indexOf(id); return this.g.active === id ? go : i < 0 ? `按 [G] 换到${this.team === 'up' ? '下面' : '上面'}` : `按 [${i + 1}] 换${CHARS[id].name}`; }
  /** 这件事要那一队来做，谁都行 */
  on(t: Team, go: string) { return this.team && this.team !== t ? `按 [G] 换到${t === 'up' ? '上面' : '下面'}` : go; }
  /** 音效；at = 从哪里传来（局部坐标），n = 第几个（音高往上走） */
  sfx(name: string, o?: SfxOpt) { this.audio.sfx(name, o); }
  err() { this.errs++; }
  progress() { this.tier = 0; this.idle = 0; this.errs = 0; }
  look(yaw: number) { this.yaw0 = yaw; }
  get cam() { return (window as any).__qhd?.cam as { yaw: number; pitch: number; dist: number; target: THREE.Vector3 } | undefined; }
  goto(stage: Ch4Stage) { this.s.stage = stage; this.save(); this.progress(); }
  part(): Part { return this.parts.find((p) => p.stages.includes(this.s.stage)) ?? this.robot; }
  past(st: Ch4Stage) { return ORDER.indexOf(this.s.stage) > ORDER.indexOf(st); }
  /** 一小段演出：隔几秒做一件事；期间不能走动 */
  play(steps: [number, () => void][]) { this.script = { t: 0, steps: steps.slice() }; }
  get busy() { return !!this.script || this.flights.size > 0 || !!this.g.cinematic || !!this.side?.hold; }
  shot(from: [number, number, number], to: [number, number, number], look: [number, number, number], dur: number) { this.g.cinematic = { t: 0, dur, from: this.sh.world(...from), to: this.sh.world(...to), look: this.sh.world(...look) }; }
  /** 弹飞：沿弧线飞到 to，落地后调用 done */
  fly(id: CharId, to: XZ, dur: number, h: number, done?: () => void) { const a = this.g.actors[id]; this.unpost(id); this.pins.delete(id); this.flights.set(id, { from: a.pos.clone(), to: this.W(...to), t: 0, dur, h, done }); }
  /** 同上，落点直接给世界坐标（瞭望台、花上面） */
  flyTo(id: CharId, to: THREE.Vector3, dur: number, h: number, done?: () => void) { const a = this.g.actors[id]; this.unpost(id); this.pins.delete(id); this.flights.set(id, { from: a.pos.clone(), to, t: 0, dur, h, done }); }
  /** 涵涵喊口令 */
  call(words: string[], win: number, ok: () => void, miss: (early: boolean) => void) { this.g.ui.clearLines(); this.shout = { t: -0.4, beat: 0, words, win, ok, miss }; }
  /** 背包：从存档算出来，全队共用 */
  bag() {
    const s = this.s, L: { icon: string; name: string; pic: string }[] = [], add = (pic: string, name: string) => L.push({ icon: '', name, pic });
    if (!this.past('drain')) { if (s.head && s.pipe === 3) add('brush', '长刷子'); else { if (s.head) add('head', '刷子头'); if (s.pipe === 3 || s.pipe === 1) add('pipe', '长铁管'); } }
    if (s.felt.includes(2) && !s.pot && !this.past('plant')) add('seed', '活种子'); if (this.past('plant')) add('sprout', '旅行幼苗'); this.g.ui.bag(L);
  }

  // ======================= 存档 =======================
  save() { if (this.g.noSave) return; writeChapter('ch4', this.s as unknown as Record<string, unknown>); }
  private restore() {
    const s = this.s, st = s.stage; for (const id of SIX) { const a = this.g.actors[id]; a.goal = null; a.holding = false; }
    if (st === 'gate' || st === 'flood') { SIX.forEach((id, i) => this.place(id, [SPAWN[0] + (i % 3 - 1) * 1.2, (st === 'flood' ? 38.5 : SPAWN[1]) + Math.floor(i / 3) * 1.2])); OUT.forEach((id, i) => this.place(id, [-5 - i * 1.2, st === 'flood' ? 39 : 43], 2)); this.setSquad(SIX, 'tangtuan'); this.sh.setWater(WATER[3], true); }
    else {
      this.sh.breakStairs(); this.sh.gates.door.setOpen(true);
      const met = ORDER.indexOf(st) >= ORDER.indexOf('robot'), D: Partial<Record<Ch4Stage, XZ>> = { drain: [-4, 19], level: [1.5, 10.6], valves: [7.5, 4], seed: [15.8, 2], plant: [2.5, 1.2], flower: [-1.5, -1] };
      if (met) { SIX.forEach((id, i) => this.place(id, [-4 + (i % 3) * 1.3, -13.2 - Math.floor(i / 3) * 1.2])); OUT.forEach((id, i) => this.place(id, [2.6 + i * 1.2, -14.6])); this.setSquad(SIX, 'tangtuan'); }
      else {
        const d = D[st] ?? [0, 10], uz = st === 'drain' ? 14 : st === 'flower' ? -9 : 1; UP.forEach((id, i) => this.place(id, [-15.4 + (i % 2) * 0.8, uz + i * 1.1])); DOWN.forEach((id, i) => this.place(id, s.up.includes(id) ? [LAND[0] - 1 + i, LAND[1] + 0.6] : [d[0] + i * 1.1, d[1] + (i % 2) * 0.8])); OUT.forEach((id, i) => this.place(id, [25.6, 1 + i * 2], -Math.PI / 2));
        this.team = 'down'; this.setSquad(this.members('down'), 'beibei');
      }
      this.sh.setWater(st === 'drain' ? WATER[0] : st === 'level' ? WATER[1] : st === 'valves' ? WATER[s.round ? 2 : 1] : WATER[3], true); if (this.past('valves')) this.sh.gates.seed.setOpen(true);
    }
    for (const p of this.parts) p.restore(); this.side.restore();
    this.g.ui.leaves(['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo']); this.bag();
  }

  // ======================= 上下两队 =======================
  members(t: Team): CharId[] { return t === 'up' ? [...UP, ...this.s.up] : DOWN.filter((id) => !this.s.up.includes(id)); }
  setSquad(ids: CharId[], active: CharId) {
    const g = this.g; g.squad = ids.slice(); g.observing = false; g.ui.observe(false); g.active = ids.includes(active) ? active : ids[0]; g.crumbs = [];
    for (const id of ids) { const a = g.actors[id]; if (a && !this.posts.has(id)) { a.goal = null; a.holding = false; } }
    g.ui.party(g.squad, g.active); this.repost();
  }
  setTeam(t: Team, active?: CharId) {
    if (this.team) this.lastActive[this.team] = this.g.active; const old = this.team; this.team = t; this.setSquad(this.members(t), active ?? this.lastActive[t]);
    if (old !== t && this.cam) this.cam.target.copy(this.g.leader.pos).add(new THREE.Vector3(0, 1.2, 0));
  }
  /** 六个人又走到一起 */
  regroup(active: CharId) { this.team = null; this.setSquad(SIX, active); }
  post(id: CharId, p: Post) { this.posts.set(id, p); const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; if (p.look) a.faceTo(this.W(...p.look)); }
  unpost(id: CharId) { this.posts.delete(id); const a = this.g.actors[id]; if (a) { a.goal = null; a.holding = false; } }
  clearPosts() { for (const id of [...this.posts.keys()]) this.unpost(id); }
  /** 这个人在岗位上站好了没有 */
  manned(id: CharId) { const p = this.posts.get(id); return !!p && this.dist(p.at, this.g.actors[id]) < 0.8; }
  private repost() { for (const [id, p] of this.posts) if (this.g.active !== id) { const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; } }
  sw(id: CharId) { this.g.switchTo(id); this.repost(); }
  /** 让不在队里的伙伴自己走过去 */
  send(id: CharId, p: XZ) { const a = this.g.actors[id]; a.goal = this.W(...p); a.holding = false; }

  // ======================= 主循环 =======================
  update(dt: number, t: number, camYaw: number) {
    if (this.yaw0 !== null && this.cam) { this.cam.yaw = this.yaw0; this.yaw0 = null; }
    const g = this.g, inp = g.input, part = this.part(), panel = !!this.panelEl, locked = panel || this.busy, inside = this.robot.inside; this.s.time += dt;
    if (!panel) {
      if (!inside && !this.busy && !this.shout) for (let i = 0; i < g.squad.length; i++) if (inp.pressed('Digit' + (i + 1)) && !this.side.vine.away(g.squad[i]) && !this.side.pop.away(g.squad[i])) this.sw(g.squad[i]); // 还挂在藤上、飞在半空的人先不换
      if (inp.pressed('Enter')) g.ui.skipLine();
      if (inp.pressed('KeyH')) this.hint(); if (inp.pressed('KeyN')) this.openNotes();
      if (this.shout) { if (inp.pressed('KeyF')) this.judge(); }
      else if (this.side.hold) { if (inp.pressed('KeyF')) this.side.grab('F'); if (inp.pressed('KeyE')) this.side.grab('E'); }
      else if (!locked) {
        if (inp.pressed('KeyG')) { if (!part.g?.()) this.swap(); }
        if (inp.pressed('KeyQ') && !this.side.q() && !part.q?.()) this.plainQ();
        if (inp.pressed('KeyE') && !this.side.e() && !part.e?.() && !this.robot.peek()) this.side.free();
        if (inp.pressed('KeyF') && !part.f?.()) this.then(g.active, '现在还不用喊口令。', 1.6, 'f_' + this.s.stage);
      }
    } else if (inp.pressed('Escape')) this.closePanel();
    this.tickShout(dt); this.tickScript(dt);
    this.walk(dt, inside ? 0 : camYaw, locked || !!this.shout); this.tickFlights(dt); this.side.vine.tick(dt); this.side.pop.tick(dt); this.checkFalls();
    for (const a of Object.values(g.actors)) { a.sync(dt, t); a.setActiveLook(a === g.leader); }
    if (this.part() === part) part.update(dt, t);
    this.side.update(dt, t); this.audio.update(dt, t);
    for (const p of this.parts) p.anim(dt, t); this.ball.update(dt); this.art?.update(dt, t);
    if (this.beaconT > 0) { this.beaconT -= dt; (this.beacon.material as THREE.MeshBasicMaterial).opacity = Math.max(0, Math.min(0.4, this.beaconT * 0.2)) * (0.7 + Math.sin(t * 5) * 0.3); }
    this.tickHints(dt); this.showTask(); this.showKeys(); this.tags.tick(g.ui.current?.who, !this.robot.inside && !this.panelOpen);
  }
  /** G：上下换队 */
  private swap() { if (!this.team) { this.now(this.g.active, '大家已经在一起了。', 1.6); return; } this.setTeam(this.team === 'up' ? 'down' : 'up'); this.then(null, this.team === 'up' ? '（换到上面这一队）' : '（换到下面这一队）', 1.2); }
  private tickShout(dt: number) {
    const S = this.shout; if (!S) return; S.t += dt; const last = S.words.length - 1;
    while (S.beat <= last && S.t >= S.beat * BEAT) { this.g.ui.shout({ who: 'hanhan', words: S.words, step: BEAT, win: S.win, key: 'F', again: 'F', tip: `数到「${S.words[last]}」再按`, now: '现在按！' }, S.beat); S.beat++; }
    if (S.t > last * BEAT + S.win) { this.g.ui.countEnd('miss'); this.shout = null; S.miss(false); }
  }
  private judge() { const S = this.shout!, d = S.t - (S.words.length - 1) * BEAT; if (S.t < 0) return; this.shout = null; if (d <= S.win && d >= -0.4) { this.g.ui.countEnd('ok'); S.ok(); } else { this.g.ui.countEnd('miss'); S.miss(d < 0); } }
  private tickScript(dt: number) { const S = this.script; if (!S) return; S.t += dt; while (S.steps.length && S.t >= S.steps[0][0]) S.steps.shift()![1](); if (!S.steps.length && this.script === S) this.script = null; }
  private tickFlights(dt: number) {
    for (const [id, f] of [...this.flights]) {
      f.t += dt; const u = Math.min(1, f.t / f.dur), p = new THREE.Vector3().lerpVectors(f.from, f.to, u); p.y += 4 * u * (1 - u) * f.h; const a = this.g.actors[id]; a.teleport(p, Math.atan2(f.to.x - f.from.x, f.to.z - f.from.z)); a.pose = 'cheer';
      if (u >= 1) { this.flights.delete(id); a.pose = 'idle'; f.done?.(); }
    }
    for (const [id, q] of this.pins) { const a = this.g.actors[id]; a.teleport(q.p, q.yaw); a.pose = 'idle'; }
  }
  /** 花圃里有水时走得慢一点 */
  private wade(a: Actor) { const w = this.sh.waterY; return w > 0.08 && a.pos.y < 1 && this.local(a).z < 24.5 && !this.robot.inside ? 0.78 : 1; }
  private walk(dt: number, yaw: number, locked: boolean) {
    const g = this.g, inp = g.input, lead = g.leader, f = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw)), r = new THREE.Vector3(-f.z, 0, f.x), wish = new THREE.Vector3();
    if (!locked) {
      if (inp.down('KeyW') || inp.down('ArrowUp')) wish.add(f); if (inp.down('KeyS') || inp.down('ArrowDown')) wish.sub(f);
      if (inp.down('KeyD') || inp.down('ArrowRight')) wish.add(r); if (inp.down('KeyA') || inp.down('ArrowLeft')) wish.sub(r);
      const tw = (window as any).__qhdTestWish; if (tw) wish.set(tw.x, 0, tw.z); // 自动测试用：世界坐标方向
    }
    const moving = wish.lengthSq() > 0; if (moving) wish.normalize();
    if (moving && this.pins.has(g.active)) { this.pins.delete(g.active); this.flower.stepDown(g.active); }
    const lp = this.posts.get(g.active), speed = this.robot.inside ? 1.15 : (inp.down('ShiftLeft') || inp.down('ShiftRight') ? lead.def.run : lead.def.walk) * this.wade(lead);
    lead.pose = lp && !moving ? lp.pose : 'idle'; lead.interWant = null; lead.lockYaw = false; lead.pushMoving = false;
    wish.multiplyScalar(locked ? 0 : speed); if (lp && !moving) { const p = this.W(...lp.at), dx = p.x - lead.pos.x, dz = p.z - lead.pos.z, d = Math.hypot(dx, dz); if (d > 0.1) wish.set(dx / d, 0, dz / d).multiplyScalar(Math.min(lead.def.walk, d * 5)); else if (lp.look) lead.faceTo(this.W(...lp.look)); }
    lead.move(dt, wish, !locked && inp.pressed('Space') && !this.robot.inside);
    if (moving && lp && this.dist(lp.at) > 1.3) { this.unpost(g.active); this.now(g.active, '我先离开一下。', 1.4); }
    if (!this.robot.inside) this.follow.update(dt);
    for (const [id, a] of Object.entries(g.actors) as [CharId, Actor][]) {
      if (a === lead) continue; a.interWant = null; const p = this.posts.get(id);
      if (!g.squad.includes(id)) { const d = a.goal ? a.goal.clone().sub(a.pos) : null; if (d) d.y = 0; if (d && d.length() > 0.3) a.move(dt, d.normalize().multiplyScalar(a.def.run * 0.8), false); else { if (a.goal) a.holding = true; a.move(dt, new THREE.Vector3(), false); } a.pose = 'idle'; }
      if (p) { a.pose = a.holding ? p.pose : 'idle'; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
    }
  }
  /** 四周都有挡墙，正常掉不下去；万一穿出去，放回同一层的安全点 */
  private checkFalls() { for (const [id, a] of Object.entries(this.g.actors) as [CharId, Actor][]) if (a.pos.y < -2 && !this.flights.has(id)) { const up = this.team ? this.members('up').includes(id) : true, st = this.s.stage; this.place(id, this.robot.inside && id === 'jiashuo' ? this.robot.safe() : st === 'gate' || st === 'flood' ? SPAWN : OUT.includes(id) ? (this.team ? [26, 2] : [3, -14.4]) : up ? (this.team ? [-15.5, 4] : LAND) : [1, 10]); } }
  private plainQ() {
    const T: Partial<Record<CharId, string>> = { tangtuan: '我力气大，有重活叫我！', hanhan: '要一起动手的时候，按 F 我来喊口令。', beibei: '我摸摸看……这里没有特别的动静。', oudi: '这里没有要踢的东西。看见够不着的开关，就叫我！', jiaxun: '让我想想路线……现在还用不上。', jiashuo: '哪里要钻？我最会钻了！' };
    this.now(this.g.active, T[this.g.active] ?? '我看看……', 2);
  }

  // ======================= 提示：同一处试错 2 次或 40 秒没进展，自动给下一级；H 或「？」随时要 =======================
  hint() {
    const part = this.part(), st = part.step(), h = HINTS[st], [who, text] = h[Math.min(this.tier, 2)];
    this.now(who, text, 4.2);
    if (this.tier >= 1) { const p = part.target(st); if (p) { this.beacon.position.set(p[0], floorY(p[0], p[1]) + 3, p[1]); this.beaconT = 9; } }
    if (this.tier >= 2) part.help?.(st);
    this.lastHint = { step: st, tier: this.tier + 1 }; this.tier = Math.min(this.tier + 1, 2); this.idle = 0; this.errs = 0;
  }
  private tickHints(dt: number) {
    const st = this.part().step(); if (st !== this.stepNow) { this.stepNow = st; this.progress(); }
    if (this.panelEl || this.shout || this.busy || st === 'done' || st === 'watch') return;
    if (!this.g.ui.busy()) this.idle += dt; if (this.errs >= 2 || this.idle >= 40) this.hint();
  }
  private showKeys() {
    const k: [string, string][] = [], g = this.g, ins = this.robot.inside;
    if (ins) { if (!this.robot.tugging) k.push(['A D', '往回爬、往前爬']); } else { k.push(['W A S D', '走'], ['Shift', '跑'], ['空格', '跳']); if (g.squad.length > 1) k.push([g.squad.map((_, i) => i + 1).join(' '), '换人']); }
    if (this.shout) { k.length = 0; k.push(['F', this.shout.words[this.shout.words.length - 1]]); } else { if (this.team) k.push(['G', this.team === 'up' ? '换到下面' : '换到上面']); this.part().keys?.(k); this.side.keys(k); } g.ui.keys(hotKeys(k, this.tip, (key) => key !== 'F' || (this.shout ? this.shout.beat >= this.shout.words.length : this.side.fNow() ?? this.part().fNow?.() ?? true)));
  }
  /** 任务卡：现在做什么、谁来做、按哪个键；分成两队时下面多一条，写另一队在干什么 */
  private showTask() {
    const part = this.part(), T: Task = { ...(this.side.task() ?? part.task(part.step())) };
    if (this.team) { const o: Team = this.team === 'up' ? 'down' : 'up', ids = this.members(o), on = ids.filter((id) => this.posts.has(id)); T.side = { at: o === 'up' ? '上面' : '下面', who: ids, text: part.other?.(o) ?? (on.length ? '在岗位上等着' : '在原地等你') }; }
    if (this.shout) T.tip = `数到「${this.shout.words[this.shout.words.length - 1]}」，就按 [F]`;
    { const near: [string, string][] = []; this.side.keys(near); if (T.tip && !this.side.run && near.some((q) => q[0] === 'E')) T.tip = T.tip.replace(/[，、]?\s*按\s*\[E\][^，。]*$/, ''); } // 手边的 E 是支线的：任务卡只写去哪里，不写 E
    this.tip = T.tip ?? ''; const k = JSON.stringify(T); if (k !== this.lastObj) { this.lastObj = k; this.g.ui.task(T); }
  }

  // ======================= 面板 =======================
  panel(title: string, html: string, acts: Record<string, () => void>, kind: 'leaf' | 'water' | 'fine' = 'leaf') {
    if (!this.panelEl) { (window as any).__qhdPanel = true; this.g.input.releaseLock?.(); }
    this.panelEl = openPanel('ch4panel', title, html, acts, kind) as HTMLDivElement;
  }
  closePanel() { closePanel(); this.panelEl = null; (window as any).__qhdPanel = false; }
  get panelOpen() { return !!this.panelEl; }
  openNotes(page = 0, back: () => void = () => this.closePanel()) { this.panel('实验笔记', notesPage(this.s, page, this.side.html()) + '<div class="row end"><button data-a="close">合上笔记</button></div>', { p0: () => this.openNotes(0, back), p1: () => this.openNotes(1, back), p2: () => this.openNotes(2, back), close: back }); }
  /** 试玩用：写一份那一段的存档，刷新后从开始画面进第四章就落在那里（会覆盖第四章进度） */
  jumps() { return jumpList(); }
  openJump() {
    const L = this.jumps(), acts: Record<string, () => void> = { close: () => this.closePanel() };
    L.forEach(([, sv], i) => { acts['j' + i] = () => { writeChapter('ch4', sv as unknown as Record<string, unknown>); this.g.noSave = true; try { history.replaceState(null, '', '#chapter-4'); } catch { /* */ } location.reload(); }; });
    this.panel('跳到某一段（试玩用）', jumpHtml('第四章', L.map(([n]) => n)), acts);
  }
  finish() { if (this.s.stage === 'done') return; this.goto('done'); this.g.ui.clearLines(); this.result(); }
  private result() {
    const g = this.g, m = Math.floor(this.s.time / 60), sec = Math.round(this.s.time % 60), solo = document.documentElement.dataset.ch4solo, next = chapterOpen(5) && !solo;
    this.panel('第四章完成！', finale('甲溯得到了「小小检修员」徽章！', ['jiashuo', 'jiaxun', 'beibei', 'oudi', 'tangtuan', 'hanhan', 'paipai', 'youyou'], ['jiashuo'], [['valve', '阀门'], ['sprout', '旅行幼苗'], ['robot', '机器人']], `远处的森林里，传来一阵风铃声……<br>用时 ${m ? `${m} 分 ` : ''}${sec} 秒`, 'badge')
      + `<div class="row" style="justify-content:center">${next ? '<button data-a="ch5">去第五章</button>' : ''}<button data-a="notes" class="${next ? 'alt' : ''}">看实验笔记</button><button class="alt" data-a="again">再玩一次</button>${solo ? '' : MAP_BTN}</div>`, {
      ch5: () => { this.closePanel(); g.enterChapter('ch5'); }, notes: () => this.openNotes(0, () => this.result()), ch1: () => { this.closePanel(); g.enterChapter('ch1'); },
      again: () => this.panel('从头再玩一次？', '<p class="q">这一章会从头开始，种子也要重新找。</p><div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>', { no: () => this.result(), yes: () => { this.closePanel(); g.enterChapter('ch1'); writeChapter('ch4', FRESH4() as unknown as Record<string, unknown>); g.enterChapter('ch4'); } }) }, 'fine');
  }

  // ======================= 释放 =======================
  dispose() {
    this.closePanel(); this.tags.off(); dropTools(this.hud); this.art?.dispose(); this.art = null; for (const p of this.parts) p.dispose?.(); this.side.dispose(); this.audio.dispose();
    this.unlook(); const g = this.g; g.ui.gauge(null, null); g.ui.countEnd(); g.ui.bag([]); g.ui.theme(false); g.cinematic = null;
    for (const c of this.cols) g.ph.remove(c); this.cols.clear();
    for (const a of this.extras) { // actor.dispose 只放主贴图：法线、粗糙度等贴图和骨骼贴图在这里一起放掉
      a.root.traverse((o) => { const m = o as THREE.SkinnedMesh; if (!m.isMesh) return; m.skeleton?.dispose(); for (const mt of ([] as THREE.Material[]).concat(m.material)) for (const v of Object.values(mt)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose(); }); a.dispose(g.ph); delete g.actors[a.def.id]; } this.extras = []; this.posts.clear(); this.pins.clear(); this.flights.clear();
    for (const id of ['tangtuan', 'hanhan', 'paipai'] as CharId[]) { const a = g.actors[id]; a.goal = null; a.holding = false; a.interWant = null; }
    for (const x of this.geos) x.dispose(); for (const x of this.mats) x.dispose(); this.geos.clear(); this.mats.clear();
  }
}
