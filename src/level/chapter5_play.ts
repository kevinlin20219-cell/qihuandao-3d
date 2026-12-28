// 第五章·听见旋律的森林：整章流程（灰盒）。只管流程、移动、岗位、谁吵醒了小兽、存档、面板；每段怎么玩写在各自的文件里（见 ch5_state.ts 的 Part）。
// 依据：项目文档《第五章设计与任务单 v0.1》（用户 2026-12-26 确认，全按推荐）。已定：四人一队，北北弹琴、涵涵敲鼓；不喊口令，合奏由北北敲石头数 3、2、1；答错不惩罚。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Game } from '../game';
import { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { readChapter, writeChapter } from '../runtime/chapter_save';
import { NO_CAM, type Ch5Shell } from './chapter5_shell';
import { ALL, FOUR, floorY, roomsAt, SPAWN, TEA, TEA_AT, skirt, type XZ } from './ch5_layout';
import { FRESH5, ORDER, type Ch5Save, type Ch5Stage, type Part, type Step } from './ch5_state';
import { SakuraLook } from './ch5_look';
import { Petals } from './ch5_petals';
import { Ch5Sound } from './ch5_sound';
import { Beast } from './ch5_beast';
import { Ball } from './ch5_ball';
import { Follow } from './ch5_follow';
import { Ch5Art } from './ch5_art';
import { bake, bakeGroup } from './ch5_bake';
import { Arrive } from './ch5_arrive';
import { Bells } from './ch5_bells';
import { Pipes } from './ch5_pipes';
import { Gate } from './ch5_gate';
import { Harp } from './ch5_harp';
import { Path } from './ch5_path';
import { DrumIsle } from './ch5_drum';
import { BigTree } from './ch5_tree';
import { Side5 } from './ch5_side';
import { HINTS } from './ch5_hints';
import { notesPage } from './ch5_notes';
import { addPics, jumpList } from './ch5_hud';
import { closePanel, DO_NOW, finale, openPanel, type Task } from '../ui2/ui2';
import { buildTools, chapterOpen, dropTools, hotKeys, jumpHtml, Tags } from '../ui2/chapter_ui';

const NEW: CharId[] = ['youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'], BEAT = 0.9;
interface Post { at: XZ; pose: 'push' | 'hold'; look?: XZ }
interface Flight { from: THREE.Vector3; to: THREE.Vector3; t: number; dur: number; h: number; pose: 'cheer' | 'idle'; done?: () => void }
interface Shout { t: number; beat: number; words: string[]; win: number; who: CharId; ok: () => void; miss: (early: boolean) => void }

/** 提示用的光柱：边上柔、越往上越淡，脚下最亮 */
const BEACON_V = 'varying vec3 vN, vV; varying float vY; void main() { vec4 w = modelMatrix * vec4(position, 1.); vY = uv.y; vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }';
const BEACON_F = 'varying vec3 vN, vV; varying float vY; uniform float uK; void main() { float f = abs(dot(normalize(vec3(vN.x, 0., vN.z)), normalize(vec3(vV.x, 0., vV.z)))), k = f * f * (1. - vY) * (1. - vY) * uK * .55; gl_FragColor = vec4(vec3(1., .72, .30) * k, k); }';
export class Ch5Play {
  root: THREE.Group; sh: Ch5Shell; s: Ch5Save; O: THREE.Vector3; look5: SakuraLook; fx: Petals; snd: Ch5Sound; ball: Ball;
  arrive: Arrive; bells: Bells; gate: Gate; pipes: Pipes; harp: Harp; path: Path; isle: DrumIsle; tree: BigTree; side: Side5; parts: Part[];
  beasts: Beast[] = [];
  /** 守岗位的人：换成别人操作时留在原地接着做；自己走开 1.3 米就算离岗 */
  posts = new Map<CharId, Post>();
  private flights = new Map<CharId, Flight>(); private follow = new Follow(this); shout: Shout | null = null;
  private script: { t: number; steps: [number, () => void][] } | null = null;
  private extras: Actor[] = []; private geos = new Set<THREE.BufferGeometry>(); private mats = new Set<THREE.Material>(); private texs = new Set<THREE.Texture>(); private cols = new Set<RAPIER.Collider>();
  private hud: HTMLElement; private tip = ''; private tags: Tags; private panelEl: HTMLDivElement | null = null; private beacon: THREE.Mesh; private beaconT = 0;
  private stepNow: Step = 'walk'; private tier = 0; private idle = 0; private errs = 0; private lastObj = ''; private yaw0: number | null = 0;
  /** 正在跑（脚步声大） */
  running = false; private jumped = false; private wakes = 0; private hush = 0;
  lastHint: { step: Step; tier: number } | null = null;

  constructor(public g: Game) {
    DO_NOW.hanhan = '敲大鼓'; // 涵涵这一章不喊口令，伙伴栏里的小字换一个
    this.sh = g.ch5!; this.root = this.sh.root; this.O = this.sh.world(0, 0, 0);
    const raw = readChapter('ch5') as unknown as Ch5Save | null; this.s = Object.assign(FRESH5(), raw && raw.v === 1 && ORDER.includes(raw.stage) ? raw : {}); this.s.side = Object.assign(FRESH5().side, this.s.side);
    addPics(); this.look5 = new SakuraLook(); this.fx = new Petals(this); this.snd = new Ch5Sound(this); this.ball = new Ball(this);
    this.beacon = new THREE.Mesh(this.track(new THREE.CylinderGeometry(0.55, 0.55, 6, 24, 1, true)), this.track(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 0 } }, vertexShader: BEACON_V, fragmentShader: BEACON_F }))); this.beacon.renderOrder = 12; this.root.add(this.beacon);
    for (const id of NEW) { const a = new Actor(CHARS[id], g.ph, g.scene, this.W(0, 48)); g.actors[id] = a; this.extras.push(a); (g as unknown as { loadCharModel?: (id: string) => void }).loadCharModel?.(id); }
    this.arrive = new Arrive(this); this.bells = new Bells(this); this.gate = new Gate(this); this.pipes = new Pipes(this); this.harp = new Harp(this); this.path = new Path(this); this.isle = new DrumIsle(this); this.tree = new BigTree(this); this.side = new Side5(this);
    { const m = bake(this.root, this.stills, 'ch5_stills'); if (m) { this.track(m.geometry); this.track(m.material as THREE.Material); } this.stills = []; }
    this.parts = [this.arrive, this.bells, this.gate, this.pipes, this.harp, this.path, this.isle, this.tree];
    g.ui.theme(true); this.hud = buildTools('ch5hud', { notes: () => this.openNotes(), hint: () => this.hint(), jump: () => this.openJump() }); this.tags = new Tags(() => Object.values(g.actors));
    this.restore(); this.art = Ch5Art.start(this);
  }
  /** 正式美术（没有素材或 ?ch5art=0 时是灰盒） */ art: Ch5Art | null = null;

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
  /** 一块小牌子（画布画的），永远朝着镜头 */
  sign(draw: (c: CanvasRenderingContext2D) => void, w: number, h: number, size: number, x: number, y: number, z: number, parent: THREE.Object3D = this.root) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d')!); const t = this.track(new THREE.CanvasTexture(cv)); t.colorSpace = THREE.SRGBColorSpace; const o = new THREE.Sprite(this.track(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false }))); o.scale.set(size * (w / h), size, 1); o.position.set(x, y, z); parent.add(o); return o; }
  /** 只挡人、不挡镜头的碰撞盒 */
  col(x: number, y: number, z: number, sx: number, sy: number, sz: number, rot = 0) { const c = this.g.ph.box(this.sh.world(x, y, z), { x: sx, y: sy, z: sz }, rot); c.setCollisionGroups(NO_CAM); this.cols.add(c); return c; }
  uncol(c: RAPIER.Collider | null) { if (c && this.cols.delete(c)) this.g.ph.remove(c); }
  /** 局部坐标 → 世界坐标；不给高度就按那里的地面 */
  W(x: number, z: number, y = floorY(x, z) + 0.05) { return this.sh.world(x, y, z); }
  local(a: Actor = this.g.leader) { const q = a.pos; return new THREE.Vector3(q.x - this.O.x, q.y, q.z - this.O.z); }
  dist(p: XZ, a: Actor = this.g.leader) { const q = this.local(a); return Math.hypot(q.x - p[0], q.z - p[1]); }
  place(id: CharId, p: XZ, yaw = Math.PI) { this.g.actors[id]?.teleport(this.W(p[0], p[1]), yaw); }
  now(who: CharId | null, text: string, dur = 2.6) { this.g.ui.say(who, text, dur, undefined, true); }
  then(who: CharId | null, text: string, dur = 2.6, key?: string) { this.g.ui.say(who, text, dur, key && 'ch5_' + key); }
  talk(lines: [CharId | null, string, number][]) { for (const [w, t, d] of lines) this.then(w, t, d); }
  /** 进度条：谁在做、做什么、做了多少；key = 要按的键，now = 就是现在按 */
  bar(text: string | null, frac = 0, who: CharId | null = null, key = '', now = false) { this.barOn = !!text; this.g.ui.gauge(who, text, Math.max(0, Math.min(1, frac)), key, now); } private barOn = false;
  /** 任务卡用：这件事该 id 来做。不是现在这个人就先换人，就是他就说怎么做 */
  next(id: CharId, go: string) { const i = this.g.squad.indexOf(id); return this.g.active === id || i < 0 ? CHARS[id].name + go : `按 [${i + 1}] 换${CHARS[id].name}`; }
  err() { this.errs++; }
  progress() { this.tier = 0; this.idle = 0; this.errs = 0; }
  look(yaw: number) { this.yaw0 = yaw; }
  /** 镜头慢慢转过去看一眼（不到一秒）；孩子自己动鼠标就不抢 */
  turn(yaw: number) { this.turnA = yaw; this.turnT = 0.9; } private turnA = 0; private turnT = 0;
  get cam() { return (window as any).__qhd?.cam as { yaw: number; pitch: number; dist: number; target: THREE.Vector3 } | undefined; }
  goto(stage: Ch5Stage) { this.s.stage = stage; this.save(); this.progress(); this.bag(); }
  part(): Part { return this.parts.find((p) => p.stages.includes(this.s.stage)) ?? this.tree; }
  past(st: Ch5Stage) { return ORDER.indexOf(this.s.stage) > ORDER.indexOf(st); }
  /** 一小段演出：隔几秒做一件事；期间不能走动 */
  play(steps: [number, () => void][]) { this.script = { t: 0, steps: steps.slice() }; }
  /** 正在演出，或者自己正被花瓣漂着：先不能动。只是伙伴落水，不锁住玩家 */
  get busy() { return !!this.script || this.flights.has(this.g.active) || !!this.g.cinematic || !!this.side?.hold; }
  isFlying(id: CharId) { return this.flights.has(id); }
  shot(from: [number, number, number], to: [number, number, number], look: [number, number, number], dur: number) { this.g.cinematic = { t: 0, dur, from: this.sh.world(...from), to: this.sh.world(...to), look: this.sh.world(...look) }; }
  /** 被花瓣托着飘到 to */
  float(id: CharId, to: XZ, dur: number, h = 0.7, done?: () => void, pose: 'cheer' | 'idle' = 'cheer') { const a = this.g.actors[id]; this.unpost(id); this.flights.set(id, { from: a.pos.clone(), to: this.W(...to), t: 0, dur, h, pose, done }); }
  /** 北北敲石头数拍子 */
  call(who: CharId, words: string[], win: number, ok: () => void, miss: (early: boolean) => void) { this.g.ui.clearLines(); this.shout = { t: -0.5, beat: 0, words, win, who, ok, miss }; }
  /** 背包：从存档算出来，全队共用 */
  bag() { const s = this.s, L: { icon: string; name: string; pic: string; n?: number }[] = [], add = (pic: string, name: string, n?: number) => L.push({ icon: '', name, pic, n }); if (s.pipes.length && !this.past('play')) add('c5score', '谱子', s.pipes.length); if (s.shards.length && !s.mirror) add('c5shard', '镜子碎片', s.shards.length); if (s.sung) add('c5chime', '花铃'); this.g.ui.bag(L); }
  /** 看见的提示和听见的声音一起来：低音圈大又慢，高音圈小又密 */
  /** 已经过了湖的伙伴：换到北北去弹琴时，他们在岛上等，不跟着跑回来 */
  waits(id: CharId) { return this.holdBack.has(id) || (this.g.active === 'beibei' && this.s.roads > 0 && this.s.roads < 3 && this.local(this.g.actors[id]).z < -26); } holdBack = new Set<CharId>();

  // ======================= 太吵了 =======================
  /** 小兽醒了：拍肚皮「咚咚咚」，一阵花瓣风把人送回这一小段的起点 */
  private wake(b: Beast) {
    if (this.hush > 0 || this.busy) return; this.wakes++; this.err(); b.mode = 'awake'; const back = this.part() === this.arrive ? this.arrive.back : this.pipes.back(), who = this.g.active; this.harpUp();
    this.now(null, '（咚咚咚！小兽醒了，拍起了肚皮！）', 1.5); this.gustBack(back, () => { b.sleep(); this.then(who, this.wakes === 1 ? '它睡觉的时候，不能跑也不能跳。' : '嘘……慢慢走，就不会吵醒它。', 2.4); });
  }
  /** 离开石琴（被风吹走、换人之前） */
  private harpUp() { if (this.posts.has(this.g.active)) this.unpost(this.g.active); }
  gustBack(back: XZ, done: () => void) {
    const from = this.local(), d = Math.hypot(back[0] - from.x, back[1] - from.z) || 1, dir: XZ = [(back[0] - from.x) / d, (back[1] - from.z) / d]; this.hush = 3;
    this.play([[0.75, () => { this.fx.gust(dir, 1.7); this.snd.gust(); let i = 0; for (const id of this.g.squad) if (!this.posts.has(id) && !this.waits(id) && this.dist(back, this.g.actors[id]) < 26) { this.float(id, [back[0] + (i % 2 ? 0.8 : -0.5) * Math.ceil(i / 2), back[1] + Math.floor(i / 2) * 0.7], 1.25, 0.8, undefined, 'idle'); i++; } }], [2.3, done]]);
  }
  private listen(dt: number) {
    this.hush = Math.max(0, this.hush - dt); const a = this.g.leader, p = this.local(a), v = Math.hypot(a.vel.x, a.vel.z), run = this.running = v > a.def.walk * 1.18 && !this.busy, easy = this.wakes >= 3, R = easy ? 6 : 9, soft = a.def.id === 'beibei'; let top: Beast | null = null;
    if (!this.busy && this.hush <= 0) for (const b of this.beasts) {
      if (!b.hears || b.mode !== 'sleep') continue; const d = Math.hypot(b.at[0] - p.x, b.at[1] - p.z), near = d < (soft ? 0.85 : 1.9) * Math.max(1, b.size * 0.8);
      if (this.jumped && d < R) b.ear += 0.42; b.ear = Math.max(0, Math.min(1, b.ear + (run && d < R ? (easy ? 0.8 : 1.15) : v > 0.4 && near ? 0.75 : -0.55) * dt)); if (b.ear >= 1) { this.wake(b); break; } if (b.ear > (top?.ear ?? 0.12)) top = b;
    }
    this.jumped = false; const loud = top && !this.shout && !this.panelEl; if (loud) { this.bar(run ? '太响了，慢慢走' : soft ? '嘘……' : '离它远一点', top!.ear, null, run ? 'Shift' : ''); this.quietBar = true; } else if (this.quietBar) { this.quietBar = false; this.bar(null); }
  }
  /** 耳朵条正在显示：别的进度条先让开 */
  quietBar = false;

  // ======================= 存档 =======================
  save() { if (this.g.noSave) return; writeChapter('ch5', this.s as unknown as Record<string, unknown>); }
  private restore() {
    const s = this.s, st = s.stage; for (const id of ALL) { const a = this.g.actors[id]; a.goal = null; a.holding = false; }
    // 自己操作的人站前面，另外三个站在两边和身后，不挡镜头
    const lead: CharId = st === 'arrive' ? 'hanhan' : ['mirror', 'path1', 'path2', 'path3', 'drum'].includes(st) ? 'paipai' : 'beibei', OFF: XZ[] = [[0, 0], [-1.25, 0.35], [1.25, 0.45], [-1.7, 1.5]], row = (p: XZ) => [lead, ...FOUR.filter((id) => id !== lead)].forEach((id, i) => this.place(id, [p[0] + OFF[i][0], p[1] + OFF[i][1]]));
    const D: Record<Ch5Stage, XZ> = { arrive: s.woke ? [0, 42.6] : SPAWN, bells: [0, 32.6], gate: [0.6, 15.4], pipes: [0, 5.6], play: [1.6, 3.4], path1: [2.4, -21.6], mirror: [10.6, -33.2], path2: [10, -34.4], drum: [-6.6, -44.6], path3: [-8.4, -46.4], chorus: [-1.6, -64.6], done: [2, -68.6] };
    row(D[st]); this.g.squad = FOUR.slice(); this.setSquad(FOUR, lead);
    if (this.past('path3')) TEA.forEach((id, i) => this.place(id, [-4.4 + (i % 2) * 1.1, -64.4 + Math.floor(i / 2) * 1.2])); else if (st === 'arrive' && !s.woke) TEA.forEach((id, i) => this.place(id, [(i % 2 ? 1 : -1) * (1.6 + (i > 1 ? 0.8 : 0)), 47.6 - Math.floor(i / 2) * 1.2])); else TEA.forEach((id, i) => this.place(id, TEA_AT[i], 0));
    const Z: [number, boolean][] = [[0, true], [1, s.bells > 0], [2, s.bells > 1], [3, s.bells > 2], [4, s.pipes.includes('leaf')], [5, s.pipes.includes('moon')], [6, s.pipes.includes('star')], [7, s.roads > 2], [8, s.sung]]; for (const [z, on] of Z) this.sh.bloom(z, on ? 1 : z === 0 ? 1 : 0.06, true);
    for (let k = 0; k < s.roads; k++) this.sh.road(k, 'root'); for (const p of this.parts) p.restore(); this.side.restore();
    this.g.ui.leaves(['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo']); this.bag(); this.look5.update(0, this.mist(), true); if (st === 'chorus' || st === 'done') this.look(0);
  }

  // ======================= 队伍和岗位 =======================
  setSquad(ids: CharId[], active: CharId) { const g = this.g; g.squad = ids.slice(); g.observing = false; g.ui.observe(false); g.active = ids.includes(active) ? active : ids[0]; g.crumbs = []; for (const id of ids) { const a = g.actors[id]; if (a && !this.posts.has(id)) { a.goal = null; a.holding = false; } } g.ui.party(g.squad, g.active); this.repost(); }
  post(id: CharId, p: Post) { this.posts.set(id, p); const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; if (p.look) a.faceTo(this.W(...p.look)); }
  unpost(id: CharId) { this.posts.delete(id); const a = this.g.actors[id]; if (a) { a.goal = null; a.holding = false; } }
  clearPosts() { for (const id of [...this.posts.keys()]) this.unpost(id); }
  /** 这个人在岗位上站好了没有 */
  manned(id: CharId) { const p = this.posts.get(id); return !!p && this.dist(p.at, this.g.actors[id]) < 0.8; }
  private repost() { for (const [id, p] of this.posts) if (this.g.active !== id) { const a = this.g.actors[id]; a.goal = this.W(...p.at); a.holding = this.dist(p.at, a) < 0.5; } }
  sw(id: CharId) { if (this.g.active === id) return; this.g.switchTo(id); this.repost(); if (this.cam && this.dist([this.cam.target.x - this.O.x, this.cam.target.z - this.O.z]) > 9) this.cam.target.copy(this.g.leader.pos).add(new THREE.Vector3(0, 1.2, 0)); }
  /** 让不在队里的伙伴自己走过去 */
  send(id: CharId, p: XZ) { const a = this.g.actors[id]; a.goal = this.W(...p); a.holding = false; }

  // ======================= 主循环 =======================
  /** 雾有多浓：雾林里 1，敲响的风铃旁边散开一片 */
  private mist() { const p = this.local(); if (this.s.bells >= 3 || p.z > 37 || p.z < 11) return 0; const edge = Math.min(1, Math.max(0, (36.5 - p.z) / 4)); return edge * this.bells.fog(p.x, p.z); }
  update(dt: number, t: number, camYaw: number) {
    if (this.turnT > 0 && this.cam) { this.turnT -= dt; const d = this.turnA - this.cam.yaw; if (Math.abs(this.g.input.mouseDX) > 1) this.turnT = 0; else this.cam.yaw += Math.atan2(Math.sin(d), Math.cos(d)) * Math.min(1, dt * 4.5); }
    if (this.yaw0 !== null && this.cam) { this.cam.yaw = this.yaw0; this.yaw0 = null; }
    const g = this.g, inp = g.input, part = this.part(), panel = !!this.panelEl, locked = panel || this.busy || !!part.locked?.(); this.s.time += dt;
    if (!panel) {
      if (!this.busy && !this.shout) for (let i = 0; i < g.squad.length; i++) if (inp.pressed('Digit' + (i + 1))) this.sw(g.squad[i]);
      if (inp.pressed('Enter')) g.ui.skipLine();
      if (inp.pressed('KeyH')) this.hint(); if (inp.pressed('KeyN')) this.openNotes();
      if (this.shout) { if (inp.pressed('KeyF')) this.judge(); }
      else if (!panel && !this.busy) {
        for (const [i, k] of ['KeyJ', 'KeyK', 'KeyL'].entries()) if (inp.pressed(k)) this.harp.note(i);
        if (inp.pressed('KeyQ') && !part.q?.() && !this.side.qKey()) this.plainQ();
        if (inp.pressed('KeyE') && !part.e?.() && !this.gate.free() && !this.isle.free() && !this.tree.free() && !this.side.e()) { /* 旁边没有能动的东西 */ }
        if (inp.pressed('KeyF')) part.f?.();
      }
    } else { this.side.panelKeys(); if (inp.pressed('Escape')) this.closePanel(); }
    this.tickShout(dt); this.tickScript(dt);
    this.jumped = !locked && !this.shout && inp.pressed('Space'); this.walk(dt, camYaw, locked || !!this.shout); this.listen(dt); this.tickFlights(dt); this.checkFalls();
    for (const a of Object.values(g.actors)) { a.sync(dt, t); a.setActiveLook(a === g.leader); }
    if (this.part() === part) part.update(dt, t);
    for (const p of this.parts) p.anim(dt, t); this.side.update(dt, t); for (const b of this.beasts) b.update(dt, t); this.ball.update(dt); this.fx.density = 0.12 + 0.5 * (this.sh.blooms.reduce((a, b) => a + b, 0) / this.sh.blooms.length) + (this.s.sung ? 0.4 : 0); this.fx.update(dt, t); this.snd.update(dt); this.look5.update(dt, this.mist()); this.art?.update(dt, t);
    if (this.beaconT > 0) { this.beaconT -= dt; (this.beacon.material as THREE.ShaderMaterial).uniforms.uK.value = Math.max(0, Math.min(1, this.beaconT * 0.5)) * (0.8 + Math.sin(t * 4) * 0.2); this.beacon.visible = this.beaconT > 0; }
    this.tickHints(dt); this.showTask(); this.showKeys(); this.tags.tick(g.ui.current?.who, !this.panelOpen);
  }
  private tickShout(dt: number) {
    const S = this.shout; if (!S) return; S.t += dt; const last = S.words.length - 1;
    while (S.beat <= last && S.t >= S.beat * BEAT) { this.g.ui.shout({ who: S.who, words: S.words, step: BEAT, win: S.win, key: 'F', again: 'F', tip: `数到「${S.words[last]}」再按`, now: '现在按！' }, S.beat); this.snd.beat(S.beat === last); this.snd.count(S.who, S.words[S.beat]); this.fx.ring(this.harp.at[0], this.harp.at[1], 1 + (S.beat === last ? 1 : 0)); S.beat++; }
    if (S.t > last * BEAT + S.win) { this.g.ui.countEnd('miss'); this.shout = null; S.miss(false); }
  }
  private judge() { const S = this.shout!, d = S.t - (S.words.length - 1) * BEAT; if (S.t < 0) return; this.shout = null; if (d <= S.win && d >= -0.4) { this.g.ui.countEnd('ok'); S.ok(); } else { this.g.ui.countEnd('miss'); S.miss(d < 0); } }
  private tickScript(dt: number) { const S = this.script; if (!S) return; S.t += dt; while (S.steps.length && S.t >= S.steps[0][0]) S.steps.shift()![1](); if (!S.steps.length && this.script === S) this.script = null; }
  private tickFlights(dt: number) {
    for (const [id, f] of [...this.flights]) {
      f.t += dt; const u = Math.min(1, f.t / f.dur), e = u * u * (3 - 2 * u), p = new THREE.Vector3().lerpVectors(f.from, f.to, e); p.y += 4 * u * (1 - u) * f.h; const a = this.g.actors[id]; a.teleport(p, Math.atan2(f.to.x - f.from.x, f.to.z - f.from.z)); a.pose = f.pose;
      if (u >= 1) { this.flights.delete(id); a.pose = 'idle'; f.done?.(); }
    }
  }
  private walk(dt: number, yaw: number, locked: boolean) {
    const g = this.g, inp = g.input, lead = g.leader, f = new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw)), r = new THREE.Vector3(-f.z, 0, f.x), wish = new THREE.Vector3();
    if (!locked) {
      if (inp.down('KeyW') || inp.down('ArrowUp')) wish.add(f); if (inp.down('KeyS') || inp.down('ArrowDown')) wish.sub(f);
      if (inp.down('KeyD') || inp.down('ArrowRight')) wish.add(r); if (inp.down('KeyA') || inp.down('ArrowLeft')) wish.sub(r);
      const tw = (window as any).__qhdTestWish; if (tw) wish.set(tw.x, 0, tw.z); // 自动测试用：世界坐标方向
    }
    const moving = wish.lengthSq() > 0; if (moving) wish.normalize();
    const lp = this.posts.get(g.active), speed = inp.down('ShiftLeft') || inp.down('ShiftRight') || (window as any).__qhdTestRun ? lead.def.run : lead.def.walk;
    lead.pose = lp && !moving ? lp.pose : 'idle'; lead.interWant = null; lead.lockYaw = false; lead.pushMoving = false;
    wish.multiplyScalar(locked ? 0 : speed); if (lp && !moving) { const at = skirt([lead.pos.x - this.O.x, lead.pos.z - this.O.z], lp.at), p = this.W(...at), dx = p.x - lead.pos.x, dz = p.z - lead.pos.z, d = Math.hypot(dx, dz); if (d > 0.1) wish.set(dx / d, 0, dz / d).multiplyScalar(Math.min(lead.def.walk, d * 5)); else if (lp.look) lead.faceTo(this.W(...lp.look)); }
    if (!this.flights.has(g.active)) lead.move(dt, wish, this.jumped);
    if (moving && lp && this.dist(lp.at) > 1.3) { this.unpost(g.active); this.now(g.active, '我等一会儿再来。', 1.4); }
    this.follow.update(dt); this.settle(dt, moving);
    for (const [id, a] of Object.entries(g.actors) as [CharId, Actor][]) {
      if (a === lead) continue; a.interWant = null; const p = this.posts.get(id);
      if (!g.squad.includes(id) && !this.flights.has(id)) { let d: THREE.Vector3 | null = null; if (a.goal) { const lg = new THREE.Vector3(a.goal.x - this.O.x, 0, a.goal.z - this.O.z), q = this.local(a); if (Math.hypot(lg.x - q.x, lg.z - q.z) > 0.3) { const v = this.follow.via(q, lg); d = (v ? v.p : lg).clone().sub(q); d.y = 0; } } if (d && d.lengthSq() > 1e-4) a.move(dt, this.follow.detour(a, d.normalize(), dt).multiplyScalar(a.def.run * 0.8), false); else { if (a.goal) a.holding = true; a.move(dt, new THREE.Vector3(), false); } a.pose = 'idle'; }
      if (p) { a.pose = a.holding ? p.pose : 'idle'; if (p.look && a.holding) a.faceTo(this.W(...p.look)); }
    }
  }
  /** 保底：该站到位的人被挡住、4 秒还走不到，就直接站过去。不然琴声不响，后面全卡住 */
  private late = new Map<CharId, number>();
  private settle(dt: number, moving: boolean) { for (const [id, p] of this.posts) { const a = this.g.actors[id]; if (this.flights.has(id) || (id === this.g.active && moving) || this.dist(p.at, a) < 0.6) { this.late.delete(id); continue; } const t = (this.late.get(id) ?? 0) + dt; this.late.set(id, t); if (t > 4) { this.late.delete(id); this.place(id, p.at); if (id !== this.g.active) a.goal = this.W(...p.at); if (p.look) a.faceTo(this.W(...p.look)); } } }
  /** 掉进湖里：花瓣像小船一样把人漂回岸边（ch5_path.ts 管）；真的穿出地图（正常不会）就放回这一段的起点 */
  private checkFalls() { for (const [id, a] of Object.entries(this.g.actors) as [CharId, Actor][]) if (!this.flights.has(id)) { const p = this.local(a); if (p.y < -0.45 && this.path.inLake(id)) continue; if (p.y < -3 || (p.y < -0.45 && !roomsAt(p.x, p.z).length)) this.place(id, this.safe()); } }
  safe(): XZ { const st = this.s.stage; return st === 'arrive' ? [0, 43] : st === 'bells' ? [0, 32.5] : st === 'gate' ? [0, 14.5] : st === 'chorus' || st === 'done' ? [0, -64.4] : this.s.roads === 0 ? [0, 5.4] : this.s.roads === 1 ? [10, -34] : [-8, -46]; }
  private plainQ() {
    const T: Partial<Record<CharId, string>> = { hanhan: '在这里不能喊，我就用鼓说话。', beibei: '我摸摸看……这里静静的。', oudi: '这里没东西可以踢呀。', paipai: '我看看……没有闪光的东西。' };
    this.now(this.g.active, T[this.g.active] ?? '我看看……', 2);
  }

  // ======================= 提示：同一处试错 2 次或 40 秒没进展，自动给下一级；H 或「？」随时要 =======================
  hint() {
    if (this.side.hint()) return; const part = this.part(), st = part.step(), h = HINTS[st], [who, text] = h[Math.min(this.tier, 2)];
    this.now(who, text, 4.2);
    if (this.tier >= 1) { const p = part.target(st); if (p) this.mark(p); }
    if (this.tier >= 2) part.help?.(st);
    this.lastHint = { step: st, tier: this.tier + 1 }; this.tier = Math.min(this.tier + 1, 2); this.idle = 0; this.errs = 0;
  }
  /** 在那里竖一束金光，九秒 */
  mark(p: XZ) { this.beacon.position.set(p[0], floorY(p[0], p[1]) + 3, p[1]); this.beaconT = 9; }
  private tickHints(dt: number) {
    const st = this.part().step(); if (st !== this.stepNow) { this.stepNow = st; this.progress(); }
    if (this.panelEl || this.shout || this.busy || st === 'done' || st === 'watch') return;
    if (this.g.ui.busy()) return; this.idle += dt; if (this.errs >= 2 || this.idle >= 40) this.hint(); // 等「为什么没成」那句说完再给提示
  }
  private showKeys() {
    const k: [string, string][] = [], g = this.g, part = this.part();
    if (this.shout) k.push(['F', this.shout.words[this.shout.words.length - 1]]);
    else { if (!part.locked?.()) k.push(['W A S D', '走'], ['Shift', '跑'], ['空格', '跳']); if (g.squad.length > 1) k.push([g.squad.map((_, i) => i + 1).join(' '), '换人']); part.keys?.(k); this.isle.freeKeys(k); this.tree.freeKeys(k); this.side.keys(k); }
    g.ui.keys(hotKeys(k, this.tip, (key) => key !== 'F' || (this.shout ? this.shout.beat >= this.shout.words.length : part.fNow?.() ?? true)));
  }
  private showTask() { const part = this.part(), T: Task = { ...(this.side.task() ?? part.task(part.step())) }; if (this.shout) T.tip = `数到「${this.shout.words[this.shout.words.length - 1]}」，就按 [F]`; this.tip = T.tip ?? ''; const k = JSON.stringify(T); if (k !== this.lastObj) { this.lastObj = k; this.g.ui.task(T); } }

  // ======================= 面板 =======================
  panel(title: string, html: string, acts: Record<string, () => void>, kind: 'leaf' | 'water' | 'fine' = 'leaf') { if (!this.panelEl) { (window as any).__qhdPanel = true; this.g.input.releaseLock?.(); } this.panelEl = openPanel('ch5panel', title, html, acts, kind) as HTMLDivElement; }
  closePanel() { this.snd?.hush(); closePanel(); this.panelEl = null; (window as any).__qhdPanel = false; }
  get panelOpen() { return !!this.panelEl; }
  sfx(n: string) { if (n === 'try') return; this.snd.good(); }
  openNotes(page = 0, back: () => void = () => this.closePanel()) { this.panel('实验笔记', notesPage(this.s, page) + '<div class="row end"><button data-a="close">合上笔记</button></div>', { p0: () => this.openNotes(0, back), p1: () => this.openNotes(1, back), p2: () => this.openNotes(2, back), p3: () => this.openNotes(3, back), close: back }); }
  /** 试玩用：写一份那一段的存档，刷新后从开始画面进第五章就落在那里（会覆盖第五章进度） */
  jumps() { return jumpList(); }
  openJump() {
    const L = this.jumps(), acts: Record<string, () => void> = { close: () => this.closePanel() };
    L.forEach(([, sv], i) => { acts['j' + i] = () => { writeChapter('ch5', sv as unknown as Record<string, unknown>); this.g.noSave = true; try { history.replaceState(null, '', '#chapter-5'); } catch { /* */ } location.reload(); }; });
    this.panel('跳到某一段（试玩用）', jumpHtml('第五章', L.map(([n]) => n)).replace('再点「第五章」', document.documentElement.dataset.ch5solo ? '再点「继续冒险」' : '再点「第五章」'), acts);
  }
  finish() { if (this.s.stage === 'done' && this.panelEl) return; this.goto('done'); this.g.ui.clearLines(); this.result(); }
  private result() {
    const g = this.g, m = Math.floor(this.s.time / 60), sec = Math.round(this.s.time % 60), solo = document.documentElement.dataset.ch5solo, next = chapterOpen(6) && !solo;
    this.panel('第五章完成！', finale('大树的歌，找回来了！', ['beibei', 'hanhan', 'oudi', 'paipai', 'tangtuan', 'youyou', 'jiaxun', 'jiashuo'], [], [['c5harp', '石头琴'], ['c5drum', '大鼓'], ['c5sakura', '樱花开了']], `大树唱着：水被锁在云上了……<br>用时 ${m ? `${m} 分 ` : ''}${sec} 秒`)
      + `<div class="row" style="justify-content:center">${next ? '<button data-a="ch6">去第六章</button>' : ''}<button data-a="notes" class="${next ? 'alt' : ''}">看实验笔记</button><button class="alt" data-a="again">再玩一次</button>${solo ? '' : '<button class="alt" data-a="ch1">回到第一章</button>'}</div>`, {
      ch6: () => { this.closePanel(); g.enterChapter('ch6'); }, notes: () => this.openNotes(0, () => this.result()), ch1: () => { this.closePanel(); g.enterChapter('ch1'); },
      again: () => this.panel('从头再玩一次？', '<p class="q">这一章会从头开始，花也要重新开。</p><div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>', { no: () => this.result(), yes: () => { this.closePanel(); g.enterChapter('ch1'); writeChapter('ch5', FRESH5() as unknown as Record<string, unknown>); g.enterChapter('ch5'); } }) }, 'fine');
  }

  // ======================= 释放 =======================
  dispose() { delete DO_NOW.hanhan;
    this.art?.dispose(); this.art = null; this.closePanel(); this.tags.off(); dropTools(this.hud); for (const p of this.parts) p.dispose?.(); this.fx.dispose(); this.snd.dispose(); this.look5.dispose();
    const g = this.g; g.ui.gauge(null, null); g.ui.countEnd(); g.ui.bag([]); g.ui.fade(false); g.ui.theme(false); g.cinematic = null;
    for (const c of this.cols) g.ph.remove(c); this.cols.clear();
    for (const a of this.extras) { // actor.dispose 只放主贴图：法线、粗糙度等贴图和骨骼贴图在这里一起放掉
      a.root.traverse((o) => { const m = o as THREE.SkinnedMesh; if (!m.isMesh) return; m.skeleton?.dispose(); for (const mt of ([] as THREE.Material[]).concat(m.material)) for (const v of Object.values(mt)) if ((v as THREE.Texture)?.isTexture) (v as THREE.Texture).dispose(); }); a.dispose(g.ph); delete g.actors[a.def.id]; } this.extras = []; this.posts.clear(); this.flights.clear();
    for (const id of ['tangtuan', 'hanhan', 'paipai'] as CharId[]) { const a = g.actors[id]; a.goal = null; a.holding = false; a.interWant = null; }
    for (const x of this.geos) x.dispose(); for (const x of this.mats) x.dispose(); for (const x of this.texs) x.dispose(); this.geos.clear(); this.mats.clear(); this.texs.clear();
  }
}
