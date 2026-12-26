// W8：园丁机器人检修（用户定：中等难度，3 个舱）→ 一起唱歌叫醒它 → 甲溯得「小小检修员」徽章。
// 四个人同时撑着：北北哼歌（机器人慢下来）、汤团顶盖、甲寻看图、甲溯在里面。歌声响时往前爬，北北换气时躲进绿格；每个舱尾有三根水管，要按 G 问甲寻拔哪根。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import { seen } from '../ui2/chapter_ui';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { BELLY, BUTTON, CABIN, CABIN_L, DANGER, EXIT_X, HATCH, HUM, LAND, LID, NICHE, PIPE_X, ROBOT, SIX, SPRAY_Z, STONE, UP_Y, WINDOW, type XZ } from './ch4_layout';
import type { Part, Step } from './ch4_state';

const POST: [CharId, XZ, 'push' | 'hold'][] = [['beibei', HUM, 'hold'], ['tangtuan', LID, 'push'], ['jiaxun', WINDOW, 'hold']];
const RIGHT = [1, 2, 0], SHAPE = ['●', '▲', '■'], BREATH = 2, BEAT = 1.2; // 每个舱该拔第几根（从左数，0 起）
const X0 = (i: number) => BELLY[0] + i * CABIN;
export class Robot implements Part {
  stages: Part['stages'] = ['robot', 'sing', 'done'];
  inside = false; room = new THREE.Group(); private x = 0; songT = 0; private safeX = 0; private pushes = 0; private pulling: { t: number; n: number } | null = null; private steam = 9; private warned = 0; private going = false;
  bulk: { m: THREE.Mesh; c: RAPIER.Collider | null }[] = []; pistons: { m: THREE.Mesh; i: number }[] = []; pipes: THREE.Group[][] = []; private puff: THREE.Mesh[] = [];
  bot = new THREE.Group(); eyes: THREE.MeshStandardMaterial; lid: THREE.Group; arms: THREE.Group[] = []; jets: THREE.Mesh[] = []; btn: THREE.Mesh; notes: THREE.Mesh[] = []; private singT = -1; awake = 0; private badge: THREE.Mesh;
  constructor(private P: Ch4Play) {
    // ---- 外面：方块机器人 ----
    const b = this.bot, [rx, rz] = ROBOT; b.name = 'ch4_robot'; b.position.set(rx, UP_Y, rz); P.root.add(b); const body = 0x7f9a9c, dark = 0x4a5a60;
    P.box(0, 1.9, 0, 6.4, 3.4, 3.8, body, 0, b); P.box(0, 0.15, 0, 6.8, 0.3, 4.2, dark, 0, b); P.box(0, 4.3, 0.2, 2.8, 1.4, 2.2, 0x92aeb0, 0, b); P.box(0, 5.15, 0.2, 3.2, 0.25, 2.6, 0x5f8a4a, 0, b); this.eyes = P.std(0x2a2a2a, 0xffd870, 0.9) as THREE.MeshStandardMaterial; for (const s of [-1, 1]) { const o = P.mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.12, 18), this.eyes, s * 0.65, 4.4, 1.34, b); P.keep(o).rotation.x = Math.PI / 2; }
    P.col(rx, UP_Y + 1.8, rz, 6.8, 3.6, 4.2);
    this.lid = new THREE.Group(); this.lid.position.set(LID[0] - rx - 0.5, 1.45, 1.93); b.add(this.lid); P.box(0, -0.5, 0.05, 1.5, 1, 0.1, 0xc99a3a, 0x3a2408, this.lid); P.box(LID[0] - rx - 0.5, 0.92, 1.9, 1.3, 0.9, 0.08, 0x14100c, 0, b); P.box(WINDOW[0] - rx - 0.3, 1.5, 1.93, 1.1, 0.8, 0.08, 0xffe6a0, 0xffc860, b); P.box(HUM[0] - rx + 0.8, 1.6, 1.6, 0.12, 0.8, 0.8, 0xd8b0e0, 0x5a2a6a, b);
    for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 3.4, 3.1, 0.6); b.add(a); P.box(0, 0, 1.1, 0.35, 0.35, 2.4, dark, 0, a); P.box(0, 0, 2.4, 0.5, 0.5, 0.4, 0xd84a3a, 0, a); this.arms.push(a); }
    const jm = P.track(new THREE.MeshStandardMaterial({ color: 0x8fd0e8, transparent: true, opacity: 0.8 })), jg = new THREE.SphereGeometry(0.12, 6, 5); for (let i = 0; i < 44; i++) this.jets.push(P.keep(P.mesh(jg, jm, 0, 0, 0)));
    P.box(BUTTON[0], (UP_Y + BUTTON[1]) / 2, BUTTON[2] - 0.25, 0.2, BUTTON[1] - UP_Y + 0.6, 0.2, dark); this.btn = P.mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.25, 20), P.std(0xd83a2a, 0x8a1408), BUTTON[0], BUTTON[1], BUTTON[2]); this.btn.rotation.x = Math.PI / 2;
    P.box(STONE[0], UP_Y + 0.45, STONE[1], 0.9, 0.9, 0.35, 0x9aa0a8, 0x2a3a3a); P.col(STONE[0], UP_Y + 0.5, STONE[1], 0.9, 1, 0.4);
    const nm = P.glow(0xffe07a), ng = new THREE.SphereGeometry(0.1, 8, 6); for (let i = 0; i < 16; i++) { const o = P.mesh(ng, nm, 0, 0, 0); P.keep(o).visible = false; this.notes.push(o); }
    this.badge = P.mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.03, 16), P.std(0xf4c430, 0x8a6408), 0, 0, 0); P.keep(this.badge).visible = false;
    // ---- 肚子里：三个舱，从侧面看 ----
    const R = this.room, [bx, bz] = BELLY, L = 3 * CABIN; R.name = 'ch4_belly'; P.root.add(R); P.keep(R); const inn = (x: number, y: number, z: number, sx: number, sy: number, sz: number, c: number, em = 0) => P.box(x, y, z, sx, sy, sz, c, em, R);
    { const o = P.mesh(new THREE.PlaneGeometry(120, 60), P.glow(0x12161a), bx + L / 2, 2, bz - 1.4, R); o.name = 'void'; o.receiveShadow = false; } inn(bx + L / 2 - 0.2, -0.1, bz, L + 1.4, 0.2, 1.8, 0x5a6468, 0x1a2024).name = 'floor'; inn(bx + L / 2 - 0.2, 2.75, bz - 0.3, L + 1.4, 0.2, 1.2, 0x5a6468, 0x1a2024).name = 'floor'; inn(bx + L / 2 - 0.2, 1.3, bz - 0.85, L + 1.4, 2.8, 0.1, 0xb8a888, 0x2a2418).name = 'wall';
    P.col(bx + L / 2, -0.5, bz, L + 6, 1, 4); for (const s of [-1, 1]) P.col(bx + L / 2, 1.5, bz + s * 0.65, L + 6, 3, 0.5, false); P.col(bx - 0.55, 1.5, bz, 0.4, 3, 2, false);
    for (let i = 0; i < 3; i++) {
      for (const n of NICHE) inn(X0(i) + n, 0.03, bz, 0.9, 0.08, 1, 0x5fc06a, 0x2f8a3a).name = 'safe', inn(X0(i) + n, 1.35, bz - 0.78, 0.9, 2.5, 0.06, 0x8fd08a, 0x1f5a2a).name = 'safe';
      DANGER.forEach(([a, c]) => this.pistons.push({ m: inn(X0(i) + (a + c) / 2, 2, bz - 0.1, (c - a) * 0.72, 1.2, 0.9, 0xc8552a, 0x5a1c08), i }));
      this.pipes.push(PIPE_X.map((px, k) => { const g = new THREE.Group(); g.position.set(X0(i) + px, 0, bz - 0.55); R.add(g); P.mesh(new THREE.CylinderGeometry(0.13, 0.13, 2.6, 12), P.std(0x4f9fd0, 0x1a4a70), 0, 1.35, 0, g); P.box(0, 1.05, 0.12, 0.34, 0.34, 0.08, 0xeef4f0, 0x5a605a, g); if (i !== 1) { const d = P.std(0x24382b); if (k === 0) { const o = P.mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.04, 16), d, 0, 1.05, 0.18, g); o.rotation.x = Math.PI / 2; } else if (k === 1) { const o = P.mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.04, 3), d, 0, 1.03, 0.18, g); o.rotation.set(Math.PI / 2, Math.PI, 0); } else P.box(0, 1.05, 0.18, 0.19, 0.19, 0.04, 0x24382b, 0, g); } else P.box(0.02, 1.05, 0.17, 0.26, 0.2, 0.02, 0xa86a3a, 0, g); return g; }));
      this.bulk.push({ m: inn(X0(i) + CABIN_L + 0.25, 1.3, bz, 0.34, 2.7, 1.2, 0x7a868c, 0x20282c), c: null });
    }
    const sm = P.glow(0xffffff, 0.7), sg = new THREE.SphereGeometry(0.18, 8, 6); for (let i = 0; i < 7; i++) this.puff.push(P.mesh(sg, sm, 0, 0, 0, R)); R.visible = false;
  }
  restore() {
    const P = this.P, s = P.s; this.wall(); if (P.past('flower') && s.red) P.sh.gates.spray.setOpen(true); if (P.past('robot')) this.awake = s.sung ? 1 : 0; if (s.sung) P.sh.gates.exit.setOpen(true);
    if (s.stage === 'robot' && s.posted) for (const [id, at, pose] of POST) { P.place(id, at, Math.PI); P.post(id, { at, pose, look: [at[0], at[1] - 2] }); }
  }
  /** 舱门：拔掉前一个舱的水管才打开 */
  private wall() { const P = this.P; this.bulk.forEach((b, i) => { const shut = i >= P.s.cabins; if (shut && !b.c) b.c = P.col(X0(i) + CABIN_L + 0.25, 1.5, BELLY[1], 0.34, 3, 2, false); if (!shut && b.c) { P.uncol(b.c); b.c = null; } }); }
  private get hum() { return this.pushes >= 3 ? 6 : 4; }
  private get cab() { return this.P.s.cabins; }
  /** 给声音看的：北北有没有在哼（0 = 换气）、大家在不在唱、拔了几下 */
  get humming() { return this.pulling || this.songT < this.hum ? 1 : 0; }
  get singing() { return this.singT >= 0; }
  get tugs() { return this.pulling?.n ?? 0; }
  /** 正在跟着拍子拔水管 */
  get tugging() { return !!this.pulling; }
  safe(): XZ { return [this.safeX || X0(this.cab) + 0.2, BELLY[1]]; }
  // ---------- 进机器人 ----------
  private ready() { return POST.every(([id]) => this.P.manned(id)); }
  /** 甲溯跺脚：从 0 秒数起，连跺三下；-1 = 没在跺 */
  private huff = -1;
  private stamp(dt: number) {
    if (this.huff < 0) return; const J = this.P.g.actors.jiashuo, m = J.root.getObjectByName('model_jiashuo'), N = 3, B = 0.34, k0 = Math.floor(this.huff / B); this.huff += dt; const k = Math.floor(this.huff / B);
    if (k > k0 && k0 < N) this.P.sfx('stomp', { at: [HATCH[0], HATCH[1]], vol: 0.55 }); if (k >= N) { this.huff = -1; if (m) m.position.y = 0; return; } if (m) m.position.y = Math.sin((this.huff / B - k) * Math.PI) * 0.12;
  }
  private enter() {
    const P = this.P, s = P.s, first = !s.posted; s.posted = true; P.save(); P.progress(); this.going = true; P.g.ui.clearLines();
    // 用户 12-26 18:21 加：「哼，你们太坏了！」是甲溯的口头禅，念得最响，边说边跺脚；涵涵哄他一句，再接甲寻的话
    const J = P.g.actors.jiashuo, H = P.g.actors.hanhan, T = first ? 6.1 : 0; if (first) { J.faceTo(H.pos); H.faceTo(J.pos); this.huff = 0; }
    if (first) P.talk([['jiashuo', '哼，你们太坏了！又欺负我！', 3.8], ['hanhan', '甲溯，你是最棒的！', 2.3], ['jiaxun', '……', 1.2], ['jiaxun', '你行的。', 1.8], ['hanhan', '北北，准备好了吗？', 1.6], ['beibei', '嗯。我会一直哼。', 1.8], ['hanhan', '汤团？', 1], ['tangtuan', '顶住了！', 1.2], ['hanhan', '甲溯，慢慢来。我们都在外面。', 2.4]]);
    P.play([...(first ? [[T, () => J.faceTo(P.W(HATCH[0], HATCH[1] - 2))] as [number, () => void]] : []), [first ? T + 11.4 : 0.3, () => P.g.ui.fade(true)], [first ? T + 12 : 0.9, () => {
      this.going = false; this.inside = true; this.room.visible = true; this.safeX = X0(this.cab) + 0.2; this.songT = 0; this.pulling = null; this.pushes = 0; P.setSquad(['jiashuo'], 'jiashuo'); P.g.actors.jiashuo.teleport(P.sh.world(this.safeX, 0.05, BELLY[1]), Math.PI / 2); P.g.ui.fade(false);
      P.now('jiashuo', this.cab ? '我回来了！接着往前。' : '里面好黑……有好多会动的东西。', 2.2); P.then('paipai', '歌一停，红的就会动得飞快。快躲进绿格子！', 3.2, 'belly1');
    }]]);
  }
  private leave() { const P = this.P; this.inside = false; this.room.visible = false; this.pulling = null; P.bar(null, 0); { const q = (window as any).__qhd; if (q) delete q.camOverride; } P.g.actors.jiashuo.teleport(P.W(HATCH[0], HATCH[1] + 0.9), Math.PI); }
  /** 甲寻的检修图：第 1 舱直接标着；第 2 舱的图是从背后画的，左右相反；第 3 舱标记泡花了，要顺着管子找 */
  private map() {
    const P = this.P, c = Math.min(2, this.cab), tag = (x: number, y: number, t: string, on = false) => `<rect x="${x - 16}" y="${y - 16}" width="32" height="32" rx="6" fill="${on ? '#ffd9c8' : '#fffaf0'}" stroke="${on ? '#d8402a' : '#7a5a32'}" stroke-width="${on ? 4 : 2}"/><text x="${x}" y="${y + 6}" font-size="17" text-anchor="middle" fill="#24382b">${t}</text>`;
    const art = c === 0 ? `<svg viewBox="0 0 300 130" width="100%" style="max-width:380px">${[0, 1, 2].map((i) => `<path d="M${70 + i * 80} 10 V120" stroke="#6fb6d6" stroke-width="12"/>${tag(70 + i * 80, 64, SHAPE[i], i === 1)}`).join('')}<path d="M134 48l32 32M166 48l-32 32" stroke="#cb3c18" stroke-width="5" stroke-linecap="round" opacity=".9"/></svg>`
      : c === 1 ? `<svg viewBox="0 0 340 196" width="100%" style="max-width:420px"><text x="20" y="22" font-size="16" font-weight="700" fill="#8a3a12">图上</text>${[0, 1, 2].map((i) => `<path d="M${110 + i * 80} 8 V62" stroke="#6fb6d6" stroke-width="12"/>${tag(110 + i * 80, 38, '')}<text x="${110 + i * 80}" y="80" font-size="15" text-anchor="middle" fill="#14342a">${['左', '中', '右'][i]}</text>`).join('')}<path d="M98 26l24 24M122 26l-24 24" stroke="#cb3c18" stroke-width="5" stroke-linecap="round"/><g fill="none" stroke="#b97a00" stroke-width="4" stroke-dasharray="7 6"><path d="M118 88L262 132"/><path d="M262 88L118 132"/><path d="M190 88V132"/></g><text x="20" y="160" font-size="16" font-weight="700" fill="#1f5f3a">里面</text>${[0, 1, 2].map((i) => `<path d="M${110 + i * 80} 140 V168" stroke="#6fb6d6" stroke-width="12"/><text x="${110 + i * 80}" y="188" font-size="15" text-anchor="middle" fill="#14342a">${['左', '中', '右'][i]}</text>`).join('')}</svg>`
        : `<svg viewBox="0 0 300 190" width="100%" style="max-width:400px"><g fill="none" stroke-width="9" stroke-linecap="round"><path d="M70 40 C70 90 240 70 240 140" stroke="#6fb6d6"/><path d="M150 40 C150 80 60 90 60 140" stroke="#eef4f0"/><path d="M150 40 C150 80 60 90 60 140" stroke="#88c0a0"/><path d="M230 40 C230 100 150 90 150 140" stroke="#d8b070"/></g>${[0, 1, 2].map((i) => tag(70 + i * 80, 26, SHAPE[i])).join('')}<g font-size="16" text-anchor="middle" fill="#14342a"><text x="60" y="164">花洒</text><text x="150" y="164">排气口</text><text x="240" y="164" font-weight="700">水枪</text></g><circle cx="240" cy="176" r="0"/></svg>`;
    const say = ['打叉的水管坏了。牌子是什么形状？', '这张图是从机器人背后画的', '字看不清了。哪一根通到水枪？'][c];
    P.panel(`修水管的图 · ${c + 1}/3 第 ${c + 1} 间`, `<p class="q">${say}</p><div class="fig big">${art}</div>${seen(c === 1 ? '牌子锈坏了。记住是左边、中间，还是右边。' : '水管上有牌子，甲溯在里面看得见。')}<div class="row end"><button data-a="in">换回甲溯</button></div>`, { in: () => P.closePanel() });
  }
  // ---------- 每帧 ----------
  update(dt: number, _t: number) {
    this.stamp(dt);
    const P = this.P, s = P.s; if (s.stage === 'done') return; if (s.stage === 'sing') { if (s.sung && P.local().x > EXIT_X) P.finish(); return; } if (!this.inside) return;
    const a = P.g.actors.jiashuo, p = P.local(a), O = P.sh.world(0, 0, 0), q = (window as any).__qhd; this.x = p.x; if (q) q.camOverride = { pos: [O.x + p.x + 1.1, 1.6, O.z + BELLY[1] + 5], look: [O.x + p.x + 1.1, 1.32, O.z + BELLY[1]] };
    if (P.panelOpen) return; const u = p.x - X0(Math.min(2, Math.max(0, Math.floor((p.x - BELLY[0]) / CABIN)))), k = Math.min(2, Math.floor((p.x - BELLY[0]) / CABIN)), H = this.hum;
    if (this.pulling) { this.pull(dt); return; }
    this.songT += dt; if (this.songT >= H + BREATH) { this.songT = 0; this.warned = 0; } const left = H - this.songT, sing = left > 0;
    P.bar(sing ? (left < 1.1 ? '快换气了，躲进绿格子！' : '北北在哼歌，往前爬') : NICHE.some((c) => Math.abs(u - c) < 0.55) || u < 0.6 ? '北北在换气，躲好！' : '快躲进绿格子！', sing ? left / H : (this.songT - H) / BREATH, 'beibei'); document.getElementById('hold2')?.classList.toggle('rest', !sing || left < 1.1);
    if (sing && left < 1.1 && !this.warned) { this.warned = 1; P.then('paipai', '她要换气了！', 1, s.cabins ? 'w2' : undefined); }
    const danger = DANGER.some(([x0, x1]) => u > x0 && u < x1); if (!danger) { const n = NICHE.find((c) => Math.abs(u - c) < 0.55); this.safeX = X0(k) + (n ?? (u < 1 ? 0.2 : Math.min(u, 6.6))); }
    if (!sing && this.songT > H + 0.22 && danger) { this.pushes++; s.rfails++; P.err(); this.steam = 0; this.puffAt(p.x); a.teleport(P.sh.world(this.safeX, 0.05, BELLY[1]), Math.PI / 2); P.now('jiashuo', this.pushes === 3 ? '哎哟，又被推回来了。' : ['哎哟，被推回来了。', '好险，再来！'][this.pushes % 2], 1.6); if (this.pushes === 3) P.then('beibei', '我吸一大口气，哼久一点！', 2); }
  }
  private puffAt(x: number) { this.steam = 0; this.puff.forEach((o, i) => o.position.set(x + Math.cos(i * 2.1) * 0.2, 0.8 + (i % 3) * 0.3, BELLY[1] + 0.2)); }
  /** 最后一根：跟着节拍拔三下 */
  private pull(dt: number) {
    const P = this.P, L = this.pulling!; L.t += dt; const c = L.t % BEAT, near = Math.min(c, BEAT - c), on = near < 0.4 && L.t > 0.4; P.bar(on ? '现在拔！' : '跟着歌声，准备……', on ? 1 : c / BEAT, 'beibei', 'E', on);
  }
  private tug() {
    const P = this.P, L = this.pulling!, c = L.t % BEAT, near = Math.min(c, BEAT - c), ok = near < (P.s.rfails >= 6 ? 0.5 : 0.4) && L.t > 0.4; if (!ok) { P.err(); P.now('jiashuo', '没拔动……要跟着歌声一起用力。', 1.4); L.t = 0.35; return; }
    L.n++; L.t = 0.33; P.progress(); if (L.n === 1) { P.now('jiashuo', '一——！', 0.9); P.then('tangtuan', '我的手好酸……', 1.2); } else if (L.n === 2) { P.now('jiashuo', '二——！', 0.9); P.then('hanhan', '汤团，我来帮你一起顶！', 1.4); P.send('hanhan', [LID[0] + 0.9, LID[1] + 0.3]); } else this.out();
  }
  private out() {
    const P = this.P, s = P.s; this.pulling = null; s.cabins = 3; this.going = true; P.bar(null, 0); this.puffAt(this.x); P.now('jiashuo', '三——！拔出来啦！！', 1.8);
    P.play([[1.6, () => P.g.ui.fade(true)], [2.3, () => { this.going = false; this.leave(); P.clearPosts(); P.goto('sing'); P.regroup('jiashuo'); P.look(0); P.g.ui.fade(false); P.g.ui.clearLines(); P.talk([['jiashuo', '我出来啦！', 1.6], ['tangtuan', '水停了……机器人也不动了。', 2.4], ['paipai', '它的灯灭了。是不是睡着了？', 2.4], ['jiaxun', '怎么叫它都不醒。旁边那块石头上好像有字。', 2.6]]); }]]);
  }
  /** 笔记石：什么时候走过去都能看 */
  peek() {
    const P = this.P, s = P.s; if (this.inside || P.dist(STONE) > 1.8) return false; s.stone = true; P.save(); P.progress(); P.now('hanhan', '石头上写着：「它只听大家一起唱的歌。」', 5);
    if (s.stage === 'sing' && !s.sung) P.then('beibei', '一起唱……按 F，大家跟着我哼，好不好？', 2.8); return true;
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (this.going) return true;
    if (this.peek()) return true;
    if (s.stage !== 'robot') return false;
    if (this.inside) {
      if (this.pulling) { this.tug(); return true; } const p = P.local(P.g.actors.jiashuo), u = p.x - X0(this.cab), k = PIPE_X.map((x) => Math.abs(u - x)).reduce((b, d, i, A) => (d < A[b] ? i : b), 0); if (Math.abs(u - PIPE_X[k]) > 0.5) { P.now('jiashuo', '这里没有水管。', 1.2); return true; }
      if (k !== RIGHT[this.cab]) { s.rfails++; P.save(); P.err(); this.puffAt(p.x); P.now('jiashuo', '噗——喷了我一脸水汽！不是这根。', 1.8); P.then('jiaxun', '按 G 换我，再看看图。', 1.8); return true; }
      if (this.cab === 2) { this.pulling = { t: 0.3, n: 0 }; P.progress(); P.now('jiashuo', '是这根！可是卡得好紧……', 1.8); P.then('beibei', '跟着我的拍子，拔三下！', 1.6); return true; }
      s.cabins++; this.pushes = 0; this.wall(); P.save(); P.progress(); P.now('jiashuo', '拔出来了！门开了！', 1.6); if (this.cab === 2) P.then('jiaxun', '最后一间了。……你真行。', 2); return true;
    }
    if (!s.red) { if (P.local().z < SPRAY_Z + 1.6) { P.now(w, '水枪喷得好凶，过不去！先让它停下来。', 2.2); P.err(); return true; } return false; }
    const near = [HUM, LID, HATCH, WINDOW].map((p) => P.dist(p)), m = Math.min(...near); if (m > 1.9) return false; const i = near.indexOf(m);
    if (w === 'jiashuo' && P.dist(HATCH) < 2) { if (this.ready()) this.enter(); else { P.now('jiashuo', '我钻得进去！可是盖子一直往下掉……', 2.6); P.then('hanhan', '等大家都站好再进去。', 2.8); P.err(); } return true; }
    const want: CharId = i === 0 ? 'beibei' : i === 3 ? 'jiaxun' : 'tangtuan';
    if (w !== want) { P.now(w, i === 0 ? '机器人好像在听……谁会哼歌？' : i === 3 ? '里面全是管子。甲寻最会看这种图。' : '盖子好重，一松手就掉下来。', 2.4); P.err(); return true; }
    const p = POST.find((x) => x[0] === w)!; P.post(w, { at: p[1], pose: p[2], look: [p[1][0], p[1][1] - 2] }); P.progress(); P.now(w, w === 'beibei' ? '我来哼歌……♪ 它慢下来了。' : w === 'tangtuan' ? '盖子我顶住！快一点，好重……' : '图在我这里。我看得见里面的管子。', 2.4); if (this.ready()) P.then('hanhan', '都站好了！洞那么小，只有甲溯钻得进去。', 2.8); return true;
  }
  q() {
    const P = this.P, s = P.s; if (this.inside) { P.now('jiashuo', '歌声响的时候往前爬，停了就躲好！', 1.8); return true; }
    if (s.stage === 'robot' && !s.red && P.g.active === 'oudi') { if (P.ball.busy) return true; P.ball.foot(); P.g.leader.faceTo(P.W(BUTTON[0], BUTTON[2])); P.now('oudi', '看见那个红按钮了吗？看我的！', 1.6); P.ball.kick(new THREE.Vector3(BUTTON[0], BUTTON[1], BUTTON[2] + 0.4), 1.1, 0.8, () => { P.ball.kick(new THREE.Vector3(LAND[0], UP_Y + 0.17, LAND[1]), 1, 1, () => P.ball.foot()); if (s.red) return; s.red = true; P.sh.gates.spray.setOpen(true); P.save(); P.progress(); P.talk([['oudi', '水枪停啦！', 1.6], ['paipai', '你们看，它肚子上有一扇小盖子。', 2.4], ['youyou', '我们在外面捡到一本旧手册！', 2.8], ['youyou', '里面有根水管卡住了，它才一直浇水。图给甲寻看！', 2.8], ['beibei', '它在抖……我哼歌的时候，它好像会慢下来。', 2.8]]); }); return true; }
    return false;
  }
  g() { if (!this.inside) return false; if (this.pulling) { this.P.now('jiaxun', '就是这根，用力！', 1.2); return true; } this.map(); this.P.progress(); return true; }
  f() {
    const P = this.P, s = P.s; if (s.stage !== 'sing' || s.sung || this.going) return false; if (!s.stone) { P.now(P.g.active, '怎么叫都不醒……旁边的石头上好像有字。', 2.4); P.err(); return true; }
    this.going = true; this.singT = 0; SIX.concat(['paipai', 'youyou']).forEach((id) => P.g.actors[id].playOnce?.('cheer')); P.g.ui.clearLines(); P.now(null, '（八个人一起哼起歌来……♪）', 3.4); P.shot([4, 5.2, -11], [1.5, 6, -12.5], [-5, 5.6, -19.5], 6.4);
    P.play([[3.6, () => { this.awake = 0.01; P.now(null, '（机器人慢慢睁开了眼睛）', 2.4); }], [6.4, () => { this.going = false; this.singT = -1; s.sung = true; P.sh.gates.exit.setOpen(true); P.save(); P.progress(); P.g.ui.toast('甲溯得到了「小小检修员」徽章！', 5);
      P.talk([[null, '机器人：「谢谢……你们。我好久、好久没有听见歌声了。」', 4], [null, '（它弯下腰，把一枚亮亮的徽章别在甲溯胸前：「小小检修员」）', 3.6], ['jiaxun', '他一个人修好的。我弟弟。', 2.6], ['jiashuo', '……哥哥！', 1.6], [null, '机器人：「大树要的，不只是叶子。还要歌声、水，和一颗新的种子。」', 4.4], ['beibei', '新的种子……就是它吗？', 2.2], ['paipai', '咦，光之叶在一闪一闪的……附近好像藏着什么东西。', 3], ['hanhan', '听，那边有风铃的声音。我们走吧！', 2.6]]); }]]); return true;
  }
  help(st: Step) { if (st === 'pipe') { const g = this.pipes[this.cab]?.[RIGHT[this.cab]]; g?.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m?.emissive) { m.emissive.setHex(0xffb020); m.emissiveIntensity = 1; } }); } }
  anim(dt: number, t: number) {
    const P = this.P, s = P.s, held = P.manned('tangtuan') && s.stage === 'robot', humming = P.manned('beibei') && s.stage === 'robot', off = P.past('robot') && this.awake <= 0, run = !P.past('robot');
    if (this.awake > 0) this.awake = Math.min(1, this.awake + dt * 0.6); this.eyes.emissiveIntensity = run ? 0.9 + Math.sin(t * (humming ? 3 : 14)) * 0.4 : off ? 0 : this.awake * 1.6; this.eyes.emissive.setHex(run ? 0xff6a3a : 0xffd870);
    this.bot.rotation.z = run ? Math.sin(t * (humming ? 4 : 17)) * (humming ? 0.002 : 0.006) : 0; this.lid.rotation.x += ((held ? -1.35 : 0) - this.lid.rotation.x) * Math.min(1, dt * 6);
    this.arms.forEach((a, i) => { a.rotation.y = run && !s.red ? Math.sin(t * 1.7 + i * 2) * 0.7 : this.awake * Math.sin(t * 1.2 + i * Math.PI) * 0.25; a.rotation.x = off ? 0.6 : run && s.red ? 0.3 : 0; });
    const spray = run && !s.red; this.jets.forEach((o, i) => { o.visible = spray; if (!spray) return; const A = this.arms[i % 2], u = (t * 0.9 + i / 44) % 1, y = A.rotation.y, d = 2.5 + u * 5; o.position.set(ROBOT[0] + A.position.x + Math.sin(y) * d, UP_Y + 3.1 + u * 1.4 - u * u * 5, ROBOT[1] + 0.6 + Math.cos(y) * d); if (o.position.y < UP_Y) o.position.y = UP_Y + 0.05; });
    this.btn.position.z = BUTTON[2] - (s.red || !run ? 0.14 : 0); (this.btn.material as THREE.MeshStandardMaterial).emissiveIntensity = s.red || !run ? 0.05 : 0.6 + Math.sin(t * 5) * 0.4;
    this.notes.forEach((o, i) => { const on = this.singT >= 0 || (humming && i < 5); o.visible = on; if (!on) return; const u = (t * 0.35 + i / 16) % 1, a = i * 2.4 + t * 0.4, r = this.singT >= 0 ? 3 : 0.5, cx = this.singT >= 0 ? -4 : HUM[0], cz = this.singT >= 0 ? -15.5 : HUM[1]; o.position.set(cx + Math.cos(a) * r, UP_Y + 1.2 + u * 3, cz + Math.sin(a) * r * 0.5); }); if (this.singT >= 0) this.singT += dt;
    if (s.sung) { const a = P.g.actors.jiashuo, p = a && P.local(a); this.badge.visible = !!p; if (p) { this.badge.position.set(p.x + Math.sin(a.yaw) * 0.2, p.y + 0.72, p.z + Math.cos(a.yaw) * 0.2); this.badge.rotation.set(Math.PI / 2, 0, -a.yaw); } }
    if (!this.inside) return; const sing = this.songT < this.hum || !!this.pulling; this.steam += dt;
    this.pistons.forEach((q, i) => { q.m.position.y = sing ? 2.05 + Math.sin(t * 1.2 + i) * 0.08 : 1.35 + Math.abs(Math.sin(t * 9 + i)) * 0.7; }); this.bulk.forEach((b, i) => { const y = i < s.cabins ? 4.2 : 1.3; b.m.position.y += (y - b.m.position.y) * Math.min(1, dt * 4); });
    this.pipes.forEach((A, i) => { const g = A[RIGHT[i]]; g.position.y += ((i < s.cabins ? 1.7 : this.pulling && i === 2 ? this.pulling.n * 0.3 : 0) - g.position.y) * Math.min(1, dt * 5); }); this.puff.forEach((o, i) => { o.visible = this.steam < 1; o.position.y += dt * (0.8 + (i % 3) * 0.3); o.scale.setScalar(0.6 + this.steam); });
  }
  step(): Step {
    const P = this.P, s = P.s; if (s.stage === 'done') return 'done'; if (s.stage === 'sing') return s.sung ? 'exit' : this.singT >= 0 ? 'watch' : s.stone ? 'sing' : 'stone';
    if (this.inside) return this.pulling ? 'pull' : this.x - X0(this.cab) > NICHE[1] + 0.3 ? 'pipe' : 'crawl'; return !s.red ? 'button' : this.ready() ? 'enter' : 'posts';
  }
  target(st: Step): XZ | null { const P = this.P; return st === 'button' ? [BUTTON[0], BUTTON[2]] : st === 'posts' ? (POST.find(([id]) => !P.manned(id))?.[1] ?? LID) : st === 'enter' ? HATCH : st === 'stone' ? STONE : st === 'exit' ? [EXIT_X, -18] : null; }
  task(st: Step): Task {
    const P = this.P, m = (id: CharId) => P.manned(id), L: Task['list'] = [{ done: m('beibei'), who: 'beibei', text: '北北哼歌' }, { done: m('tangtuan'), who: 'tangtuan', text: '汤团顶住盖子' }, { done: m('jiaxun'), who: 'jiaxun', text: '甲寻看图' }], n: Task['n'] = [this.cab, 3, '水管'], miss = POST.find(([id]) => !m(id))?.[0], fix = '帮机器人修水管', go: Partial<Record<CharId, string>> = { beibei: '走到紫色耳朵旁，按 [E]', tangtuan: '走到黄色盖子旁，按 [E]', jiaxun: '走到亮着的小窗旁，按 [E]' };
    return ({ button: { title: '让水枪停下来', tip: P.next('oudi', '按 [Q]，踢高处的红按钮') }, posts: { title: fix, list: L, tip: miss ? P.next(miss, go[miss]!) : '' }, enter: { title: fix, list: L, tip: P.next('jiashuo', '走到黄色盖子旁，按 [E] 钻进去') }, crawl: { title: '在机器人肚子里', tip: '有歌声就按 [D] 爬，歌停就躲好', n }, pipe: { title: '该拔哪一根？', tip: '按 [G] 问甲寻，再按 [E] 拔', n },
      pull: { title: '跟着歌声拔', tip: '横条变红，就按 [E]', n: [this.pulling?.n ?? 0, 3, '拔'] }, stone: { title: '机器人不动了', tip: '看看旁边的石头，按 [E]' }, sing: { title: '叫醒机器人', tip: '按 [F]，大家一起唱' }, watch: { title: '叫醒机器人', tip: '看它的眼睛' }, exit: { title: '听，风铃声！', tip: '沿着小路，一直走到头' }, done: { title: '第四章完成！' } } as Partial<Record<Step, Task>>)[st] ?? { title: fix };
  }
  keys(k: [string, string][]) {
    const P = this.P, s = P.s, w = P.g.active; if (this.inside) { const u = this.x - X0(this.cab); if (this.pulling) k.push(['E', '拔']); else { if (PIPE_X.some((x) => Math.abs(u - x) <= 0.5)) k.push(['E', '拔这一根']); k.push(['G', '问甲寻']); } return; }
    if (s.stage === 'robot') { if (!s.red) { if (w === 'oudi') k.push(['Q', '踢球']); return; } if (P.posts.has(w)) return; const d = [HUM, LID, HATCH, WINDOW].map((p) => P.dist(p)), m = Math.min(...d), i = d.indexOf(m); if (w === 'jiashuo' && d[2] < 2) k.push(['E', '钻进去']); else if (m <= 1.9) k.push(['E', i === 0 ? (w === 'beibei' ? '哼歌' : '看看耳朵') : i === 3 ? (w === 'jiaxun' ? '看图' : '看看小窗') : w === 'tangtuan' ? '顶住盖子' : '看看盖子']); }
    else if (s.stage === 'sing') { if (P.dist(STONE) < 1.8) k.push(['E', '看石头']); if (s.stone && !s.sung) k.push(['F', '一起唱']); }
  }
  dispose() { const q = (window as any).__qhd; if (q) delete q.camOverride; }
}
