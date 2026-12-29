// 第六章·云顶双锁水源站（雪山）：整章流程（灰盒）。只管流程、移动、岗位、滚雪球、天色、存档、面板；每段怎么玩写在各自的文件里（见 ch6_state.ts 的 Part）。
// 依据：项目文档《第六章设计与任务单 v0.1》（用户 2026-12-26 确认，全按推荐；10:03 加佑佑驾雪橇，10:10 定双锁石门的哈气、扫雪保留）。
// 已定：汤团推理、派派观察；四人一队（汤团、派派、甲寻、甲溯），涵涵守木屋；甲寻第一次喊口令；答错不惩罚；风只会把人滚成雪球。
import { noMirror } from '../light_pass';
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Game } from '../game';
import { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { readChapter, writeChapter } from '../runtime/chapter_save';
import { NO_CAM, type Ch6Shell } from './chapter6_shell';
import { ALL, FOUR, floorY, HOME, HOME_AT, HOME_G, roomsAt, SPAWN, WALLS, WIND, type XZ } from './ch6_layout';
import { FRESH6, ORDER, type Ch6Save, type Ch6Stage, type Part, type Step } from './ch6_state';
import { SnowLook, type Sky } from './ch6_look';
import { Flakes, Prints, Scarves, Snowballs } from './ch6_fx';
import { Ch6Sound } from './ch6_sound';
import { Ball } from './ch6_ball';
import { Follow } from './ch6_follow';
import { bake, bakeGroup } from './ch6_bake';
import { squat } from './ch3_pose';
import { Arrive } from './ch6_arrive';
import { Tracks } from './ch6_tracks';
import { Crack } from './ch6_crack';
import { Windows } from './ch6_windows';
import { Mend } from './ch6_mend';
import { Court } from './ch6_court';
import { Towers } from './ch6_towers';
import { Bridge } from './ch6_bridge';
import { Carry } from './ch6_carry';
import { Sled } from './ch6_sled';
import { Giant } from './ch6_giant';
import { Locks } from './ch6_locks';
import { Water } from './ch6_water';
import { Ch6Art } from './ch6_art';
import { FRESH_SIDE6, Side, writeSide } from './ch6_side';
import { HINTS } from './ch6_hints';
import { notesPage } from './ch6_notes';
import { addPics, jumpList } from './ch6_hud';
import { closePanel, DO_NOW, finale, MAP_BTN, openPanel, type Task } from '../ui2/ui2';
import { buildTools, chapterOpen, dropTools, hotKeys, jumpHtml, Tags } from '../ui2/chapter_ui';

const NEW: CharId[] = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'], BEAT = 0.95;
type Pose = 'push' | 'hold' | 'brace' | 'idle';
interface Post { at: XZ; pose: Pose; look?: XZ }
interface Flight { from: THREE.Vector3; to: THREE.Vector3; t: number; dur: number; h: number; roll: boolean; done?: () => void }
interface Shout { t: number; beat: number; words: string[]; win: number; who: CharId; ok: () => void; miss: (early: boolean) => void }
/** 演出里会说话的那几步（看源码里有没有调用） */
const TALKS = /\.(now|then|talk)\(|\.got\(/;
const SKY: Record<Ch6Stage, Sky> = { arrive: 'day', tracks: 'day', crack: 'day', windows: 'day', mend: 'gold', court: 'day', towers: 'day', bridge: 'storm', sled: 'dusk', giant: 'dusk', locks: 'dusk', water: 'night', done: 'night' };

export class Ch6Play {
  root: THREE.Group; sh: Ch6Shell; s: Ch6Save; O: THREE.Vector3; look6: SnowLook; fx: Flakes; prints: Prints; balls: Snowballs; scarf: Scarves; snd: Ch6Sound; ball: Ball;
  arrive: Arrive; tracks: Tracks; crack: Crack; windows: Windows; mend: Mend; court: Court; towers: Towers; bridge: Bridge; sled: Sled; giant: Giant; locks: Locks; water: Water; parts: Part[];
  /** 守岗位的人：换成别人操作时留在原地接着做；自己走开 1.3 米就算离岗 */
  posts = new Map<CharId, Post>();
  /** 松不开手的人（汤团顶着门、甲溯按着下锁）：换到他也走不动 */
  pins = new Map<CharId, string>();
  /** 这一刻蹲着的人 */
  low = new Set<CharId>();
  /** 这一刻先藏起来的人：裹进雪球里、挡着镜头、镜头正对着模子或锁盘 */
  gone = new Set<CharId>();
  private flights = new Map<CharId, Flight>(); private follow = new Follow(this); shout: Shout | null = null;
  private script: { t: number; steps: [number, () => void][]; said: boolean } | null = null;
  private extras: Actor[] = []; private geos = new Set<THREE.BufferGeometry>(); private mats = new Set<THREE.Material>(); private texs = new Set<THREE.Texture>(); private cols = new Set<RAPIER.Collider>();
  private hud: HTMLElement; private tip = ''; private tags: Tags; private panelEl: HTMLDivElement | null = null; private beacon: THREE.Mesh; private beaconT = 0; private over = false; private pinT = 0;
  private stepNow: Step = 'walk'; private tier = 0; private idle = 0; private errs = 0; private lastObj = ''; private yaw0: number | null = 0;
  running = false; private jumped = false;
  lastHint: { step: Step; tier: number } | null = null;

  constructor(public g: Game) {
    this.sh = g.ch6!; this.root = this.sh.root; this.O = this.sh.world(0, 0, 0);
    const raw = readChapter('ch6') as unknown as Ch6Save | null; this.s = Object.assign(FRESH6(), raw && raw.v === 1 && ORDER.includes(raw.stage) ? raw : {});
    DO_NOW.tangtuan = '动脑筋'; DO_NOW.jiaxun = '喊口令'; // 这一章的本领说法，离开时还原
    addPics(); this.look6 = new SnowLook(this.root); this.fx = new Flakes(this); this.prints = new Prints(this); this.balls = new Snowballs(this); this.scarf = new Scarves(this); this.snd = new Ch6Sound(this); this.ball = new Ball(this);
    this.beacon = new THREE.Mesh(this.track(new THREE.CylinderGeometry(0.35, 0.35, 6, 12, 1, true)), this.track(new THREE.MeshBasicMaterial({ color: 0xff9020, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, fog: false }))); this.root.add(this.beacon);
    for (const id of NEW) { const a = new Actor(CHARS[id], g.ph, g.scene, this.W(0, 48)); g.actors[id] = a; this.extras.push(a); (g as unknown as { loadCharModel?: (id: string) => void }).loadCharModel?.(id); }
    this.arrive = new Arrive(this); this.tracks = new Tracks(this); this.crack = new Crack(this); this.windows = new Windows(this); this.mend = new Mend(this); this.court = new Court(this); this.towers = new Towers(this); this.bridge = new Bridge(this); this.sled = new Sled(this); this.giant = new Giant(this); this.locks = new Locks(this); this.water = new Water(this);
    { const m = bake(this.root, this.stills, 'ch6_stills'); if (m) { this.track(m.geometry); this.track(m.material as THREE.Material); } this.stills = []; } this.merge(this.ball.mesh);
    this.parts = [this.arrive, this.tracks, this.crack, this.windows, this.mend, this.court, this.towers, this.bridge, this.sled, this.giant, this.locks, this.water];
    g.ui.theme(true); this.hud = buildTools('ch6hud', { notes: () => this.openNotes(), hint: () => this.hint(), jump: () => this.openJump() }); this.tags = new Tags(() => Object.values(g.actors));
    this.side = new Side(this); this.restore(); this.art = Ch6Art.start(this);
  }
  art: Ch6Art | null = null; carry = new Carry(this); /** 支线 */ side!: Side;

  // ======================= 给各段用的小工具 =======================
  track<T extends THREE.BufferGeometry | THREE.Material | THREE.Texture>(x: T): T { if ((x as THREE.Material).isMaterial) this.mats.add(x as THREE.Material); else if ((x as THREE.Texture).isTexture) this.texs.add(x as THREE.Texture); else this.geos.add(x as THREE.BufferGeometry); return x; }
  std(c: number, em = 0, k = 0.5) { return this.track(new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, ...(em ? { emissive: em, emissiveIntensity: k } : {}) })); }
  glow(c: number, opacity = 1) { return this.track(new THREE.MeshBasicMaterial({ color: c, transparent: opacity < 1, opacity, depthWrite: opacity >= 1 })); }
  mesh(geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = this.root) { const o = new THREE.Mesh(this.track(geo), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = !(m as THREE.MeshBasicMaterial).isMeshBasicMaterial; parent.add(o); return o; }
  box(x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number, em = 0, parent?: THREE.Object3D) { return this.mesh(new THREE.BoxGeometry(sx, sy, sz), this.std(c, em), x, y, z, parent); }
  /** 不会动的零件：先记下来，全部建好以后合成一个网格 */
  private stills: THREE.Mesh[] = []; still<T extends THREE.Mesh>(o: T): T { this.stills.push(o); return o; }
  /** 一组东西里不会动的零件合成一个网格；keep 里的留着 */
  merge(g: THREE.Object3D, ...keep: (THREE.Object3D | null)[]) { const m = bakeGroup(g, keep); if (m) { this.track(m.geometry); this.track(m.material as THREE.Material); } }
  /** 画布贴图 */
  tex(draw: (c: CanvasRenderingContext2D) => void, w: number, h: number) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d')!); const t = this.track(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace; return t; }
  /** 一块小牌子（画布画的），永远朝着镜头 */
  sign(draw: (c: CanvasRenderingContext2D) => void, w: number, h: number, size: number, x: number, y: number, z: number, parent: THREE.Object3D = this.root) { const o = new THREE.Sprite(this.track(new THREE.SpriteMaterial({ map: this.tex(draw, w, h), transparent: true, depthWrite: false, fog: false }))); o.scale.set(size * (w / h), size, 1); o.position.set(x, y, z); parent.add(o); return noMirror(o); }
  /** 只挡人、不挡镜头的碰撞盒 */
  col(x: number, y: number, z: number, sx: number, sy: number, sz: number, rot = 0) { const c = this.g.ph.box(this.sh.world(x, y, z), { x: sx, y: sy, z: sz }, rot); c.setCollisionGroups(NO_CAM); this.cols.add(c); return c; }
  uncol(c: RAPIER.Collider | null) { if (c && this.cols.delete(c)) this.g.ph.remove(c); }
  /** 局部坐标 → 世界坐标；不给高度就按那里的地面 */
  W(x: number, z: number, y = floorY(x, z) + 0.05) { return this.sh.world(x, y, z); }
  local(a: Actor = this.g.leader) { const q = a.pos; return new THREE.Vector3(q.x - this.O.x, q.y, q.z - this.O.z); }
  dist(p: XZ, a: Actor = this.g.leader) { const q = this.local(a); return Math.hypot(q.x - p[0], q.z - p[1]); }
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
  err() { this.errs++; }
  progress() { this.tier = 0; this.idle = 0; this.errs = 0; }
  look(yaw: number) { this.yaw0 = yaw; }
  get cam() { return (window as any).__qhd?.cam as { yaw: number; pitch: number; dist: number; target: THREE.Vector3 } | undefined; }
  /** 自己摆镜头（接水管时用）；不传 = 还给游戏 */
  view(pos?: THREE.Vector3, look?: THREE.Vector3) { const q = (window as any).__qhd; if (!q) return; if (pos && look) { q.camOverride = { pos: [pos.x + this.O.x, pos.y, pos.z + this.O.z], look: [look.x + this.O.x, look.y, look.z + this.O.z] }; this.over = true; } else if (this.over) { delete q.camOverride; this.over = false; } }
  goto(stage: Ch6Stage) { this.s.stage = stage; this.look6.set(SKY[stage]); this.save(); this.progress(); this.bag(); }
  part(): Part { return this.parts.find((p) => p.stages.includes(this.s.stage)) ?? this.water; }
  past(st: Ch6Stage) { return ORDER.indexOf(this.s.stage) > ORDER.indexOf(st); }
  /** 一小段演出：隔几秒做一件事；期间不能走动 */
  play(steps: [number, () => void][]) { this.script = { t: 0, steps: steps.slice(), said: performance.now() - this.saidAt < 120 }; }
  get busy() { return !!this.script || this.flights.has(this.g.active) || !!this.g.cinematic; }
  isFlying(id: CharId) { return this.flights.has(id); }
  shot(from: [number, number, number], to: [number, number, number], look: [number, number, number], dur: number) { this.g.cinematic = { t: 0, dur, from: this.sh.world(...from), to: this.sh.world(...to), look: this.sh.world(...look) }; }
  /** 被风吹走：裹成一个小雪球滚过去；roll = false 时只是滑过去 */
  float(id: CharId, to: XZ, dur: number, h = 0.5, done?: () => void, roll = true) { const a = this.g.actors[id]; if (this.posts.has(id)) this.unpost(id); this.flights.set(id, { from: a.pos.clone(), to: this.W(...to), t: 0, dur, h, roll, done }); }
  /** 不裹成雪球、飞到任意高的地方（上检修台） */
  fly(id: CharId, to: THREE.Vector3, dur: number, h: number, done?: () => void, roll = false) { if (this.posts.has(id)) this.unpost(id); this.flights.set(id, { from: this.g.actors[id].pos.clone(), to: to.clone(), t: 0, dur, h, roll, done }); }
  call(who: CharId, words: string[], win: number, ok: () => void, miss: (early: boolean) => void) { this.g.ui.clearLines(); this.shout = { t: -0.6, beat: 0, words, win, who, ok, miss }; }
  /** 风口广场的风停了，大家都能进 */
  calm() { return this.court.done; }
  /** 背包：从存档算出来，全队共用 */
  bag() {
    const s = this.s, L: { icon: string; name: string; pic: string; n?: number }[] = [], add = (pic: string, name: string, n?: number) => L.push({ icon: '', name, pic, n });
    if (s.book) add('c6book', '推理本'); if (s.frost.length === 3 && !this.past('windows')) add('c6view', '画本'); if (s.pages.length && !this.past('towers')) add('c6page', '日记', s.pages.length); if (this.past('arrive')) add('c6map', '旧水路图'); if (this.side?.s.toy) add('c6toy', '小风车'); this.g.ui.bag(this.sled?.tour || (this.side?.store.cab ?? -1) >= 0 ? [] : L);
  }
  waits(id: CharId) { return id === 'tangtuan' && this.court.stays(); }

  // ======================= 存档 =======================
  save() { if (this.g.noSave) return; writeChapter('ch6', this.s as unknown as Record<string, unknown>); }
  /** 把四个人摆成一小群：自己操作的站前面 */
  row(p: XZ, lead: CharId, yaw = Math.PI) { const nar = p[1] < -19.5 && p[1] > -58, OFF: XZ[] = [[0, 0], [-1.15, 0.45], [1.15, 0.5], nar ? [-0.5, 1.45] : [-2.15, 0.15]]; /* 桥上窄，才排两排；别处站成一弯，小个子不被挡住 */ [lead, ...FOUR.filter((id) => id !== lead)].forEach((id, i) => { if (!this.posts.has(id)) this.place(id, [p[0] + OFF[i][0], p[1] + OFF[i][1]], yaw); }); }
  private restore() {
    const s = this.s, st = s.stage; for (const id of ALL) { const a = this.g.actors[id]; a.goal = null; a.holding = false; a.root.visible = true; }
    const lead: CharId = ({ arrive: 'tangtuan', tracks: 'paipai', crack: 'paipai', windows: 'paipai', mend: 'tangtuan', court: 'tangtuan', towers: 'tangtuan', bridge: 'jiaxun', sled: 'youyou', giant: 'paipai', locks: 'jiaxun', water: 'tangtuan', done: 'tangtuan' } as Record<Ch6Stage, CharId>)[st];
    const w = s.wall, D: Record<Ch6Stage, XZ> = { arrive: s.met ? [-1.4, 43] : SPAWN, tracks: [0, 34.2], crack: [2.6, 28.4], windows: [8.4, 26.6], mend: [-4.6, 25], court: [0, 12.4], towers: [2.2, -1.6], bridge: w ? [WIND[w - 1] * 1.2, WALLS[w - 1]] : [0, -23.4], sled: [0, -60.2], giant: [0, -62.4], locks: [0.6, -68.4], water: [0, -69], done: [0, -69] };
    this.row(D[st], st === 'sled' ? 'jiaxun' : lead); this.setSquad(st === 'sled' ? ['youyou'] : FOUR, lead);
    HOME.forEach((id, i) => this.place(id, this.past('sled') ? HOME_G[i] : st === 'arrive' && !s.met ? [(i % 2 ? 1 : -1) * (1.7 + (i > 1 ? 0.8 : 0)), 47.4 - Math.floor(i / 2) * 1.3] : HOME_AT[i], this.past('sled') ? Math.PI : Math.PI * 0.8));
    this.sh.gate('yard', s.book, true); this.sh.gate('wheel1', s.mended, true); this.sh.gate('court', this.past('court'), true); this.sh.gate('wheel2', this.past('towers'), true); this.sh.gate('bridge', this.past('towers'), true); this.sh.gate('door', s.open, true);
    this.look6.set(SKY[st], true); this.look6.update(0, true); this.art?.snap(); for (const p of this.parts) p.restore(); this.side.restore();
    this.g.ui.leaves(['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo']); this.bag(); if (this.cam) this.cam.dist = 4.2;
  }

  // ======================= 队伍和岗位 =======================
  setSquad(ids: CharId[], active: CharId) { const g = this.g; g.squad = ids.slice(); g.observing = false; g.ui.observe(false); g.active = ids.includes(active) ? active : ids[0]; g.crumbs = []; for (const id of ids) { const a = g.actors[id]; if (a && !this.posts.has(id)) { a.goal = null; a.holding = false; } } g.ui.party(g.squad, g.active); this.repost(); }
  post(id: CharId, p: Post) { this.posts.set(id, p); const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
  unpost(id: CharId) { this.posts.delete(id); this.pins.delete(id); const a = this.g.actors[id]; if (a) { a.goal = null; a.holding = false; } }
  clearPosts() { for (const id of [...this.posts.keys()]) this.unpost(id); }
  /** 这个人在岗位上站好了没有 */
  manned(id: CharId) { const p = this.posts.get(id); return !!p && this.dist(p.at, this.g.actors[id]) < 0.8; }
  private repost() { for (const [id, p] of this.posts) if (this.g.active !== id) { const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; } }
  sw(id: CharId) { if (this.g.active === id) return; this.g.switchTo(id); this.repost(); if (this.cam && this.dist([this.cam.target.x - this.O.x, this.cam.target.z - this.O.z]) > 9) this.cam.target.copy(this.g.leader.pos).add(new THREE.Vector3(0, 1.2, 0)); }
  /** 让不在队里的伙伴自己走过去 */
  send(id: CharId, p: XZ) { const a = this.g.actors[id]; a.goal = this.W(...p); a.holding = false; }

  // ======================= 主循环 =======================
  update(dt: number, t: number, camYaw: number) {
    if (this.yaw0 !== null && this.cam) { this.cam.yaw = this.yaw0; this.yaw0 = null; }
    const g = this.g, inp = g.input, part = this.part(), panel = !!this.panelEl, locked = panel || this.busy || !!part.locked?.() || this.side.locked(); this.s.time += dt;
    if (!panel) {
      const own = !this.busy && !this.shout && (this.side.key() || !!part.key?.());
      if (!own && !this.busy && !this.shout) for (let i = 0; i < g.squad.length; i++) if (inp.pressed('Digit' + (i + 1))) this.sw(g.squad[i]);
      if (inp.pressed('Enter')) g.ui.skipLine();
      if (inp.pressed('KeyH')) this.hint(); if (inp.pressed('KeyN')) this.openNotes();
      if (this.shout) { if (inp.pressed('KeyF')) this.judge(); }
      else if (!this.panelEl && !this.busy && !own) {
        if (inp.pressed('KeyQ') && !part.q?.() && !this.side.q()) this.plainQ();
        if (inp.pressed('KeyE') && !this.side.e() && !part.e?.()) this.arrive.free();
        if (inp.pressed('KeyF') && !this.side.f()) part.f?.();
      }
    } else if (inp.pressed('Escape')) this.closePanel();
    this.tickShout(dt); this.tickScript(dt); this.low.clear(); this.gone.clear();
    this.jumped = !locked && !this.shout && inp.pressed('Space'); this.walk(dt, camYaw, locked || !!this.shout); this.tickFlights(dt); this.checkFalls();
    for (const a of Object.values(g.actors)) { a.sync(dt, t); a.setActiveLook(a === g.leader); }
    if (this.part() === part) part.update(dt, t); this.side.update(dt, t); this.weather();
    for (const p of this.parts) p.anim(dt, t); for (const p of this.parts) p.late?.(); this.side.anim(dt, t); this.side.late(dt); for (const id of this.low) { const a = g.actors[id]; if (a && !this.flights.has(id)) squat(a, a.def.height * 0.2, 0.5); } this.shy(); for (const a of Object.values(g.actors)) a.root.scale.setScalar(this.gone.has(a.def.id) ? 1e-4 : 1); this.carry.update(dt);
    this.ball.update(dt); this.ball.mesh.visible = !this.sled.riding; if (!this.bridge.windy) { this.fx.wind.set(Math.sin(t * 0.3) * 0.5, 0, 0.3); this.fx.amount = this.look6.sky === 'storm' ? 0.8 : 0.13; this.snd.blow(this.look6.sky === 'storm' ? 0.35 : 0.06, 0); const R = this.sled.rush(); this.fx.len = R ? 0.42 : 1; if (R) { /* 雪橇跑起来：雪花迎面扑过来，风呼呼的 */ this.fx.wind.set(R.x * 1.15, 0, R.z * 1.15); this.fx.amount = 0.16 + 0.42 * R.k; this.snd.blow(0.10 + 0.55 * R.k, 0); } } this.fx.update(dt); this.fx.hide(this.side.store.inside); if (this.side.store.inside) this.snd.blow(0.02, 0); this.prints.update(); this.scarf.update(dt); this.snd.update(dt); this.look6.update(dt); this.art?.update(dt, t);
    if (this.beaconT > 0) { this.beaconT -= dt; (this.beacon.material as THREE.MeshBasicMaterial).opacity = Math.max(0, Math.min(0.42, this.beaconT * 0.2)) * (0.7 + Math.sin(t * 5) * 0.3); }
    this.tickHints(dt); this.showTask(); this.showKeys(); this.tags.tick(g.ui.current?.who, !this.panelOpen && !this.over && !this.sled.tour);
  }
  /** 暴风雪要走上坡道、快到桥头才来；三座塔开好以后，还能在台地上玩一会儿 */
  private weather() { const s = this.s; if (this.side.store.inside) { if (this.look6.sky !== 'room') this.look6.set('room', true); } else if (s.stage === 'bridge' && !s.rescued) this.look6.set(s.wall > 0 || this.local().z < -20.6 ? 'storm' : 'day'); }
  /** 任务卡、提示、按键条现在听谁的：正在做支线就听支线 */
  private who_() { return this.side.cur() ?? this.part(); }
  /** 演出的时候，谁贴着镜头、挡在镜头和要看的东西中间，就先藏一下 */
  private shy() {
    const c = this.g.cinematic; if (!c) return; const u = Math.min(1, c.t / c.dur), e = u * u * (3 - 2 * u), cam = new THREE.Vector3().lerpVectors(c.from, c.to, e), d = c.look.clone().sub(cam), L = d.length(); d.normalize();
    for (const a of Object.values(this.g.actors)) { const m = a.pos.clone().setY(a.pos.y + a.def.height * 0.6).sub(cam), k = m.dot(d), off = m.clone().addScaledVector(d, -k).length(); if (m.length() < 1.25 || (k > 0 && k < L * 0.55 && off < 0.5 + k * 0.06)) this.gone.add(a.def.id); }
  }
  private tickShout(dt: number) {
    const S = this.shout; if (!S) return; S.t += dt; const last = S.words.length - 1;
    while (S.beat <= last && S.t >= S.beat * BEAT) { this.g.ui.shout({ who: S.who, words: S.words, step: BEAT, win: S.win, key: 'F', again: 'F', tip: `数到「${S.words[last]}」再按`, now: '现在按！' }, S.beat); this.snd.beat(S.beat === last); this.snd.count(S.who, S.words[S.beat]); S.beat++; }
    if (S.t > last * BEAT + S.win) { this.g.ui.countEnd('miss'); this.shout = null; S.miss(false); }
  }
  private judge() { const S = this.shout!, d = S.t - (S.words.length - 1) * BEAT; if (S.t < 0) return; this.shout = null; if (d <= S.win && d >= -0.4) { this.g.ui.countEnd('ok'); S.ok(); } else { this.g.ui.countEnd('miss'); S.miss(d < 0); } }
  /** 演出的钟。有了配音以后，一句话可能比原来排的时间长：下一步要是也说话，就停下来等这一句说完，镜头也跟着多留一会儿 */
  private tickScript(dt: number) {
    const S = this.script; if (!S) return; const wait = S.said && S.steps.length > 0 && S.t + dt >= S.steps[0][0] && this.g.ui.busy() && TALKS.test(String(S.steps[0][1])); if (wait) { if (this.g.cinematic) this.g.cinematic.dur += dt; return; }
    S.t += dt; while (S.steps.length && S.t >= S.steps[0][0]) { const f = S.steps[0][1], talk = TALKS.test(String(f)); if (talk && S.said && this.g.ui.busy()) break; S.steps.shift(); if (talk) S.said = true; this.inScript = true; f(); this.inScript = false; }
    if (!S.steps.length && this.script === S) this.script = null;
  }
  private tickFlights(dt: number) {
    const L: { p: THREE.Vector3; r: number }[] = [];
    for (const [id, f] of [...this.flights]) {
      f.t += dt; const u = Math.min(1, f.t / f.dur), e = u * u * (3 - 2 * u), p = new THREE.Vector3().lerpVectors(f.from, f.to, e); p.y += 4 * u * (1 - u) * f.h; const a = this.g.actors[id]; a.teleport(p, Math.hypot(f.to.x - f.from.x, f.to.z - f.from.z) < 0.05 ? a.yaw : Math.atan2(f.to.x - f.from.x, f.to.z - f.from.z)); a.pose = 'idle'; if (f.roll) { this.gone.add(id); L.push({ p: p.clone().sub(this.O), r: -f.t * 9 }); }
      if (u >= 1) { this.flights.delete(id); if (f.roll) this.snd.puff(); f.done?.(); }
    }
    this.balls.set(L);
  }
  private walk(dt: number, yaw: number, locked: boolean) {
    const g = this.g, inp = g.input, lead = g.leader, f = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw)), r = new THREE.Vector3(-f.z, 0, f.x), wish = new THREE.Vector3();
    if (!locked) {
      if (inp.down('KeyW') || inp.down('ArrowUp')) wish.add(f); if (inp.down('KeyS') || inp.down('ArrowDown')) wish.sub(f);
      if (inp.down('KeyD') || inp.down('ArrowRight')) wish.add(r); if (inp.down('KeyA') || inp.down('ArrowLeft')) wish.sub(r);
      const tw = (window as any).__qhdTestWish; if (tw) wish.set(tw.x, 0, tw.z); // 自动测试用：世界坐标方向
    }
    this.pinT = Math.max(0, this.pinT - dt); if (this.pins.has(g.active) && wish.lengthSq() > 0) { wish.set(0, 0, 0); if (this.pinT <= 0) { this.pinT = 4; this.now(g.active, this.pins.get(g.active)!, 1.8); } }
    const moving = wish.lengthSq() > 0; if (moving) wish.normalize();
    const lp = this.posts.get(g.active), run = inp.down('ShiftLeft') || inp.down('ShiftRight') || !!(window as any).__qhdTestRun, speed = run ? lead.def.run : lead.def.walk; this.running = run && moving;
    lead.pose = lp && !moving ? lp.pose : 'idle'; lead.interWant = null; lead.lockYaw = false; lead.pushMoving = false;
    wish.multiplyScalar(locked ? 0 : speed); if (lp && !moving) { const p = this.W(...lp.at), dx = p.x - lead.pos.x, dz = p.z - lead.pos.z, d = Math.hypot(dx, dz); if (d > 0.1) wish.set(dx / d, 0, dz / d).multiplyScalar(Math.min(lead.def.walk, d * 5)); else if (lp.look) lead.faceTo(this.W(...lp.look)); }
    const riding = this.sled.riding; if (!this.flights.has(g.active) && !riding && !(this.side.away(g.active) && !this.side.store.inside)) lead.move(dt, wish, this.jumped);
    if (moving && lp && this.dist(lp.at) > 1.3) { this.unpost(g.active); this.now(g.active, '我先离开一下。', 1.4); }
    if (!riding) this.follow.update(dt);
    for (const [id, a] of Object.entries(g.actors) as [CharId, Actor][]) {
      if (a === lead) continue; a.interWant = null; const p = this.posts.get(id); if (this.sled.rides(id) || (this.side.away(id) && !this.side.store.inside)) continue;
      if (!g.squad.includes(id) && !this.flights.has(id)) { let d: THREE.Vector3 | null = null; if (a.goal) { const lg = new THREE.Vector3(a.goal.x - this.O.x, 0, a.goal.z - this.O.z), q = this.local(a); if (Math.hypot(lg.x - q.x, lg.z - q.z) > 0.3) { const v = this.follow.via(q, lg); d = (v ? v.p : lg).clone().sub(q); d.y = 0; } } if (d && d.lengthSq() > 1e-4) a.move(dt, this.follow.detour(a, d.normalize(), dt).multiplyScalar(a.def.run * 0.8), false); else { if (a.goal) a.holding = true; a.move(dt, new THREE.Vector3(), false); } a.pose = 'idle'; }
      if (p) { a.pose = a.holding ? p.pose : 'idle'; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
    }
  }
  /** 真的穿出地图（正常不会）就放回这一段的起点 */
  private checkFalls() { for (const [id, a] of Object.entries(this.g.actors) as [CharId, Actor][]) if (!this.flights.has(id) && !this.sled.rides(id) && !this.side.away(id)) { const p = this.local(a); if (p.y < floorY(p.x, p.z) - 1.5 || !roomsAt(p.x, p.z, 0.8).length) this.place(id, HOME.includes(id) ? (this.past('sled') ? HOME_G[HOME.indexOf(id)] : HOME_AT[HOME.indexOf(id)]) : this.safe()); } }
  safe(): XZ { const s = this.s, T: Record<Ch6Stage, XZ> = { arrive: [0, 46], tracks: [0, 34], crack: [2.6, 28.4], windows: [8.4, 26.6], mend: [-4.6, 25], court: [0, 12.6], towers: [0, -3], bridge: s.wall ? [WIND[s.wall - 1] * 1.2, WALLS[s.wall - 1]] : [0, -23.4], sled: [0, -60], giant: [0, -63], locks: [0.6, -68], water: [0, -69], done: [0, -69] }; return T[s.stage]; }
  private plainQ() {
    const T: Partial<Record<CharId, string>> = { tangtuan: '线索还不够，我再看看。', paipai: '我看看……这里没有特别的。', jiaxun: '路在前面，我记着呢。', jiashuo: '低的地方我都看过啦。', youyou: '路线我记住了。' };
    this.now(this.g.active, T[this.g.active] ?? '我看看……', 2);
  }

  // ======================= 提示：同一处试错 2 次或 40 秒没进展，自动给下一级；H 或「？」随时要 =======================
  hint() {
    const part = this.who_(), st = part.step(), h = HINTS[st], [who, text] = h[Math.min(this.tier, 2)]; this.side.store.tier(this.tier, st);
    if (who === 'hanhan' || who === 'youyou' || who === 'beibei' || who === 'oudi') if (!this.past('sled') && this.s.stage !== 'sled' && this.s.stage !== 'arrive') this.snd.horn(); this.now(who, text, 4.2);
    if (this.tier >= 1) { const p = part.target(st); if (p) { this.beacon.position.set(p[0], floorY(p[0], p[1]) + 3, p[1]); this.beaconT = 9; } }
    if (this.tier >= 2) part.help?.(st);
    this.lastHint = { step: st, tier: this.tier + 1 }; this.tier = Math.min(this.tier + 1, 2); this.idle = 0; this.errs = 0;
  }
  private tickHints(dt: number) {
    if (this.side.cur() === null && this.busy) return; const st = this.who_().step(); if (st !== this.stepNow) { this.stepNow = st; this.progress(); }
    if (this.panelEl || this.shout || this.busy || st === 'done' || st === 'watch' || st === 'slide') return;
    if (this.g.ui.busy()) return; this.idle += dt; if (this.errs >= 2 || this.idle >= 40) this.hint(); // 等「为什么没成」那句说完再给提示
  }
  private showKeys() {
    const k: [string, string][] = [], g = this.g, main = this.part(), side = this.side.cur(), part = side ?? main;
    if (this.shout) k.push(['F', this.shout.words[this.shout.words.length - 1]]);
    else if (this.busy) { if (part.step() === 'save') part.keys?.(k); }
    else { if (!part.locked?.() && !main.locked?.()) k.push(['W A S D', '走'], ['Shift', '跑'], ['空格', '跳']); if (g.squad.length > 1 && !this.over) k.push([g.squad.map((_, i) => i + 1).join(' '), '换人']); part.keys?.(k); if (side && !side.locked?.()) main.keys?.(k); else if (!side && this.side.s.toy && g.active === 'jiaxun' && !this.busy) k.push(['Q', this.side.wind.out ? '收起风车' : '拿出风车']); }
    g.ui.keys(hotKeys(k, this.tip, (key) => key !== 'F' || (this.shout ? this.shout.beat >= this.shout.words.length : part.fNow?.() ?? true)));
    // 伙伴栏里的小字：这一章汤团是「动脑筋」，甲寻是「喊口令」（公用界面里写的是别章的本领，已写进「要主对话改什么」）
    const DO: Partial<Record<CharId, string>> = { tangtuan: '动脑筋', jiaxun: '喊口令' }, w = DO[g.active]; if (w) { const e = document.querySelector('#party .pm.on small'); if (e && e.textContent !== w) e.textContent = w; }
  }
  private showTask() { const part = this.who_(), T: Task = { ...part.task(part.step()) }; if (this.shout) T.tip = `数到「${this.shout.words[this.shout.words.length - 1]}」，就按 [F]`; this.tip = (T.tip ?? '').replace(/\[\w\](?:(?: 或 | )\[\w\])+/, (m) => '[' + m.match(/\w/g)!.join(' ') + ']'); /* 任务卡一个字母一个键帽，按键条照样认得出是哪一组 */ const k = JSON.stringify(T); if (k !== this.lastObj) { this.lastObj = k; this.g.ui.task(T); } }

  // ======================= 面板 =======================
  panel(title: string, html: string, acts: Record<string, () => void>, kind: 'leaf' | 'water' | 'fine' = 'leaf') { if (!this.panelEl) { (window as any).__qhdPanel = true; this.g.input.releaseLock?.(); } this.panelEl = openPanel('ch6panel', title, html, acts, kind) as HTMLDivElement; }
  closePanel() { closePanel(); this.panelEl = null; (window as any).__qhdPanel = false; }
  get panelOpen() { return !!this.panelEl; }
  sfx(n: string) { if (n === 'try') return; this.snd.good(); }
  openNotes(page = 0, back: () => void = () => this.closePanel()) { this.panel('实验笔记', notesPage(this.s, page, this.side.html()) + '<div class="row end"><button data-a="close">合上笔记</button></div>', { p0: () => this.openNotes(0, back), p1: () => this.openNotes(1, back), p2: () => this.openNotes(2, back), p3: () => this.openNotes(3, back), close: back }); }
  /** 试玩用：写一份那一段的存档，刷新后从开始画面进第六章就落在那里（会覆盖第六章进度） */
  jumps() { return jumpList(); }
  openJump() {
    const L = this.jumps(), acts: Record<string, () => void> = { close: () => this.closePanel() };
    L.forEach(([, sv, sd], i) => { acts['j' + i] = () => { writeChapter('ch6', sv as unknown as Record<string, unknown>); writeSide({ ...FRESH_SIDE6(), ...sd }); this.g.noSave = true; try { history.replaceState(null, '', '#chapter-6'); } catch { /* */ } location.reload(); }; });
    this.panel('跳到某一段（试玩用）', jumpHtml('第六章', L.map(([n]) => n)).replace('再点「第六章」', document.documentElement.dataset.ch6solo ? '再点「继续冒险」' : '再点「第六章」'), acts);
  }
  finish() { if (this.s.stage === 'done' && this.panelEl) return; this.goto('done'); this.g.ui.clearLines(); this.result(); }
  private result() {
    const g = this.g, m = Math.floor(this.s.time / 60), sec = Math.round(this.s.time % 60), solo = document.documentElement.dataset.ch6solo, next = chapterOpen(7) && !solo;
    this.panel('第六章完成！', finale('大树要的「水」，流回来了！', ['tangtuan', 'paipai', 'jiaxun', 'jiashuo', 'youyou', 'hanhan', 'beibei', 'oudi'], [], [['c6book', '案子破了'], ['c6pipe', '水管修好'], ['c6lock', '双锁打开']], `水顺着云上的水渠，流向岛中央的大树……<br>用时 ${m ? `${m} 分 ` : ''}${sec} 秒${this.side.s.shards.length ? `<br>岛之碎片 ${this.side.s.shards.length} 块，一共 4 块` : ''}`)
      + `<div class="row" style="justify-content:center">${next ? '<button data-a="ch7">去第七章</button>' : ''}<button class="${next ? 'alt' : ''}" data-a="walk">到处走走</button><button class="alt" data-a="notes">看实验笔记</button><button class="alt" data-a="again">再玩一次</button>${solo ? '' : MAP_BTN}</div>`, {
      ch7: () => { this.closePanel(); g.enterChapter('ch7'); }, walk: () => { this.closePanel(); if (this.side.s.lamps.length < 8 && this.side.once('hint')) this.talk([['youyou', '驯鹿在大石门外面等着。', 2.2], ['youyou', '想不想再坐一次雪橇？', 2.2]]); }, notes: () => this.openNotes(0, () => this.result()), ch1: () => { this.closePanel(); g.enterChapter('ch1'); },
      again: () => this.panel('从头再玩一次？', '<p class="q">这一章会从头开始，案子也要重新破。</p><div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>', { no: () => this.result(), yes: () => { this.closePanel(); g.enterChapter('ch1'); writeChapter('ch6', FRESH6() as unknown as Record<string, unknown>); g.enterChapter('ch6'); } }) }, 'fine');
  }

  // ======================= 释放 =======================
  dispose() {
    delete DO_NOW.tangtuan; delete DO_NOW.jiaxun; this.closePanel(); this.view(); this.tags.off(); dropTools(this.hud); this.carry.dispose(); this.side.dispose(); for (const p of this.parts) p.dispose?.(); this.fx.dispose(); this.prints.dispose(); this.balls.dispose(); this.scarf.dispose(); this.snd.dispose(); this.art?.dispose(); this.look6.dispose();
    const g = this.g; g.ui.gauge(null, null); g.ui.countEnd(); g.ui.bag([]); g.ui.fade(false); g.ui.theme(false); g.cinematic = null; if (this.cam && this.cam.dist > 5) this.cam.dist = 4.2;
    for (const c of this.cols) g.ph.remove(c); this.cols.clear();
    for (const a of this.extras) { // actor.dispose 只放主贴图：法线、粗糙度等贴图和骨骼贴图在这里一起放掉
      a.root.traverse((o) => { const m = o as THREE.SkinnedMesh; if (!m.isMesh) return; m.skeleton?.dispose(); for (const mt of ([] as THREE.Material[]).concat(m.material)) for (const v of Object.values(mt)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose(); }); a.dispose(g.ph); delete g.actors[a.def.id]; } this.extras = []; this.posts.clear(); this.pins.clear(); this.flights.clear();
    for (const id of ['tangtuan', 'hanhan', 'paipai'] as CharId[]) { const a = g.actors[id]; a.goal = null; a.holding = false; a.interWant = null; a.root.visible = true; a.root.scale.setScalar(1); }
    for (const x of this.geos) x.dispose(); for (const x of this.mats) x.dispose(); for (const x of this.texs) x.dispose(); this.geos.clear(); this.mats.clear(); this.texs.clear();
  }
}
