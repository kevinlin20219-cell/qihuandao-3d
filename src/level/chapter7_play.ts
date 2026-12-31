// 第七章·不同的本领，点亮奇幻岛：整章流程（灰盒）。只管流程、移动、岗位、天色、存档、面板；每段怎么玩写在各自的文件里（见 ch7_state.ts 的 Part）。
// 依据：项目文档《第七章设计与任务单 v0.1》（用户 2026-12-26 13:49 确认，全按推荐）。
// 已定：八个人四组分在四座岛，互相送东西；派派第一个走进雾里；佑佑等八个人到齐才种；涵涵先问再喊；答错不惩罚；没有坏人。
import { noMirror } from '../light_pass';
import { Hold } from './ch5_hold';
import { Lamps } from './ch7_lamps';
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Game } from '../game';
import { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { readChapter, writeChapter } from '../runtime/chapter_save';
import { NO_CAM, type Ch7Shell } from './chapter7_shell';
import { ALL, BED, CROWN, DOOR, floorY, FRONT, ISLES, LATE, LEGS, POT, roomsAt, ROUND, SPAWN, TEAM, TRAIL, type IsleId, type XZ } from './ch7_layout';
import { FRESH7, ORDER, settle, type Ch7Save, type Ch7Stage, type Part, type Step } from './ch7_state';
import { SkyLook, type Sky } from './ch7_look';
import { Ch7Sound } from './ch7_sound';
import { Ball } from './ch7_ball';
import { Follow } from './ch7_follow';
import { Mist, Sprout } from './ch7_mist';
import { STAND, Teams } from './ch7_teams';
import { bake, bakeGroup } from './ch7_bake';
import { squat } from './ch3_pose';
import { Ch7Art } from './ch7_art';
import { Lead } from './ch7_lead';
import { Pit } from './ch7_pit';
import { Pairs } from './ch7_pairs';
import { Glass } from './ch7_glass';
import { flow, Wheel } from './ch7_wheel';
import { Cherry } from './ch7_cherry';
import { Gear } from './ch7_gear';
import { FogPart, MistWalk } from './ch7_fog';
import { Plant } from './ch7_plant';
import { Ring, Pull } from './ch7_pull';
import { Dawn } from './ch7_photo';
import { Side7 } from './ch7_side';
import { HINTS } from './ch7_hints';
import { notesPage } from './ch7_notes';
import { addPics, jumpList, PICS } from './ch7_hud';
import { closePanel, finale, MAP_BTN, openPanel, type Task } from '../ui2/ui2';
import { isleMap } from '../ui2/isle_map';
import { buildTools, dropTools, hotKeys, jumpHtml, Tags } from '../ui2/chapter_ui';

/** 演出的这一步要不要说话 */
const TALKS = /\.(now|then|talk)\(/;
const NEW: CharId[] = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'], BEAT = 0.95;
type Pose = 'push' | 'hold' | 'brace' | 'observe' | 'cheer' | 'idle';
interface Post { at: XZ; pose: Pose; look?: XZ }
interface Flight { from: THREE.Vector3; to: THREE.Vector3; t: number; dur: number; h: number; wait: number; done?: () => void }
interface Shout { t: number; beat: number; words: string[]; win: number; who: CharId; ok: () => void; miss: (early: boolean) => void }
const SKY: Record<Ch7Stage, Sky> = { lead: 'haze', pit: 'night', pairs: 'night', isles: 'night', fog: 'night', walk: 'white', plant: 'dawn', ring: 'dawn', pull: 'dawn', done: 'gold' };

export class Ch7Play {
  root: THREE.Group; sh: Ch7Shell; s: Ch7Save; O: THREE.Vector3; look7: SkyLook; snd: Ch7Sound; ball: Ball; mist: Mist; sprout: Sprout; lamps: Lamps; teams: Teams;
  lead: Lead; pit: Pit; pairs: Pairs; isle: { glass: Glass; wheel: Wheel; cherry: Cherry; gear: Gear }; fogPart: FogPart; mistWalk: MistWalk; plant: Plant; ring: Ring; pull: Pull; dawn: Dawn; side: Side7; parts: Part[];
  /** 守岗位的人：换成别人操作时留在原地接着做；自己走开 1.3 米就算离岗 */
  posts = new Map<CharId, Post>();
  /** 松不开手的人：换到他也走不动 */
  pins = new Map<CharId, string>();
  low = new Set<CharId>(); gone = new Set<CharId>();
  /** 小苗现在在哪：佑佑抱着、放在小温室的石台上、种在苗床里、不显示 */
  sproutAt: 'arms' | 'table' | 'bed' | 'off' = 'arms'; /** 谁抱着：开头是北北，还给佑佑以后一直是佑佑 */ sproutWho: CharId = 'youyou';
  private flights = new Map<CharId, Flight>(); private follow = new Follow(this); shout: Shout | null = null;
  private script: { t: number; steps: [number, () => void][]; said: boolean } | null = null;
  private extras: Actor[] = []; private geos = new Set<THREE.BufferGeometry>(); private mats = new Set<THREE.Material>(); private texs = new Set<THREE.Texture>(); private cols = new Set<RAPIER.Collider>();
  private hud: HTMLElement; private tip = ''; private tags: Tags; private panelEl: HTMLDivElement | null = null; private beacon: THREE.Mesh; private beaconT = 0; private over = false; private viewYaw: number | null = null; private viewSet = false; private pinT = 0;
  private stepNow: Step = 'walk'; private tier = 0; private idle = 0; private errs = 0; private lastObj = ''; private yaw0: number | null = 0; private jumped = false; running = false;
  lastHint: { step: Step; tier: number } | null = null; /** 正式美术；没有时就是灰盒 */ art: Ch7Art | null = null;

  constructor(public g: Game) {
    this.sh = g.ch7!; this.root = this.sh.root; this.O = this.sh.world(0, 0, 0);
    const raw = readChapter('ch7') as unknown as Ch7Save | null; this.s = settle(Object.assign(FRESH7(), raw && raw.v === 1 && ORDER.includes(raw.stage) ? raw : {}), (rot) => flow(rot).ok);
    addPics(); this.look7 = new SkyLook(this.root); this.snd = new Ch7Sound(this); this.ball = new Ball(this); this.mist = new Mist(this); this.sprout = new Sprout(this); this.lamps = new Lamps(this); this.teams = new Teams(this);
    this.beacon = new THREE.Mesh(this.track(new THREE.CylinderGeometry(0.35, 0.35, 6, 12, 1, true)), this.track(new THREE.MeshBasicMaterial({ color: 0xff9020, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, fog: false }))); this.root.add(this.beacon);
    for (const id of NEW) { const a = new Actor(CHARS[id], g.ph, g.scene, this.W(0, 80)); g.actors[id] = a; this.extras.push(a); (g as unknown as { loadCharModel?: (id: string) => void }).loadCharModel?.(id); }
    this.pit = new Pit(this); this.lead = new Lead(this); this.pairs = new Pairs(this); this.isle = { glass: new Glass(this), wheel: new Wheel(this), cherry: new Cherry(this), gear: new Gear(this) }; this.fogPart = new FogPart(this); this.mistWalk = new MistWalk(this); this.plant = new Plant(this); this.ring = new Ring(this); this.pull = new Pull(this); this.dawn = new Dawn(this); this.side = new Side7(this);
    for (const [k, L] of Object.entries(this.stills)) { const m = bake(this.group(k as 'sky' | 'land'), L, 'ch7_props_' + k); if (m) { this.track(m.geometry); this.track(m.material as THREE.Material); } } this.stills = { sky: [], land: [] }; this.merge(this.ball.mesh);
    this.parts = [this.lead, this.pit, this.pairs, this.isle.glass, this.isle.wheel, this.isle.cherry, this.isle.gear, this.fogPart, this.mistWalk, this.plant, this.ring, this.pull, this.dawn];
    g.ui.theme(true); this.hud = buildTools('ch7hud', { notes: () => this.openNotes(), hint: () => this.hint(), jump: () => this.openJump() }); this.tags = new Tags(() => Object.values(g.actors));
    addEventListener('keydown', this.onL, true); this.restore(); this.art = Ch7Art.start(this);
  }

  // ======================= 给各段用的小工具 =======================
  track<T extends THREE.BufferGeometry | THREE.Material | THREE.Texture>(x: T): T { if ((x as THREE.Material).isMaterial) this.mats.add(x as THREE.Material); else if ((x as THREE.Texture).isTexture) this.texs.add(x as THREE.Texture); else this.geos.add(x as THREE.BufferGeometry); return x; }
  std(c: number, em = 0, k = 0.5) { return this.track(new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, ...(em ? { emissive: em, emissiveIntensity: k } : {}) })); }
  glow(c: number, opacity = 1) { return this.track(new THREE.MeshBasicMaterial({ color: c, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 })); }
  /** 天上的东西挂 sky，地面的东西挂 land：不在那边时整块不画 */
  readonly sky = new THREE.Group(); readonly land = new THREE.Group();
  group(k: 'sky' | 'land') { const g = this[k]; if (!g.parent) this.root.add(g); return g; }
  mesh(geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = this.group('sky')) { const o = new THREE.Mesh(this.track(geo), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = !(m as THREE.MeshBasicMaterial).isMeshBasicMaterial; parent.add(o); return o; }
  box(x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number, em = 0, parent?: THREE.Object3D) { return this.mesh(new THREE.BoxGeometry(sx, sy, sz), this.std(c, em), x, y, z, parent); }
  private stills: { sky: THREE.Mesh[]; land: THREE.Mesh[] } = { sky: [], land: [] };
  /** 不会动的零件：先记下来，全部建好以后合成一个网格 */
  still<T extends THREE.Mesh>(o: T): T { this.stills[o.parent === this.land ? 'land' : 'sky'].push(o); return o; }
  merge(g: THREE.Object3D, ...keep: (THREE.Object3D | null)[]) { const m = bakeGroup(g, keep); if (m) { this.track(m.geometry); this.track(m.material as THREE.Material); } }
  tex(draw: (c: CanvasRenderingContext2D, t: THREE.CanvasTexture) => void, w: number, h: number) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const t = this.track(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace; draw(cv.getContext('2d')!, t); return t; }
  /** 一块小牌子（画布画的），永远朝着镜头 */
  sign(draw: (c: CanvasRenderingContext2D, t: THREE.CanvasTexture) => void, w: number, h: number, size: number, x: number, y: number, z: number, parent: THREE.Object3D = this.group('sky')) { const o = new THREE.Sprite(this.track(new THREE.SpriteMaterial({ map: this.tex(draw, w, h), transparent: true, depthWrite: false, fog: false }))); o.scale.set(size * (w / h), size, 1); o.position.set(x, y, z); parent.add(o); return noMirror(o); }
  /** 一张白底小图牌：画的是 ch7_hud 里的图 */
  picSign(names: string[], size: number, x: number, y: number, z: number, parent?: THREE.Object3D) {
    const n = names.length; return this.sign((c, t) => { c.fillStyle = '#b98f58'; c.beginPath(); c.roundRect(4, 8, 128 * n - 8, 116, 20); c.fill(); c.fillStyle = '#fdf6e4'; c.beginPath(); c.roundRect(4, 2, 128 * n - 8, 112, 20); c.fill(); names.forEach((q, i) => { const im = new Image(); im.onload = () => { c.drawImage(im, i * 128 + 10, 12, 108, 90); t.needsUpdate = true; }; im.src = 'data:image/svg+xml;utf8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="216" height="180" viewBox="0 0 48 40">${PICS[q]}</svg>`); }); }, 128 * n, 128, size, x, y, z, parent);
  }
  /** 只挡人、不挡镜头的碰撞盒 */
  col(x: number, y: number, z: number, sx: number, sy: number, sz: number, rot = 0) { const c = this.g.ph.box(this.sh.world(x, y, z), { x: sx, y: sy, z: sz }, rot); c.setCollisionGroups(NO_CAM); this.cols.add(c); return c; }
  uncol(c: RAPIER.Collider | null) { if (c && this.cols.delete(c)) this.g.ph.remove(c); }
  /** 局部坐标 → 世界坐标；不给高度就按那里的地面 */
  W(x: number, z: number, y = floorY(x, z) + 0.05) { return this.sh.world(x, y, z); }
  local(a: Actor = this.g.leader) { const q = a.pos; return new THREE.Vector3(q.x - this.O.x, q.y, q.z - this.O.z); }
  dist(p: XZ, a: Actor = this.g.leader) { const q = this.local(a); return Math.hypot(q.x - p[0], q.z - p[1]); }
  /** 光柱该多亮：镜头或人靠近就淡掉，不然钻进光里整个画面发黄 */
  beamK(p: XZ) { const c = (window as any).__qhd?.camera?.position, d = c ? Math.hypot(c.x - this.O.x - p[0], c.z - this.O.z - p[1]) : 9; return Math.max(0, Math.min(1, (d - 1.6) / 1.8)) * Math.max(0.25, Math.min(1, (this.dist(p) - 0.8) / 2)); }
  near(id: CharId, p: XZ, r: number) { return this.g.active === id && this.dist(p) < r; }
  place(id: CharId, p: XZ, yaw = Math.PI) { this.g.actors[id]?.teleport(this.W(p[0], p[1]), yaw); }
  now(who: CharId | null, text: string, dur = 2.6) { const u = this.g.ui; if (this.inScript && u.current && (u as unknown as { lineT: number }).lineT > 0.35) this.cuts.push(`${u.current.text} ← ${text}`); this.saidAt = performance.now(); u.say(who, text, dur, undefined, true); }
  /** 测试用：演出里被下一句打断的台词（应该一直是空的） */
  cuts: string[] = []; private inScript = false; private saidAt = -1e9;
  then(who: CharId | null, text: string, dur = 2.6) { this.g.ui.say(who, text, dur); }
  talk(lines: [CharId | null, string, number][]) { for (const [w, t, d] of lines) this.then(w, t, d); }
  /** 进度条：谁在做、做什么、做了多少；key = 要按的键，now = 就是现在按 */
  bar(text: string | null, frac = 0, who: CharId | null = null, key = '', now = false) { this.g.ui.gauge(who, text, Math.max(0, Math.min(1, frac)), key, now); }
  /** 任务卡用：这件事该 id 来做。不是现在这个人就先换人，就是他就说怎么做 */
  next(id: CharId, go: string) { const i = this.g.squad.indexOf(id); return this.g.active === id || i < 0 ? go : `按 [${i + 1}] 换${CHARS[id].name}`; }
  down(k: string) { return this.g.input.down(k); }
  err() { this.errs++; }
  progress() { this.tier = 0; this.idle = 0; this.errs = 0; }
  look(yaw: number) { this.yaw0 = yaw; }
  get cam() { return (window as any).__qhd?.cam as { yaw: number; pitch: number; dist: number; target: THREE.Vector3 } | undefined; }
  /** 自己摆镜头：要一直摆着就每帧都调一次；哪一帧没调，就还给游戏。yaw = 这时候往前走算朝哪边 */
  view(pos: THREE.Vector3, look: THREE.Vector3, yaw = 0) { const q = (window as any).__qhd; if (!q) return; q.camOverride = { pos: [pos.x + this.O.x, pos.y, pos.z + this.O.z], look: [look.x + this.O.x, look.y, look.z + this.O.z] }; this.over = this.viewSet = true; this.viewYaw = yaw; }
  private unview() { if (this.over) { delete (window as any).__qhd?.camOverride; this.over = false; this.viewYaw = null; } }
  snapCam() { this.cam?.target.copy(this.g.leader.pos).add(new THREE.Vector3(0, 1.2, 0)); }
  /** 换岛、换段的时候：镜头回到平常的高低和远近，跟到主角身后 */
  resetCam(yaw = 0, dist = 4.4) { const c = this.cam; if (c) { c.pitch = 0.32; c.dist = dist; } this.look(yaw); this.snapCam(); }
  /** L 键在主程序里是「太阳光晕」开关：这一章 L 是第三块石琴，先拦下来（离开时还原） */
  private lKey = false; private onL = (e: KeyboardEvent) => { if (e.code !== 'KeyL') return; e.stopImmediatePropagation(); if (!e.repeat) this.lKey = true; };
  pressed(k: string) { return k === 'KeyL' ? this.lKey : this.g.input.pressed(k); }
  goto(stage: Ch7Stage) { this.s.stage = stage; this.look7.set(SKY[stage]); this.save(); this.progress(); this.bag(); }
  part(): Part { return this.s.stage === 'isles' ? this.isle[this.s.isle] : this.parts.find((p) => p.stages.includes(this.s.stage) && !ISLES.some((k) => this.isle[k] === p)) ?? this.dawn; }
  past(st: Ch7Stage) { return ORDER.indexOf(this.s.stage) > ORDER.indexOf(st); }
  /** 一小段演出：隔几秒做一件事；期间不能走动 */
  play(steps: [number, () => void][]) { this.script = { t: 0, steps: steps.slice(), said: performance.now() - this.saidAt < 120 }; }
  get busy() { return !!this.side?.crown.end.on || !!this.script || this.flights.has(this.g.active) || !!this.g.cinematic; }
  isFlying(id: CharId) { return this.flights.has(id); }
  shot(from: [number, number, number], to: [number, number, number], look: [number, number, number], dur: number) { this.g.cinematic = { t: 0, dur, from: this.sh.world(...from), to: this.sh.world(...to), look: this.sh.world(...look) }; }
  /** 飘起来、滑下去：沿一道弧线到 to（局部坐标，带高度） */
  fly(id: CharId, to: [number, number, number], dur: number, h = 0.5, done?: () => void, wait = 0) { const a = this.g.actors[id]; if (this.posts.has(id)) this.unpost(id); a.goal = null; this.flights.set(id, { from: a.pos.clone(), to: this.sh.world(...to), t: 0, dur, h, wait, done }); }
  call(who: CharId, words: string[], win: number, ok: () => void, miss: (early: boolean) => void) { this.g.ui.clearLines(); this.shout = { t: -0.6, beat: 0, words, win, who, ok, miss }; }
  /** 支线做题时，搭档留在自己那边，不跟过来 */
  waits(id: CharId) { return !!this.side.on?.team.includes(id); }
  /** 小苗现在该有几片叶子：开头 3 片，修好一座岛加 1 片，八个人到齐才有第 8 片 */
  leavesNow() { const s = this.s; return s.stage === 'lead' || s.stage === 'pit' || s.stage === 'pairs' ? 3 : (this.past('plant') || (s.stage === 'plant' && s.pstep >= 3) ? 8 : 3 + ISLES.filter((k) => s.half[k] === 2).length); }
  bag() { const s = this.s, L: { icon: string; name: string; pic: string; n?: number }[] = []; if (!this.past('plant')) L.push({ icon: '', name: '小苗的叶子', pic: 'leaf', n: this.leavesNow() }); if (s.stage === 'isles' && s.vine && s.half.glass === 0) L.push({ icon: '', name: '长藤', pic: 'c7rope' }); this.g.ui.bag(L); }

  // ======================= 存档 =======================
  save() { if (this.g.noSave) return; writeChapter('ch7', this.s as unknown as Record<string, unknown>); }
  /** 换到天上 / 地面：两边只显示一块 */
  world(m: 'sky' | 'ground') { this.sh.mode(m); this.group('sky').visible = m === 'sky'; this.group('land').visible = m === 'ground'; }
  /** 大家站到大树前面（甲溯不来时除外） */
  gather(list: CharId[] = ALL, at: Record<CharId, XZ> = FRONT, yaw = Math.PI) { for (const id of list) { this.unpost(id); this.place(id, at[id], yaw); } }
  private restore() {
    const s = this.s, st = s.stage; for (const id of ALL) { const a = this.g.actors[id]; a.goal = null; a.holding = false; a.root.visible = true; }
    const ground = st === 'lead' || st === 'pit' || (st === 'ring' && s.slid) || st === 'pull' || st === 'done'; this.world(ground ? 'ground' : 'sky');
    for (const k of ISLES) { const on = s.half[k] === 2; this.sh.bridge(k, on, true); this.sh.isleLight(k, on); } this.sprout.set(this.leavesNow(), true); this.sproutAt = st === 'isles' || st === 'fog' ? 'table' : st === 'ring' || (st === 'plant' && s.pstep >= 5) ? 'bed' : st === 'pull' || st === 'done' ? 'off' : 'arms'; this.sprout.bare(this.sproutAt === 'bed');
    this.mist.set(st === 'walk' ? 'big' : ORDER.indexOf(st) > ORDER.indexOf('walk') ? 'cloud' : 'sleep'); this.sh.shine(st === 'done' ? 1 : this.past('plant') ? 0.35 : 0, true);
    if (st === 'isles' || st === 'fog') { for (const k of ISLES) TEAM[k].forEach((id, i) => this.place(id, STAND[k][i], Math.PI)); this.teams.go(s.isle, true); }
    this.look7.set(SKY[st], true); this.look7.update(0, true); this.resetCam(); for (const p of this.parts) p.restore();
    this.g.ui.leaves(ALL); this.bag();
  }

  // ======================= 队伍和岗位 =======================
  setSquad(ids: CharId[], active: CharId) { const g = this.g; g.squad = ids.slice(); g.observing = false; g.ui.observe(false); g.active = ids.includes(active) ? active : ids[0]; g.crumbs = []; for (const id of ids) { const a = g.actors[id]; if (a && !this.posts.has(id)) { a.goal = null; a.holding = false; } } g.ui.party(g.squad, g.active); this.repost(); }
  post(id: CharId, p: Post) { this.posts.set(id, p); const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
  unpost(id: CharId) { this.posts.delete(id); this.pins.delete(id); const a = this.g.actors[id]; if (a) { a.goal = null; a.holding = false; } }
  clearPosts() { for (const id of [...this.posts.keys()]) this.unpost(id); }
  /** 这个人在岗位上站好了没有 */
  manned(id: CharId) { const p = this.posts.get(id); return !!p && this.dist(p.at, this.g.actors[id]) < 0.8; }
  private repost() { for (const [id, p] of this.posts) if (this.g.active !== id) { const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; } }
  sw(id: CharId) { if (this.g.active === id) return; this.g.switchTo(id); this.repost(); if (this.cam && this.dist([this.cam.target.x - this.O.x, this.cam.target.z - this.O.z]) > 9) this.snapCam(); }
  /** 从 a 走到 b，眼下该朝哪里走（小苗的叶子就朝那边歪） */
  wayTo(a: THREE.Vector3, b: THREE.Vector3) { return this.follow.via(a, b)?.p ?? null; }
  /** 让不在队里的伙伴自己走过去 */
  send(id: CharId, p: XZ) { const a = this.g.actors[id]; a.goal = this.W(...p); a.holding = false; }

  /** 蹲、坐、举手都是在动画之后再掰骨头。有些骨头在站立动画里一动不动，动画不会把它写回来，掰过的角度会一帧帧叠上去。
   *  所以掰之前先记下来，下一帧动画开始前还原 */
  private kept = new Map<CharId, { o: THREE.Object3D; q: THREE.Quaternion; p: THREE.Vector3 }[]>();
  keepPose(id: CharId) { if (this.kept.has(id)) return; const L: { o: THREE.Object3D; q: THREE.Quaternion; p: THREE.Vector3 }[] = []; this.g.actors[id]?.model?.traverse((o) => { if ((o as THREE.Bone).isBone) L.push({ o, q: o.quaternion.clone(), p: o.position.clone() }); }); this.kept.set(id, L); }
  private unpose() { for (const L of this.kept.values()) for (const b of L) { b.o.quaternion.copy(b.q); b.o.position.copy(b.p); } this.kept.clear(); }

  // ======================= 主循环 =======================
  update(dt: number, t: number, camYaw: number) {
    if (this.yaw0 !== null && this.cam) { this.cam.yaw = this.yaw0; this.yaw0 = null; }
    this.viewSet = false; const g = this.g, inp = g.input, part = this.part(), panel = !!this.panelEl, locked = panel || this.busy || !!part.locked?.(); this.s.time += dt;
    if (!panel) {
      const own = !this.busy && !this.shout && !!part.key?.();
      if (!own && !this.busy && !this.shout) { for (let i = 0; i < g.squad.length; i++) if (inp.pressed('Digit' + (i + 1))) this.sw(g.squad[i]); if (inp.pressed('KeyG') && (this.s.stage === 'isles' || (this.s.stage === 'fog' && !this.fogPart.quiet))) this.teams.next(); }
      if (inp.pressed('Enter')) g.ui.skipLine();
      if (inp.pressed('KeyH')) this.hint(); if (inp.pressed('KeyN')) this.openNotes();
      if (this.shout) { if (inp.pressed('KeyF')) this.judge(); }
      else if (!this.panelEl && !this.busy && !own && this.part() === part) {
        if (inp.pressed('KeyQ') && !part.q?.()) this.plainQ();
        if (inp.pressed('KeyE') && !part.e?.()) this.dawn.free();
        if (inp.pressed('KeyF')) part.f?.();
      }
    } else if (inp.pressed('Escape')) this.closePanel();
    this.tickShout(dt); this.tickScript(dt); this.low.clear(); this.gone.clear();
    this.jumped = !locked && !this.shout && inp.pressed('Space'); this.walk(dt, camYaw, locked || !!this.shout); this.tickFlights(dt); this.checkFalls();
    this.unpose(); for (const a of Object.values(g.actors)) { a.sync(dt, t); a.setActiveLook(a === g.leader); }
    if (this.part() === part) part.update(dt, t);
    this.mist.update(dt); for (const p of this.parts) p.anim(dt, t); for (const p of this.parts) p.late?.(); for (const id of this.low) { const a = g.actors[id]; if (a && !this.flights.has(id)) this.keepPose(id), squat(a, a.def.height * 0.2, 0.5); } this.shy(); for (const a of Object.values(g.actors)) a.root.scale.setScalar(this.gone.has(a.def.id) ? 1e-4 : 1);
    this.ball.update(dt); this.ball.mesh.visible = !this.gone.has('oudi'); this.holdSprout(dt, t); this.lamps.update(dt, t); this.snd.update(dt); this.clearView(); this.look7.ground = this.under(); this.look7.update(dt); this.art?.update(dt, t); if (!this.viewSet) this.unview();
    if (this.beaconT > 0) { this.beaconT -= dt; (this.beacon.material as THREE.MeshBasicMaterial).opacity = Math.max(0, Math.min(0.42, this.beaconT * 0.2)) * (0.7 + Math.sin(t * 5) * 0.3); }
    this.lKey = false; this.tickHints(dt); this.showTask(); this.showKeys(); this.tags.tick(g.ui.current?.who, !this.panelOpen && !this.over);
  }
  /** 谁抱小苗，谁就双手抱住花盆（第五章的 Hold）；只有开头佑佑带路那段用自己的动作。Hold 认的是盆身中间，小苗的原点在盆底，所以中间垫一个空节点 */
  private grip = new THREE.Object3D(); private arms = new Hold(this.grip, 0.14, 0.9);
  private carry(dt: number) {
    const o = this.sprout.g, a = this.g.actors[this.sproutWho], p = this.local(a); if (!this.grip.parent) this.root.add(this.grip); if (this.gone.has(this.sproutWho)) o.visible = false; this.keepPose(this.sproutWho);
    if (this.arms.update(a, Math.min(0.1, dt), { cheer: a.pose === 'cheer', raise: this.sproutWho === 'youyou' ? this.pit.upK : 0 })) { o.quaternion.copy(this.grip.quaternion); o.scale.copy(this.grip.scale); o.position.set(0, -0.085 * o.scale.y, 0).applyQuaternion(o.quaternion).add(this.grip.position); }
    else { o.position.set(p.x + Math.sin(a.yaw) * 0.27, p.y + a.def.height * 0.46, p.z + Math.cos(a.yaw) * 0.27); o.rotation.set(0, a.yaw, 0); o.scale.setScalar(1); } // 人物模型还没好
  }
  private holdSprout(dt: number, t: number) {
    const o = this.sprout.g, w = this.sproutAt; o.visible = w !== 'off' && !(w === 'bed' && this.sh.place !== 'sky'); this.sprout.update(dt, t); if (w === 'arms' && this.s.stage === 'lead' && this.sproutWho === 'youyou') { o.rotation.set(0, 0, 0); this.lead.hold(o); if (this.gone.has('youyou')) o.visible = false; } else if (w === 'arms') this.carry(dt); // 开头佑佑带路：一只手托苗，保留原来的动作（用户 12-27 10:34）
    else if (w === 'table') { o.rotation.set(0, 0, 0); o.position.set(POT[0], 0.72, POT[1]); o.scale.setScalar(1); } else if (w === 'bed') { o.rotation.set(0, 0, 0); o.position.set(BED[0], 0.12, BED[1]); o.scale.setScalar(1.5); }
  }
  /** 演出的时候，谁贴着镜头、挡在镜头和要看的东西中间，就先藏一下 */
  private shy() {
    const c = this.g.cinematic; if (!c) return; const u = Math.min(1, c.t / c.dur), e = u * u * (3 - 2 * u), cam = new THREE.Vector3().lerpVectors(c.from, c.to, e), d = c.look.clone().sub(cam), L = d.length(); d.normalize();
    for (const a of Object.values(this.g.actors)) { const m = a.pos.clone().setY(a.pos.y + a.def.height * 0.6).sub(cam), k = m.dot(d), off = m.clone().addScaledVector(d, -k).length(); if (m.length() < 1.25 || (k > 0 && k < L * 0.55 && off < 0.5 + k * 0.06)) this.gone.add(a.def.id); }
  }
  /** 主角脚下反上来的颜色：雪地蓝白，樱花地粉，草地绿 */
  private under() { const p = this.local(), st = this.look7.sky; if (st === 'white' || st === 'haze') return null; const day = st === 'gold'; if (this.sh.place === 'sky') { if (Math.hypot(p.x + 20, p.z + 48) < 8.5) return 0xb4ccff; if (Math.hypot(p.x - 20, p.z + 12) < 8.5) return 0xc08aa6; } return day ? 0xb8d070 : 0x5f9a68; }
  /** 自己走路的时候，站在镜头跟前的伙伴先不画，免得后脑勺挡住画面；演出里不管 */
  private clearView() { const c = (window as any).__qhd?.camera?.position as THREE.Vector3 | undefined; if (!c) return; for (const a of Object.values(this.g.actors)) { if (!a.model) continue; const d = Math.hypot(a.pos.x - c.x, a.pos.y + 0.9 - c.y, a.pos.z - c.z), off = !this.busy && a !== this.g.leader && d < (a.model.visible ? 2.5 : 2.8); if (a.model.visible === off) { a.model.visible = !off; } } }
  private tickShout(dt: number) {
    const S = this.shout; if (!S) return; S.t += dt; const last = S.words.length - 1;
    while (S.beat <= last && S.t >= S.beat * BEAT) { this.g.ui.shout({ who: S.who, words: S.words, step: BEAT, win: S.win, key: 'F', again: 'F', tip: `数到「${S.words[last]}」再按`, now: '现在按！' }, S.beat); this.snd.beat(S.beat === last); this.snd.count(S.who, S.words[S.beat]); S.beat++; }
    if (S.t > last * BEAT + S.win) { this.g.ui.countEnd('miss'); this.shout = null; S.miss(false); }
  }
  private judge() { const S = this.shout!, d = S.t - (S.words.length - 1) * BEAT; if (S.t < 0) return; this.shout = null; if (d <= S.win && d >= -S.win) { this.g.ui.countEnd('ok'); S.ok(); } else { this.g.ui.countEnd('miss'); S.miss(d < 0); } }
  /** 演出的钟。有了配音以后，一句话可能比原来排的时间长：下一步要是也说话，就停下来等这一句说完，镜头也跟着多留一会儿 */
  private tickScript(dt: number) {
    const S = this.script; if (!S) return; const wait = S.said && S.steps.length > 0 && S.t + dt >= S.steps[0][0] && this.g.ui.busy() && TALKS.test(String(S.steps[0][1])); if (wait) { if (this.g.cinematic) this.g.cinematic.dur += dt; return; }
    S.t += dt; while (S.steps.length && S.t >= S.steps[0][0]) { const f = S.steps[0][1], talk = TALKS.test(String(f)); if (talk && S.said && this.g.ui.busy()) break; S.steps.shift(); if (talk) S.said = true; this.inScript = true; f(); this.inScript = false; }
    if (!S.steps.length && this.script === S) this.script = null;
  }
  private tickFlights(dt: number) {
    for (const [id, f] of [...this.flights]) {
      if (f.wait > 0) { f.wait -= dt; continue; } f.t += dt; const u = Math.min(1, f.t / f.dur), e = u * u * (3 - 2 * u), p = new THREE.Vector3().lerpVectors(f.from, f.to, e); p.y += 4 * u * (1 - u) * f.h; const a = this.g.actors[id], dx = f.to.x - f.from.x, dz = f.to.z - f.from.z; a.teleport(p, Math.hypot(dx, dz) > 0.3 ? Math.atan2(dx, dz) : a.yaw); a.pose = 'hold';
      if (u >= 1) { this.flights.delete(id); a.pose = 'idle'; f.done?.(); }
    }
  }
  private walk(dt: number, camYaw: number, locked: boolean) {
    const g = this.g, inp = g.input, lead = g.leader, yaw = this.over && this.viewYaw !== null ? this.viewYaw : camYaw, f = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw)), r = new THREE.Vector3(-f.z, 0, f.x), wish = new THREE.Vector3();
    if (!locked) {
      if (inp.down('KeyW') || inp.down('ArrowUp')) wish.add(f); if (inp.down('KeyS') || inp.down('ArrowDown')) wish.sub(f);
      if (inp.down('KeyD') || inp.down('ArrowRight')) wish.add(r); if (inp.down('KeyA') || inp.down('ArrowLeft')) wish.sub(r);
      const tw = (window as any).__qhdTestWish; if (tw) wish.set(tw.x, 0, tw.z); // 自动测试用：世界坐标方向
    }
    this.pinT = Math.max(0, this.pinT - dt); if (this.pins.has(g.active) && wish.lengthSq() > 0) { wish.set(0, 0, 0); if (this.pinT <= 0) { this.pinT = 4; this.now(g.active, this.pins.get(g.active)!, 1.8); } }
    const moving = wish.lengthSq() > 0; if (moving) wish.normalize();
    const lp = this.posts.get(g.active), run = inp.down('ShiftLeft') || inp.down('ShiftRight') || !!(window as any).__qhdTestRun, speed = (run ? lead.def.run : lead.def.walk) * (this.part().pace?.() ?? 1); this.running = run && moving;
    lead.pose = lp && !moving ? lp.pose : 'idle'; lead.interWant = null; lead.lockYaw = false; lead.pushMoving = false;
    wish.multiplyScalar(locked ? 0 : speed); if (lp && !moving) { const p = this.W(...lp.at), dx = p.x - lead.pos.x, dz = p.z - lead.pos.z, d = Math.hypot(dx, dz); if (d > 0.1) wish.set(dx / d, 0, dz / d).multiplyScalar(Math.min(lead.def.walk, d * 5)); else if (lp.look) lead.faceTo(this.W(...lp.look)); }
    if (!this.flights.has(g.active)) lead.move(dt, wish, this.jumped);
    if (moving && lp && this.dist(lp.at) > 1.3) { this.unpost(g.active); this.now(g.active, '我先离开一下。', 1.4); }
    this.follow.update(dt);
    for (const [id, a] of Object.entries(g.actors) as [CharId, Actor][]) {
      if (a === lead) continue; a.interWant = null; const p = this.posts.get(id);
      if (!g.squad.includes(id) && !this.flights.has(id)) { const w = new THREE.Vector3(); if (a.goal) this.follow.toGoal(a, this.local(a), null, w, dt); a.move(dt, w.multiplyScalar(a.def.run * 0.8), false); a.pose = 'idle'; }
      if (p) { a.pose = a.holding ? p.pose : 'idle'; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
    }
  }
  /** 真的穿出地图（正常不会）就放回这一段的起点 */
  private checkFalls() { for (const [id, a] of Object.entries(this.g.actors) as [CharId, Actor][]) if (!this.flights.has(id)) { const p = this.local(a), away = (this.sh.place === 'ground') !== (p.z > 30) && p.x < 200; if (p.y < -1.5 || away || !roomsAt(p.x, p.z, 0.8).length) this.place(id, this.safe(id)); } }
  safe(id: CharId): XZ {
    const s = this.s, st = s.stage; if (st === 'lead') { const c = TRAIL[s.leg === 0 ? 0 : LEGS[s.leg - 1].lamp].at, a = ALL.indexOf(id) * 0.8; return [c[0] + Math.sin(a) * 1.6, c[1] + Math.cos(a) * 1.6]; } if (st === 'pit') return [SPAWN[0] + (ALL.indexOf(id) % 4) - 1.5, SPAWN[1] - (ALL.indexOf(id) >> 2)]; if (CROWN.on) return [CROWN.at[0] + (ALL.indexOf(id) % 4 - 1.5) * 0.9, CROWN.at[1] + (ALL.indexOf(id) >> 2) * 0.9 + 0.6]; if (this.sh.place === 'ground') return [(ALL.indexOf(id) - 3.5) * 1.1, 76];
    if (st === 'isles' || st === 'fog') { const k = ISLES.find((q) => TEAM[q].includes(id))!; return STAND[k][TEAM[k].indexOf(id)]; } return st === 'plant' && id === 'jiashuo' && s.pstep < 2 ? LATE : FRONT[id];
  }
  private plainQ() { const T: Partial<Record<CharId, string>> = { tangtuan: '我先看看往哪边推。', paipai: '我看看……这里没有特别的。', jiaxun: '路在这边，我记着呢。', jiashuo: '低的地方我都看过啦。', youyou: '书上没写这个。', beibei: '我听听……好安静。', oudi: '球在我脚边呢！', hanhan: '大家都还好吗？' }; this.now(this.g.active, T[this.g.active] ?? '我看看……', 2); }

  // ======================= 提示：同一处试错 2 次或 40 秒没进展，自动给下一级；H 或「？」随时要 =======================
  hint() {
    const part = this.part(), st = part.step(), h = HINTS[st], [who, text] = h[Math.min(this.tier, 2)]; const far = this.s.stage === 'isles' && !this.g.squad.includes(who); if (far) this.snd.horn();
    this.now(who, st === 'wait' && this.tier < 2 ? text.replace('*', ['水', '长藤', '灯光', '歌声'][ISLES.indexOf(this.s.isle)]) : text, 4.2);
    if (this.tier >= 1) { const p = part.target(st); if (p) { this.beacon.position.set(p[0], floorY(p[0], p[1]) + 3, p[1]); this.beaconT = 9; } }
    if (this.tier >= 2) part.help?.(st);
    this.lastHint = { step: st, tier: this.tier + 1 }; this.tier = Math.min(this.tier + 1, 2); this.idle = 0; this.errs = 0;
  }
  private tickHints(dt: number) {
    const st = this.part().step(); if (st !== this.stepNow) { this.stepNow = st; this.progress(); }
    if (this.panelEl || this.shout || this.busy || st === 'done' || st === 'watch' || st === 'd_free' || st === 'v_find' || st === 'v_down' || st === 'v_arch' || st === 'v_top') return;
    if (this.g.ui.busy()) return; this.idle += dt; if (this.errs >= 2 || this.idle >= 40) this.hint();
  }
  private showKeys() {
    const k: [string, string][] = [], g = this.g, part = this.part();
    if (this.shout) k.push(['F', this.shout.words[this.shout.words.length - 1]]);
    else if (!this.busy) { if (!part.locked?.()) k.push(['W A S D', '走'], ['Shift', '跑'], ['空格', '跳']); if (g.squad.length > 1) k.push([g.squad.map((_, i) => i + 1).join(' '), '换人']); if (this.s.stage === 'isles' || (this.s.stage === 'fog' && !this.fogPart.quiet)) k.push(['G', '换岛']); part.keys?.(k); }
    g.ui.keys(hotKeys(k, this.tip, (key) => key !== 'F' || (this.shout ? this.shout.beat >= this.shout.words.length : part.fNow?.() ?? true)));
  }
  /** 四岛小图：演出镜头里、甲溯在齿轮洞里先收起来（会挡住要看的东西），内容也先不换；镜头一回来，刚亮的那座岛正好跳给孩子看 */
  private showMap() {
    const st = this.s.stage; if (st !== 'isles' && st !== 'fog') { isleMap(null); return; }
    const off = !!this.g.cinematic || (this.s.isle === 'gear' && !!this.isle.gear.inside && this.g.active === 'jiashuo'); if (!off) isleMap(this.teams.map());
    const el = document.getElementById('isles'); if (el) { el.style.transition = 'opacity .25s'; el.style.opacity = off ? '0' : '1'; }
  }
  private showTask() { const part = this.part(), T: Task = { ...part.task(part.step()) }; if (this.shout) T.tip = `数到「${this.shout.words[this.shout.words.length - 1]}」，就按 [F]`; this.showMap(); this.tip = T.tip ?? ''; const k = JSON.stringify(T); if (k !== this.lastObj) { this.lastObj = k; this.g.ui.task(T); } }

  // ======================= 面板 =======================
  panel(title: string, html: string, acts: Record<string, () => void>, kind: 'leaf' | 'water' | 'fine' = 'leaf') { if (!this.panelEl) { (window as any).__qhdPanel = true; this.g.input.releaseLock?.(); } this.panelEl = openPanel('ch7panel', title, html, acts, kind) as HTMLDivElement; }
  closePanel() { closePanel(); this.panelEl = null; (window as any).__qhdPanel = false; }
  get panelOpen() { return !!this.panelEl; }
  sfx(n: string) { if (n !== 'try') this.snd.good(); }
  openNotes(page = 0, back: () => void = () => this.closePanel()) { this.panel('实验笔记', notesPage(this.s, page, this.side) + '<div class="row end"><button data-a="close">合上笔记</button></div>', { p0: () => this.openNotes(0, back), p1: () => this.openNotes(1, back), p2: () => this.openNotes(2, back), close: back }); }
  /** 试玩用：写一份那一段的存档，刷新后从开始画面进第七章就落在那里（会覆盖第七章进度） */
  jumps() { return jumpList(); }
  openJump() {
    const L = this.jumps(), acts: Record<string, () => void> = { close: () => this.closePanel() };
    L.forEach(([, sv], i) => { acts['j' + i] = () => { writeChapter('ch7', sv as unknown as Record<string, unknown>); this.g.noSave = true; try { history.replaceState(null, '', '#chapter-7'); } catch { /* */ } location.reload(); }; });
    this.panel('跳到某一段（试玩用）', jumpHtml('第七章', L.map(([n]) => n)).replace('再点「第七章」', document.documentElement.dataset.ch7solo ? '再点「继续冒险」' : '再点「第七章」'), acts);
  }
  result() {
    const more = this.side.left(), g = this.g, m = Math.floor(this.s.time / 60), sec = Math.round(this.s.time % 60), solo = document.documentElement.dataset.ch7solo;
    this.panel('第七章完成！', finale('八片光之叶，都回到大树上了！', ALL, ALL, [['c7tree', '大树回家'], ['leaf', '种下小苗'], ['c7photo', '八人合影']], `奇幻岛亮了。用时 ${m ? `${m} 分 ` : ''}${sec} 秒`)
      + (more ? `<div class="ch7more" style="text-align:center;border:calc(2px*var(--u)) solid #e0a63c;background:#fff3cf;border-radius:calc(10px*var(--u));padding:calc(10px*var(--u)) calc(16px*var(--u));margin:calc(4px*var(--u)) 0 calc(12px*var(--u))"><div style="font-size:calc(23px*var(--u));font-weight:700;color:#9a5a10;line-height:1.4">支线任务已开启！</div><div style="line-height:1.5">${more}</div></div>` : '')
      + `<div class="row" style="justify-content:center"><button data-a="stay">继续逛逛</button><button class="alt" data-a="notes">看实验笔记</button><button class="alt" data-a="again">再玩一次</button>${solo ? '' : MAP_BTN}</div>`, {
      stay: () => { this.closePanel(); this.side.invite(); }, notes: () => this.openNotes(0, () => this.result()), ch1: () => { this.closePanel(); g.enterChapter('ch1'); },
      again: () => this.panel('从头再玩一次？', `<p class="q">这一章会从头开始。</p>${this.s.side.shards.length ? '<p>拿到的碎片和投影灯，都还在。</p>' : ''}<div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>`, { no: () => this.result(), yes: () => { this.closePanel(); g.enterChapter('ch1'); writeChapter('ch7', { ...FRESH7(), side: { ...this.s.side, sky: false } } as unknown as Record<string, unknown>); g.enterChapter('ch7'); } }) }, 'fine');
  }

  // ======================= 释放 =======================
  dispose() {
    for (const a of Object.values(this.g.actors)) if (a.model) a.model.visible = true;
    removeEventListener('keydown', this.onL, true); this.unpose(); this.closePanel(); this.unview(); this.tags.off(); dropTools(this.hud); for (const p of this.parts) p.dispose?.(); this.mist.dispose(); this.lamps.dispose(); this.side.crown.dispose(); this.snd.dispose(); this.art?.dispose(); this.look7.dispose();
    const g = this.g; g.ui.gauge(null, null); g.ui.countEnd(); g.ui.bag([]); isleMap(null); g.ui.fade(false); g.ui.theme(false); g.cinematic = null; if (this.cam && this.cam.dist > 5) this.cam.dist = 4.2;
    for (const c of this.cols) g.ph.remove(c); this.cols.clear();
    for (const a of this.extras) { // actor.dispose 只放主贴图：法线、粗糙度等贴图和骨骼贴图在这里一起放掉
      a.root.traverse((o) => { const m = o as THREE.SkinnedMesh; if (!m.isMesh) return; m.skeleton?.dispose(); for (const mt of ([] as THREE.Material[]).concat(m.material)) for (const v of Object.values(mt)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose(); }); a.dispose(g.ph); delete g.actors[a.def.id]; } this.extras = []; this.posts.clear(); this.pins.clear(); this.flights.clear();
    for (const id of ['tangtuan', 'hanhan', 'paipai'] as CharId[]) { const a = g.actors[id]; a.goal = null; a.holding = false; a.interWant = null; a.root.visible = true; a.root.scale.setScalar(1); }
    for (const x of this.geos) x.dispose(); for (const x of this.mats) x.dispose(); for (const x of this.texs) x.dispose(); this.geos.clear(); this.mats.clear(); this.texs.clear();
  }
}
void DOOR; void ROUND; export type { IsleId };
