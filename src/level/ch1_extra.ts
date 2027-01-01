// 第一章新内容的总管（12-26「加内容」）：三处机关里的绞盘、配重石，小实验，滚木接力，笔记石，再加四处探索（ch1_side.ts）。
// 主线插在「看懂石板」（阶段 4）之后：绳扣、绞盘、配重石各有一个小问题，先修哪处都行，都好了照旧派人、喊口令、升桥。
// 第一章常驻不卸载，所以这里的东西也一直留着；进了别的章，离得远，自然不画。
import { sfx12 } from './ch12_sfx';
import * as THREE from 'three';
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Game } from '../game';
import { TRIAL, type QuizHost } from '../ui2/chapter_ui';
import { pic, type Task } from '../ui2/ui2';
import { Mark } from './ch1_bench';
import { jumpAt } from './ch1_jump';
import { X1_HINTS } from './ch1_notes';
import { cone, Sticks, yard } from './ch1_props';
import { Relay } from './ch1_relay';
import { CONE, fixX1, FRESH_X1, GY, NOTE, NOTE_AT, RACK, readKeep, ROUND, SEAT, SQUARE, STONE0, TABLE, WINCH, writeKeep, type Keep, type X1Save, type XZ } from './ch1_spots';
import { pullTest } from './ch1_test';
import { Ch1Side } from './ch1_side';
import { gripBar } from './ch3_pose';

type V3 = [number, number, number];
const H = (p: THREE.Vector3, q: XZ) => Math.hypot(p.x - q[0], p.z - q[1]);
export type Fix = 'rope' | 'winch' | 'weight';

export class Ch1Extra {
  s: X1Save = FRESH_X1(); keep: Keep = readKeep(); root = new THREE.Group(); relay: Relay; side: Ch1Side;
  /** 0 没拿木头，1 抱着方木，2 抱着圆木 */ wood: 0 | 1 | 2 = 0;
  /** 给提示用：没进展多久、错了几次、说到第几级 */ idle = 0; errs = 0; tier = 0;
  private cone = cone(); private carry = [0, 1, 2].map(() => new THREE.Object3D()); private round = new Sticks(true, 4); private square = new Sticks(false, 3); private marks: [Mark, Mark]; private dark: { t: number; f: (() => void) | null } | null = null; private pushT = 0; private busyT = 0;
  constructor(public g: Game) {
    this.root.name = 'ch1_extra'; g.scene.add(this.root);
    this.root.add(yard({ round: ROUND, square: SQUARE, table: TABLE, tree: [-6.70, -37.88], y: GY })); this.cone.position.set(...CONE); this.cone.rotation.set(.35, .4, 1.25); this.root.add(this.cone);
    for (const [q, w, d] of [[ROUND, 1.5, .9], [SQUARE, 1.5, .9], [TABLE, 1.2, .62]] as [XZ, number, number][]) g.ph.box({ x: q[0], y: GY + .4, z: q[1] }, { x: w, y: .8, z: d }, q === ROUND ? .35 : q === SQUARE ? .15 : .12);
    g.ph.box({ x: -10.8, y: 1.28, z: -40.3 }, { x: 1.0, y: .44, z: 1.4 }, 0); // 桥头左边大石头和树中间，地面碰撞原来缺一小块，挤进去跳几下会掉下去：补一块看不见的
    this.relay = new Relay(this); this.side = new Ch1Side(this); this.marks = [new Mark(this.root), new Mark(this.root)]; this.root.add(this.round.im, this.square.im);
  }

  // ---------- 小工具 ----------
  /** 台词。cut = 打断正在说的 */
  say(who: CharId, t: string, dur = 2.4, cut = true) { this.g.ui.say(who, t, dur, undefined, cut); }
  then(who: CharId, t: string, dur = 2.4) { this.g.ui.say(who, t, dur); }
  once(k: string, f: () => void) { if (this.s.seen.includes(k)) return false; this.s.seen.push(k); f(); return true; }
  save() { this.g.save(); }
  progress() { this.idle = 0; this.errs = 0; this.tier = 0; }
  err() { this.errs++; }
  /** 音效以后在声音那一步接 */
  sfx(n: string) { sfx12(n); }
  near(q: XZ, r: number, y = GY) { const p = this.g.leader.pos; return H(p, q) < r && Math.abs(p.y - y) < 1.3; }
  /** 黑一下屏，中间换场景 */
  blink(f: () => void) { this.dark = { t: 0, f }; this.g.ui.fade(true); }
  get blinking() { return !!this.dark; }
  get host(): QuizHost { const h = this.g.hud1; return { panel: (t, b, a, k) => h.panel(t, b, a, k), closePanel: () => h.closePanel(), save: () => this.save(), progress: () => this.progress(), err: () => this.err(), sfx: (n) => this.sfx(n) }; }
  get st() { return this.g.stage as number; }

  // ---------- 三处机关修好了没有 ----------
  ok(f: Fix) { return f === 'rope' ? this.g.level.ropeclipFix.fixed : f === 'winch' ? this.s.winch === 2 : this.s.weight === 4; }
  get allOk() { return this.ok('rope') && this.ok('winch') && this.ok('weight'); }
  padOk(id: string) { return id === 'winch' ? this.ok('winch') : id === 'counterweight' ? this.ok('weight') : id === 'ropeclip' ? this.ok('rope') : true; }
  /** 派人、喊口令之前：哪处还没修好就先说一句 */
  stop(id?: string): boolean {
    if (this.st !== 4) return false; if (id ? this.padOk(id) : this.allOk) return false; const bad = id ? (id === 'winch' ? 'winch' : id === 'counterweight' ? 'weight' : 'rope') : (['rope', 'winch', 'weight'] as Fix[]).find((f) => !this.ok(f))!;
    if (bad === 'rope') return false; this.say('hanhan', bad === 'winch' ? '绞盘还卡着，先把它弄好。' : '架子还空着，先把石头运回来。', 2.4); return true;
  }
  /** 任务卡、提示说的是哪一处：站在哪处旁边就说哪处，都不在旁边就按顺序 */
  focus(): Fix | null {
    if (this.st !== 4 || this.allOk) return null; const p = this.g.leader.pos, far = (l: XZ[]) => Math.min(...l.map((q) => H(p, q))); const L: [Fix, number][] = [];
    if (!this.ok('winch')) L.push(['winch', far([WINCH])]); if (!this.ok('weight')) L.push(['weight', this.wood ? 0 : far(this.s.weight === 0 ? [RACK, STONE0] : this.s.weight === 1 ? [RACK, STONE0, TABLE] : [STONE0, ROUND, SQUARE])]);
    if (!this.ok('rope')) L.push(['rope', this.g.bag.includes('hook_rope') || p.z > -33 || p.y < 1 ? 1 : Math.min(H(p, [2.6, -48.6]), H(p, [-3.7, -41.4]))]); L.sort((a, b) => a[1] - b[1]); if (L[0][1] < 4.5) return L[0][0]; return (['rope', 'winch', 'weight'] as Fix[]).find((f) => !this.ok(f))!;
  }

  // ---------- 存档 ----------
  pack() { return this.s; }
  load(v: unknown, stage: number) { this.s = fixX1(v, stage); this.wood = 0; if (this.s.deer && stage === 6) this.deerAway(); if (this.s.weight === 3) this.relay.setup(); if (this.s.weight === 4) this.relay.stack(); this.side.restore(); }
  /** 去别的章：把开着的望远镜、固定镜头、托举、接力都收好，回来时按存档重新摆 */
  leave() { this.unpose(); this.dark = null; this.busyT = this.pushT = 0; this.vk = 0; if (this.own) { this.own = false; delete (window as any).__qhd?.camOverride; } this.side.leave(); this.load(this.s, this.g.stage as number); for (const a of Object.values(this.g.actors)) { a.lockYaw = false; a.interWant = null; } }
  saveKeep() { this.keep.test = this.s.test.done ? this.s.test : this.keep.test; writeKeep(this.keep); }

  // ---------- 绞盘 ----------
  private winchE(): boolean {
    const s = this.s, id = this.g.active; if (this.st !== 4 || s.winch === 2 || !this.near(WINCH, 1.9)) return false;
    if (s.winch === 0) { if (id === 'tangtuan') { this.g.leader.playOnce('inspect_mechanism'); this.say(id, '嘿——卡住了，转不动！', 2); } else this.say(id, '里面黑黑的，看不清。', 1.8); this.then('hanhan', '派派，用放大镜看看！', 2); return true; }
    s.winch = 2; s.cone = true; this.g.leader.pickUp(this.cone); this.cone.visible = false; const g = this.g; if (g.bag.length < 6) g.bag.push('pinecone'); g.ui.bag(g.bag.map((i) => g.hud1.item(i))); this.sfx('pick'); g.ui.toast('绞盘转得动了！', 2.5); this.progress(); this.save();
    this.say('tangtuan', '咦，转得动了！一点也不卡！', 2); if (this.side.squirrelComes()) this.then('paipai', '草丛里有只松鼠，在看松果。', 2.6); return true;
  }
  // ---------- 配重石 ----------
  private weightE(): boolean {
    const s = this.s, g = this.g, id = g.active; if (this.st !== 4 || s.weight >= 3) return false;
    if (this.near(TABLE, 1.75)) {
      if (s.weight === 0) { this.say(id, '一块小方石，还有木头和橡皮筋。', 2.4); return true; }
      if (s.weight === 1) { pullTest(this.host, s.test, () => { s.weight = 2; this.keep.test = s.test; this.saveKeep(); this.save(); this.progress(); g.ui.toast('记进实验笔记了！', 2.5); this.say('tangtuan', '原来巨石好推，是因为它会滚！', 2.8); this.then('hanhan', '去木料堆，拿会滚的来垫！', 2.4); }); return true; }
      if (!this.wood) { this.say(id, '去木料堆，拿会滚的那种。', 2.4); return true; }
    }
    if (s.weight === 2 && (this.near(ROUND, 1.95) || this.near(SQUARE, 1.95))) {
      const w = H(g.leader.pos, ROUND) < H(g.leader.pos, SQUARE) ? 2 : 1; if (this.wood === w) { this.say(id, '抱好了，去垫石头吧。', 1.8); return true; } this.wood = w; this.dips(); { const Z = w === 2 ? ROUND : SQUARE; g.squad.forEach((k, i) => { const a = g.actors[k]; if (H(a.pos, Z) < 2.6) a.pickUp(null, { at: new THREE.Vector3(Z[0] + (i - 1) * .34, GY + .62, Z[1] + (i % 2) * .16), keep: () => this.armful(a) }); }); } /* 弯腰从木料堆上抱起来 */ this.progress(); this.sfx('pick'); this.say(id, w === 2 ? '一人抱一根圆木，出发！' : '一人抱一根方木，出发！', 2); return true;
    }
    if (this.near(STONE0, 2.0)) {
      if (s.weight === 0) { if (id !== 'tangtuan') { this.say(id, id === 'paipai' ? '推、推不动……' : '太重了，推不动。汤团，你来试试？', 2.4); return true; }
        this.pushT = 1.5; this.relay.tremble(); this.say('tangtuan', '嘿——推不动！', 1.6); this.then('tangtuan', '巨石都推动了，它怎么不动？', 2.8); this.then('hanhan', '巨石是圆的，会滚。它是方的。', 2.4); this.then('paipai', '那边有张小木桌，去试一试！', 2.4); s.weight = 1; this.progress(); this.save(); return true; }
      if (s.weight === 1) { this.say(id, '硬推不行。先去小木桌试一试。', 2.4); return true; }
      if (!this.wood) { this.say(id, '得先拿木头来垫。', 2); return true; }
      const w = this.wood, T = g.actors.tangtuan;
      if (w === 1) this.blink(() => { this.wood = 0; this.err(); T.teleport(new THREE.Vector3(STONE0[0] + 1, GY + .05, STONE0[1]), -Math.PI / 2); g.leader.teleport(new THREE.Vector3(STONE0[0] - .3, GY + .05, STONE0[1] + 1.4)); this.relay.tremble(); this.pushT = 1.2; this.say('tangtuan', '还是推不动……方木不会滚！', 2.4); this.then('hanhan', '去换圆的那一堆。', 2); });
      else this.blink(() => { this.wood = 0; s.weight = 3; s.seg = 0; this.relay.setup(); this.line(); this.progress(); this.save(); this.say('hanhan', '汤团推，我和派派搬圆木。', 2.6); if (g.active === 'tangtuan') this.then('hanhan', '汤团，贴着石头，按住 E 推。', 2.6); });
      return true;
    }
    if (this.near([SEAT[0], SEAT[2] + .9], 1.7) && s.weight < 3) { this.say(id, '架子是空的，石头掉到哪了？', 2.2); return true; }
    return false;
  }
  /** 三个人站到接力的位置 */
  private line() { const c = this.relay.at(), A = this.g.actors, put = (id: CharId, x: number, z: number, y: number) => A[id]?.teleport(new THREE.Vector3(x, GY + .05, z), y); put('tangtuan', c.x + .95, c.z, -Math.PI / 2); put('hanhan', c.x - .2, c.z + 1.95, Math.PI); put('paipai', c.x - 1.2, c.z + 1.8, Math.PI); this.g.crumbs = []; }
  /** 推进架子了：镜头转过去，绳子自己钩住 */
  relayDone() {
    const g = this.g, S = this.relay.stone, s = this.s, V = g.level.mechVis, from = S.position.clone(), to = new THREE.Vector3(...SEAT); for (const a of Object.values(g.actors)) { a.lockYaw = false; a.interWant = null; } this.relay.uncollide(); this.busyT = 9;
    g.cinematic = { t: 0, dur: 2.8, from: new THREE.Vector3(1.4, 4.3, -42.6), to: new THREE.Vector3(2.2, 3.6, -43.6), look: new THREE.Vector3(5, 2.4, -46.9), onTick: (u) => { const k = Math.min(1, u / .45), e = k * k * (3 - 2 * k); S.position.lerpVectors(from, to, e); S.position.y = from.y + (to.y - from.y) * e + Math.sin(k * Math.PI) * .10; if (u > .5 && V.weightRope) V.weightRope.visible = true; }, onDone: () => {
      s.weight = 4; s.seg = 8; this.busyT = 0; this.relay.stack(); this.progress(); this.save(); g.ui.toast('配重石装好了！', 2.8); g.actors.tangtuan.playOnce('cheer'); if (this.relay.stops === 0) this.say('hanhan', '一次都没停！我们好合拍！', 2.6); else this.say('hanhan', '一个推，两个搬，装好了！', 2.6); if (this.allOk) this.then('hanhan', '三处都修好了，我来派人守！', 2.6); g.crumbs = [];
    } };
    S.visible = true;
  }

  // ---------- 笔记石 ----------
  /** 苔鹿让开以后：先不结算，去读它身后的石头。返回 true = 由这里接着管 */
  deerGone(): boolean { const s = this.s; if (s.note) return false; if (!s.deer) { s.deer = true; this.progress(); this.save(); this.say('hanhan', '它让开路了！', 2); this.then('paipai', '后面那块石头上，刻着字。', 2.4); } return true; }
  /** 读档：苔鹿已经让开过，直接摆到让开以后的样子 */
  private deerAway() {
    const L = this.g.level, D = L.deerState, P = L.deerParts, V = L.deerVis; D.freed = true; D.leave = 1; P.plank.parent?.remove(P.plank); if (P.collider) { this.g.ph.remove(P.collider); P.collider = null; }
    if (V) { if (V.wood) V.wood.visible = false; const a = V.acts.leave_rootmotion; if (a) { for (const q of Object.values(V.acts)) q.stop(); a.reset().setEffectiveWeight(1).play(); a.time = Math.max(0, a.getClip().duration - .02); V.cur = 'leave_rootmotion'; } V.phase = 'leave'; V.t = 8.79; }
  }
  private noteE(): boolean {
    const s = this.s, id = this.g.active; if (this.st !== 6 || !s.deer || s.note || !(this.near(NOTE_AT, 1.7) || this.near(NOTE, 1.9))) return false;
    if (id !== 'tangtuan') { this.say(id, '是岛上的老字，我不认得。', 2); this.then('hanhan', '汤团认得，让他来读。', 2); return true; }
    s.note = true; this.save(); this.g.leader.faceTo(new THREE.Vector3(NOTE[0], GY, NOTE[1])); this.g.leader.playOnce('inspect_mechanism'); this.say('tangtuan', '「今天我们吵架了。门打不开。」', 3); this.then('tangtuan', '「后来我们一起喊：三、二、一。」', 2.6); this.then('paipai', '原来他们也吵过架。', 2.2); this.then('hanhan', '和我们一样，也喊三、二、一！', 2.4); this.busyT = 10.4; this.end = true; return true;
  }
  private end = false;

  // ---------- 按键 ----------
  /** E：这里的东西先处理，返回 true 就不再管原来的 */
  interact(): boolean { if (this.dark || this.busyT > 0) return true; return this.relay.interact() || this.side.interact() || this.winchE() || this.weightE() || this.noteE(); }
  /** 现在按 E 会做什么（按键条、任务卡用） */
  eDo(): string {
    if (this.dark || this.busyT > 0) return ''; const r = this.relay.eDo() || this.side.eDo(); if (r) return r; const s = this.s, S = this.st;
    if (S === 6) return s.deer && !s.note && (this.near(NOTE_AT, 1.7) || this.near(NOTE, 1.9)) ? '读石头上的字' : ''; if (S !== 4) return '';
    if (s.winch < 2 && this.near(WINCH, 1.9)) return s.winch === 1 ? '取出松果' : this.g.active === 'tangtuan' ? '转绞盘' : ''; if (s.weight >= 3) return '';
    if (s.weight === 1 && this.near(TABLE, 1.75)) return '做实验'; if (s.weight === 2 && (this.near(ROUND, 1.95) || this.near(SQUARE, 1.95))) return H(this.g.leader.pos, ROUND) < H(this.g.leader.pos, SQUARE) ? '拿圆木' : '拿方木'; if (this.near(STONE0, 2.0)) return s.weight === 0 ? '推石头' : this.wood ? '垫到石头下面' : ''; return '';
  }
  /** 主角这一步能不能走、能不能换人 */
  get lock() { return !!this.dark || this.busyT > 0 || this.pushT > 0 || !!this.relay.aim || this.side.lock; }
  get noSwitch() { return !!this.dark || this.busyT > 0 || !!this.relay.aim || this.side.noSwitch; }
  /** 抱着东西走得慢一点 */
  get slow() { return this.relay.heldBy(this.g.active) ? .82 : this.wood ? .80 : this.side.slow; }
  switched(to: CharId) { this.relay.switched(to); this.progress(); }

  // ---------- 任务卡、按键条、提示 ----------
  /** 新内容自己的任务卡；没有就返回 null，用原来的 */
  task(next: (id: CharId, go: string) => string): Task | null {
    const s = this.s, S = this.st, R = this.relay, id = this.g.active, sd = this.side.task(next); if (sd) return sd;
    if (S === 6 && s.deer && !s.note) return { title: '石头上刻着什么？', tip: this.near(NOTE_AT, 1.7) || this.near(NOTE, 1.9) ? next('tangtuan', '按 [E] 读一读') : '走到刻着叶子的石头旁' }; if (S !== 4) return null;
    const n: [number, number, string] = [R.seg, 8, '石头走了'];
    if (R.on && R.near) {
      if (R.aim) return { title: '石头要拐弯了', tip: '[A] [D] 转圆木，[E] 放好', n }; const h = R.heldBy(id), e = R.eDo(), t = (title: string, tip: string): Task => ({ title, tip, n });
      if (R.detour) return t('走歪了', '没关系，退回来再摆'); if (R.redo) return t('石头要拐弯了', e ? '按 [E] 再摆一次' : '回到圆木那里，再摆一次'); if (id === 'tangtuan') return t('滚木接力', e ? (R.canGo ? '按住 [E] 往前推' : '等他们放好圆木') : '站到石头后面');
      if (h) return t(h.j === 2 ? '石头要拐弯了' : '滚木接力', e ? `按 [E] ${e}` : '抱到石头前面黄色的地方'); if (e) return t(e === '再摆一次' ? '石头要拐弯了' : '滚木接力', `按 [E] ${e}`); if (R.inWay(id)) return t('滚木接力', '让到旁边，汤团才推'); return t('滚木接力', R.enough ? '圆木够了，看汤团的！' : R.mine ? '去抱滚出来的圆木' : R.canGo ? '汤团在推，准备好' : '这根归同伴搬');
    }
    const f = this.focus(), k = (['rope', 'winch', 'weight'] as Fix[]).filter((q) => this.ok(q)).length, m: [number, number, string] = [k, 3, '修好的机关'];
    if (f === 'winch') { const c = this.near(WINCH, 1.9); return { title: '绞盘转不动', n: m, tip: s.winch ? (c ? '按 [E] 取出松果' : '去绞盘旁，取出松果') : this.near(WINCH, 3.2) ? next('paipai', '按 [Q] 举起放大镜') : '走到绞盘旁边看看' }; }
    if (f === 'weight') { const w = s.weight; if (R.on) return { title: '滚木接力', tip: '回到配重石那里', n }; const c = this.near(STONE0, 2.0);
      return w === 0 ? { title: '配重石掉了', n: m, tip: c ? next('tangtuan', '按 [E] 推一推') : this.near(RACK, 3) || this.near(STONE0, 5) ? '去草地里找找' : '架子空了，过去看看' } : w === 1 ? { title: '石头推不动', n: m, tip: this.near(TABLE, 1.75) ? '按 [E] 做实验' : '去小木桌，做个实验' }
        : { title: '用木头垫石头', n: m, tip: this.wood ? (c ? '按 [E] 垫到石头下面' : '抱到配重石旁边') : this.near(ROUND, 1.95) || this.near(SQUARE, 1.95) ? `按 [E] ${this.eDo()}` : '去木料堆，拿木头' }; }
    return null;
  }
  /** 按键条里走、跑、跳那几个键换成别的；没有就用原来的 */
  keys(): [string, string][] | null { if (this.relay.aim) return [['A D', '转圆木']]; return this.side.keys(); }
  private step(): string | null {
    const s = this.s, S = this.st, R = this.relay; if (S === 6 && s.deer && !s.note) return 'note'; if (S !== 4) return null; if (R.on && R.near) return R.aim || R.redo || R.heldBy(this.g.active)?.j === 2 ? 'aim' : this.g.active === 'tangtuan' ? 'push' : 'roll';
    const f = this.focus(); if (f === 'winch') return s.winch ? 'winch1' : 'winch0'; if (f === 'weight') return s.weight === 0 ? 'stone' : s.weight === 1 ? 'test' : s.weight === 2 ? (this.wood ? 'under' : 'logs') : 'roll'; return null;
  }
  hints(): [CharId, string][] | null { const sd = this.side.hints(); if (sd) return sd; const k = this.step(); return k ? X1_HINTS[k] : null; }
  /** 自动提示只在这附近说 */
  hintAt(): { x: number; z: number; r: number } | null { const q = this.spot(); return q ? { x: q[0], z: q[2], r: 7 } : null; }
  private spot(): V3 | null {
    const sd = this.side.spot(); if (sd) return sd; const k = this.step(); if (!k) return null; const c = this.relay.at(), y = GY + .7;
    return k === 'note' ? [NOTE[0], y, NOTE[1]] : k.startsWith('winch') ? [WINCH[0], y, -46.9] : k === 'test' ? [TABLE[0], y, TABLE[1]] : k === 'logs' ? [ROUND[0], y, ROUND[1]] : k === 'stone' || k === 'under' ? [STONE0[0], y, STONE0[1]] : [c.x, y, c.z];
  }
  /** 按到第 2 级：镜头转过去看一眼 */
  hinted(level: number) {
    const g = this.g, q = this.spot(), cam = (window as any).__qhd?.camera?.position as THREE.Vector3 | undefined; if (level !== 1 || !q || !cam || g.cinematic || this.relay.near || this.lock) return; const L = new THREE.Vector3(...q), P = g.leader.pos.clone(); P.y += 1.9; const d = P.clone().sub(L).setY(0), far = d.length(); if (far < 2.5) return;
    d.normalize(); const F = P.clone().addScaledVector(d, 2.4), T = far > 9 ? L.clone().addScaledVector(d, 6.5).setY(L.y + 2.6) : F.clone(); g.cinematic = { t: 0, dur: far > 9 ? 2.6 : 1.7, from: F, to: T, look: L };
  }

  // ---------- 每一步 ----------
  /** 每步最前面：把上一步摆过的骨头放回去；镜头固定时，走路方向跟着固定镜头 */
  begin(dt: number, yaw: number): number { if (!this.began) { this.began = true; const q = TRIAL ? jumpAt() : null; if (q) this.g.squad.forEach((id, i) => { const s = Math.sin(q[3]), c = Math.cos(q[3]), k = i ? -1.1 : 0, w = i ? (i - 1.5) * 1.6 : 0; this.g.actors[id].teleport(new THREE.Vector3(q[0] + s * k + c * w, q[1], q[2] + c * k - s * w), q[3]); }); if (q) { const cam = (window as any).__qhd?.cam; if (cam) cam.yaw = q[3] + Math.PI; yaw = q[3] + Math.PI; this.g.crumbs = []; } } this.unpose(); const D = this.dark; if (D) { const b = D.t; D.t += dt; if (b < .42 && D.t >= .42) { D.f?.(); D.f = null; } if (D.t >= .62) { this.dark = null; this.g.ui.fade(false); } } return this.view(dt, yaw); }
  /** 主角走完以后：推石头、托举时位置由这里管 */
  lead(dt: number) { const a = this.g.leader; if (this.relay.leadPush(dt)) return; if (this.pushT > 0) { this.pushT = Math.max(0, this.pushT - dt); const T = this.g.actors.tangtuan; T.lockYaw = this.pushT > 0; T.pose = this.pushT > .2 ? 'push' : 'idle'; T.pushMoving = false; T.yaw = Math.atan2(STONE0[0] - T.pos.x, STONE0[1] - T.pos.z); } this.side.lead(a, dt); }
  drive(a: Actor, dt: number): boolean { return this.relay.drive(a, dt) || this.side.drive(a, dt); }
  /** 桥头挂绳扣的那根柱子原来是一整块橙色、没有木纹：换成倒了角、有木纹的木桩（大小和位置不变） */
  private post = false; private postT = 0;
  private dressPost(dt: number) {
    if (this.post || (this.postT -= dt) > 0) return; this.postT = 1; const q = this.g.scene.getObjectByName('VIS_post'); let m: THREE.Mesh | null = null; q?.traverse((o) => { if (!m && (o as THREE.Mesh).isMesh) m = o as THREE.Mesh; }); const M = m as THREE.Mesh | null; if (!M) return; this.post = true;
    for (const p of this.g.level.pickups) if (p.id === 'iron_hook') p.item.traverse((o) => { const h = o as THREE.Mesh, t = h.material as THREE.MeshStandardMaterial; if (h.isMesh && t?.isMeshStandardMaterial && !t.userData.ironed) { h.material = t.clone(); const u = h.material as THREE.MeshStandardMaterial; u.userData.ironed = true; u.color.setRGB(1.25, 1.3, 1.38); u.metalness = .35; u.roughness = .36; } }); // 铁钩原来黑得像橡皮棍，提亮成铁
    const near = this.g.scene.getObjectByName('FILM_bridge_post_near_L') as THREE.Mesh | undefined; if (!near?.isMesh) { this.post = false; return; } // 跟桥头那两根大桩用同一份木头
    M.geometry.computeBoundingBox(); near.geometry.computeBoundingBox(); const b = M.geometry.boundingBox!, s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3()), n = near.geometry.boundingBox!, ns = n.getSize(new THREE.Vector3()), nc = n.getCenter(new THREE.Vector3()), g = near.geometry.clone(); for (const k of ['position', 'normal', 'uv', 'color']) { const q = g.getAttribute(k) as THREE.BufferAttribute | undefined; if (!q) continue; const f = new Float32Array(q.count * q.itemSize); for (let i = 0; i < q.count; i++) for (let j = 0; j < q.itemSize; j++) f[i * q.itemSize + j] = q.getComponent(i, j); g.setAttribute(k, new THREE.BufferAttribute(f, q.itemSize)); } /* 原来是压缩过的整数，直接缩放会坏 */ g.translate(-nc.x, -nc.y, -nc.z); g.scale(s.x / ns.x, s.y / ns.y, s.z / ns.z); g.translate(c.x, c.y, c.z); M.geometry = g; M.material = near.material; M.receiveShadow = true;
  }
  update(dt: number, t: number) {
    this.dressPost(dt);
    const s = this.s, g = this.g, S = this.st, V = g.level.mechVis; this.idle += dt; if (this.busyT > 0) this.busyT = Math.max(0, this.busyT - dt);
    // 架子上那块石头：装好以前不在；没有正式模型时换灰盒的显隐
    const seat = s.weight === 4 || S < 0; if (V.weight) V.weight.visible = seat; else if (V.counterweight[0]) V.counterweight[0].visible = seat; if (V.weightRope && !(this.busyT > 0 && s.weight === 3)) V.weightRope.visible = seat;
    this.cone.visible = s.winch < 2; this.relay.update(dt); this.side.update(dt, t);
    if (S === 4 && !g.cinematic && !this.dark && !g.hud1.panelOpen) {
      if (s.winch === 0) { if (this.near(WINCH, 1.2) && g.active === 'tangtuan') g.ui.say('tangtuan', '嘿——卡住了，转不动！', 2, 'x1_winch'); if (g.observing && g.active === 'paipai' && this.near(WINCH, 3.2)) { s.winch = 1; this.progress(); this.save(); this.say('paipai', '看见了！齿轮里卡着一颗大松果。', 2.6); g.cinematic = { t: 0, dur: 2.3, from: new THREE.Vector3(-3.35, 3.25, -44.3), to: new THREE.Vector3(-3.6, 2.95, -44.9), look: new THREE.Vector3(CONE[0], CONE[1] - .05, CONE[2]) }; } }
      if (s.weight === 0 && this.near(RACK, 2.4)) g.ui.say('hanhan', '架子是空的，石头掉到哪了？', 2.2, 'x1_rack'); if (s.weight === 0 && this.near(STONE0, 3.2)) g.ui.say('paipai', '草地里那块，是不是它？', 2.2, 'x1_stone');
    }
    if (this.end && this.busyT <= 0) { this.end = false; g.finish(); }
    this.mark(dt);
  }
  /** 头顶的纸片标记：绞盘一个，配重石一个（跟着进度换地方）；笔记石也用它 */
  private mark(dt: number) {
    const s = this.s, S = this.st, g = this.g, cam = (window as any).__qhd?.camera?.position as THREE.Vector3 | undefined, on = g.chapter === 'ch1' && !g.cinematic && !(window as any).__qhdPanel && !this.side.open, [A, B] = this.marks; if (!cam) return;
    A.show = on && S === 4 && s.winch < 2; if (A.show) A.setPic(s.winch ? 'pinecone' : 'winch', pic(s.winch ? 'pinecone' : 'winch'), WINCH[0], 3.15, -46.9);
    const w = s.weight, at: [string, V3] | null = S === 6 && s.deer && !s.note ? ['note', [NOTE[0], 2.95, NOTE[1]]] : S !== 4 || w >= 3 ? null : w === 1 ? ['table', [TABLE[0], 2.95, TABLE[1]]] : w === 2 && !this.wood ? ['logs', [(ROUND[0] + SQUARE[0]) / 2, 3.0, (ROUND[1] + SQUARE[1]) / 2]] : ['weight', [STONE0[0], 2.75, STONE0[1]]]; B.show = on && !!at; if (at) B.setPic(at[0], pic(at[0]), ...at[1]); A.tick(dt, cam); B.tick(dt, cam);
  }
  /** 三个人一人抱一根木头 */
  private dipT = 0; private dips() { this.dipT = 1; }
  /** 圆木、方木都是合成一次画的，每步把位置抄过去 */
  private sticks() { const R = this.round, Q = this.square, z = this.g.leader.pos.z, on = this.g.chapter === 'ch1' && z < -16 && z > -72, w = this.dark ? 0 : this.wood; R.begin(); Q.begin(); if (w) this.g.squad.forEach((_, i) => { if (this.carry[i]) (w === 2 ? R : Q).put(this.carry[i]); }); else for (const l of this.relay.logs) if (l.m.visible) { R.put(l.m); R.shade(l.m, GY); } R.end(on); Q.end(on); }
  /** 动画之后：抱木头的手、托举的坐姿……摆之前先把骨头记下来，下一步开头放回去 */
  bones(dt: number, t: number) {
    const K = (a: Actor) => this.keepBones(a); this.relay.bones(dt, K); this.side.bones(dt, t, K);
    if (this.wood && !this.dark) this.g.squad.forEach((id, i) => { const a = this.g.actors[id], m = this.carry[i], r = a.root.position; if (!m) return; m.position.copy(a.pick?.bring ?? this.armful(a)); m.rotation.set(0, a.yaw, 0, 'YXZ'); if (a.model) { K(a); gripBar(a, m.position, .18, .120); } });
    this.sticks();
  }
  private armful(a: Actor) { const r = a.root.position; return new THREE.Vector3(r.x + Math.sin(a.yaw) * .34, r.y + a.def.height * .60, r.z + Math.cos(a.yaw) * .34); }
  private began = false;
  private kept = new Map<Actor, { b: THREE.Object3D[]; q: Float32Array; p: Float32Array; on: boolean }>();
  private keepBones(a: Actor) { let k = this.kept.get(a); if (!k || !k.b.length) { const b: THREE.Object3D[] = []; a.model?.traverse((o) => { if ((o as THREE.Bone).isBone) b.push(o); }); k = { b, q: new Float32Array(b.length * 4), p: new Float32Array(b.length * 3), on: false }; this.kept.set(a, k); } if (k.on) return; k.on = true; k.b.forEach((o, i) => { o.quaternion.toArray(k!.q, i * 4); o.position.toArray(k!.p, i * 3); }); }
  private unpose() { for (const k of this.kept.values()) { if (!k.on) continue; k.on = false; k.b.forEach((o, i) => { o.quaternion.fromArray(k.q, i * 4); o.position.fromArray(k.p, i * 3); }); } }

  // ---------- 固定镜头（滚木接力时） ----------
  private vk = 0; private vp = new THREE.Vector3(); private vl = new THREE.Vector3(); private own = false;
  private view(dt: number, yaw: number): number {
    const Q = (window as any).__qhd, c = Q?.cam as { yaw: number; pitch: number; dist: number } | undefined; if (!Q || !c) return yaw; const on = this.relay.on && this.relay.near && !this.g.cinematic && this.g.chapter === 'ch1';
    if (on) { const f = this.relay.focus(), hx = Math.sin(f.yaw), hz = Math.cos(f.yaw), p = new THREE.Vector3(f.x + hz * 5.1 + hx * .5, GY + 3.9, f.z - hx * 5.1 + hz * .5), l = new THREE.Vector3(f.x, GY + .72, f.z); /* 从左侧看：石头一直往画面左边走，拐弯时镜头跟着转 */ if (this.vk <= 0) { this.vp.copy(p); this.vl.copy(l); } const e = Math.min(1, dt * 3); this.vp.lerp(p, e); this.vl.lerp(l, e); c.yaw = Math.atan2(p.x - l.x, p.z - l.z); }
    this.vk = this.g.cinematic ? 0 : Math.max(0, Math.min(1, this.vk + (on ? dt * 1.6 : -dt * 1.8))); if (this.vk <= 0) { if (this.own) { this.own = false; delete Q.camOverride; } return on ? c.yaw : yaw; }
    const L = this.g.leader.pos; L.y += this.g.leader.def.height * .85; const cp = Math.cos(c.pitch), F = new THREE.Vector3(L.x + Math.sin(c.yaw) * cp * c.dist, L.y + Math.sin(c.pitch) * c.dist, L.z + Math.cos(c.yaw) * cp * c.dist), k = this.vk * this.vk * (3 - 2 * this.vk); F.lerp(this.vp, k); L.lerp(this.vl, k); this.own = true; Q.camOverride = { pos: [F.x, F.y, F.z], look: [L.x, L.y, L.z] }; return c.yaw;
  }
}
