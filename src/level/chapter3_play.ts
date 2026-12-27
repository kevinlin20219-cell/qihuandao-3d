// 第三章·小助手与星光湖：整章流程（灰盒）。只管流程、队伍、移动、存档、面板；每段怎么玩写在各自的文件里（见 ch3_state.ts 的 Part）。
// 依据：项目文档《第三章设计与任务单 v0.1》（用户 2026-12-25 确认）。用户已定：甲朔改名甲溯；欧弟的小鸟换成足球；答错不惩罚；全队口令由涵涵喊。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Game } from '../game';
import { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { readChapter, writeChapter } from '../runtime/chapter_save';
import type { Ch3Shell } from './chapter3_shell';
import { BROTHERS, CAMPFIRE, LANDING, OUDI, SPAWN, type XZ } from './ch3_layout';
import { FRESH3, type Ch3Save, type Ch3Stage, type Part, type Step } from './ch3_state';
import { applyNight, type NightLook } from './ch3_look';
import { Ch3Art } from './ch3_art';
import { Side } from './ch3_side';
import { Ch3Audio, type SfxOpt } from './ch3_audio';
import { Ball } from './ch3_ball';
import { Lantern } from './ch3_lantern';
import { Leaves } from './ch3_leaves';
import { Boat } from './ch3_boat';
import { Maze } from './ch3_maze';
import { Tower } from './ch3_tower';
import { HINTS } from './ch3_hints';
import { notesPage } from './ch3_notes';
import { jumpList } from './ch3_hud';
import { closePanel, finale, openPanel, type Task } from '../ui2/ui2';
import { buildTools, chapterOpen, dropTools, hotKeys, jumpHtml, Tags } from '../ui2/chapter_ui';

export const SHORE: CharId[] = ['tangtuan', 'hanhan', 'paipai'];
export const LAKE: CharId[] = ['jiaxun', 'jiashuo'];
const NEW: CharId[] = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'];
/** inter = 有正式模型时做的整套动作（压泵 / 顶住……），没有这段动作的人就用 pose */
export interface Post { at: XZ; pose: 'push' | 'hold'; look?: XZ; inter?: string | null }

export class Ch3Play {
  root: THREE.Group; sh: Ch3Shell; s: Ch3Save; night: NightLook; ball: Ball;
  lantern: Lantern; leaves: Leaves; boat: Boat; maze: Maze; tower: Tower; side: Side; audio: Ch3Audio; parts: Part[];
  team: 'shore' | 'lake' = 'shore';
  /** 守岗位的人：换成别人操作时留在原地；自己走开 1.3 米就算离岗 */
  posts = new Map<CharId, Post>();
  /** 领队这一帧要做的整套动作（各段每帧写一次） */
  leadInter: string | null = null;
  private lastActive: Record<'shore' | 'lake', CharId> = { shore: 'tangtuan', lake: 'jiaxun' };
  private extras: Actor[] = []; private geos = new Set<THREE.BufferGeometry>(); private mats = new Set<THREE.Material>(); private cols = new Set<RAPIER.Collider>();
  private hud: HTMLElement; private panelEl: HTMLDivElement | null = null; lampMesh: THREE.Mesh; private beacon: THREE.Mesh; private beaconT = 0;
  private stepNow: Step = 'kit'; private tier = 0; private idle = 0; private errs = 0; private lastObj = ''; private tip = ''; private tags: Tags; private yaw0: number | null = 0;
  private fallT = 0; private fallen: Actor | null = null;
  lastHint: { step: Step; tier: number } | null = null;

  constructor(public g: Game) {
    this.sh = g.ch3!; this.root = this.sh.root;
    const raw = readChapter('ch3') as unknown as Ch3Save | null; this.s = Object.assign(FRESH3(), raw && raw.v === 1 ? raw : {});
    if (this.s.gears.length !== 3 || this.s.arrows.length !== 6) { const past = ['lamps', 'spirit', 'done'].includes(this.s.stage); this.s.gears = [past, past, past]; this.s.arrows = [null, null, null, null, null, null]; } // 旧版迷宫（两处齿轮）的存档
    this.s.side = Object.assign(FRESH3().side, this.s.side); this.audio = new Ch3Audio(this);
    this.night = applyNight(this.root); this.ball = new Ball(this);
    this.lampMesh = new THREE.Mesh(this.track(new THREE.SphereGeometry(0.11, 12, 10)), this.glow(0xffcf7a)); this.root.add(this.lampMesh);
    this.beacon = new THREE.Mesh(this.track(new THREE.CylinderGeometry(0.35, 0.35, 6, 12, 1, true)), this.track(new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }))); this.beacon.position.y = 3; this.root.add(this.beacon);
    for (const id of NEW) { const a = new Actor(CHARS[id], g.ph, g.scene, this.W(0, 40)); g.actors[id] = a; this.extras.push(a); (g as unknown as { loadCharModel?: (id: string) => void }).loadCharModel?.(id); } // 地址里没有模型就保持灰盒小人
    this.lantern = new Lantern(this); this.leaves = new Leaves(this); this.boat = new Boat(this); this.maze = new Maze(this); this.tower = new Tower(this); this.side = new Side(this);
    this.parts = [this.lantern, this.leaves, this.boat, this.maze, this.tower];
    g.ui.theme(true); this.hud = buildTools('ch3hud', { notes: () => this.openNotes(), hint: () => this.hint(), jump: () => this.openJump() }); this.tags = new Tags(() => Object.values(g.actors));
    this.restore(); this.art = Ch3Art.start(this);
  }

  // ======================= 给各段用的小工具 =======================
  track<T extends THREE.BufferGeometry | THREE.Material>(x: T): T { if ((x as THREE.Material).isMaterial) this.mats.add(x as THREE.Material); else this.geos.add(x as THREE.BufferGeometry); return x; }
  std(c: number, em = 0, k = 0.5) { return this.track(new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, ...(em ? { emissive: em, emissiveIntensity: k } : {}) })); }
  glow(c: number, opacity = 1) { return this.track(new THREE.MeshBasicMaterial({ color: c, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 })); }
  mesh(geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = this.root) { const o = new THREE.Mesh(this.track(geo), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = !(m as THREE.MeshBasicMaterial).isMeshBasicMaterial; parent.add(o); return o; }
  /** 灰盒方块：有正式美术时由 ch3_art.ts 全部藏起来（要留着的单独处理） */
  gray: THREE.Mesh[] = []; art: Ch3Art | null = null;
  box(x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number, em = 0, parent?: THREE.Object3D) { const o = this.mesh(new THREE.BoxGeometry(sx, sy, sz), this.std(c, em), x, y, z, parent); this.gray.push(o); return o; }
  col(x: number, y: number, z: number, sx: number, sy: number, sz: number) { const c = this.g.ph.box(this.W(x, z, y), { x: sx, y: sy, z: sz }); this.cols.add(c); return c; }
  W(x: number, z: number, y = 0.05) { return this.sh.world(x, y, z); }
  local(a: Actor = this.g.leader) { const O = this.sh.world(0, 0, 0), q = a.pos; return new THREE.Vector3(q.x - O.x, q.y, q.z - O.z); }
  dist(p: XZ, a: Actor = this.g.leader) { const q = this.local(a); return Math.hypot(q.x - p[0], q.z - p[1]); }
  place(id: CharId, p: XZ, yaw = Math.PI, y = 0.05) { this.g.actors[id]?.teleport(this.W(p[0], p[1], y), yaw); }
  /** 立刻说（打断前面的） */
  now(who: CharId | null, text: string, dur = 2.6) { this.g.ui.say(who, text, dur, undefined, true); }
  /** 接着说；key 不为空时只说一次 */
  then(who: CharId | null, text: string, dur = 2.6, key?: string) { this.g.ui.say(who, text, dur, key && 'ch3_' + key); }
  /** 进度条：谁在做、做什么、做了多少；key = 要按的键，now = 就是现在按 */
  bar(text: string | null, frac = 0, who: CharId | null = null, key = '', now = false) { this.g.ui.gauge(who, text, frac, key, now); }
  /** 任务卡用：这件事该 id 来做。不在这一队就先换队，不是现在这个人就先换人，就是他就说怎么做 */
  next(id: CharId, go: string) { const i = this.g.squad.indexOf(id); return this.g.active === id ? go : i < 0 ? `按 [G] 换到${this.team === 'lake' ? '岸上' : '湖心'}` : `按 [${i + 1}] 换${CHARS[id].name}`; }
  /** 音效；at = 从哪里传来（局部坐标），n = 第几个（音高往上走） */
  sfx(name: string, o?: SfxOpt) { this.audio.sfx(name, o); }
  /** 口令、短促的喊声：和节拍对齐，不走字幕 */
  shout(who: CharId, word: string) { this.audio.shout(who, word); }
  err() { this.errs++; }
  progress() { this.tier = 0; this.idle = 0; this.errs = 0; }
  look(yaw: number) { this.yaw0 = yaw; }
  /** 关键时刻的固定机位（本章坐标）：平滑推过去，不用了平滑还回跟随镜头。迷宫有自己的俯视机位，不走这里 */
  private shotTo: { p: [number, number, number]; l: [number, number, number] } | null = null; private shotK = 0; private shotP = new THREE.Vector3(); private shotL = new THREE.Vector3();
  private shotLeft = 0;
  /** 要用的时候每一帧都叫一次；不叫了就自动还回去 */
  direct(p: [number, number, number], l: [number, number, number], turn = true) { if (turn && !this.shotTo && this.shotK <= 0 && this.cam) this.cam.yaw = Math.atan2(p[0] - l[0], p[2] - l[2]); this.shotTo = { p, l }; this.shotLeft = 0.2; }
  private shot(dt: number) {
    const q = (window as any).__qhd, c = this.cam; if (!q || !c || this.maze.inside) { this.shotK = 0; this.shotTo = null; return; } if ((this.shotLeft -= dt) <= 0) this.shotTo = null; if (!this.shotTo && this.shotK <= 0) return;
    const S = this.shotTo, W = (v: [number, number, number]) => this.sh.world(...v), L = this.g.leader.pos; L.y += 1.3; const cp = Math.cos(c.pitch), F = new THREE.Vector3(L.x + Math.sin(c.yaw) * cp * c.dist, L.y + Math.sin(c.pitch) * c.dist, L.z + Math.cos(c.yaw) * cp * c.dist);
    if (S) { if (this.shotK <= 0) { this.shotP.copy(W(S.p)); this.shotL.copy(W(S.l)); } const e = Math.min(1, dt * 3); this.shotP.lerp(W(S.p), e); this.shotL.lerp(W(S.l), e); } this.shotK = Math.max(0, Math.min(1, this.shotK + (S ? dt * 1.5 : -dt * 1.7)));
    if (this.shotK <= 0) { delete q.camOverride; return; } const k = this.shotK * this.shotK * (3 - 2 * this.shotK); F.lerp(this.shotP, k); L.lerp(this.shotL, k); q.camOverride = { pos: [F.x, F.y, F.z], look: [L.x, L.y, L.z] };
  }
  get cam() { return (window as any).__qhd?.cam as { yaw: number; pitch: number; dist: number; target: THREE.Vector3 } | undefined; }
  goto(stage: Ch3Stage) { this.s.stage = stage; this.save(); this.progress(); }
  part(): Part { return this.parts.find((p) => p.stages.includes(this.s.stage)) ?? this.tower; }

  // ======================= 存档 =======================
  save() { if (this.g.noSave) return; writeChapter('ch3', this.s as unknown as Record<string, unknown>); }
  private restore() {
    const s = this.s, st = s.stage;
    if (st === 'cross') s.stage = 'seat'; // 船划到一半退出：回码头重新上船，座位还在
    if (st === 'spirit') s.stage = 'spirit';
    SHORE.forEach((id, i) => this.place(id, [SPAWN[0] + (i - 1) * 1.1, SPAWN[1] + (i === 1 ? 0 : 0.8)]));
    this.place('youyou', [CAMPFIRE[0] + 1.4, CAMPFIRE[1] + 0.6], -Math.PI / 2); this.place('beibei', [CAMPFIRE[0] + 0.9, CAMPFIRE[1] - 1.3], -0.6);
    this.place('oudi', OUDI, -Math.PI / 2); LAKE.forEach((id, i) => this.place(id, BROTHERS[i], 0));
    this.setSquad(SHORE, 'tangtuan');
    for (const p of this.parts) (p as unknown as { restore(): void }).restore(); this.side.restore();
    this.refreshLeaves(); this.g.ui.bag([]);
  }

  // ======================= 队伍 =======================
  setSquad(ids: CharId[], active: CharId) {
    const g = this.g; g.squad = ids.slice(); g.observing = false; g.ui.observe(false); g.active = ids.includes(active) ? active : ids[0]; g.crumbs = [];
    for (const id of ids) { const a = g.actors[id]; if (a && !this.posts.has(id)) { a.goal = null; a.holding = false; } }
    g.ui.party(g.squad, g.active); this.repost();
  }
  post(id: CharId, p: Post) { this.posts.set(id, p); const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; if (p.look) a.faceTo(this.W(...p.look)); }
  unpost(id: CharId) { this.posts.delete(id); const a = this.g.actors[id]; if (a) { a.goal = null; a.holding = false; } }
  private repost() { for (const [id, p] of this.posts) if (this.g.active !== id) { const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; } }
  sw(id: CharId) { this.g.switchTo(id); this.repost(); }
  setTeam(t: 'shore' | 'lake') {
    this.lastActive[this.team] = this.g.active; this.team = t;
    this.setSquad(t === 'lake' ? LAKE : [...SHORE, 'oudi'], t === 'lake' ? 'jiaxun' : this.lastActive.shore); this.look(t === 'lake' ? Math.PI - 0.5 : 0); if (t === 'lake' && this.cam) this.cam.pitch = Math.max(this.cam.pitch, 0.40); // 斜着看：两兄弟不叠在一起
  }
  /** 让人自己走到某处站着（不在队里的伙伴） */
  send(id: CharId, p: XZ) { const a = this.g.actors[id]; a.goal = this.W(...p); a.holding = false; }
  refreshLeaves() { this.g.ui.leaves(['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei', ...this.s.leaves]); }
  giveLeaf(who: CharId) { if (this.s.leaves.includes(who)) return; this.s.leaves.push(who); this.sfx('leaf'); this.refreshLeaves(); this.g.actors[who]?.playOnce('cheer'); this.then(who, '光之叶亮了！', 2); }

  // ======================= 主循环 =======================
  update(dt: number, t: number, camYaw: number) {
    if (this.art?.busy) { for (const a of Object.values(this.g.actors)) a.sync(dt, t); return; }
    if (this.yaw0 !== null && this.cam) { this.cam.yaw = this.yaw0; this.yaw0 = null; }
    const g = this.g, inp = g.input, part = this.part(), panel = !!this.panelEl, locked = panel || this.fallT > 0 || this.side.race?.phase === 'count' || this.side.ferryT > 0 || this.side.tune >= 0; this.s.time += dt;
    if (!panel) {
      if (!this.boat.riding && !this.maze.inside && !this.side.busy) for (let i = 0; i < g.squad.length; i++) if (inp.pressed('Digit' + (i + 1))) { this.sw(g.squad[i]); this.leavePosts(); }
      if (inp.pressed('Enter')) g.ui.skipLine();
      if (inp.pressed('KeyH')) this.hint(); if (inp.pressed('KeyN')) this.openNotes();
      if (!locked) {
        const sd = this.side.busy; // 比赛 / 坐船时主线的键先停
        if (inp.pressed('KeyG') && !sd && !part.g?.()) this.now(g.active, '大家已经在一起了。', 1.6);
        if (inp.pressed('KeyQ') && !this.side.q() && !sd && !part.q?.()) this.plainQ();
        if (inp.pressed('KeyE') && !this.side.e()) part.e?.();
        if (inp.pressed('KeyF') && !sd && !part.f?.()) this.then(g.active, '现在还不用喊口令。', 1.6, 'f_' + this.s.stage);
      }
    } else if (inp.pressed('Escape')) this.closePanel();
    if (!part.drive?.(dt, t, locked)) { this.walk(dt, this.maze.inside ? 0 : camYaw, locked); this.checkFalls(dt, part); }
    for (const a of Object.values(g.actors)) { a.sync(dt, t); a.setActiveLook(a === g.leader); }
    this.side.update(dt, t); if (this.part() === part && !this.side.busy) part.update(dt, t);
    for (const p of this.parts) p.anim(dt, t); this.ball.update(dt); this.art?.update(dt, t);
    { const p = this.local(), y = g.leader.yaw, h = g.leader.def.height; const hi = this.art?.ready ? 1 : 0; /* 正式美术：光源抬高、放远一点，不把脸和旁边的人照得发白 */ this.night.lantern.position.set(p.x + Math.sin(y) * (0.5 + hi * 0.6), p.y + h * (0.75 - hi * 0.15) + hi * 1.35, p.z + Math.cos(y) * (0.5 + hi * 0.6)); if (hi) this.night.lantern.intensity *= 0.58; if (!hi) this.lampMesh.position.set(p.x + Math.cos(y) * 0.32, p.y + h * 0.42, p.z - Math.sin(y) * 0.32); }
    if (this.beaconT > 0) { this.beaconT -= dt; (this.beacon.material as THREE.MeshBasicMaterial).opacity = Math.max(0, Math.min(0.4, this.beaconT * 0.2)) * (0.7 + Math.sin(t * 5) * 0.3); }
    this.shot(dt); this.audio.update(dt, t); if (!this.side.race) this.tickHints(dt);
    { const T: Task = this.side.task() ?? this.part().task(this.part().step()), o = JSON.stringify(T); this.tip = T.tip ?? ''; if (o !== this.lastObj) { g.ui.task(T); this.lastObj = o; } } this.showKeys();
    this.tags.tick(g.ui.current?.who, !this.boat.riding && !this.maze.inside && !this.panelOpen);
  }
  private walk(dt: number, yaw: number, locked: boolean) {
    const g = this.g, inp = g.input, lead = g.leader, f = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw)), r = new THREE.Vector3(-f.z, 0, f.x), wish = new THREE.Vector3();
    if (!locked) {
      if (inp.down('KeyW') || inp.down('ArrowUp')) wish.add(f); if (inp.down('KeyS') || inp.down('ArrowDown')) wish.sub(f);
      if (inp.down('KeyD') || inp.down('ArrowRight')) wish.add(r); if (inp.down('KeyA') || inp.down('ArrowLeft')) wish.sub(r);
      const tw = (window as any).__qhdTestWish; if (tw) wish.set(tw.x, 0, tw.z); // 自动测试用：世界坐标方向
    }
    const moving = wish.lengthSq() > 0; if (moving) wish.normalize();
    const speed = inp.down('ShiftLeft') || inp.down('ShiftRight') ? lead.def.run : lead.def.walk, lp = this.posts.get(g.active);
    lead.pose = lp && !moving ? lp.pose : 'idle'; lead.interWant = lp && !moving && this.dist(lp.at) < 0.5 ? lp.inter ?? null : this.leadInter; this.leadInter = null; lead.lockYaw = false; lead.pushMoving = false;
    wish.multiplyScalar(locked ? 0 : speed); if (lp && !moving) { const p = this.W(...lp.at), dx = p.x - lead.pos.x, dz = p.z - lead.pos.z, d = Math.hypot(dx, dz); if (d > 0.1) wish.set(dx / d, 0, dz / d).multiplyScalar(Math.min(lead.def.walk, d * 5)); else if (lp.look) lead.faceTo(this.W(...lp.look)); } // 就位的人自己站到岗位正中
    lead.move(dt, wish, !locked && inp.pressed('Space') && !this.maze.inside);
    if (moving) this.leavePosts();
    if (this.leaves.handInHand()) this.leaves.pull(dt); else g.updateFollowers(dt, false, () => false);
    this.spread(dt);
    for (const [id, a] of Object.entries(g.actors) as [CharId, Actor][]) {
      if (a === lead) continue; a.interWant = null; const p = this.posts.get(id);
      if (!g.squad.includes(id)) { const d = a.goal ? a.goal.clone().sub(a.pos) : null; if (d) d.y = 0; if (d && d.length() > 0.3) a.move(dt, d.normalize().multiplyScalar(a.def.run * 0.8), false); else { if (a.goal) a.holding = true; a.move(dt, new THREE.Vector3(), false); } a.pose = 'idle'; }
      if (p) { a.pose = a.holding ? p.pose : 'idle'; if (a.holding) a.interWant = p.inter ?? null; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
    }
  }
  /** 伙伴之间留一点距离，不站进同一个地方 */
  private spread(dt: number) {
    const L = this.g.followers().filter((a) => !a.goal); L.unshift(this.g.leader);
    for (let i = 1; i < L.length; i++) for (let j = 0; j < i; j++) { const a = L[i], b = L[j], p = a.pos, q = b.pos, r = 0.42 + (a.def.height + b.def.height) * 0.14; let dx = p.x - q.x, dz = p.z - q.z; const d = Math.hypot(dx, dz); if (d >= r || Math.abs(p.y - q.y) > 1) continue; if (d < 0.02) { dx = Math.cos(i * 2.4); dz = Math.sin(i * 2.4); } else { dx /= d; dz /= d; } const k = (r - d) * 34 * dt; a.vel.x += dx * k; a.vel.z += dz * k; if (j) { b.vel.x -= dx * k; b.vel.z -= dz * k; } }
  }
  private leavePosts() { const p = this.posts.get(this.g.active); if (p && this.dist(p.at) > 1.3) { this.unpost(this.g.active); this.now(this.g.active, '我先离开一下。', 1.4); } }
  private checkFalls(dt: number, part: Part) {
    const g = this.g;
    if (this.fallT > 0) {
      this.fallT -= dt; if (this.fallT <= 0.4 && this.fallen) { this.rescue(this.fallen, part); if (this.fallen === g.leader) g.crumbs = []; this.fallen = null; }
      if (this.fallT <= 0) { this.fallT = 0; g.ui.fade(false); } return;
    }
    for (const a of Object.values(g.actors)) if (a.pos.y < (part.wetY?.(a) ?? -2)) {
      if (a !== g.leader) { this.rescue(a, part); continue; }
      this.fallT = 0.8; this.fallen = a; g.ui.fade(true); this.err(); this.leaves.wet();
    }
  }
  private rescue(a: Actor, part: Part) {
    const st = this.s.stage, p = part.safe?.(a) ?? (st === 'lantern' ? SPAWN : st === 'maze' || st === 'lamps' || st === 'spirit' || st === 'done' ? LANDING : [2, 22] as XZ);
    a.teleport(this.W(p[0], p[1]), a.yaw);
  }
  private plainQ() {
    const T: Partial<Record<CharId, string>> = { tangtuan: '我力气大，有重活叫我！', hanhan: '我来安排大家。要一起动手的时候，按 F 让我喊口令。', paipai: '我看看……这里没什么特别的。', oudi: '这里没有要踢的东西。看见够不着的开关，就叫我！', jiaxun: '让我想想路线……现在还用不上。', jiashuo: '哪里要钻？我最会钻了！' };
    this.now(this.g.active, T[this.g.active] ?? '我看看……', 2);
  }

  // ======================= 提示：同一处试错 2 次或 40 秒没进展，自动给下一级；H 或「？」随时要 =======================
  hint() {
    const part = this.part(), st = part.step(), h = HINTS[st], [who, text] = h[Math.min(this.tier, 2)];
    this.now(who, text, 4.2);
    if (this.tier >= 1) { const p = part.target(st); if (p) { this.beacon.position.set(p[0], 3, p[1]); this.beaconT = 9; } }
    if (this.tier >= 2) part.help?.(st);
    this.lastHint = { step: st, tier: this.tier + 1 }; this.tier = Math.min(this.tier + 1, 2); this.idle = 0; this.errs = 0;
  }
  private tickHints(dt: number) {
    const st = this.part().step(); if (st !== this.stepNow) { this.stepNow = st; this.progress(); }
    if (this.panelEl || st === 'done' || st === 'watch') return;
    if (!this.g.ui.busy()) this.idle += dt; if (this.errs >= 2 || this.idle >= 40) this.hint();
  }
  private showKeys() {
    const k: [string, string][] = [], g = this.g;
    if (!this.boat.riding) { if (this.maze.inside) k.push(['W A S D', '爬']); else { k.push(['W A S D', '走'], ['Shift', '跑'], ['空格', '跳']); if (g.squad.length > 1) k.push([g.squad.map((_, i) => i + 1).join(' '), '换人']); } }
    this.side.keys(k); if (!this.side.race) { const m: [string, string][] = []; this.part().keys?.(m); for (const x of m) if (!k.some((y) => y[0] === x[0])) k.push(x); }
    g.ui.keys(hotKeys(k, this.tip, (key) => key !== 'F' || this.fNow())); // 同一个键只写一次，离得近的支线优先
  }

  // ======================= 面板 =======================
  panel(title: string, html: string, acts: Record<string, () => void>, kind: 'leaf' | 'water' | 'fine' = 'leaf') {
    if (!this.panelEl) {
      this.sfx('paper', { vol: 0.6 });
      (window as any).__qhdPanel = true; this.g.input.releaseLock?.();
    }
    this.panelEl = openPanel('ch3panel', title, html, Object.fromEntries(Object.entries(acts).map(([a, f]) => [a, () => { this.sfx('tick', { vol: 0.5 }); f(); }])), kind) as HTMLDivElement;
  }
  closePanel() { closePanel(); this.panelEl = null; (window as any).__qhdPanel = false; }
  get panelOpen() { return !!this.panelEl; }
  openNotes(page = 0, back: () => void = () => this.closePanel()) { this.panel('实验笔记', notesPage(this.s, page, this.side.html()) + '<div class="row end"><button data-a="close">合上笔记</button></div>', { p0: () => this.openNotes(0, back), p1: () => this.openNotes(1, back), p2: () => this.openNotes(2, back), close: back }, 'water'); }
  /** 试玩用：写一份那一段的存档，刷新后从开始画面进第三章就落在那里（会覆盖第三章进度） */
  jumps() { return jumpList(); }
  openJump() {
    const L = this.jumps(), acts: Record<string, () => void> = { close: () => this.closePanel() };
    L.forEach(([, sv], i) => { acts['j' + i] = () => { writeChapter('ch3', sv as unknown as Record<string, unknown>); this.g.noSave = true; try { history.replaceState(null, '', '#chapter-3'); } catch { /* */ } location.reload(); }; });
    this.panel('跳到某一段（试玩用）', jumpHtml('第三章', L.map(([n]) => n)), acts);
  }
  /** 现在按 F 就有用：喊到最后一声，或者球已经飞到灯边 */
  private fNow() { return this.boat.riding ? this.boat.riding.beat >= 3 : this.tower.relay ? this.tower.fNow : true; }
  finish() {
    if (this.s.stage === 'done') return; this.goto('done'); this.sfx('finish'); this.g.ui.clearLines(); this.result();
  }
  private result() {
    const n = 5 + this.s.leaves.length, next = chapterOpen(4) && !document.documentElement.dataset.ch3solo, g = this.g, s = this.s, m = Math.floor(s.time / 60), sec = Math.round(s.time % 60), S = s.side, all: CharId[] = [...SHORE, 'youyou', 'beibei', 'oudi', ...LAKE], solo = document.documentElement.dataset.ch3solo;
    this.panel('第三章完成！', finale(n >= 8 ? '八片光之叶，全都亮了！' : `已经亮了 ${n} 片光之叶！`, all, [...SHORE, 'youyou', 'beibei', ...s.leaves], [['lily', '叶子路'], ['boat', '过湖'], ['tower', '灯塔']], `小路灯 ${S.lamps.length}/6，岛之碎片 ${S.shards.length}/4。　用时 ${m ? `${m} 分 ` : ''}${sec} 秒`)
      + `<div class="row" style="justify-content:center">${next ? '<button data-a="ch4">去第四章</button>' : ''}<button data-a="stay" class="${next ? 'alt' : ''}">继续逛逛</button><button class="alt" data-a="notes">看实验笔记</button><button class="alt" data-a="again">再玩一次</button>${solo ? '' : '<button class="alt" data-a="ch1">回到第一章</button>'}</div>`, {
      ch4: () => { this.closePanel(); g.enterChapter('ch4'); }, stay: () => this.closePanel(), notes: () => this.openNotes(0, () => this.result()), ch1: () => { this.closePanel(); g.enterChapter('ch1'); },
      again: () => this.panel('从头再玩一次？', '<p class="q">这一章会从头开始，找到的小路灯和碎片也要重新找。</p><div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>', { no: () => this.result(), yes: () => { this.closePanel(); g.enterChapter('ch1'); writeChapter('ch3', FRESH3() as unknown as Record<string, unknown>); g.enterChapter('ch3'); } }) }, 'fine');
  }

  // ======================= 释放 =======================
  dispose() {
    this.closePanel(); this.tags.off(); dropTools(this.hud); this.art?.dispose(); this.art = null; this.side.dispose(); this.audio.dispose(); for (const p of this.parts) p.dispose?.();
    { const q = (window as any).__qhd; if (q && this.shotK > 0) delete q.camOverride; } this.night.restore(); const g = this.g; g.ui.gauge(null, null); g.ui.timed(null, null, 0, 0); g.ui.countEnd(); g.ui.bag([]); g.ui.theme(false); g.cinematic = null;
    if (this.cam && this.cam.dist > 5) this.cam.dist = 3.9;
    for (const c of this.cols) g.ph.remove(c); this.cols.clear();
    for (const a of this.extras) { a.dispose(g.ph); delete g.actors[a.def.id]; } this.extras = []; this.posts.clear();
    for (const id of SHORE) { const a = g.actors[id]; a.goal = null; a.holding = false; a.interWant = null; }
    for (const x of this.geos) x.dispose(); for (const x of this.mats) x.dispose(); this.geos.clear(); this.mats.clear();
  }
}
