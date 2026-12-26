// S7：灯塔底座的小迷宫（用户 12-25 要求加难：6 个岔口、4 条死路、3 处齿轮、2 扇转门、1 扇小门）。每修好一处齿轮，转门就转到另一边，路会变，哥哥要重新看图。
// 甲寻在窗外看图放箭头，甲溯在里面照着爬，只看得清身边一小块。
import * as THREE from 'three';
import { GEAR, type Task } from '../ui2/ui2';
import { LAKE, type Ch3Play } from './chapter3_play';
import { CELL, LANDING, MAZE_AT, TOWER, WINDOW, type XZ } from './ch3_layout';
import type { Dir, Part, Step } from './ch3_state';
import { mazeLook, TORCH, type MazeLook } from './ch3_maze_look';

const GRID = ['#############', '#...........#', '#######.###.#', '#.#...#.#.#.#', '#.###.#.#.###', '#...#.......#', '###.###.###.#', '#.........#.#', '#.###.###.###', '#.###.###...#', '#############'];
const CC = 6, CR = 5; // 图的中心格
export const FORKS: { c: number; r: number; opts: Dir[] }[] = [{ c: 5, r: 7, opts: ['L', 'R'] }, { c: 3, r: 7, opts: ['L', 'U'] }, { c: 7, r: 7, opts: ['U', 'R'] }, { c: 7, r: 5, opts: ['L', 'U', 'R'] }, { c: 9, r: 5, opts: ['U', 'R'] }, { c: 7, r: 1, opts: ['L', 'R'] }];
/** 转门：a = 齿轮修好前挡住的格子，b = 修好后挡住的格子，by = 由第几处齿轮带动 */
const TURN: { a: XZ; b: XZ; by: number }[] = [{ a: [7, 6], b: [8, 7], by: 0 }, { a: [6, 1], b: [8, 1], by: 1 }];
const GEARS: XZ[] = [[1, 3], [11, 7], [1, 1]], DOOR: XZ = [3, 3], START: XZ = [5, 9], DEAD: XZ[] = [[1, 9], [11, 9], [9, 3], [11, 3]];
const LG = (x: string) => `<svg viewBox="0 0 24 24">${x}</svg>`, DOOR_ART = '<path d="M5 22V9a7 7 0 0 1 14 0v13z" fill="#3a9ad8" stroke="#1a5a8a" stroke-width="2"/><circle cx="15" cy="14" r="1.600" fill="#fff"/>';
const ARW = (d: Dir) => `<svg class="arw" viewBox="0 0 24 24" style="transform:rotate(${{ U: 0, R: 90, D: 180, L: 270 }[d]}deg)"><path d="M12 2l9 10h-5.500v10h-7V12H3z" fill="currentColor"/></svg>`;
const NAME: Record<Dir, string> = { L: '左', R: '右', U: '上', D: '下' }, ANG: Record<Dir, number> = { U: 0, L: Math.PI / 2, D: Math.PI, R: -Math.PI / 2 };
export const cellAt = (c: number, r: number): XZ => [MAZE_AT[0] + (c - CC) * CELL, MAZE_AT[1] + (r - CR) * CELL];
export class Maze implements Part {
  stages: Part['stages'] = ['maze'];
  inside = false; private at: XZ = START; private walls: THREE.InstancedMesh; private floor: THREE.InstancedMesh; private wc: XZ[] = []; private fc: XZ[] = []; private arrows: THREE.Mesh[]; private gears: THREE.Group[]; private L: MazeLook; private deco: { m: THREE.Mesh; v: number }[] = []; private door: THREE.Mesh; private hold = 0; private deadNow = -1; private turns: { m: THREE.Mesh; col: ReturnType<Ch3Play['col']>; at: XZ | null }[] = [];
  constructor(private P: Ch3Play) {
    const L = this.L = mazeLook(P.sh.world(0, 0, 0), GRID, [MAZE_AT[0] - CC * CELL, MAZE_AT[1] - CR * CELL], CELL), open = (c: number, r: number) => (GRID[r]?.[c] ?? '#') !== '#'; GRID.forEach((row, r) => [...row].forEach((ch, c) => (ch === '#' ? this.wc : this.fc).push([c, r])));
    const wg = P.track(new THREE.BoxGeometry(CELL * 1.003, 0.45, CELL * 1.003)), fg = P.track(new THREE.BoxGeometry(CELL * 1.003, 0.1, CELL * 1.003)), M = new THREE.Matrix4();
    this.walls = new THREE.InstancedMesh(wg, L.mat('wall'), this.wc.length); this.floor = new THREE.InstancedMesh(fg, L.mat('floor'), this.fc.length);
    this.wc.forEach(([c, r], i) => { const p = cellAt(c, r); this.walls.setMatrixAt(i, M.makeTranslation(p[0], 0.225, p[1])); }); this.fc.forEach(([c, r], i) => { const p = cellAt(c, r); this.floor.setMatrixAt(i, M.makeTranslation(p[0], -0.05, p[1])); });
    { const o = new THREE.Mesh(P.track(new THREE.PlaneGeometry(90, 90)), L.mat('base')); o.position.set(MAZE_AT[0], -0.9, MAZE_AT[1]); o.rotation.x = -Math.PI / 2; P.root.add(o); const fm = L.mat('far'); // 迷宫四周：塔底的深蓝石砌圆墙、一根根木梁、慢慢转的大齿轮影子
      for (const [x, z, r, n, v] of [[-10.4, -4.6, 2.6, 18, .10], [-9.0, .6, 1.6, 12, -.16], [-10.2, 5.2, 2.2, 16, .12], [10.4, -4.0, 2.3, 16, -.11], [9.6, 1.0, 1.7, 12, .15], [10.6, 5.6, 2.6, 18, -.10], [-4.2, 8.6, 1.7, 12, .15], [.6, 9.4, 2.2, 16, -.12], [5.4, 8.8, 1.7, 12, .15], [-3.2, -8.8, 2.0, 14, -.13], [3.0, -8.9, 2.3, 16, .11]] as number[][]) { const m = new THREE.Mesh(L.gear(r, n, .22), fm); m.position.set(MAZE_AT[0] + x, -.78, MAZE_AT[1] + z); P.root.add(m); this.deco.push({ m, v }); m.userData.by = -1; } }
    { const w = GRID[0].length * CELL, h = GRID.length * CELL, T = 7, wm = L.mat('wall'); for (const [x, z, a, b] of [[-(w + T) / 2, 0, T, h + T * 2], [(w + T) / 2, 0, T, h + T * 2], [0, -(h + T) / 2, w, T], [0, (h + T) / 2, w, T]]) { const o = new THREE.Mesh(P.track(new THREE.BoxGeometry(a, .45, b)), wm); o.position.set(MAZE_AT[0] + x, .225, MAZE_AT[1] + z); P.root.add(o); this.deco.push({ m: o, v: 0 }); } } // 迷宫外面一圈厚石墙：镜头边上不再露出黑底
    this.walls.frustumCulled = this.floor.frustumCulled = false; P.root.add(this.walls, this.floor);
    { const bm = L.mat('brass'), big = L.gear(0.40, 12, 0.07), mid = L.gear(0.28, 9, 0.07), hub = P.track(new THREE.CylinderGeometry(0.085, 0.12, 0.17, 14)), nut = P.track(new THREE.SphereGeometry(0.075, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2)); // 墙顶上的大齿轮：修好几处就有几组转起来
      for (const [c, r, g, by] of [[2, 2, 0, 0], [2.78, 2.05, 1, 0], [8, 2.05, 0, 1], [6, 3.6, 1, 1], [10, 2, 1, 0], [4, 4.5, 0, 2], [3, 5.95, 1, 0], [9, 6, 0, 1], [5, 6, 1, 2], [3, 8.4, 0, 0], [8.05, 9, 0, 1], [7, 8.1, 1, 1], [12, 4, 0, 2], [0, 6, 0, 1], [6, 10, 1, 2]] as [number, number, 0 | 1, number][]) { const p = cellAt(c, r), m = new THREE.Mesh(g ? mid : big, bm); m.position.set(p[0], 0.46, p[1]); P.root.add(m); this.deco.push({ m, v: g ? -1.35 : 0.92 }); m.userData.by = by; { const h = new THREE.Mesh(hub, bm), k = new THREE.Mesh(nut, bm); h.position.set(p[0], 0.52, p[1]); k.position.set(p[0], 0.625, p[1]); if (g) { h.scale.set(.75, 1, .75); k.scale.setScalar(.75); } P.root.add(h, k); this.deco.push({ m: h, v: 0 }, { m: k, v: 0 }); } }
      const pm = L.mat('pipe'), pipe = P.track(new THREE.CylinderGeometry(0.055, 0.055, 1, 8)); for (const [c0, r0, c1, r1] of [[0, 0, 12, 0], [0, 0, 0, 5], [12, 0, 12, 3], [0, 10, 5, 10], [7, 10, 12, 10]]) { const a = cellAt(c0, r0), b = cellAt(c1, r1), m = new THREE.Mesh(pipe, pm); m.position.set((a[0] + b[0]) / 2, 0.52, (a[1] + b[1]) / 2 + 0.28); m.scale.y = Math.hypot(b[0] - a[0], b[1] - a[1]); m.rotation.set(r0 === r1 ? 0 : Math.PI / 2, 0, r0 === r1 ? Math.PI / 2 : 0); P.root.add(m); this.deco.push({ m, v: 0 }); } }
    { // 墙顶的小铁火盆、过道墙根的碎石：只是摆设，不挡路
      const em = L.ember(), bm = P.std(0x2e2824, 0x0c0705), rm = P.std(0x9a6a30, 0x3a1f08), cm = P.std(0x3a0e04, 0xe04a10), bowl = P.track(new THREE.CylinderGeometry(.125, .07, .10, 14, 1, true)), foot = P.track(new THREE.CylinderGeometry(.175, .19, .022, 18)), rim = P.track(new THREE.TorusGeometry(.126, .014, 6, 18)), coal = P.track(new THREE.IcosahedronGeometry(.036, 0)), lip = P.track(new THREE.TorusGeometry(.18, .011, 6, 20));
      for (const [c, r] of TORCH) { const p = cellAt(c, r), a = new THREE.Mesh(foot, bm), b = new THREE.Mesh(bowl, bm), f = new THREE.Mesh(em.g, em.m); a.position.set(p[0], .462, p[1]); b.position.set(p[0], .53, p[1]); f.position.set(p[0], .57, p[1]); f.renderOrder = 6; const ex = [new THREE.Mesh(rim, rm), new THREE.Mesh(lip, rm), ...[0, 1, 2, 3, 4].map(() => new THREE.Mesh(coal, cm))]; ex.forEach((e, k) => { if (k < 2) { e.rotation.x = Math.PI / 2; e.position.set(p[0], k ? .476 : .582, p[1]); } else { const q = k * 1.257; e.position.set(p[0] + Math.cos(q) * .062, .565, p[1] + Math.sin(q) * .062); e.rotation.set(q, q * 2, 0); } }); P.root.add(a, b, f, ...ex); for (const m of [a, b, f, ...ex]) this.deco.push({ m, v: 0 }); } /* 托盘、铁碗、铜边、几块红炭 */
      const h = (n: number) => { const v = Math.sin(n * 91.7) * 4375.5; return v - Math.floor(v); }, S: THREE.Matrix4[] = [], q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), ps = new THREE.Vector3();
      this.fc.forEach(([c, r], i) => { const p = cellAt(c, r), D = ([[1, 0], [-1, 0], [0, 1], [0, -1]] as XZ[]).filter(([a, b]) => !open(c + a, r + b)); if (!D.length || h(i) > .62) return; const [dx, dz] = D[Math.floor(h(i + 40) * D.length)]; for (let k = 0; k < 2 + Math.floor(h(i + 7) * 3); k++) { const s = .030 + .055 * h(i * 5 + k), t = (h(i * 3 + k * 2) - .5) * CELL * .75, o = CELL / 2 - s * .8 - h(i + k * 9) * .07; S.push(new THREE.Matrix4().compose(ps.set(p[0] + dx * o + dz * t, s * .35, p[1] + dz * o + dx * t), q.setFromEuler(e.set(h(k + i) * 6, h(k * 3 + i) * 6, h(k * 7 + i) * 6)), sc.set(s, s * .7, s * 1.15))); } });
      const im = new THREE.InstancedMesh(P.track(new THREE.IcosahedronGeometry(1, 0)), L.mat('floor'), S.length); S.forEach((m, i) => im.setMatrixAt(i, m)); im.frustumCulled = false; P.root.add(im); this.deco.push({ m: im, v: 0 }); }
    this.light(new THREE.Vector3(1e6, 0, 0));
    P.col(MAZE_AT[0], -0.5, MAZE_AT[1], 15, 1, 13); // 地面
    GRID.forEach((row, r) => { let c = 0; while (c < row.length) { if (open(c, r)) { c++; continue; } let e = c; while (e < row.length && !open(e, r)) e++; const a = cellAt(c, r), b = cellAt(e - 1, r); P.col((a[0] + b[0]) / 2, 1, a[1], (e - c) * CELL, 2, CELL); c = e; } });
    const ar = L.arrow(); // 荧光粉笔箭头，长相在 ch3_maze_look.ts
    this.arrows = FORKS.map((f) => { const p = cellAt(f.c, f.r), o = P.mesh(ar.g, ar.m, p[0], 0.04, p[1]); o.rotation.order = 'YXZ'; o.rotation.x = -Math.PI / 2; o.visible = false; return o; });
    this.gears = GEARS.map(([c, r]) => { const p = cellAt(c, r), g = new THREE.Group(); g.position.set(p[0], 0.33, p[1] - 0.45); g.rotation.order = 'XYZ'; g.rotation.x = -0.42; P.root.add(g); const gm = P.std(0xe0a840, 0x9a6414), d = new THREE.Mesh(L.gear(0.29, 9, 0.07), gm); d.rotation.x = Math.PI / 2; g.add(d); /* 斜靠在墙面上，后面有轴座 */ const bm = P.std(0x5a3c1c, 0x1c1006), ax = new THREE.Mesh(P.track(new THREE.CylinderGeometry(0.05, 0.05, 0.20, 12)), bm), bk = new THREE.Mesh(P.track(new THREE.BoxGeometry(0.30, 0.22, 0.10)), bm); ax.rotation.x = Math.PI / 2; ax.position.z = 0.02; g.add(ax); bk.position.set(p[0], 0.30, p[1] - 0.53); P.root.add(bk); this.deco.push({ m: bk, v: 0 }); { const h = P.mesh(new THREE.TorusGeometry(0.46, 0.045, 8, 40), P.glow(0x8fe8ff, 0.9), 0, 0, 0, g); h.name = 'halo'; h.renderOrder = 3; } return g; }); /* 淡蓝圈 = 要修的齿轮，和墙上的装饰齿轮分开 */
    for (const t of TURN) { const p = cellAt(...t.a); this.turns.push({ m: P.box(p[0], 0.4, p[1], CELL * 0.96, 0.8, CELL * 0.96, 0xb0502a, 0x5a1c08), col: P.col(p[0], 1, p[1], CELL, 2, CELL), at: null }); }
    { const gm = L.mat('gate'); for (const T of this.turns) T.m.material = gm; }
    { const p = cellAt(...DOOR); this.door = P.mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.1, 24), P.std(0x7ad0ff, 0x2a80c0), p[0] - 0.45, 0.42, p[1]); this.door.rotation.z = Math.PI / 2; { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!, g = x.createLinearGradient(0, 0, 128, 128); g.addColorStop(0, '#d8f4ff'); g.addColorStop(.38, '#5aa8d8'); g.addColorStop(1, '#17426e'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); x.globalAlpha = .55; x.fillStyle = '#fff'; for (const [a, b] of [[18, 16], [46, 7]]) { x.beginPath(); x.moveTo(a, 128); x.lineTo(a + b, 128); x.lineTo(a + b + 70, 0); x.lineTo(a + 70, 0); x.fill(); } x.globalAlpha = 1; x.strokeStyle = '#6b4a1c'; x.lineWidth = 9; x.beginPath(); x.moveTo(64, 0); x.lineTo(64, 128); x.moveTo(0, 64); x.lineTo(128, 64); x.stroke(); const t = new THREE.CanvasTexture(c); P.track(t as never); t.colorSpace = THREE.SRGBColorSpace; const dm = this.door.material as THREE.MeshStandardMaterial; dm.map = t; dm.emissiveMap = t; dm.color.setHex(0xffffff); dm.emissive.setHex(0x9fd4ff); } const r = P.mesh(new THREE.TorusGeometry(0.44, 0.06, 8, 28), P.std(0xc8923a, 0x5a3a0c), p[0] - 0.42, 0.42, p[1]); r.rotation.y = Math.PI / 2; }
    P.box(WINDOW[0], 1.2, TOWER[1] + 3.02, 1.1, 0.8, 0.12, 0xffe6a0, 0xffc860); P.box(WINDOW[0] - 1.6, 0.35, TOWER[1] + 2.75, 0.7, 0.7, 0.2, 0x14100c); // 透视窗、甲溯钻进去的矮洞
  }
  restore() { /* 迷宫里的箭头、齿轮都在存档里，进来时照着画 */ }
  /** 现在被转门挡住的格子 */
  private shut() { const s = this.P.s; return TURN.map((t) => (s.gears[t.by] ? t.b : t.a)); }
  private light(p: THREE.Vector3, t = 0) { this.L.light(p.x, p.z, GEARS.map((g, k) => (this.P.s.gears[k] ? cellAt(...g) : null)), t); }
  // ---------- 甲寻：看图 ----------
  private cur = -1; private haloT = 0;
  map(msg = '') {
    const P = this.P, s = P.s, u = 24, jd = this.at, X = (c: number) => c * u + u / 2; if (this.inside) { this.leaveRoom(); } if (P.g.active !== 'jiaxun') P.sw('jiaxun');
    const arrow = (f: (typeof FORKS)[number], d: Dir) => { const a = { U: 0, R: 90, D: 180, L: 270 }[d]; const q = { U: [0, -1], R: [1, 0], D: [0, 1], L: [-1, 0] }[d]; return `<g transform="translate(${X(f.c) + q[0] * 17.5} ${X(f.r) + q[1] * 17.5}) rotate(${a})"><path d="M0 -8L8.500 5H-8.500Z" fill="#2f9a4a" stroke="#fffef8" stroke-width="1.600" stroke-linejoin="round"/></g>`; }, hitDoor = ([c, r]: readonly number[]) => FORKS.some((f, i) => { const d = s.arrows[i], q = d && { U: [0, -1], R: [1, 0], D: [0, 1], L: [-1, 0] }[d]; return !!q && f.c + q[0] === c && f.r + q[1] === r; });
    const svg = `<svg viewBox="0 0 ${13 * u} ${11 * u}" width="100%" ><rect width="${13 * u}" height="${11 * u}" rx="8" fill="#5a4630"/>${this.fc.map(([c, r]) => `<rect x="${c * u}" y="${r * u}" width="${u}" height="${u}" fill="#f0e2bf"/>`).join('')}${GEARS.map(([c, r], i) => `<g transform="translate(${X(c) - 11} ${X(r) - 11}) scale(.92)" style="color:${s.gears[i] ? '#2f7a40' : '#b0601a'};--id:#f0e2bf">${s.gears[i] ? '<circle cx="12" cy="12" r="11" fill="#2f7a40"/><path d="M6 12.500l4 4 8-8.500" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/>' : GEAR}</g>`).join('')}<g transform="translate(${X(DOOR[0]) - 11} ${X(DOOR[1]) - 12}) scale(.92)">${DOOR_ART}</g>${FORKS.map((f, i) => (s.arrows[i] ? arrow(f, s.arrows[i]!) : '')).join('')}${this.shut().map(([c, r]) => `<rect x="${c * u + 2}" y="${r * u + 2}" width="${u - 4}" height="${u - 4}" rx="3" fill="#c8552a"${hitDoor([c, r]) ? ' stroke="#ffd257" stroke-width="3.5"' : ''}/><path d="M${c * u + 7} ${r * u + 7} l10 10 m0 -10 l-10 10" stroke="#fff" stroke-width="2.5"/>`).join('')}${FORKS.map((f, i) => `<circle cx="${X(f.c)}" cy="${X(f.r)}" r="11.500" fill="${this.cur === i ? '#ffc838' : '#fffaf0'}" stroke="#7a5a32" stroke-width="1.500"/><text x="${X(f.c)}" y="${X(f.r) + 5.5}" font-size="15.500" font-weight="700" text-anchor="middle" fill="#14342a">${i + 1}</text>`).join('')}<circle cx="${X(jd[0])}" cy="${X(jd[1])}" r="5" fill="#4f9ea0" stroke="#fff" stroke-width="2"/></svg>`;
    P.panel('甲寻看到的图', `<p class="q">${msg || '给甲溯放箭头，带他去修齿轮'}</p><div class="two mz"><div class="fig">${svg}</div><div class="fk">` + FORKS.map((f, i) => `<div class="${this.cur === i ? 'cur' : ''}"><b>${i + 1}</b>${f.opts.map((d) => `<button data-a="a${i}${d}" aria-label="${i + 1} 号往${NAME[d]}" class="${s.arrows[i] === d ? 'on' : ''}">${ARW(d)}${NAME[d]}</button>`).join('')}</div>`).join('') + `</div></div><div class="lg"><span>${LG('<circle cx="12" cy="12" r="7" fill="#4f9ea0" stroke="#fff" stroke-width="2"/>')}甲溯在这里</span><span>${LG(`<g style="color:#b0601a;--id:#f0e2bf">${GEAR}</g>`)}要修的齿轮</span><span>${LG('<rect x="3" y="3" width="18" height="18" rx="3" fill="#c8552a"/><path d="M8 8l8 8M16 8l-8 8" stroke="#fff" stroke-width="2.500"/>')}过不去的门</span><span>${LG(DOOR_ART)}出口</span></div><p class="nt2">修好一个齿轮，红色的门就会动。</p><div class="row end"><button class="alt" data-a="close">先不爬</button><button data-a="in">换甲溯去爬</button></div>`,
      { ...Object.fromEntries(FORKS.flatMap((f, i) => f.opts.map((d) => ['a' + i + d, () => { this.cur = i; s.arrows[i] = s.arrows[i] === d ? null : d; P.sfx('tick'); P.save(); P.progress(); this.map(); }]))), in: () => { P.closePanel(); this.enter(); }, close: () => { P.closePanel(); this.rejoin(); } }, 'water');
  }
  private enter() {
    const P = this.P; this.inside = true; P.post('jiaxun', { at: WINDOW, pose: 'hold', look: TOWER }); P.setSquad(LAKE, 'jiashuo'); P.place('jiashuo', cellAt(...this.at), 0); P.g.ui.fade(false);
    P.then('jiashuo', '里面好黑……哥哥，你要一直跟我说话哦。', 2.6, 'maze_in'); P.then('jiaxun', '知道啦。看到绿箭头就照着走。', 2.2, 'maze_in2');
  }
  private leaveRoom() { const P = this.P, p = P.local(P.g.actors.jiashuo), c = Math.round((p.x - MAZE_AT[0]) / CELL + CC), r = Math.round((p.z - MAZE_AT[1]) / CELL + CR); if (this.fc.some((q) => q[0] === c && q[1] === r)) this.at = [c, r]; this.inside = false; this.hold = 0; P.bar(null, 0); this.camOff(); P.place('jiashuo', [WINDOW[0] - 1.6, WINDOW[1]], Math.PI); }
  private rejoin() { const P = this.P; P.unpost('jiaxun'); if (P.g.squad.length < 6) P.setSquad(['tangtuan', 'hanhan', 'paipai', 'oudi', ...LAKE], 'jiaxun'); }
  private camOff() { const q = (window as any).__qhd; if (q) delete q.camOverride; }
  update(dt: number, t: number) {
    const P = this.P, s = P.s; if (!this.inside) return; const j = P.g.actors.jiashuo, p = P.local(j), O = P.sh.world(0, 0, 0), q = (window as any).__qhd;
    if (q) q.camOverride = { pos: [O.x + p.x, 4.25, O.z + p.z + 2.15], look: [O.x + p.x, 0.35, O.z + p.z - 0.05] }; this.light(p, t);
    const near = (c: XZ, d = 0.85) => { const w = cellAt(...c); return Math.hypot(p.x - w[0], p.z - w[1]) < d; };
    const g = this.gearNear(); if (g >= 0 && P.g.input.down('KeyE')) { if (Math.floor(this.hold / 0.4) !== Math.floor((this.hold + dt) / 0.4)) P.sfx('ratchet'); this.hold += dt; if (this.hold >= 2) { P.sfx('gear'); s.gears[g] = true; P.sfx(s.gears.every(Boolean) ? 'unlock' : 'rumble'); this.hold = 0; P.save(); P.progress(); const n = s.gears.filter(Boolean).length; P.now('jiashuo', '咔哒！它转起来了！', 1.8); P.then(null, n < 3 ? '（远处「轰隆」一声，有一扇门转了过去。）' : '（小门的锁「啪」地开了。）', 2.2); P.then('jiaxun', n === 3 ? '三个都好了！小门开了，我来画回来的路（按 G 换到我这里）。' : '路变了！等我重新看图、改箭头（按 G 换到我这里）。', 3.2); } } else this.hold = 0;
    P.bar(g >= 0 ? (this.hold > 0 ? '甲溯在修齿轮' : '按住，修好齿轮') : null, this.hold / 2, 'jiashuo', 'E', g >= 0 && !this.hold);
    this.shut().forEach((c) => { const w = cellAt(...c); if (Math.hypot(p.x - w[0], p.z - w[1]) < 1.15) P.then('jiashuo', '这里有一扇大门挡着，推不动！', 2, 'turn_' + c.join('_')); });
    const dd = DEAD.findIndex((c) => near(c)); if (dd >= 0 && this.deadNow !== dd) { P.sfx('soft'); P.now('jiaxun', '前面不通。没事，退回来一点。', 2.2); P.err(); } this.deadNow = dd;
    if (near(DOOR, 0.7)) { if (s.gears.every(Boolean)) this.done(); else P.then('jiashuo', '这里有扇小门！可是锁着……', 2, 'door_locked_' + s.gears.filter(Boolean).length); }
  }
  private done() {
    const P = this.P; this.leaveRoom(); this.rejoin(); P.sfx('win'); P.goto('lamps'); P.look(0); P.now('jiashuo', '我出来啦！里面的齿轮都转起来了！', 2.4); P.then('jiaxun', '……还行嘛。', 1.8); P.then('jiashuo', '哥哥夸我了！', 1.8); P.giveLeaf('jiashuo'); P.tower.begin();
  }
  e() {
    const P = this.P; if (this.inside || P.dist(WINDOW) > 2.4) return this.inside; const w = P.g.active;
    if (w === 'jiaxun') { P.g.ui.clearLines(); this.map(); P.progress(); } else if (w === 'jiashuo') { P.now('jiashuo', '这个洞我钻得进去！可是里面有好多岔路……哥哥先帮我看图。', 2.8); } else { P.now(w, '窗子里能看见里面的路，弯弯绕绕的。甲寻最会看这种图。', 2.6); P.err(); } return true;
  }
  g() { if (!this.inside) return false; this.map('改好箭头，甲溯接着爬'); return true; }
  q() { if (this.inside) { this.P.now('jiashuo', '看到齿轮就按住 E，我会修！', 1.8); return true; } return false; }
  /** 现在该怎么走（第三级提示直接画好） */
  right(): (Dir | null)[] { const s = this.P.s, a = s.arrows, g = s.gears; return !g[0] ? ['L', 'U', a[2], a[3], a[4], a[5]] : !g[1] ? ['R', a[1], 'U', 'R', 'R', a[5]] : !g[2] ? ['R', a[1], 'U', 'U', a[4], 'L'] : ['R', a[1], 'U', 'L', a[4], a[5]]; }
  help() { const s = this.P.s; s.arrows = this.right(); this.P.save(); }
  anim(dt: number) {
    { const O = this.P.sh.world(0, 0, 0); this.shut().forEach((c, i) => { const T = this.turns[i]; if (T.at && T.at[0] === c[0] && T.at[1] === c[1]) return; T.at = c; const w = cellAt(...c); T.m.position.set(w[0], 0.4, w[1]); T.col.setTranslation({ x: O.x + w[0], y: 1, z: O.z + w[1] }); }); }
    const s = this.P.s; s.arrows.forEach((d, i) => { const o = this.arrows[i]; o.visible = !!d; if (d) o.rotation.y = ANG[d]; }); this.haloT += dt; this.gears.forEach((g, i) => { if (s.gears[i]) g.rotation.z += dt * 2; const h = g.getObjectByName('halo'); if (h) { h.visible = !s.gears[i] && this.inside; h.scale.setScalar(1 + Math.sin(this.haloT * 4) * 0.1); } }); /* 要修的那几个外面有一圈亮光，和墙上的装饰分得开 */ this.walls.visible = this.floor.visible = this.inside; for (const d of this.deco) { d.m.visible = this.inside; if (this.inside && d.v && (d.m.userData.by < 0 || s.gears[d.m.userData.by as number])) d.m.rotation.y += dt * d.v; }
    (this.door.material as THREE.MeshStandardMaterial).emissiveIntensity = s.gears.every(Boolean) ? 1.4 : 0.15;
  }
  step(): Step { return this.inside ? 'crawl' : 'map'; }
  target(st: Step): XZ | null { return st === 'map' ? WINDOW : null; }
  task(st: Step): Task {
    const P = this.P, k = P.s.gears.filter(Boolean).length, n: Task['n'] = [k, 3, '齿轮'];
    return st === 'map' ? { title: '修好灯塔', tip: P.next('jiaxun', '到亮着的小窗前，按 [E] 看图'), n } : { title: '修好灯塔', tip: k === 3 ? '齿轮都转了，从小门出来' : this.gearNear() >= 0 ? '按住 [E]，修好它' : '照着绿箭头爬，找到齿轮', n, side: { at: '窗外', who: ['jiaxun'], text: '按 [G] 让他改箭头' } };
  }
  private gearNear() { const p = this.P.local(this.P.g.actors.jiashuo); return GEARS.findIndex((c, i) => { const w = cellAt(...c); return !this.P.s.gears[i] && Math.hypot(p.x - w[0], p.z - w[1]) < 0.85; }); }
  keys(k: [string, string][]) { const P = this.P; if (this.inside) { if (this.gearNear() >= 0) k.push(['E', '修齿轮（按住）']); k.push(['G', '换甲寻改箭头']); } else if (P.dist(WINDOW) < 2.4) k.push(['E', P.g.active === 'jiaxun' ? '看图' : '看看小窗']); }
  safe(): XZ | null { return this.inside ? cellAt(...START) : LANDING; }
  dispose() { this.camOff(); this.L.dispose(); this.walls.dispose(); this.floor.dispose(); }
}
