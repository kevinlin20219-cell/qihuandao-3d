// 第七章支线的四道题，每题两个主线里没搭过档的人：四勺水（涵涵、佑佑）、转水车（汤团、北北）、花瓣下的地图（欧弟、派派）、影子一样大（甲寻、甲溯）。
// 答错不惩罚；做到哪里都存着；三级提示在 ch7_hints.ts。题目的答案用 tests/ch7_side_check.py 核对过。
import { noMirror } from '../light_pass';
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import type { Ch7Art } from './ch7_art';
import { HARP, ISLE, PULSE, SAKURA, WHEEL, ROPE, type XZ } from './ch7_layout';
import type { Quest, Side7 } from './ch7_side';
import type { Step } from './ch7_state';
import { carry } from './ch3_pose';

const any = (x: unknown) => x as any, V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const CN = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九'];
/** 四道题共用的：东西放在一组里，天亮以后才显示、才挡路 */
abstract class Base {
  g = new THREE.Group(); protected boxes: [number, number, number, number, number, number, number][] = []; protected cols: RAPIER.Collider[] = [];
  constructor(protected S: Side7) { this.g.visible = false; S.P.group('sky').add(this.g); }
  get P() { return this.S.P; }
  get s() { return this.S.s; }
  abstract id: number;
  get fin() { return this.s.shards.includes(this.id); }
  setup() { for (const b of this.boxes) this.cols.push(this.P.col(...b)); }
  show(on: boolean) { this.g.visible = on; }
  sub(x: number, y: number, z: number, ry = 0, to: THREE.Object3D = this.g) { const o = new THREE.Group(); o.position.set(x, y, z); o.rotation.y = ry; to.add(o); return o; }
  leave() { this.S.markAt = null; }
}

// ============ 一、四勺水 ============
export const JUG = { A: 5, B: 3, WANT: 4 };
type JugMove = 'fa' | 'fb' | 'ab' | 'ba' | 'ea' | 'eb';
export const pourTo = (a: number, b: number, m: JugMove): [number, number] => { const p = Math.min(a, JUG.B - b), q = Math.min(b, JUG.A - a); return m === 'fa' ? [JUG.A, b] : m === 'fb' ? [a, JUG.B] : m === 'ab' ? [a - p, b + p] : m === 'ba' ? [a + q, b - q] : m === 'ea' ? [0, b] : [a, 0]; };
/** 从现在的样子出发，最快量出四勺的下一步 */
export function bestPour(a: number, b: number): JugMove | null {
  if (a === JUG.WANT) return null; const Q: [number, number, JugMove | null][] = [[a, b, null]], seen = new Set([a * 10 + b]); while (Q.length) { const [x, y, f] = Q.shift()!; for (const m of ['ab', 'ba', 'fa', 'fb', 'ea', 'eb'] as JugMove[]) { const [u, v] = pourTo(x, y, m), k = u * 10 + v; if (seen.has(k)) continue; seen.add(k); if (u === JUG.WANT) return f ?? m; Q.push([u, v, f ?? m]); } } return null;
}
const MOVES: [JugMove, string][] = [['fa', '大壶装满'], ['fb', '小壶装满'], ['ab', '大壶倒进小壶'], ['ba', '小壶倒进大壶'], ['ea', '倒空大壶'], ['eb', '倒空小壶']];
export class Pour extends Base implements Quest {
  id = 0; at: XZ = [-22.6, -7.6]; team: [CharId, CharId] = ['hanhan', 'youyou']; stand: [XZ, XZ] = [[-22.1, -7.3], [-23.2, -7.2]]; name = '一盆没开的花'; go = '看看花盆'; shard: [number, number, number] = [-22.6, 1.62, -8.72];
  private water: THREE.Mesh[] = []; private lv = [0, 0]; private bud: THREE.Group; private bloom: THREE.Group; private open_ = 0; private shake = 0; private say = ''; private mark: JugMove | null = null; private tier = 0; private win = false;
  constructor(S: Side7) {
    super(S); const P = this.P; this.g.position.set(-22.6, 0, -8.6); this.boxes = [[-22.75, 0.6, -8.6, 2, 1.2, 0.8, 0]]; const t = this.sub(0, 0, 0); P.box(0, 0.4, 0, 1.5, 0.78, 0.8, 0x9a7650, 0, t);
    const pot = this.sub(0, 0.8, -0.12); P.box(0, 0.12, 0, 0.3, 0.22, 0.3, 0xc8693a, 0, pot); this.bud = this.sub(0, 0.56, 0, 0, pot); P.mesh(new THREE.SphereGeometry(0.1, 10, 8), P.std(0xc78ad8), 0, 0.12, 0, this.bud); this.bloom = this.sub(0, 0.56, 0, 0, pot); P.mesh(new THREE.ConeGeometry(0.28, 0.12, 8), P.std(0xe6a4f0), 0, 0.06, 0, this.bloom);
    // 两把玻璃壶：一样粗，一高一矮；里面的水就是现在的勺数
    const glass = P.track(new THREE.MeshStandardMaterial({ color: 0xd8f2f4, transparent: true, opacity: 0.32, roughness: 0.08, metalness: 0, depthWrite: false, side: THREE.DoubleSide })), rim = P.std(0xe9f7f5), wt = P.track(new THREE.MeshStandardMaterial({ color: 0x3fa6d8, emissive: 0x1c6f9c, emissiveIntensity: 0.35, roughness: 0.2, transparent: true, opacity: 0.85 }));
    [[-0.44, JUG.A], [0.42, JUG.B]].forEach(([x, n]) => { const h = n * 0.062 + 0.03, o = this.sub(x, 0.8, 0.1); const w = P.mesh(new THREE.CylinderGeometry(0.098, 0.098, 1, 20).translate(0, 0.5, 0), wt, 0, 0.012, 0, o); this.water.push(w); P.mesh(new THREE.CylinderGeometry(0.108, 0.108, h, 22, 1, true), glass, 0, h / 2, 0, o).renderOrder = 3; for (const y of [0.006, h]) P.mesh(new THREE.TorusGeometry(0.108, 0.007, 6, 24), rim, 0, y, 0, o).rotation.x = Math.PI / 2; P.mesh(new THREE.TorusGeometry(h * 0.27, 0.011, 6, 14, Math.PI), rim, 0.108, h * 0.55, 0, o).rotation.z = -Math.PI / 2; });
  }
  skin(A: Ch7Art) { const [t, pot] = this.g.children; A.skin(t, [['v_table', 'solid']]); A.skin(pot, [['v_pot', 'solid']], [this.bud, this.bloom]); A.skin(this.bud, [['v_bud', 'solid']]); A.skin(this.bloom, [['v_bloom', 'solid']]); }
  restore() { this.lv = [this.s.a, this.s.b]; this.open_ = this.fin ? 1 : 0; this.win = false; }
  enter() { const P = this.P; this.say = ''; this.tier = 0; this.mark = null; P.talk([['youyou', '花盆上刻着：四勺水，不多不少。', 2.6], ['hanhan', '大壶装五勺，小壶装三勺。', 2.4], ['youyou', '多一勺、少一勺，它都不开。', 2.4]]); }
  away() { return this.P.dist(this.at) > 5.5; }
  e() { if (this.P.dist(this.at) > 2.4 || this.win) return false; this.P.g.ui.clearLines(); this.board(); return true; }
  /** 一把壶：剪纸做的，壶边有厚度；水上面亮、下面深。字写在图外面，窗口小的时候也不会缩小 */
  private jug(max: number, n: number, name: string) { const u = 25, b = 176, h = max * u, W = ['#7fd0f4', '#62bdec', '#49a8de', '#3391cc', '#2279b4'], id = `jg${max}`; return `<div style="display:grid;justify-items:center"><svg viewBox="0 0 134 192" style="height:min(calc(190px*var(--u)),19vh)"><defs><linearGradient id="${id}" x1="0" x2="1"><stop offset="0" stop-color="#5d8f96"/><stop offset=".5" stop-color="#a9ced0"/><stop offset="1" stop-color="#5d8f96"/></linearGradient></defs><path d="M96 ${b - h * 0.75}q30 0 30 ${h * 0.25}t-30 ${h * 0.25}" fill="none" stroke="#5d8f96" stroke-width="12"/><path d="M96 ${b - h * 0.75}q30 0 30 ${h * 0.25}t-30 ${h * 0.25}" fill="none" stroke="#b5d6d8" stroke-width="6"/><rect x="10" y="${b - h - 8}" width="86" height="${h + 8}" rx="8" fill="#f4fbfb"/>${Array.from({ length: max }, (_, i) => { const y = b - (i + 1) * u + 2, on = i < n, c = W[Math.max(0, n - 1 - i)]; return `<rect x="14" y="${y}" width="78" height="${u - 3}" rx="4" fill="${on ? c : '#e6f0f0'}"/>${on ? `<rect x="18" y="${y + 3}" width="70" height="5" rx="2.5" fill="#fff" opacity=".38"/>` : ''}`; }).join('')}<path d="M10 ${b - h - 12}V${b - 6}q0 11 11 11h64q11 0 11-11V${b - h - 12}" fill="none" stroke="url(#${id})" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><path d="M8 ${b - h - 10}V${b - 6}" stroke="#fff" stroke-width="2" opacity=".7" stroke-linecap="round"/></svg><b style="font-size:max(16px,calc(19px*var(--u)));color:#33513c;margin-top:2px">${name}　${CN[n]}勺</b></div>`; }
  private board() {
    const P = this.P, s = this.s, svg = `<div style="display:flex;justify-content:center;align-items:end;gap:calc(54px*var(--u))">${this.jug(JUG.A, s.a, '大壶')}${this.jug(JUG.B, s.b, '小壶')}</div>`, can = (m: JugMove) => { const [a, b] = pourTo(s.a, s.b, m); return a !== s.a || b !== s.b; };
    const acts: Record<string, () => void> = { close: () => { P.closePanel(); P.save(); }, tip: () => this.tell(), pour: () => this.give() }; for (const [m] of MOVES) acts[m] = () => { [s.a, s.b] = pourTo(s.a, s.b, m); P.snd.water({ vol: 0.5 }); this.mark = null; this.say = s.a === JUG.WANT ? '大壶里正好四勺！' : ''; this.board(); };
    P.panel('量出四勺水', `<div class="fig">${svg}</div><p class="q">${this.say || '只有这两把壶，怎么量出四勺？'}</p><div style="display:grid;grid-template-columns:1fr 1fr;gap:0 calc(12px*var(--u))">${MOVES.map(([m, t], i) => `<button class="opt" data-a="${m}" ${can(m) ? '' : 'disabled'} style="${this.mark === m ? 'background:linear-gradient(#ffe48a,#ffc838)!important;box-shadow:0 0 0 calc(4px*var(--u)) #e8860c,0 calc(6px*var(--u)) 0 calc(3px*var(--u)) #a85a10!important;color:#3f2a0c!important;transform:scale(1.03)' : ''}"><kbd>${i + 1}</kbd>${t}</button>`).join('')}</div><div class="row end"><button class="alt" data-a="close">先离开</button><button class="alt" data-a="tip">给我提示</button><button data-a="pour" ${s.a && !this.mark ? '' : 'disabled'}>用大壶浇花</button></div>`, acts, 'water');
  }
  private tell() { const T = ['大壶倒满小壶，还剩几勺？', '大壶里剩两勺，先存进小壶。', '亮起来的，就是下一步。'], k = Math.min(2, this.tier++); this.say = this.s.a === JUG.WANT ? '已经四勺啦，快浇花吧！' : T[k]; if (k === 2) this.mark = bestPour(this.s.a, this.s.b); this.board(); }
  /** 倒进花盆：正好四勺才开；不对就从盆底流走，再来 */
  private give() {
    const P = this.P, s = this.s, n = s.a; s.a = 0; P.save(); P.snd.water(); if (n !== JUG.WANT) { s.pours++; this.shake = 1; P.snd.soft(); this.say = `${CN[n]}勺，${n > JUG.WANT ? '多' : '少'}了${CN[Math.abs(n - JUG.WANT)]}勺。花苞摇摇头。`; this.board(); return; }
    P.closePanel(); this.win = true; P.g.ui.clearLines(); P.shot([-21.5, 1.95, -6.9], [-22.0, 1.75, -7.4], [-22.6, 1.42, -8.7], 6.4); P.play([[0.9, () => { this.open_ = 0.01; P.snd.glow(); }], [1.6, () => P.now('youyou', '开了！它喝得刚刚好！', 2)], [3.9, () => { if (s.pours) P.now('hanhan', '慢慢试，也很好。', 1.8); else P.now('hanhan', '这次，我没有催大家。', 1.8); }], [5.7, () => { if (!s.pours) P.now('youyou', '慢慢想，就想出来啦！', 2); }], [6.5, () => this.S.got(this, V(-22.6, 1.62, -8.72), () => { this.win = false; })]]);
  }
  update() { this.S.markAt = this.P.dist(this.at) > 1.6 ? this.at : null; }
  anim(dt: number, t: number) {
    [this.s.a, this.s.b].forEach((n, i) => { this.lv[i] += (n - this.lv[i]) * Math.min(1, dt * 7); const w = this.water[i]; w.visible = this.lv[i] > 0.04; w.scale.y = Math.max(0.001, this.lv[i] * 0.062); });
    if (this.open_ > 0) this.open_ = Math.min(1, this.open_ + dt * 0.8); const e = this.open_ * this.open_ * (3 - 2 * this.open_); this.bud.visible = e < 0.5; this.bud.scale.set(1 + e, 1 - e * 0.5, 1 + e); this.bloom.visible = e >= 0.5; this.bloom.scale.setScalar(0.3 + 0.75 * e); this.bloom.rotation.y = (1 - e) * 1.4; this.shake = Math.max(0, this.shake - dt * 0.8); this.bud.rotation.z = Math.sin(t * 16) * 0.35 * this.shake + Math.sin(t * 1.3) * 0.04;
  }
  step(): Step { return 'v_water'; }
  target(): XZ | null { return this.at; }
  task(): Task { return { title: '给花浇四勺水', tip: this.P.dist(this.at) < 2.4 ? '用两把壶量一量，按 [E]' : '走到木桌旁边' }; }
  keys(k: [string, string][]) { if (this.P.dist(this.at) < 2.4) k.push(['E', '量水']); }
  help() { this.tier = 2; this.mark = bestPour(this.s.a, this.s.b); this.say = '亮起来的，就是下一步。'; }
  locked() { return this.win; }
}

// ============ 二、转水车 ============
export const SPIN = { A: 3, B: 2, ROUNDS: [[3, 7], [4, 3]] as const }; // 大把手 3 格、小把手 2 格；每轮 [水够拉几次, 碎片还差几格]
const BIG: XZ = [ROPE[0], ROPE[1]], SMALL: XZ = [-22, -46.2], STEP8 = Math.PI / 4;
export class Turn extends Base implements Quest {
  id = 1; at: XZ = [-23.3, -45.3]; team: [CharId, CharId] = ['tangtuan', 'beibei']; stand: [XZ, XZ] = [[-24.6, -45.5], [-22, -45.2]]; name = '水车上有东西在闪'; go = '看看水车'; shard: [number, number, number] = [-23.2, 3.1, -49.7];
  private ring = new THREE.Group(); private tags: THREE.Mesh[] = []; private bk: THREE.Group[] = []; private big: THREE.Group; private small: THREE.Group; private fish: THREE.Group; private gem: THREE.Mesh; private pulls: number[] = []; private ang = 0; private to = 0; private moving = false; private fishT = -1; private hand = [0, 0]; private refill = 0; private shelf: THREE.Group; private rest = 0; private top = 0; private arrow: THREE.Sprite;
  constructor(S: Side7) {
    super(S); const P = this.P; this.boxes = [[BIG[0], 0.7, BIG[1], 0.7, 1.4, 0.5, 0], [SMALL[0], 0.6, SMALL[1], 0.7, 1.2, 0.5, 0], [-22.55, 1, -49.2, 0.4, 2, 0.4, 0]];
    const post = (x: number, z: number, h: number, r: number, c: number) => { const o = this.sub(x, 0, z), w = this.sub(0, h, 0.05, 0, o); P.box(0, h / 2, -0.1, 0.3, h, 0.12, 0x7a5a40, 0, o); P.mesh(new THREE.TorusGeometry(r, 0.035, 6, 24), P.std(c), 0, 0, 0, w); P.box(0, 0, 0, r * 2, 0.05, 0.05, 0x9a7650, 0, w); return w; };
    this.big = post(BIG[0], BIG[1], 1.02, 0.46, 0xe07a4a); this.small = post(SMALL[0], SMALL[1], 0.86, 0.28, 0x6fb4e0); this.shelf = this.sub(-22.55, 0, -49.2); P.box(0, 1.8, 0, 0.13, 3.6, 0.13, 0x7a5a40, 0, this.shelf); P.box(-0.62, 3.66, 0, 0.62, 0.05, 0.5, 0x9a7650, 0, this.shelf);
    this.ring.position.set(WHEEL[0], 1.75, WHEEL[1]); this.g.add(this.ring);
    for (let i = 0; i < 8; i++) { const a = Math.PI / 2 + (i + 1) * STEP8, o = this.sub(Math.cos(a) * 1.72, Math.sin(a) * 1.72, 0.1, 0, this.ring); P.box(0, 0.12, 0, 0.36, 0.22, 0.72, 0x9a7650, 0, o); this.bk.push(o); const tx = P.tex((c) => { c.fillStyle = '#8a5a2c'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill(); c.fillStyle = '#fdf6e4'; c.beginPath(); c.arc(64, 64, 52, 0, 7); c.fill(); c.fillStyle = '#5a3d14'; c.font = '700 78px "QHD Round", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String((i + 1) % 8 || 8), 64, 69); }, 128, 128); const tg = P.mesh(new THREE.CircleGeometry(0.19, 24), P.track(new THREE.MeshBasicMaterial({ map: tx, color: 0xe4dcc8, transparent: true })), 0, 0.12, 0.46, o); this.tags.push(tg); }
    this.gem = P.mesh(new THREE.OctahedronGeometry(0.16, 0), P.std(0x9ff0e0, 0x35d0c0, 1.2), 0, 0.3, 0, this.ring); this.gem.scale.set(0.8, 1.4, 0.5); this.fish = this.sub(0, 0, 0); P.box(0, 0, 0, 0.36, 0.12, 0.08, 0x58b0d8, 0, this.fish); this.fish.visible = false;
    this.arrow = new THREE.Sprite(P.track(new THREE.SpriteMaterial({ map: P.tex((c) => { c.lineJoin = 'round'; c.beginPath(); c.moveTo(40, 12); c.lineTo(88, 12); c.lineTo(88, 58); c.lineTo(114, 58); c.lineTo(64, 116); c.lineTo(14, 58); c.lineTo(40, 58); c.closePath(); c.lineWidth = 14; c.strokeStyle = '#fffaf0'; c.stroke(); c.lineWidth = 6; c.strokeStyle = '#a85a10'; c.stroke(); c.fillStyle = '#ffc838'; c.fill(); }, 128, 128), transparent: true, depthTest: false, depthWrite: false, fog: false }))); this.arrow.scale.setScalar(0.5); this.arrow.renderOrder = 9; this.arrow.visible = false; noMirror(this.arrow); this.g.add(this.arrow);
  }
  skin(A: Ch7Art) { A.skin(this.big.parent!, [['v_postA', 'solid']], [this.big]); A.skin(this.big, [['v_wheelA', 'solid']]); A.skin(this.small.parent!, [['v_postB', 'solid']], [this.small]); A.skin(this.small, [['v_wheelB', 'solid']]); A.skin(this.shelf, [['v_shelf', 'solid']]); for (const [i, o] of this.bk.entries()) A.skin(o, [['v_bucket', 'solid']], [this.tags[i]]); A.skin(this.fish, [['v_fish', 'solid']]); }
  private get rd() { return Math.min(1, this.s.wheel); }
  private get N() { return SPIN.ROUNDS[this.rd][0]; }
  private get need() { return SPIN.ROUNDS[this.rd][1]; }
  private get sum() { return this.pulls.reduce((a, b) => a + b, 0); }
  restore() { this.pulls = []; this.ang = this.to = 0; this.moving = false; this.refill = 0; this.fishT = -1; this.fish.visible = false; }
  enter() { const P = this.P, w = P.isle.wheel; this.restore(); w.stop = 0; P.snd.creak({ at: WHEEL }); if (this.s.wheel) P.talk([['beibei', '还有一块，在 3 号斗里。', 2.2], ['tangtuan', '这次的水，够拉四次。', 2.2]]); else P.talk([['tangtuan', '7 号斗里，有东西在闪！', 2.2], ['beibei', '转到最上面，就拿得到。', 2.2], ['tangtuan', '大把手转三格，小把手转两格。', 2.6], ['beibei', '水只够拉三次，要正好用完。', 2.4]]); }
  leave() { super.leave(); this.P.isle.wheel.stop = null; }
  away() { return this.P.dist(this.at) > 6.5; }
  private side(): 0 | 1 | null { const P = this.P, a = P.dist([BIG[0], BIG[1] + 0.8]), b = P.dist([SMALL[0], SMALL[1] + 0.8]); return a < 1.25 && a <= b ? 0 : b < 1.25 ? 1 : null; }
  e() {
    const P = this.P, k = this.side(), w = P.g.active; if (k === null || this.moving || this.refill > 0) return k !== null; if (k === 0 && w !== 'tangtuan') { P.now(w, '大把手太重，让汤团来拉。', 2); return true; } if (k === 1 && w !== 'beibei') { P.now(w, '小把手要轻轻的，让北北来。', 2); return true; }
    this.pulls.push(k ? SPIN.B : SPIN.A); this.to = -this.sum * STEP8; this.moving = true; this.hand[k] += Math.PI * (k ? 1.2 : 1.6); P.snd.creak({ at: WHEEL }); P.snd.water({ at: WHEEL, vol: 0.6 }); P.g.ui.clearLines(); const n = this.N - this.pulls.length; if (n > 0) P.now(w, `转了${k ? '两' : '三'}格，水还够拉${n === 1 ? '一' : n === 2 ? '两' : CN[n]}次。`, 2); return true;
  }
  /** 水车停稳了：水流光了，才看得出停在哪里 */
  private settle() {
    const P = this.P, up = this.sum % 8 === this.need; if (this.pulls.length < this.N) { if (up) P.now('beibei', '到了！可是水还没用完。', 2.4); return; }
    if (!up) { const d = (this.need - (this.sum % 8) + 8) % 8; P.err(); this.s.wtry++; P.snd.soft(); P.now('tangtuan', d <= 4 ? `水用完了，还差${d === 2 ? '两' : CN[d]}格。` : '水用完了，转多了一点。', 2.2); P.then('beibei', this.rd ? '水又满了。要是多绕一圈呢？' : '没关系，水又满了，再来。', 2.4); this.refill = 2.6; return; }
    P.progress(); P.g.ui.clearLines(); if (this.rd === 0) { this.fishT = 0; P.snd.good(); P.shot([-21.6, 3.9, -45.6], [-22.4, 3.7, -46.4], [-23.6, 2.6, -49.6], 7); P.play([[0.7, () => P.now('tangtuan', '咦？先掉出来一条小鱼！', 2)], [2.9, () => P.now('beibei', '嘘，它还在睡觉呢。', 2)], [4.9, () => { P.snd.water({ at: WHEEL }); P.now('tangtuan', '放回水里，慢慢睡吧。', 2); }], [7, () => { this.s.wheel = 1; P.save(); P.progress(); this.restore(); P.resetCam(); P.now('beibei', '看，碎片在 3 号斗里。', 2.2); P.then('tangtuan', '这次的水，够拉四次。', 2.2); }]]); return; }
    P.play([[0.3, () => P.now('beibei', '停在最上面了！', 1.6)], [2, () => P.now('tangtuan', '多绕了一圈，刚刚好！', 2)], [4, () => { this.s.wheel = 2; this.S.got(this, V(WHEEL[0], 3.8, WHEEL[1] + 0.3), () => P.now('beibei', '这次，是我先开口的。', 2)); }]]);
  }
  update(dt: number) {
    const P = this.P; this.S.markAt = P.g.active === 'tangtuan' ? [BIG[0], BIG[1] + 0.8] : P.g.active === 'beibei' ? [SMALL[0], SMALL[1] + 0.8] : null; if (!P.busy && !P.panelOpen) P.view(V(-22.3, 3.1, -40.9), V(-23.5, 1.4, -48.8), 0);
    if (this.moving) { const d = this.to - this.ang; this.ang += Math.sign(d) * Math.min(Math.abs(d), dt * Math.max(0.35, Math.min(2.3, Math.abs(d) * 2.6))); if (Math.floor(this.ang / STEP8) !== Math.floor((this.ang + dt) / STEP8)) P.snd.tick(); if (Math.abs(this.to - this.ang) < 0.004) { this.ang = this.to; this.moving = false; this.settle(); } }
    // 水又满了，水车自己转回原来的地方
    if (this.refill > 0) { this.refill -= dt; const home = -Math.ceil(this.sum / 8 - 1e-6) * 8 * STEP8; if (this.refill < 2) this.ang += (home - this.ang) * Math.min(1, dt * 3); if (this.refill <= 0) { this.ang = this.to = 0; this.pulls = []; this.refill = 0; P.snd.water({ at: WHEEL }); } }
    P.isle.wheel.stop = this.ang;
  }
  late() { const P = this.P; if (this.moving) { const w = this.pulls[this.pulls.length - 1] === SPIN.A ? 'tangtuan' : 'beibei', a = P.g.actors[w]; a.pose = 'push'; a.faceTo(P.W(...(w === 'tangtuan' ? BIG : SMALL))); } }
  anim(dt: number, t: number) {
    const on = this.S.on === (this as Quest); this.rest = any(this.P.isle.wheel).rim.rotation.z; this.ring.rotation.z = on ? this.ang : this.rest; this.bk.forEach((o) => { o.rotation.z = -this.ring.rotation.z; }); this.top = Math.max(0, this.top - dt);
    // 要找的那个斗：号码牌变大、发亮，不会被柱子挡住；最上面有个黄箭头
    this.tags.forEach((m, i) => { const me = on && i === this.need - 1, q = m.material as THREE.MeshBasicMaterial; q.depthTest = !on; m.renderOrder = me ? 9 : on ? 8 : 0; q.color.setHex(me ? 0xffffff : on ? 0xb4a890 : 0xe4dcc8); m.scale.setScalar(me ? 1.55 + Math.sin(t * 4) * 0.12 : 1); }); this.arrow.visible = on && !this.P.busy; this.arrow.position.set(WHEEL[0], 4.1 + Math.sin(t * 3) * 0.08, WHEEL[1] + 0.4);
    this.gem.visible = on && !this.fin && this.s.wheel < 2 && !(this.fishT >= 0); { const b = this.bk[(on ? this.need : 7) - 1].position; this.gem.position.set(b.x, b.y, b.z).add(V(0, 0.32, 0).applyAxisAngle(V(0, 0, 1), -this.ring.rotation.z)); this.gem.rotation.set(0, t * 2, -this.ring.rotation.z); }
    [this.big, this.small].forEach((o, i) => { const g = -this.hand[i]; o.rotation.z += (g - o.rotation.z) * Math.min(1, dt * 4); });
    if (this.fishT >= 0) { this.fishT += dt; const u = this.fishT, top = V(WHEEL[0], 3.85, WHEEL[1] + 0.3), rest = V(-23.17, 3.78, -49.2), down = V(-23.6, 0.2, -48.9); this.fish.visible = u < 6.2; const a = Math.min(1, Math.max(0, u - 0.2) / 0.6), b = Math.min(1, Math.max(0, u - 5.1) / 0.8); this.fish.position.lerpVectors(top, rest, a); this.fish.position.y += Math.sin(a * Math.PI) * 0.4; if (b > 0) { this.fish.position.lerpVectors(rest, down, b); this.fish.position.y += Math.sin(b * Math.PI) * 0.5; } this.fish.rotation.set(0, 0.5, Math.sin(t * 2) * 0.12 + b * -1.2); }
  }
  step(): Step { return this.rd ? 'v_pull2' : 'v_pull1'; }
  target(): XZ | null { return this.P.g.active === 'beibei' ? [SMALL[0], SMALL[1] + 0.8] : [BIG[0], BIG[1] + 0.8]; }
  task(): Task { const P = this.P, w = P.g.active, k = this.side(), me = w === 'tangtuan' ? 0 : 1; return { title: `把 ${this.need} 号斗转到最上面`, tip: this.moving || this.refill > 0 ? '看看停在哪里' : k === me ? `转${me ? '两' : '三'}格，按 [E]` : `走到${me ? '小' : '大'}把手前面`, side: { at: me ? '大把手' : '小把手', who: [me ? 'tangtuan' : 'beibei'], text: `${me ? '转三格' : '转两格'}，按 [${P.g.squad.indexOf(me ? 'tangtuan' : 'beibei') + 1}] 换人` }, n: [this.pulls.length, this.N, '拉了'] }; }
  keys(k: [string, string][]) { const i = this.side(); if (i !== null && !this.moving && this.refill <= 0) k.push(['E', i ? '转两格' : '转三格']); }
  help() { this.top = 14; }
}

// ============ 三、花瓣下的地图 ============
const CH = ISLE.cherry, SLAB7: XZ = [18.2, -13.2];
/** 该挖的地方，和图转了 1、2、3 个四分之一圈时看成的地方、看反的地方 */
export const DIG: XZ[] = [[13.9, -10.9], [21.1, -5.9], [26.1, -13.1], [18.9, -18.1], [26.1, -10.9]];
const FOUND: [string, string][] = [['', ''], ['v_shell', '是空贝壳，不是碎片。'], ['v_marble', '是旧弹珠，不是碎片。'], ['v_spoon', '是一把小木勺。'], ['v_shell', '是一只小贝壳。']];
export class Star extends Base implements Quest {
  id = 2; at: XZ = [18.9, -13]; team: [CharId, CharId] = ['oudi', 'paipai']; stand: [XZ, XZ] = [[20.5, -11.9], [20.4, -14.7]]; yaw = Math.PI / 2; name = '花瓣下面硬硬的'; go = '看看花瓣堆'; shard: [number, number, number] = [18.2, 0.5, -13.2];
  private slabG: THREE.Group; private pic: THREE.Group; private mounds: THREE.Group[] = []; private finds: Record<string, THREE.Group> = {}; private clean = 0; private last = V(0, 0, 0); private map = false; private digT = 0; private item: THREE.Group | null = null; private itemT = 0; private help_ = 0; private piled = false;
  constructor(S: Side7) {
    super(S); const P = this.P; this.slabG = this.sub(SLAB7[0], 0, SLAB7[1]); P.mesh(new THREE.CylinderGeometry(1.12, 1.12, 0.1, 20), P.std(0xa8adb4), 0, 0, 0, this.slabG); this.pic = this.sub(0, 0.062, 0, 0, this.slabG);
    const tx = P.tex((c) => this.chart(c), 512, 512), g = new THREE.PlaneGeometry(1.98, 1.98); g.rotateX(-Math.PI / 2); P.mesh(g, P.track(new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, color: 0xe2dacb, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -16 })), 0, 0, 0, this.pic);
    for (const [x, z] of DIG) { const o = this.sub(x, 0, z); P.mesh(new THREE.SphereGeometry(0.42, 12, 6, 0, 7, 0, 1.2), P.std(0x7d5c40), 0, -0.22, 0, o); this.mounds.push(o); } for (const n of ['v_shell', 'v_marble', 'v_spoon']) { const o = this.sub(0, 0, 0); P.box(0, 0.06, 0, 0.2, 0.1, 0.12, 0xe9d8c4, 0, o); o.visible = false; this.finds[n] = o; }
  }
  /** 石板上刻的小地图：和真的小岛一样画，盖在石板上时整张转了四分之一圈 */
  private chart(c: CanvasRenderingContext2D) {
    const k = 33, at = (p: XZ): XZ => [256 + (p[0] - CH[0]) * k, 256 + (p[1] - CH[1]) * k], line = (f: () => void, w: number, s = '#3d2a1c') => { c.lineWidth = w + 5; c.strokeStyle = 'rgba(255,248,226,.60)'; c.save(); c.translate(2.5, 3); c.beginPath(); f(); c.stroke(); c.restore(); c.strokeStyle = 'rgba(64,46,30,.42)'; c.save(); c.translate(-1.5, -2); c.beginPath(); f(); c.stroke(); c.restore(); c.lineWidth = w; c.strokeStyle = s; c.beginPath(); f(); c.stroke(); }; c.lineCap = c.lineJoin = 'round';
    { // 石面：旧的浅色石头，有深浅、麻点、几道细裂；图案刻在上面再上色
      const g = c.createRadialGradient(230, 220, 40, 256, 256, 250); g.addColorStop(0, '#e2d3ae'); g.addColorStop(0.7, '#cfbd95'); g.addColorStop(1, '#a08c68'); c.save(); c.beginPath(); c.arc(256, 256, 246, 0, 7); c.clip(); c.fillStyle = g; c.fillRect(0, 0, 512, 512); const R = (n: number) => { const v = Math.sin(n * 91.7) * 43758.5453; return v - Math.floor(v); };
      for (let i = 0; i < 26; i++) { const x = R(i) * 512, y = R(i + 40) * 512, r = 30 + R(i + 80) * 60, q = c.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, i % 2 ? 'rgba(255,244,214,.26)' : 'rgba(104,84,58,.20)'); q.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = q; c.fillRect(0, 0, 512, 512); }
      for (let i = 0; i < 520; i++) { c.fillStyle = i % 3 ? `rgba(84,66,44,${0.10 + R(i) * 0.22})` : 'rgba(255,248,226,.32)'; c.beginPath(); c.arc(R(i + 7) * 512, R(i + 311) * 512, 0.8 + R(i + 5) * 1.9, 0, 7); c.fill(); }
      for (let i = 0; i < 4; i++) { let x = 256 + Math.cos(i * 1.7 + 0.4) * 244, y = 256 + Math.sin(i * 1.7 + 0.4) * 244, a = i * 1.7 + 0.4 + Math.PI; c.beginPath(); c.moveTo(x, y); for (let k = 0; k < 7; k++) { a += (R(i * 9 + k) - 0.5) * 1.1; x += Math.cos(a) * 15; y += Math.sin(a) * 15; c.lineTo(x, y); } c.lineWidth = 2.4; c.strokeStyle = 'rgba(70,52,34,.55)'; c.stroke(); }
      c.restore(); } line(() => c.arc(256, 256, 240, 0, 7), 7);
    { const [x, y] = at(SAKURA); c.fillStyle = '#e56a9a'; for (const [a, b, r] of [[0, -30, 34], [-32, -8, 30], [32, -8, 30], [0, 2, 30]]) { c.beginPath(); c.arc(x + a, y + b, r, 0, 7); c.fill(); } line(() => { c.moveTo(x, y + 54); c.lineTo(x, y + 8); c.moveTo(x, y + 26); c.lineTo(x - 18, y + 4); c.moveTo(x, y + 26); c.lineTo(x + 18, y + 4); }, 9, '#7a4a30'); }
    { const [x, y] = at(HARP); ['#75409f', '#1f83b0', '#cf7a12'].forEach((q, i) => { c.fillStyle = 'rgba(255,250,236,.8)'; c.beginPath(); c.roundRect(x - 44 + i * 30, y - 34 - i * 7, 26, 66 + i * 9, 6); c.fill(); c.fillStyle = q; c.beginPath(); c.roundRect(x - 41 + i * 30, y - 31 - i * 7, 20, 60 + i * 9, 5); c.fill(); }); }
    { const [x, y] = at(PULSE); line(() => { c.moveTo(x - 46, y + 30); c.quadraticCurveTo(x - 40, y - 48, x, y - 46); c.quadraticCurveTo(x + 40, y - 48, x + 46, y + 30); c.moveTo(x - 46, y + 30); c.lineTo(x - 62, y + 38); c.moveTo(x + 46, y + 30); c.lineTo(x + 62, y + 38); }, 17, '#7a4a30'); c.fillStyle = '#5fa83e'; for (const [a, b, q] of [[-26, -42, -0.6], [4, -54, 0.2], [30, -38, 0.9]]) { c.beginPath(); c.ellipse(x + a, y + b, 15, 8, q, 0, 7); c.fill(); } }
    { const [x, y] = at(DIG[0]); c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, r = i % 2 ? 15 : 36; c.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } c.closePath(); c.fillStyle = '#ffb014'; c.fill(); c.lineWidth = 6; c.strokeStyle = '#a85a10'; c.stroke(); }
  }
  skin(A: Ch7Art) { A.skin(this.slabG, [['v_slab', 'solid']], [this.pic]); for (const o of this.mounds) A.skin(o, [['v_mound', 'solid']]); for (const [n, o] of Object.entries(this.finds)) A.skin(o, [[n, 'solid']]); this.piled = false; }
  restore() { this.clean = this.s.swept ? 9 : 0; this.pic.rotation.y = this.s.turn * Math.PI / 2; this.map = false; this.digT = 0; this.item = null; this.piled = false; }
  enter() { const P = this.P; this.map = false; this.last.copy(P.local()); if (!this.s.swept) P.talk([['oudi', '花瓣下面，好像硬硬的！', 2], ['paipai', '在花瓣上跑一跑，就散开了。', 2.2]]); else P.then('paipai', '地图上有颗星，在哪里呢？', 2.2); }
  leave() { super.leave(); this.map = false; for (const o of Object.values(this.finds)) o.visible = false; }
  away() { return !this.map && this.P.dist(CH) > 8.4; }
  private spot(): number { const P = this.P; let b = -1, d = 1.15; DIG.forEach((p, i) => { const k = P.dist(p); if (k < d) { d = k; b = i; } }); return b; }
  private get tipped() { return this.s.dug.length > 0 && this.s.turn % 4 !== 0; }
  /** 花瓣全扫开了 */
  private bare() { const P = this.P; this.s.swept = true; P.save(); P.progress(); P.snd.good(); P.art?.petals?.clear(SLAB7[0], SLAB7[1], 1.25); P.now('oudi', '是石头做的地图！', 2.2); P.then('paipai', '画着樱花树、石琴，还有星星。', 2.6); P.then('oudi', '我去星星那里挖挖看！', 2); }
  e() {
    const P = this.P, w = P.g.active; if (this.digT > 0) return true; if (this.map) { this.map = false; return true; } if (!this.s.swept) return false;
    if (P.dist(SLAB7) < 2) { this.map = true; P.g.ui.clearLines(); if (w === 'paipai') P.now(w, '地图和小岛，我来比一比。', 2); else P.now(w, '星星在这里！旁边是什么？', 2); return true; }
    const i = this.spot(); if (i < 0) return false; if (w !== 'oudi') { P.now('paipai', '我看地图，你去挖！', 1.8); return true; } this.digT = 1.1; P.snd.puff(); P.g.actors.oudi.faceTo(P.W(...DIG[i])); return true;
  }
  /** 挖出来了 */
  private dug(i: number) {
    const P = this.P, s = this.s; if (i === 0) { P.g.ui.clearLines(); P.progress(); P.shot([16.6, 2.0, -9.4], [16.1, 1.8, -9.7], [13.8, 0.6, -10.9], 3.4); P.play([[0.3, () => { P.snd.good(); P.now('oudi', '挖到了！在这里！', 1.8); }], [2.2, () => this.S.got(this, V(DIG[0][0], 0.3, DIG[0][1]), () => P.now('paipai', '我看，你跑。我们换着来。', 2.2))]]); return; }
    const [n, t] = FOUND[i], first = !s.dug.length; if (!s.dug.includes(i)) s.dug.push(i); P.save(); P.err(); for (const o of Object.values(this.finds)) o.visible = false; this.item = this.finds[n]; this.item.position.set(DIG[i][0], 0, DIG[i][1]); this.item.visible = true; this.itemT = 0; P.snd.soft(); P.now('oudi', t, 2.2); if (s.turn % 4) P.then('paipai', first ? '等等，地图是歪的！' : '地图还没对上，再转转看。', 2.6); else P.then('paipai', '再看看，星星在谁旁边？', 2.4);
  }
  q() { // 欧弟踢球：滚过去扫开一长条
    const P = this.P; if (this.s.swept || P.g.active !== 'oudi' || P.ball.busy) return false; if (P.dist(SLAB7) > 5) { P.now('oudi', '太远了，球踢不到。', 1.8); return true; } const a = P.ball.pos.clone(), d = V(SLAB7[0] - a.x, 0, SLAB7[1] - a.z), L = Math.max(0.5, d.length()); d.multiplyScalar(1 / L); const to = V(SLAB7[0] + d.x * 1.5, 0.17, SLAB7[1] + d.z * 1.5); P.g.actors.oudi.faceTo(P.W(...SLAB7)); P.snd.kick(); P.ball.kick(to, 0.75, 0.12, () => { P.ball.foot(); this.clean += 1.5; }); this.roll = { a, to, t: 0 }; return true;
  }
  private roll: { a: THREE.Vector3; to: THREE.Vector3; t: number } | null = null;
  key() { // 看地图时按 A、D 转图
    if (!this.map) return false; const P = this.P, i = P.g.input, L = i.pressed('KeyA') || i.pressed('ArrowLeft'), R = i.pressed('KeyD') || i.pressed('ArrowRight'); if (!L && !R) return false; if (P.g.active !== 'paipai') { P.now('oudi', '我看不出来，派派你来转。', 2); return true; } const s = this.s; s.turn = (s.turn + (L ? 1 : 3)) % 4; P.snd.stone({ vol: 0.5 }); P.save(); if (s.turn === 0) { P.progress(); P.now('paipai', '对上了！樱花树在这一边。', 2.2); P.then('oudi', '那星星就在那边！我去！', 2); } return true;
  }
  update(dt: number, t: number) {
    const P = this.P, p = P.local(); if (!this.piled && P.art?.petals && !this.s.swept) { this.piled = true; P.art.petals.pile(SLAB7[0], SLAB7[1], 1.2, 900); }
    if (!this.s.swept) { const d = Math.hypot(p.x - this.last.x, p.z - this.last.z); if (P.dist(SLAB7) < 1.35 && d < 1) this.clean += d; if (this.clean > 5.2 && !P.busy) this.bare(); } this.last.copy(p);
    if (this.roll) { const r = this.roll, u0 = Math.min(1, r.t / 0.75); r.t += dt; const u1 = Math.min(1, r.t / 0.75), a = r.a.clone().lerp(r.to, u0), b = r.a.clone().lerp(r.to, u1); for (const o of [-0.22, 0, 0.22]) { const nx = -(r.to.z - r.a.z), nz = r.to.x - r.a.x, L = Math.hypot(nx, nz) || 1; P.art?.petals?.sweep(a.x + nx / L * o, a.z + nz / L * o, b.x + nx / L * o, b.z + nz / L * o, Math.max(dt, 0.016)); } if (u1 >= 1) this.roll = null; }
    if (this.map) P.view(V(14.3, 3.9, -12.4), V(19.6, 0.55, -13.05), 0); if (this.digT > 0) { const b = this.digT; this.digT -= dt; if (Math.floor(b * 3) !== Math.floor(this.digT * 3)) P.snd.puff(); if (this.digT <= 0) this.dug(Math.max(0, this.spot())); } if (this.item) { this.itemT += dt; if (this.itemT > 5) { this.item.visible = false; this.item = null; } }
    const st = this.step(); this.S.markAt = this.map ? null : st === 'v_sweep' || st === 'v_map' ? SLAB7 : this.help_ > 0 ? DIG[0] : null; this.help_ = Math.max(0, this.help_ - dt); void t;
  }
  late() { if (this.digT > 0) this.P.low.add('oudi'); }
  anim(dt: number, t: number) {
    const to = this.s.turn * Math.PI / 2, d = Math.atan2(Math.sin(to - this.pic.rotation.y), Math.cos(to - this.pic.rotation.y)); this.pic.rotation.y += d * Math.min(1, dt * 7); this.pic.visible = this.s.swept || this.clean > 2.5; this.mounds.forEach((o, i) => { o.visible = this.s.swept && !(i === 0 && this.fin); const f = this.digT > 0 && this.spot() === i ? 1 - 0.5 * Math.min(1, 1.1 - this.digT) : 1; o.scale.set(1, f, 1); }); if (this.item) { const u = Math.min(1, this.itemT / 0.5); this.item.position.y = 0.16 + u * 0.55 + Math.sin(t * 2) * 0.03; this.item.rotation.y = this.itemT * 1.5; this.item.scale.setScalar(1.7 * u); }
  }
  step(): Step { return !this.s.swept ? 'v_sweep' : this.tipped ? 'v_map' : 'v_dig'; }
  target(st: Step): XZ | null { return st === 'v_dig' ? (this.s.turn % 4 ? SLAB7 : DIG[0]) : SLAB7; }
  task(st: Step): Task {
    const P = this.P, near = P.dist(SLAB7) < 2, n = P.g.active; if (st === 'v_sweep') return { title: '花瓣下面有什么？', tip: n === 'oudi' ? '跑过去就行。踢球按 [Q]' : '在花瓣堆上跑一跑' }; if (this.map) return this.tipped ? { title: '把地图转正', tip: n === 'paipai' ? '按 [A] 或 [D]，对准真的樱花树' : P.next('paipai', '') } : { title: '星星在谁旁边？', tip: '看好了，按 [E]' };
    if (st === 'v_map') return { title: '地图是歪的', tip: P.next('paipai', near ? '把地图转正，按 [E]' : '走到地图旁边') }; const i = this.spot(); return { title: '找到星星的地方', tip: near ? '看地图，按 [E]' : P.next('oudi', i >= 0 ? '挖挖看，按 [E]' : '走到小土堆旁边') };
  }
  keys(k: [string, string][]) { const P = this.P, n = P.g.active; if (this.map) { if (n === 'paipai') k.push(['A D', '转地图', true] as any); k.push(['E', '看好了']); return; } if (!this.s.swept) { if (n === 'oudi') k.push(['Q', '踢球']); return; } if (P.dist(SLAB7) < 2) k.push(['E', '看地图']); else if (n === 'oudi' && this.spot() >= 0) k.push(['E', '挖一挖']); }
  help(st: Step) { if (st === 'v_sweep') return; if (st === 'v_map') { if (this.P.g.active !== 'paipai') this.P.sw('paipai'); this.map = true; return; } this.s.turn = 0; this.P.save(); this.help_ = 14; }
  locked() { return this.map || this.digT > 0; }
}

// ============ 四、影子一样大 ============
export const SHADOW = { WALL: 12, SLOT: [2, 3, 4, 6], WANT: [1, 2, 3] }; // 灯到墙 12 格；四个卡口；叶、星、月该插第几个卡口（3、4、6 格 → 大 4、3、2 倍）
const LX = 331.15, LZ = -0.35, LY = 0.96, CARD = 0.23, LANE: XZ[] = [[-0.125, 0.185], [0.233, 0.41], [0.35, 0.13]], WX = LX + 6, WW = 2.8, WH = 3.2, SLOTX = SHADOW.SLOT.map((d) => LX + d * 0.5), CNAME = ['叶子', '星星', '月亮'];
const shapeOf = (c: CanvasRenderingContext2D, k: number, x: number, y: number, r: number) => { c.beginPath(); if (k === 0) { c.moveTo(x, y - r); c.bezierCurveTo(x + r * 0.5, y - r * 0.55, x + r * 1.05, y + r * 0.45, x + r * 0.09, y + r * 0.62); c.lineTo(x + r * 0.13, y + r); c.lineTo(x - r * 0.09, y + r); c.lineTo(x - r * 0.09, y + r * 0.62); c.bezierCurveTo(x - r * 1.05, y + r * 0.45, x - r * 0.5, y - r * 0.55, x, y - r); } else if (k === 1) for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, q = i % 2 ? r * 0.48 : r; c.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } else { c.arc(x, y, r, 0.874, Math.PI * 2 - 0.874); c.arc(x + r * 0.5, y, r * 0.78, -1.388, 1.388, true); } c.closePath(); };
export class Shade extends Base implements Quest {
  id = 3; at: XZ = [17.6, -51.5]; team: [CharId, CharId] = ['jiaxun', 'jiashuo']; stand: [XZ, XZ] = [[17.6, -51.6], [18.7, -51.4]]; name = '石头上有一扇小窗'; go = '往里面看'; shard: [number, number, number] = [17.6, 1.25, -52.1];
  private peek: THREE.Group; private lampG: THREE.Group; private rail: THREE.Group; private cards: THREE.Group[] = []; private pos: number[] = [0, 0, 0]; private wall: THREE.Mesh; private wt: THREE.CanvasTexture; private wc!: CanvasRenderingContext2D; private key_ = ''; private sel = 0; private won = 0; private hint = 0; private inn: THREE.Group; /** 从小窗看进去时，挡住没有墙的那一边 */ private near_: THREE.Mesh;
  constructor(S: Side7) {
    super(S); const P = this.P; this.boxes = [[17.6, 0.8, -52.7, 1.2, 1.6, 0.7, 0]]; this.peek = this.sub(17.6, 0, -52.6); P.box(0, 0.8, 0, 1.2, 1.6, 0.6, 0x8d968c, 0, this.peek);
    this.inn = this.sub(0, 0, 0); this.rail = this.sub(LX, 0, LZ, 0, this.inn); P.box(1.55, 0.72, 0, 3.7, 0.07, 0.3, 0x9a7650, 0, this.rail); this.lampG = this.sub(LX, 0.77, LZ, 0, this.inn); P.box(0, 0.19, 0, 0.3, 0.26, 0.24, 0xc98f3e, 0, this.lampG);
    // 三张一样大的纸片，各站在一根细杆上：杆子有高有矮，影子才不会叠在一起
    for (let k = 0; k < 3; k++) { const o = this.sub(LX, LY, LZ, 0, this.inn), tx = P.tex((c) => { c.fillStyle = '#fff'; shapeOf(c, k, 64, 64, 58); c.fillStyle = ['#7fc04c', '#6fa4e8', '#ffc23a'][k]; c.fill(); c.lineWidth = 6; c.strokeStyle = 'rgba(70,50,30,.75)'; c.stroke(); }, 128, 128), q = P.mesh(new THREE.PlaneGeometry(CARD, CARD), P.track(new THREE.MeshBasicMaterial({ map: tx, transparent: true, side: THREE.DoubleSide, alphaTest: 0.3 })), 0, LANE[k][1], LANE[k][0], o); q.rotation.y = Math.PI / 2; const h = LANE[k][1] + LY - 0.80 - CARD / 2; P.mesh(new THREE.CylinderGeometry(0.009, 0.009, h, 5), P.std(0x6b4c3a), 0, 0.80 - LY + h / 2, LANE[k][0] * 0.99, o); P.box(0, 0.80 - LY, LANE[k][0] / 2, 0.03, 0.03, Math.abs(LANE[k][0]) + 0.05, 0x6b4c3a, 0, o); this.cards.push(o); const gh = P.mesh(new THREE.PlaneGeometry(CARD, CARD), P.track(new THREE.MeshBasicMaterial({ map: tx, transparent: true, side: THREE.DoubleSide, depthWrite: false })), 0, 0, 0, this.inn); gh.rotation.y = Math.PI / 2; gh.visible = false; this.ghosts.push(gh); }
    this.wt = P.tex((c) => { this.wc = c; }, 448, 512); this.wall = P.mesh(new THREE.PlaneGeometry(WW, WH), P.track(new THREE.MeshBasicMaterial({ map: this.wt })), WX - 0.02, WH / 2, 0, this.inn); this.wall.rotation.y = -Math.PI / 2; this.draw(); this.near_ = P.mesh(new THREE.PlaneGeometry(9, 5), P.track(new THREE.MeshBasicMaterial({ color: 0x14100e, side: THREE.DoubleSide, fog: false })), 333.6, 1.6, 1.62, this.inn);
  }
  skin(A: Ch7Art) { A.skin(this.peek, [['v_peek', 'solid']]); A.skin(this.rail, [['v_rail', 'solid']]); A.skin(this.lampG, [['v_lamp', 'solid']]); }
  private slot(k: number) { const i = this.s.cards[k]; return i < 0 ? -1 : SHADOW.SLOT[i]; }
  get right() { return this.s.cards.every((v, k) => v === SHADOW.WANT[k]); }
  restore() { this.won = this.fin ? 1 : 0; this.sel = 0; this.key_ = ''; }
  enter() {
    const P = this.P; 
    this.sel = Math.max(0, this.s.cards.findIndex((v) => v < 0)); P.post('jiaxun', { at: this.stand[0], pose: 'observe', look: [17.6, -52.6] }); P.g.actors.jiaxun.holding = true; P.pins.set('jiaxun', '我在看墙，走不开。'); P.place('jiashuo', [332.2, 0.6], Math.PI); P.sw('jiaxun');
    P.talk([['jiaxun', '里面有一面墙，刻着三个图案。', 2.6], ['jiashuo', '哥哥，这里有灯，还有纸片！', 2.4], ['jiaxun', '让影子和图案一样大。', 2.4], ['jiashuo', '墙在我后面，我看不见。', 2.4], ['jiaxun', '我看得见，我来告诉你。', 2.2]]);
  }
  leave() { super.leave(); this.S.round(0); const P = this.P; this.dim(0xffffff); P.pins.delete('jiaxun'); P.unpost('jiaxun'); P.place('jiashuo', this.stand[1], 0); if (P.g.active === 'jiashuo') P.snapCam(); }
  away() { return false; }
  /** 甲溯站在哪个卡口前面 */
  private front(): number { const x = this.P.local(this.P.g.actors.jiashuo).x; let b = 0; SLOTX.forEach((v, i) => { if (Math.abs(v - x) < Math.abs(SLOTX[b] - x)) b = i; }); return Math.abs(SLOTX[b] - x) < 0.6 ? b : -1; }
  e() {
    const P = this.P, s = this.s; if (this.won) return true; if (P.g.active === 'jiaxun') { this.S.quit(); return true; } const i = this.front(); if (i < 0) { P.now('jiashuo', '再靠近木架一点。', 1.8); return true; }
    const was = s.cards.indexOf(i); P.snd.tick(); if (was === this.sel) { s.cards[was] = -1; P.save(); P.now('jiashuo', `把${CNAME[was]}拿下来了。`, 1.4); return true; } if (was >= 0) s.cards[was] = -1; s.cards[this.sel] = i; P.save(); P.snd.cog(); const k = this.sel, d = SHADOW.SLOT[i], w = SHADOW.SLOT[SHADOW.WANT[k]]; P.g.ui.clearLines();
    if (d === w) { P.progress(); P.now('jiaxun', `${CNAME[k]}对上了，一样大！`, 1.8); } else { P.err(); P.now('jiaxun', d < w ? `${CNAME[k]}的影子太大了。` : `${CNAME[k]}的影子太小了。`, 1.8); } if (this.right) { this.solved(); return true; } const n = s.cards.findIndex((v) => v < 0); if (n >= 0 && d === w) this.sel = n; return true;
  }
  q() { const P = this.P; if (P.g.active !== 'jiashuo' || this.won) return false; this.sel = (this.sel + 1) % 3; P.snd.tick(); P.now('jiashuo', `这次放${CNAME[this.sel]}。`, 1.2); return true; }
  private solved() {
    const P = this.P; this.won = 0.01; P.snd.glow(); P.play([[1.3, () => P.now('jiaxun', '三个都一样大！小门开了！', 2.2)], [3.6, () => P.now('jiashuo', '哥哥，我没看见，可是放对了！', 2.6)], [6.2, () => P.now('jiaxun', '我看见了，是你放的。', 2.2)], [8.5, () => { P.unpost('jiaxun'); P.pins.delete('jiaxun'); P.place('jiashuo', this.stand[1], 0.3); this.S.round(0); P.sw('jiaxun'); P.resetCam(); this.S.got(this, V(17.6, 1.25, -52.1), () => { this.s.lamp = true; P.save(); P.now('jiashuo', '这盏投影灯，我们带上吧！', 2.2); P.then('jiaxun', '没事的时候，按 Q 开灯。', 2.6); }); }]]);
  }
  update(dt: number) {
    const P = this.P, a = P.g.active; this.hint = Math.max(0, this.hint - dt); if (P.g.cinematic) return; if (this.won > 0.9 && P.g.actors.jiashuo.pos.x - P.O.x < 200) { this.S.markAt = null; this.S.round(0); return; }
    const out = (this.out = a === 'jiaxun' || this.won > 0), Y = P.g.actors.jiashuo; if (!out && !Y.root.visible) { Y.root.visible = true; any(Y).occT = 0; } this.S.round(out ? 45 : 0); this.near_.visible = true; if (out) P.view(V(331.95, 1.62, 0.5), V(WX, 1.5, -0.02), 0); else P.view(V(334.95, 2.05, 1.55), V(332.95, 0.74, -0.62), 0.9); this.dim(0xb3a78f); const i = a !== 'jiashuo' ? -1 : this.hint > 0 ? SHADOW.WANT[this.sel] : this.front(); this.ghostAt = i >= 0 && this.s.cards[this.sel] !== i ? i : -1; this.S.markAt = i >= 0 ? [SLOTX[i], 0.45] : null;
  }
  /** 主线的两个转盘上也有叶子、星星、月亮：做这道题时压暗，不抢眼 */
  private dim(c: number) { for (const g of any(this.P.isle.gear).dials) g.traverse((o: any) => { if (o.isMesh && o.material.isMeshBasicMaterial) o.material.color.setHex(c); }); }
  private out = false; private hd = V(0, 0, 0); private ghosts: THREE.Mesh[] = []; private ghostAt = -1;
  /** 从小窗看墙时，弟弟和纸片正好挡在中间，先不画 */
  late() { if (this.out && this.P.g.actors.jiashuo.pos.x - this.P.O.x > 200) this.P.gone.add('jiashuo'); }
  /** 墙上：灯光照亮的一片、刻着的三个轮廓、三个影子 */
  private draw() {
    const c = this.wc; if (!c) return; const K = 448 / WW, X = (z: number) => 224 + z * K, Y = (y: number) => 512 - y * K; c.save(); c.fillStyle = '#3a3448'; c.fillRect(0, 0, 448, 512); const g = c.createRadialGradient(X(LZ), Y(1.6), 30, X(LZ + 0.2), Y(1.6), 330); g.addColorStop(0, '#ffe6ae'); g.addColorStop(0.6, '#f3c987'); g.addColorStop(0.86, '#a9805e'); g.addColorStop(1, 'rgba(70,58,74,0)'); c.fillStyle = g; c.fillRect(0, 0, 448, 512); c.strokeStyle = 'rgba(110,78,54,.20)'; c.lineWidth = 3; for (let y = 0; y < 8; y++) { c.beginPath(); c.moveTo(0, y * 64); c.lineTo(448, y * 64); c.stroke(); for (let x = 0; x < 5; x++) { c.beginPath(); c.moveTo(x * 112 + (y % 2) * 56, y * 64); c.lineTo(x * 112 + (y % 2) * 56, y * 64 + 64); c.stroke(); } }
    const at = (k: number, M: number): [number, number, number] => { const r = (CARD / 2) * M * 0.94, e = r * 1.03, z = LZ + LANE[k][0] * M, y = LY + LANE[k][1] * M; return [X(Math.max(-WW / 2 + e, Math.min(WW / 2 - e, z))), Y(Math.max(e, Math.min(WH - e, y))), r * K]; }; /* 影子再大也留在墙上，看得出是哪一张 */ for (let k = 0; k < 3; k++) { const d = this.pos[k]; if (d <= 0) continue; const M = SHADOW.WALL / d, [x, y, r] = at(k, M); c.filter = `blur(${(M * 0.7).toFixed(1)}px)`; c.fillStyle = 'rgba(46,34,58,.80)'; shapeOf(c, k, x, y, r); c.fill(); c.filter = 'none'; if (Math.abs(d - SHADOW.SLOT[SHADOW.WANT[k]]) > 0.05) { c.lineJoin = 'round'; c.lineWidth = 5; c.strokeStyle = 'rgba(196,150,220,.85)'; shapeOf(c, k, x, y, r); c.stroke(); } }
    for (let k = 0; k < 3; k++) { const M = SHADOW.WALL / SHADOW.SLOT[SHADOW.WANT[k]], [x, y, r] = at(k, M), ok = Math.abs(this.pos[k] - SHADOW.SLOT[SHADOW.WANT[k]]) < 0.05; c.lineJoin = 'round'; c.lineWidth = 9; c.strokeStyle = ok ? 'rgba(255,240,170,.95)' : 'rgba(255,246,222,.75)'; shapeOf(c, k, x, y, r); c.stroke(); c.lineWidth = 4; c.setLineDash(ok ? [] : [13, 9]); c.strokeStyle = ok ? '#e88a10' : '#8a4a20'; shapeOf(c, k, x, y, r); c.stroke(); c.setLineDash([]); }
    if (this.won > 0) { const u = Math.min(1, this.won), x = X(0.95), y = Y(0.62); c.fillStyle = '#2f6f74'; c.beginPath(); c.roundRect(x - 44, y - 52, 88, 104, 14); c.fill(); const q = c.createRadialGradient(x, y, 4, x, y, 60); q.addColorStop(0, `rgba(190,255,244,${u})`); q.addColorStop(1, 'rgba(80,220,200,0)'); c.fillStyle = q; c.beginPath(); c.roundRect(x - 40, y - 48, 80, 96, 12); c.fill(); c.fillStyle = `rgba(230,255,250,${u})`; c.beginPath(); c.moveTo(x, y - 30); c.lineTo(x + 16, y); c.lineTo(x, y + 30); c.lineTo(x - 16, y); c.closePath(); c.fill(); c.fillStyle = '#8a6446'; c.beginPath(); c.roundRect(x - 44 - 84 * u, y - 52, 88, 104, 14); c.fill(); c.lineWidth = 4; c.strokeStyle = '#5a3d24'; c.stroke(); } c.restore(); this.wt.needsUpdate = true;
  }
  show(on: boolean) { super.show(on); this.inn.visible = this.S.on === (this as Quest); }
  anim(dt: number, t: number) {
    if (this.S.on !== (this as Quest)) return; if (this.won > 0 && this.won < 1) this.won = Math.min(1, this.won + dt * 0.8); this.lampG.visible = !this.s.lamp || !this.fin; const me = this.P.local(this.P.g.actors.jiashuo);
    this.cards.forEach((o, k) => { const d = this.slot(k), to = d < 0 ? 0 : d; this.pos[k] = to === 0 ? Math.max(0, this.pos[k] - dt * 20) : this.pos[k] === 0 ? to : this.pos[k] + (to - this.pos[k]) * Math.min(1, dt * 9); if (d >= 0) { o.position.set(LX + this.pos[k] * 0.5, LY, LZ); o.scale.setScalar(1); o.rotation.y = 0; } else { const hold = k === this.sel; o.position.set(hold ? me.x + 0.24 : LX - 0.62, hold ? me.y + 0.62 : 1.0, hold ? me.z - 0.32 : LZ + 0.1 + k * 0.2); o.rotation.y = Math.PI / 2 + (hold ? 0.3 + Math.sin(t * 2) * 0.1 : 0); o.scale.setScalar(hold ? 1 : 0.8); } });
    { const k = this.sel, Y = this.P.g.actors.jiashuo; if (!this.out && !this.won && this.s.cards[k] < 0 && Y.model) { this.P.keepPose('jiashuo'); if (carry(Y, 1, Math.sin(t * 2) * 0.4, this.hd)) { this.inn.worldToLocal(this.cards[k].position.copy(this.hd)); this.cards[k].position.y += LY - 0.78; } } } // 纸片的小木杆握在手里
    this.ghosts.forEach((o, k) => { const on = !this.out && !this.won && this.ghostAt >= 0 && k === this.sel; o.visible = on; if (on) { o.position.set(SLOTX[this.ghostAt], LY + LANE[k][1], LZ + LANE[k][0]); (o.material as THREE.MeshBasicMaterial).opacity = 0.72 + Math.sin(t * 5) * 0.26; o.scale.setScalar(1.12); } });
    this.cards.forEach((o, k) => { ((o.children[0] as THREE.Mesh).material as THREE.MeshBasicMaterial).opacity = this.ghostAt >= 0 && k !== this.sel && this.s.cards[k] === this.ghostAt ? 0.36 : 1; o.visible = !this.out && (this.s.cards[k] >= 0 || k === this.sel); });
    const key = this.pos.map((v) => v.toFixed(2)).join() + this.won.toFixed(2); if (key !== this.key_) { this.key_ = key; this.draw(); }
  }
  step(): Step { return this.won ? 'watch' : 'v_shade'; }
  target(): XZ | null { return null; } // 不用光柱，会挡住墙；第三级提示时脚下有亮圈
  task(st: Step): Task {
    if (st === 'watch') return { title: '影子都对上了', tip: '看看墙上的小门' }; const P = this.P, i = this.front(), ok = this.s.cards.map((v, k) => v === SHADOW.WANT[k]); return { title: '让影子和图案一样大', tip: P.g.active === 'jiaxun' ? '看好了，按 [2] 让甲溯放' : i < 0 ? '走到木架旁边' : this.s.cards[this.sel] === i ? `把${CNAME[this.sel]}拿下来，按 [E]` : `把${CNAME[this.sel]}插在这里，按 [E]`, list: ok.map((d, k) => ({ done: d, text: `${CNAME[k]}：${this.s.cards[k] < 0 ? '还没放' : d ? '一样大' : SHADOW.SLOT[this.s.cards[k]] < SHADOW.SLOT[SHADOW.WANT[k]] ? '太大了' : '太小了'}` })) };
  }
  keys(k: [string, string][]) { if (this.won) return; if (this.P.g.active === 'jiaxun') k.push(['E', '先不看了']); else { const i = this.front(); if (i >= 0) k.push(['E', this.s.cards[this.sel] === i ? '拿下来' : '插上去']); k.push(['Q', '换一张纸片']); } }
  help() { this.hint = 14; const k = this.s.cards.findIndex((v, i) => v !== SHADOW.WANT[i]); if (k >= 0) this.sel = k; if (this.P.g.active !== 'jiashuo') this.P.sw('jiashuo'); }
  locked() { return this.won > 0; }
}
