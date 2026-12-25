// S7：灯塔底座的小迷宫（中等：4 个岔口、2 条死路、2 处齿轮、1 扇小门）。甲寻在窗外看图放箭头，甲溯在里面照着爬，只看得清身边一小块。
import * as THREE from 'three';
import { LAKE, type Ch3Play } from './chapter3_play';
import { CELL, LANDING, MAZE_AT, TOWER, WINDOW, type XZ } from './ch3_layout';
import type { Dir, Part, Step } from './ch3_state';

const GRID = ['###########', '#G..#.#..H#', '###.#.#.###', '#X........#', '#########.#', '#.........#', '#####.#####', '#####S#####', '###########'];
export const FORKS: { c: number; r: number; opts: Dir[] }[] = [{ c: 5, r: 5, opts: ['L', 'R'] }, { c: 7, r: 3, opts: ['U', 'L'] }, { c: 5, r: 3, opts: ['U', 'L'] }, { c: 3, r: 3, opts: ['U', 'L'] }];
const GEARS: XZ[] = [[9, 1], [1, 1]], DOOR: XZ = [1, 3], START: XZ = [5, 7], DEAD: XZ[] = [[1, 5], [5, 1]];
const NAME: Record<Dir, string> = { L: '← 左', R: '右 →', U: '↑ 上', D: '↓ 下' }, ANG: Record<Dir, number> = { U: 0, L: Math.PI / 2, D: Math.PI, R: -Math.PI / 2 };
export const cellAt = (c: number, r: number): XZ => [MAZE_AT[0] + (c - 5) * CELL, MAZE_AT[1] + (r - 4) * CELL];
export class Maze implements Part {
  stages: Part['stages'] = ['maze'];
  inside = false; private at: XZ = START; private walls: THREE.InstancedMesh; private floor: THREE.InstancedMesh; private wc: XZ[] = []; private fc: XZ[] = []; private arrows: THREE.Mesh[]; private gears: THREE.Group[]; private door: THREE.Mesh; private hold = 0; private deadNow = -1;
  constructor(private P: Ch3Play) {
    const open = (c: number, r: number) => (GRID[r]?.[c] ?? '#') !== '#'; GRID.forEach((row, r) => [...row].forEach((ch, c) => (ch === '#' ? this.wc : this.fc).push([c, r])));
    const wg = P.track(new THREE.BoxGeometry(CELL, 0.45, CELL)), fg = P.track(new THREE.BoxGeometry(CELL * 0.98, 0.1, CELL * 0.98)), m = P.glow(0xffffff), M = new THREE.Matrix4();
    this.walls = new THREE.InstancedMesh(wg, m, this.wc.length); this.floor = new THREE.InstancedMesh(fg, m, this.fc.length);
    this.wc.forEach(([c, r], i) => { const p = cellAt(c, r); this.walls.setMatrixAt(i, M.makeTranslation(p[0], 0.225, p[1])); }); this.fc.forEach(([c, r], i) => { const p = cellAt(c, r); this.floor.setMatrixAt(i, M.makeTranslation(p[0], -0.05, p[1])); });
    this.walls.frustumCulled = this.floor.frustumCulled = false; P.root.add(this.walls, this.floor); this.light(new THREE.Vector3(1e6, 0, 0));
    P.col(MAZE_AT[0], -0.5, MAZE_AT[1], 14, 1, 12); // 地面
    GRID.forEach((row, r) => { let c = 0; while (c < row.length) { if (open(c, r)) { c++; continue; } let e = c; while (e < row.length && !open(e, r)) e++; const a = cellAt(c, r), b = cellAt(e - 1, r); P.col((a[0] + b[0]) / 2, 1, a[1], (e - c) * CELL, 2, CELL); c = e; } });
    const shape = new THREE.Shape(); shape.moveTo(0, 0.5); shape.lineTo(0.36, 0.05); shape.lineTo(0.13, 0.05); shape.lineTo(0.13, -0.42); shape.lineTo(-0.13, -0.42); shape.lineTo(-0.13, 0.05); shape.lineTo(-0.36, 0.05); shape.closePath();
    this.arrows = FORKS.map((f) => { const p = cellAt(f.c, f.r), o = P.mesh(new THREE.ShapeGeometry(shape), P.glow(0x3fd060), p[0], 0.04, p[1]); o.rotation.order = 'YXZ'; o.rotation.x = -Math.PI / 2; o.visible = false; return o; });
    this.gears = GEARS.map(([c, r]) => { const p = cellAt(c, r), g = new THREE.Group(); g.position.set(p[0], 0.5, p[1] - 0.35); P.root.add(g); const gm = P.std(0xd8a03a, 0x8a5a10); const d = P.mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.1, 16), gm, 0, 0, 0, g); d.rotation.x = Math.PI / 2; for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, t = P.mesh(new THREE.BoxGeometry(0.1, 0.12, 0.1), gm, Math.cos(a) * 0.32, Math.sin(a) * 0.32, 0, g); t.rotation.z = a; } return g; });
    { const p = cellAt(...DOOR); this.door = P.box(p[0] - 0.45, 0.4, p[1], 0.1, 0.8, 0.8, 0x7ad0ff, 0x2a80c0); }
    P.box(WINDOW[0], 1.2, TOWER[1] + 3.02, 1.1, 0.8, 0.12, 0xffe6a0, 0xffc860); P.box(WINDOW[0] - 1.6, 0.35, TOWER[1] + 2.75, 0.7, 0.7, 0.2, 0x14100c); // 透视窗、甲溯钻进去的矮洞
  }
  restore() { /* 迷宫里的箭头、齿轮都在存档里，进来时照着画 */ }
  private light(p: THREE.Vector3) {
    const C = new THREE.Color(), s = this.P.s, set = (im: THREE.InstancedMesh, cells: XZ[], base: number, dim: number) => { cells.forEach(([c, r], i) => { const q = cellAt(c, r); let d = Math.hypot(q[0] - p.x, q[1] - p.z); GEARS.forEach((g, k) => { if (s.gears[k]) d = Math.min(d, Math.hypot(g[0] - c, g[1] - r) * CELL + 0.8); }); im.setColorAt(i, C.setHex(base).multiplyScalar(dim + (1 - dim) * (1 - THREE.MathUtils.smoothstep(d, 1.5, 3.3)))); }); if (im.instanceColor) im.instanceColor.needsUpdate = true; };
    set(this.walls, this.wc, 0x4a3826, 0.12); set(this.floor, this.fc, 0xd8c49a, 0.03);
  }
  // ---------- 甲寻：看图 ----------
  map(msg = '') {
    const P = this.P, s = P.s, u = 24, jd = this.at, X = (c: number) => c * u + u / 2; if (this.inside) { this.leaveRoom(); } if (P.g.active !== 'jiaxun') P.sw('jiaxun');
    const arrow = (f: (typeof FORKS)[number], d: Dir) => { const a = { U: 0, R: 90, D: 180, L: 270 }[d]; return `<g transform="translate(${X(f.c)} ${X(f.r)}) rotate(${a})"><path d="M0 -11 L7 3 H2.5 V10 H-2.5 V3 H-7Z" fill="#2f9a4a"/></g>`; };
    const svg = `<svg viewBox="0 0 ${11 * u} ${9 * u}" width="100%" style="max-width:420px"><rect width="${11 * u}" height="${9 * u}" rx="8" fill="#5a4630"/>${this.fc.map(([c, r]) => `<rect x="${c * u}" y="${r * u}" width="${u}" height="${u}" fill="#f0e2bf"/>`).join('')}${GEARS.map(([c, r], i) => `<text x="${X(c)}" y="${X(r) + 7}" font-size="20" text-anchor="middle" fill="${s.gears[i] ? '#2f9a4a' : '#b0601a'}">${s.gears[i] ? '✓' : '⚙'}</text>`).join('')}<rect x="${DOOR[0] * u + 2}" y="${DOOR[1] * u + 3}" width="7" height="${u - 6}" fill="#3a9ad8"/><text x="${X(DOOR[0]) + 4}" y="${X(DOOR[1]) + 4}" font-size="11" text-anchor="middle" fill="#1a5a8a">门</text>${FORKS.map((f, i) => (s.arrows[i] ? arrow(f, s.arrows[i]!) : `<circle cx="${X(f.c)}" cy="${X(f.r)}" r="9" fill="#fffaf0" stroke="#7a5a32"/><text x="${X(f.c)}" y="${X(f.r) + 4}" font-size="12" text-anchor="middle">${i + 1}</text>`)).join('')}<circle cx="${X(jd[0])}" cy="${X(jd[1])}" r="5" fill="#4f9ea0" stroke="#fff" stroke-width="2"/></svg>`;
    P.panel('窗子里的图（甲寻）', `<p>${msg || '甲溯（青色圆点）在里面看不见这张图。在每个岔口给他放一个箭头：先去修齿轮 ⚙，两个都修好再从小门出来。'}</p><div style="display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:center"><div style="flex:1 1 290px;max-width:340px">${svg}</div><div>` + FORKS.map((f, i) => `<p style="margin:6px 0">岔口 ${i + 1}：<br>${f.opts.map((d) => `<button data-a="a${i}${d}" ${s.arrows[i] === d ? 'class="on"' : ''}>${NAME[d]}</button>`).join(' ')}</p>`).join('') + '</div></div><p><button data-a="in">换甲溯去爬 →</button> <button data-a="close">先不爬</button></p>',
      { ...Object.fromEntries(FORKS.flatMap((f, i) => f.opts.map((d) => ['a' + i + d, () => { s.arrows[i] = s.arrows[i] === d ? null : d; P.save(); P.progress(); this.map(); }]))), in: () => { P.closePanel(); this.enter(); }, close: () => { P.closePanel(); this.rejoin(); } });
  }
  private enter() {
    const P = this.P; this.inside = true; P.post('jiaxun', { at: WINDOW, pose: 'hold', look: TOWER }); P.setSquad(LAKE, 'jiashuo'); P.place('jiashuo', cellAt(...this.at), 0); P.g.ui.fade(false);
    P.then('jiashuo', '里面好黑……哥哥，你要一直跟我说话哦。', 2.6, 'maze_in'); P.then('jiaxun', '知道啦。看到绿箭头就照着走。', 2.2, 'maze_in2');
  }
  private leaveRoom() { const P = this.P, p = P.local(P.g.actors.jiashuo), c = Math.round((p.x - MAZE_AT[0]) / CELL + 5), r = Math.round((p.z - MAZE_AT[1]) / CELL + 4); if (this.fc.some((q) => q[0] === c && q[1] === r)) this.at = [c, r]; this.inside = false; this.hold = 0; P.bar(null, 0); this.camOff(); P.place('jiashuo', [WINDOW[0] - 1.6, WINDOW[1]], Math.PI); }
  private rejoin() { const P = this.P; P.unpost('jiaxun'); if (P.g.squad.length < 6) P.setSquad(['tangtuan', 'hanhan', 'paipai', 'oudi', ...LAKE], 'jiaxun'); }
  private camOff() { const q = (window as any).__qhd; if (q) delete q.camOverride; }
  update(dt: number, _t: number) {
    const P = this.P, s = P.s; if (!this.inside) return; const j = P.g.actors.jiashuo, p = P.local(j), O = P.sh.world(0, 0, 0), q = (window as any).__qhd;
    if (q) q.camOverride = { pos: [O.x + p.x, 7.4, O.z + p.z + 1.5], look: [O.x + p.x, 0.3, O.z + p.z] }; this.light(p);
    const near = (c: XZ, d = 0.85) => { const w = cellAt(...c); return Math.hypot(p.x - w[0], p.z - w[1]) < d; };
    const g = GEARS.findIndex((c, i) => !s.gears[i] && near(c)); if (g >= 0 && P.g.input.down('KeyE')) { this.hold += dt; if (this.hold >= 2) { s.gears[g] = true; this.hold = 0; P.save(); P.progress(); P.now('jiashuo', '咔哒！它转起来了！', 1.8); P.then('jiaxun', s.gears.every(Boolean) ? '两个都好了！往小门走，我在外面等你。' : '厉害。还有一个，等我改一下箭头（按 G 换到我这里）。', 3); } } else this.hold = 0;
    P.bar(g >= 0 ? (this.hold > 0 ? '甲溯在修齿轮' : '按住 E 修齿轮') : null, this.hold / 2);
    const dd = DEAD.findIndex((c) => near(c)); if (dd >= 0 && this.deadNow !== dd) { P.now('jiaxun', '前面不通。没事，退回来一点。', 2.2); P.err(); } this.deadNow = dd;
    if (near(DOOR, 0.7)) { if (s.gears.every(Boolean)) this.done(); else P.then('jiashuo', '这里有扇小门！可是锁着……', 2, 'door_locked_' + s.gears.filter(Boolean).length); }
  }
  private done() {
    const P = this.P; this.leaveRoom(); this.rejoin(); P.goto('lamps'); P.look(0); P.now('jiashuo', '我出来啦！里面的齿轮都转起来了！', 2.4); P.then('jiaxun', '……还行嘛。', 1.8); P.then('jiashuo', '哥哥夸我了！', 1.8); P.giveLeaf('jiashuo'); P.tower.begin();
  }
  e() {
    const P = this.P; if (this.inside || P.dist(WINDOW) > 2.4) return this.inside; const w = P.g.active;
    if (w === 'jiaxun') { P.g.ui.clearLines(); this.map(); P.progress(); } else if (w === 'jiashuo') { P.now('jiashuo', '这个洞我钻得进去！可是里面有好多岔路……哥哥先帮我看图。', 2.8); } else { P.now(w, '窗子里能看见里面的路，弯弯绕绕的。甲寻最会看这种图。', 2.6); P.err(); } return true;
  }
  g() { if (!this.inside) return false; this.map('改好箭头，再换甲溯接着爬。他还在原来的地方。'); return true; }
  q() { if (this.inside) { this.P.now('jiashuo', '看到齿轮就按住 E，我会修！', 1.8); return true; } return false; }
  /** 现在该怎么走（第三级提示直接画好） */
  right(): (Dir | null)[] { const s = this.P.s; return !s.gears[0] ? ['R', 'U', s.arrows[2], s.arrows[3]] : ['R', 'L', 'L', s.gears[1] ? 'L' : 'U']; }
  help() { const s = this.P.s; s.arrows = this.right(); this.P.save(); }
  anim(dt: number) {
    const s = this.P.s; s.arrows.forEach((d, i) => { const o = this.arrows[i]; o.visible = !!d; if (d) o.rotation.y = ANG[d]; }); this.gears.forEach((g, i) => { if (s.gears[i]) g.rotation.z += dt * 2; }); this.walls.visible = this.floor.visible = this.inside;
    (this.door.material as THREE.MeshStandardMaterial).emissiveIntensity = s.gears.every(Boolean) ? 1.4 : 0.15;
  }
  step(): Step { return this.inside ? 'crawl' : 'map'; }
  target(st: Step): XZ | null { return st === 'map' ? WINDOW : null; }
  objective(st: Step) { const n = this.P.s.gears.filter(Boolean).length; return st === 'map' ? '修灯塔：到塔下的小窗看看里面的路' : n < 2 ? `修灯塔：照着箭头爬，把两处齿轮修好（${n}/2）` : '修灯塔：齿轮都转了，从小门出来'; }
  keys(k: [string, string][]) { if (this.inside) k.push(['E', '修齿轮（按住）'], ['G', '换甲寻改箭头']); else k.push(['E', '看窗子']); }
  safe(): XZ | null { return this.inside ? cellAt(...START) : LANDING; }
  dispose() { this.camOff(); this.walls.dispose(); this.floor.dispose(); }
}
