// T9：三座塔。三页日记合起来才推得出先后（鹿 → 熊 → 狐狸）→ 三个人自己走到塔边 → 甲寻第一次喊口令：水流到哪座塔，就喊哪座，横条变红按 F。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import type { Ch6Play } from './chapter6_play';
import { CALL, FOX_HOLE, GIANT, LOW_Y, TOWERS, Y1, Y2, type XZ } from './ch6_layout';
import type { Part, Step } from './ch6_state';
import { orderPanel, PIC } from './ch6_reason';

export const PAGES = ['熊塔要等别的塔送水来，不能第一个开。', '水先到鹿塔，再到狐狸塔。', '熊塔开好以后，还有一座塔在等水。'];
const WHERE = [1, 2, 0], NAME = ['鹿塔', '熊塔', '狐狸塔'], SHOUT = ['鹿——！', '熊——！', '狐狸——！'], COL = [0xd9a441, 0xa5372b, 0x4f7fa8], LEG = 2.4;
export class Towers implements Part {
  stages: Part['stages'] = ['towers']; private sheets: THREE.Mesh[] = []; private wheels: THREE.Group[] = []; private pipes: { on: THREE.Mesh; len: number; a: XZ; b: XZ }[] = []; private lights: THREE.Mesh[] = []; run: { i: number; t: number; back: number } | null = null; private rot = [0, 0, 0]; private ringT = 0; private ring: THREE.Mesh;
  constructor(private P: Ch6Play) {
    TOWERS.forEach((T, i) => {
      const [x, z] = T.at, w = P.std(COL[i]); P.still(P.mesh(new THREE.CylinderGeometry(1.15, 1.35, 3.4, 8), w, x, Y1 + 1.7, z)); P.still(P.mesh(new THREE.ConeGeometry(1.75, 1.2, 8), P.std(0x5a4334), x, Y1 + 4, z)); P.still(P.mesh(new THREE.ConeGeometry(1.35, 0.7, 8), P.std(0xf4f8fc), x, Y1 + 4.4, z)); P.still(P.box(x, Y1 + 5, z, 0.07, 1.1, 0.07, 0x3a2a22)); P.col(x, Y1 + 1.6, z, 2.4, 3.6, 2.4);
      P.sign((c) => { c.fillStyle = '#b98f58'; c.beginPath(); c.roundRect(4, 8, 248, 154, 24); c.fill(); c.fillStyle = '#fdf6e4'; c.beginPath(); c.roundRect(4, 2, 248, 150, 24); c.fill(); c.fillStyle = '#19334d'; c.font = '700 74px "QHD Round", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(NAME[i], 128, 80); }, 256, 168, 0.95, x, Y1 + 6, z);
      // 阀轮
      const g = new THREE.Group(), low = T.id === 'fox'; g.position.set(x, Y1 + (low ? 0.62 : 1.05), z + 1.42); P.root.add(g); const r = T.id === 'bear' ? 0.52 : low ? 0.27 : 0.36; P.mesh(new THREE.TorusGeometry(r, 0.05, 8, 22), P.std(0x59656e), 0, 0, 0, g); for (let k = 0; k < 3; k++) { const s = P.box(0, 0, 0, r * 2, 0.06, 0.05, 0x59656e, 0, g); s.rotation.z = (k * Math.PI) / 3; } P.merge(g); this.wheels.push(g);
      const l = P.mesh(new THREE.SphereGeometry(0.17, 12, 8), P.glow(0x9aa7b2), x, Y1 + 3, z + 1.35); this.lights.push(l);
      const [a, b] = T.page; P.still(P.box(a, Y1 + 0.5, b, 0.12, 1, 0.12, 0x6b4c3a)); P.still(P.box(a, Y1 + 1.02, b, 0.7, 0.06, 0.55, 0x8a6446)); P.col(a, Y1 + 0.5, b, 0.6, 1.2, 0.5); this.sheets.push(P.box(a, Y1 + 1.07, b, 0.46, 0.02, 0.38, 0xfdf6e4, 0x8a7a50));
    });
    // 狐狸塔的矮洞：顶只有 1.14 米高
    { const [x0, x1, z0, z1] = FOX_HOLE, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2; P.still(P.box(cx, Y1 + LOW_Y + 0.14, cz, x1 - x0 + 0.3, 0.28, z1 - z0, 0x6b4c3a)); P.still(P.box(cx, Y1 + LOW_Y + 0.34, cz, x1 - x0 + 0.4, 0.14, z1 - z0 + 0.1, 0xf4f8fc)); for (const x of [x0, x1]) { P.still(P.box(x, Y1 + LOW_Y / 2, cz, 0.18, LOW_Y, z1 - z0, 0x8a6446)); P.col(x, Y1 + 0.6, cz, 0.18, 1.4, z1 - z0); } P.col(cx, Y1 + LOW_Y + 0.6, cz, x1 - x0, 1.2, z1 - z0); }
    // 水渠：山顶 → 鹿 → 熊 → 狐狸 → 山下
    const path: [XZ, XZ][] = [[[-9, -20], TOWERS[0].at], [TOWERS[0].at, TOWERS[1].at], [TOWERS[1].at, TOWERS[2].at], [TOWERS[2].at, [19.5, 0]]]; const wood = 0x8a6446;
    for (const [a, b] of path) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), r = Math.atan2(b[0] - a[0], b[1] - a[1]), mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, y = Y1 + 2.7; for (const [o, h, w] of [[-0.24, 0.22, 0.07], [0.24, 0.22, 0.07], [0, 0.06, 0.52]]) { const q = P.still(P.box(mx + Math.cos(r) * o, y + (o ? 0.1 : 0), mz - Math.sin(r) * o, w, h, L, wood)); q.rotation.y = r; } const m = P.mesh(new THREE.BoxGeometry(0.4, 0.09, L), P.std(0x3f9ad4, 0x1c5f8c, 0.5), mx, y + 0.08, mz); m.rotation.y = r; m.visible = false; this.pipes.push({ on: m, len: L, a, b }); }
    P.still(P.mesh(new THREE.CylinderGeometry(0.75, 0.85, 0.36, 12), P.std(0x8b97a1), CALL[0], Y1 + 0.12, CALL[1])); { const g = new THREE.RingGeometry(0.95, 1.1, 32); g.rotateX(-Math.PI / 2); this.ring = P.mesh(g, P.glow(0xff9020, 0.8), CALL[0], Y1 + 0.05, CALL[1]); this.ring.visible = false; }
    // 大门到三座塔的水渠（桥边上），最后开门时亮起来
    void GIANT; void Y2;
  }
  restore() { const P = this.P, s = P.s; this.run = null; this.sheets.forEach((o, i) => { o.visible = !s.pages.includes(WHERE[i]); }); if (s.stage === 'towers' && s.order) this.man(true); this.paint(); }
  /** 三个人各就各位 */
  private man(now = false) { const P = this.P; for (const T of TOWERS) { P.post(T.who, { at: T.st, pose: 'push', look: T.at }); if (now) { P.place(T.who, T.st, Math.PI); P.g.actors[T.who].holding = true; } } }
  private paint() { const n = this.P.past('towers') ? 3 : this.P.s.valves; this.lights.forEach((l, i) => (l.material as THREE.MeshBasicMaterial).color.setHex(i < n ? 0x53d17a : 0x9aa7b2)); }
  private pageAt() { return TOWERS.findIndex((T, i) => this.sheets[i].visible && this.P.dist(T.page) < 1.7); }
  private read(i: number) {
    const P = this.P, s = P.s, k = WHERE[i]; P.g.leader.pickUp(this.sheets[i]); s.pages.push(k); this.sheets[i].visible = false; P.snd.good(); P.save(); P.bag(); P.progress(); P.now('paipai', `「${PAGES[k]}」`, 3.4);
    if (s.pages.length === 1) P.then('paipai', '字写得好大，角上有个大手指印。', 2.6); if (s.pages.length === 3) P.talk([['paipai', '最后还写着：门又响了，我得快回去。', 3], ['jiashuo', '是谁写的？手指头这么大！', 2], ['tangtuan', '先想三座塔。哪座先开呢？', 2.4]]);
  }
  private think() {
    const P = this.P, bad = (p: number[]) => { const o = (t: number) => p.indexOf(t); return o(1) === 0 ? '熊塔要等水，不能第一个开。' : o(2) < o(0) ? '水先到鹿塔，再到狐狸塔。' : '熊塔开好以后，还有一座塔在等水。'; };
    orderPanel(P, { name: '推理本：先开哪座塔', ask: '三页日记合起来想。', clues: [0, 1, 2].map((k) => PAGES[k]), cards: [{ svg: PIC.deer, name: '鹿塔' }, { svg: PIC.bear, name: '熊塔' }, { svg: PIC.fox, name: '狐狸塔' }], slots: ['第一', '第二', '第三'], right: [0, 1, 2], why: bad, done: () => {
      P.s.order = true; P.save(); this.man(); P.setSquad(P.g.squad, 'jiaxun'); P.now('tangtuan', '先鹿塔，再熊塔，最后狐狸塔！', 2.6); P.talk([['tangtuan', '熊塔的轮子最重，我去。', 2], ['jiashuo', '狐狸塔的洞好矮，我钻得进去！', 2.4], ['paipai', '鹿塔的小字盖着冰花，我看得清。', 2.6], ['jiaxun', '那……口令，我来喊。', 2.2]]);
    } });
  }
  private start() { const P = this.P; P.g.ui.clearLines(); this.run = { i: P.s.valves, t: -0.6, back: 0 }; P.snd.water({ at: TOWERS[Math.min(2, P.s.valves)].at }); P.now('jiaxun', P.s.vfails ? '再来！看着水！' : '水来了！看我喊！', 1.2); }
  private win() { return this.P.s.vfails >= 3 ? 1 : 0.6; }
  private miss(early: boolean) { const P = this.P, r = this.run!; P.s.vfails++; P.err(); P.save(); r.back = 1.4; P.snd.soft(); P.bar(null); P.now('jiaxun', early ? '早了一点，水还没到。没关系！' : '慢了一点，水流回来了。没关系！', 1.8); }
  update(dt: number) {
    const P = this.P, s = P.s, r = this.run; if (!r) return; if (r.back > 0) { r.back -= dt; r.t = Math.max(0, r.t - dt * 1.9); if (r.back <= 0) { r.t = 0; P.now('jiaxun', SHOUT[r.i], 1); } return; }
    const was = r.t; r.t += dt; if (was < 0 && r.t >= 0) P.now('jiaxun', SHOUT[r.i], 1); if (r.t < 0) return; const w = this.win(), red = Math.abs(r.t - LEG) <= w; P.bar(red ? `开${NAME[r.i]}！` : `水正流向${NAME[r.i]}`, r.t / LEG, 'jiaxun', 'F', red); if (r.t > LEG + w) this.miss(false);
  }
  private open() {
    const P = this.P, s = P.s, r = this.run!; P.bar(null); s.valves = r.i + 1; P.snd.valve({ at: TOWERS[r.i].at }); P.snd.good(); this.paint(); P.save(); P.progress(); if (s.valves < 3) { r.i++; r.t = 0; P.now('jiaxun', SHOUT[r.i], 1); return; }
    this.run = null; P.g.ui.clearLines(); P.snd.water({ at: TOWERS[2].at }); P.arrive.wheel(5); P.shot([-8, 9.5, 1], [-3, 8.6, 1.6], [3, 2.6, -11], 4.6); P.play([[0.3, () => P.now('jiaxun', '开了！全都开了！', 1.8)], [2.3, () => { P.snd.horn(); P.now('hanhan', '（喇叭里）水车动了！……又停了。', 2.6); }], [4.7, () => {
      P.clearPosts(); P.sh.gate('wheel2', true); P.sh.gate('bridge', true); P.goto('bridge'); P.setSquad(P.g.squad, 'jiaxun'); P.look(0); P.talk([['tangtuan', '刚才只是水箱里剩的一点水。', 2.4], ['tangtuan', '大水还在山顶。得过桥去看。', 2.4], ['jiashuo', '哥哥，你刚才喊得好响！', 2], ['jiaxun', '……是吗？那，跟紧我。', 2]]); }]]);
  }
  f() {
    const P = this.P, r = this.run; if (r) { if (r.back > 0 || r.t < 0) return true; if (Math.abs(r.t - LEG) <= this.win()) this.open(); else this.miss(true); return true; }
    if (!P.s.order) { P.now(P.g.active, '先想好哪座塔先开。', 1.8); return true; } if (P.g.active !== 'jiaxun') { P.now(P.g.active, '这次口令，甲寻来喊。', 1.8); P.err(); return true; }
    if (P.dist(CALL) > 1.7) { P.now('jiaxun', '站到中间的石头上，大家才看得见我。', 2.4); return true; } if (!TOWERS.every((T) => P.manned(T.who))) { P.now('jiaxun', '等一等，他们还没站好。', 1.8); return true; } this.start(); return true;
  }
  q() { const P = this.P, s = P.s, w = P.g.active; if (s.order || w !== 'tangtuan') return false; if (s.pages.length < 3) { P.now(w, '三页日记，还没找齐。', 1.8); P.err(); } else this.think(); return true; }
  e() { const P = this.P, i = this.pageAt(); if (i >= 0) { this.read(i); return true; } if (P.s.order && P.dist(CALL) < 1.7) return this.f(); return false; }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, past = P.past('towers'), n = past ? 3 : s.valves, r = this.run; this.wheels.forEach((g, i) => { const to = i < n ? 5 : 0; this.rot[i] += (to - this.rot[i]) * Math.min(1, dt * 1.6); g.rotation.z = this.rot[i]; });
    const flow = P.s.open; this.pipes.forEach((p, i) => { const k = flow ? 1 : past ? 0 : i < n ? 1 : r && r.i === i ? Math.max(0, Math.min(1, r.t / LEG)) : 0; p.on.visible = k > 0.01; p.on.scale.z = Math.max(0.01, k); const u = k / 2; p.on.position.x = p.a[0] + (p.b[0] - p.a[0]) * u; p.on.position.z = p.a[1] + (p.b[1] - p.a[1]) * u; });
    this.ringT += dt; this.ring.visible = s.stage === 'towers' && s.order && !r && P.dist(CALL) > 1.2; this.ring.scale.setScalar(1 + Math.sin(t * 3) * 0.05); for (const o of this.sheets) if (o.visible) o.position.y = Y1 + 1.09 + Math.sin(t * 2.4) * 0.02;
  }
  locked() { return !!this.run; }
  step(): Step { const s = this.P.s; return s.pages.length < 3 ? 'pages' : !s.order ? 'plan' : this.run ? 'valve' : 'call'; }
  target(st: Step): XZ | null { if (st === 'pages') { const i = this.sheets.findIndex((o) => o.visible); return i < 0 ? null : TOWERS[i].page; } return st === 'call' ? CALL : null; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'pages') return { title: '三座塔里的日记', tip: this.pageAt() >= 0 ? '按 [E] 读这页日记' : '走到塔边的小桌旁', n: [s.pages.length, 3, '日记'] }; if (st === 'plan') return { title: '先开哪座塔？', tip: P.next('tangtuan', '按 [Q] 打开推理本') };
    return { title: '一座一座开', tip: st === 'valve' ? '水流到了，横条变红就按 [F]' : P.next('jiaxun', P.dist(CALL) < 1.7 ? '按 [F] 喊口令' : '站到中间的石头上'), list: [0, 1, 2].map((i) => ({ done: s.valves > i, who: TOWERS[i].who, text: '开' + NAME[i] })) };
  }
  fNow() { const r = this.run; return r ? r.back <= 0 && Math.abs(r.t - LEG) <= this.win() : this.P.s.order && this.P.g.active === 'jiaxun' && this.P.dist(CALL) < 1.7; }
  keys(k: [string, string][]) { const P = this.P, s = P.s; if (this.run) { k.push(['F', '开']); return; } if (this.pageAt() >= 0) k.push(['E', '读日记']); if (s.pages.length === 3 && !s.order && P.g.active === 'tangtuan') k.push(['Q', '想一想']); if (s.order && P.g.active === 'jiaxun' && P.dist(CALL) < 1.7) k.push(['F', '喊口令']); }
}
