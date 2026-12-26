// 第六章灰盒地图：雪山、木屋、石水房、三座塔的底座、云桥、大石门、绕山的雪橇路，不含玩法。做法和 chapter5_shell.ts 一样。
// 挡人的墙只挡角色、不挡镜头。离开章节时把自己建的碰撞体、网格、几何体和材质全部释放。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../physics';
import { bake } from './ch6_bake';
import { CABIN, CH6_ORIGIN, DEAD2, HOUSE, HOUSE_H, HOUSE_S, LOOP1, RECTS, SHED, SLED, SLED_W, SPAWN, STEPS, WALLS, WALL_L, Y1, Y2, floorY, type XZ } from './ch6_layout';

/** 只和角色碰撞，镜头射线穿过去 */
export const NO_CAM = (0x0001 << 16) | 0x0002;
export type GateId = 'yard' | 'wheel1' | 'court' | 'wheel2' | 'bridge' | 'door';
export interface Ch6Shell {
  root: THREE.Group; world(x: number, y: number, z: number): THREE.Vector3; spawn: { pos: THREE.Vector3; yaw: number };
  stats: { regions: number; colliders: number; meshes: number };
  gate(id: GateId, open: boolean, now?: boolean): void; isOpen(id: GateId): boolean;
  /** 门的那一组零件（美术换模型用） */
  group(id: GateId): THREE.Group;
  /** 雪橇路：主路、绕圈的错路、断桥那条 */
  roads: { main: THREE.CatmullRomCurve3; loop: THREE.CatmullRomCurve3; dead: THREE.CatmullRomCurve3 };
  /** 外面的雪地有多高 */
  ground(x: number, z: number): number;
  update(dt: number, t: number): void; dispose(): void;
}
const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
const curve = (p: [number, number, number][]) => new THREE.CatmullRomCurve3(p.map((q) => new THREE.Vector3(q[0], q[2], q[1])), false, 'centripetal');

export function buildChapter6Shell(scene: THREE.Scene, ph: Physics): Ch6Shell {
  const root = new THREE.Group(); root.name = 'chapter6_shell'; root.position.copy(CH6_ORIGIN); scene.add(root);
  const geos: THREE.BufferGeometry[] = [], mats: THREE.Material[] = [], insts: THREE.InstancedMesh[] = [], cols = new Set<RAPIER.Collider>(), still: THREE.Mesh[] = []; let meshes = 0;
  const world = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).add(CH6_ORIGIN);
  const mat = (c: number, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, ...extra }); mats.push(m); return m; };
  const add = (name: string, g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, shadow = false, fixed = true) => { geos.push(g); const o = new THREE.Mesh(g, m); o.name = 'ch6_' + name; o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = shadow; root.add(o); meshes++; if (fixed) still.push(o); return o; };
  const keep = (c: RAPIER.Collider) => { cols.add(c); return c; }, drop = (c: RAPIER.Collider | null) => { if (c && cols.delete(c)) ph.remove(c); };
  const wall = (x: number, y: number, z: number, sx: number, sz: number, rot = 0, h = 3.4) => { const c = ph.box(world(x, y + h / 2 - 0.4, z), { x: sx, y: h, z: sz }, rot); c.setCollisionGroups(NO_CAM); return keep(c); };
  const inst = (name: string, g: THREE.BufferGeometry, m: THREE.Material, n: number, shadow = false) => { geos.push(g); const o = new THREE.InstancedMesh(g, m, n); o.name = 'ch6_' + name; o.castShadow = shadow; o.receiveShadow = shadow; o.frustumCulled = false; root.add(o); insts.push(o); meshes++; return o; };
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), E = new THREE.Euler(), C = new THREE.Color();

  // ---- 能走的地面 ----
  for (const r of RECTS) {
    const [x0, x1, z0, z1] = r.xz, w = x1 - x0, d = z1 - z0, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    if (r.id === 'ramp1' || r.id === 'ramp2') { const a = r.id === 'ramp1' ? 0 : Y1, b = r.id === 'ramp1' ? Y1 : Y2, rise = b - a, L = Math.hypot(d, rise), rx = Math.atan2(rise, d); const o = add(r.id, new THREE.BoxGeometry(w, 0.6, L + 0.1), mat(r.color), cx, (a + b) / 2 - 0.3, cz); o.rotation.x = rx; keep(ph.box(world(cx, (a + b) / 2 - 0.3, cz), { x: w, y: 0.6, z: L + 0.1 }, 0, rx)); continue; }
    const h = r.id === 'bridge' ? 0.5 : 3; add(r.id, new THREE.BoxGeometry(w, h, d), mat(r.color), cx, r.y - h / 2, cz); keep(ph.box(world(cx, r.y - h / 2, cz), { x: w, y: h, z: d }));
  }
  for (const s of STEPS) { const [x0, x1, z0, z1, h] = s; add('step', new THREE.BoxGeometry(x1 - x0, h, z1 - z0), mat(0xa9b2ba), (x0 + x1) / 2, h / 2, (z0 + z1) / 2, true); keep(ph.box(world((x0 + x1) / 2, h / 2, (z0 + z1) / 2), { x: x1 - x0, y: h, z: z1 - z0 })); }

  // ---- 雪橇路 ----
  const roads = { main: curve(SLED), loop: curve(LOOP1), dead: curve(DEAD2) }, roadPts: [number, number, number][] = [];
  const ribbon = (c: THREE.CatmullRomCurve3, w: number, color: number, lift: number) => {
    const n = Math.max(12, Math.round(c.getLength() / 1.1)), P = c.getSpacedPoints(n), pos: number[] = [], idx: number[] = []; P.forEach((p, i) => { const q = P[Math.min(n, i + 1)], r = P[Math.max(0, i - 1)], dx = q.x - r.x, dz = q.z - r.z, L = Math.hypot(dx, dz) || 1; for (const s of [-1, 1]) pos.push(p.x + (dz / L) * s * w / 2, p.y + lift, p.z - (dx / L) * s * w / 2); if (i < n) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); if (lift < 0.05) roadPts.push([p.x, p.y, p.z]); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); const o = add('sled_road', g, mat(color, { side: THREE.DoubleSide, roughness: 0.5 }), 0, 0, 0, false, false); return o;
  };
  ribbon(roads.loop, SLED_W * 0.8, 0xc3d6e6, 0.02); ribbon(roads.dead, SLED_W * 0.8, 0xc3d6e6, 0.03); ribbon(roads.main, SLED_W, 0xa9cbe4, 0.04);

  // ---- 外面的雪地：离路越远越高；云桥两边是深谷 ----
  const areas = RECTS.filter((r) => r.id !== 'bridge'), smooth = (a: number, b: number, v: number) => { const u = Math.max(0, Math.min(1, (v - a) / (b - a))); return u * u * (3 - 2 * u); };
  const near = (x: number, z: number): [number, number] => { let bd = 1e9, by = 0; for (const r of areas) { const dx = Math.max(r.xz[0] - x, 0, x - r.xz[1]), dz = Math.max(r.xz[2] - z, 0, z - r.xz[3]), d = Math.hypot(dx, dz); if (d < bd) { bd = d; by = floorY(Math.max(r.xz[0], Math.min(r.xz[1], x)), Math.max(r.xz[2], Math.min(r.xz[3], z))); } } for (const p of roadPts) { const d = Math.max(0, Math.hypot(p[0] - x, p[2] - z) - SLED_W / 2 - 0.3); if (d < bd) { bd = d; by = p[1]; } } return [bd, by]; };
  const ground = (x: number, z: number) => {
    const [d, y] = near(x, z), rise = Math.min(11, Math.max(0, d - 2.2) * 0.42) + (rnd(Math.round(x * 3) + Math.round(z * 5) * 131) - 0.4) * Math.min(1.4, d * 0.16); let h = y - (d < 0.8 ? 0.5 : 0.24) + rise;
    const c = smooth(19, 14, Math.abs(x)) * smooth(-24.5, -29, z) * smooth(-58.5, -53.5, z); h = h * (1 - c) - 17 * c; const p = smooth(15, 11.5, Math.abs(x)) * smooth(-82.4, -84.4, z) * smooth(-108, -103.5, z); h = h * (1 - p) + (Y2 - 1.6) * p; const v = smooth(46, 24, Math.abs(x)) * smooth(-99, -107, z); h = h * (1 - v) + (Y2 + 0.5 + rnd(Math.round(x) + Math.round(z) * 77) * 0.6) * v; const s = smooth(56, 64, z); return h * (1 - s) - 12 * s;
  };
  { const X0 = -92, Z0 = -140, NX = 74, NZ = 92, ST = 2.3, pos: number[] = [], col: number[] = [], idx: number[] = [], snow = new THREE.Color(0xe6eef6), rock = new THREE.Color(0x8796a6);
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) { const x = X0 + i * ST, z = Z0 + j * ST, h = ground(x, z), sl = Math.abs(ground(x + 1, z) - h) + Math.abs(ground(x, z + 1) - h); pos.push(x, h, z); C.copy(snow).lerp(rock, smooth(1.3, 2.6, sl)); col.push(C.r, C.g, C.b); if (i < NX && j < NZ) { const a = j * (NX + 1) + i; idx.push(a, a + NX + 1, a + 1, a + 1, a + NX + 1, a + NX + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); add('ground', g, mat(0xffffff, { vertexColors: true }), 0, 0, 0, false, false); }
  const cloudM = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.92, fog: true }); mats.push(cloudM); const cloud = add('cloud', new THREE.PlaneGeometry(520, 520), cloudM, 0, -7.5, -20, false, false); cloud.rotation.x = -Math.PI / 2; cloud.receiveShadow = false;
  // 远山
  { const g = new THREE.ConeGeometry(1, 1, 7, 3), p = g.getAttribute('position'), a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { C.setHex(p.getY(i) > 0.05 ? 0xf2f7fc : 0x93a6ba); a[i * 3] = C.r; a[i * 3 + 1] = C.g; a[i * 3 + 2] = C.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); const o = inst('peaks', g, mat(0xffffff, { vertexColors: true, flatShading: true }), 30); for (let i = 0; i < 30; i++) { const an = (i / 30) * 6.283 + rnd(i) * 0.15, R = 120 + rnd(i + 9) * 46, h = 46 + rnd(i + 4) * 62; o.setMatrixAt(i, M.compose(V.set(Math.sin(an) * R, h / 2 - 20, -25 + Math.cos(an) * R), Q.setFromEuler(E.set(0, rnd(i) * 6, 0)), S.set(h * 0.78, h, h * 0.78))); } }

  // ---- 挡人的雪堤 ----
  const bankM = mat(0xf4f8fc), bank = (x0: number, z0: number, x1: number, z1: number, vis = true) => {
    const L = Math.hypot(x1 - x0, z1 - z0), rot = Math.atan2(x1 - x0, z1 - z0), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2, y = Math.max(floorY(x0, z0 + 0.01), floorY(x1, z1 + 0.01), floorY(mx, mz)); if (L < 0.05) return; wall(mx, y - 1.2, mz, 0.2, L, rot, 5);
    if (vis) { const o = add('bank', new THREE.BoxGeometry(0.75, 0.62, L + 0.5), bankM, mx, y + 0.14, mz, true); o.rotation.y = rot; }
  };
  const H: [number, number, number, number][] = [
    [-11, 36, -11, 43.4], [-11, 47.6, -11, 50], [11, 36, 11, 50], [-11, 50, 11, 50], [-16, 36, -11, 36], [11, 36, 16, 36], [-16, 16, -16, 36], [16, 16, 16, 36], [-16, 16, -2.5, 16], [2.5, 16, 16, 16], [-2.5, 11, -2.5, 16], [2.5, 11, 2.5, 16],
    [-5.5, 11, -2.5, 11], [2.5, 11, 5.5, 11], [-5.5, 0, -5.5, 11], [5.5, 0, 5.5, 11], [-20, 0, 1.3, 0], [3.1, 0, 20, 0], [-20, -20, -20, 0], [20, -20, 20, 0], [-20, -20, -2.5, -20], [2.5, -20, 20, -20], [-2.5, -25, -2.5, -20], [2.5, -25, 2.5, -20],
    [-13, -57, -2.6, -57], [2.6, -57, 13, -57], [-13, -75, -13, -63], [-13, -59, -13, -57], [13, -75, 13, -57], [-9, -82, -9, -75], [9, -82, 9, -75], [-9, -82, 9, -82],
  ];
  for (const h of H) bank(...h); bank(-11, 43.4, -11, 47.6, false); bank(-13, -63, -13, -59, false); bank(-2.6, -57, -2.6, -25, false); bank(2.6, -57, 2.6, -25, false);
  // 云桥的栏绳和桩子
  { const post = mat(0x7a5a40), rope = mat(0xc9a56a); for (const s of [-1, 1]) { for (let z = -25.6; z > -57; z -= 3.1) add('post', new THREE.CylinderGeometry(0.07, 0.08, 1.05, 6), post, s * 2.5, Y2 + 0.5, z); for (const y of [0.55, 0.95]) add('rope', new THREE.BoxGeometry(0.05, 0.05, 31.4), rope, s * 2.5, Y2 + y, -41); } for (let z = -25.6; z > -57; z -= 1.6) add('plank', new THREE.BoxGeometry(5.2, 0.05, 0.1), post, 0, Y2 + 0.005, z); }
  // 三堵石墙（石堆路标砌成的）
  { const m = mat(0x7f8a93), cap = mat(0xf4f8fc); for (const z of WALLS) { for (let k = 0; k < 3; k++) for (let i = 0; i < 4; i++) { const o = add('cairn', new THREE.BoxGeometry(0.72 + rnd(i + k * 5) * 0.12, 0.46, WALL_L / 4 - 0.03), m, (rnd(i * 3 + k) - 0.5) * 0.08, Y2 + 0.23 + k * 0.45, z - WALL_L / 2 + (i + 0.5) * (WALL_L / 4), true); o.rotation.y = (rnd(i + k * 7) - 0.5) * 0.1; } add('cap', new THREE.BoxGeometry(0.86, 0.14, WALL_L), cap, 0, Y2 + 1.42, z, true); keep(ph.box(world(0, Y2 + 0.7, z), { x: 0.75, y: 1.5, z: WALL_L })).setCollisionGroups(NO_CAM); } }

  // ---- 木屋、木工棚、石水房 ----
  { const red = mat(0xa5372b), white = mat(0xf6f3ea), turf = mat(0x7f9a5c), dark = mat(0x5a4334), glow = new THREE.MeshBasicMaterial({ color: 0xffdf8a }); mats.push(glow); const [x, z] = CABIN;
    add('cabin', new THREE.BoxGeometry(5, 2.4, 4), red, x, 1.2, z, true); keep(ph.box(world(x, 1.5, z), { x: 5, y: 3, z: 4 })); for (const s of [-1, 1]) { const o = add('cabin_roof', new THREE.BoxGeometry(3.3, 0.24, 4.7), turf, x + s * 1.32, 3.05, z, true); o.rotation.z = -s * 0.52; const w = add('cabin_snow', new THREE.BoxGeometry(2.5, 0.12, 4.75), white, x + s * 1.06, 3.38, z); w.rotation.z = -s * 0.52; } for (const s of [-1, 1]) add('gable', new THREE.BoxGeometry(3, 1, 0.2), red, x, 2.7, z + s * 1.88, true);
    for (const [a, b] of [[-2.5, 2], [2.5, 2], [-2.5, -2], [2.5, -2]]) add('corner', new THREE.BoxGeometry(0.2, 2.4, 0.2), white, x + a, 1.2, z + b); add('cdoor', new THREE.BoxGeometry(0.1, 1.8, 0.9), dark, x + 2.52, 0.9, z + 0.8); for (const dz of [1.3]) add('win', new THREE.BoxGeometry(0.9, 0.8, 0.06), glow, x - 0.2, 1.4, z + dz + 0.72, false, false); { const o = add('win', new THREE.BoxGeometry(0.06, 0.7, 0.7), glow, x + 2.53, 1.5, z - 0.1 - 1.6 + 2.35 - 0.25, false, false); o.visible = false; }
    for (let i = 0; i < 9; i++) { const o = add('log', new THREE.CylinderGeometry(0.14, 0.14, 1.2, 7), dark, x + 3.1, 0.14 + Math.floor(i / 3) * 0.26, z - 1.5 + (i % 3) * 0.3 - 0.3, true); o.rotation.z = Math.PI / 2; } keep(ph.box(world(x + 3.1, 0.5, z - 1.5), { x: 1.2, y: 1, z: 1 }));
    { const [a, b] = SHED; for (const [p, q] of [[-1.7, -1.2], [1.7, -1.2], [-1.7, 1.2], [1.7, 1.2]]) { add('shed', new THREE.BoxGeometry(0.16, 2.3, 0.16), dark, a + p, 1.15, b + q, true); wall(a + p, 0, b + q, 0.2, 0.2); } const o = add('shed_roof', new THREE.BoxGeometry(4.2, 0.16, 3.3), red, a, 2.45, b, true); o.rotation.x = 0.16; add('shed_snow', new THREE.BoxGeometry(4.1, 0.14, 3.1), white, a, 2.58, b).rotation.x = 0.16; add('sawdust', new THREE.ConeGeometry(0.75, 0.7, 10), mat(0xe0bd84), a + 0.8, 0.35, b - 0.3, true); keep(ph.cylinder(world(a + 0.8, 0.4, b - 0.3), 0.6, 1)); }
    { const [a, b] = HOUSE, st = mat(0x98a3ac); add('house', new THREE.BoxGeometry(HOUSE_S, HOUSE_H, HOUSE_S), st, a, HOUSE_H / 2, b, true); add('house_rim', new THREE.BoxGeometry(HOUSE_S + 0.3, 0.16, HOUSE_S + 0.3), mat(0x7f8a93), a, HOUSE_H - 0.02, b, true); keep(ph.box(world(a, HOUSE_H / 2, b), { x: HOUSE_S, y: HOUSE_H, z: HOUSE_S })); } }
  // 大石门的墙
  { const st = mat(0x8b97a1), cap = mat(0xf4f8fc); for (const s of [-1, 1]) { add('gwall', new THREE.BoxGeometry(10, 6, 1), st, s * 8, Y2 + 3, -75.5, true); add('gcap', new THREE.BoxGeometry(10.1, 0.3, 1.3), cap, s * 8, Y2 + 6.1, -75.5); keep(ph.box(world(s * 8, Y2 + 3, -75.5), { x: 10, y: 6, z: 1 })); add('pillar', new THREE.BoxGeometry(1, 6.8, 1.5), mat(0x76828c), s * 3.4, Y2 + 3.4, -75.4, true); } add('lintel', new THREE.BoxGeometry(7.8, 1.1, 1.5), mat(0x76828c), 0, Y2 + 6.3, -75.4, true); add('lcap', new THREE.BoxGeometry(8, 0.3, 1.7), cap, 0, Y2 + 6.95, -75.4); }

  // ---- 松树 ----
  { const T: { x: number; z: number; y: number; s: number }[] = []; for (let i = 0; T.length < 150 && i < 2600; i++) { const x = -62 + rnd(i + 40) * 104, z = 60 - rnd(i + 940) * 160, [d] = near(x, z); if (d < 2.4 || d > 17 || (Math.abs(x) < 16 && z < -81) || T.some((t) => Math.hypot(t.x - x, t.z - z) < 3.1) || Math.hypot(x + 29.8, z - 21) < 7) continue; const y = ground(x, z); if (y < -2 || y > 13) continue; T.push({ x, z, y, s: 0.85 + rnd(i) * 0.75 }); }
    for (const [x, z] of [[-29.5, 23.4], [-30.1, 20.9], [-29.8, 18.4]] as XZ[]) T.push({ x, z, y: ground(x, z), s: 1.12 }); // 岔口一的三棵松树：在两条路中间
    const tr = inst('trunks', new THREE.CylinderGeometry(0.13, 0.2, 1.2, 6), mat(0x6b4c3a), T.length, true), leaf = inst('spruce', new THREE.ConeGeometry(1.15, 1.7, 8), mat(0x4e7a68), T.length * 3, true), sn = inst('spruce_snow', new THREE.ConeGeometry(0.86, 0.9, 8), mat(0xf4f8fc), T.length * 3); T.forEach((t, i) => { Q.setFromEuler(E.set(0, rnd(i) * 6, 0)); tr.setMatrixAt(i, M.compose(V.set(t.x, t.y + 0.4 * t.s, t.z), Q, S.set(t.s, t.s, t.s))); for (let k = 0; k < 3; k++) { const q = t.s * (1 - k * 0.24), y = t.y + (1.6 + k * 0.98) * t.s; leaf.setMatrixAt(i * 3 + k, M.compose(V.set(t.x, y, t.z), Q, S.set(q, q, q))); sn.setMatrixAt(i * 3 + k, M.compose(V.set(t.x, y + 0.42 * q, t.z), Q, S.set(q, q, q))); } }); }
  // 岔口二的断桥
  { const w = mat(0x7a5a40), e = roads.dead.getPointAt(1); for (let i = 0; i < 5; i++) { const o = add('broken', new THREE.BoxGeometry(2.6, 0.14, 0.4), w, e.x - 0.3 + rnd(i) * 0.5, e.y + 0.1 - i * 0.24, e.z - 0.7 - i * 0.52, true); o.rotation.set(0.35 * (i - 1), rnd(i) * 0.5, (rnd(i + 2) - 0.5) * 0.7); } for (const s of [-1, 1]) add('broken', new THREE.BoxGeometry(0.2, 1.4, 0.2), w, e.x + s * 1.5, e.y + 0.6, e.z - 0.3, true); }

  // ---- 会开的门 ----
  interface Gate { g: THREE.Group; lift: number; k: number; open: boolean; col: RAPIER.Collider | null; make(): RAPIER.Collider }
  const gates = {} as Record<GateId, Gate>, wood = mat(0x8a6446), iron = mat(0x59656e);
  const mk = (id: GateId, x0: number, x1: number, z: number, y: number, h: number, stone = false) => {
    const g = new THREE.Group(); g.position.set((x0 + x1) / 2, y, z); root.add(g); const w = x1 - x0, part = (sx: number, sy: number, sz: number, m: THREE.Material, x: number, py: number) => { const q = new THREE.BoxGeometry(sx, sy, sz); geos.push(q); const o = new THREE.Mesh(q, m); o.position.set(x, py, 0); o.castShadow = o.receiveShadow = true; g.add(o); meshes++; };
    if (stone) { part(w, h, 0.6, mat(0xa3adb6), 0, h / 2); part(0.12, h * 0.8, 0.66, iron, 0, h / 2); } else { for (const py of [0.35, h - 0.35]) part(w, 0.12, 0.12, wood, 0, py); const n = Math.max(3, Math.round(w / 0.45)); const q = new THREE.BoxGeometry(0.14, h, 0.1); geos.push(q); const o = new THREE.InstancedMesh(q, wood, n); for (let i = 0; i < n; i++) o.setMatrixAt(i, M.makeTranslation(-w / 2 + (i + 0.5) * (w / n), h / 2, 0)); o.castShadow = true; g.add(o); insts.push(o); meshes++; }
    const make = () => wall((x0 + x1) / 2, y, z, w + 0.2, stone ? 0.7 : 0.25); gates[id] = { g, lift: h + 0.2, k: 0, open: false, col: make(), make };
  };
  mk('yard', -11, 11, 36, 0, 0.9); mk('wheel1', -2.5, 2.5, 15.9, 0, 1.7); mk('court', 1.3, 3.1, 0, Y1, 1.5); mk('wheel2', -2.5, 2.5, -20.1, Y1, 1.7); mk('bridge', -2.6, 2.6, -25.1, Y2, 1.3); mk('door', -3, 3, -75.1, Y2, 5.6, true);

  // 不会动的零件合成一个网格
  { const m = bake(root, still, 'ch6_land'); if (m) { geos.push(m.geometry); mats.push(m.material as THREE.Material); meshes += 1 - still.length; } }
  return {
    root, world, spawn: { pos: world(SPAWN[0], 0.05, SPAWN[1]), yaw: Math.PI }, stats: { regions: RECTS.length, colliders: cols.size, meshes }, roads, ground,
    gate(id, open, now = false) { const q = gates[id]; if (q.open !== open) { q.open = open; if (open) { drop(q.col); q.col = null; } else if (!q.col) q.col = q.make(); } if (now) q.k = open ? 1 : 0; },
    isOpen: (id) => gates[id].open, group: (id) => gates[id].g,
    update(dt) { for (const id in gates) { const q = gates[id as GateId], w = q.open ? 1 : 0; if (q.k !== w) q.k += Math.max(-dt, Math.min(dt * (id === 'door' ? 0.28 : 0.8), w - q.k)); const e = q.k * q.k * (3 - 2 * q.k), sink = id !== 'door'; q.g.position.y = (id === 'court' || id === 'wheel2' ? Y1 : id === 'bridge' || id === 'door' ? Y2 : 0) + (sink ? -q.lift - 0.1 : q.lift * 0.86) * e; q.g.visible = !(sink && q.k > 0.98); } },
    dispose() { for (const c of cols) ph.remove(c); cols.clear(); scene.remove(root); for (const i of insts) i.dispose(); for (const g of geos) g.dispose(); for (const m of mats) m.dispose(); },
  };
}
