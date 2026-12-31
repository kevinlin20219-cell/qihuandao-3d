// 第七章支线（用户 2026-12-27 12:37 定，全按推荐；设计见项目文档《第七章支线设计 v0.1》）：天亮以后才能做。
// 四座岛各一块岛之碎片（ch7_side_isles.ts）→ 八叶投影灯 → 树冠观景台（ch7_crown.ts）。这里管：碎片、小云的感应、投影灯、谁和谁搭档。
// 主线里只看得见碎片在闪，没有人说话。不做、做一半退出都行；从头再玩，拿过的不会丢。
import * as THREE from 'three';
import type { CharId } from '../data/characters';
import { pic, type Task } from '../ui2/ui2';
import { phrases } from '../ui2/chapter_ui';
import type { Ch7Art } from './ch7_art';
import type { Ch7Play } from './chapter7_play';
import { Crown } from './ch7_crown';
import { PICS } from './ch7_hud';
import { ALL, BED, HOUSE, PIT, roomsAt, SLIDE, TREE, type XZ } from './ch7_layout';
import { Pour, Shade, Star, Turn } from './ch7_side_isles';
import type { Step } from './ch7_state';
import { carry } from './ch3_pose';

const FOUR: CharId[] = ['tangtuan', 'paipai', 'hanhan', 'jiaxun'];
/** 一道题。at = 走到哪里按 E 开始 */
export interface Quest {
  id: number; at: XZ; team: [CharId, CharId]; stand: [XZ, XZ]; /** 开始时镜头朝哪边 */ yaw?: number; name: string; go: string; /** 碎片在哪里闪 */ shard: [number, number, number];
  enter(): void; leave(): void; away(): boolean; restore(): void; setup(): void; skin(A: Ch7Art): void; show(on: boolean): void;
  e(): boolean; q?(): boolean; key?(): boolean; update(dt: number, t: number): void; anim(dt: number, t: number): void; late?(): void;
  step(): Step; target(st: Step): XZ | null; task(st: Step): Task; keys(k: [string, string][]): void; help(st: Step): void; locked?(): boolean;
}
/** 投影灯的八张图案：谁的、画的是什么、他在光里说什么 */
const SLIDES: [CharId, string, string][] = [['tangtuan', 'c7hook', '是我的钩绳！'], ['paipai', 'c7glass', '放大镜照得好大呀！'], ['hanhan', 'c7flag', '大家看，小旗在这里！'], ['youyou', 'c7boat', '小船开到天上去了！'], ['beibei', 'c7note', '听，石琴在响。'], ['oudi', 'c7ball', '好大的足球！我来踢！'], ['jiaxun', 'c7game', '我的掌机变成星星啦！'], ['jiashuo', 'c7gear', '小小检修员，上班啦！']];

/** 画在天上时：深颜色换成同色系的亮颜色（黑底叠加，深色会看不见） */
const bright = (h: string) => { const v = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)), m = Math.max(...v), k = m < 205 ? 205 / Math.max(m, 40) : 1; if (m < 70) return '#3568b4'; return '#' + v.map((x) => Math.round(Math.min(255, x * k * 0.72 + (k > 1 ? 62 : 12))).toString(16).padStart(2, '0')).join(''); };
/** 做到一半先离开，每个人说法不一样 */
const LATER: Record<CharId, string> = { hanhan: '我们先去别处看看。', tangtuan: '走，先去别处逛逛。', paipai: '等一会儿，我再来看。', youyou: '先走一走，等下再来。', beibei: '嘘，等一会儿再来。', oudi: '走，先去那边玩！', jiaxun: '记住这里，等下再来。', jiashuo: '我等下还要来！' };

export class Side7 {
  quests: Quest[]; on: Quest | null = null; crown: Crown; private gem = new THREE.Group(); private tw: THREE.Sprite[] = []; /** 天亮以后，每块碎片上面立一道光柱，远远就看得见 */ private beams: THREE.Mesh[] = []; private gemT = -1; private gemA = new THREE.Vector3(); private ready = false; mark: THREE.Mesh; markAt: XZ | null = null;
  /** 投影灯：开着没有、第几张图案 */ light = false; slide = 0; lampG = new THREE.Group(); private hold = 0; private hand = new THREE.Vector3(); private spot: THREE.Mesh; private skyP: THREE.Mesh; private cone: THREE.Mesh; private maps: THREE.CanvasTexture[] = []; private lk = 0; private act: { id: CharId; t: number; at: XZ } | null = null; private dir = 0;
  /** 小云往哪边看：k 0…1，yaw 朝向 */ sense = { k: 0, yaw: 0 };
  constructor(public P: Ch7Play) {
    const cg = P.track(new THREE.OctahedronGeometry(0.2, 0)), cm = P.track(new THREE.MeshStandardMaterial({ color: 0x9ff0e0, emissive: 0x35d0c0, emissiveIntensity: 1.1, roughness: 0.25, metalness: 0.1, flatShading: true })); // 和第三、四、六章同一块水晶
    { const a = new THREE.Mesh(cg, cm), b = new THREE.Mesh(cg, cm), r = new THREE.Mesh(P.track(new THREE.TorusGeometry(0.36, 0.018, 6, 36)), P.glow(0xbffff0, 0.55)); a.scale.set(0.8, 1.45, 0.42); b.scale.set(0.4, 0.75, 0.24); b.position.set(0.17, -0.1, 0.04); b.rotation.z = -0.5; r.rotation.x = Math.PI / 2; r.position.y = -0.34; this.gem.add(a, b, r); this.gem.visible = false; this.gem.name = 'ch7_gem'; P.root.add(this.gem); }
    this.quests = [new Pour(this), new Turn(this), new Star(this), new Shade(this)];
    // 主线里也看得见的一闪一闪
    const st = P.tex((c) => { c.translate(64, 64); const g = c.createRadialGradient(0, 0, 0, 0, 0, 30); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(170,255,238,.75)'); g.addColorStop(1, 'rgba(120,240,220,0)'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, 30, 0, 7); c.fill(); c.fillStyle = 'rgba(214,255,247,.95)'; for (let k = 0; k < 2; k++) { c.rotate(Math.PI / 2); c.beginPath(); c.moveTo(-62, 0); c.quadraticCurveTo(0, 0, 0, -9); c.quadraticCurveTo(0, 0, 62, 0); c.quadraticCurveTo(0, 0, 0, 9); c.quadraticCurveTo(0, 0, -62, 0); c.fill(); } }, 128, 128);
    const bm = P.track(new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.28, 0.62), map: P.tex((c) => { const g = c.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, '#000'); g.addColorStop(0.45, '#8a8a8a'); g.addColorStop(1, '#fff'); c.fillStyle = g; c.fillRect(0, 0, 8, 128); }, 8, 128), transparent: true, opacity: 0.95, depthWrite: false, fog: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    for (const q of this.quests) { const o = new THREE.Sprite(P.track(new THREE.SpriteMaterial({ map: st, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }))); o.position.set(...q.shard); o.renderOrder = 7; P.group('sky').add(o); this.tw.push(o); const b = P.mesh(new THREE.CylinderGeometry(0.62, 0.34, 12, 18, 1, true).translate(0, 6, 0), P.track(bm.clone()), q.shard[0], q.shard[1] - 0.4, q.shard[2], P.group('sky')); b.renderOrder = 6; b.visible = false; this.beams.push(b); }
    { const g = new THREE.RingGeometry(0.40, 0.50, 36); g.rotateX(-Math.PI / 2); this.mark = P.mesh(g, P.glow(0xffc23a, 0.9), 0, 0, 0, P.root); this.mark.visible = false; this.mark.renderOrder = 4; }
    // 投影灯：手里的灯、地上的图案、云上的图案、一道光
    P.box(0, 0.19, 0, 0.3, 0.26, 0.24, 0xc98f3e, 0, this.lampG); this.lampG.visible = false; P.root.add(this.lampG); const add = (o: number, glow = false) => P.track(new THREE.MeshBasicMaterial({ transparent: true, opacity: o, depthWrite: false, blending: glow ? THREE.AdditiveBlending : THREE.NormalBlending, fog: false, side: THREE.DoubleSide }));
    this.maps = SLIDES.map(([, n]) => this.slideTex(n)); this.lights = SLIDES.map(([, n]) => this.lightTex(n)); { const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); this.spot = P.mesh(g, add(0), 0, 0, 0, P.root); } this.skyP = P.mesh(new THREE.PlaneGeometry(1, 1), add(0, true), 0, 0, 0, P.root); { const g = new THREE.CylinderGeometry(0.05, 1, 1, 20, 1, true); g.rotateX(-Math.PI / 2); g.translate(0, 0, 0.5); this.cone = P.mesh(g, add(0, true), 0, 0, 0, P.root); const m = this.cone.material as THREE.MeshBasicMaterial; m.color.setHex(0xffd890); m.map = P.tex((c) => { const q = c.createLinearGradient(0, 0, 0, 64); q.addColorStop(0, '#fff'); q.addColorStop(0.35, '#999'); q.addColorStop(1, '#000'); c.fillStyle = q; c.fillRect(0, 0, 8, 64); }, 8, 64); }
    for (const o of [this.spot, this.skyP, this.cone]) { o.visible = false; o.frustumCulled = false; o.renderOrder = 6; }
    this.crown = new Crown(this);
  }
  /** 一张幻灯片：中间是图案，边上化开 */
  private slideTex(n: string) {
    return this.P.tex((c, t) => { const im = new Image(); im.onload = () => { const g = c.createRadialGradient(128, 128, 20, 128, 128, 126); g.addColorStop(0, 'rgba(255,236,180,.62)'); g.addColorStop(0.66, 'rgba(255,214,132,.42)'); g.addColorStop(0.80, 'rgba(255,206,112,.62)'); g.addColorStop(1, 'rgba(255,190,90,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256); c.shadowColor = 'rgba(255,250,225,1)'; c.shadowBlur = 9; for (let k = 0; k < 3; k++) c.drawImage(im, 44, 58, 168, 140); c.shadowBlur = 0; t.needsUpdate = true; }; im.src = 'data:image/svg+xml;utf8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="336" height="280" viewBox="0 0 48 40">${PICS[n]}</svg>`); }, 256, 256);
  }
  private lights: THREE.CanvasTexture[] = [];
  /** 天上的图案是一团光，不是贴纸：黑底叠加，图案自己发亮，外面一圈淡淡的光晕 */
  private lightTex(n: string) {
    return this.P.tex((c, t) => { const im = new Image(); im.onload = () => { c.fillStyle = '#000'; c.fillRect(0, 0, 256, 256); const g = c.createRadialGradient(128, 128, 10, 128, 128, 127); g.addColorStop(0, 'rgba(255,214,140,.30)'); g.addColorStop(0.55, 'rgba(255,196,112,.20)'); g.addColorStop(0.76, 'rgba(255,190,104,.26)'); g.addColorStop(0.84, 'rgba(255,206,130,.42)'); g.addColorStop(0.90, 'rgba(255,186,100,.16)'); g.addColorStop(1, 'rgba(255,170,80,0)'); c.fillStyle = g; c.fillRect(0, 0, 256, 256); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.45; c.filter = 'brightness(1.2) blur(8px)'; c.drawImage(im, 40, 54, 176, 147); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.filter = 'brightness(1) saturate(1.9)'; c.drawImage(im, 40, 54, 176, 147); c.filter = 'none'; c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; t.needsUpdate = true; }; im.src = 'data:image/svg+xml;utf8,' + encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="336" height="280" viewBox="0 0 48 40">${PICS[n].replace(/#([0-9a-f]{6})/gi, (_, h) => bright(h))}</svg>`); }, 256, 256);
  }
  get slides() { return this.lights; }
  get s() { return this.P.s.side; }
  /** 天亮、片尾看完以后，支线才开 */
  get open() { return this.P.s.stage === 'done' && this.P.s.over; }
  get tour() { return this.P.dawn.tour; }
  /** 结算页上那一句：支线还剩什么没做；全做完了就是空的 */
  left(): string { const n = 4 - this.s.shards.length; return n > 0 ? `天上的四座岛，还藏着 ${n} 块碎片。` : !this.s.up ? '四块碎片都齐了，去看看树根下面。' : !this.s.lit ? '树顶上的灯，还没有点亮。' : ''; }
  /** 看完结算页：告诉孩子支线开了，往哪里去 */
  invite() { const P = this.P; if (this.tour || !this.left()) return; P.g.ui.toast('支线任务已开启，继续逛逛吧！', 5); if (this.s.shards.length < 4) P.talk([['oudi', '看，天上的岛还有光在闪！', 2.4], ['hanhan', '大树回家了，我们继续逛逛吧！', 2.6]]); }
  /** 这一帧归支线管：在做题，或者在观景台上 */
  get busy() { return !!this.on || this.crown.up || this.crown.end.on; }
  /** 正在齿轮小屋里面看影子：外面的岛都看不见，不用画 */
  get indoor() { const P = this.P; return this.on?.id === 3 && !P.g.cinematic && P.local(P.g.actors.jiashuo).x > 200; }
  skin(A: Ch7Art) { A.skin(this.lampG, [['v_lamp', 'solid']]); for (const q of this.quests) q.skin(A); this.crown.skin(A); }
  restore() { this.round(0); this.on = null; this.light = false; this.lk = 0; this.act = null; this.gemT = -1; this.gem.visible = false; if (this.open) this.setup(); for (const q of this.quests) q.restore(); this.crown.restore(); }
  /** 支线的桌子、把手这些，天亮以后才摆出来 */
  private setup() { if (this.ready) return; this.ready = true; for (const q of this.quests) q.setup(); }
  /** 站在哪道题旁边 */
  near(): Quest | null { if (!this.tour || this.on) return null; return this.quests.find((q) => !this.s.shards.includes(q.id) && this.P.dist(q.at) < 2.6) ?? null; }
  /** 离得最近的、还没拿到的碎片 */
  nearest(): Quest | null { let b: Quest | null = null, d = 1e9; for (const q of this.quests) if (!this.s.shards.includes(q.id)) { const k = this.P.dist(q.at); if (k < d) { d = k; b = q; } } return b; }
  start(q: Quest) {
    const P = this.P; if (this.light) this.toggle(); P.g.ui.clearLines(); P.g.ui.fade(true); P.play([[0.5, () => { this.on = q; P.clearPosts(); for (const id of ALL) if (!q.team.includes(id) && P.dist(q.at, P.g.actors[id]) < 9) P.gather([id]); q.team.forEach((id, i) => P.place(id, q.stand[i], (q.yaw ?? 0) + Math.PI)); P.setSquad(q.team.slice(), q.team[0]); P.resetCam(q.yaw ?? 0); P.progress(); q.enter(); P.g.ui.fade(false); }]]);
  }
  /** 从小孔往里、往外看时的圆边；r = 圆有多大 */
  private veil: HTMLElement | null = null;
  round(r: number) { if (!r) { this.veil?.remove(); this.veil = null; return; } if (this.veil) return; const d = (this.veil = document.createElement('div')); d.className = 'ch7round'; d.style.cssText = `position:fixed;inset:0;pointer-events:none;z-index:1;background:radial-gradient(circle at 50% 50%,transparent 0 ${r}vmin,rgba(34,24,16,.6) ${r + 1.4}vmin,#1d140d ${r + 5}vmin)`; document.body.appendChild(d); }
  /** 离开一道题：做到哪里都记着。fin = 做完了 */
  quit(fin = false) {
    const P = this.P, q = this.on; if (!q) return; this.on = null; P.bar(null); q.leave(); P.clearPosts(); P.progress(); P.save(); const me = P.g.active, L = [me, ...q.team, ...FOUR].filter((id, i, a) => a.indexOf(id) === i).slice(0, 4); this.around(L, me); P.setSquad(L, me); if (!fin) P.now(P.g.active, LATER[P.g.active], 2);
  }
  /** 离得远的伙伴站到主角旁边来 */
  around(L: CharId[], me: CharId) { const P = this.P, p = P.local(P.g.actors[me]); let k = 0; for (const id of L) { if (id === me || P.dist([p.x, p.z], P.g.actors[id]) < 9) continue; for (; k < 24; k++) { const a = k * 0.8 + 2.6, r = 1.3 + (k >> 3) * 0.5, x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r; if (roomsAt(x, z, -0.4).length) { P.place(id, [x, z], a + Math.PI); k++; break; } } } }
  /** 碎片飞出来，拿到手 */
  got(q: Quest, from: THREE.Vector3, after: () => void) {
    const P = this.P, s = this.s; this.gemA.copy(from); this.gemT = 0; P.snd.glow(); P.play([[0.7, () => { P.g.leader.pickUp(this.gem); this.gemT = -1; this.gem.visible = false; }], [2.1, () => { if (!s.shards.includes(q.id)) s.shards.push(q.id); P.save(); P.progress(); P.snd.good(); P.g.ui.toast(`岛之碎片：找到 ${s.shards.length} 块，一共 4 块`, 3); after(); }], [3.2, () => { this.quit(true); if (s.shards.length === 4) { P.then('beibei', '四块都齐了，大树在叫我们。', 2.4); P.then('oudi', '树根那边亮了！滑下去看看！', 2.4); } }]]);
  }
  // ---- 投影灯 ----
  toggle() { const P = this.P; this.light = !this.light; P.snd.tick(); this.act = null; if (this.light) { P.look7.set('night'); P.snd.glow(); this.aim(); this.call(); } else P.look7.set('gold'); }
  /** 云上的图案放在背着大树的那一边，天空最空 */
  private aim() {
    const P = this.P, p = P.local(), c = P.sh.place === 'sky' ? TREE : PIT, d = (this.dir = Math.atan2(p.x - c[0], p.z - c[1])), x = Math.sin(d), z = Math.cos(d), sky = P.sh.place === 'sky' || this.crown.up; this.high = sky ? 25 : 37; const k = Math.hypot(p.x - x * 3.9 - BED[0], p.z - z * 3.9 - BED[1]) < 3 ? -1.9 : 1; // 别让苗床里的小苗挡在镜头前 P.g.leader.faceTo(P.W(p.x + x * 3, p.z + z * 3));
    P.shot([p.x - x * 3.6 + z * 0.9 * k, p.y + 1.15, p.z - z * 3.6 - x * 0.9 * k], [p.x - x * 4.2 + z * 1.1 * k, p.y + 0.95, p.z - z * 4.2 - x * 1.1 * k], [p.x + x * 9, p.y + (sky ? 4.1 : 6), p.z + z * 9], 2.8); // 镜头抬起来，看得见云上的图案
  }
  private high = 19;
  next() { this.slide = (this.slide + 1) % 8; this.P.snd.leaf(this.slide); this.aim(); this.call(); }
  /** 谁的图案，谁就跑到光里来 */
  private call() { const P = this.P, [id, , say] = SLIDES[this.slide], y = P.g.leader.yaw, p = P.local(); let at: XZ = [p.x + Math.sin(y) * 2.4, p.z + Math.cos(y) * 2.4]; if (!roomsAt(at[0], at[1], -0.5).length) at = [p.x, p.z]; if (this.act) this.P.unpost(this.act.id); this.act = { id, t: 0, at }; if (id !== P.g.active) { if (P.dist([p.x, p.z], P.g.actors[id]) > 9) this.around([id], P.g.active); P.post(id, { at, pose: 'cheer', look: [p.x, p.z] }); } P.g.ui.clearLines(); P.now(id, say, 2); }
  /** 按 E：先看有没有要做的事 */
  e() {
    const P = this.P; if (!this.open) return false; if (this.on) return this.on.e(); if (this.crown.up) return this.crown.e(); const q = this.near(); if (q) { this.start(q); return true; } if (!this.tour && this.crown.door()) { this.crown.go(); return true; } if (this.light && !this.byThing()) { this.next(); return true; } void P; return false;
  }
  /** 身边有别的 E 可以按（滑下去、看石头、拍照） */
  private byThing() { return this.P.dawn.near() !== null; }
  q() { if (!this.open) return false; if (this.on) return this.on.q?.() ?? false; if (this.crown.up && !this.crown.free()) return true; if (!this.s.lamp) return false; this.toggle(); return true; }
  key() { return this.on?.key?.() ?? false; }
  locked() { return !!this.on?.locked?.() || this.crown.locked(); }
  step(): Step { return this.on ? this.on.step() : this.crown.up ? this.crown.step() : this.tour ? (this.s.shards.length < 4 ? 'v_find' : 'v_down') : this.s.shards.length === 4 && !this.s.up ? 'v_arch' : 'd_free'; }
  target(st: Step): XZ | null { return this.on ? this.on.target(st) : this.crown.up ? this.crown.target(st) : st === 'v_find' ? this.nearest()?.at ?? null : st === 'v_arch' ? this.crown.gate : st === 'v_down' ? SLIDE : null; }
  help(st: Step) { this.on?.help(st); }
  task(st: Step): Task | null {
    if (this.on) return this.on.task(st); if (this.crown.up) return this.crown.task(st); const P = this.P, n = this.s.shards.length, q = this.near(); if (q) return { title: q.name, tip: `${q.go}，按 [E]`, n: [n, 4, '碎片'] };
    if (st === 'v_find' && P.dawn.near() !== 'slide') return { title: '支线任务：岛上有光', tip: '走到光柱下面看看', n: [n, 4, '碎片'] }; if (st === 'v_arch' || (!this.tour && n === 4 && this.crown.door())) return { title: '支线任务：树根下面亮了', tip: this.crown.door() ? '走进树洞，按 [E]' : '走到大树的亮洞前面' }; if (!this.tour && n < 4) return { title: '支线任务：天上还有光', tip: P.dawn.near() === 'tree' ? '爬上大树看看，按 [E]' : '走到大树旁边，爬上去', n: [n, 4, '碎片'] }; return null;
  }
  keys(k: [string, string][]) { if (!this.open) return; const drop = (...w: string[]) => { for (let i = k.length - 1; i >= 0; i--) if (w.includes(k[i][1])) k.splice(i, 1); }; if (this.crown.locked()) drop('换人'); if (this.on?.id === 3) drop('跑', '跳', ...(this.P.g.active === 'jiaxun' ? ['走'] : [])); if (this.on) { this.on.keys(k); return; } if (this.crown.up) this.crown.keys(k); else { const q = this.near(); if (q) k.push(['E', q.go]); else if (!this.tour && this.crown.door()) k.push(['E', '走进树洞']); } if (this.s.lamp && (!this.crown.up || this.crown.free())) { if (this.light && !k.some(([a]) => a === 'E')) k.push(['E', '换图案']); k.push(['Q', this.light ? '收起灯' : '开投影灯']); } }
  private cosy = false;
  update(dt: number, t: number) {
    const P = this.P; if (!this.open) return; if (this.tour && !this.on && !P.busy && !P.g.ui.busy()) { const p = P.local(), inn = Math.abs(p.x - HOUSE[0]) < 1.3 && Math.abs(p.z - HOUSE[1]) < 1.1; if (inn && !this.cosy) P.now('youyou', '小温室里面，好暖和呀！', 2); this.cosy = inn; } if (this.on) { if (!P.busy && !P.panelOpen && this.on.away()) this.quit(); else this.on.update(dt, t); } else if (this.crown.up || this.crown.end.on) this.crown.update(dt);
    if (this.act) { this.act.t += dt; if (this.act.id === P.g.active && this.act.t < 1.6 && !P.running) P.g.actors[this.act.id].pose = 'cheer'; if (this.act.t > 5) { P.unpost(this.act.id); this.act = null; } }
  }
  late() { this.on?.late?.(); this.crown.late(); }
  anim(dt: number, t: number) {
    const P = this.P, s = this.s, st = P.s.stage, vis = P.sh.place === 'sky' && st !== 'walk'; this.tw.forEach((o, i) => { const on = vis && !s.shards.includes(i) && !(this.on && this.on.id === i); o.visible = on; const b = this.beams[i]; b.visible = on && this.open && this.tour && !this.on; if (b.visible) { b.scale.set(1 + Math.sin(t * 2 + i) * 0.12, 1, 1 + Math.sin(t * 2 + i) * 0.12); (b.material as THREE.MeshBasicMaterial).opacity = 0.95 * P.beamK([b.position.x, b.position.z]); } if (!on) return; const c = (t * 0.45 + i * 0.27) % 1, k = Math.max(0, Math.sin(Math.min(1, c / 0.34) * Math.PI)); o.scale.setScalar((0.12 + 0.62 * k) * (b.visible ? 1.7 : 1)); o.material.opacity = 0.2 + 0.8 * k; o.material.rotation = t * 0.3 + i; });
    for (const q of this.quests) { q.show(this.open && P.sh.place === 'sky'); if (this.open) q.anim(dt, t); } this.crown.anim(dt, t);
    // 碎片飞出来，绕一圈，飞到主角手边
    if (this.gemT >= 0) { this.gemT += dt; const u = Math.min(1, this.gemT / 2.1), a = P.local().add(new THREE.Vector3(0, P.g.leader.def.height * 0.75, 0)), up = Math.min(1, u * 2.2), go = Math.max(0, (u - 0.55) / 0.45), e = go * go * (3 - 2 * go); this.gem.visible = u < 1; this.gem.position.copy(this.gemA); this.gem.position.y += (1 - (1 - up) ** 2) * 0.8; this.gem.position.lerp(a, e); this.gem.rotation.y = this.gemT * 3; this.gem.scale.setScalar((0.35 + 0.65 * up) * (1 - e * 0.6)); if (u >= 1) this.gemT = -1; }
    // 小云的感应
    { const q = this.open && this.tour && !this.on ? this.nearest() : null, d = q ? P.dist(q.at, P.g.actors.paipai) : 99, on = d < 15; if (q && on) { const p = P.local(P.g.actors.paipai); this.sense.yaw = Math.atan2(q.at[0] - p.x, q.at[1] - p.z); } this.sense.k += ((on ? 1 : 0) - this.sense.k) * Math.min(1, dt * 3); }
    // 脚下的亮圈：现在该去哪
    const at = this.on || this.crown.up ? this.markAt : null; this.mark.visible = !!at && !P.busy; if (at) { this.mark.position.set(at[0], (this.crown.up ? this.crown.y : 0) + 0.07, at[1]); this.mark.scale.setScalar(1 + Math.sin(t * 4) * 0.07); }
    this.lampLook(dt, t);
  }
  /** 灯提在主角右手里，照出地上和云上的图案 */
  private lampLook(dt: number, t: number) {
    const P = this.P, on = this.light && this.open, a = P.g.leader; this.lk += ((on ? 1 : 0) - this.lk) * Math.min(1, dt * 2.2); const vis = this.lk > 0.02 && !this.crown.show_; this.hold += ((on ? 1 : 0) - this.hold) * Math.min(1, dt * 7); const inHand = this.hold > 0.03 && !this.crown.show_ && !P.gone.has(a.def.id);
    for (const o of [this.spot, this.skyP, this.cone]) o.visible = vis; if (this.crown.lampOn) return; this.lampG.visible = inHand; if (!vis && !inHand) return; const p = P.local(), y = a.yaw, m = this.maps[this.slide], fy = p.y - 0.05; for (const o of [this.spot, this.skyP]) { const mt = o.material as THREE.MeshBasicMaterial, m = (o === this.skyP ? this.lights : this.maps)[this.slide]; if (mt.map !== m) { mt.map = m; mt.needsUpdate = true; } }
    if (inHand) { P.keepPose(a.def.id); if (a.model && carry(a, this.hold, Math.sin(t * 1.6) * 0.4, this.hand)) { P.root.worldToLocal(this.lampG.position.copy(this.hand)); } else this.lampG.position.set(p.x - Math.cos(y) * 0.25, p.y + 0.75, p.z + Math.sin(y) * 0.25); this.lampG.position.y -= 0.5 * 0.52; this.lampG.rotation.set(0, y - Math.PI / 2, 0); this.lampG.scale.setScalar(0.52); }
    const f = 2.4, sx = p.x + Math.sin(y) * f, sz = p.z + Math.cos(y) * f, fl = 0.94 + Math.sin(t * 7) * 0.03; this.spot.position.set(sx, fy + 0.07, sz); this.spot.rotation.y = (P.cam?.yaw ?? 0); this.spot.scale.setScalar(2.3); (this.spot.material as THREE.MeshBasicMaterial).opacity = this.lk * 0.85 * fl;
    const L = this.lampG.position, dx = sx - L.x, dy = fy - L.y, dz = sz - L.z, len = Math.hypot(dx, dy, dz); this.cone.position.copy(L).setY(L.y + 0.1); this.cone.rotation.set(-Math.asin(dy / len), Math.atan2(dx, dz), 0, 'YXZ'); this.cone.scale.set(0.85, 0.85, len); (this.cone.material as THREE.MeshBasicMaterial).opacity = this.lk * 0.16;
    const R = 64; this.skyP.position.set(p.x + Math.sin(this.dir) * R, p.y + this.high, p.z + Math.cos(this.dir) * R); this.skyP.rotation.set(0.32, this.dir + Math.PI, 0, 'YXZ'); this.skyP.scale.setScalar(30 * (1 + Math.sin(t * 0.8) * 0.012)); (this.skyP.material as THREE.MeshBasicMaterial).opacity = this.lk * fl;
  }
  /** 笔记第三页：大树的礼物 */
  html() {
    const s = this.s, n = s.shards, row = (p: string, name: string, got: number, all: number, tip: string) => `<div class="col">${pic(p)}<div><b>${name}</b><span class="pp2" role="img" aria-label="${got}/${all}">${Array.from({ length: all }, (_, i) => `<i class="${i < got ? 'on' : ''}"></i>`).join('')}</span><div>${phrases(tip)}</div></div></div>`;
    const leaf = `<svg viewBox="0 0 300 92" style="height:calc(92px*var(--u))">${[0, 1, 2, 3].map((i) => { const on = n.includes(i), up = i % 2 ? 1 : -1, x = i < 2 ? 0 : 1; return `<path d="${x ? `M150 46L150 ${46 + up * 38}Q206 ${46 + up * 36} 250 46z` : `M150 46L150 ${46 + up * 38}Q92 ${46 + up * 36} 50 46z`}" fill="${on ? ['#8fdbe6', '#5cc3d6', '#b8ecf0', '#7ed0de'][i] : '#eef0e4'}" stroke="${on ? '#2f9fc0' : '#c9cfb8'}" stroke-width="3" stroke-linejoin="round" ${on ? '' : 'stroke-dasharray="5 6"'}/>`; }).join('')}<path d="M34 46H262" stroke="${n.length === 4 ? '#2f9fc0' : '#c9cfb8'}" stroke-width="4" stroke-linecap="round"/></svg>`;
    return `<div class="fig">${leaf}</div>` + row('gem', '岛之碎片', n.length, 4, !this.open ? '天亮以后，再去天上找。' : n.length === 4 ? '四块拼成一片叶子啦！' : `${this.quests.filter((q) => !n.includes(q.id)).map((q) => ['小温室', '雪地水车', '樱花石琴', '齿轮小门'][q.id]).join('、')}，还有光在闪。`)
      + row('c7lamp', '八叶投影灯', s.lamp ? 1 : 0, 1, s.lamp ? '没事的时候按 Q，天就变黑。' : '齿轮小门那边有一盏灯。') + row('c7tree', '树顶的望远孔', s.eyes.length, 6, s.eyes.length === 6 ? '走过的地方，都看过啦！' : n.length === 4 ? '走进大树的亮洞，就能上去。' : '集齐四块碎片，才能上去。');
  }
}
