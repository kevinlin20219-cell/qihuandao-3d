// T12 后半：水来了，结案。汤团把四张卡片排好讲给大家听 → 派派把日记拿给石巨人，手指印对上了，掌机也回来了 → 走进大门看水源池，极光亮起来。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { FOUR, GIANT, HOME, STONE, VIEW, Y1, Y2, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { orderPanel, PIC } from './ch6_reason';

export const STONE_TEXT = '他丢下最喜欢的游戏机，抓住了弟弟。我们都看见了。', GIANT_AT: XZ = [-4.9, -69.6];
/** 极光这一段放几秒；按 Enter 可以跳过 */
const AUR = 13.5;
export class Water implements Part {
  stages: Part['stages'] = ['water', 'done']; private pool: THREE.Mesh; private runs: { o: THREE.Mesh; a: THREE.Vector3; b: THREE.Vector3; at: number }[] = []; private flow = 0; private toy: THREE.Mesh; private shown = false; private ending = false; private falls: THREE.Mesh; private inn = false;
  constructor(private P: Ch6Play) {
    const m = P.track(new THREE.MeshStandardMaterial({ color: 0x3f9ad4, emissive: 0x1c5f8c, emissiveIntensity: 0.55, roughness: 0.15 })); this.pool = P.mesh(new THREE.CircleGeometry(12.5, 40), m, 0, Y2 - 0.5, -94); this.pool.rotation.x = -Math.PI / 2; this.pool.scale.y = 0.86;
    // 天上的水渠：大门 → 云桥两边的水管 → 三座塔
    const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), seg: [THREE.Vector3, THREE.Vector3][] = [[V(11.9, Y2 + 3.5, -74.9), V(11.9, Y2 + 3.2, -58.2)], [V(11.9, Y2 + 3.2, -58.2), V(4.2, Y2 + 2.9, -57.4)], [V(4.2, Y2 + 2.9, -57.4), V(3.1, Y2 + 2.95, -25)], [V(3.1, Y2 + 2.95, -25), V(-9, Y1 + 2.8, -20)]];
    seg.forEach(([a, b], i) => { const L = a.distanceTo(b), o = P.mesh(new THREE.BoxGeometry(0.5, 0.2, L), m, 0, 0, 0); o.visible = false; o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), b.clone().sub(a).normalize()); this.runs.push({ o, a, b, at: i }); });
    this.falls = P.mesh(new THREE.BoxGeometry(5.6, 0.1, 2.2), m, 0, Y2 - 0.1, -83.2); this.falls.visible = false;
    { const [x, z] = STONE; const o = P.still(P.mesh(new THREE.DodecahedronGeometry(0.62, 1), P.std(0x8b97a1), x, Y2 + 0.5, z)); o.scale.set(1, 1.25, 0.6); P.still(P.box(x, Y2 + 0.62, z + 0.4, 0.62, 0.4, 0.05, 0xdfe7ee)); P.col(x, Y2 + 0.6, z, 1, 1.6, 0.8); }
    this.toy = P.box(0, -40, 0, 0.26, 0.06, 0.15, 0x2b3540, 0x2f87c0); this.toy.visible = false;
  }
  dispose() { this.film(false); }
  restore() { this.auT = -1; this.film(false); Object.assign(this.aur, { gain: 1, rise: 1, run: 1, pink: 0.35 }); this.flow = this.P.s.open ? 1 : 0; this.shown = false; this.ending = false; this.toy.visible = false; }
  private case() {
    const P = this.P; orderPanel(P, { name: '推理本：最后一页', ask: '从头讲一遍：先发生什么，后发生什么？', cards: [{ svg: PIC.hold, name: '石巨人来顶门' }, { svg: PIC.cold, name: '天太冷' }, { svg: PIC.flood, name: '水挤在门后' }, { svg: PIC.burst, name: '水管冻裂、堵住' }], slots: ['先', '然后', '接着', '最后'], right: [1, 3, 2, 0],
      why: (p) => { const o = (t: number) => p.indexOf(t); return o(3) < o(1) ? '天太冷，水才会结成冰。' : o(2) < o(3) ? '冰堵住水管，水才挤到门后。' : '水挤在门后，它才要来顶门。'; }, done: () => {
        P.s.closed = true; P.save(); P.now('tangtuan', '天太冷，水管里的水结成了冰。', 2.4); P.talk([['tangtuan', '冰撑裂了水管，还把水堵住了。', 2.6], ['tangtuan', '水流不下山，全挤在门后面。', 2.4], ['tangtuan', '它怕水冲下山，就来顶住门。', 2.4], ['tangtuan', '它没有赶我们。它在保护大家。', 2.6], ['jiaxun', '结案！', 1.4], ['paipai', '这三页日记，要还给它。', 2]]);
      } });
  }
  private thank() {
    const P = this.P, [gx, gz] = [GIANT[0] - 5, GIANT[1]]; P.g.ui.clearLines(); P.shot([-0.6, 5, -66.4], [-1.4, 4.7, -67.4], [gx + 0.3, 4, gz], 13.6); P.place('paipai', [-4.4, -69.8], Math.PI); P.place('jiaxun', [-3, -68.8], Math.PI + 0.4);
    P.play([[0.3, () => P.now('paipai', '大手指印，正好对上了！', 2.2)], [2.7, () => P.now('paipai', '炉火和灯，也是你留给我们的吧？', 2.4)], [5.2, () => { P.s.thanked = true; P.snd.hum({ at: [gx, gz] }); P.now(null, '石巨人慢慢地点了点头。', 2.2); }], [7.6, () => { this.toy.visible = true; this.toy.position.set(gx + 1.1, Y2 + 1.2, gz + 2.2); P.now('jiaxun', '这是……我的游戏机！', 2); }], [9.8, () => { P.now('jiashuo', '哥哥，它帮你捡回来了！', 2); }], [11.8, () => { P.now('jiaxun', '谢谢你。', 1.6); }], [13.6, () => { this.toy.visible = false; P.save(); P.progress(); P.snd.good(); P.look(0); P.talk([['beibei', '门里面有好多水声！', 2], ['tangtuan', '走，去看看水的家！', 2]]); }]]);
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (P.dist(STONE) < 2) { P.now(w, '石头上写着字……', 1.4); P.then('paipai', STONE_TEXT, 4.4); if (!s.stone) { s.stone = true; P.save(); P.talk([['jiashuo', '哥哥，这说的是你！', 1.8], ['jiaxun', '……游戏机哪有你重要。', 2.2]]); } return true; }
    if (s.closed && !s.thanked && P.dist(GIANT_AT) < 2.6) { if (w !== 'paipai') { P.now(w, '日记是派派收着的，她来还。', 2); P.err(); } else this.thank(); return true; }
    if (P.dist([GIANT[0] - 5, GIANT[1]]) < 3.4) { P.now(w, s.thanked ? '你好好休息吧。' : '你辛苦了。', 1.6); return true; } return false;
  }
  q() { const P = this.P, s = P.s; if (P.g.active !== 'tangtuan' || s.closed || s.stage === 'done') return false; this.case(); return true; }
  update() {
    const P = this.P, s = P.s, p = P.local(); if (P.busy || P.panelOpen) return;
    if (p.z < -75.6 !== this.inn) { this.inn = p.z < -75.6; if (this.inn) HOME.forEach((id, i) => P.send(id, [(i - 1.5) * 2.2, -78.2])); }
    if (s.stage === 'done') { if (p.z < -79 && !this.shown) { this.shown = true; P.finish(); } else if (p.z > -76) this.shown = false; return; }
    if (s.closed && s.thanked && p.z < -79.2 && !this.ending) this.end();
  }
  private end() {
    const P = this.P; this.ending = true; P.g.ui.clearLines(); P.shot([0, 5.3, -71.2], [0, 5.6, -73.6], [0, 8.4, -94], 13); HOME.forEach((id, i) => { P.place(id, [(i - 1.5) * 2.0, -80.9], Math.PI); }); FOUR.forEach((id, i) => { P.place(id, [(i - 1.5) * 2.0 + (i < 2 ? -0.9 : 0.9), -79.5], Math.PI); });
    P.play([[0.4, () => P.now('jiashuo', '天上也有河！', 2)], [2.6, () => { P.snd.water({ at: [0, -84] }); P.now('beibei', '小苗喝到水了。你们看，叶子！', 2.4); P.carry.show(3.2); }], [5.2, () => P.now('hanhan', '水一直往下流，流到大树那里去。', 2.6)], [8, () => P.now('tangtuan', '我以前觉得，力气大才有用。', 2.4)], [10.6, () => P.now('tangtuan', '原来想明白，也是一种力气。', 2.4)], [13, () => this.aurora()]]);
  }
  // ---------- 过关的极光（用户 12-26 22:21：最后过关的时候，留一段极光的动画）----------
  /** 给 ch6_art 画天用：gain 多亮，rise 从山后面升到多高（0…1），run 飘得多快，pink 上沿多少粉紫。平时就挂在那儿；这一段先暗下来，再一条条升起来，铺满整个天 */
  aur = { gain: 1, rise: 1, run: 1, pink: 0.35 }; private auT = -1; private cheered = false;
  /** 看极光的时候，界面、名牌都收起来 */
  private film(on: boolean) { let st = document.getElementById('ch6film'); if (on && !st) { st = document.createElement('style'); st.id = 'ch6film'; st.textContent = 'body>*:not(#view):not(canvas):not(script):not(style){opacity:0!important;pointer-events:none!important;transition:opacity .8s}'; document.head.appendChild(st); } else if (!on) st?.remove(); }
  private aurora() {
    const P = this.P, A = P.g.actors; this.auT = 0; this.cheered = false; this.film(true); P.g.ui.clearLines(); P.snd.shimmer();
    // 八个人站成一排，背对镜头，抬头看天；镜头从人后面慢慢升起、仰上去看满天的光，再落回来：八个人的背影站在极光下面
    const W = (x: number, y: number, z: number) => P.sh.world(x, y, z), T = [0, 0.30, 0.62, 0.86, 1], f = [W(0.9, 4.75, -74.2), W(0.5, 5.5, -75.4), W(-0.4, 7.4, -77.0), W(0, 5.0, -75.4), W(0, 4.9, -75.1)], l = [W(0, 6.4, -92), W(0, 11.0, -96), W(0, 21, -98), W(0, 6.6, -92), W(0, 6.3, -92)], q = (a: THREE.Vector3[], u: number) => { const s = u < T[1] ? 0 : u < T[2] ? 1 : u < T[3] ? 2 : 3, k = (u - T[s]) / (T[s + 1] - T[s]), e = k * k * (3 - 2 * k); return a[s].clone().lerp(a[s + 1], e); };
    const c = { t: 0, dur: AUR, from: f[0].clone(), to: f[0].clone(), look: l[0].clone(), onTick: (u: number) => { c.from.copy(q(f, u)); c.to.copy(c.from); c.look.copy(q(l, u)); } }; P.g.cinematic = c; HOME.forEach((id, i) => P.place(id, [(i - 1.5) * 1.72, -80.9], Math.PI)); FOUR.forEach((id, i) => P.place(id, [[-2.75, -1.32, 1.32, 2.75][i], -79.5], Math.PI)); for (const a of Object.values(A)) a.goal = null;
  }
  private tickAurora(dt: number) {
    const A = this.aur, to = (k: 'gain' | 'rise' | 'run' | 'pink', v: number, r: number) => { A[k] += (v - A[k]) * Math.min(1, dt * r); };
    if (this.auT < 0) { to('gain', this.P.s.stage === 'done' ? 1.15 : 1, 0.8); to('rise', 1, 1); to('run', 1, 1); to('pink', 0.35, 0.6); return; }
    this.auT += dt; const t = this.auT; if (t < 1.5) { to('gain', 0, 4); to('run', 2, 3); if (t > 1.35) A.rise = 0; } else { const k = Math.min(1, (t - 1.5) / 5.5); A.rise = k * k * (3 - 2 * k); to('gain', 1.5 + Math.sin(t * 2.3) * 0.18, 1.6); if (t > AUR - 3.6 && !this.cheered) { this.cheered = true; Object.values(this.P.g.actors).forEach((a, i) => setTimeout(() => { if (this.watching) a.playOnce('cheer'); }, i * 130)); this.P.snd.good(); } to('run', 7, 1); to('pink', 1, 0.5); } if (t >= AUR || (t > 1.5 && this.P.g.input.pressed('Enter'))) { this.auT = -1; this.film(false); this.P.g.cinematic = null; this.ending = false; this.shown = true; this.P.finish(); }
  }
  /** 正在放极光那一段 */
  get watching() { return this.auT >= 0; }

  anim(dt: number, t: number) {
    this.tickAurora(dt);
    const s = this.P.s; if (s.open && this.flow < 1) this.flow = Math.min(1, this.flow + dt * 0.12); const n = this.runs.length; this.runs.forEach((r) => { const k = Math.max(0, Math.min(1, this.flow * n - r.at)); r.o.visible = k > 0.01; r.o.scale.z = Math.max(0.01, k); r.o.position.lerpVectors(r.a, r.b, k / 2); });
    this.falls.visible = s.open; this.pool.position.y = Y2 - 0.42 + Math.sin(t * 0.9) * 0.04; if (this.toy.visible) this.toy.rotation.y = t;
  }
  step(): Step { const P = this.P, s = P.s; return s.stage === 'done' ? 'done' : this.ending ? 'watch' : !s.closed ? 'case' : !s.thanked ? 'thank' : 'view'; }
  target(st: Step): XZ | null { return st === 'thank' ? GIANT_AT : st === 'view' ? VIEW : null; }
  task(st: Step): Task {
    const P = this.P; if (st === 'case') return { title: '讲一讲这个案子', tip: P.next('tangtuan', '按 [Q] 打开推理本') }; if (st === 'thank') return { title: '把日记还给石巨人', tip: P.next('paipai', P.dist(GIANT_AT) < 2.6 ? '按 [E] 把日记给它' : '走到石巨人旁边') };
    if (st === 'view') return { title: '去看水的家', tip: '走进大石门' }; if (st === 'watch') return { title: '水流回来了！' }; return { title: '第六章完成！', tip: P.s.stone ? '可以到处走走' : '平台边有一块写字的石头' };
  }
  keys(k: [string, string][]) { const P = this.P, s = P.s; if (!s.closed && P.g.active === 'tangtuan') k.push(['Q', '讲给大家听']); if (s.closed && !s.thanked && P.g.active === 'paipai' && P.dist(GIANT_AT) < 2.6) k.push(['E', '给日记']); if (P.dist(STONE) < 2) k.push(['E', '读石头']); }
}
