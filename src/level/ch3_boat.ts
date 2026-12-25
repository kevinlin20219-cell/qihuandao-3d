// S5 + S6：涵涵排座位太急（道歉）→ 小船模型实验 → 听大家想坐哪里、排好座位 → 划船绕过芦苇滩，大鱼游过时一起停桨。
import * as THREE from 'three';
import { ava, ico, type Task } from '../ui2/ui2';
import { seen } from '../ui2/chapter_ui';
import { CHARS, type CharId } from '../data/characters';
import { LAKE, SHORE, type Ch3Play } from './chapter3_play';
import { BOAT_E, CLUMPS, CREW, FISH, LANDING, ROUTE, SEATS, TABLE, TILT_OK, WATER_Y, type Seat, type XZ } from './ch3_layout';
import type { Part, Step } from './ch3_state';
import { balanceTest, boatSvg } from './ch3_tests';
import { sitDrop } from './ch3_pose';

const SEAT_AT: Record<Seat, [number, number]> = { front: [0, 1.25], back: [0, -1.25], left: [-0.62, 0], right: [0.62, 0] }; // 右、前
const SEAT_NAME: Record<Seat, string> = { front: '船头', back: '船尾', left: '左边', right: '右边' };
const WISH: Partial<Record<CharId, { say: string; at: Seat[] }>> = { jiaxun: { say: '想坐船头', at: ['front'] }, tangtuan: { say: '想坐船尾', at: ['back'] }, paipai: { say: '想坐旁边', at: ['left', 'right'] }, hanhan: { say: '想陪派派', at: ['left', 'right'] } };
const BEAT = 0.9, WORDS = ['3', '2', '停'];
interface Ride { d: number; u: number; v: number; k: number; phase: 'row' | 'call' | 'push' | 'wait'; t: number; beat: number; bump: number; told: boolean }
export class Boat implements Part {
  stages: Part['stages'] = ['seat', 'cross'];
  riding: Ride | null = null; boat: THREE.Group; fish: THREE.Group; ring: THREE.Mesh; private roll = 0; private rollTo = 0; private seg: number[] = []; readonly len: number;
  private pick: CharId | null = null; private c = { idle: 9, yaw: 0 };
  constructor(private P: Ch3Play) {
    let L = 0; for (let i = 1; i < ROUTE.length; i++) { const l = Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]); this.seg.push(l); L += l; } this.len = L;
    const b = this.boat = new THREE.Group(); b.name = 'ch3_boat'; P.root.add(b); const wood = 0xa87a48;
    P.box(0, 0.05, 0, 1.5, 0.12, 3.4, wood, 0, b); for (const s of [-1, 1]) P.box(s * 0.85, 0.28, 0, 0.12, 0.45, 3.4, 0x8a6038, 0, b); for (const s of [-1, 1]) P.box(0, 0.28, s * 1.75, 1.5, 0.45, 0.12, 0x8a6038, 0, b);
    for (const k of SEATS) P.box(SEAT_AT[k][0], 0.2, -SEAT_AT[k][1], 0.55, 0.14, 0.4, 0xc99a62, 0, b); P.box(0, 0.9, -1.75, 0.08, 1.2, 0.08, 0x6a4a28, 0, b); P.mesh(new THREE.SphereGeometry(0.14, 10, 8), P.glow(0xffd98a), 0, 1.55, -1.75, b);
    // 小船模型（实验一）
    P.box(TABLE[0], 0.4, TABLE[1], 1.8, 0.8, 1.1, 0x8a6a48); P.col(TABLE[0], 0.5, TABLE[1], 1.8, 1, 1.1); P.box(TABLE[0], 0.88, TABLE[1], 1.2, 0.16, 0.8, 0x6fb0bc, 0x1a4a55); P.box(TABLE[0], 1.02, TABLE[1], 0.35, 0.14, 0.7, 0xb98a52, 0x3a2410);
    for (const c of CLUMPS) for (let i = 0; i < 9; i++) { const p = this.at(c.d + (i % 3 - 1) * 0.5, c.u * 1.35 + (Math.floor(i / 3) - 1) * 0.4); P.mesh(new THREE.ConeGeometry(0.09, 1.7, 4), P.std(0x55784a, 0x14240f), p.x, 0.4, p.z).name = 'ch3_clump'; }
    const f = this.fish = new THREE.Group(); f.name = 'ch3_fish'; P.root.add(f); const fm = P.std(0x7fe9ff, 0x46d8ff, 1.1); { const o = P.mesh(new THREE.SphereGeometry(1, 16, 10), fm, 0, 0, 0, f); o.scale.set(0.8, 0.5, 2.4); const tl = P.mesh(new THREE.ConeGeometry(0.8, 1.4, 4), fm, 0, 0, -2.7, f); tl.rotation.x = Math.PI / 2; tl.scale.set(1.2, 1, 0.3); }
    this.ring = P.mesh(new THREE.TorusGeometry(2.1, 0.07, 6, 40), P.glow(0x8ff0ff, 0.8), 0, WATER_Y + 0.06, 0); this.ring.rotation.x = -Math.PI / 2; this.ring.visible = false; this.dock();
  }
  /** 航线上距起点 d 米、偏右 u 米处 */
  at(d: number, u = 0) { d = Math.max(0, Math.min(this.len - 1e-3, d)); let i = 0; while (i < this.seg.length - 1 && d > this.seg[i]) { d -= this.seg[i]; i++; } const a = ROUTE[i], b = ROUTE[i + 1], k = d / this.seg[i], x = (b[0] - a[0]) / this.seg[i], z = (b[1] - a[1]) / this.seg[i]; return new THREE.Vector3(a[0] + (b[0] - a[0]) * k - z * u, 0, a[1] + (b[1] - a[1]) * k + x * u); }
  dir(d: number) { const a = this.at(d - 1.4), b = this.at(d + 1.4); return b.sub(a).normalize(); }
  private dock() { this.boat.position.set(14, WATER_Y + 0.1, 8.55); this.boat.rotation.set(0, Math.PI / 2, 0, 'YXZ'); }
  restore() {
    const P = this.P, st = P.s.stage; if (st === 'seat') { const ids: CharId[] = ['hanhan', 'tangtuan', 'paipai', 'oudi', ...LAKE]; ids.forEach((id, i) => P.place(id, [9 + (i % 3) * 1.2, 21 + Math.floor(i / 3) * 1.2])); P.place('youyou', [17.5, 18.5], Math.PI); P.place('beibei', [18.6, 18.8], Math.PI); P.setSquad([...SHORE, 'oudi', ...LAKE], 'hanhan'); }
    if (['maze', 'lamps', 'spirit', 'done'].includes(st)) this.beach();
  }
  begin() { const P = this.P; P.look(0); P.setSquad([...SHORE, 'oudi', ...LAKE], 'hanhan'); P.send('youyou', [17.5, 18.5]); P.send('beibei', [18.6, 18.8]); P.then('youyou', '我们把营火看好了，也来帮忙！', 2.4); P.then('hanhan', '灯塔在湖对面，东边码头有一条小船。', 2.6); }
  // ---------- 道歉（用户定：约 40 秒，派派只红眼眶、不哭，涵涵当场道歉） ----------
  private sorry() {
    const P = this.P; P.s.sorry = true; P.save(); P.progress(); this.rollTo = 0.2;
    const L: [CharId | null, string, number][] = [['hanhan', '船只有四个座位，要分两趟。汤团坐左边，派派坐右边，快点快点！', 4.9], ['paipai', '船……船歪了，我怕……', 3.7], ['hanhan', '派派，你太慢了！', 2.9], [null, '（派派低下头，眼眶红了。大家都不说话了。）', 4.9], ['tangtuan', '涵涵……', 2.4], ['hanhan', '……对不起，派派。是我太急了。', 4.4], ['hanhan', '不是你慢，是我没排好。', 3.7], ['paipai', '……嗯。我刚才是真的有点怕。', 3.9], ['jiaxun', '那边桌上有个小船模型。先试试怎么坐才不歪？', 4.4], ['hanhan', '好。这一次，我先问大家想坐哪里。', 4.8]];
    P.g.ui.clearLines(); for (const [w, t, d] of L) P.then(w, t, d);
  }
  // ---------- 排座位 ----------
  tilt() { const s = this.P.s.seats, w = (k: Seat) => (s[k] ? CHARS[s[k]!].weight : 0); return w('left') - w('right'); }
  private seatPanel(msg = '') {
    const P = this.P, s = P.s.seats, n = SEATS.filter((k) => s[k]).length, t = this.tilt(), bad = Math.abs(t) > TILT_OK, who = (k: Seat) => (s[k] ? CHARS[s[k]!].name : ''); if (!this.pick) this.pick = CREW.find((id) => !SEATS.some((k) => s[k] === id)) ?? null;
    const side = (k: Seat) => (s[k] ? [who(k), CHARS[s[k]!].weight] as [string, number] : null), at = (id: CharId) => SEATS.find((k) => s[k] === id), XY: Record<Seat, [number, number]> = { front: [50, 21], back: [50, 80], left: [27, 51], right: [73, 51] };
    const say = msg || (n < 4 ? (this.pick ? `${CHARS[this.pick].name}坐哪里？点船上的座位。` : '四个人都要坐好。') : bad ? this.pick ? `让${CHARS[this.pick].name}坐哪里？点船上的座位。` : `船往${t > 0 ? '左' : '右'}边歪，会翻的！先点一个人，再点新座位。` : '船稳稳的，可以出发了！');
    P.panel('谁坐哪里？', `<div class="crew${this.pick || (n === 4 && !bad) ? '' : ' ask'}">${CREW.map((id, i) => { const k = at(id), ok = !!k && WISH[id]!.at.includes(k); return `<button data-a="p_${id}" class="${this.pick === id ? 'on' : ''}">${this.pick ? '' : `<kbd class="kn">${i + 1}</kbd>`}${ava(id)}<span>${CHARS[id].name}</span><small>${ok ? ico('check') : ''}${WISH[id]!.say}</small></button>`; }).join('')}</div>`
      + `<div class="two"><div class="deck${this.pick ? ' ask' : ''}"><svg viewBox="0 0 200 230" preserveAspectRatio="none"><path d="M100 4C150 26 176 76 176 128c0 46-16 78-30 96H54C40 206 24 174 24 128 24 76 50 26 100 4z" fill="#a87a48" stroke="#6a4a28" stroke-width="4"/><path d="M100 22c36 20 60 62 60 106 0 38-12 66-24 82H64c-12-16-24-44-24-82C40 84 64 42 100 22z" fill="#d9b07a"/><path d="M100 24v186" stroke="#b98a52" stroke-width="3" stroke-dasharray="8 7"/></svg>${SEATS.map((k, i) => `<button data-a="s_${k}" class="${s[k] ? 'has' : ''}" style="left:${XY[k][0]}%;top:${XY[k][1]}%">${this.pick ? `<kbd class="kn">${i + 1}</kbd>` : ''}${s[k] ? ava(s[k]!) : '<i class="no"></i>'}<small>${SEAT_NAME[k]}</small></button>`).join('')}</div>`
      + `<div class="side2"><div class="fig">${boatSvg(side('left'), side('right'), [who('back'), who('front')].filter(Boolean))}</div>${seen(say)}</div></div><div class="row end"><button class="alt" data-a="close">再想想</button><button data-a="go" ${n < 4 || bad ? 'disabled' : ''}>出发</button></div>`,
      { ...Object.fromEntries(CREW.map((id) => ['p_' + id, () => { this.pick = id; this.seatPanel(); }])), ...Object.fromEntries(SEATS.map((k) => ['s_' + k, () => this.sit(k)])), close: () => P.closePanel(), go: () => this.board() }, 'water');
  }
  private sit(k: Seat) {
    const s = this.P.s.seats, id = this.pick; if (!id) return; const old = SEATS.find((q) => s[q] === id), out = s[k]; if (old) delete s[old]; if (out && out !== id && old) s[old] = out; s[k] = id; this.pick = null; this.P.sfx('wood'); this.P.save(); this.rollTo = Math.max(-0.35, Math.min(0.35, this.tilt() * 0.017)); this.seatPanel();
  }
  board() {
    const P = this.P; P.closePanel(); P.goto('cross'); P.sfx('oar'); this.rollTo = 0; P.setSquad(CREW, 'hanhan'); this.riding = { d: 0, u: 0, v: 0, k: 0, phase: 'row', t: 0, beat: 0, bump: 0, told: false }; if (P.cam) { P.cam.dist = 6.4; P.cam.pitch = 0.36; } this.c.idle = 9;
    P.now('hanhan', '大家都坐好了吗？准备好了再走。', 2.4); P.then('paipai', '准备好了！', 1.6); P.then('jiaxun', '大鱼就在这片湖里。我看着路线，听涵涵的口令一起停桨！', 3.4); P.then('oudi', '你们先过去，我们坐下一趟！', 2.2);
  }
  // ---------- 划船 ----------
  drive(dt: number, t: number, locked: boolean) {
    const R = this.riding, P = this.P, g = P.g; if (!R) return false;
    const inp = g.input, key = (a: string, b: string) => inp.down(a) || inp.down(b), row = !locked && (key('KeyW', 'ArrowUp') || !!(window as any).__qhdTestRow), steer = locked ? 0 : (key('KeyA', 'ArrowLeft') ? -1 : 0) + (key('KeyD', 'ArrowRight') ? 1 : 0) + ((window as any).__qhdTestSteer ?? 0);
    const F = FISH[R.k]; R.t += dt; let want = row ? 1.9 : 0;
    if (R.phase === 'push') { want = -2.4; if (R.t > 1.8) this.phase('row'); }
    else if (R.phase === 'wait') { want = 0; if (row && R.t > 0.9) P.then('hanhan', '再等等，它还没游开。', 1.8, 'wait_' + R.k); if (R.t > (F.circle ? 5 : 2.6)) { R.k++; this.phase('row'); P.progress(); P.now('hanhan', '划！', 1.2); } }
    if (R.bump > 0) { R.bump -= dt; want = -1.4; }
    R.v += (want - R.v) * Math.min(1, dt * (R.phase === 'wait' ? 5 : 2.2)); R.u = Math.max(-1.7, Math.min(1.7, R.u + steer * 1.6 * dt)); { const d0 = R.d; R.d = Math.max(0, R.d + R.v * dt); if (Math.floor(d0 / 1.85) !== Math.floor(R.d / 1.85) && R.v > 0.4) P.sfx('oar', { vol: 0.75 }); }
    if (F && R.phase !== 'push') {
      R.d = Math.min(R.d, F.d - 1.3);
      if (!R.told && R.d > F.d - 8) { R.told = true; P.then('jiaxun', R.k === 0 ? '看水里的光圈——大鱼要从那里过！' : R.k === 1 ? '它又来了，这次要来回游两趟！' : R.k === 2 ? '它掉头了，还要再停一次！' : '它在绕圈……要多等一会儿！', 2.2); }
      if (R.phase === 'row' && R.d > F.d - 6 && R.t > 0.8) { this.phase('call'); R.t = -0.5; }
    }
    if (R.phase === 'call') {
      while (R.beat < 3 && R.t >= R.beat * BEAT) { g.ui.shout({ who: 'hanhan', words: WORDS, step: BEAT, win: 1.0, key: 'F', low: true, tip: '喊到「停」再按', now: '现在按！' }, R.beat); P.sfx(R.beat < 2 ? 'beep' : 'go', { vol: 0.6 }); P.shout('hanhan', ['三', '二', '停'][R.beat]); R.beat++; }
      if (R.t > BEAT * 2 + 1.0) { g.ui.countEnd('miss'); this.phase('push'); P.sfx('wave'); P.err(); P.now('hanhan', '慢了一点，水波把船推回来了。没关系，再来！', 2.6); }
    }
    for (const c of CLUMPS) if (R.bump <= 0 && R.v > 0.2 && Math.abs(c.d - R.d) < 1.1 && Math.sign(R.u || c.u) === Math.sign(c.u) && Math.abs(R.u) > 0.25) { R.bump = 0.9; P.sfx('reed'); P.err(); P.now('paipai', `碰到芦苇了，往${c.u > 0 ? '左' : '右'}边挪一点。`, 2); }
      else if (c.d - R.d > 0 && c.d - R.d < 6) P.then('paipai', `前面${c.u > 0 ? '右' : '左'}边有一丛芦苇，往${c.u > 0 ? '左' : '右'}一点。`, 2.2, 'reed_' + c.d);
    this.pose(t); this.camera(dt); if (R.d >= this.len - 0.6) this.land(); return true;
  }
  private phase(p: Ride['phase']) { const R = this.riding!; R.phase = p; R.t = 0; R.beat = 0; if (p === 'row') R.told = R.told && p === 'row' ? false : R.told; }
  private pose(t: number) {
    const R = this.riding!, P = this.P, p = this.at(R.d, R.u), f = this.dir(R.d), r = new THREE.Vector3(-f.z, 0, f.x), y = WATER_Y + 0.1 + Math.sin(t * 1.8) * 0.03, yaw = Math.atan2(f.x, f.z);
    this.boat.position.set(p.x, y, p.z); this.boat.rotation.set(0, Math.atan2(-f.x, -f.z), this.tilt() * 0.006 + Math.sin(t * 1.3) * 0.02, 'YXZ');
    for (const k of SEATS) { const id = P.s.seats[k]; if (!id) continue; const [sx0, sf0] = SEAT_AT[k], a = P.g.actors[id], sx = P.art?.ready ? sx0 * 0.56 : sx0, sf = P.art?.ready && k === 'back' ? -1.0 : sf0; a.teleport(P.W(p.x + r.x * sx + f.x * sf, p.z + r.z * sx + f.z * sf, y + 0.16 - (P.art?.ready ? sitDrop(a) - 0.04 : 0)), yaw); a.pose = id === 'tangtuan' && R.v > 0.3 && !a.model ? 'push' : 'idle'; a.interWant = id === 'tangtuan' && P.art?.ready && Math.abs(R.v) > 0.3 ? 'row' : null; }
  }
  private camera(dt: number) { // 1.5 秒没动鼠标，镜头慢慢转到船头方向
    const cam = this.P.cam, R = this.riding!; if (!cam) return; if (Math.abs(cam.yaw - this.c.yaw) > 8e-4) this.c.idle = 0; else this.c.idle += dt;
    if (this.c.idle > 1.5) { const f = this.dir(Math.min(R.d + 4, this.len - 1)), w = Math.atan2(-f.x, -f.z); let d = w - cam.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); cam.yaw += Math.max(-dt * 0.8, Math.min(dt * 0.8, d)); } this.c.yaw = cam.yaw;
  }
  private land() {
    const P = this.P, g = P.g; this.riding = null; this.ring.visible = false; if (P.cam) P.cam.dist = 4.2; P.goto('maze'); P.sfx('win'); this.beach();
    P.now('hanhan', '到灯塔岛了！', 1.8); P.giveLeaf('jiaxun'); P.then('oudi', '第二船也到啦！', 2); g.ui.toast('甲寻看懂了大鱼的路线', 3); P.then('hanhan', '灯塔的门卡住了，里面的齿轮不转。', 2.8); P.then('jiaxun', '这里有扇小窗，能看见里面的路……', 2.6);
  }
  private beach() { const P = this.P, ids: CharId[] = [...SHORE, 'oudi', ...LAKE, 'youyou', 'beibei']; ids.forEach((id, i) => P.place(id, [LANDING[0] + (i % 4 - 1.5) * 1.3, LANDING[1] - Math.floor(i / 4) * 1.3])); for (const id of ids) { const a = P.g.actors[id]; a.goal = null; a.holding = false; } P.setSquad([...SHORE, 'oudi', ...LAKE], 'hanhan'); this.boat.position.set(9.6, WATER_Y + 0.1, -40.4); this.boat.rotation.set(0, 0.5, 0); P.look(0); P.ball.foot(); }
  /** 支线坐船来回：船停在哪一边 */
  moor(shore: boolean) { if (shore) this.dock(); else { this.boat.position.set(9.6, WATER_Y + 0.1, -40.4); this.boat.rotation.set(0, 0.5, 0); } }
  update() { const P = this.P; if (P.s.stage === 'seat' && !P.s.sorry && P.dist([14, 16.5]) < 4.5) this.sorry(); }
  e() {
    const P = this.P, s = P.s; if (s.stage !== 'seat') return false;
    if (P.dist(TABLE) < 2.1) { if (!s.sorry) { P.now(P.g.active, '一个小船模型。先去码头看看真的船吧。', 2); return true; } if (s.balance.done) { P.now('hanhan', '试过了：左右差不多重，船就稳。去码头排座位！', 2.4); return true; } P.g.ui.clearLines(); balanceTest(P, () => { this.rollTo = 0; P.now('tangtuan', '原来是我太重，坐到边上就歪了。不怪派派！', 2.8); P.then('hanhan', '嗯，是我排错了。大家说说，想坐哪里？', 2.6); }); return true; }
    if (P.dist(BOAT_E) < 2.4) { if (!s.sorry) this.sorry(); else if (!s.balance.done) { P.now('hanhan', '先去试试桌上的小船模型，想明白了再上船。', 2.4); P.err(); } else if (P.g.active !== 'hanhan') { P.now(P.g.active, '排座位的事，要涵涵来安排。', 2.2); P.err(); } else { P.g.ui.clearLines(); this.seatPanel(); } return true; }
    return false;
  }
  f() {
    const R = this.riding, P = this.P; if (!R) return false; if (R.phase !== 'call') { P.then('hanhan', '还没到时候，听我喊。', 1.4, 'early_' + R.k); return true; }
    if (R.t < BEAT * 2 - 0.35) { P.g.ui.countEnd('miss'); this.phase('row'); P.err(); P.now('hanhan', '早了一点！等我喊到「停」。', 2); return true; }
    P.g.ui.countEnd('ok'); this.phase('wait'); P.sfx('ok'); P.sfx('whale', { vol: 0.9 }); P.now('paipai', ['它从我们下面游过去了……好漂亮。', '嘘……', '过去了，真的过去了！', '它在围着我们转……它是不是想跟我们玩？'][R.k], 2.6); return true;
  }
  private fp = new THREE.Vector3(1e3, 0, 0); private fy = 0;
  anim(dt: number, t: number) {
    this.roll += (this.rollTo - this.roll) * Math.min(1, dt * 3); const R = this.riding; if (!R && ['lantern', 'meet', 'leaf', 'latch', 'seat'].includes(this.P.s.stage)) { this.dock(); this.boat.position.y += Math.sin(t * 1.6) * 0.02; this.boat.rotation.z = this.roll + Math.sin(t * 1.2) * 0.02; }
    const k = Math.min(R ? R.k : 0, FISH.length - 1), F = FISH[k], c = this.at(F.d + (F.circle ? 2.4 : 0.6)), f = this.dir(F.d), r = new THREE.Vector3(-f.z, 0, f.x), p = new THREE.Vector3(); let yaw: number;
    if (R && R.phase === 'wait' && !F.circle) { const u = Math.min(1, R.t / 2.6), s = (k % 2 ? 1 : -1) * (4.6 - u * 14.5); p.copy(c).addScaledVector(r, s); yaw = Math.atan2(r.x, r.z) + (k % 2 ? Math.PI : 0); }
    else if (R && R.phase !== 'wait') { /* 等口令的时候：大鱼从旁边慢慢游近，头朝着船 */ const sd = k % 2 ? 1 : -1; p.copy(c).addScaledVector(r, sd * 4.6).addScaledVector(f, Math.sin(t * 0.8) * 0.45); yaw = Math.atan2(-sd * r.x, -sd * r.z) + Math.sin(t * 0.9) * 0.16; }
    else { const a = t * 0.9, rad = R && R.phase === 'wait' ? 3.4 : 5.5, q = R && R.phase === 'wait' ? c : c.addScaledVector(r, 6); p.set(q.x + Math.sin(a) * rad, 0, q.z + Math.cos(a) * rad); yaw = a + Math.PI / 2; }
    { const o = this.fp, e = o.distanceTo(p) > 14 ? 1 : Math.min(1, dt * 4); o.lerp(p, e); let q = yaw - this.fy; q = Math.atan2(Math.sin(q), Math.cos(q)); this.fy += q * Math.min(1, dt * 5); this.fish.position.set(o.x, WATER_Y - 0.9 + Math.sin(t * 1.1) * 0.15, o.z); this.fish.rotation.y = this.fy; } /* 换位置时平滑游过去 */ this.ring.visible = !!R && R.k < FISH.length && R.d > F.d - 9; if (this.ring.visible) { const q = this.at(F.d + 0.8); this.ring.position.set(q.x, WATER_Y + 0.005, q.z); this.ring.scale.setScalar(1 + Math.sin(t * 3) * 0.06); this.ring.scale.z = 0.35; /* 压扁：不从舱底板上冒出来 */ }
  }
  step(): Step { const P = this.P, s = P.s; if (this.riding) return this.riding.phase === 'call' ? 'stop' : 'row'; return !s.sorry ? 'dock' : !s.balance.done ? 'balance' : 'seat'; }
  target(st: Step): XZ | null { return st === 'dock' || st === 'seat' ? BOAT_E : st === 'balance' ? TABLE : null; }
  task(st: Step): Task {
    const P = this.P, R = this.riding, n: Task['n'] = [R?.k ?? 0, FISH.length, '大鱼'], sat = SEATS.filter((k) => P.s.seats[k]).length;
    return ({ dock: { title: '去湖对面的灯塔', tip: '到码头看看小船' }, balance: { title: '怎样坐，船才稳？', tip: '到木桌旁按 [E]，试试小船模型' }, seat: { title: '排好座位再出发', tip: P.next('hanhan', '到小船旁边，按 [E]'), n: [sat, 4, '坐好了'] },
      row: { title: '划船过湖', tip: R?.phase === 'wait' ? '大鱼正在过去，等一等' : '按住 [W] 往前划，[A] [D] 躲开芦苇', n }, stop: { title: '大鱼来了！', tip: '数到「停」，就按 [F]', n } } as Partial<Record<Step, Task>>)[st] ?? { title: '划船过湖' };
  }
  keys(k: [string, string][]) {
    const P = this.P, R = this.riding; if (R) { if (R.phase === 'call') k.push(['F', '停桨']); else if (R.phase === 'row') k.push(['W', '划船（按住）'], ['A D', '左右躲']); return; }
    if (P.dist(TABLE) < 2.1) k.push(['E', P.s.sorry && !P.s.balance.done ? '做实验' : '看小船模型']); else if (P.dist(BOAT_E) < 2.4 && (!P.s.balance.done || P.g.active === 'hanhan')) k.push(['E', P.s.balance.done ? '排座位' : '看看小船']); /* 排座位只有涵涵能做；换别人站在这里，任务卡会提示换涵涵 */
  }
  safe(): XZ | null { return [10, 20]; }
}
