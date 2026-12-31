// 第二章·冲刷河岸：整章玩法（灰盒）。C3 追踪水痕 → C4 分队救援 → C5 材料与木盒 → C6 浮力实验 → C7 木筏急流 → C8 杠杆与石龟，
// 外加 C9 三级提示（H / 屏幕右下「？」）、C10 实验笔记（N / 「笔记」）。
// 依据：Codex《第二章落地设计 v002》（区域、坐标、状态名）+ Claude《第二章设计与任务单 v0.1》（两个实验、提示、笔记、30 分钟）。
// 用户已定：分队时西岸由涵涵、东岸由佑佑发起全队动作；木筏上「用力」由佑佑喊；答错不惩罚。
// 全部东西挂在第二章 shell 的 root 下；离开章节时 dispose() 释放自己建的网格、碰撞、DOM 面板和临时角色。
import { chapterOpen, Tags, TRIAL, phrases } from '../ui2/chapter_ui';
import { ico, pic, tool, rich, fontReady, Task, openPanel, closePanel, option, finale, MAP_BTN, menuTool } from '../ui2/ui2';
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Game } from '../game';
import { Actor } from '../actor';
import { CHARS, type CharId } from '../data/characters';
import { readChapter, writeChapter } from '../runtime/chapter_save';
import { buildTracks, type Ch2Tracks, type ClueId } from './chapter2_tracks';
import { Ch2Posts } from './ch2_posts';
import { buildPoolRim } from './ch2_pool';
import { Ch2World } from './ch2_world';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { buildRescueKit, type Ch2RescueKit, BRACE, LEVER, SENSE_EAST, SEG_END_X, SEGMENTS, STONE_Z, STONE_TOPS } from './chapter2_rescue_kit';
import { CH2_SPAWN, CH2_WATER_Y, CH2_WALK } from './chapter2_shell';
import { paintOver } from './ch2_envfix';
import { crispChar } from '../char_crisp';
import { makeCh2Audio } from './ch2_audio';
import type { ChapterTune } from './ch1_audio';
import { Ch2Extra } from './ch2_extra'; // 12-27 加内容：挑漂木、石钮和瀑布、山洞、碎片、笔记石
/** 0413 地面混合图对应的可走区（局部 x0,x1,z0,z1） */

export type Ch2Stage = 'tracks' | 'spotted' | 'reunited' | 'raft' | 'turtle' | 'done';
const WEST: CharId[] = ['tangtuan', 'hanhan', 'paipai'];
const EAST: CharId[] = ['youyou', 'beibei'];
const ALL5: CharId[] = ['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei'];
const V = (x: number, z: number, y = 0) => new THREE.Vector3(x, y, z);

// ---------- C5 材料 ----------
type MatKind = 'dry' | 'soaked' | 'rope' | 'oar';
const MATS: { id: string; kind: MatKind; x: number; z: number }[] = [
  { id: 'dry_w1', kind: 'dry', x: -16, z: -1 }, { id: 'dry_w2', kind: 'dry', x: -20, z: 13 },     // 西岸 2 根
  { id: 'dry_e1', kind: 'dry', x: 16, z: 4 }, { id: 'dry_e2', kind: 'dry', x: 11, z: -13 },        // 东岸 1 根 + 伙伴台旧浮木 1 根
  { id: 'soak_w1', kind: 'soaked', x: -13, z: -12 }, { id: 'soak_w2', kind: 'soaked', x: -15.5, z: -18 }, // 泡水木 2 根（C6 之后才分得出）
  { id: 'rope', kind: 'rope', x: -20, z: -6 },
  { id: 'oar', kind: 'oar', x: -19.2, z: -14.6 },                                                  // 旧船屋里，佑佑读门牌才开
];
const BOATHOUSE = V(-19, -14), BOATHOUSE_DOOR = V(-16.6, -14);
const CRATE = V(-12, 7), COVE = V(-7.6, 11), DOCK = V(-7, 6); // 试水槽靠河边、南北向放，别挡住 C3 的脚印路
// ---------- C7 木筏 ----------
const RAFT_PATH = [V(-3.2, 6), V(0, 11), V(0, 26), V(6, 33), V(12, 37), V(22.3, 41.5), V(27.4, 44.3), V(30.4, 45.2)];
const SEC_START = [0, 20.5, 46]; // 三段的起点（沿路径的距离，大约）：教学 / 礁石 / 倒木急流
const ROCKS = [{ d: 25, u: 1.0 }, { d: 31, u: -1.0 }, { d: 37, u: 0.9 }];
const LOG_D = 51, RAPID_D = 48.5;
// ---------- C8 石龟 ----------
const RAFT_PITCH = 0.215, RAFT_DIST = 5.8; // 漂流镜头：抬高一点，过礁石时石头不挡住筏尾
const CANOPY = [1.51, 1.42, 1.82]; // 帆布范围（离筏底的高度）：中间、两侧、上沿
const OAR_SLIDE = 0.08, OAR_TILT = 0.10; // 汤团的桨：往外滑几米、柄端压低多少弧度
const HEAD_IN = 0.30; // 石龟害怕时缩头多少米
const OAR_L = 2.0, OAR_PIV_Y = 0.325, OAR_TIP: [number, number] = [-0.9, 0.17]; // 练习石船桨：桨长、垫石顶上的桨轴高度、桨头（相对练习石）
const PRACTICE = V(30.6, 55.5), TURTLE = V(39, 56), PUSH_ST = V(39, 50.9), TOUCH_ST = V(32.9, 56), LOOK_ST = V(46.2, 56), EXIT_Z = 72.5;
const LANDING = V(31.5, 48.6);

interface FloatNote { guess: string[] | null; concl: number | null; tries: number }
interface LeverNote { guess: number | null; tried: number[]; concl: number | null }
interface Save {
  v: 2; cp: string; time: number; stage: Ch2Stage; clues: ClueId[]; segs: number; fails: number; relaxed: boolean;
  taken: string[]; carry: { dry: number; soaked: number; rope: boolean; oar: boolean }; boathouse: boolean; crafted: boolean;
  float: FloatNote & { done: boolean }; raftSec: number; lever: LeverNote & { done: boolean }; fulcrum: boolean; turtle: boolean; leaves: CharId[];
}
const FRESH = (): Save => ({ v: 2, cp: 'A_entry', time: 0, stage: 'tracks', clues: [], segs: 0, fails: 0, relaxed: false, taken: [], carry: { dry: 0, soaked: 0, rope: false, oar: false },
  boathouse: false, crafted: false, float: { guess: null, concl: null, tries: 0, done: false }, raftSec: 0, lever: { guess: null, tried: [], concl: null, done: false }, fulcrum: false, turtle: false, leaves: [] });

// ---------- C9 提示：每个卡点三级（问一句 → 指给你看 → 直接说做法） ----------
type Step = 'tracks' | 'post_brace' | 'post_lever' | 'sense' | 'shout' | 'window' | 'reunite' | 'gather' | 'float' | 'boathouse' | 'craft' | 'board' | 'steer' | 'rocks' | 'paddle' | 'lever' | 'fulcrum' | 'see_stone' | 'heartbeat' | 'exit' | 'done';
const HINTS: Record<Step, [CharId, string][]> = {
  tracks: [['hanhan', '地上的痕迹往哪边去了？'], ['paipai', '我用放大镜看看——跟着亮起来的脚印走。'], ['hanhan', '按 3 换派派，按 Q 举放大镜，走到发光的圈里。']],
  post_brace: [['hanhan', '闸门这边谁力气最大？'], ['tangtuan', '西岸上游那根撑杆，我去顶！'], ['hanhan', '换汤团（按 1），走到西岸上游发光的撑杆旁按 E。']],
  post_lever: [['youyou', '对岸那根拉杆谁来守？'], ['youyou', '我在对岸，拉杆就在我上游一点。'], ['hanhan', '按 G 换到对岸小队，佑佑走到发光的拉杆旁按 E。']],
  sense: [['beibei', '哪块石头是稳的？用耳朵听，用手摸……'], ['beibei', '我到河边蹲下摸一摸。'], ['youyou', '换北北，走到河边发光的地方按 Q 摸石头。']],
  shout: [['hanhan', '都站好了，还差什么？'], ['youyou', '要有人喊口令，水才会退。'], ['hanhan', '西岸换涵涵、对岸换佑佑，按 F 喊口令。']],
  window: [['youyou', '快！水退了！'], ['beibei', '踩着露出来的石头走到这一段的尽头。'], ['youyou', '北北一直往对岸走，走过这一段最后一块石头就稳住了。']],
  reunite: [['hanhan', '石头路通了！'], ['youyou', '我们过河去找大家。'], ['hanhan', '北北和佑佑沿着石头走到西岸。']],
  gather: [['youyou', '做木筏要什么？浮木、藤绳、船桨……'], ['youyou', '地图上的旧船屋在西岸上游，浮木两岸都有。'], ['hanhan', '找齐 4 根浮木、藤绳、船桨，拿到码头的木盒按 E。']],
  float: [['tangtuan', '这些木头都能浮吗？'], ['hanhan', '码头边的小水槽可以试一试。'], ['hanhan', '走到码头边的试水槽按 E，做浮力实验。']],
  boathouse: [['youyou', '船屋门上有门牌……'], ['youyou', '让我来读吧。'], ['hanhan', '换佑佑（按 4），走到船屋门口按 E 读门牌。']],
  craft: [['tangtuan', '材料齐了吗？'], ['hanhan', '木盒在码头上。'], ['hanhan', '带着材料到码头的木盒按 E。']],
  board: [['youyou', '木筏做好了！'], ['youyou', '大家到码头边上筏。'], ['hanhan', '走到码头边（发光处）按 E 上筏。']],
  steer: [['youyou', '我来掌舵！'], ['youyou', 'A 往左、D 往右。'], ['youyou', '按 A / D 让木筏左右挪。']],
  rocks: [['paipai', '前面有石头！'], ['paipai', '看礁石在哪边，往另一边划。'], ['paipai', '礁石在右就按 A，在左就按 D。']],
  paddle: [['youyou', '水太急了，要一起使劲！'], ['youyou', '听我喊，喊到「用力！」一起划。'], ['youyou', '喊到「用力！」的时候按 F，同时往左躲开倒木（A）。']],
  lever: [['tangtuan', '石龟壳缝里的石头太紧了……'], ['hanhan', '旁边那块练习石，先用船桨试试撬。'], ['hanhan', '走到西边的练习石按 E，做杠杆实验。']],
  fulcrum: [['tangtuan', '垫石放哪儿最省力？'], ['hanhan', '想想刚才的实验。'], ['hanhan', '支点放「近」——离夹石最近的地方。']],
  see_stone: [['beibei', '它的心跳好快……'], ['paipai', '我看看是哪里压着它。'], ['hanhan', '北北到西边按 Q 听心跳，派派到东边按 Q 看夹石。']],
  heartbeat: [['beibei', '等它的心跳慢下来。'], ['beibei', '我数「咚、咚」，第三下压。'], ['hanhan', '汤团在南边按 E 开始，数到「压！」再按 E。']],
  exit: [['youyou', '石龟让路了！'], ['hanhan', '北边就是出口。'], ['hanhan', '绕到石龟北边，从出口出去。']],
  done: [['hanhan', '我们做到了！'], ['hanhan', '第二章完成。'], ['hanhan', '第二章完成。']],
};

export class Ch2Play {
  g: Game; root: THREE.Group; tune: ChapterTune;
  tracks: Ch2Tracks; kit: Ch2RescueKit;
  s: Save;
  extras: Actor[] = [];
  team: 'west' | 'east' = 'west';
  private lastActive: Record<string, CharId> = { west: 'tangtuan', east: 'youyou' };
  posted: { brace: boolean; lever: boolean } = { brace: false, lever: false };
  posts: Ch2Posts | null = null; private drainV = 0; private practiceBall: THREE.Object3D | null = null; private artTexMats: THREE.Material[] = []; private poolRim: ReturnType<typeof buildPoolRim> | null = null; // 12-19 拉杆/撑杆美术和握杆
  sensed = [false, false, false];
  shout: { t: number; beat: number; kind: 'rescue'; who: CharId } | null = null;
  window: { t: number; dur: number; k: number; phase: 'rise' | 'open' | 'sink'; ok: boolean } | null = null;
  private geos: THREE.BufferGeometry[] = []; private mats: THREE.Material[] = []; private cols: RAPIER.Collider[] = [];
  private said = new Set<string>();
  private pickMeshes = new Map<string, THREE.Object3D>();
  private doorCol: RAPIER.Collider | null = null; private door!: THREE.Mesh;
  private raftMesh!: THREE.Group; private raft: { d: number; u: number; speed: number; sec: number; hitT: number; rhythm: { t: number; beat: number } | null; paddled: boolean; warned: Set<number> } | null = null;
  private rocks: THREE.Mesh[] = []; private log!: THREE.Mesh;
  private sample: { dry: THREE.Mesh; soaked: THREE.Mesh; slab: THREE.Mesh; w1: THREE.Mesh; w2: THREE.Mesh; anim: { t: number; mode: 'drop' | 'weight' } | null };
  private leverRig: { plank: THREE.Group; slot: number; anim: { t: number; slot: number } | null; fulc: THREE.Mesh; shaft: THREE.Mesh; blade: THREE.Mesh; slots: THREE.Mesh[]; oarArt: THREE.Object3D | null };
  private slotTex: THREE.Texture[] = []; private fontOn = false; private redraw: (() => void)[] = []; // 画布上的字：字体到了重画一遍
  private turtle: { body: THREE.Object3D; stone: THREE.Mesh; fulcrum: THREE.Mesh; heard: boolean; seen: boolean; rhythm: { t: number; beat: number } | null; pop: number; calm: number };
  private exitCol: RAPIER.Collider | null = null;
  private beacon!: THREE.Mesh; private beaconT = 0; /** 石龟旁的站位光圈：轮到谁，谁的位置一直亮着（任务卡写的「发光的圈」） */ private stRing!: THREE.Group;
  // 提示
  private step: string = 'tracks'; private tier = 0; private stepIdle = 0; stepErr = 0;
  /** 12-27 加内容的总管 */ x2!: Ch2Extra;
  private panelEl: HTMLDivElement | null = null; private hud: HTMLDivElement;
  private fallT = 0; private fallen: Actor | null = null;
  private youyouPath: THREE.Vector3[] = [];
  /** 北北摸完稳石后守着的石头路起点（局部）；退水开始时清掉 */
  private bbSpot: THREE.Vector3 | null = null;

  constructor(g: Game) {
    this.g = g; const sh = g.ch2!; this.root = sh.root; g.ui.theme(true); g.ui.party(g.squad, g.active); // 12-25 界面标准 v1：先在第二章用
    void fontReady().then(() => { if (!this.disposed) { this.fontOn = true; for (const d of this.redraw) d(); } });
    const raw = readChapter('ch2') as any;
    this.s = Object.assign(FRESH(), raw && raw.v === 2 ? raw : {}, raw && raw.v !== 2 && raw ? { time: raw.time || 0, clues: raw.clues || [], stage: raw.stage === 'spotted' ? 'spotted' : 'tracks' } : {});
    this.tracks = buildTracks(this.root);
    for (const c of this.tracks.clues) c.found = this.s.clues.includes(c.id);
    const water = this.root.getObjectByName('ch2_water') as THREE.Mesh;
    this.kit = buildRescueKit(this.root, g.ph, (x, y, z) => sh.world(x, y, z), water);
    this.sample = this.buildCove(); this.buildMats(); this.buildBoathouse(); this.buildRaft(); this.leverRig = this.buildPractice(); this.turtle = this.buildTurtle();
    this.beacon = this.mesh(new THREE.CylinderGeometry(0.35, 0.35, 6, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }));
    this.beacon.position.y = 3; this.root.add(this.beacon);
    { // 站位光圈：地上一个圈，外面一圈矮光，草高也看得见
      const wall = new THREE.CylinderGeometry(0.78, 0.7, 0.55, 40, 1, true), p = wall.attributes.position, c = new Float32Array(p.count * 4);
      for (let i = 0; i < p.count; i++) c.set([1, 0.86, 0.5, p.getY(i) > 0 ? 0 : 0.75], i * 4);
      wall.setAttribute('color', new THREE.BufferAttribute(c, 4)); wall.translate(0, 0.275, 0);
      const flat = new THREE.RingGeometry(0.56, 0.72, 40); flat.rotateX(-Math.PI / 2); flat.translate(0, 0.04, 0);
      this.stRing = new THREE.Group(); this.stRing.name = 'ch2_turtle_ring'; this.stRing.visible = false;
      this.stRing.add(this.mesh(wall, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide })), this.mesh(flat, new THREE.MeshBasicMaterial({ color: 0xffd27a, transparent: true, opacity: 0.85, depthWrite: false })));
      this.root.add(this.stRing);
    }
    this.exitCol = g.ph.box(sh.world(40, 1, 68.2), { x: 8, y: 2, z: 0.4 }); this.cols.push(this.exitCol);
    this.hud = this.buildHud(); this.x2 = new Ch2Extra(this);
    void this.loadArt().catch((e) => console.error('第二章美术没装完', e)).finally(() => this.loadVeil(false)); // 遮罩等木筏、水闸、道具都装好才拉开（12-29；以前地形一好就拉开，后面的还在下）
    this.applyLook(); this.buildWater();
    this.restore();
    this.tune = makeCh2Audio(this, () => !!this.world?.ready); // 背景音乐、风声、鸟叫
  }

  // ======================= 搭场景 =======================
  private mesh(geo: THREE.BufferGeometry, mat: THREE.Material) { this.geos.push(geo); this.mats.push(mat); return new THREE.Mesh(geo, mat); }
  private std(c: number) { return new THREE.MeshStandardMaterial({ color: c, roughness: 0.9 }); }
  private W(v: THREE.Vector3, y = v.y) { return this.g.ch2!.world(v.x, y, v.z); }
  private buildMats() {
    for (const m of MATS) {
      let o: THREE.Object3D;
      if (m.kind === 'dry' || m.kind === 'soaked') { o = this.mesh(new THREE.CylinderGeometry(0.16, 0.18, 1.6, 8), this.std(m.kind === 'dry' ? 0xc9a774 : 0x6e5a42)); o.rotation.set(Math.PI / 2, 0, 0.4); o.position.set(m.x, 0.17, m.z); }
      else if (m.kind === 'rope') { o = this.mesh(new THREE.TorusGeometry(0.28, 0.06, 6, 16), this.std(0xc79a5c)); o.rotation.x = Math.PI / 2; o.position.set(m.x, 0.07, m.z); const o1 = o as THREE.Mesh, o2 = new THREE.Mesh(o1.geometry, o1.material); o2.position.set(0.05, 0.04, -0.09); o2.rotation.set(0.12, 0.05, 0.4); o2.scale.setScalar(0.92); o2.castShadow = true; o.add(o2); } // 麻绳色、两圈叠着：原来绿圈放在绿草上看不见
      else { o = this.mesh(new THREE.BoxGeometry(0.16, 0.06, 1.5), this.std(0xa07a4a)); o.position.set(m.x, 0.05, m.z); o.rotation.y = 0.6; }
      o.name = 'ch2_mat_' + m.id; o.castShadow = true; this.root.add(o); this.pickMeshes.set(m.id, o);
    }
  }
  private bhGray: THREE.Object3D[] = [];
  private buildBoathouse() {
    const n0 = this.root.children.length;
    const wall = this.std(0x7c6448), sh = this.g.ch2!, ph = this.g.ph;
    const box = (x: number, z: number, sx: number, sz: number, h = 2.2) => { const b = this.mesh(new THREE.BoxGeometry(sx, h, sz), wall); b.position.set(x, h / 2, z); b.castShadow = true; this.root.add(b); this.cols.push(ph.box(sh.world(x, h / 2, z), { x: sx, y: h, z: sz })); };
    box(-21, -14, 0.3, 4); box(-19, -16, 4, 0.3); box(-19, -12, 4, 0.3); box(-17, -15.4, 0.3, 1.2); box(-17, -12.6, 0.3, 1.2);
    const roof = this.mesh(new THREE.BoxGeometry(4.6, 0.2, 4.6), this.std(0x5a4632)); roof.position.set(-19, 2.3, -14); this.root.add(roof);
    this.door = this.mesh(new THREE.BoxGeometry(0.15, 2.0, 1.6), this.std(0x8a6a3e)); this.door.position.set(-17, 1.0, -14); this.root.add(this.door);
    const sign = this.mesh(new THREE.BoxGeometry(0.06, 0.4, 0.9), this.std(0xd8c49a)); sign.position.set(-16.9, 2.0, -14); this.root.add(sign);
    this.doorCol = ph.box(sh.world(-17, 1.0, -14), { x: 0.3, y: 2, z: 1.6 }); this.cols.push(this.doorCol);
    this.bhGray = this.root.children.slice(n0);
  }
  private buildCove() {
    // C6 试水槽：码头边一个木水槽（不挖地，免得碰撞复杂）。三个样品一样大：干浮木、泡水木、石板
    const tub = this.mesh(new THREE.BoxGeometry(1.3, 0.6, 2.6), this.std(0x8a6a44)); tub.position.set(COVE.x, 0.3, COVE.z); this.root.add(tub); this.tubMesh = tub;
    this.cols.push(this.g.ph.box(this.W(COVE, 0.3), { x: 1.3, y: 0.6, z: 2.6 }));
    const water = this.mesh(new THREE.PlaneGeometry(1.1, 2.4), new THREE.MeshStandardMaterial({ color: 0x6fa3ad, transparent: true, opacity: 0.75, roughness: 0.2 }));
    water.rotation.x = -Math.PI / 2; water.position.set(COVE.x, 0.56, COVE.z); this.root.add(water); this.tubWater = water; // 0427：槽口高 0.60，水面放在槽口下面（v121b 时这句被注释吞掉了，水槽没水，11-18 修）
    // 三个样品沿水槽一字排开（北→南：干浮木、泡水木、石板），没放下水时摆在水槽西边的木板上
    const mk = (c: number, z: number) => { const m = this.mesh(new THREE.BoxGeometry(0.3, 0.18, 0.5), this.std(c)); m.position.set(COVE.x - 0.95, 0.95, COVE.z + z); m.userData.z = COVE.z + z; m.castShadow = true; this.root.add(m); return m; };
    const w = (z: number) => { const m = this.mesh(new THREE.SphereGeometry(0.09, 8, 6), this.std(0x8b8b86)); m.position.set(COVE.x - 1.25, 0.95, COVE.z + z); m.visible = false; this.root.add(m); return m; };
    return { dry: mk(0xc9a774, -0.8), soaked: mk(0x6e5a42, 0), slab: mk(0x8f8f8a, 0.8), w1: w(-0.8), w2: w(0), anim: null as null | { t: number; mode: 'drop' | 'weight' } };
  }
  private buildRaft() {
    const g = new THREE.Group(); g.name = 'ch2_raft';
    for (let i = 0; i < 5; i++) { const log = this.mesh(new THREE.CylinderGeometry(0.2, 0.2, 3.0, 8), this.std(0xc9a774)); log.rotation.x = Math.PI / 2; log.position.set(-0.84 + i * 0.42, 0, 0); g.add(log); }
    const tie = this.mesh(new THREE.BoxGeometry(2.2, 0.06, 0.12), this.std(0x6f8a3a)); tie.position.set(0, 0.2, 0.9); g.add(tie); const tie2 = tie.clone(); tie2.position.z = -0.9; g.add(tie2);
    const oar = this.mesh(new THREE.BoxGeometry(0.1, 0.05, 1.6), this.std(0xa07a4a)); oar.position.set(0, 0.35, 1.5); oar.rotation.x = 0.3; g.add(oar);
    g.visible = false; this.root.add(g); this.raftMesh = g;
    const rockM = this.std(0x6d6a63);
    for (const r of ROCKS) { const m = this.mesh(new THREE.DodecahedronGeometry(0.85, 0), rockM); const p = this.pathAt(r.d, r.u); m.position.set(p.x, CH2_WATER_Y + 0.25, p.z); m.castShadow = true; this.root.add(m); this.rocks.push(m); }
    this.log = this.mesh(new THREE.CylinderGeometry(0.35, 0.4, 3.6, 10), this.std(0x5e4630));
    const lp = this.pathAt(LOG_D, 1.0), dir = this.pathDir(LOG_D); this.log.position.set(lp.x, CH2_WATER_Y + 0.12, lp.z); this.log.rotation.set(0, Math.atan2(dir.x, dir.z) + Math.PI / 2, Math.PI / 2); this.log.castShadow = true; this.root.add(this.log);
  }
  private buildPractice() {
    // C8 练习石：圆石卡在两块岩石间 + 带 3 个槽的石板 + 船桨当撬棍
    const base = this.mesh(new THREE.BoxGeometry(2.6, 0.12, 0.7), this.std(0x9a9488)); base.position.set(PRACTICE.x, 0.06, PRACTICE.z); base.name = 'ch2_practice_gray'; this.root.add(base);
    const ball = this.mesh(new THREE.SphereGeometry(0.32, 12, 8), this.std(0x7d7a70)); ball.position.set(PRACTICE.x - 1.1, 0.4, PRACTICE.z); ball.name = 'ch2_practice_ball'; this.root.add(ball);
    for (const dz of [-0.5, 0.5]) { const r = this.mesh(new THREE.BoxGeometry(0.5, 0.6, 0.3), this.std(0x6d6a63)); r.position.set(PRACTICE.x - 1.1, 0.3, PRACTICE.z + dz); r.name = 'ch2_practice_gray'; this.root.add(r); }
    // 12-19 美术评审：槽原来是不受光的黑块（像洞或 UI），改成深褐浅槽 + 前面立槽号牌，实验时当前槽发暖光
    const slots: THREE.Mesh[] = [];
    [-0.6, 0, 0.6].forEach((dx, i) => {
      const sm = new THREE.MeshStandardMaterial({ color: 0x5a4630, roughness: 1, emissive: 0xffc870, emissiveIntensity: 0 });
      const s = this.mesh(new THREE.BoxGeometry(0.18, 0.02, 0.52), sm); s.position.set(PRACTICE.x + dx, 0.085, PRACTICE.z); // 嵌在 practice_v006 石板自带的槽里（槽底约 0.075），灰盒石板时露在上面也不突兀
      this.root.add(s); slots.push(s);
      const cv = document.createElement('canvas'); cv.width = cv.height = 64; const cx = cv.getContext('2d')!;
      const draw = () => { cx.fillStyle = '#fffef8'; cx.beginPath(); cx.arc(32, 32, 31, 0, 7); cx.fill(); cx.fillStyle = '#3c8d4c'; cx.beginPath(); cx.arc(32, 32, 26, 0, 7); cx.fill(); cx.fillStyle = '#fff'; cx.font = '700 40px "QHD Round",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(String(i + 1), 32, 34); }; draw();
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; this.slotTex.push(tx); this.redraw.push(() => { draw(); tx.needsUpdate = true; });
      const tag = this.mesh(new THREE.CircleGeometry(0.09, 20), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.9 })); tag.position.set(PRACTICE.x + dx, 0.2, PRACTICE.z + 0.37); tag.rotation.x = -0.5; this.root.add(tag);
    });
    // 12-19 船桨：桨叶那头始终插在圆石右下方（OAR_TIP），桨杆搭在垫石顶上，垫石换槽时桨跟着重新搭，不再和圆石脱开（Codex 0435 说的问题）
    const plank = new THREE.Group(); plank.position.set(PRACTICE.x - 0.6, OAR_PIV_Y, PRACTICE.z); this.root.add(plank);
    const wood = this.std(0xa07a4a);
    const shaft = this.mesh(new THREE.CylinderGeometry(0.026, 0.026, OAR_L, 8), wood); shaft.rotation.z = Math.PI / 2; shaft.name = 'ch2_oar_shaft'; plank.add(shaft);
    const blade = this.mesh(new THREE.BoxGeometry(0.42, 0.03, 0.17), wood); blade.name = 'ch2_oar_blade'; plank.add(blade);
    // 垫石：三棱柱楔块（侧面看是三角形，和课本里画的支点一样），顶棱正好托住桨杆
    const R3 = 0.15, fulc = this.mesh(new THREE.CylinderGeometry(R3, R3, 0.4, 3), this.std(0x8f8f8a)); fulc.rotation.set(-Math.PI / 2, 0, 0); // 绕 x 转 -90°：三棱柱的一条棱朝上
    fulc.position.set(PRACTICE.x - 0.6, OAR_PIV_Y - 0.025 - R3, PRACTICE.z); this.root.add(fulc);
    plank.visible = false; fulc.visible = false;
    this.cols.push(this.g.ph.box(this.W(PRACTICE, 0.3), { x: 2.6, y: 0.6, z: 0.8 }));
    const rig = { plank, slot: -1, anim: null as null | { t: number; slot: number }, fulc, shaft, blade, slots, oarArt: null as THREE.Object3D | null };
    this.setOar(rig, 0, 0); return rig;
  }
  /** 船桨搭在第 slot 个槽的垫石上，往下压到圆石抬起 rise 米（0 = 刚好搭着）。返回圆石抬起量 */
  private setOar(L: { plank: THREE.Group; fulc: THREE.Mesh; shaft: THREE.Mesh; blade: THREE.Mesh; slots?: THREE.Mesh[]; oarArt?: THREE.Object3D | null }, slot: number, rise: number, wobble = 0) {
    const sx = PRACTICE.x + [-0.6, 0, 0.6][slot], tipX = PRACTICE.x + OAR_TIP[0], tipY = OAR_TIP[1];
    const dx = sx - tipX, dy = OAR_PIV_Y - tipY, Lt = Math.hypot(dx, dy), phi = Math.atan2(dy, dx);
    // 往下压 θ：桨头升高 Lt·(sinφ − sin(φ−θ))；按要抬的高度反解 θ
    const th = Math.max(0, phi - Math.asin(Math.max(-1, Math.min(1, Math.sin(phi) - rise / Lt)))) + wobble;
    L.plank.position.set(sx, OAR_PIV_Y, PRACTICE.z); L.plank.rotation.z = phi - th;
    L.shaft.position.x = -Lt + OAR_L / 2; L.blade.position.x = -Lt + 0.2; if (L.oarArt) L.oarArt.position.x = -Lt;
    L.fulc.position.x = sx;
    L.slots?.forEach((m, i) => { (m.material as THREE.MeshStandardMaterial).emissiveIntensity = i === slot && L.plank.visible ? 0.25 : 0; });
    return rise;
  }
  private buildTurtle() {
    const body = this.root.getObjectByName('ch2_turtle_marker')!;
    const stone = this.mesh(new THREE.DodecahedronGeometry(0.45, 0), this.std(0x9a8a6a)); stone.position.set(TURTLE.x, 1.55, TURTLE.z - 2.2); stone.castShadow = true; this.root.add(stone);
    const fulcrum = this.mesh(new THREE.DodecahedronGeometry(0.42, 0), this.std(0x7d8286)); fulcrum.scale.set(1, 0.85, 0.8); fulcrum.position.set(TURTLE.x, 0.02, 52.6); fulcrum.visible = false; this.root.add(fulcrum);
    return { body, stone, fulcrum, heard: false, seen: false, rhythm: null as null | { t: number; beat: number }, pop: 0, calm: 0 };
  }
  private buildHud() {
    const d = document.createElement('div'); d.id = 'ch2hud'; d.className = 'qtools';
    d.style.cssText = 'position:fixed;right:18px;bottom:18px;z-index:25;display:flex;gap:10px';
    d.innerHTML = menuTool() + tool('data-h="notes"', 'book', '笔记', 'N') + tool('data-h="hint"', 'bulb', '提示', 'H') + (TRIAL ? tool('data-h="jump" title="试玩用：直接跳到某一段"', 'skip', '跳段').replace('class="tb"', 'class="tb sm"') : '');
    d.addEventListener('mousedown', (e) => e.stopPropagation());
    d.addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest('button'); if (!b || !b.dataset.h) return; e.stopPropagation(); if (b.dataset.h === 'hint') this.hint(); else if (b.dataset.h === 'jump') this.openJump(); else this.openNotes(); });
    document.body.appendChild(d); const sb = document.getElementById('sndBtn'); if (sb) d.prepend(sb); // 喇叭按钮和这一排放在一起
    return d;
  }

  // ======================= 试玩跳段（用户 11-15：方便直接看 C12 美术）=======================
  // 写一份对应阶段的存档，刷新页面后从开始画面进第二章就落在那一段；会覆盖第二章当前进度
  private openJump() {
    const all = MATS.map((m) => m.id), done = { float: { guess: null, concl: null, tries: 0, done: true } };
    const base = (o: Partial<Save>): Save => Object.assign(FRESH(), o), X = (o: Partial<Save>, x: Record<string, unknown>) => Object.assign(base(o), { x }) as Save;
    const P: Record<string, [string, Save, [number, number] | null]> = {
      camp: ['营火边：跟着痕迹找人', base({}), null],
      jam: ['挑漂木（新）', base({ stage: 'spotted', clues: ['twig', 'prints', 'water'] }), [-9, -13]],
      rescue: ['分两队：退水过石头路', X({ stage: 'spotted', clues: ['twig', 'prints', 'water'] }, { got: 4 }), [-9, -5]],
      knob: ['石钮和瀑布（新）', X({ stage: 'reunited', clues: ['twig', 'prints', 'water'], segs: 3 }, {}), [-10, -34.5]],
      cave: ['瀑布后的山洞（新）', X({ stage: 'reunited', clues: ['twig', 'prints', 'water'], segs: 3 }, { falls: true }), [-8.4, -38]],
      craft: ['找材料，做木筏', base({ stage: 'reunited', clues: ['twig', 'prints', 'water'], segs: 3 }), [-10, 9]],
      raft: ['上木筏，漂过急流', base({ stage: 'reunited', clues: ['twig', 'prints', 'water'], segs: 3, taken: all, carry: { dry: 4, soaked: 2, rope: true, oar: true }, boathouse: true, crafted: true, ...done }), [-7, 4.5]],
      turtle: ['帮石龟撬开石头', base({ stage: 'turtle', clues: ['twig', 'prints', 'water'], segs: 3, taken: all, boathouse: true, crafted: true, raftSec: 3, ...done }), null],
      note: ['出口的笔记石（新）', base({ stage: 'turtle', clues: ['twig', 'prints', 'water'], segs: 3, taken: all, boathouse: true, crafted: true, raftSec: 3, ...done, lever: { guess: 0, tried: [0, 1], concl: 0, done: true }, fulcrum: true, turtle: true }), [39.5, 65]],
    };
    const acts: Record<string, () => void> = { close: () => this.closePanel() };
    for (const [k, [, sv, at]] of Object.entries(P)) acts[k] = () => {
      sv.leaves = []; writeChapter('ch2', sv as unknown as Record<string, unknown>);
      try { sessionStorage.setItem('qhd_ch2_at', at ? JSON.stringify(at) : ''); history.replaceState(null, '', '#chapter-2'); } catch { /* 存不了就只换存档 */ }
      this.disposed = true; location.reload();
    };
    this.panel('跳到某一段', '<p>试玩用。会换掉第二章现在的进度，页面刷新后点开始画面右边的「第二章」进来。</p>'
      + Object.entries(P).map(([k, [n]], i) => option(k, i + 1, n)).join('') + '<div class="row end"><button class="alt" data-a="close">不跳了</button></div>', acts, 'skip');
  }

  // ======================= 存档 / 恢复 =======================
  save() {
    if (this.g.noSave) return;
    this.s.time = this.g.ch2Time; this.s.clues = this.tracks.clues.filter((c) => c.found).map((c) => c.id);
    writeChapter('ch2', this.s as any);
  }
  private restore() {
    const s = this.s, g = this.g, sh = g.ch2!;
    for (let k = 0; k < s.segs; k++) this.kit.lock(k);
    if (s.segs > 0) sh.gates.stones_e.setOpen(true);
    if (s.segs >= 3) sh.gates.stones_w.setOpen(true);
    for (const id of s.taken) this.pickMeshes.get(id)!.visible = false;
    if (s.boathouse) this.openDoor();
    if (s.crafted) this.showRaftAtDock();
    if (s.lever.done) { this.leverRig.plank.visible = true; this.leverRig.fulc.visible = true; }
    if (s.fulcrum) this.turtle.fulcrum.visible = true;
    if (s.turtle) this.calmTurtle(true);
    if (s.stage === 'raft') s.stage = 'reunited'; // 木筏中途存的档：回码头重新上筏（检查点只在码头）
    if (s.stage !== 'tracks') this.spawnExtras();
    if (s.stage === 'turtle' || s.stage === 'done') { this.setSquad(ALL5, 'tangtuan'); this.placeAll(LANDING); this.yaw0 = -2.4; /* 存档、跳段直接到石龟段：镜头朝着石龟，不背对它 */ }
    else if (s.stage === 'reunited') { this.setSquad(ALL5, 'hanhan'); }
    this.refreshLeaves(); this.x2.restore();
    try { const at = sessionStorage.getItem('qhd_ch2_at'); sessionStorage.removeItem('qhd_ch2_at'); if (at) { const [x, z] = JSON.parse(at); this.placeAll(V(x, z)); } } catch { /* 没有跳段位置 */ }
  }

  // ======================= 队伍 =======================
  private spawnExtras() {
    if (this.extras.length) return;
    const g = this.g, sh = g.ch2!;
    const yyPos = this.s.stage === 'spotted' ? V(12, -9) : V(-9, 22), bbPos = this.s.stage === 'spotted' ? (this.s.segs > 0 ? V(SEG_END_X[this.s.segs - 1], STONE_Z, STONE_TOPS[3]) : V(14, -11)) : V(-10, 23);
    const yy = new Actor(CHARS.youyou, g.ph, g.scene, sh.world(yyPos.x, yyPos.y + 0.05, yyPos.z));
    const bb = new Actor(CHARS.beibei, g.ph, g.scene, sh.world(bbPos.x, bbPos.y + 0.05, bbPos.z));
    g.actors.youyou = yy; g.actors.beibei = bb; this.extras = [yy, bb];
    (g as any).loadCharModel?.('youyou'); (g as any).loadCharModel?.('beibei'); // C12 Codex 正式模型（地址里没有就保持灰盒）
  }
  setSquad(ids: CharId[], active: CharId) {
    const g = this.g; g.squad = ids.slice(); g.observing = false; g.ui.observe(false);
    g.active = ids.includes(active) ? active : ids[0]; g.crumbs = [];
    for (const id of ids) { const a = g.actors[id]; if (a && !(id === 'tangtuan' && this.posted.brace) && !(id === 'youyou' && this.posted.lever)) { a.goal = null; a.holding = false; } }
    g.ui.party(g.squad, g.active); this.repostAll();
  }
  /** 守岗位的人（汤团撑杆、佑佑拉杆、北北石头路起点）：不是自己在操作时就回到岗位站着。换人、换队后都要重新挂上 */
  private repostAll() {
    const g = this.g;
    const keep = (id: CharId, on: boolean, p: THREE.Vector3 | null) => { const a = g.actors[id]; if (!a || !on || !p || g.active === id) return; a.goal = this.W(p, 0.05); a.holding = true; };
    keep('tangtuan', this.posted.brace, BRACE); keep('youyou', this.posted.lever, LEVER); keep('beibei', !!this.bbSpot, this.bbSpot);
    if (this.s.stage === 'turtle') for (const [id, p] of Object.entries(this.tPost) as [CharId, THREE.Vector3][]) keep(id, true, p);
  }
  // 石龟（用户 11-16）：①涵涵按 F 分站位：北北→西边听心跳、派派→东边看壳缝、汤团→南边压船桨；②自己走过去的人，换人后也留在站位上
  private tPost: Partial<Record<CharId, THREE.Vector3>> = {};
  private static T_ST: [CharId, THREE.Vector3, string][] = [['beibei', TOUCH_ST, '北北去石龟西边听心跳'], ['paipai', LOOK_ST, '派派去东边看壳缝'], ['tangtuan', PUSH_ST, '汤团去南边拿船桨']];
  private turtleAssign() {
    const g = this.g;
    for (const [id, p] of Ch2Play.T_ST) if (g.actors[id] && g.active !== id) this.tPost[id] = p;
    this.repostAll();
    g.ui.say('hanhan', Ch2Play.T_ST.map((x) => x[2]).join('，') + '！到了以后换过去，按 Q 或 E。', 3.6, undefined, true);
  }
  private sw(id: CharId) {
    const prev = this.g.active;
    if (this.s.stage === 'turtle') { const st = Ch2Play.T_ST.find((x) => x[0] === prev); if (st && this.distL(st[1]) < 2.2) this.tPost[prev] = st[1]; }
    delete this.tPost[id];
    this.g.switchTo(id); this.repostAll();
  }
  private setTeam(t: 'west' | 'east', who?: CharId) {
    this.lastActive[this.team] = this.g.active; this.team = t;
    this.setSquad(t === 'west' ? WEST : EAST, who ?? this.lastActive[t]);
  }
  private placeAll(p: THREE.Vector3) {
    this.g.squad.forEach((id, i) => this.g.actors[id]?.teleport(this.W(V(p.x + [0, -1.25, 1.2, -.45, .95][i % 5], p.z + [0, .45, .7, 1.6, 1.9][i % 5]), 0.05), 0)); // 错开站，不排成一条线互相挡住
    this.g.crumbs = [];
  }
  private refreshLeaves() { this.g.ui.leaves([...this.g.leaves, ...this.s.leaves]); }
  private giveLeaf(who: CharId) { if (this.s.leaves.includes(who)) return; this.s.leaves.push(who); this.refreshLeaves(); this.g.leader.playOnce('cheer'); this.g.ui.say(who, '光之叶亮了！', 2.2); }

  // ======================= 主循环 =======================
  // ======================= C12 美术（Codex 资产）=======================
  // 做法：灰盒的碰撞和玩法一律不动，只把灰盒方块换成透明、把 Codex 模型挂上去跟着动。?ch2art=0 或 ?gray=1 回到纯灰盒
  private art: { stones: THREE.Object3D[]; grayStones: THREE.Object3D[]; seats: Partial<Record<CharId, THREE.Object3D>>; banks?: number; plants?: { instances: number; meshes: number }; habitat?: number; props?: number; posts?: { brace: boolean; lever: boolean; practice: boolean; oar: boolean; pool: boolean } } | null = null;
  private ttRow: THREE.Object3D | null = null; private rowActs: THREE.AnimationAction[] = []; private rowOn = false;
  private logRing: THREE.Mesh | null = null; /** 石龟四只脚的水圈：[圈, 离龟心的 x、z] */ private footRings: [THREE.Mesh, number, number][] = [];
  private fireOn = false; private fireLight: THREE.PointLight | null = null; private tubMesh: THREE.Mesh | null = null; private tubWater: THREE.Mesh | null = null; private tubLevel = 0.56;
  private setTubLevel(y: number) { this.tubLevel = y; if (this.tubWater) this.tubWater.position.y = y; }
  private artTex: THREE.Texture[] = [];
  private artDoor: { play(): void } | null = null; private artDoorAction: THREE.AnimationAction | null = null; private artDoorStop = 0; private artTumble: (() => void) | null = null;
  world: Ch2World | null = null;
  private disposed = false; private artObjs: THREE.Object3D[] = []; private artMixers: THREE.AnimationMixer[] = [];
  private async loadArt() {
    const q = new URLSearchParams(location.search), base = q.get('ch2art') ?? (window as any).__DEFAULT_MODELS?.ch2art;
    if (!base || base === '0' || q.has('gray')) return;
    this.loadVeil(true); // 要在第一个 await 之前盖上，不然第一句对白会抢在前面
    const { loadGLB } = await import('../assets');
    const ldG = (n: string) => loadGLB(base + n).then((m) => m, (e) => { console.error('第二章美术加载失败', n, e); return null; });
    const ld = (n: string) => ldG(n).then((m) => m?.scene ?? null);
    const hide = new THREE.MeshBasicMaterial({ visible: false }); this.mats.push(hide);
    // 12-25 世界 2.0：连续河谷地形 + 草木石头 + 水 + 天空（全部自制）。加载好了才把灰盒的地面、矮坎、土坡变透明；碰撞一律不动
    // 营火的点光一开始就建好、亮度 0：灯的数量中途变化会让所有着色器重编一遍（卡一下）
    { const L = new THREE.PointLight(0xffa04a, 0, 7, 1.6); L.position.set(-12.5, 0.9, 26.5); L.name = 'ch2_fire_light'; this.root.add(L); this.fireLight = L; }
    const first = Promise.all(['sluice.wasm', 'floatwood_dry.wasm', 'floatwood_soaked.wasm'].map(ld)); // 和世界一起下载
    { const w = this.world = new Ch2World(base + 'w2/', { origin: this.g.ch2!.world(0, 0, 0), water: this.root.getObjectByName('ch2_water') as THREE.Mesh | undefined, foam: this.foamPts().filter((v) => v.z < 2.3), path: RAFT_PATH.map((v) => new THREE.Vector2(v.x, v.z)) });
      try { if (!(await w.load()) || this.disposed) { w.dispose(); return; }
        const Q = (window as any).__qhd; this.applyWorldLook(); try { // 要按「画到后期缓冲」的版本编（直接上屏的版本用不上）；最多等 6 秒
          const R = Q.renderer as THREE.WebGLRenderer, rt = R.getRenderTarget(); R.setRenderTarget(Q.composer?.readBuffer ?? null); const job = R.compileAsync(w.group, Q.camera, Q.scene); R.setRenderTarget(rt); await Promise.race([job.catch(() => 0), new Promise((ok) => setTimeout(ok, 6000))]); } catch { /* 编不了就边画边编 */ } if (this.disposed) { w.dispose(); return; }
        this.worldCols(); w.attachWater(); this.root.add(w.group); this.x2.dress(w); (window as any).__qhdPreRender = (c: THREE.PerspectiveCamera) => { if (this.artDone && ((window as any).__qhd.sun as THREE.DirectionalLight).shadow.map) this.world?.reflectStep(Q.renderer, Q.scene, [...Object.values(this.g.actors).map((a) => a.root), this.raftMesh, this.turtle.body], !!(window as any).__qhdManual); this.world?.cull(c); if (this.world?.lite) { const sh = ((window as any).__qhd.sun as THREE.DirectionalLight).shadow; this.fr2 = !this.fr2; sh.needsUpdate = this.fr2 || !sh.map; } }; // 隔帧更新要在这里（每帧只来一次；逻辑一帧可能走两步）；阴影图还没有时必须画，不然受光的东西全都画不出来
        const ids = new Set(CH2_WALK.map((r) => 'ch2_' + r.id));
        this.root.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && (ids.has(c.name) || c.name === 'ch2_riverbed' || /^ch2_(berm|river_curb|pool_curb)_/.test(c.name))) { m.material = hide; m.castShadow = false; } }); }
      catch (e) { console.error('第二章新地形加载失败', e); w.dispose(); this.world = null; this.worldLook?.(); if (!this.disposed) this.buildWater(true); } }
    if (this.disposed) return;
    const [sluiceM, dryM, soakM] = await first;
    const [raftG, ttG] = await Promise.all([ldG('raft.wasm'), ldG('../v2/tangtuan_row.wasm')]); const raftM = raftG?.scene ?? null;
    if (this.disposed) return;
    const prep = (o: THREE.Object3D) => { this.artObjs.push(o); o.traverse((c) => { if (/^COL_/.test(c.name)) c.visible = false; const m = c as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
    /** 码头、木箱这些件木头太红太新：压到和水闸、栅栏同一个旧木色 */
    const aged = (o: THREE.Object3D, r = 0.80, g = 0.86, b = 0.90) => { const mp = new Map<THREE.Material, THREE.Material>(); o.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh || Array.isArray(m.material) || !(m.material as THREE.MeshStandardMaterial).color) return; let n = mp.get(m.material); if (!n) { n = m.material.clone(); (n as THREE.MeshStandardMaterial).color.multiply(new THREE.Color(r, g, b)); mp.set(m.material, n); this.artTexMats.push(n); } m.material = n; }); return o; };
    const skin = (target: THREE.Object3D, vis: THREE.Object3D) => { target.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) m.material = hide; }); target.add(vis); };
    const A: NonNullable<typeof this.art> = { stones: [], grayStones: [], seats: {} };
    // 12-25：踏石改成自制的一块块圆石（原来连成一整条石板，看不出能一块块踩）
    if (this.world) {
      this.root.traverse((c) => { if (c.name === 'ch2_steady_stone') A.grayStones.push(c); });
      SEGMENTS.forEach((seg, k) => { const g = this.world!.stepSegment(seg, STONE_TOPS); if (!g) return; g.name = 'ch2_art_stones_' + k; g.position.set(0, 0, STONE_Z); this.root.add(g); A.stones.push(g); });
      for (const gs of A.grayStones) gs.visible = false;
    }
    if (sluiceM) { const m = this.root.getObjectByName('ch2_sluice_marker'); if (m) m.visible = false; prep(sluiceM); { const up = new Set<THREE.Material>(); sluiceM.traverse((c) => { const q = c as THREE.Mesh, a = q.isMesh ? q.material as THREE.MeshStandardMaterial : null; if (a?.color && !up.has(a)) { up.add(a); a.color.multiplyScalar(1.35); } }); } mergeStatic(sluiceM); sluiceM.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && /leaf_sage/.test((m.material as THREE.Material).name)) m.visible = false; }); /* 旧的草叶碎片：黑点状，新草已经盖住 */ if (this.world) sluiceM.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && /^(mineral_stone|moss)_/.test((m.material as THREE.Material).name)) m.visible = false; }); /* 贴绿片的旧圆石头：换成通用石头了，布点在 tools/envart/ch2/sluice.py */
      { const done = new Set<THREE.Material>(); sluiceM.traverse((c) => { const m = c as THREE.Mesh, t = m.isMesh ? m.material as THREE.MeshStandardMaterial : null; if (t && !done.has(t) && t.name === 'aged_oak_neutral') { done.add(t); t.color.multiply(new THREE.Color(0.80, 0.60, 0.46)); } }); // 导柱、绞盘棚原来灰扑扑，压到和闸门同一个棕
        const bd = this.mesh(new THREE.BoxGeometry(7.5, 2.45, 0.05), this.std(0x4a2e1c)); bd.position.set(0, 0.36, -0.12); bd.name = 'ch2_gate_back'; sluiceM.add(bd);
        const sill = this.mesh(new THREE.BoxGeometry(7.6, 0.45, 0.16), this.std(0x3f2a1b)); sill.position.set(0, -0.62, 0.28); sill.castShadow = true; sluiceM.add(sill); } // 闸板背后垫一块深色板：板缝不再透出后面的亮水
      { const seen = new Set<THREE.Material>(); sluiceM.traverse((c) => { const m = (c as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (!m || seen.has(m)) return; seen.add(m); if (/^tripo|mineral_stone|moss/.test(m.name)) paintOver(m, .62, /mineral_stone/.test(m.name) ? [.60, .55, .46] : [1, 1, 1]); else if (m.name === 'aged_oak_neutral') paintOver(m, .45); if (m.normalScale) m.normalScale.multiplyScalar(.6); }); } // 闸门的照片质感压掉一半，和手绘木屋统一
      sluiceM.position.set(0, 0, -24); sluiceM.name = 'ch2_art_sluice'; this.root.add(sluiceM); }
    // 浮木：挂到灰盒圆柱上（圆柱长轴是本地 y，模型长轴是 x）
    for (const m of MATS) if ((m.kind === 'dry' && dryM) || (m.kind === 'soaked' && soakM)) {
      const v = prep((m.kind === 'dry' ? dryM! : soakM!).clone()); v.rotation.z = Math.PI / 2; skin(this.pickMeshes.get(m.id)!, v);
    }
    // 木筏：模型筏心放到灰盒筏心，座位用模型自己的 MK_ch2_seat_*（0403 问的：程序侧按最终椅位节点对齐）
    if (raftM) {
      prep(raftM); const box = new THREE.Box3().setFromObject(raftM), c = box.getCenter(new THREE.Vector3());
      raftM.position.set(-c.x, -0.43 - box.min.y, -c.z); this.rollCanopy(raftM, box.min.y - 0.11); skin(this.raftMesh, raftM); // 12-19 美术评审：原来 -0.2 圆木整个端面露在水上，浮得太高；再沉 12 cm（座位在模型里，人跟着一起下）
      // 大桨和筏身共用一张贴图，桨那块偏白发黄像塑料：桨单独复制一份材质，乘一个暖棕色
      { let oarMat: THREE.MeshStandardMaterial | null = null; raftM.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh || !/^VIS_oar_0/.test(m.parent?.name ?? '')) return;
        if (!oarMat) { oarMat = (m.material as THREE.MeshStandardMaterial).clone(); oarMat.color.setRGB(0.85, 0.72, 0.55); this.artTexMats.push(oarMat); } m.material = oarMat; }); }
      for (const id of ALL5) { const mk = raftM.getObjectByName('MK_ch2_seat_' + id); if (mk) A.seats[id] = mk; }
      // 0407 木筏 v022 的划桨动画 + 汤团坐划 v009：整个汤团划桨模型挂在 MK_ch2_seat_tangtuan 下（模型里已含相对座位的变换，不再加别的偏移），两段动画都从 t=0 同时播、同速循环
      const mx = new THREE.AnimationMixer(raftM), clips: THREE.AnimationAction[] = [];
      let rowClip = raftG!.animations.find((a) => a.name === 'ANIM_raft_row'), ttClip: THREE.AnimationClip | undefined;
      if (ttG && A.seats.tangtuan) { const tt = prep(ttG.scene); crispChar(tt); tt.visible = false; A.seats.tangtuan.add(tt); this.ttRow = tt;
        ttClip = ttG.animations.find((a) => a.name === 'ANIM_tangtuan_raft_row'); if (rowClip && ttClip) [rowClip, ttClip] = this.lowerOar(raftM, rowClip, tt, ttClip);
        const c2 = ttClip; if (c2) { const m2 = new THREE.AnimationMixer(tt); clips.push(m2.clipAction(c2)); this.artMixers.push(m2); } }
      if (rowClip) clips.push(mx.clipAction(rowClip)); for (const a of clips) { a.play(); a.paused = true; } this.artMixers.push(mx); this.rowActs = clips;
    }
    this.art = A; // 先让第一批（稳石升降、木筏座位）生效，再等第二批
    // ---- C12 第二批：大树 3 棵、远景 3 层、河岸岩石和倒木、实验小件（都只看不碰，放在可走区外或河边水里）----
    const [kitM] = await Promise.all(['kit.wasm'].map(ldG));
    if (this.disposed) return;
    /** 按包围盒把模型摆好：高度缩到 h（或宽度缩到 w），底面贴 y，水平中心放到 (x,z) */
    const place = (o: THREE.Object3D, x: number, y: number, z: number, opt: { h?: number; w?: number; s?: number; ry?: number }) => {
      prep(o); o.rotation.y = opt.ry ?? 0; o.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(o), sz = b.getSize(new THREE.Vector3());
      const k = opt.s ?? (opt.h ? opt.h / Math.max(sz.y, 1e-3) : opt.w ? opt.w / Math.max(sz.x, sz.z, 1e-3) : 1);
      o.scale.multiplyScalar(k); o.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(o), c = b2.getCenter(new THREE.Vector3());
      o.position.x += x - c.x; o.position.z += z - c.z; o.position.y += y - b2.min.y; this.root.add(o); return o;
    };
    // 实验小件：摆在试水槽北边岸上（三个样品、三槽、配重和练习圆石）
    if (kitM) mergeStatic(place(kitM.scene, -11.2, 0, 13.2, { s: 1, ry: Math.PI / 2 }));
    // ---- C12 第三批（0407/0409/0411，用户 11-16「先全部导入，不足先标记」）----
    const [turtleG, bhG, rlogG] = await Promise.all(['turtle.wasm', 'boathouse.wasm', 'rlog.wasm'].map(ldG));
    if (this.disposed) return;
    // 石龟 v085：挂在灰盒龟身上（跟着灰盒的害怕摇晃 / 平静下来），最长边缩到 7 米；夹石是模型里独立的 EXPERIMENT_detachable_surface，石头撬开时播 0–4 秒翻落
    if (turtleG) {
      const T = this.turtle, o = prep(turtleG.scene); o.rotation.y = -Math.PI / 2; /* 12-25 美术评审：原来屁股对着上岸的孩子；转 90°：脸朝西（上岸、摸石龟的一边），卡住的石头朝南（正对推石的站位） */ o.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(o), sz = b.getSize(new THREE.Vector3()), k = 7 / Math.max(sz.x, sz.z);
      o.scale.multiplyScalar(k); o.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(o), c = b2.getCenter(new THREE.Vector3());
      o.position.set(-c.x, -T.body.position.y - b2.min.y - 0.42, -c.z); skin(T.body, o); T.stone.material = hide;
      if (this.world?.ringOf) for (const [x, z, hx, hz] of [[1.585, -1.64, 0.665, 0.61], [-1.2, -1.355, 0.67, 0.645], [2.38, 1.085, 0.62, 0.645], [-1.215, 1.4, 0.685, 0.63]]) this.footRings.push([this.world.ringOf(TURTLE.x + x, -0.108, TURTLE.z + z, 0, hx, hz, 2.6), x, z]);
      const mx = new THREE.AnimationMixer(o), idle = turtleG.animations.find((a) => /idle/i.test(a.name)), tumble = turtleG.animations.find((a) => /tumble/i.test(a.name));
      if (idle) mx.clipAction(idle).play();
      if (tumble) { const a = mx.clipAction(tumble); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; this.artTumble = () => { a.reset().play(); }; if (this.s.turtle) { a.play(); a.time = tumble.duration; mx.update(0); } }
      this.artMixers.push(mx); this.turtleHead = o.getObjectByName('VIS_turtle_head_separate') ?? null; this.makeLids();
      // 龟壳北面还嵌着一块一样的石头（模型里连在一起，撬不掉）→ 长一丛蕨和小灌木盖住，免得孩子以为没撬出来
      for (const [n, x, y, z, s0] of [['bushA', 38.4, 1.62, 58.02, 0.52], ['fern', 38.75, 1.5, 58.1, 0.75], ['bushB', 38.0, 1.72, 57.9, 0.36]] as const) { const m = this.world?.prop(n); if (m) { m.position.set(x - T.body.position.x, y - T.body.position.y, z - T.body.position.z); m.scale.setScalar(s0); T.body.add(m); } } if (this.turtleHead) this.turtleHead.userData.q0 = this.turtleHead.quaternion.clone();
    }
    // 船屋 v009：屋心 (-19,-14)、门朝东；灰盒墙和碰撞保留（只变透明），开门时播开门动画到 90° 停住
    if (bhG) {
      const o = place(bhG.scene, -19, 0, -14, { s: 1 }); for (const gm of this.bhGray) gm.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) m.material = hide; });
      // 船屋门：原来是一块平涂米色板 → 换自制木板门，挂在原来的门轴上跟着一起开
      { const pl = o.getObjectByName('DOOR_plank_00'), dr = this.world?.prop('door', 'wood'); if (pl?.parent && dr) { const pv = pl.parent; o.traverse((c) => { if (/^DOOR_(plank|hinge)/.test(c.name)) c.visible = false; if (/^FRAME_/.test(c.name) && (c as THREE.Mesh).isMesh) ((c as THREE.Mesh).material as THREE.MeshStandardMaterial).color.setRGB(0.19, 0.105, 0.055); });
          { const th = this.mesh(new RoundedBoxGeometry(0.34, 0.12, 1.5, 2, 0.025), new THREE.MeshStandardMaterial({ color: 0x6b4526, roughness: 0.9 })); th.position.set(-17.12, 0.05, -14); th.castShadow = th.receiveShadow = true; this.root.add(th); } // 木门槛：挡住门底漏光的缝
        dr.position.set(-17.2, 1.075, -13.99); dr.rotation.y = Math.PI / 2; this.root.add(dr); dr.updateMatrixWorld(true); pv.updateWorldMatrix(true, false); pv.attach(dr); } }
      const clip = bhG.animations[0];
      if (clip) { const mx = new THREE.AnimationMixer(o), a = mx.clipAction(clip); a.play(); a.paused = true; a.time = 0; mx.update(0); this.artMixers.push(mx);
        const openT = 24 / 24; this.artDoor = { play: () => { a.paused = false; a.time = 0; this.artDoorStop = openT; } }; this.artDoorAction = a;
        if (this.s.boathouse) { a.time = openT; mx.update(0); } }
    }
    // 急流的 3 块礁石：ch2_world 里的深青灰湿石（同位置）；倒木用 Codex 模型。碰撞和航线不动
    if (this.world) for (const r of this.rocks) skin(r, new THREE.Object3D());
    const mlog = this.world?.prop('mlog', 'wood');
    if (mlog) { mlog.rotation.set(0, 0, Math.PI / 2); mlog.position.set(0.2, 0, 0); skin(this.log, mlog); this.logRing = this.world?.ringOf?.(this.log.position.x, CH2_WATER_Y + 0.02, this.log.position.z, Math.atan2(this.pathDir(LOG_D).x, this.pathDir(LOG_D).z) + Math.PI / 2, 1.32, 0.29, 8) ?? null; } // 漂木换成自制苔木（原来远看像一截橙色香肠）
    else if (rlogG) { const v = prep(rlogG.scene); v.rotation.set(0, 0, Math.PI / 2); v.position.set(0.3, 0, 0); skin(this.log, v); }
    {
      const [fireG, flameG, braceG, pracG, lvBaseG, lvPoleG, oarG] = await Promise.all(['props_campfire', 'props_flame', 'brace', 'practice', 'lever_base', 'lever_pole', 'practice_oar'].map((n) => ldG(n + '.wasm')));
      if (this.disposed) return;
      const hideMk = (nm: string) => { const m = this.root.getObjectByName(nm); if (m) m.visible = false; };
      const put = (g: { scene: THREE.Object3D } | null, x: number, z: number, ry = 0) => { if (!g) return null; const o = prep(g.scene); o.position.set(x, 0, z); o.rotation.y = ry; this.root.add(o); return o; };
      { const o = put(fireG, -12.5, 26.5); if (o) { mergeStatic(o); hideMk('ch2_campfire_marker'); } }
      const sampleGeo = new RoundedBoxGeometry(0.3, 0.18, 0.5, 2, 0.03); this.geos.push(sampleGeo);
      if (flameG) {
        const o = put(flameG, -12.5, 26.5)!; o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) { m.castShadow = false; m.receiveShadow = false; } });
        if (flameG.animations?.length) { const mx = new THREE.AnimationMixer(o); for (const c of flameG.animations) mx.clipAction(c).play(); this.artMixers.push(mx); }
        // 火光：一盏不投影的暖色点光，亮度随时间闪动（0432 说好由 Claude 负责）
        this.fireOn = true;
      }
      if (this.world) hideMk('ch2_crate_marker'); // 12-25：木箱、木料、水槽、码头改成自制的同一套手工木头（在 ch2_world 里）
      if (this.world) { if (this.tubMesh) this.tubMesh.visible = false; this.setTubLevel(0.6);
        const S = this.sample; for (const m of [S.dry, S.soaked, S.slab]) { m.geometry = sampleGeo; m.castShadow = false; } [S.dry, S.soaked, S.slab].forEach((m, i) => { const c = this.world!.prop(['sampA', 'sampB', 'sampC'][i], i === 2 ? 'rock' : 'wood'); if (c) { m.add(c); m.material = hide; } }); } // 三块样品换成自制的（干木有木节年轮、泡水木发黑箍铁条、石块缺角；还是一样大）；样品换成圆角块、有木纹 / 石纹，平时搁在小木架上；不再往槽身上投黑影 // 0433：槽口 0.65，水面和样品基准都改 0.60
      A.props = [fireG, flameG].filter(Boolean).length;
      A.posts = { brace: !!braceG, lever: !!(lvBaseG && lvPoleG), practice: !!pracG, oar: !!oarG, pool: false };
      // 12-19 练习石：Codex practice_v006（石板、两块夹石、圆石）；船桨和垫石还是程序的（换槽时要重新搭）
      let pracStone: THREE.Material | null = null;
      if (pracG) {
        const o = put(pracG, PRACTICE.x, PRACTICE.z)!; this.root.getObjectByName('ch2_practice_ball')!.visible = false;
        this.root.traverse((c) => { if (c.name === 'ch2_practice_gray') c.visible = false; });
        this.practiceBall = o.getObjectByName('VIS_practice_ball') ?? null;
        { const pl = this.world?.prop('blockF', 'rock'); if (pl) { pl.position.set(PRACTICE.x, 0.01, PRACTICE.z); pl.scale.set(1.52, 0.16, 0.66); this.root.add(pl); } } // 石板底下垫一层粗石座：远看有厚度，不再像一条灰线
        let stone: THREE.Material | null = null; o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && !stone) stone = m.material as THREE.Material; });
        if (stone) this.leverRig.fulc.material = stone;
        // 圆石：和两边夹石同一个网格，认不出哪块是要撬的。换一份偏暖的材质
        if (this.practiceBall) this.practiceBall.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) { const mm = (m.material as THREE.MeshStandardMaterial).clone(); mm.color.setRGB(1.15, 0.95, 0.72); m.material = mm; this.artTexMats.push(mm); } });
        pracStone = stone;
      }
      // 12-19 拉杆（程序做，木料用撑杆模型的木纹）+ 撑杆 brace_v007；灰盒杆藏掉，脚下光圈留着
      if (braceG) {
        let wood: THREE.Material | null = null, iron: THREE.Material | null = null;
        braceG.scene.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; if (/pole/i.test(m.name + (m.parent?.name ?? '')) && !wood) wood = m.material as THREE.Material; if (/collar|ring|nail|backplate/i.test(m.name + (m.parent?.name ?? '')) && !iron) iron = m.material as THREE.Material; });
        this.posts = new Ch2Posts(this.root, wood, iron); aged(prep(braceG.scene), 0.66, 0.70, 0.74); this.posts.setBrace(braceG.scene);
        { const old = braceG.scene.getObjectByName('VIS_gate_sideboard'), nb = this.world?.prop('sidebd', 'wood'); if (old?.parent && nb) { const pr = old.parent; braceG.scene.traverse((c) => { if (/^VIS_(gate_sideboard|board_seam)/.test(c.name)) c.visible = false; }); nb.position.set(-5.62, 0.3, -16); this.root.add(nb); nb.updateMatrixWorld(true); pr.updateWorldMatrix(true, false); pr.attach(nb); } } // 光滑平板换成和船屋门同一套的厚木板
        this.artObjs.push(this.posts.group);
        if (this.posts.wood) { this.leverRig.shaft.material = this.posts.wood; this.leverRig.blade.material = this.posts.wood; }
        for (const nm of ['ch2_lever_gray', 'ch2_brace_gray']) { const gq = this.root.getObjectByName(nm); if (gq) for (const c of gq.children) if (c.name !== 'ch2_post_ring') c.visible = false; }
      }
      // 12-19 下面几件要等 posts（木料）建好：Blender 拉杆、Blender 船桨；石龟池围石用练习石的石材，没有就借河边大石的
      if (this.posts && lvBaseG && lvPoleG) {
        let iron: THREE.Material | null = null; braceG?.scene.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh && !iron && /iron/i.test((m.material as THREE.Material).name)) iron = m.material as THREE.Material; });
        this.posts.setLeverModels(prep(lvBaseG.scene), lvPoleG.scene, { stone: pracStone, iron });
      }
      if (this.posts?.wood) { const S = this.sample, w = this.posts.wood as THREE.MeshStandardMaterial; const tint = (src: THREE.Material, r: number, g: number, b: number, rough: number) => { const m = (src as THREE.MeshStandardMaterial).clone(); m.color.setRGB(r, g, b); m.roughness = rough; this.artTexMats.push(m); return m; };
        if (!this.world) { S.dry.material = tint(w, 1.9, 1.6, 1.15, 0.9); S.soaked.material = tint(w, 0.5, 0.42, 0.36, 0.35); if (pracStone) S.slab.material = tint(pracStone, 0.8, 0.86, 0.92, 0.85); } }
      // Blender 船桨（圆头桨叶、柄端球头），原点在桨头
      if (oarG) { const L = this.leverRig; L.shaft.visible = false; L.blade.visible = false; const o = oarG.scene; o.traverse((c) => { const m = c as THREE.Mesh; if (m.isMesh) { m.castShadow = true; if (this.posts?.wood) m.material = this.posts.wood; } }); L.plank.add(o); L.oarArt = o; this.artObjs.push(o); this.setOar(L, Math.max(0, L.anim?.slot ?? 0), 0); }
      { const poolStone = pracStone;
        if (poolStone) { this.poolRim = buildPoolRim(this.root, poolStone, null); this.root.traverse((c) => { if (/^ch2_pool_curb_/.test(c.name)) ((c as THREE.Mesh).material as THREE.Material).visible = false; }); 
          { const im = this.poolRim.group.children.find((c) => (c as THREE.InstancedMesh).isInstancedMesh) as THREE.InstancedMesh | undefined; if (im) { const o = new THREE.Mesh(im.geometry, im.material); o.scale.set(.40, .46, .37); o.position.y = -.02; o.rotation.set(.06, .55, -.10); o.castShadow = o.receiveShadow = true; o.name = 'ch2_fulcrum_art'; skin(this.turtle.fulcrum, o); } } } // 放在石龟脚边的垫石：原来还是灰盒的多面体，换成池边那种圆石头（几何体和材质是池边共用的，不在这里释放）
      }
      A.posts.pool = !!this.poolRim;
    }
    // ======= 12-19 环境评审的布景（只加外观；出口门柱加了碰撞）=======
    try {
      this.buildExitBars();
      // 出口花门（模型在 ch2_world 里）：这里只加门柱碰撞和「灯塔 →」门牌；营地的帐篷、长凳也加上碰撞
      { const box = (x: number, z: number, w: number, h: number, d: number) => { this.cols.push(this.g.ph.box(this.W(V(x, z), h / 2), { x: w, y: h, z: d })); };
        for (const x of [37.6, 42.4]) box(x, 74, 0.4, 3.2, 0.4);
        const cv = document.createElement('canvas'); cv.width = 512; cv.height = 192; const cx = cv.getContext('2d')!; cx.fillStyle = '#b98a5a'; cx.beginPath(); cx.roundRect(4, 4, 504, 184, 40); cx.fill(); cx.strokeStyle = '#6b4a2c'; cx.lineWidth = 12; cx.stroke(); cx.strokeStyle = 'rgba(80,50,25,.25)'; cx.lineWidth = 3; for (let i = 1; i < 6; i++) { cx.beginPath(); cx.moveTo(24, i * 32); cx.bezierCurveTo(160, i * 32 + 8, 330, i * 32 - 9, 488, i * 32 + 3); cx.stroke(); }
        await fontReady(); cx.fillStyle = '#fff4d8'; cx.font = '700 118px "QHD Round","PingFang SC","Microsoft YaHei",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.lineWidth = 14; cx.lineJoin = 'round'; cx.strokeStyle = '#4a2d14'; cx.strokeText('灯塔', 190, 100); cx.fillText('灯塔', 190, 100);
        const arrow = () => { cx.beginPath(); cx.moveTo(345, 96); cx.lineTo(448, 96); cx.moveTo(408, 60); cx.lineTo(450, 96); cx.lineTo(408, 132); }; cx.lineCap = 'round'; cx.lineWidth = 34; arrow(); cx.stroke(); cx.strokeStyle = '#fff4d8'; cx.lineWidth = 19; arrow(); cx.stroke();
        const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; this.slotTex.push(tx); const sm = new THREE.MeshStandardMaterial({ map: tx, roughness: 0.9, alphaTest: 0.5 }); this.mats.push(sm);
        const sign = this.mesh(new THREE.PlaneGeometry(1.5, 0.56), sm); sign.position.set(40, 2.62, 73.9); sign.rotation.y = Math.PI; sign.castShadow = true; sign.name = 'ch2_exit_sign'; this.root.add(sign); }
    } catch (e) { console.error('第二章布景失败', e); }
    this.artDone = true;
    (window as any).__qhd.ch2art = { world: this.world?.info ?? null, props: A.props ?? 0, posts: A.posts, turtle: !!turtleG, boathouse: !!bhG, kit: !!kitM, stones: A.stones.length, sluice: !!sluiceM, raft: !!raftM, seats: Object.keys(A.seats), floatwood: !!dryM && !!soakM };
  }
  /** 新世界里看得见的大件都要有碰撞（评审：绞盘棚、木箱、样品架、营火原来能穿过去）。和画面同时出现；正站在里面的人先挪出来，免得卡死 */
  private worldCols() {
    const L: [number, number, number, number, number][] = [ // x, z, 宽, 高, 深
      [-19.4, 26.9, 3.0, 1.8, 2.6], [-12.6, 28.9, 1.8, 0.5, 0.45], [-9.7, 26.2, 0.5, 0.5, 1.7], [-15.6, 28.6, 0.7, 0.5, 0.7], [-12.5, 26.5, 0.9, 0.4, 0.9], [CRATE.x, CRATE.z, 1.0, 0.8, 1.0], [-8.55, 11, 0.45, 0.9, 2.3],
      [17.2, -8.2, 3.3, 0.6, 0.6], [14.6, -9.8, 0.7, 0.5, 0.7], [-7.75, -23.0, 2.7, 2.4, 5.4], [7.75, -24.2, 2.7, 2.4, 3.0], [35.5, 67.7, 0.25, 2, 0.25], [33.3, 60.9, 0.2, 2, 0.2], [44.3, 60.3, 0.2, 2, 0.2], [-11.9, -5.0, 0.2, 2, 0.2], [-11.9, -20.4, 0.2, 2, 0.2]];
    const O = this.g.ch2!.world(0, 0, 0);
    for (const [x, z, w, h, d] of L) { this.cols.push(this.g.ph.box(this.W(V(x, z), h / 2), { x: w, y: h, z: d }));
      for (const a of Object.values(this.g.actors)) if (Math.abs(a.pos.x - O.x - x) < w / 2 + 0.35 && Math.abs(a.pos.z - O.z - z) < d / 2 + 0.35 && a.pos.y - O.y < h) a.teleport(this.W(V(x < 0 ? -14 : 31.5, x < 0 ? 25 : 48.6), 0.05)); }
  }
  /** 世界还没到之前盖一层纸色的幕（不挡点击），免得第一眼看到灰盒 */
  private veil: HTMLDivElement | null = null;
  private veilT = 0; private tags = new Tags(() => Object.values(this.g.actors));
  private loadVeil(on: boolean) {
    if (on) { const d = document.createElement('div'); d.id = 'ch2veil'; d.className = 'qveil'; d.style.cssText = 'position:fixed;inset:0;z-index:20;pointer-events:none;display:grid;place-items:center;background:radial-gradient(circle at 50% 42%,#fbf5e2,#dfe8d2 70%,#b9d0c0);transition:opacity .8s;font:700 22px/1.6 "PingFang SC","Microsoft YaHei",sans-serif;color:#2f5a3e;text-align:center'; d.innerHTML = '<div><div class="lf"><i></i><i></i><i></i></div>河谷正在醒来……</div>'; document.body.appendChild(d); this.veil = d; this.veilT = window.setTimeout(() => this.loadVeil(false), 180000); }
    else { clearTimeout(this.veilT); this.veilT = 0; }   // 计时器不取消，离开后整章内容会被它拽住 45 秒
    if (!on && this.veil) { const d = this.veil; this.veil = null; d.style.opacity = '0'; setTimeout(() => d.remove(), 900); }
  }
  // 出口的木栏门：石龟没平静之前关着（和原来那堵看不见的墙同一个位置），平静后往外打开
  private exitBars: THREE.Group[] = []; private barsOpen = 0; private barHintT = 0;
  private buildExitBars() {
    const w = this.world; if (!w) return; for (const sd of [-1, 1]) { const p = new THREE.Group(); p.name = 'ch2_exit_bar'; p.position.set(40 + sd * 4.1, 0, 68.35); for (const k of [0, 1]) { const f = w.prop(k ? 'leafgate' : 'fence', 'wood'); if (!f) return; f.position.set(-sd * (1.02 + k * 2.05), 0, 0); if (k) f.scale.set(-sd, 1, 1); else f.scale.set(0.68, 1, 1); p.add(f); } this.root.add(p); this.exitBars.push(p); }
    this.barsOpen = this.s.turtle ? 1 : 0;
  }
  private updateExitBars(dt: number) {
    this.rimT -= dt; if (this.rimT <= 0) { this.rimT = 1.5; if (this.worldLook) this.rimChars(); } // 佑佑、北北的模型晚到，到了再补上
    if (!this.exitBars.length) return; this.barsOpen += ((this.s.turtle ? 1 : 0) - this.barsOpen) * Math.min(1, dt * 1.8); this.exitBars.forEach((p, i) => { p.rotation.y = (i ? 1 : -1) * this.barsOpen * 1.75; });
    this.barHintT -= dt; const l = this.local(); if (!this.s.turtle && this.s.stage === 'turtle' && this.barHintT <= 0 && Math.abs(l.x - 40) < 4.2 && l.z > 65.6) { this.barHintT = 9; this.g.ui.say('hanhan', '木栏门关着。石龟还在害怕，先帮帮它。', 2.6, undefined, true); }
  }
  private updateArt(dt = 0) {
    this.updateFeet();
    for (const mx of this.artMixers) mx.update(dt);
    { const on = !!this.raft; if (on !== this.rowOn) { this.rowOn = on; for (const a of this.rowActs) { a.time = 0; a.paused = !on; } // 上筏：两段动画从 0 一起开始
        const tt = this.g.actors.tangtuan; if (this.ttRow && tt?.model) { this.ttRow.visible = on; tt.model.visible = !on; } } } // 只藏汤团的正式模型（Actor 自己会按遮挡开关 root）
    if (this.fireLight && this.fireOn) { const t = performance.now() / 1000; this.fireLight.intensity = 2.0 + Math.sin(t * 11) * 0.25 + Math.sin(t * 23.7) * 0.18 + Math.sin(t * 5.3) * 0.2; }
    const da = this.artDoorAction; if (da && !da.paused && this.artDoorStop && da.time >= this.artDoorStop) { da.time = this.artDoorStop; da.paused = true; }
    const A = this.art; if (!A || !A.grayStones.length) return;
    A.stones.forEach((o, k) => { const g0 = A.grayStones[k * 4]; if (g0) o.position.y = g0.position.y + 0.5 - STONE_TOPS[0]; });
  }

  // 背包（用户 11-16：第二章拿到的东西也要显示）：干浮木、湿浮木、绳子、船桨；做好木筏后显示木筏
  private bagSig = '';
  private refreshBag() {
    const s = this.s, c = s.carry, sig = [c.dry, c.soaked, c.rope, c.oar, s.crafted].join();
    if (sig === this.bagSig) return; this.bagSig = sig;
    const it: { icon: string; name: string; pic?: string; n?: number }[] = [];
    if (s.crafted) it.push({ icon: '', name: '木筏', pic: 'raft' });
    else { if (c.dry) it.push({ icon: '', name: '干浮木', pic: 'dry', n: c.dry }); if (c.soaked) it.push({ icon: '', name: '泡水木', pic: 'soaked', n: c.soaked }); if (c.rope) it.push({ icon: '', name: '藤绳', pic: 'rope' }); }
    if (c.oar) it.push({ icon: '', name: '船桨', pic: 'oar' });
    this.g.ui.bag(it); const el = document.getElementById('bag'); if (el) el.style.bottom = '78px'; // 让开右下角的笔记 / ？ / 跳段按钮
  }

  // ======================= 第二章的光、雾、水（用户 11-17：环境美术意见里 Claude 负责的部分）=======================
  private lookSaved: { exp: number; fog: [number, number, number] | null; lights: [THREE.Light, number][] } | null = null;
  private applyLook() {
    const q = (window as any).__qhd; if (!q?.renderer || new URLSearchParams(location.search).has('ch2look0')) return;
    const r = q.renderer as THREE.WebGLRenderer, sc = q.scene as THREE.Scene, f = sc.fog as THREE.Fog | null;
    const lights: [THREE.Light, number][] = []; sc.traverse((o) => { const l = o as THREE.Light; if (l.isLight) lights.push([l, l.intensity]); });
    this.lookSaved = { exp: r.toneMappingExposure, fog: f ? [f.color.getHex(), f.near, f.far] : null, lights };
    r.toneMappingExposure *= 0.9; // 降一点亮度
    for (const [l, i] of lights) l.intensity = (l as THREE.HemisphereLight).isHemisphereLight || (l as THREE.AmbientLight).isAmbientLight ? i * 0.72 : (l as THREE.DirectionalLight).castShadow ? i * 1.08 : i * 0.8; // 环境光少一点、太阳略强 → 阴影更深、更立体
    if (f) { f.color.setHex(0xc8d2c2); f.near = 32; f.far = 120; } // 远处一层偏青的薄雾，远景往后退
  }
  /** 世界 2.0 的光：太阳抬高到约 40°、颜色从橙调回暖白；收掉第一章的浮岛背景和满屏光晕。离开第二章时全部还原 */
  /** 角色脚下一小片软影：树荫里没有太阳影子时也不像飘着 */
  private feet: THREE.InstancedMesh | null = null; private feetM = new THREE.Matrix4();
  private updateFeet() {
    if (!this.world?.ready) return;
    if (!this.feet) { const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); this.geos.push(g); const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, vertexShader: 'varying vec2 vU; void main(){ vU = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 vU; void main(){ float r = dot(vU, vU); if (r > 1.) discard; gl_FragColor = vec4(.062, .040, .024, .96 * (1. - r) * (1. - r) * (1. - .35 * r)); }' }); this.mats.push(m); this.feet = new THREE.InstancedMesh(g, m, 5); this.feet.name = 'ch2_feet_shadow'; this.feet.frustumCulled = false; this.feet.renderOrder = 6; this.root.add(this.feet); }
    let n = 0; const O = this.g.ch2!.world(0, 0, 0); if (!this.raft) for (const a of Object.values(this.g.actors)) { if (n >= 5 || !a.grounded) continue; const r = a.root.position, p = a.pos, h = 1 - Math.min(.5, Math.max(0, r.y - p.y) * 1.3); /* 跟着看得见的身子走：走石头路时身子落在石头上，跳起来影子小一点 */ this.feetM.makeRotationY(a.yaw).scale(new THREE.Vector3(.86 * h, 1, .70 * h)).setPosition(r.x - O.x, p.y - O.y + .02, r.z - O.z); this.feet.setMatrixAt(n++, this.feetM); }
    this.feet.count = n; this.feet.visible = n > 0; this.feet.instanceMatrix.needsUpdate = true;
  }
  /** 角色补光：正面提亮一点、背光的轮廓勾一道天光。只改角色自己的材质，离开第二章时强度归零 */
  private artDone = false; rimU = { value: 0 }; paleU = { value: 1 }; private rimT = 0;
  private rimChars() {
    const seen = new Set<THREE.Material>(); for (const a of Object.values(this.g.actors)) a.root.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; for (const mt of ([] as THREE.Material[]).concat(m.material)) { if (seen.has(mt) || mt.userData.qhdRim || !(mt as THREE.MeshStandardMaterial).isMeshStandardMaterial) continue; seen.add(mt); mt.userData.qhdRim = true;
      const f0 = mt.onBeforeCompile, k0 = mt.customProgramCacheKey.bind(mt), U = this.rimU; mt.onBeforeCompile = (s, r) => { f0.call(mt, s, r); s.uniforms.uRim = U; s.uniforms.uPale = this.paleU; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uRim, uPale;').replace('#include <opaque_fragment>', `{ float nv = saturate(dot(normal, normalize(vViewPosition))), up = inverseTransformDirection(normal, viewMatrix).y * .5 + .5, pale = smoothstep(.16, .62, dot(diffuseColor.rgb, vec3(.30, .59, .11))); /* 浅色衣服和脸本来就亮，再补光会冲成一片白（北北最明显）：越浅补得越少，太阳直射也收一点 */ outgoingLight *= 1. - uRim * uPale * .34 * pale; outgoingLight += uRim * (1. - uPale * .80 * pale) * diffuseColor.rgb * (vec3(.34, .32, .29) * nv + mix(vec3(1.05, 1.0, .92), vec3(1.30, 1.02, .60), smoothstep(.45, .9, up) * .6) * pow(1. - nv, 2.2) * (.45 + 1.15 * up) + vec3(.14, .18, .26) * smoothstep(.55, 1., up)); }\n#include <opaque_fragment>`); }; mt.customProgramCacheKey = () => k0() + '|rim'; mt.needsUpdate = true; } });
  }
  private worldLook: (() => void) | null = null; private sunV = new THREE.Vector3(-26, 25, -15);
  private applyWorldLook() {
    const q = (window as any).__qhd; if (!q?.renderer || this.worldLook) return; const sc = q.scene as THREE.Scene, r = q.renderer as THREE.WebGLRenderer, f = sc.fog as THREE.Fog | null, un: (() => void)[] = [];
    for (const n of ['backdrop', 'sun_rays']) { const bd = sc.getObjectByName(n); if (bd) { const v = bd.visible; bd.visible = false; un.push(() => { bd.visible = v; }); } } // 第一章的浮岛背景、林间光柱都不带过来
    const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) { const v = G.value; G.value = Math.min(v, 0.07); un.push(() => { G.value = v; }); }
    for (const ps of q.composer?.passes ?? []) if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.0; b.strength = 0.3; un.push(() => { b.threshold = a; b.strength = c; }); } // 泛光只留给太阳反光和白沫，天空不再把画面冲白
    for (const ps of q.composer?.passes ?? []) { const u = (ps as { uniforms?: Record<string, { value: number & THREE.Vector3 }> }).uniforms; if (!u?.uVig || !u.warmDark) continue; if (u.uFx) { u.uFx.value = 1 as number & THREE.Vector3; un.push(() => { u.uFx.value = 0 as number & THREE.Vector3; }); } const a = u.sat.value, b = u.uContrast.value, v = u.uVig.value, w = (u.warmDark.value as THREE.Vector3).clone(), g = (u.gold.value as THREE.Vector3).clone(); // 第一章的林间暖调不适合河谷：天更干净、暗部偏冷、亮部略暖，暗角收小
      (u.sat as { value: number }).value = 1.03; (u.uContrast as { value: number }).value = 1.10; (u.uVig as { value: number }).value = .90; (u.warmDark.value as THREE.Vector3).set(-.010, .0, .020); (u.gold.value as THREE.Vector3).set(1.045, 1.02, .96); un.push(() => { (u.sat as { value: number }).value = a; (u.uContrast as { value: number }).value = b; (u.uVig as { value: number }).value = v; (u.warmDark.value as THREE.Vector3).copy(w); (u.gold.value as THREE.Vector3).copy(g); }); }
    const so = q.sunOff; q.sunOff = this.sunV.toArray(); un.push(() => { (window as any).__qhd.sunOff = so; });
    sc.traverse((o) => { const l = o as THREE.DirectionalLight; if (l.isDirectionalLight && l.castShadow) { const c = l.color.getHex(), i = l.intensity, nb = l.shadow.normalBias, sr = l.shadow.radius; l.shadow.normalBias = 0.085; l.shadow.radius = 1.8; un.push(() => { l.shadow.normalBias = nb; l.shadow.radius = sr; }); /* 第一章的 3 是为路面阶梯纹调的，不动；第二章收小，水槽侧面少网点 */ l.color.setHex(0xffeacb); l.intensity = 4.1; un.push(() => { l.color.setHex(c); l.intensity = i; }); } });
    // 道具（Codex 的 PBR 模型）背光面原来几乎全黑：第二章把半球天光加亮；新地形草木自己算环境光，不受这盏灯影响
    sc.traverse((o) => { const l = o as THREE.HemisphereLight; if (l.isHemisphereLight) { const c = l.color.getHex(), gc = l.groundColor.getHex(), i = l.intensity; l.color.setHex(0xcfe4f5); l.groundColor.setHex(0x9a8658); l.intensity = 1.75; un.push(() => { l.color.setHex(c); l.groundColor.setHex(gc); l.intensity = i; }); } });
    (window as any).__qhdMsaa = true; un.push(() => { (window as any).__qhdMsaa = false; });
    this.rimChars(); this.rimU.value = 1; un.push(() => { this.rimU.value = 0; });
    if (f) { f.color.setRGB(0.47, 0.64, 0.69); f.near = 32; f.far = 360; }
    const e = r.toneMappingExposure; r.toneMappingExposure = 1.12; un.push(() => { r.toneMappingExposure = e; });
    this.worldLook = () => { for (const u of un.reverse()) u(); this.worldLook = null; };
  }
  /** 最低画质：阴影贴图减半、隔一帧更新一次 */
  private fr2 = false;
  private shadowLite(on: boolean) { const sun = (window as any).__qhd?.sun as THREE.DirectionalLight | undefined; if (!sun) return; const n = on ? 1024 : 2048; if (sun.shadow.mapSize.x !== n) { sun.shadow.mapSize.set(n, n); sun.shadow.map?.dispose(); sun.shadow.map = null; } sun.shadow.autoUpdate = !on; sun.shadow.needsUpdate = true; }
  private restoreLook() {
    if (this.world?.lite) this.shadowLite(false); (window as any).__qhdPreRender = undefined;
    this.worldLook?.();
    const L = this.lookSaved, q = (window as any).__qhd; if (!L || !q?.renderer) return;
    q.renderer.toneMappingExposure = L.exp; for (const [l, i] of L.lights) l.intensity = i;
    const f = q.scene.fog as THREE.Fog | null; if (f && L.fog) { f.color.setHex(L.fog[0]); f.near = L.fog[1]; f.far = L.fog[2]; }
    this.lookSaved = null;
  }
  /** 水面：顺流（往 +z）流动的细波纹、河中间深两边浅、稳石 / 礁石 / 倒木四周和急流段一圈白沫。只改河面材质，不碰玩法 */
  private waterU: { uT: { value: number }; uFoamT: { value: THREE.Texture }; uRipN: { value: THREE.Texture }; uHasT: { value: number } } | null = null;
  private foamPts() {
    const pts: THREE.Vector3[] = [];
    for (const seg of SEGMENTS) for (const x of seg) pts.push(new THREE.Vector3(x, STONE_Z, 0.55)); // 稳石白沫 0.75→0.55：读成一颗颗水下石头，不像一道堰
    for (const r of this.rocks) pts.push(new THREE.Vector3(r.position.x, r.position.z, 1.7)); // 12-19 环境评审：礁石白沫半径 1.3→1.7，一眼找到
    if (this.log) { const d = this.pathDir(LOG_D); for (const k of [-1.1, 0, 1.1]) pts.push(new THREE.Vector3(this.log.position.x - d.z * k, this.log.position.z + d.x * k, 0.95)); } // 滚木两侧一圈白沫
    for (let d = RAPID_D - 4; d <= RAPID_D + 4; d += 2) { const p = this.pathAt(d, 0); pts.push(new THREE.Vector3(p.x, p.z, 2.4)); }
    return pts;
  }
  private buildWater(force = false) {
    { const q = new URLSearchParams(location.search), b = q.get('ch2art') ?? (window as any).__DEFAULT_MODELS?.ch2art; if (!force && b && b !== '0' && !q.has('gray')) return; } // 有美术时水面由 ch2_world 负责
    const w = this.root.getObjectByName('ch2_water') as THREE.Mesh | undefined; if (!w || new URLSearchParams(location.search).has('ch2water0')) return;
    const m = w.material as THREE.MeshStandardMaterial, O = this.g.ch2!.world(0, 0, 0);
    const pts = this.foamPts();
    const N = 24; while (pts.length < N) pts.push(new THREE.Vector3(9999, 9999, 0.01)); pts.length = N;
    const ph = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1); ph.needsUpdate = true; this.artTex.push(ph);
    const U = { uT: { value: 0 }, uFoamT: { value: ph as THREE.Texture }, uRipN: { value: ph as THREE.Texture }, uHasT: { value: 0 } }; this.waterU = U;
    m.transparent = true; m.opacity = 0.9; m.roughness = 0.22; m.color.setHex(0xffffff); // 12-19 环境评审：0.12 有整条太阳反光柱
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, U, { uO: { value: new THREE.Vector2(O.x, O.z) }, uP: { value: pts }, uPath: { value: RAFT_PATH.map((v) => new THREE.Vector2(v.x, v.z)) } });
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWW;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWW; uniform float uT; uniform vec2 uO; uniform vec3 uP[${N}]; uniform vec2 uPath[${RAFT_PATH.length}]; uniform sampler2D uFoamT, uRipN; uniform float uHasT;
float hsh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(hsh(i), hsh(i+vec2(1,0)), f.x), mix(hsh(i+vec2(0,1)), hsh(i+vec2(1,1)), f.x), f.y); }`)
        .replace('#include <map_fragment>', `vec2 lp = vWW.xz - uO;
  float river = 1.0 - smoothstep(4.0, 6.2, abs(lp.x)) * step(lp.y, 30.0) * step(-42.0, lp.y);
  vec3 deep = vec3(0.10, 0.27, 0.33), shal = vec3(0.30, 0.56, 0.56); // 12-19 环境评审：原来偏土黄橄榄，和沙土太近
  float dUp = river * (1.0 - smoothstep(0.0, 5.5, abs(lp.x)));
  // 下游（木筏航线）：深色航道跟着航线拐弯走，本身就是指路线索
  float pd = 1e4; for (int i = 0; i < ${RAFT_PATH.length - 1}; i++) { vec2 a = uPath[i], b = uPath[i + 1], ab = b - a; float h = clamp(dot(lp - a, ab) / dot(ab, ab), 0.0, 1.0); pd = min(pd, length(lp - a - ab * h)); }
  float dDown = 1.0 - smoothstep(1.5, 6.0, pd);
  diffuseColor.rgb = mix(shal, deep, mix(dUp, dDown, smoothstep(18.0, 24.0, lp.y)) * 0.9 + 0.1);
  vec2 fl = vec2(lp.x * 1.3, lp.y * 0.55 - uT * 1.4);
  float rip = vn(fl * 1.6) * 0.6 + vn(fl * 4.1 + 7.0) * 0.4;
  float foam = 0.0;
  for (int i = 0; i < ${N}; i++) { vec2 d = lp - uP[i].xy; d.y -= 0.35 * uP[i].z; float r = length(d * vec2(1.0, 0.75)); float ring = 1.0 - smoothstep(uP[i].z * 0.55, uP[i].z * 1.25, r); float fn = mix(vn(lp * 3.2 + vec2(0.0, -uT * 2.2)), texture2D(uFoamT, lp * 0.33 + vec2(0.0, -uT * 0.45)).r, uHasT); foam = max(foam, ring * smoothstep(0.3, 0.7, fn * 0.8 + ring * 0.45)); }
  float bz = lp.x > 0.0 ? 14.0 : 30.0; // 12-19 环境评审：原来没有 |x| 上限和 z 下限，开阔水面全是白噪点（z=30 那条直边就是这里切的）
  foam = max(foam, smoothstep(5.55, 5.95, abs(lp.x)) * (1.0 - smoothstep(6.3, 6.8, abs(lp.x))) * step(lp.y, bz) * step(-40.0, lp.y) * smoothstep(0.45, 0.8, vn(vec2(lp.x * 6.0, lp.y * 1.5 - uT * 1.8))));
  diffuseColor.rgb += (rip - 0.5) * 0.06;
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.93, 0.96, 0.95), foam * 0.85);
  diffuseColor.a = mix(diffuseColor.a, 1.0, foam * 0.8);`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  { vec2 e = vec2(0.08, 0.0); float h0 = vn(fl * 1.6), hx = vn((fl + e.xy) * 1.6), hz = vn((fl + e.yx) * 1.6); vec3 pn = vec3(h0 - hx, 0.0, h0 - hz) * 1.1;
    vec3 tn = texture2D(uRipN, fl * 0.32).xyz * 2.0 - 1.0; vec3 tn2 = texture2D(uRipN, vec2(lp.x, lp.y + uT * 0.6) * 0.21 + 0.37).xyz * 2.0 - 1.0; vec3 txn = vec3(tn.x + tn2.x, 0.0, -(tn.y + tn2.y)) * 0.35;
    normal = normalize(normal + mix(pn, txn, uHasT)); }`);
    };
    m.needsUpdate = true;
  }

  private yaw0: number | null = null;
  update(dt: number, t: number, camYaw: number) {
    if (this.yaw0 !== null) { const c = (window as any).__qhd?.cam; if (c) { c.yaw = this.yaw0; this.yaw0 = null; } }
    if (this.waterU) this.waterU.uT.value += dt;
    if (this.world?.ready) { const lite = !!(window as any).__qhdLite || this.world.lite; /* 降过一次就保持到离开本章，草不会忽疏忽密 */ if (lite !== this.world.lite) { this.world.lite = lite; this.shadowLite(lite); } { const o = this.g.ch2!.world(0, 0, 0), l = this.g.leader.pos; this.world.who = { x: l.x - o.x, z: l.z - o.z }; } this.world.update(dt, this.sunV, (this.root.getObjectByName('ch2_water') as THREE.Mesh).position.y); }
    this.tags.tick(this.g.ui.current?.who, !this.raft && !this.x2.blinking && !document.body.classList.contains('panel')); // 木筏上挤在一起不显示
    this.updateArt(dt); this.updateExitBars(dt); this.refreshBag(); this.updateTurtleHead(dt, t);
    const g = this.g, inp = g.input, lead = g.leader, s = this.s;
    g.ch2Time += dt;
    const panel = !!this.panelEl, x2 = this.x2; camYaw = x2.begin(dt, camYaw);
    const locked = g.respawning > 0 || panel || this.fallT > 0 || x2.lock;
    const inWindow = !!this.window && this.window.phase !== 'sink';
    if (!panel) {
      if (!this.raft && !inWindow && !x2.noSwitch) for (let i = 0; i < g.squad.length; i++) if (inp.pressed('Digit' + (i + 1))) { this.sw(g.squad[i]); this.unpostIfMovedAway(); }
      if (inp.pressed('Enter')) g.ui.skipLine();
      if (inp.pressed('KeyH')) this.hint();
      if (inp.pressed('KeyN')) this.openNotes();
      if (!locked) {
        if (inp.pressed('KeyG')) this.switchTeam();
        if (inp.pressed('KeyQ') && !x2.skill()) this.skill();
        if (inp.pressed('KeyE') && !x2.interact()) this.interact();
        if (inp.pressed('KeyF') && !x2.callF()) this.callF();
      }
    } else if (inp.pressed('Escape')) this.closePanel();

    if (this.raft) this.updateRaft(dt, t, locked);
    else {
      const f = new THREE.Vector3(-Math.sin(camYaw), 0, -Math.cos(camYaw)), r = new THREE.Vector3(-f.z, 0, f.x), wish = new THREE.Vector3();
      if (!locked) {
        if (inp.down('KeyW') || inp.down('ArrowUp')) wish.add(f);
        if (inp.down('KeyS') || inp.down('ArrowDown')) wish.sub(f);
        if (inp.down('KeyD') || inp.down('ArrowRight')) wish.add(r);
        if (inp.down('KeyA') || inp.down('ArrowLeft')) wish.sub(r);
      }
      const tw = (window as any).__qhdTestWish; if (tw && !locked) wish.set(tw.x, 0, tw.z); // 自动测试用：世界坐标方向
      if (wish.lengthSq() > 0) wish.normalize();
      let speed = inp.down('ShiftLeft') || inp.down('ShiftRight') ? lead.def.run : lead.def.walk;
      if (g.observing) speed *= 0.5;
      const postedLead = (g.active === 'tangtuan' && this.posted.brace) || (g.active === 'youyou' && this.posted.lever);
      lead.pose = g.observing ? 'observe' : postedLead && wish.lengthSq() === 0 ? (g.active === 'tangtuan' ? 'push' : 'hold') : 'idle';
      lead.interWant = null; lead.lockYaw = false; lead.pushMoving = false;
      lead.move(dt, wish.multiplyScalar(locked ? 0 : speed), !locked && inp.pressed('Space'));
      if (wish.lengthSq() > 0) this.unpostIfMovedAway();
      g.updateFollowers(dt, false, () => false); x2.after(dt);
      for (const id of g.squad) { const a = g.actors[id]; if (a === lead) continue; a.interWant = null; if (id === 'tangtuan' && this.posted.brace) a.pose = 'push'; }
      // 不在当前小队的角色：站着；有路线的（佑佑过河）自己走
      for (const a of Object.values(g.actors)) if (!g.squad.includes(a.def.id)) {
        if (a.goal && !a.holding) this.walkTo(a, dt); else a.move(dt, new THREE.Vector3(), false);
        a.pose = a.holding ? (a.def.id === 'tangtuan' ? 'push' : 'hold') : s.stage === 'spotted' && EAST.includes(a.def.id) && this.team === 'west' ? 'cheer' : 'idle';
      }
      // C12：有 Codex 正式模型时，守岗用共用交互动作（汤团双手顶撑杆、佑佑扳拉杆）；灰盒没有这些片段，自动忽略
      if (this.posted.brace && g.actors.tangtuan) g.actors.tangtuan.interWant = 'brace_door';
      if (this.posted.lever && g.actors.youyou) g.actors.youyou.interWant = 'pry';
      // 守岗时脸朝向杆子（0427：佑佑扳拉杆的手要对得上杆，先把朝向固定；拉杆立杆在站位西边 0.6 m，撑杆顶在东边的闸门侧板上）
      { const yy = g.actors.youyou, tt = g.actors.tangtuan;
        // 12-19 代码评审：站偏 0.15–0.25 m 手就够不着或跑到身后。离岗位 0.45 m 内、没在走的时候直接吸到岗位正中；
        // 朝向目标放远一点（原来只隔 0.6 m，站到 0.5 m 内 faceTo 就不转身了）
        const snap = (a: Actor, at: THREE.Vector3, look: THREE.Vector3) => {
          const w = this.W(at, a.pos.y - this.g.ch2!.world(0, 0, 0).y), d = Math.hypot(a.pos.x - w.x, a.pos.z - w.z);
          if (d >= 0.45) return;
          if (d > 0.02 && Math.hypot(a.vel.x, a.vel.z) < 0.25) a.teleport(new THREE.Vector3(w.x, a.pos.y, w.z));
          a.faceTo(this.W(look, a.pos.y));
        };
        if (this.posted.lever && yy) snap(yy, LEVER, V(LEVER.x - 3, LEVER.z));
        if (this.posted.brace && tt) snap(tt, BRACE, V(BRACE.x + 3, BRACE.z)); }
      this.updateYouyouPath();
      this.checkFalls(dt);
    }
    for (const a of Object.values(g.actors)) { a.sync(dt, t); a.setActiveLook(a === g.leader); }
    x2.bones(dt, t);
    this.posts?.update(dt, { youyou: g.actors.youyou, tangtuan: g.actors.tangtuan, lever: this.posted.lever, brace: this.posted.brace, drain: this.drainV });

    // 各阶段
    if (s.stage === 'tracks') this.updateTracks();
    if (s.stage === 'spotted') this.updateRescue(dt);
    if (s.stage === 'turtle') this.updateTurtle(dt, t);
    this.tracks.update(dt, t, g.observing && g.active === 'paipai');
    this.kit.setPosted('brace', this.posted.brace); this.kit.setPosted('lever', this.posted.lever);
    this.kit.update(dt, t);
    this.animProps(dt, t); x2.update(dt, t);
    this.updateHints(dt);
    this.updateKeys();
    this.objective();
  }

  private walkTo(a: Actor, dt: number) {
    const d = a.goal!.clone().sub(a.pos); d.y = 0; const dist = d.length();
    if (dist < 0.3) { a.move(dt, new THREE.Vector3(), false); return; }
    a.move(dt, d.normalize().multiplyScalar(a.def.walk), false);
  }
  private checkFalls(dt: number) {
    const g = this.g;
    if (this.fallT > 0) {
      this.fallT -= dt;
      if (this.fallT <= 0.35 && this.fallT + dt > 0.35 && this.fallen) { this.fallen.teleport(this.safeFor(this.fallen), 0); if (this.fallen === g.leader) g.crumbs = []; }
      if (this.fallT <= 0) { this.fallT = 0; this.fallen = null; g.ui.fade(false); }
      return;
    }
    for (const a of Object.values(g.actors)) if (a.pos.y < -2.5) {
      if (a === g.leader) { this.fallT = 0.9; this.fallen = a; g.ui.fade(true); g.ui.say(this.team === 'east' && this.s.stage === 'spotted' ? 'youyou' : 'hanhan', '小心水！先回到岸上。', 2.4, undefined, true); this.stepErr++; }
      else a.teleport(this.safeFor(a), 0);
      break;
    }
  }
  /** 掉水后回到哪里：对岸小队回东岸（北北回最后一段稳住的石头），其余回所在区域的安全点 */
  safeFor(a: Actor): THREE.Vector3 {
    const s = this.s, id = a.def.id, q = this.x2.safe(a); if (q) return q;
    if (s.stage === 'spotted' && EAST.includes(id) && !(id === 'beibei' && s.segs >= 3)) {
      if (id === 'beibei' && s.segs > 0) return this.W(V(SEG_END_X[s.segs - 1], STONE_Z), STONE_TOPS[3] + 0.05);
      return this.W(id === 'beibei' ? V(SENSE_EAST.x + 0.6, SENSE_EAST.z) : V(9, -13), 0.05);
    }
    if (s.stage === 'turtle' || s.stage === 'done') return this.W(LANDING, 0.05);
    if (s.stage === 'reunited' || s.stage === 'raft') return this.W(V(-11, 5), 0.05);
    return this.g.ch2!.spawn.pos.clone();
  }

  // ======================= 按键 =======================
  private switchTeam() {
    if (this.s.stage !== 'spotted') { if (this.s.stage === 'tracks') return; this.g.ui.say(this.g.active, '大家已经在一起了。', 1.6, 'g_together'); return; }
    if (this.window) return;
    this.setTeam(this.team === 'west' ? 'east' : 'west');
    this.g.ui.say(this.g.active, this.team === 'east' ? '这边是佑佑和北北！' : '回到西岸这边。', 1.4, undefined, true);
  }
  /** 派派按 Q：她站在正东，夹石卡在龟壳朝上岸小路的那一面（约 38.9, 1.2, 53.5），站着看不到 → 镜头从她身边绕过去给特写，停一停再回来 */
  private stoneShot() {
    const c = (window as any).__qhd.camera.position as THREE.Vector3, o = this.x2.origin, a: [number, number, number] = [c.x - o.x, c.y - o.y, c.z - o.z], b: [number, number, number] = [44.6, 2.9, 49.9], e: [number, number, number] = [37.9, 1.95, 51.3], n: [number, number, number] = [38.1, 1.85, 51.65];
    this.x2.film([{ p: a, q: b, l: [40.6, 1.3, 54.4], d: .8 }, { p: b, q: e, l: [38.9, 1.15, 53.5], d: 1.1 }, { p: e, q: n, l: [38.9, 1.15, 53.5], d: 1.9 }]);
  }
  private skill() {
    const g = this.g, s = this.s, who = g.active;
    if (who === 'paipai') {
      g.observing = !g.observing; g.ui.observe(g.observing);
      if (!g.observing) return;
      if (s.stage === 'tracks' && !this.nearClue()) g.ui.say('paipai', '这里没什么……顺着地上的脚印再往前看看。', 2.4, 'ch2_pp_none_' + Math.round(g.leader.pos.x / 6) + '_' + Math.round(g.leader.pos.z / 6));
      if (s.stage === 'turtle' && !this.turtle.seen && this.distL(LOOK_ST) < 2.6) { this.turtle.seen = true; g.ui.say('paipai', '看壳缝里，那块石头压着它了。', 3, undefined, true); this.progress(); this.stoneShot(); }
      else if (s.stage === 'turtle' && !this.turtle.seen) g.ui.say('paipai', '离得太远了……到石龟东边（发光处）再看。', 2.4, 'pp_turtle_far');
      return;
    }
    if (s.stage === 'tracks') { g.ui.say(who, '我看不出什么……派派眼睛最尖，让她来看看吧（按 3 换派派）。', 2.8, 'ch2_q_' + who); return; }
    if (who === 'beibei') {
      if (s.stage === 'spotted' && s.segs < 3) {
        const k = s.segs, spot = k === 0 ? SENSE_EAST : V(SEG_END_X[k - 1], STONE_Z);
        if (this.distL(spot) < (k === 0 ? 2.2 : 1.4)) {
          this.bbSpot = spot.clone(); // 摸完就守在石头路起点，换人去喊口令时不会跟着走
          if (!this.sensed[k]) { this.sensed[k] = true; g.actors.beibei?.interactOnce('crouch_grab_rope'); this.kit.setSensed(k, true); g.ui.say('beibei', k === 0 ? '这块石头下面的水声，和别的不一样。' : '下面这几块也是稳的，我摸到了。', 3, undefined, true); this.progress(); }
          else g.ui.say('beibei', '我记住了，就是这几块。', 1.6, undefined, true);
        } else { g.ui.say('beibei', '这里摸不到……到河边离石头近一点（发光处）。', 2.4, 'bb_far_' + k); this.stepErr++; }
        return;
      }
      if (s.stage === 'turtle' && !this.turtle.heard) {
        if (this.distL(TOUCH_ST) < 2.6) { this.turtle.heard = true; g.ui.say('beibei', '它的心跳好快……它很害怕。等它慢下来，我数给你们听。', 3.4, undefined, true); this.progress(); }
        else g.ui.say('beibei', '要贴着龟壳才听得见……到石龟西边（发光处）。', 2.4, 'bb_turtle_far');
        return;
      }
      g.ui.say('beibei', '我摸一摸……这里没什么特别的。', 1.8, 'bb_none');
      return;
    }
    if (who === 'youyou') { g.ui.say('youyou', s.stage === 'reunited' && !s.boathouse ? '地图上的旧船屋在西岸上游，门上有门牌。' : '我看看地图……我们走的方向没错！', 2.4, undefined, true); return; }
    g.ui.say(who, who === 'tangtuan' ? '我力气大，有重活叫我！' : '我来安排大家！有事按 F 叫我喊口令。', 2, 'q_' + who);
  }
  private distL(p: THREE.Vector3, a: Actor = this.g.leader) { const O = this.g.ch2!.world(0, 0, 0), q = a.pos; return Math.hypot(q.x - O.x - p.x, q.z - O.z - p.z); }
  private local(a: Actor = this.g.leader) { const O = this.g.ch2!.world(0, 0, 0), q = a.pos; return new THREE.Vector3(q.x - O.x, q.y, q.z - O.z); }

  private interact() {
    const g = this.g, s = this.s, who = g.active;
    if (this.turtle.rhythm) { this.turtlePress(); return; }
    if (this.raft) return;
    // C4 撑杆 / 拉杆
    if (s.stage === 'spotted') {
      if (this.distL(BRACE) < 1.6) {
        if (who !== 'tangtuan') { g.ui.say(who, '撑杆太重了，得汤团来顶。', 2.2, undefined, true); this.stepErr++; return; }
        this.posted.brace = true; const a = g.leader; a.goal = this.W(BRACE, 0.05); a.holding = true; a.faceTo(this.W(V(BRACE.x + 1, BRACE.z)));
        g.ui.say('tangtuan', '我顶住闸门，你们先站稳。', 2.6, undefined, true); this.progress(); return;
      }
      if (this.distL(LEVER) < 1.6) {
        if (who !== 'youyou') { g.ui.say(who, '这根拉杆是佑佑在守的。', 2, undefined, true); this.stepErr++; return; }
        this.posted.lever = true; const a = g.leader; a.goal = this.W(LEVER, 0.05); a.holding = true;
        g.ui.say('youyou', '拉杆交给我！喊口令的时候我一拉，水就退。', 2.8, undefined, true); this.progress(); return;
      }
    }
    // C5 船屋门牌
    if (!s.boathouse && this.distL(BOATHOUSE_DOOR) < 2.0) {
      if (s.stage !== 'reunited') { g.ui.say(who, '一间旧船屋……门锁着。', 2, 'bh_locked'); return; }
      if (who !== 'youyou') { g.ui.say(who, '门牌上的字好古老……佑佑会看地图，让她来读？', 2.6, undefined, true); this.stepErr++; return; }
      this.openDoor(); s.boathouse = true; g.ui.say('youyou', '门牌上画着一支桨——这就是船屋！门开了。', 3, undefined, true); this.save(); this.progress(); return;
    }
    // C5 拾取
    for (const m of MATS) {
      if (s.taken.includes(m.id) || this.distL(V(m.x, m.z)) > 1.6) continue;
      if (s.stage !== 'reunited') { g.ui.say(who, '先去找佑佑和北北吧。', 1.8, 'pick_early'); return; }
      this.take(m); return;
    }
    // C6 试水槽
    if (this.distL(COVE) < 2.0 && s.stage === 'reunited') { this.openFloat(); return; }
    // C5 木盒
    if (this.distL(CRATE) < 1.9 && s.stage === 'reunited') { this.craft(); return; }
    // C7 上筏
    if (s.crafted && s.stage === 'reunited' && this.distL(DOCK) < 2.4) { this.board(); return; }
    // C8 练习石 / 石龟
    if (s.stage === 'turtle') {
      if (this.distL(PRACTICE) < 2.2) { this.openLever(); return; }
      if (this.distL(PUSH_ST) < 2.0) { this.turtlePush(); return; }
    }
  }
  private callF() {
    const g = this.g, s = this.s;
    if (this.raft) { this.raftPaddle(); return; }
    if (s.stage !== 'spotted' || this.window || this.shout) { if (s.stage === 'turtle') { if (g.active === 'hanhan' && !s.turtle) this.turtleAssign(); else g.ui.say(g.active, '要分站位得涵涵来喊——按 2 换涵涵再按 F。', 2.4, 'f_turtle'); } return; }
    const captain: CharId = this.team === 'west' ? 'hanhan' : 'youyou', cn = CHARS[captain].name;
    if (g.active !== captain) { g.ui.say(g.active, `大家一起做的事，得${cn}来喊——按 ${g.squad.indexOf(captain) + 1} 换${cn}。`, 2.6, undefined, true); this.stepErr++; return; }
    const k = s.segs, miss: string[] = [];
    if (!this.posted.brace) miss.push('汤团还没顶住西岸的撑杆');
    if (!this.posted.lever) miss.push('佑佑还没守住东岸的拉杆');
    if (!this.sensed[k]) miss.push('北北还没摸出下一段稳石');
    const bb = this.g.actors.beibei, spot = k === 0 ? SENSE_EAST : V(SEG_END_X[k - 1], STONE_Z);
    if (this.sensed[k] && this.distL(spot, bb) > (k === 0 ? 2.6 : 1.6)) miss.push('北北要站在石头路的起点');
    if (miss.length) { g.ui.say(captain, miss[0] + '，先准备好再喊。', 2.8, undefined, true); this.stepErr++; return; }
    this.shout = { t: 0, beat: 0, kind: 'rescue', who: captain as CharId };
    g.ui.say(captain, '都准备好了吗？听口令再走。', 2, undefined, true);
  }
  private unpostIfMovedAway() {
    const g = this.g;
    if (this.posted.brace && this.distL(BRACE, g.actors.tangtuan) > 1.3) { this.posted.brace = false; const a = g.actors.tangtuan; a.holding = false; a.goal = null; if (this.s.stage === 'spotted' && this.s.segs < 3) g.ui.say('tangtuan', '我离开撑杆了。', 1.4, undefined, true); }
    const yy = g.actors.youyou;
    if (yy && this.posted.lever && this.distL(LEVER, yy) > 1.3) { this.posted.lever = false; yy.holding = false; yy.goal = null; }
    const bb = g.actors.beibei;
    if (bb && this.bbSpot && g.active === 'beibei' && this.distL(this.bbSpot, bb) > 2.5) { this.bbSpot = null; bb.holding = false; bb.goal = null; }
  }

  // ======================= C3 追踪水痕 =======================
  nearClue() {
    for (const c of this.tracks.clues) if (!c.found && this.distL(c.local) < c.radius) return c;
    return null;
  }
  private updateTracks() {
    const g = this.g; if (this.fallT > 0) return;
    const c = this.nearClue();
    if (c && g.active === 'paipai' && g.observing) {
      c.found = true; g.ui.say('paipai', c.line, 3.2, undefined, true);
      const n = this.tracks.clues.filter((x) => x.found).length;
      if (n < 3) g.ui.say(n === 1 ? 'hanhan' : 'tangtuan', n === 1 ? '脚印还往前走呢，跟上！' : '快到河边了……', 2.2);
      this.save(); this.progress();
      if (n === 3) this.spotted();
    } else if (c && g.active !== 'paipai' && !this.said.has('near_' + c.id)) {
      this.said.add('near_' + c.id); g.ui.say(g.active, '地上好像有什么……派派，你来看看？（按 3 换派派，按 Q）', 3, undefined, true);
    }
  }
  private spotted() {
    this.s.stage = 'spotted'; this.spawnExtras();
    this.g.ui.say('hanhan', '佑佑，北北！别急，我们一起想办法。', 3);
    this.g.ui.say('youyou', '我们在这儿！这边的拉杆还能动。', 3);
    this.g.ui.say('hanhan', '两边各有半套水闸——我们分两队：按 G 可以换到对岸。', 3.4);
    this.save(); this.progress();
  }

  // ======================= C4 分队救援 =======================
  /** 跟拍按键：连着没按上 3 次，按键的时间放宽一倍 */
  private beatMiss = 0; private beatWin(w: number) { return this.beatMiss >= 3 ? w * 2 : w; }
  private shoutOff = 0;
  private updateRescue(dt: number) {
    const g = this.g, s = this.s, sh = g.ch2!;
    if (this.shoutOff) { const was = this.shoutOff; this.shoutOff -= dt; if (was > 0 && this.shoutOff <= 0) g.ui.countEnd(); if (this.shoutOff <= -0.22) this.shoutOff = 0; } // 先收口令，再出限时条，不叠在一起
    if (this.shout) {
      const S = this.shout; S.t += dt;
      while (S.beat < 3 && S.t >= S.beat * 0.9) { g.ui.shout({ who: S.who, words: ['3', '2', '1'], step: 0.9, win: 0.6, to: 'beibei', tip: '数到 1，水就退', now: '北北，快走！' }, S.beat); S.beat++; }
      if (S.beat >= 3) { this.shout = null; this.shoutOff = 0.62; this.startWindow(); } // 喊「1」的同时水就退，不再插一个「好！」
      return;
    }
    const W = this.window; if (!W) {
      if (s.segs >= 3) this.updateReunion();
      return;
    }
    W.t += dt;
    const k = W.k;
    if (W.phase === 'rise') { const r = Math.min(1, W.t / 0.6); this.kit.setDrain(r); this.drainV = r; this.kit.setRaise(k, r); if (r >= 1) { W.phase = 'open'; W.t = 0; } }
    else if (W.phase === 'open') {
      const left = W.dur - W.t; if (this.shoutOff <= -0.2 || this.shoutOff === 0) g.ui.timed('beibei', '北北，快走过石头！', left / W.dur, Math.max(0, Math.ceil(left)));
      const p = this.local(g.actors.beibei);
      if (p.x <= SEG_END_X[k] + 0.25 && Math.abs(p.z - STONE_Z) < 0.9 && p.y > -0.2) { W.ok = true; W.phase = 'sink'; W.t = 0; this.segDone(k); }
      else if (left <= 0) { W.ok = false; W.phase = 'sink'; W.t = 0; this.segFail(k); }
    } else {
      const r = Math.max(0, 1 - W.t / 0.6); this.kit.setDrain(r); this.drainV = r; if (!W.ok) this.kit.setRaise(k, r);
      if (r <= 0) { this.window = null; g.ui.timed(null, null, 0, 0); }
    }
    void sh;
  }
  private startWindow() {
    const g = this.g, s = this.s, k = s.segs;
    this.window = { t: 0, dur: s.relaxed ? 10 : 6, k, phase: 'rise', ok: false };
    if (k === 0) g.ch2!.gates.stones_e.setOpen(true);
    if (this.team !== 'east' || g.active !== 'beibei') this.setTeam('east', 'beibei');
    this.bbSpot = null; { const bb = g.actors.beibei; bb.holding = false; bb.goal = null; }
    g.ui.say('youyou', '拉！水退了——北北，走！', 1.8, undefined, true);
  }
  private segDone(k: number) {
    const g = this.g, s = this.s;
    this.kit.lock(k); s.segs = k + 1; this.sensed[k] = false; s.fails = 0;
    g.ui.timed(null, null, 0, 0);
    g.ui.say('beibei', ['第一段稳住了。下一段也能慢慢来。', '第二段也稳了！', '最后一段！我过来了！'][k], 2.6, undefined, true);
    if (k === 2) { g.ch2!.gates.stones_w.setOpen(true); this.posted.lever = false; const yy = g.actors.youyou; yy.holding = false; yy.goal = null; this.youyouPath = [V(7.2, STONE_Z), V(-8, STONE_Z)]; g.ui.say('youyou', '派派，我们过来了！', 2.4); }
    this.save(); this.progress();
  }
  private segFail(k: number) {
    const g = this.g, s = this.s, bb = g.actors.beibei;
    s.fails++;
    const p = this.local(bb);
    const onSeg = Math.abs(p.z - STONE_Z) < 1.2 && p.x <= SEGMENTS[k][0] + 0.7 && p.x >= SEG_END_X[k] - 0.7;
    if (onSeg) { this.fallen = bb; this.fallT = 0.9; g.ui.fade(true); }
    if (s.fails >= 3 && !s.relaxed) { s.relaxed = true; g.ui.say('tangtuan', '没关系！这次我多顶一会儿——水会退十秒。', 3, undefined, true); }
    else g.ui.say('tangtuan', '水回来了！没关系，北北先回到稳的地方，再来一次。', 3, undefined, true);
    this.stepErr++; this.save();
  }
  private updateYouyouPath() {
    const yy = this.g.actors.youyou; if (!yy || !this.youyouPath.length) return;
    const tgt = this.youyouPath[0];
    if (!yy.goal || yy.goal.distanceTo(this.W(tgt, 0)) > 0.01) { yy.goal = this.W(tgt, 0); yy.holding = false; }
    if (this.distL(tgt, yy) < 0.45) { this.youyouPath.shift(); yy.goal = this.youyouPath.length ? this.W(this.youyouPath[0], 0) : null; }
  }
  private updateReunion() {
    const g = this.g, bb = this.local(g.actors.beibei), yy = this.local(g.actors.youyou);
    if (bb.x < -6.4 && yy.x < -6.4 && Math.abs(bb.z - STONE_Z) < 6 && Math.abs(yy.z - STONE_Z) < 6) {
      this.s.stage = 'reunited'; this.youyouPath = [];
      this.posted.brace = false; const tt = g.actors.tangtuan; tt.holding = false; tt.goal = null;
      this.setSquad(ALL5, g.active);
      // 西岸三人走过来汇合（太远的直接到身边）
      for (const id of WEST) { const a = g.actors[id]; if (this.distL(V(-9, STONE_Z), a) > 12) a.teleport(this.W(V(-10 - WEST.indexOf(id), STONE_Z + 1.5), 0.05), 0); }
      g.ui.say('youyou', '……谢谢你们来找我。', 2.8, undefined, true);
      g.ui.say('hanhan', '我们是一起的呀。', 2);
      g.ui.say('youyou', '你们看，我在对岸捡到一张古地图——地图上有间旧船屋，桨应该在那里。', 3.6);
      g.ui.say('tangtuan', '要做木筏！浮木、藤绳、船桨，都去找来。', 3);
      this.giveLeaf('youyou'); this.save(); this.progress();
    }
  }

  // ======================= C5 材料与木盒 =======================
  private take(m: typeof MATS[number]) {
    const g = this.g, s = this.s, c = s.carry;
    s.taken.push(m.id); this.g.leader.pickUp(this.pickMeshes.get(m.id)); this.pickMeshes.get(m.id)!.visible = false;
    if (m.kind === 'dry' || m.kind === 'soaked') {
      c[m.kind]++;
      const firstWood = c.dry + c.soaked === 1;
      if (!s.float.done && firstWood) { g.ui.say('tangtuan', m.kind === 'soaked' ? '这根怎么这么沉，它能浮吗？' : '浮木！……不过不是所有木头都能浮吧？', 2.8, undefined, true); g.ui.say('hanhan', '码头边有个试水槽，可以先试一试。', 2.6); }
      else if (s.float.done && m.kind === 'soaked') g.ui.say(g.active, '这根是泡透的木头……先拿着，到木盒那儿再看。', 2.6, undefined, true);
      else g.ui.say(g.active, '一根浮木！', 1.4, undefined, true);
    } else if (m.kind === 'rope') { c.rope = true; g.ui.say(g.active, '结实的藤绳，绑木筏正好。', 2, undefined, true); }
    else { c.oar = true; g.ui.say(g.active, '船桨！有了它就能掌舵了。', 2, undefined, true); }
    this.save(); this.progress();
  }
  private craft() {
    const g = this.g, s = this.s, c = s.carry;
    if (s.crafted) { g.ui.say(g.active, '木筏已经做好了，到码头边上筏吧。', 2, undefined, true); return; }
    if (!s.float.done) { g.ui.say('hanhan', '先试试哪种木头能浮——码头边的试水槽。', 2.6, undefined, true); this.stepErr++; return; }
    if (c.soaked > 0) { g.ui.say('tangtuan', `这${c.soaked > 1 ? '几' : ''}根泡透的木头太沉，会把筏压下去——先放在木盒旁边。`, 3, undefined, true); c.soaked = 0; }
    const need: string[] = [];
    if (c.dry < 4) need.push(`浮木还差 ${4 - c.dry} 根`);
    if (!c.rope) need.push('还没有藤绳');
    if (!c.oar) need.push('还没有船桨');
    if (need.length) { g.ui.say('hanhan', need.join('，') + '。', 2.8); this.stepErr++; this.save(); return; }
    s.crafted = true; c.dry -= 4; c.rope = false; c.oar = false;
    g.ui.say('tangtuan', '浮木、藤绳、船桨，都齐了。就在木盒上做吧。', 2.8, undefined, true);
    g.ui.say('youyou', '木筏做好了！大家到码头边上筏。', 2.6);
    this.showRaftAtDock(); this.save(); this.progress();
  }
  private openDoor() { this.door.visible = false; this.artDoor?.play(); if (this.doorCol) { this.g.ph.remove(this.doorCol); this.cols.splice(this.cols.indexOf(this.doorCol), 1); this.doorCol = null; } }

  // ======================= C6 浮力实验 =======================
  private openFloat() {
    const s = this.s;
    if (s.float.done) { this.g.ui.say(this.g.active, '刚才已经试过了：一样大的东西，越轻浮得越高。', 2.4, undefined, true); return; }
    let no = 0; const item = (n: string, p: string, s2: string) => `<label class="pick"><input type="checkbox" data-g="${n}"><span class="ck">${ico('check')}</span><kbd class="kn">${++no}</kbd>${pic(p)}${n}<small>${s2}</small></label>`;
    const step1 = () => this.panel('浮力测试 · 1/4 猜一猜', '<p class="q">这三样一样大。你猜，哪些能浮在水上？可以选几个。</p>'
      + `<div class="cards">${item('干浮木', 'dry', '晒干了')}${item('泡水木', 'soaked', '泡透了')}${item('石板', 'slab', '硬硬的')}</div>`
      + '<div class="row end"><button data-a="guess">我猜好了</button></div>', { guess: (el) => { s.float.guess = [...el.querySelectorAll('input:checked')].map((i) => (i as HTMLInputElement).dataset.g!); step2(); } }, 'drop');
    const step2 = () => { this.drop('drop'); this.panel('浮力测试 · 2/4 放下水', `<div class="fig">${this.svgFloat(1)}</div><p class="seen">${ico('eye')}<span>干浮木露出一大半，泡水木只露一条边，石板沉到了底。</span></p><div class="row end"><button data-a="next">再加上配重石</button></div>`, { next: step3 }, 'drop'); };
    const step3 = () => { this.drop('weight'); this.panel('浮力测试 · 3/4 加重物', `<p>给浮着的两样各放一块配重石，就像坐上去一个人。</p><div class="fig">${this.svgFloat(2)}</div><p class="seen">${ico('eye')}<span>干浮木往下沉了一点，还浮着。泡水木整个沉下去了。</span></p><div class="row end"><button data-a="next">我知道为什么了</button></div>`, { next: step4 }, 'drop'); };
    const step4 = () => this.panel('浮力测试 · 4/4 说结论', '<p class="q">哪句话说得对？</p>'
      + ['一样大的东西，越轻浮得越高，能坐的人也越多', '木头都能浮，石头都会沉', '东西越大越容易沉'].map((n, i) => option('c' + i, i + 1, n)).join(''),
      { c0: () => finish(0), c1: () => wrong(1), c2: () => wrong(2) }, 'drop');
    const wrong = (i: number) => { s.float.tries++; s.float.concl = i; this.stepErr++; this.panel('再看一眼', `<p class="q">${i === 1 ? '泡水木也是木头，可是加了配重石，它就沉了。' : '三样东西一样大，浮得却不一样高。'}</p><div class="row end"><button data-a="next">再看一次</button></div>`, { next: step3 }, 'drop'); };
    const finish = (i: number) => {
      s.float.concl = i; s.float.done = true; s.float.tries++; this.closePanel();
      this.g.ui.say('paipai', '我记在笔记里了！泡透的木头太重，不能做木筏。', 2.8, undefined, true);
      this.g.ui.say('hanhan', '做木筏只要干浮木——找 4 根，再加藤绳和船桨。', 3);
      this.save(); this.progress();
    };
    step1();
  }
  private drop(mode: 'drop' | 'weight') { this.sample.anim = { t: 0, mode }; this.sample.w1.visible = mode === 'weight'; this.sample.w2.visible = mode === 'weight'; }

  // ======================= C7 木筏 =======================
  private pathLen() { let L = 0; for (let i = 1; i < RAFT_PATH.length; i++) L += RAFT_PATH[i].distanceTo(RAFT_PATH[i - 1]); return L; }
  private pathAt(d: number, u = 0) {
    let acc = 0;
    for (let i = 1; i < RAFT_PATH.length; i++) {
      const a = RAFT_PATH[i - 1], b = RAFT_PATH[i], l = a.distanceTo(b);
      if (acc + l >= d || i === RAFT_PATH.length - 1) { const f = Math.min(1, Math.max(0, (d - acc) / l)); const p = a.clone().lerp(b, f); const dir = b.clone().sub(a).normalize(); return p.add(new THREE.Vector3(-dir.z, 0, dir.x).multiplyScalar(u)); } // u>0 = 顺水方向的右手边（和镜头的「右」一致：D 往右）
      acc += l;
    }
    return RAFT_PATH[RAFT_PATH.length - 1].clone();
  }
  private pathDir(d: number) { const a = this.pathAt(d), b = this.pathAt(d + 0.5); return b.sub(a).normalize(); }
  /** 12-25：汤团那支桨的柄端和嘴一样高，两只手套挡在嘴前，远看像胡子。加载时把两段划桨动画重算一遍：
   *  桨身沿自己的方向往外滑 8 厘米、绕桨架转 0.1 弧度 → 柄端低 12 厘米、桨叶入水深度不变；两只手跟着桨柄走（两节手臂反算），头抬起一点 */
  private lowerOar(raftM: THREE.Object3D, rc: THREE.AnimationClip, tt: THREE.Object3D, tc: THREE.AnimationClip): [THREE.AnimationClip, THREE.AnimationClip] {
    const pv = raftM.getObjectByName('PIVOT_oar_01'), B = (n: string) => tt.getObjectByName(n), arms = ['Left', 'Right'].map((s) => [B(s + 'Arm'), B(s + 'ForeArm'), B(s + 'Hand')]), head = B('Head'); if (!pv || !head || arms.some((a) => a.some((b) => !b))) return [rc, tc];
    const V = THREE.Vector3, Q = THREE.Quaternion, wp = (o: THREE.Object3D) => o.getWorldPosition(new V()), wq = (o: THREE.Object3D) => o.getWorldQuaternion(new Q()), root = this.raftMesh;
    // 桨身方向（桨架坐标）：离桨架最远的两端连线；柄端在筏内侧、较高
    root.updateWorldMatrix(true, true); let hi = new V(0, -1e9, 0), lo = new V(0, 1e9, 0); const v = new V(), shaft: THREE.Object3D[] = pv.children.filter((c) => !/collar/.test(c.name));
    for (const c of shaft) c.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; const P = m.geometry.attributes.position; for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); if (v.y > hi.y) hi = v.clone(); if (v.y < lo.y) lo = v.clone(); } });
    const outL = lo.clone().sub(hi).normalize().applyQuaternion(wq(pv).invert()), ps = pv.getWorldScale(new V()).x; for (const c of shaft) c.position.addScaledVector(outL, OAR_SLIDE / ps);
    const m1 = new THREE.AnimationMixer(raftM), m2 = new THREE.AnimationMixer(tt), a1 = m1.clipAction(rc), a2 = m2.clipAction(tc); a1.play(); a2.play(); const N = 32, T: number[] = [], out = new Map<string, number[]>(), put = (n: string, q: { toArray(): number[] }) => { let l = out.get(n); if (!l) out.set(n, l = []); l.push(...q.toArray()); };
    const rx = new V(1, 0, 0).applyQuaternion(wq(root));
    for (let k = 0; k <= N; k++) { const t = tc.duration * k / N; T.push(t); a1.time = Math.min(t, rc.duration); a2.time = t; m1.update(0); m2.update(0); root.updateWorldMatrix(true, true);
      const c = wp(pv), qp = wq(pv), ax0 = outL.clone().applyQuaternion(qp), n = new V().crossVectors(ax0, new V(0, 1, 0)).normalize(), D = new Q().setFromAxisAngle(n, OAR_TILT); if (ax0.clone().applyQuaternion(D).y < ax0.y) D.invert(); // 桨叶这头抬、柄端压低
      put('PIVOT_oar_01.quaternion', wq(pv.parent!).invert().multiply(D.clone().multiply(qp))); const sl = ax0.clone().applyQuaternion(D).multiplyScalar(OAR_SLIDE);
      for (const [A, F, H] of arms as THREE.Object3D[][]) { const p0 = wp(A), p1 = wp(F), p2 = wp(H), to = p2.clone().sub(c).applyQuaternion(D).add(c).add(sl), l1 = p0.distanceTo(p1), l2 = p1.distanceTo(p2), dv = to.clone().sub(p0), d = dv.length(), st = Math.max(1, d / ((l1 + l2) * 0.985)), u = dv.clone().divideScalar(d);
        const L1 = l1 * st, L2 = l2 * st, pole = p1.clone().sub(p0).applyQuaternion(new Q().setFromUnitVectors(p2.clone().sub(p0).normalize(), u)); pole.y -= 0.08; pole.addScaledVector(u, -pole.dot(u)).normalize();
        const ca = THREE.MathUtils.clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1), e = p0.clone().addScaledVector(u, L1 * ca).addScaledVector(pole, L1 * Math.sqrt(1 - ca * ca));
        const qa = new Q().setFromUnitVectors(p1.clone().sub(p0).normalize(), e.clone().sub(p0).normalize()).multiply(wq(A)), qf = new Q().setFromUnitVectors(p2.clone().sub(p1).normalize(), to.clone().sub(e).normalize()).multiply(wq(F)), qh = D.clone().multiply(wq(H));
        put(A.name + '.quaternion', wq(A.parent!).invert().multiply(qa)); put(F.name + '.quaternion', qa.clone().invert().multiply(qf)); put(H.name + '.quaternion', qf.clone().invert().multiply(qh)); put(F.name + '.position', F.position.clone().multiplyScalar(st)); put(H.name + '.position', H.position.clone().multiplyScalar(st)); }
      put('Head.quaternion', wq(head.parent!).invert().multiply(new Q().setFromAxisAngle(rx, 0.14).multiply(wq(head)))); }
    m1.stopAllAction(); m2.stopAllAction(); m1.uncacheRoot(raftM); m2.uncacheRoot(tt);
    const bake = (cl: THREE.AnimationClip, mine: (k: string) => boolean) => { const keys = [...out.keys()].filter(mine), tr = cl.tracks.filter((x) => !keys.includes(x.name)); for (const k of keys) tr.push(k.endsWith('.position') ? new THREE.VectorKeyframeTrack(k, T, out.get(k)!) : new THREE.QuaternionKeyframeTrack(k, T, out.get(k)!)); return new THREE.AnimationClip(cl.name, cl.duration, tr); };
    return [bake(rc, (k) => k.startsWith('PIVOT')), bake(tc, (k) => !k.startsWith('PIVOT'))];
  }
  /** 12-25 美术：筏尾的帆布正好挡住孩子们的背影 → 把布收短成卷起来的一条（只改内存里的顶点，不动模型文件） */
  private rollCanopy(o: THREE.Object3D, y0: number) {
    const m = o.getObjectByName('meshes0') as THREE.Mesh | undefined; if (!m?.isMesh) return; o.updateWorldMatrix(true, true); const inv = new THREE.Matrix4(); const b = new THREE.Box3().setFromObject(o), c = b.getCenter(new THREE.Vector3());
    const P = m.geometry.attributes.position, v = new THREE.Vector3(); inv.copy(m.matrixWorld).invert(); let n = 0;
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); const x = v.x - c.x, y = v.y - y0, z = v.z - c.z;
      if (x > -0.44 && x < 0.645 && y > (Math.abs(x - 0.1) < 0.32 ? CANOPY[0] : CANOPY[1]) && y < CANOPY[2] && z > -1.305 && z < -1.1 && !(z < -1.27 && (x < -0.40 || x > 0.50))) { v.y = y0 + CANOPY[2] - (CANOPY[2] - y) * 0.26; v.applyMatrix4(inv); P.setXYZ(i, v.x, v.y, v.z); n++; } }
    if (n) P.needsUpdate = true;
  }
  private showRaftAtDock() { const p = this.pathAt(0); this.raftMesh.position.set(p.x, CH2_WATER_Y + 0.1, p.z); this.raftMesh.rotation.y = Math.atan2(this.pathDir(0).x, this.pathDir(0).z); this.raftMesh.visible = true; this.g.ch2!.gates.raft_board.setOpen(true); }
  private board() {
    const g = this.g, s = this.s;
    const far = ALL5.filter((id) => this.distL(DOCK, g.actors[id]) > 9);
    if (far.length) { g.ui.say('youyou', `还差${far.map((id) => CHARS[id].name).join('、')}——五个人都到码头再出发。`, 2.8, undefined, true); this.stepErr++; return; }
    s.stage = 'raft'; this.setSquad(ALL5, 'youyou');
    this.raft = { d: SEC_START[s.raftSec] ?? 0, u: 0, speed: 2.6, sec: s.raftSec, hitT: 0, rhythm: null, paddled: false, warned: new Set() };
    g.ui.say('hanhan', '五个人都坐好了，我们再出发。', 2.4, undefined, true);
    g.ui.say('youyou', '我来掌舵！A 往左，D 往右。', 2.6);
    this.progress();
  }
  private updateRaft(dt: number, t: number, locked: boolean) {
    const R = this.raft!, g = this.g, inp = g.input, total = this.pathLen();
    if (R.hitT > 0) { R.hitT -= dt; if (R.hitT <= 0.35 && R.hitT + dt > 0.35) { R.d = SEC_START[R.sec]; R.u = 0; R.rhythm = null; R.paddled = false; R.warned.clear(); } if (R.hitT <= 0) g.ui.fade(false); }
    else if (!locked) {
      { const y1 = CH2_WATER_Y + (R.d > LOG_D + 1.2 ? -0.75 : 0.12); this.log.position.y += (y1 - this.log.position.y) * Math.min(1, dt * 3.5); if (this.logRing) this.logRing.visible = this.log.position.y > CH2_WATER_Y - 0.1; } // 滚木被筏尾的浪压下去，不会顶到镜头跟前
      const steer = (inp.down('KeyA') || inp.down('ArrowLeft') ? -1 : 0) + (inp.down('KeyD') || inp.down('ArrowRight') ? 1 : 0) + ((window as any).__qhdTestSteer ?? 0);
      R.u = Math.max(-1.8, Math.min(1.8, R.u + steer * 2.2 * dt));
      // 第三段：急流前停下来，等口令划桨
      if (!R.paddled && R.d >= RAPID_D - 0.1 && R.d < LOG_D + 1) {
        R.d = Math.min(R.d, RAPID_D);
        if (!R.rhythm) { R.rhythm = { t: -1.2, beat: 0 }; g.ui.say('youyou', '水太急了！听我喊——喊到「用力！」一起划（F）！', 2.6, 'raft_rhythm_' + R.sec + '_' + Math.floor(t)); }
        const Rh = R.rhythm; Rh.t += dt;
        while (Rh.beat < 3 && Rh.t >= Rh.beat * 0.9) { g.ui.shout({ who: 'youyou', words: ['划', '划', '用力'], step: 0.9, win: this.beatWin(0.9), key: 'F', low: true, tip: '喊到「用力」再按', now: '现在按！' }, Rh.beat); Rh.beat++; }
        if (Rh.t > 1.8 + this.beatWin(0.9)) { this.beatMiss++; g.ui.countEnd('miss'); R.rhythm = null; this.stepErr++; g.ui.say('youyou', '慢了一点！没关系，再来——听到「用力！」马上按 F。', 2.6, undefined, true); }
      } else {
        const sp = R.paddled && R.d < LOG_D + 3 ? 4.2 : R.speed;
        R.d += sp * dt;
      }
      // 礁石：提前 2.5 秒预警
      ROCKS.forEach((r, i) => {
        if (!R.warned.has(i) && r.d - R.d < 7 && r.d > R.d) { R.warned.add(i); g.ui.say('paipai', `前面有礁石……往${r.u > 0 ? '左' : '右'}一点！`, 2.2, undefined, true); }
        if (Math.abs(r.d - R.d) < 0.9 && Math.abs(r.u - R.u) < 1.45) this.raftHit('撞到礁石了！没关系，回到回水湾再来。');
      });
      if (!R.warned.has(9) && LOG_D - R.d < 9 && R.d < LOG_D) { R.warned.add(9); g.ui.say('paipai', '前面有倒木横在右边——往左躲！', 2.4, undefined, true); }
      if (Math.abs(LOG_D - R.d) < 1.0 && R.u > -0.5) this.raftHit('撞到倒木了！回到回水湾，再往左一点。');
      // 回水湾检查点
      for (let k = SEC_START.length - 1; k > R.sec; k--) if (R.d >= SEC_START[k]) { R.sec = k; this.s.raftSec = k; this.g.ui.say('hanhan', '到回水湾了，先歇一下。', 2, undefined, true); this.save(); this.progress(); break; }
      if (R.d >= total - 0.05) { this.land(); return; }
    }
    this.raftCam(dt);
    // 摆放木筏和五个人
    const p = this.pathAt(R.d, R.u), dir = this.pathDir(R.d), yaw = Math.atan2(dir.x, dir.z), y = CH2_WATER_Y - 0.12 + Math.sin(t * 2.2) * 0.03; /* 12-25：再吃水 17 厘米，圆木半截在水里 */ this.world?.setRaft(p.x, p.z, dir.x, dir.z, R.paddled || R.d < RAPID_D - 0.2 ? 1 : 0.35, CH2_WATER_Y);
    this.raftMesh.position.set(p.x, y, p.z); this.raftMesh.rotation.y = yaw; this.raftMesh.rotation.z = Math.sin(t * 1.7) * 0.03;
    const seats: [CharId, number, number][] = [['youyou', 0, -1.15], ['tangtuan', -0.55, 0.15], ['hanhan', 0.55, 0.15], ['paipai', -0.45, 1.05], ['beibei', 0.45, 1.05]];
    const right = new THREE.Vector3(-dir.z, 0, dir.x);
    this.raftMesh.updateMatrixWorld(true);
    for (const [id, sx, sz] of seats) { const a = g.actors[id]; const mk = this.art?.seats[id]; const q = p.clone().addScaledVector(right, -sx).addScaledVector(dir, sz);
      if (mk) { const w = mk.getWorldPosition(new THREE.Vector3()); a.teleport(new THREE.Vector3(w.x, this.g.ch2!.world(0, y + 0.22, 0).y, w.z), yaw); } else a.teleport(this.W(q, y + 0.22), yaw); a.pose = id === 'youyou' ? 'hold' : 'idle'; a.interWant = id === 'youyou' ? null : 'row'; } // C12：四人划桨
  }
  /** 漂流镜头：上筏先转向下游（石龟、灯塔的方向）；之后孩子 1.5 秒没动鼠标就慢慢跟着航线转；镜头拉远一点，五个人和木筏都看得见 */
  private rc = { /* 漂流镜头 */ on: false, t: 0, idle: 9, yaw: 0, dist: 0 };
  private raftCam(dt: number) {
    const cam = (window as any).__qhd?.cam as { yaw: number; pitch: number; dist: number } | undefined, R = this.raft, c = this.rc; if (!cam || !R) return;
    if (!c.on) { c.on = true; c.t = 0; c.idle = 9; c.yaw = cam.yaw; c.dist = cam.dist; }
    c.t += dt; if (Math.abs(cam.yaw - c.yaw) > 0.0008) c.idle = 0; else c.idle += dt;
    const a = this.pathDir(Math.min(R.d + 5, this.pathLen() - 0.6)), want = Math.atan2(-a.x, -a.z); let d = want - cam.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
    if (c.t < 1.4) { cam.yaw += d * Math.min(1, dt * 3.5); cam.pitch += (RAFT_PITCH - cam.pitch) * Math.min(1, dt * 3); cam.dist += (RAFT_DIST - cam.dist) * Math.min(1, dt * 2.5); }
    else if (c.idle > 1.5) { const v = 0.8 * dt; cam.yaw += Math.max(-v, Math.min(v, d)); cam.pitch += (RAFT_PITCH - cam.pitch) * Math.min(1, dt * 0.8); }
    c.yaw = cam.yaw;
  }
  private raftCamEnd() { const cam = (window as any).__qhd?.cam, c = this.rc; if (cam && c.on) cam.dist = c.dist; c.on = false; }
  private raftHit(line: string) { const R = this.raft!; if (R.hitT > 0) return; R.hitT = 0.9; this.g.ui.fade(true); this.g.ui.say('youyou', line, 2.6, undefined, true); this.stepErr++; }
  private raftPaddle() {
    const R = this.raft!, g = this.g;
    if (!R.rhythm) { g.ui.say('youyou', '还没到急流——听我喊口令再划。', 1.6, 'raft_early_f'); return; }
    if (R.rhythm.t < 1.8 - 0.25) { this.beatMiss++; g.ui.countEnd('miss'); R.rhythm = null; this.stepErr++; g.ui.say('youyou', '早了一点！等我喊到「用力！」。', 2.2, undefined, true); return; }
    g.ui.countEnd('ok'); R.rhythm = null; R.paddled = true; g.ui.say('youyou', '用力！', 1.2, undefined, true); g.ui.say('tangtuan', '冲过去了！', 1.6);
  }
  private land() {
    const g = this.g, s = this.s;
    this.raftCamEnd(); this.world?.setRaft(0, 0, 0, 1, 0); this.raft = null; s.stage = 'turtle'; s.raftSec = 0;
    g.ch2!.gates.raft_land.setOpen(true);
    this.setSquad(ALL5, 'tangtuan'); this.placeAll(LANDING);
    g.ui.say('beibei', '它的心跳好快……它很害怕。', 2.6, undefined, true);
    g.ui.say('hanhan', '河中间那只石龟在乱转，掀起好大的浪——出口被挡住了。', 3.2);
    g.ui.say('tangtuan', '壳缝里好像卡着东西……西边那块练习石，先试试用船桨撬。', 3.2);
    this.save(); this.progress();
  }

  // ======================= C8 杠杆与石龟 =======================
  private openLever() {
    const s = this.s, L = s.lever;
    if (L.done) { this.g.ui.say(this.g.active, '记住了：支点离石头越近，越省力。', 2.2, undefined, true); return; }
    this.leverRig.plank.visible = true; this.leverRig.fulc.visible = true;
    const slotName = ['槽 1', '槽 2', '槽 3'], where = ['靠近石头', '在中间', '靠近手'];
    const cards = (k: string, seen: number[] = []) => `<div class="cards">${slotName.map((n, i) => `<button data-a="${k}${i}" class="${seen.includes(i) ? 'done' : ''}"><kbd class="kn">${i + 1}</kbd>${this.svgSlot(i)}${n}<small>${where[i]}${seen.includes(i) ? `<br><b>${['一个人就行', '要两个人', '压不动'][i]}</b>` : ''}</small></button>`).join('')}</div>`;
    const step1 = () => this.panel('杠杆实验 · 1/3 猜一猜', '<p class="q">用船桨撬石头。垫石放在哪个槽里，最省力？</p>' + cards('g'),
      { g0: () => { L.guess = 0; step2(); }, g1: () => { L.guess = 1; step2(); }, g2: () => { L.guess = 2; step2(); } }, 'think');
    const RES = ['垫石靠近石头：汤团一个人就撬起来了！', '垫石放中间：汤团一个人压不动，涵涵来帮忙才动了一点。', '垫石靠近手：两个人一起压，也压不动。'];
    const step2 = (msg = '') => this.panel('杠杆实验 · 2/3 试一试', '<p>选一个槽放垫石，看汤团压不压得动。至少试两个。</p>' + cards('t', L.tried) + (msg ? `<p class="seen">${ico('eye')}<span>${msg}</span></p>` : '')
      + `<div class="row end"><button data-a="next" ${L.tried.length >= 2 ? '' : 'disabled'}>${L.tried.length >= 2 ? '我知道为什么了' : `再试 ${2 - L.tried.length} 个`}</button></div>`,
      { t0: () => tryS(0), t1: () => tryS(1), t2: () => tryS(2), next: () => { if (L.tried.length >= 2) step3(); } }, 'think');
    const tryS = (i: number) => { if (!L.tried.includes(i)) L.tried.push(i); this.leverRig.anim = { t: 0, slot: i }; step2(RES[i]); };
    const step3 = () => this.panel('杠杆实验 · 3/3 说结论', '<p class="q">哪句话说得对？</p>' + ['支点离石头越近，越省力', '支点离手越近，越省力', '支点放在哪儿都一样'].map((n, i) => option('c' + i, i + 1, n)).join(''),
      { c0: () => fin(), c1: () => wrong(), c2: () => wrong() }, 'think');
    const wrong = () => { this.stepErr++; step2('再看一眼：垫石在槽 1 的时候，汤团一个人就撬起来了。'); };
    const fin = () => { L.concl = 0; L.done = true; this.closePanel(); this.g.ui.say('paipai', '记进笔记了！支点离石头越近，越省力。', 2.6, undefined, true); this.g.ui.say('tangtuan', '那我去石龟那儿，把垫石放在离夹石最近的地方！', 2.8); this.save(); this.progress(); };
    step1();
  }
  private turtlePush() {
    const g = this.g, s = this.s, T = this.turtle;
    if (s.turtle) return;
    if (!s.lever.done) { g.ui.say(g.active, '夹石卡得太紧了……先去西边练习石试试怎么撬。', 2.6, undefined, true); this.stepErr++; return; }
    if (!s.fulcrum) {
      this.panel('垫石放在哪里？', '<p class="q">垫石就是支点。它离夹住的石头要多远，才最省力？</p>' + `<div class="cards">${['近一点', '在中间', '远一点'].map((n, i) => `<button data-a="f${i}"><kbd class="kn">${i + 1}</kbd>${this.svgSlot(i)}${n}</button>`).join('')}</div>`, {
        f0: () => { s.fulcrum = true; T.fulcrum.visible = true; this.closePanel(); g.ui.say('tangtuan', '放好了，离夹石最近！', 2, undefined, true); this.save(); this.progress(); },
        f1: () => { this.closePanel(); this.stepErr++; g.ui.say('tangtuan', '压不动……支点离夹石再近一点？', 2.4, undefined, true); },
        f2: () => { this.closePanel(); this.stepErr++; g.ui.say('tangtuan', '完全压不动！想想刚才的实验。', 2.4, undefined, true); },
      }, 'think'); return;
    }
    if (!T.heard || !T.seen) { g.ui.say('hanhan', !T.heard ? '先让北北到石龟西边按 Q 听听它的心跳。' : '派派到石龟东边按 Q，看看是哪里卡住了。', 2.8, undefined, true); this.stepErr++; return; }
    if (g.active !== 'tangtuan') { g.ui.say(g.active, '压船桨要汤团来——按 1 换汤团。', 2.2, undefined, true); return; }
    T.rhythm = { t: -1.4, beat: 0 };
    g.ui.say('beibei', '它的心跳慢下来了……我数：咚、咚，第三下压！', 2.6, undefined, true);
  }
  private turtlePress() {
    const T = this.turtle, g = this.g, Rh = T.rhythm!;
    if (Rh.t < 2.4 - 0.25) { this.beatMiss++; g.ui.countEnd('miss'); T.rhythm = null; this.stepErr++; g.ui.say('beibei', '早了一点……它又慌了。没关系，站好别动，再来一次（按 E）。', 3, undefined, true); return; }
    g.ui.countEnd('ok'); T.rhythm = null; this.calmTurtle(false);
  }
  private calmTurtle(quiet: boolean) {
    const g = this.g, s = this.s, T = this.turtle;
    s.turtle = true; if (!quiet) this.artTumble?.(); T.pop = quiet ? 1 : 0.0001; T.calm = quiet ? 1 : 0.0001;
    if (quiet) { T.stone.visible = false; }
    if (this.exitCol) { g.ph.remove(this.exitCol); this.cols.splice(this.cols.indexOf(this.exitCol), 1); this.exitCol = null; }
    // 12-25：北面池边那个口子不再打开——走进去就掉水，没有玩法用途；出口改成木栏门打开
    if (!quiet) {
      g.ui.say('beibei', '这次听清了。慢一点，一起。', 2.4, undefined, true);
      g.ui.say('youyou', '它把背留给我们了！', 2.2);
      g.ui.say('hanhan', '大家跟上，出口就在北边。', 2.4);
      this.giveLeaf('beibei'); this.save(); this.progress();
    }
  }
  /** 石龟的头：孩子走到 11 米内，慢慢朝他偏一点（最多约 24°），像在看他；带一点点点头。只转模型，不影响玩法 */
  /** 眼皮：两片半球壳贴在眼球外面，害怕时垂下来一截，平静时收进眉骨里；隔几秒眨一次 */
  private lids: { m: THREE.Mesh; c: THREE.Vector3; d: THREE.Vector3[] }[] = []; private lidA = 0;
  private makeLids() {
    const h = this.turtleHead as THREE.Mesh | null; this.lids = []; if (!h?.isMesh) return; this.addWorry(h); const P = h.geometry.attributes.position, M = h.geometry.morphAttributes.position ?? [], v = new THREE.Vector3();
    const geo = new THREE.SphereGeometry(1, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2), mat = this.std(0xa9845c); mat.side = THREE.DoubleSide;
    for (const [x, y, z, r] of [[0.1574, 0.6651, 0.7569, 0.1215], [-0.1783, 0.6613, 0.6623, 0.1258]]) { // 两个眼球的球心和半径（从头部网格拟合，误差 0.002）；眼皮比眼球大一点点
      const c = new THREE.Vector3(x, y, z); let bi = 0, bd = 1e9; const f = new THREE.Vector3(-0.271, 0, 0.962).multiplyScalar(r).add(c); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); const q = v.distanceToSquared(f); if (q < bd) { bd = q; bi = i; } }
      const m = this.mesh(geo, mat); m.name = 'ch2_turtle_lid'; m.scale.setScalar(r); m.rotation.order = 'YXZ'; m.rotation.y = -0.2746; m.castShadow = false; m.position.copy(c); h.add(m); this.lids.push({ m, c, d: M.map((a) => new THREE.Vector3().fromBufferAttribute(a, bi)) }); }
  }
  /** 「害怕」表情：给头部加第三个变形目标——嘴角往下、嘴中间往上、眉头里高外低（模型只有转头两个，笑脸是雕死的） */
  private addWorry(h: THREE.Mesh) {
    const G = h.geometry, mp = G.morphAttributes.position; if (!mp || mp.length !== 2) return; const P = G.attributes.position, n = P.count, D = new Float32Array(n * 3), v = new THREE.Vector3(), g = (x: number, c: number, w: number) => Math.exp(-(((x - c) / w) ** 2));
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(P, i); const x = v.x + 0.0105, z = v.z - 0.7096, u = Math.abs(x * 0.962 + z * 0.271), f = -x * 0.271 + z * 0.962; if (f < -0.02) continue; const y = v.y;
      let dy = -0.085 * g(u, 0.205, 0.085) * g(y, y > 0.485 ? 0.485 : 0.455, y > 0.485 ? 0.055 : 0.11) + 0.022 * g(u, 0, 0.09) * g(y, 0.42, 0.05); // 嘴
      dy += 0.036 * THREE.MathUtils.clamp(1.15 - (u - 0.05) / 0.085, -1, 1) * g(y, 0.825, 0.05) * THREE.MathUtils.smoothstep(u, 0.015, 0.06); // 眉
      D[i * 3 + 1] = dy; }
    G.morphAttributes.position = [...mp, new THREE.BufferAttribute(D, 3)]; const mn = G.morphAttributes.normal; if (mn) G.morphAttributes.normal = [...mn, new THREE.BufferAttribute(new Float32Array(n * 3), 3)];
    h.morphTargetInfluences!.push(0); if (h.morphTargetDictionary) h.morphTargetDictionary.Worry = 2;
  }
  private updateLids(dt: number, t: number, scared: number) {
    const h = this.turtleHead as THREE.Mesh | null; if (!h || !this.lids.length) return; const bl = t % 4.3, blink = bl < 0.22 ? Math.sin(bl / 0.22 * Math.PI) : 0;
    const want = 1.25 - 1.0 * scared; this.lidA += (want - this.lidA) * Math.min(1, dt * 2.5); const a = this.lidA + (-0.6 - this.lidA) * blink, inf = h.morphTargetInfluences ?? []; if (inf.length > 2) inf[2] = scared;
    for (const L of this.lids) { L.m.rotation.x = -a; L.m.rotation.z = -Math.sign(L.c.x) * 0.30 * scared; L.m.position.copy(L.c); L.d.forEach((d, i) => i < 2 && L.m.position.addScaledVector(d, inf[i] ?? 0)); }
  }
  private turtleHead: THREE.Object3D | null = null; private headYaw = 0; private headOut = 0;
  private updateTurtleHead(dt: number, t: number) {
    const h = this.turtleHead; if (!h) return; const l = this.local(), dx = l.x - TURTLE.x, dz = l.z - TURTLE.z, d = Math.hypot(dx, dz);
    let want = 0; if (d < 12) { let a = Math.atan2(dz, -dx); /* 0 = 正前方（西） */ a = Math.max(-1, Math.min(1, a / 1.2)); want = a * 0.42; }
    this.headYaw += (want - this.headYaw) * Math.min(1, dt * 1.6); const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.sin(t * 0.9) * 0.025, this.headYaw, 0)); h.quaternion.copy(h.userData.q0 as THREE.Quaternion).multiply(q);
    // 害怕时头往壳里缩、低一点、轻轻发抖；平静以后慢慢伸出来
    const calm = this.s.turtle ? 1 : 0; this.headOut += (calm - this.headOut) * Math.min(1, dt * 0.9); const sc = 1 - this.headOut, p0 = (h.userData.p0 ??= h.position.clone()) as THREE.Vector3;
    const ps = (h.userData.ps ??= h.parent!.getWorldScale(new THREE.Vector3()).x) as number; /* 模型压缩过，父级缩放很大：按米换算 */ h.position.set(p0.x + Math.sin(t * 31) * 0.004 * sc / ps, p0.y - 0.10 * sc / ps, p0.z - HEAD_IN * sc / ps); this.updateLids(dt, t, sc);
  }
  private updateTurtle(dt: number, t: number) {
    const T = this.turtle, g = this.g;
    if (T.rhythm) {
      const Rh = T.rhythm; Rh.t += dt;
      while (Rh.beat < 3 && Rh.t >= Rh.beat * 1.2) { g.ui.shout({ who: 'beibei', words: ['咚', '咚', '压'], step: 1.2, win: this.beatWin(0.8), key: 'E', again: 'E', tip: '数到「压」再按', now: '现在按！' }, Rh.beat); Rh.beat++; }
      if (Rh.t > 2.4 + this.beatWin(0.8)) { this.beatMiss++; g.ui.countEnd('miss'); T.rhythm = null; this.stepErr++; g.ui.say('beibei', '慢了一点……没关系，再来一次（按 E）。', 2.4, undefined, true); }
    }
    const tt = g.actors.tangtuan; if (tt) tt.interWant = T.rhythm ? 'push_stone' : null; // C12：数心跳时汤团推石
    if (this.s.turtle && this.local().z > EXIT_Z && this.s.stage === 'turtle' && this.x2.exitOk) this.finish();
  }
  private finish() {
    const s = this.s, g = this.g; s.stage = 'done'; this.save();
    const m = Math.floor(g.ch2Time / 60), sec = Math.round(g.ch2Time % 60);
    g.ui.say('hanhan', '大家跟上，灯塔就在前面。', 2.4, undefined, true);
    const result = () => this.panel('第二章完成！', finale('你们漂过了急流，还帮了石龟！', ALL5, [...g.leaves, ...s.leaves], [['stones', '石头路'], ['raft', '木筏'], ['turtle', '石龟']], `湖那边的灯塔，一直没有亮……　用时 ${m ? `${m} 分 ` : ''}${sec} 秒`)
      + '<div class="row" style="justify-content:center">' + (chapterOpen(3) ? '<button data-a="ch3">去第三章</button><button class="alt" data-a="notes">看实验笔记</button>' : '<button data-a="notes">看实验笔记</button>') + '<button class="alt" data-a="again">再玩一次</button>' + MAP_BTN + '</div>', { ch3: () => { this.closePanel(); g.enterChapter('ch3'); },
      notes: () => this.openNotes(0, result), ch1: () => { this.closePanel(); g.enterChapter('ch1'); },
      again: () => this.panel('从头再玩一次？', '<p class="q">这一章的进度会从头开始，光之叶也要重新找。</p><div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>', { no: result, yes: () => { this.closePanel(); writeChapter('ch2', FRESH() as any); g.enterChapter('ch1'); g.enterChapter('ch2'); } }),
    }, 'star');
    result();
  }

  // ======================= 道具动画 =======================
  private animProps(dt: number, t: number) {
    const S = this.sample, base = this.tubLevel;
    if (S.anim) {
      S.anim.t += dt; const u = Math.min(1, S.anim.t / 1.2), e = 1 - Math.pow(1 - u, 3);
      const wy = S.anim.mode === 'weight';
      const target = { dry: base + (wy ? 0.03 : 0.07), soaked: base + (wy ? -0.35 : -0.05), slab: 0.12 };
      for (const k of ['dry', 'soaked', 'slab'] as const) { const m = S[k]; const from = S.anim.mode === 'drop' ? 0.95 : m.position.y; m.position.y = from + (target[k] - from) * e; m.position.x = COVE.x; m.position.z = m.userData.z; }
      S.w1.position.set(S.dry.position.x, S.dry.position.y + 0.14, S.dry.position.z); S.w2.position.set(S.soaked.position.x, S.soaked.position.y + 0.14, S.soaked.position.z);
      if (u >= 1) S.anim = null;
    }
    const L = this.leverRig;
    if (L.anim) { L.anim.t += dt; const u = Math.min(1, L.anim.t / 1.4); const k = L.anim.slot, e = Math.sin(u * Math.PI);
      // 槽 1 省力：圆石抬起 14 cm；槽 2 抬 6 cm；槽 3 压不动，只是桨杆抖一抖
      const rise = this.setOar(L, k, [0.14, 0.06, 0][k] * e, k === 2 ? Math.sin(u * Math.PI * 6) * 0.012 * e : 0);
      const ball = this.root.getObjectByName('ch2_practice_ball')!; ball.position.y = 0.4 + rise; if (this.practiceBall) this.practiceBall.position.y = 0.4 + rise;
      if (u >= 1) L.anim = null; }
    this.poolRim?.setGateOpen(this.g.ch2!.gates.turtle_rim.open);
    const T = this.turtle;
    if (!this.s.turtle) { T.body.rotation.y = Math.sin(t * 1.3) * 0.35; T.body.position.y = 0.7 + Math.sin(t * 2.6) * 0.08; T.stone.position.y = 1.55 + Math.sin(t * 2.6) * 0.08; }
    else {
      if (T.pop > 0 && T.pop < 1) { T.pop = Math.min(1, T.pop + dt / 1.2); T.stone.position.set(TURTLE.x + T.pop * 3.5, 1.55 + Math.sin(T.pop * Math.PI) * 1.5, TURTLE.z - 2.2 - T.pop * 2); if (T.pop >= 1) T.stone.visible = false; }
      T.calm = Math.min(1, T.calm + dt / 2); T.body.rotation.y *= 1 - Math.min(1, dt * 2); T.body.position.y = 0.7 + T.calm * 0.10 + Math.sin(t * 0.8) * 0.03;
    }
    if (this.footRings.length) { const a = T.body.rotation.y, c = Math.cos(a), s = Math.sin(a); for (const [m, x, z] of this.footRings) { m.position.x = TURTLE.x + x * c + z * s; m.position.z = TURTLE.z - x * s + z * c; m.rotation.y = a; } }
    { const p = this.ringSpot(); this.stRing.visible = !!p; if (p) { this.stRing.position.set(p.x, 0, p.z); const k = 0.75 + Math.sin(t * 3) * 0.25; for (const m of this.stRing.children) ((m as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = k; } }
    if (this.beaconT > 0) { this.beaconT -= dt; (this.beacon.material as THREE.MeshBasicMaterial).opacity = Math.min(0.35, this.beaconT * 0.2) * (0.7 + Math.sin(t * 5) * 0.3); }
  }

  // ======================= C9 提示 =======================
  currentStep(): Step {
    const s = this.s, c = s.carry;
    switch (s.stage) {
      case 'tracks': return 'tracks';
      case 'spotted':
        if (this.window) return 'window';
        if (s.segs >= 3) return 'reunite';
        if (!this.posted.brace) return 'post_brace';
        if (!this.posted.lever) return 'post_lever';
        if (!this.sensed[s.segs]) return 'sense';
        return 'shout';
      case 'reunited':
        if (s.crafted) return 'board';
        if (!s.float.done && (c.dry + c.soaked > 0)) return 'float';
        if (!s.boathouse && !c.oar) return c.dry >= 4 && c.rope ? 'boathouse' : 'gather';
        if (c.dry >= 4 && c.rope && c.oar) return s.float.done ? 'craft' : 'float';
        return 'gather';
      case 'raft': { const R = this.raft; if (!R) return 'board'; return R.sec === 0 ? 'steer' : R.sec === 1 ? 'rocks' : 'paddle'; }
      case 'turtle':
        if (s.turtle) return 'exit';
        if (!s.lever.done) return 'lever';
        if (!s.fulcrum) return 'fulcrum';
        if (!this.turtle.heard || !this.turtle.seen) return 'see_stone';
        return 'heartbeat';
      default: return 'done';
    }
  }
  /** 石龟旁现在该亮哪个站位；换成派派、北北时亮她自己还没去过的那个 */
  private ringSpot(): THREE.Vector3 | null {
    if (this.s.stage !== 'turtle') return null;
    const st = this.currentStep(); if (st === 'fulcrum' || st === 'heartbeat') return PUSH_ST;
    if (st !== 'see_stone') return null;
    return this.turtle.heard || (this.g.active === 'paipai' && !this.turtle.seen) ? LOOK_ST : TOUCH_ST;
  }
  private hintTarget(st: Step): THREE.Vector3 | null {
    const s = this.s;
    switch (st) {
      case 'tracks': { const c = this.tracks.clues.find((x) => !x.found); return c ? c.local : null; }
      case 'post_brace': return BRACE; case 'post_lever': return LEVER;
      case 'sense': return s.segs === 0 ? SENSE_EAST : V(SEG_END_X[s.segs - 1], STONE_Z);
      case 'float': return COVE; case 'craft': return CRATE; case 'board': return DOCK; case 'boathouse': return BOATHOUSE_DOOR;
      case 'gather': { const m = MATS.find((x) => !s.taken.includes(x.id) && (x.kind !== 'soaked') && !(x.kind === 'oar' && !s.boathouse)); return m ? V(m.x, m.z) : BOATHOUSE_DOOR; }
      case 'lever': return PRACTICE; case 'fulcrum': case 'heartbeat': return PUSH_ST;
      case 'see_stone': return !this.turtle.heard ? TOUCH_ST : LOOK_ST;
      case 'exit': return V(40, 72);
      default: return null;
    }
  }
  /** 主动要提示（H 或「？」）：给当前卡点的下一级 */
  hint() {
    const xs = this.x2.step(), st = this.currentStep(), tiers = (xs && this.x2.hints(xs)) || HINTS[st], [who, text] = tiers[Math.min(this.tier, 2)];
    this.g.ui.say(who, text, 4.2, undefined, true);
    if (this.tier >= 1) { const p = xs ? this.x2.spot(xs) : this.hintTarget(st); if (xs) this.x2.hinted(this.tier, p); if (p) { this.beacon.position.set(p.x, 3, p.z); this.beaconT = 8; } }
    this.tier = Math.min(this.tier + 1, 2); this.stepIdle = 0; this.stepErr = 0;
    this.lastHint = { step: st, tier: this.tier };
  }
  lastHint: { step: Step; tier: number } | null = null;
  /** 有进展：提示回到第一级 */
  progress() { this.tier = 0; this.stepIdle = 0; this.stepErr = 0; }
  private updateHints(dt: number) {
    const st = this.currentStep(), key = this.x2.step() ?? st;
    if (key !== this.step) { this.step = key; this.progress(); }
    if (this.panelEl || st === 'done' || st === 'window' || this.x2.lock) return;
    this.stepIdle += dt;
    // 同一处试错 2 次，或 40 秒没有进展：自动给下一级
    if (this.stepErr >= 2 || this.stepIdle >= 40) this.hint();
  }

  // ======================= C10 实验笔记 =======================
  private notesBack: (() => void) | null = null;
  openNotes(page = 0, back: (() => void) | null = null) {
    this.notesBack = back;
    const s = this.s, F = s.float, L = s.lever;
    const tabs = `<div class="row" style="margin:0 0 14px"><button data-a="p0" class="${page === 0 ? 'on' : 'alt'}">浮力</button><button data-a="p1" class="${page === 1 ? 'on' : 'alt'}">杠杆</button><button data-a="p2" class="${page === 2 ? 'on' : 'alt'}">上游的秘密</button></div>`;
    const box = (icon: string, title: string, body: string) => `<div class="nt"><b>${ico(icon)}${title}</b>${body.includes('<') ? body : phrases(body)}</div>`;
    let body = '';
    if (page === 2) body = this.x2.notes();
    else if (page === 0) {
      if (!F.done) body = `<p>${rich('还没做这个实验。码头边有试水槽，走过去按 [E]。')}</p>`;
      else body = box('think', '我猜', F.guess && F.guess.length ? `能浮的是${F.guess.join('、')}。` : '都会沉。')
        + box('eye', '我看到', `<div class="fig">${this.svgFloat(0)}</div>`) + box('star', '我的结论', '一样大的东西，越轻浮得越高，能坐的人也越多。泡水木太重，不能做木筏。');
    } else {
      if (!L.done) body = `<p>${rich('还没做这个实验。石龟旁边有一块练习石，走过去按 [E]。')}</p>`;
      else body = box('think', '我猜', `垫石放在槽 ${(L.guess ?? 0) + 1} 最省力。`)
        + box('eye', '我看到', `<div class="fig">${this.svgLever(L.tried)}</div>`) + box('star', '我的结论', '支点离石头越近，越省力。');
    }
    this.panel('实验笔记', tabs + body + '<div class="row end"><button data-a="close">' + (back ? '回到结算' : '合上笔记') + '</button></div>', { p0: () => this.openNotes(0, back), p1: () => this.openNotes(1, back), p2: () => this.openNotes(2, back), close: () => (back ? back() : this.closePanel()) }, 'book');
  }
  /** 船桨撬石头的小图：垫石在 i 号槽 */
  private svgSlot(i: number) {
    const fx = [60, 86, 112][i], x0 = 32, y0 = 74, k = -14 / (fx - x0), y = (x: number) => +(y0 + (x - x0) * k).toFixed(1), at = y(143) - 11; // 桨身中心正好从垫石顶上过
    return `<svg viewBox="0 -18 160 100" aria-hidden="true"><path d="M4 79h152" stroke="#aab694" stroke-width="5" stroke-linecap="round"/><path d="M${fx - 12} 77l6-12h12l6 12z" fill="#d08a2c" stroke="#8a5526" stroke-width="2" stroke-linejoin="round"/><path d="M${x0} ${y0}L150 ${y(150)}" stroke="#8a5526" stroke-width="8.500" stroke-linecap="round"/><path d="M${x0} ${y0}L150 ${y(150)}" stroke="#e0ac68" stroke-width="5" stroke-linecap="round"/><path d="M5 77c-3-20 6-33 19-33s21 13 16 29l-8 4z" fill="#8f9a9c"/><path d="M12 60c1-7 5-11 10-11" stroke="#c9d1d2" stroke-width="3.500" fill="none" stroke-linecap="round"/><path d="M143 ${at - 17}V${at}M136 ${at - 6}l7 7 7-7" stroke="#cb3c18" stroke-width="4.500" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  }
  /** 浮力图：1 = 刚放下水，2 = 加了配重石，0 = 两张并排（笔记用） */
  private svgFloat(which: 0 | 1 | 2 = 0) {
    const one = (ox: number, w: boolean) => {
      const it = (x: number, y: number, a: string, b: string, label: string, st = false) => `${st ? `<path d="M${x + 24} ${y - 13}h16l5 13H${x + 19}z" fill="#8f9a9c" stroke="#5f6c70" stroke-width="1.500" stroke-linejoin="round"/>` : ''}<rect x="${x}" y="${y}" width="64" height="21" rx="6" fill="${a}" stroke="${b}" stroke-width="2"/><path d="M${x + 13} ${y + 8}h22M${x + 27} ${y + 14}h23" stroke="${b}" stroke-width="1.600" stroke-linecap="round" opacity=".7"/><text x="${x + 32}" y="151" font-size="${which ? 15 : 19}" text-anchor="middle" fill="#14342a">${label}</text>`;
      const items = (a: number, b: number, c: number) => it(ox + 14, a, '#d9a562', '#8a5526', '干浮木', w) + it(ox + 94, b, '#7a5d42', '#3d2b1c', '泡水木', w) + it(ox + 174, c, '#a9b2b4', '#667073', '石板');
      return `${which ? '' : `<text x="${ox + 126}" y="18" font-size="20" font-weight="700" text-anchor="middle" fill="#1b5433">${w ? '加上配重石' : '放下水'}</text>`}<path d="M${ox + 4} 30v90c0 6 4 9 9 9h226c5 0 9-3 9-9V30" fill="none" stroke="#8a5526" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/><path d="M${ox + 8} 62h236v57c0 3-2 5-5 5H${ox + 13}c-3 0-5-2-5-5z" fill="#bfe2e8"/>${items(w ? 55 : 46, w ? 101 : 57, 101)}<path d="M${ox + 8} 62h236v57c0 3-2 5-5 5H${ox + 13}c-3 0-5-2-5-5z" fill="#4fb0c6" opacity=".33"/><path d="M${ox + 8} 62h236" stroke="#1f8699" stroke-width="2.500"/>`;
    };
    return which ? `<svg viewBox="0 22 252 134" style="max-width:420px;margin:0 auto">${one(0, which === 2)}</svg>` : `<svg viewBox="0 0 532 158">${one(0, false)}${one(280, true)}</svg>`;
  }
  private svgLever(tried: number[]) {
    const res = [['一个人就撬起来了', '#2f7a40', 1], ['要两个人', '#f3ac14', 0.55], ['压不动', '#e8512b', 0.12]] as const, wh = ['靠近石头', '在中间', '靠近手'];
    const rows = [0, 1, 2].map((i) => { const [n, c, f] = res[i], y = 8 + i * 36, seen = tried.includes(i);
      return `<text x="4" y="${y + 17}" font-size="16" fill="#14342a">槽 ${i + 1}　${wh[i]}</text><rect x="142" y="${y}" width="190" height="23" rx="8" fill="#ece6d0"/>${seen ? `<rect x="142" y="${y}" width="${190 * f}" height="23" rx="8" fill="${c}"/>` : ''}<text x="344" y="${y + 17}" font-size="16" fill="${seen ? '#14342a' : '#566a5e'}">${seen ? n : '没试'}</text>`; }).join('');
    return `<svg viewBox="0 0 490 114">${rows}</svg><div style="font-size:var(--t4);color:var(--soft);margin-top:4px">横条越长，越省力。</div>`;
  }

  // ======================= 面板 =======================
  panel(title: string, html: string, acts: Record<string, (el: HTMLElement) => void>, icon = 'leaf') {
    if (!this.panelEl) { (window as any).__qhdPanel = true; this.g.input.releaseLock?.(); }
    this.panelEl = openPanel('ch2panel', title, html, acts, icon === 'drop' ? 'water' : icon === 'star' ? 'fine' : 'leaf');
  }
  closePanel() { closePanel(); this.panelEl = null; (window as any).__qhdPanel = false; }
  get panelOpen() { return !!this.panelEl; }

  // ======================= 左上目标 / 左下按键 =======================
  private objective() {
    const s = this.s, c = s.carry, st = this.currentStep();
    const n = this.tracks.clues.filter((x) => x.found).length;
    const L = (done: boolean, text: string, who?: CharId) => ({ done, text, who });
    // 下一步该谁做：不在这一队 → 换小队；不是现在这个人 → 换人；就是他 → 去哪儿按什么
    const g = this.g, next = (id: CharId, go: string) => { const i = g.squad.indexOf(id); return g.active === id ? go : i < 0 ? '按 [G] 换到河对岸的小队' : `按 [${i + 1}] 换${CHARS[id].name}`; };
    let k: Task;
    switch (st) {
      case 'tracks': k = { title: '找到佑佑和北北', tip: g.active === 'paipai' ? '按 [Q] 举起放大镜，看地上的痕迹' : '按 [3] 换派派，她的眼睛最尖', n: [n, 3, '线索'] }; break;
      case 'post_brace': case 'post_lever': case 'sense': case 'shout': {
        const rdy = this.posted.brace && this.posted.lever && this.sensed[s.segs];
        k = { title: '让水退下去', list: [L(this.posted.brace, '汤团顶住撑杆', 'tangtuan'), L(this.posted.lever, '佑佑守住拉杆', 'youyou'), L(!!this.sensed[s.segs], '北北找到稳稳的石头', 'beibei')], tip: rdy ? (g.active === (this.team === 'west' ? 'hanhan' : 'youyou') ? '都好了！按 [F] 喊口令' : `都好了！${next(this.team === 'west' ? 'hanhan' : 'youyou', '')}来喊口令`)
          : !this.posted.brace ? next('tangtuan', '走到发光的撑杆旁，按 [E]') : !this.posted.lever ? next('youyou', '走到发光的拉杆旁，按 [E]') : next('beibei', '走到河边发光的地方，按 [Q]'), n: [s.segs, 3, '石头路'] }; break; }
      case 'window': k = { title: '水退了，快走！', tip: '带北北走到这一段的最后一块石头', n: [this.window?.k ?? 0, 3, '石头路'] }; break;
      case 'reunite': k = { title: '石头路通了', tip: '北北和佑佑走过石头路，和大家会合' }; break;
      case 'gather': case 'boathouse': case 'float': case 'craft': {
        const w = s.float.done ? c.dry : Math.min(4, c.dry + c.soaked), all = c.dry >= 4 && c.rope && c.oar && s.float.done;
        k = { title: '做一只木筏', list: [L(s.float.done && c.dry >= 4, `${s.float.done ? '干浮木' : '木头'} ${w}/4`), L(c.rope, '藤绳'), L(c.oar, '船桨')], tip: all ? '都齐了！到码头木盒按 [E]' : !s.float.done && w > 0 ? '哪种木头能浮？到试水槽按 [E]' : st === 'boathouse' && s.float.done && c.dry >= 4 ? next('youyou', '到船屋门口按 [E]，读读门牌') : '在河边找一找，走近按 [E] 捡起来' }; break; }
      case 'board': k = { title: '上木筏', tip: '五个人都到码头边，按 [E]' }; break;
      case 'steer': case 'rocks': case 'paddle': k = { title: '顺着河漂下去', tip: '[A] 往左　[D] 往右', n: [this.raft?.sec ?? 0, 3, '河段'] }; break;
      case 'lever': k = { title: '怎样撬最省力？', tip: '走到旁边的练习石，按 [E] 做实验' }; break;
      case 'fulcrum': k = { title: '放好垫石', tip: next('tangtuan', '走到石龟旁边发光的圈里，按 [E]') }; break;
      case 'see_stone': k = { title: '石龟怎么了？', list: [L(this.turtle.heard, '北北听一听心跳', 'beibei'), L(this.turtle.seen, '派派看一看壳缝', 'paipai')], tip: !this.turtle.heard ? next('beibei', '走到石龟旁边发光的圈里，按 [Q]') : next('paipai', '走到石龟旁边发光的圈里，按 [Q]') }; break;
      case 'heartbeat': k = { title: '一起撬开石头', tip: next('tangtuan', '走到发光的圈里按 [E]，听北北数') }; break;
      case 'exit': k = { title: '石龟让路了', tip: '从挂小旗的木门出去' }; break;
      default: k = { title: '第二章完成！' };
    }
    if (this.shout) k = { ...k, tip: '听口令，数到 1 水就退' }; else if (!this.raft && !this.window) k = this.x2.task(next) ?? k;
    this.hotKey = /\[(.+?)\]/.exec(k.tip ?? '')?.[1] ?? ''; this.g.ui.task(k);
  }
  private hotKey = '';
  /** 现在按 E 会做什么；旁边没有能动的东西就是空（条件和 interact() 一致） */
  private eDo(): string {
    const s = this.s, who = this.g.active;
    if (this.turtle.rhythm) return '压船桨'; if (this.raft) return ''; { const e = this.x2.eDo(); if (e) return e; if (this.x2.cave.inside || this.x2.lock) return ''; } if (this.x2.jam.on) return '';
    if (s.stage === 'spotted') { if (who === 'tangtuan' && !this.posted.brace && this.distL(BRACE) < 1.6) return '顶住撑杆'; if (who === 'youyou' && !this.posted.lever && this.distL(LEVER) < 1.6) return '守住拉杆'; }
    if (s.stage === 'reunited') {
      if (!s.boathouse && who === 'youyou' && this.distL(BOATHOUSE_DOOR) < 2.0) return '读门牌';
      if (MATS.some((m) => !s.taken.includes(m.id) && this.distL(V(m.x, m.z)) <= 1.6)) return '捡起来';
      if (!s.float.done && this.distL(COVE) < 2.0) return '做实验';
      if (!s.crafted && this.distL(CRATE) < 1.9) return '做木筏';
      if (s.crafted && this.distL(DOCK) < 2.4) return '上木筏';
    }
    if (s.stage === 'turtle' && !s.turtle) { if (!s.lever.done && this.distL(PRACTICE) < 2.2) return '做实验'; if (s.lever.done && who === 'tangtuan' && this.distL(PUSH_ST) < 2.0) return s.fulcrum ? '压船桨' : '放垫石'; }
    return '';
  }
  private updateKeys() {
    const g = this.g, s = this.s, k: [string, string][] = [];
    if (this.raft) { k.push(['A D', '左右'], ['F', '划桨']); }
    else {
      k.push(['W A S D', '走'], ['Shift', '跑'], ['空格', '跳']);
      if (g.squad.length > 1 && !this.window) k.push([g.squad.map((_, i) => i + 1).join(' '), '换人']);
      // 只写这个伙伴现在能用的键
      if (s.stage === 'spotted' && !this.window) k.push(['G', '换小队']);
      if (g.active === 'paipai') k.push(['Q', g.observing ? '收起放大镜' : '放大镜']);
      if (g.active === 'beibei' && s.stage !== 'tracks') k.push(['Q', '摸一摸']);
      const e = this.eDo(); if (e) k.push(['E', e]);
      const f = this.x2.fDo() || (!this.x2.jam.on && ((s.stage === 'spotted' && g.active === (this.team === 'west' ? 'hanhan' : 'youyou')) || (s.stage === 'turtle' && !s.turtle && g.active === 'hanhan')) ? '喊口令' : ''); if (f) k.push(['F', f]);
      const only = this.x2.keys(); if (only) k.splice(0, k.length, ...only);
    }
    // 笔记、提示在右下角有按钮，这里不再重复；任务卡里点名的那个键亮起来
    const rh = this.raft?.rhythm ?? this.turtle.rhythm, hk = this.hotKey; // 数拍的时候，喊到最后一声才亮
    const hot = this.shout ? '' : rh ? (rh.beat >= 3 ? (this.raft ? 'F' : 'E') : '') : hk === 'E' ? (this.eDo() ? 'E' : '') : hk; g.ui.keys(k.map(([a, n]) => [a, n, hot && (a === hot || (/^\d$/.test(hot) && /^\d/.test(a) && a.includes(hot))) ? hot : undefined]));
  }

  // ======================= 释放 =======================
  dispose() {
    this.g.ui.theme(false); // 界面标准先只在第二章：离开就换回原来的样式
    this.tune.dispose(); this.disposed = true; clearTimeout(this.veilT); this.raftCamEnd(); this.tags.off(); this.x2.dispose();
    this.restoreLook();
    { this.g.ui.bag([]); const el = document.getElementById('bag'); if (el) el.style.bottom = '20px'; }
    this.loadVeil(false); for (const p of this.exitBars) p.removeFromParent(); this.exitBars = [];
    if (this.world) { this.world.dispose(); this.world = null; }
    if (this.posts) { this.posts.dispose(); this.posts = null; }
    for (const t of this.slotTex) t.dispose(); this.slotTex = []; for (const m of this.artTexMats) m.dispose(); this.artTexMats = [];
    if (this.poolRim) { this.poolRim.dispose(); this.poolRim = null; }
    { const seen = new Set<unknown>(); for (const o of this.artObjs) { o.removeFromParent(); o.traverse((c) => { const m = c as THREE.Mesh; if (!m.isMesh) return; if ((m as any).isInstancedMesh) (m as unknown as THREE.InstancedMesh).dispose(); if (!seen.has(m.geometry)) { seen.add(m.geometry); m.geometry.dispose(); }
      for (const mt of ([] as THREE.Material[]).concat(m.material)) { if (seen.has(mt)) continue; seen.add(mt); for (const v of Object.values(mt)) if ((v as THREE.Texture)?.isTexture && !seen.has(v)) { seen.add(v); (v as THREE.Texture).dispose(); } mt.dispose(); } }); } if (this.ttRow) { const tt = this.g.actors.tangtuan; if (tt?.model) tt.model.visible = true; } this.ttRow = null; this.rowActs = []; this.rowOn = false;
    this.artObjs = []; this.art = null; if (this.fireLight) { this.fireLight.removeFromParent(); this.fireLight.dispose(); this.fireLight = null; } for (const t of this.artTex) t.dispose(); this.artTex = []; for (const mx of this.artMixers) mx.stopAllAction(); this.artMixers = []; }
    // 文件缓存（THREE.Cache 留着原始 GLB 字节）：第二章专用的模型离开时一起清掉，下次进章节从浏览器缓存重新读
    for (const k of Object.keys((THREE.Cache as any).files)) if (/ch2_art|youyou|beibei/.test(k)) THREE.Cache.remove(k);
    const g = this.g;
    { const sb = document.getElementById('sndBtn'); if (sb && this.hud.contains(sb)) document.body.appendChild(sb); }
    this.closePanel(); this.hud.remove(); g.ui.timed(null, null, 0, 0); g.ui.countEnd();
    for (const c of this.cols) g.ph.remove(c); this.cols.length = 0;
    this.tracks.dispose(); this.kit.dispose();
    for (const a of this.extras) { a.dispose(g.ph); delete (g.actors as any)[a.def.id]; } this.extras = [];
    for (const x of this.geos) x.dispose(); for (const m of this.mats) m.dispose();
  }
}

export { CH2_SPAWN };

/** C12 岸线：把不跟风动的网格按材质合并（每段 100–190 个网格 → 几个），不改外观。风动节点（WIND_ 下面）不动 */
function mergeStatic(root: THREE.Object3D) {
  root.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const groups = new Map<string, { mat: THREE.Material; geos: THREE.BufferGeometry[]; meshes: THREE.Mesh[] }>();
  root.traverse((o) => {
    const m = o as THREE.Mesh; if (!m.isMesh || (m as any).isSkinnedMesh || !m.visible || Array.isArray(m.material)) return;
    for (let p: THREE.Object3D | null = m; p && p !== root; p = p.parent) if (/^WIND_|^ANIM_/.test(p.name) || !p.visible) return;
    const g = m.geometry, key = (m.material as THREE.Material).uuid + '|' + Object.keys(g.attributes).sort().map((k) => k + g.attributes[k].itemSize).join(',') + '|' + (g.index ? 'i' : 'n');
    let e = groups.get(key); if (!e) groups.set(key, (e = { mat: m.material as THREE.Material, geos: [], meshes: [] }));
    const c = g.clone(); for (const k of Object.keys(c.morphAttributes)) delete c.morphAttributes[k];
    // 压缩后的顶点是归一化整数（KHR_mesh_quantization），直接乘矩阵会被截到 ±1 → 先转成浮点
    for (const [k, at] of Object.entries(c.attributes) as [string, THREE.BufferAttribute][]) if (at.normalized || !(at.array instanceof Float32Array) || (at as any).isInterleavedBufferAttribute) {
      const n = at.count, sz = at.itemSize, f = new Float32Array(n * sz); for (let i = 0; i < n; i++) for (let j = 0; j < sz; j++) f[i * sz + j] = at.getComponent(i, j); c.setAttribute(k, new THREE.BufferAttribute(f, sz));
    }
    c.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld)); e.geos.push(c); e.meshes.push(m);
  });
  for (const e of groups.values()) {
    if (e.geos.length < 2) { for (const g of e.geos) g.dispose(); continue; }
    const merged = mergeGeometries(e.geos, false); for (const g of e.geos) g.dispose(); if (!merged) continue;
    const mm = new THREE.Mesh(merged, e.mat); mm.castShadow = true; mm.receiveShadow = true; mm.name = 'merged_static'; root.add(mm);
    for (const m of e.meshes) m.removeFromParent();
  }
}
