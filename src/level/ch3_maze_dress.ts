// 灯塔底座的机关间：过道两边是砌出来的矮墙，墙后是一个个齿轮坑；齿轮装在木梁和轴上，一个咬一个；外圈是弧形的塔壁。
// 只管长相。过道在哪、哪里挡住、谜题怎么走，都在 ch3_maze.ts 里，这里一点不碰。
import * as THREE from 'three';
import type { Ch3Play } from './chapter3_play';
import type { XZ } from './ch3_layout';
import { TORCH, type MazeLook } from './ch3_maze_look';

type V3 = [number, number, number];
export interface MazeDress { objs: THREE.Object3D[]; update(dt: number, fixed: boolean[]): void }
const PIT = -.85, H1 = .418;
/** 木平台放在哪几格（列、行、上面堆什么：0 木桶 1 碎砖 2 两只桶）；不是墙的格子会自动跳过 */
const DECK: XZ3[] = [[4, 2, 0], [9, 2, 1], [2, 4, 0], [1, 6, 1], [10, 6, 2], [6, 8, 1], [11, 8, 0], [12, 2, 1], [0, 3, 0], [4, 10, 2], [9, 10, 0], [3, 0, 2], [7, 0, 1], [0, 8, 1], [12, 7, 0]];
type XZ3 = [number, number, number];

export function mazeDress(P: Ch3Play, L: MazeLook, GRID: string[], need: XZ[], cellAt: (c: number, r: number) => XZ, CELL: number): MazeDress {
  const objs: THREE.Object3D[] = [], H = CELL / 2, open = (c: number, r: number) => (GRID[r]?.[c] ?? '#') !== '#', add = <T extends THREE.Object3D>(o: T) => { o.frustumCulled = false; P.root.add(o); objs.push(o); return o; }, hh = (n: number) => { const v = Math.sin(n * 91.7 + 3.1) * 4375.5; return v - Math.floor(v); };
  const W = GRID[0].length, R = GRID.length, mid = cellAt((W - 1) / 2, (R - 1) / 2);
  // ---------- 矮墙：沿着过道的边扫一圈截面，转角斜接 ----------
  const pos: number[] = [], nor: number[] = [], uv: number[] = [], quad = (a: V3, b: V3, c: V3, d: V3, n: V3, u: [number, number, number, number], v: number) => {
    const e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], k = (e1[1] * e2[2] - e1[2] * e2[1]) * n[0] + (e1[2] * e2[0] - e1[0] * e2[2]) * n[1] + (e1[0] * e2[1] - e1[1] * e2[0]) * n[2];
    const q: [V3, number][] = [[a, u[0]], [b, u[1]], [c, u[2]], [d, u[3]]]; for (const i of k >= 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]) { pos.push(...q[i][0]); nor.push(...n); uv.push(q[i][1], v); }
  };
  const core: [number, number][] = [[0, 0], [0, H1], [.15, H1], [.15, PIT]], cope: [number, number][] = [[-.026, .362], [-.026, .430], [-.008, .452], [.156, .452], [.174, .430], [.174, .362]];
  for (let r = 0; r < R; r++) for (let c = 0; c < W; c++) { if (open(c, r)) continue; const w = cellAt(c, r);
    for (const [nx, nz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as XZ[]) { if (!open(c + nx, r + nz)) continue; const tx = nz ? 1 : 0, tz = nz ? 0 : 1;
      const end = (s: number) => (open(c + s * tx, r + s * tz) ? -1 : open(c + nx + s * tx, r + nz + s * tz) ? 0 : 1), E0 = end(-1), E1 = end(1); // 这一头：外角收、直着接、内角伸
      const at = (d: number, y: number, s: number): V3 => [w[0] + nx * (H - d) + tx * s, y, w[1] + nz * (H - d) + tz * s], al = (s: number) => (tx ? w[0] : w[1]) + s;
      const sweep = (pr: [number, number][], s0: number, s1: number, k0: number, k1: number, dy: number, tag: (i: number) => number) => { for (let i = 0; i + 1 < pr.length; i++) { const [d0, y0] = pr[i], [d1, y1] = pr[i + 1], l = Math.hypot(d1 - d0, y1 - y0), nd = -(y1 - y0) / l, ny = (d1 - d0) / l, a0 = s0 - k0 * d0, a1 = s1 + k1 * d0, b0 = s0 - k0 * d1, b1 = s1 + k1 * d1; quad(at(d0, y0 + dy, a0), at(d0, y0 + dy, a1), at(d1, y1 + dy, b1), at(d1, y1 + dy, b0), [-nx * nd, ny, -nz * nd], [al(a0), al(a1), al(b1), al(b0)], tag(i)); } };
      sweep(core, -H, H, E0, E1, 0, (i) => (i === 2 ? 2.1 : i === 1 ? 2.3 : .1));
      for (let k = 0; k < 3; k++) { const id = hh(c * 37 + r * 11 + nx * 5 + nz * 3 + k * 1.7), id2 = hh(id * 57), J = .007, cut = [-H, -H / 3 + (hh(id * 9) - .5) * .06, H / 3 + (hh(id * 5) - .5) * .06, H], c0 = k ? cut[k] : -H, c1 = k < 2 ? cut[k + 1] : H; // 压顶石：一条边三块，高低进出差一点
        const cor = (!k && E0 !== 0) || (k === 2 && E1 !== 0), sh = cor ? 0 : (id2 - .5) * .040, p2 = cope.map(([d, y]) => [d + sh, y] as [number, number]), s0 = c0 + (k ? J : E0 ? 0 : J), s1 = c1 - (k < 2 ? J : E1 ? 0 : J), dy = cor ? 0 : hh(id * 31) < .13 ? -.030 : (id - .5) * .048, tg = 1.05 + id * .4;
        sweep(p2, s0, s1, k ? 0 : E0, k < 2 ? 0 : E1, dy, () => tg);
        for (const [s, g] of [[s0, -1], [s1, 1]]) if ((g < 0 && (k || !E0)) || (g > 0 && (k < 2 || !E1))) { const q = p2.map(([d, y]) => at(d, y + dy, s)), n: V3 = [tx * g, 0, tz * g]; quad(q[0], q[1], q[4], q[5], n, [al(s), al(s), al(s), al(s)], tg); quad(q[1], q[2], q[3], q[4], n, [al(s), al(s), al(s), al(s)], tg); } }
    } }
  { const g = P.track(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); add(new THREE.Mesh(g, L.mat('kerb'))); }
  // ---------- 坑底 + 弧形塔壁 ----------
  { const o = add(new THREE.Mesh(P.track(new THREE.PlaneGeometry(26, 24)), L.mat('pit'))); o.rotation.x = -Math.PI / 2; o.position.set(mid[0], PIT, mid[1]); }
  const A = W * H + 1.75, B = R * H + 1.75, ring = (a: number): XZ => { const c = Math.cos(a), s = Math.sin(a), k = Math.pow(Math.pow(Math.abs(c) / A, 4) + Math.pow(Math.abs(s) / B, 4), -.25); return [mid[0] + c * k, mid[1] + s * k]; };
  { const p: number[] = [], n: number[] = [], u: number[] = [], ix: number[] = [], N = 144, ys = [PIT, -.42, -.36, 3.4], dd = [-.10, -.10, 0, 0]; let len = 0; for (let i = 0; i <= N; i++) { const a = i / N * Math.PI * 2, q = ring(a), q2 = ring(a + .01), q0 = ring(a - .01), t = Math.hypot(q2[0] - q0[0], q2[1] - q0[1]), nx = -(q2[1] - q0[1]) / t, nz = (q2[0] - q0[0]) / t; if (i) { const b = ring((i - 1) / N * Math.PI * 2); len += Math.hypot(q[0] - b[0], q[1] - b[1]); } ys.forEach((y, k) => { p.push(q[0] - nx * dd[k], y, q[1] - nz * dd[k]); n.push(nx, k === 1 || k === 2 ? .7 : 0, nz); u.push(len, y); }); if (i) for (let k = 0; k < 3; k++) { const b = i * 4 + k; ix.push(b - 4, b, b - 3, b - 3, b, b + 1); } }
    const g = P.track(new THREE.BufferGeometry()); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); const m = L.mat('tower'); m.side = THREE.DoubleSide; add(new THREE.Mesh(g, m)); }
  // ---------- 同一种东西合成一批画 ----------
  const S = new Map<THREE.BufferGeometry, { m: THREE.Material; M: THREE.Matrix4[] }>(), Q = new THREE.Quaternion(), E = new THREE.Euler(), put = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, ry = 0, sx = 1, sy = 1, sz = 1, rx = 0, rz = 0) => { const q = S.get(g) ?? { m, M: [] }; S.set(g, q); q.M.push(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), Q.setFromEuler(E.set(rx, ry, rz, 'YXZ')), new THREE.Vector3(sx, sy, sz))); };
  const T = <G extends THREE.BufferGeometry>(g: G) => P.track(g), wood = L.mat('wood'), stone = L.mat('pier'), iron = L.mat('iron'), brass = L.mat('brass'), log = T(new THREE.BoxGeometry(1, 1, 1)), block = T(new THREE.BoxGeometry(1, 1, 1)), shaft = T(new THREE.CylinderGeometry(.034, .034, 1, 8)), hub = T(new THREE.CylinderGeometry(.075, .10, .13, 12)), hubW = T(new THREE.CylinderGeometry(.165, .22, .21, 14)), nut = T(new THREE.SphereGeometry(.060, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2)), post = T(new THREE.CylinderGeometry(.045, .045, 1, 8));
  const used = new Set<string>(), key = (c: number, r: number) => c + ',' + r;
  // 火盆底下的石台
  for (const [c, r] of TORCH) { const p = cellAt(c, r); used.add(key(Math.round(c), Math.round(r))); put(block, stone, p[0], (PIT + .40) / 2, p[1], 0, .52, .40 - PIT, .52); put(block, stone, p[0], .418, p[1], 0, .64, .075, .64); }
  // 木平台：木桶、碎砖搁在上面
  { const tub = T(new THREE.CylinderGeometry(.19, .165, .38, 14)), hoop = T(new THREE.TorusGeometry(.187, .012, 5, 18)), lid = T(new THREE.CylinderGeometry(.168, .168, .02, 14)), bk = T(new THREE.BoxGeometry(.24, .085, .13)), staves = L.mat('gate'), rub = L.mat('rub');
    const barrel = (x: number, z: number, a: number, s = 1) => { put(tub, staves, x, .365 + .19 * s, z, a, s, s, s); put(lid, wood, x, .365 + .375 * s, z, 0, s, s, s); for (const y of [.08, .30]) put(hoop, iron, x, .365 + y * s, z, 0, s, s, s, Math.PI / 2); };
    for (const [c, r, k] of DECK) { if (open(c, r) || used.has(key(c, r))) continue; used.add(key(c, r)); const p = cellAt(c, r), alongX = !open(c - 1, r) && !open(c + 1, r); // 板子横跨在坑口上
      for (let i = 0; i < 4; i++) { const o = (i - 1.5) * .225, j = hh(c * 7 + r * 3 + i); put(log, wood, p[0] + (alongX ? o : (j - .5) * .03), .335 + j * .012, p[1] + (alongX ? (j - .5) * .03 : o), alongX ? Math.PI / 2 + (j - .5) * .05 : (j - .5) * .05, .80, .045, .205); }
      for (const s of [-.27, .27]) put(log, wood, p[0] + (alongX ? 0 : s), .27, p[1] + (alongX ? s : 0), alongX ? 0 : Math.PI / 2, .92, .09, .10);
      if (k === 1) { const a0 = c * 1.7 + r; for (const [x, y, z, q] of [[-.13, 0, -.07, .2], [.13, 0, -.05, -.3], [0, 0, .12, .1], [.02, 1, 0, .8]]) { const s = Math.sin(a0), kk = Math.cos(a0); put(bk, rub, p[0] + x * kk + z * s, .408 + y * .085, p[1] - x * s + z * kk, a0 + q); } }
      else if (k === 2) { const d = .19; barrel(p[0] - (alongX ? d : .02), p[1] - (alongX ? .02 : d), 1.1, .86); barrel(p[0] + (alongX ? d : .03), p[1] + (alongX ? .03 : d), 2.3, .74); } else barrel(p[0], p[1], c + r); } }
  // ---------- 齿轮坑：一个坑里大小齿轮一个咬一个，装在横跨坑口的木梁上 ----------
  const RB = .3626, RS = .2418, TB = H * .664, TS = H * .462, big = L.gear(TB, 12, .06, 2, 0, .755), small = L.gear(TS, 8, .06, 2, 0, .69), big1 = L.gear(TB, 12, .06, 3, 1, .755), big2 = L.gear(TB, 12, .06, 2, 2, .755), standG = L.gear(.50, 16, .11, 3, 2), wheel = L.gear(.80, 22, .14, 3), UP: { x: number; z: number; dx: number; a: number; v: number; by: number }[] = [], G: { x: number; z: number; big: boolean; st: number; a: number; v: number; by: number }[] = [], YG = .245;
  const train = (cells: XZ[], dx: number) => { const p0 = cellAt(...cells[0]), pl = cellAt(...cells[cells.length - 1]), m: XZ = [(p0[0] + pl[0]) / 2, (p0[1] + pl[1]) / 2]; let by = 0, bd = 1e9; need.forEach((g, i) => { const q = cellAt(...g), d = Math.hypot(q[0] - m[0], q[1] - m[1]); if (d < bd) { bd = d; by = i; } }); // 离哪处要修的齿轮近，就跟着哪处转
    if (hh(m[0] * 3.7 + m[1] * 1.9 + 2.2) < .46) { // 一半的坑换成竖着的大轮：半截露在外面，底下的坑空出来，不再到处都是平放的齿轮
      cells.forEach((c, i) => { const p = cellAt(...c); UP.push({ x: p[0], z: p[1], dx, a: i * .2, v: i % 2 ? -.4 : .4, by }); put(shaft, iron, p[0], -.06, p[1], 0, 1.5, .96, 1.5, dx ? Math.PI / 2 : 0, dx ? 0 : Math.PI / 2); for (const q of [-.30, .30]) { put(log, wood, p[0] + (dx ? 0 : q), -.40, p[1] + (dx ? q : 0), 0, .13, .90, .13); put(hub, brass, p[0] + (dx ? 0 : q * .55), -.06, p[1] + (dx ? q * .55 : 0), 0, 1, .7, 1, dx ? Math.PI / 2 : 0, dx ? 0 : Math.PI / 2); } }); return; }
    const n = cells.length * 2 - 1, ph = dx ? 0 : -Math.PI / 2; let rot = hh(m[0] + m[1]) * .5, f = 0; for (let i = 0; i < n; i++) { const b = i % 2 === 0, ta = Math.PI * 2 / (b ? 12 : 8), x = p0[0] + (dx ? H * i : 0), z = p0[1] + (dx ? 0 : H * i); if (i) { rot = ph + Math.PI - (.5 - f + .125) * ta; } f = (ph - rot) / ta - .125; f -= Math.floor(f); // 下一个的齿正好落在这一个的缝里
      G.push({ x, z, big: b, st: b ? Math.floor(hh(x * 5.1 + z * 2.3) * 3) : 0, a: rot, v: b ? .55 : -.825, by }); put(hub, brass, x, YG + .055, z, 0, b ? 1 : .8, 1, b ? 1 : .8); put(nut, brass, x, YG + .118, z, 0, b ? 1 : .8, 1, b ? 1 : .8); put(post, iron, x, YG - .40, z, 0, 1, .80, 1);
      if (b) { put(log, wood, x, YG - .115, z, dx ? Math.PI / 2 : 0, .92, .13, .17); } }
    const l = Math.hypot(pl[0] - p0[0], pl[1] - p0[1]) + .9; put(shaft, iron, m[0], -.30, m[1], 0, 1.3, l, 1.3, dx ? 0 : Math.PI / 2, dx ? Math.PI / 2 : 0); }; // 底下一根长长的传动轴
  const free = (c: number, r: number) => c >= 0 && r >= 0 && c < W && r < R && !open(c, r) && !used.has(key(c, r));
  for (const dx of [1, 0]) for (let r = 0; r < R; r++) for (let c = 0; c < W; c++) { const run: XZ[] = []; while (run.length < 4 && free(c + (dx ? run.length : 0), r + (dx ? 0 : run.length))) run.push([c + (dx ? run.length : 0), r + (dx ? 0 : run.length)]); if (run.length < 2) continue; run.forEach((q) => used.add(key(...q))); if (run.length > 3) run.pop(); train(run, dx); }
  const kind = (q: { big: boolean; st: number }) => (q.big ? q.st : 3), gm = [big, big1, big2, small].map((g, k) => add(new THREE.InstancedMesh(g, brass, G.filter((q) => kind(q) === k).length))), um = add(new THREE.InstancedMesh(standG, brass, UP.length)), WH = [0, 1, 2, 3].map((k) => { const s = k < 2 ? (k ? 1 : -1) : 0, t = k < 2 ? 0 : k === 2 ? -1 : 1; return { x: mid[0] + s * (W * H + .62), z: mid[1] + t * (R * H + .62), a: k, v: (k % 2 ? .10 : -.10) }; }), wm = add(new THREE.InstancedMesh(wheel, iron, WH.length));
  for (const w of WH) { put(hubW, iron, w.x, -.30, w.z); put(post, iron, w.x, -.60, w.z, 0, 2, .6, 2); }
  // 外圈：塔壁上的木柱
  for (let k = 0; k < 20; k++) { const a = (k + .5) / 20 * Math.PI * 2, q = ring(a), q2 = ring(a + .01), t = Math.atan2(-(q2[1] - q[1]), q2[0] - q[0]), nx = -(q2[1] - q[1]), nz = q2[0] - q[0], l = Math.hypot(nx, nz), ix = nx / l, iz = nz / l; put(log, wood, q[0] + ix * .08, 1.25, q[1] + iz * .08, t + Math.PI / 2, .20, 4.2, .26); }
  for (const [g, q] of S) { const o = add(new THREE.InstancedMesh(g, q.m, q.M.length)); q.M.forEach((m, i) => o.setMatrixAt(i, m)); }
  const M = new THREE.Matrix4(), PO = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), Y = new THREE.Vector3(0, 1, 0), E2 = new THREE.Euler(), pose = () => { const i = [0, 0, 0, 0]; for (const g of G) { const k = kind(g); gm[k].setMatrixAt(i[k]++, M.compose(PO.set(g.x, YG, g.z), Q.setFromAxisAngle(Y, g.a), ONE)); } WH.forEach((w, k) => wm.setMatrixAt(k, M.compose(PO.set(w.x, -.42, w.z), Q.setFromAxisAngle(Y, w.a), ONE))); UP.forEach((w, k) => { Q.setFromEuler(E2.set(w.dx ? Math.PI / 2 : 0, w.a, w.dx ? 0 : Math.PI / 2, 'XZY')); PO.set(w.x + (w.dx ? 0 : .055), -.06, w.z - (w.dx ? .055 : 0)); um.setMatrixAt(k, M.compose(PO, Q, ONE)); }); for (const o of [...gm, um, wm]) o.instanceMatrix.needsUpdate = true; };
  pose();
  return { objs, update(dt, fixed) { for (const g of G) if (fixed[g.by]) g.a += dt * g.v; for (const w of UP) if (fixed[w.by]) w.a += dt * w.v; for (const w of WH) w.a += dt * w.v; pose(); } };
}
