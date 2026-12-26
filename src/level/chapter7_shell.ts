// 第七章灰盒地图：地面（大圆坑、八块石座）和天上（大树下的平台、四座岛、四座树根桥、齿轮房），不含玩法。
// 挡人的墙只挡角色、不挡镜头。大树只有一棵：天上时长在平台中间，地面时飘在圆坑上空。离开章节时把自己建的东西全部释放。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../physics';
import { bake } from './ch7_bake';
import { EDGES, ENTRY, roomsAt, TRAIL, TRAIL_W, BRIDGE, BRIDGE_W, CANAL, CAMERA, CAVE, CH7_ORIGIN, DECK_R, DEN, GROUND, ISLE, ISLES, ISLE_R, NOTE, PIT, PIT_R, SEATS, SPAWN, STELE, TOWER, TOWER_H, TREE, TRUNK_R, type IsleId, type XZ } from './ch7_layout';

/** 只和角色碰撞，镜头射线穿过去 */
export const NO_CAM = (0x0001 << 16) | 0x0002;
export interface Ch7Shell {
  root: THREE.Group; world(x: number, y: number, z: number): THREE.Vector3; spawn: { pos: THREE.Vector3; yaw: number };
  stats: { regions: number; colliders: number; meshes: number };
  /** 现在在天上还是地面 */
  mode(m: 'sky' | 'ground'): void; readonly place: 'sky' | 'ground';
  /** 树根桥：绷紧了才能走，灯也亮 */
  bridge(id: IsleId, open: boolean, now?: boolean): void; isOpen(id: IsleId): boolean;
  /** 大树离地多高（只在地面时有用） */
  treeY(y: number, now?: boolean): void; readonly tree: THREE.Group; readonly treeNow: number;
  /** 大树亮起来：0 睡着 … 1 全亮 */
  shine(k: number, now?: boolean): void;
  /** 小岛的灯：0 灭 1 亮 */
  isleLight(id: IsleId, on: boolean): void;
  /** 石座：0 灰的 1 等着放 2 亮了 */
  seat(i: number, k: 0 | 1 | 2): void;
  /** 远处的岛一处一处亮起来，0…1 */
  far(k: number): void;
  update(dt: number, t: number): void; dispose(): void;
  /** 正式美术要用的：树根、树底的土、桥、小灯、哪座岛亮着、大树多亮 */
  readonly roots: THREE.Group; readonly clod: THREE.Group; readonly seats: THREE.Group[]; readonly lights: THREE.Object3D[]; readonly lumps: THREE.Object3D[]; span(id: IsleId): THREE.Group; lit(id: IsleId): boolean; readonly glow: number; readonly farNow: number; seatNow(i: number): number;
}
const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };

export function buildChapter7Shell(scene: THREE.Scene, ph: Physics): Ch7Shell {
  const root = new THREE.Group(); root.name = 'chapter7_shell'; root.position.copy(CH7_ORIGIN); scene.add(root);
  const sky = new THREE.Group(), land = new THREE.Group(), tree = new THREE.Group(); sky.name = 'ch7_sky'; land.name = 'ch7_ground'; tree.name = 'ch7_tree'; root.add(sky, land, tree);
  const geos: THREE.BufferGeometry[] = [], mats: THREE.Material[] = [], insts: THREE.InstancedMesh[] = [], cols = new Set<RAPIER.Collider>(); let meshes = 0;
  const world = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).add(CH7_ORIGIN);
  const mat = (c: number, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, ...extra }); mats.push(m); return m; };
  const flat = (c: number, o = 1) => { const m = new THREE.MeshBasicMaterial({ color: c, transparent: o < 1, opacity: o, depthWrite: o >= 1 }); mats.push(m); return m; };
  const still = new Map<THREE.Group, THREE.Mesh[]>([[sky, []], [land, []], [tree, []]]);
  const add = (to: THREE.Group, g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, shadow = false, fixed = true) => { geos.push(g); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = shadow; to.add(o); meshes++; if (fixed) still.get(to)?.push(o); return o; };
  const inst = (to: THREE.Group, g: THREE.BufferGeometry, m: THREE.Material, n: number, shadow = false) => { geos.push(g); const o = new THREE.InstancedMesh(g, m, n); o.castShadow = shadow; o.receiveShadow = shadow; o.frustumCulled = false; to.add(o); insts.push(o); meshes++; return o; };
  const keep = (c: RAPIER.Collider) => { cols.add(c); return c; }, drop = (c: RAPIER.Collider | null) => { if (c && cols.delete(c)) ph.remove(c); };
  const wall = (x: number, z: number, sx: number, sz: number, rot = 0, h = 4) => { const c = ph.box(world(x, h / 2 - 0.5, z), { x: sx, y: h, z: sz }, rot); c.setCollisionGroups(NO_CAM); return keep(c); };
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), E = new THREE.Euler();

  /** 一圈挡人的墙；gaps = 哪几个方向留口子（弧度） */
  const ring = (c: XZ, r: number, n: number, gaps: number[], gw: number) => {
    const step = (Math.PI * 2) / n, w = 2 * r * Math.tan(step / 2) + 0.12;
    for (let i = 0; i < n; i++) { const a = (i + 0.5) * step; if (gaps.some((g) => Math.abs(Math.atan2(Math.sin(a - g), Math.cos(a - g))) * r < gw / 2 + w / 2 - 0.05)) continue; wall(c[0] + Math.sin(a) * (r + 0.12), c[1] + Math.cos(a) * (r + 0.12), w, 0.24, a); }
    for (const g of gaps) for (const s of [-1, 1]) { const a = g + (s * (gw / 2 + 0.55)) / r; wall(c[0] + Math.sin(a) * (r + 0.12), c[1] + Math.cos(a) * (r + 0.12), 1.1, 0.24, a); }
  };

  // ---- 天上：平台和四座岛 ----
  const lump = (c: XZ, r: number, top: number, rock: number) => {
    add(sky, new THREE.CylinderGeometry(r + 0.25, r - 0.2, 0.9, 40), mat(top), c[0], -0.45, c[1]); add(sky, new THREE.CylinderGeometry(r - 0.2, r * 0.62, r * 0.42, 18), mat(rock, { flatShading: true }), c[0], -0.9 - r * 0.21, c[1]); add(sky, new THREE.ConeGeometry(r * 0.62, r * 0.8, 11), mat(rock, { flatShading: true }), c[0], -0.9 - r * 0.82, c[1]).rotation.x = Math.PI;
    keep(ph.cylinder(world(c[0], -0.5, c[1]), r + 0.3, 1));
  };
  lump(TREE, DECK_R, 0x86ad62, 0x7a5f45); const TOP: Record<IsleId, number> = { glass: 0x8fb866, wheel: 0xe6eef5, cherry: 0xe9b9c8, gear: 0xc3ab7c }, ROCK: Record<IsleId, number> = { glass: 0x7a5f45, wheel: 0x8796a6, cherry: 0x8a6a62, gear: 0x7d6e58 };
  for (const k of ISLES) { lump(ISLE[k], ISLE_R, TOP[k], ROCK[k]); const { u } = BRIDGE[k]; ring(ISLE[k], ISLE_R, 26, [Math.atan2(-u[0], -u[1])], BRIDGE_W); }
  ring(TREE, DECK_R, 38, ISLES.map((k) => Math.atan2(BRIDGE[k].u[0], BRIDGE[k].u[1])), BRIDGE_W);
  { const rim = mat(0x6b4c3a); for (const k of [null, ...ISLES]) { const c = k ? ISLE[k] : TREE, r = k ? ISLE_R : DECK_R, n = k ? 22 : 32; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2; if ((k ? [k] : ISLES).some((j) => { const u = BRIDGE[j].u, g = Math.atan2(k ? -u[0] : u[0], k ? -u[1] : u[1]); return Math.abs(Math.atan2(Math.sin(a - g), Math.cos(a - g))) * r < 1.7; })) continue; const o = add(sky, new THREE.CylinderGeometry(0.12, 0.17, 1.5 + rnd(i) * 0.4, 6), rim, c[0] + Math.sin(a) * r, 0.1, c[1] + Math.cos(a) * r, true); o.rotation.set((rnd(i + 3) - 0.5) * 0.3, a, Math.PI / 2 + (rnd(i + 7) - 0.5) * 0.2); } } }

  // ---- 四座树根桥 ----
  interface Bridge { g: THREE.Group; k: number; open: boolean; gate: RAPIER.Collider[]; lamp: THREE.MeshBasicMaterial; make(): RAPIER.Collider[] }
  const bridges = {} as Record<IsleId, Bridge>, wood = mat(0x9a7650), root0 = mat(0x6f4c33);
  for (const k of ISLES) {
    const { u, p, q } = BRIDGE[k], L = Math.hypot(q[0] - p[0], q[1] - p[1]), cx = (p[0] + q[0]) / 2, cz = (p[1] + q[1]) / 2, rot = Math.atan2(u[0], u[1]), g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = rot; sky.add(g);
    const list: THREE.Mesh[] = [], put = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number) => { geos.push(geo); const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); list.push(o); return o; }, n = 15;
    for (let i = 0; i < n; i++) put(new THREE.BoxGeometry(BRIDGE_W, 0.14, (L + 0.5) / n - 0.06), wood, 0, -0.1, -L / 2 - 0.25 + ((i + 0.5) * (L + 0.5)) / n); for (const s of [-1, 1]) for (let j = 0; j < 2; j++) put(new THREE.CylinderGeometry(0.11 - j * 0.03, 0.13 - j * 0.03, L + 0.9, 7), root0, s * (BRIDGE_W / 2 + 0.02), 0.12 + j * 0.62, 0).rotation.x = Math.PI / 2; for (const s of [-1, 1]) for (let i = 0; i < 5; i++) put(new THREE.CylinderGeometry(0.05, 0.07, 0.9, 6), root0, s * (BRIDGE_W / 2 + 0.02), 0.4, -L / 2 + 0.4 + (i * (L - 0.8)) / 4);
    { const m = bake(g, list, 'ch7_bridge'); if (m) { geos.push(m.geometry); mats.push(m.material as THREE.Material); } } const lamp = flat(0x59656e), bulb = new THREE.SphereGeometry(0.13, 10, 8); geos.push(bulb); const li = new THREE.InstancedMesh(bulb, lamp, 10); insts.push(li); for (let i = 0; i < 10; i++) li.setMatrixAt(i, M.makeTranslation((i % 2 ? 1 : -1) * (BRIDGE_W / 2 + 0.02), 0.98, -L / 2 + 0.4 + (Math.floor(i / 2) * (L - 0.8)) / 4)); g.add(li); meshes++;
    keep(ph.box(world(cx, -0.5, cz), { x: BRIDGE_W, y: 1, z: L + 1 }, rot)); for (const s of [-1, 1]) wall(cx + u[1] * s * (BRIDGE_W / 2 + 0.1), cz - u[0] * s * (BRIDGE_W / 2 + 0.1), 0.2, L + 0.5, rot);
    const make = () => [wall(p[0] + u[0] * 0.15, p[1] + u[1] * 0.15, BRIDGE_W + 0.3, 0.3, rot), wall(q[0] - u[0] * 0.15, q[1] - u[1] * 0.15, BRIDGE_W + 0.3, 0.3, rot)]; bridges[k] = { g, k: 0, open: false, gate: make(), lamp, make };
  }
  // 小岛的灯：岛边一圈小灯
  const lights: THREE.Object3D[] = [], litK = {} as Record<IsleId, boolean>, isleLamp = {} as Record<IsleId, THREE.MeshBasicMaterial>; for (const k of ISLES) { const m = isleLamp[k] = flat(0x6a7480), o = lights[ISLES.indexOf(k)] = inst(sky, new THREE.SphereGeometry(0.15, 10, 8), m, 12); for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2 + 0.2; o.setMatrixAt(i, M.makeTranslation(ISLE[k][0] + Math.sin(a) * (ISLE_R - 0.05), 1, ISLE[k][1] + Math.cos(a) * (ISLE_R - 0.05))); } }
  // 甲寻的看台
  add(sky, new THREE.BoxGeometry(1.24, TOWER_H, 1.24), mat(0x9a7650), TOWER[0], TOWER_H / 2, TOWER[1], true); keep(ph.box(world(TOWER[0], TOWER_H / 2, TOWER[1]), { x: 1.24, y: TOWER_H, z: 1.24 })).setCollisionGroups(NO_CAM);
  // 云海、远处的灯塔和雪山
  { const c = add(sky, new THREE.PlaneGeometry(900, 900), flat(0xdfe8f2, 0.96), 0, -24, -30, false, false); c.rotation.x = -Math.PI / 2; const b = inst(sky, new THREE.SphereGeometry(1, 10, 7), flat(0xffffff, 0.9), 46); for (let i = 0; i < 46; i++) { const a = rnd(i) * 6.283, R = 34 + rnd(i + 60) * 120, s = 6 + rnd(i + 9) * 14; b.setMatrixAt(i, M.compose(V.set(Math.sin(a) * R, -24.5 - rnd(i + 2) * 2, -30 + Math.cos(a) * R), Q.identity(), S.set(s * 1.7, s * 0.42, s))); } }
  const farM = flat(0x8a97a8);
  for (const [to, y] of [[sky, -24], [land, -3]] as [THREE.Group, number][]) { const snow = mat(0xf2f7fc, { flatShading: true }), rock = mat(0x8a99ad, { flatShading: true }); for (const [x, z, h] of [[-70, -150, 74], [-28, -176, 92], [24, -168, 66], [86, -140, 58]]) { add(to, new THREE.ConeGeometry(h * 0.62, h, 7), rock, x, y + h / 2 - 4, z + (to === land ? 60 : 0)); add(to, new THREE.ConeGeometry(h * 0.27, h * 0.42, 7), snow, x, y + h * 0.79 - 3.6, z + (to === land ? 60 : 0)); } add(to, new THREE.CylinderGeometry(2.4, 3.6, 30, 12), mat(0xf4efe2), 98, y + 15, 10); add(to, new THREE.CylinderGeometry(2.7, 3, 6, 12), mat(0xc8432f), 98, y + 16, 10); add(to, new THREE.SphereGeometry(3, 12, 8), farM, 98, y + 32.4, 10, false, false); add(to, new THREE.SphereGeometry(5, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), farM, -86, y + 2, 22, false, false); add(to, new THREE.SphereGeometry(7, 12, 8), farM, 70, y + 8, 74, false, false); }

  // ---- 齿轮房、里面的小间（放在很远的地方，从侧面看） ----
  for (const [r, c] of [[CAVE, 0x6d5f50], [DEN, 0x64584c]] as const) { const w = r[1] - r[0], d = r[3] - r[2], x = (r[0] + r[1]) / 2, z = (r[2] + r[3]) / 2; add(sky, new THREE.BoxGeometry(w + 1.2, 0.6, d + 0.6), mat(0x8b7a62), x, -0.3, z); add(sky, new THREE.BoxGeometry(w + 1.2, 3.6, 0.4), mat(c), x, 1.6, r[2] - 0.4); for (const s of [0, 1]) add(sky, new THREE.BoxGeometry(0.5, 3.6, d + 0.6), mat(c), s ? r[1] + 0.45 : r[0] - 0.45, 1.6, z); keep(ph.box(world(x, -0.5, z), { x: w + 2, y: 1, z: d + 1 })); for (const s of [r[2] - 0.12, r[3] + 0.12]) wall(x, s, w + 1, 0.24); for (const s of [r[0] - 0.12, r[1] + 0.12]) wall(s, z, 0.24, d + 0.6); }

  // ---- 地面 ----
  const [gx0, gx1, gz0, gz1] = GROUND; keep(ph.box(world((gx0 + gx1) / 2, -0.5, (gz0 + gz1) / 2), { x: gx1 - gx0 + 2, y: 1, z: gz1 - gz0 + 2 }));
  { const s = new THREE.Shape(); s.moveTo(-150, -260); s.lineTo(150, -260); s.lineTo(150, 150); s.lineTo(-150, 150); s.closePath(); const h = new THREE.Path(); h.absarc(PIT[0], -PIT[1], PIT_R, 0, Math.PI * 2, true); s.holes.push(h); const g = new THREE.ShapeGeometry(s, 40); g.rotateX(-Math.PI / 2); add(land, g, mat(0x7fa35c), 0, 0, 0, false, false);
    const pts = [[PIT_R + 0.05, 0.02], [PIT_R - 0.5, -0.9], [PIT_R - 1.6, -2], [PIT_R - 3.4, -2.8], [0, -3.1]].map((p) => new THREE.Vector2(p[0], p[1])); add(land, new THREE.LatheGeometry(pts, 40), mat(0x5b4029, { side: THREE.DoubleSide, flatShading: true }), PIT[0], 0, PIT[1], false, false); const r = new THREE.RingGeometry(PIT_R, PIT_R + 0.9, 48); r.rotateX(-Math.PI / 2); add(land, r, mat(0x8a6a48), PIT[0], 0.012, PIT[1], false, false); const w = new THREE.RingGeometry(PIT_R + 0.9, RINGW, 48); w.rotateX(-Math.PI / 2); add(land, w, mat(0x93b46b), PIT[0], 0.008, PIT[1], false, false); }
  ring(PIT, PIT_R + 0.35, 30, [], 0); for (const [x, z, sx, sz] of [[-10.2, gz1 + 0.15, 17, 0.3], [10.2, gz1 + 0.15, 17, 0.3], [0, gz0 - 0.15, 37, 0.3], [gx0 - 0.15, 63, 0.3, 43], [gx1 + 0.15, 63, 0.3, 43]]) wall(x, z, sx, sz);
  { const n = 74, tr = inst(land, new THREE.CylinderGeometry(0.2, 0.3, 1.8, 6), mat(0x6b4c3a), n, true), lf = inst(land, new THREE.IcosahedronGeometry(1.7, 1), mat(0x4f7d4c, { flatShading: true }), n, true); for (let i = 0; i < n; i++) { const side = i % 4, k = rnd(i), o = 1.8 + rnd(i + 20) * 9; let [x, z] = side === 0 ? [gx0 - o, gz0 - 6 + k * 52] : side === 1 ? [gx1 + o, gz0 - 6 + k * 52] : side === 2 ? [gx0 - 6 + k * 48, gz1 + o] : [gx0 - 6 + k * 48, gz0 - o]; if (side === 3 && Math.abs(x) < 8) x += x < 0 ? -9 : 9; const s = 0.8 + rnd(i + 5) * 0.7; if (z > gz1 && roomsAt(x, z, 1.9).length) { tr.setMatrixAt(i, M.makeScale(0, 0, 0)); lf.setMatrixAt(i, M); continue; } Q.setFromEuler(E.set(0, k * 6, 0)); tr.setMatrixAt(i, M.compose(V.set(x, 0.9 * s, z), Q, S.set(s, s, s))); lf.setMatrixAt(i, M.compose(V.set(x, 2.9 * s, z), Q, S.set(s, s * 1.15, s))); } }
  // 开头的林间小路：三个岔口、三块放路灯的空地、四条死路；两边密密的树
  { const dirt = mat(0x9a8763), circ = (x: number, z: number, r: number) => { const g = new THREE.CircleGeometry(r + 0.25, 26); g.rotateX(-Math.PI / 2); add(land, g, dirt, x, 0.014, z, false, false); };
    TRAIL.forEach((n, i) => { circ(n.at[0], n.at[1], n.r); const out = EDGES.filter((e) => e.a === i).map((e) => Math.atan2(e.u[0], e.u[1])), inn = EDGES.filter((e) => e.b === i).map((e) => Math.atan2(-e.u[0], -e.u[1])); ring(n.at, n.r, Math.round(n.r * 6), [...out, ...inn], TRAIL_W); });
    for (const e of EDGES) { const cx = (e.p[0] + e.q[0]) / 2, cz = (e.p[1] + e.q[1]) / 2, rot = Math.atan2(e.u[0], e.u[1]), g = new THREE.PlaneGeometry(TRAIL_W + 0.3, e.len + 0.9); g.rotateX(-Math.PI / 2); g.rotateY(rot); add(land, g, dirt, cx, 0.012, cz, false, false); for (const s of [-1, 1]) wall(cx + e.u[1] * s * (TRAIL_W / 2 + 0.12), cz - e.u[0] * s * (TRAIL_W / 2 + 0.12), 0.24, e.len + 0.2, rot); }
    keep(ph.box(world(0, -0.5, 121), { x: 60, y: 1, z: 78 })); wall(-2.1, ENTRY[1] + 0.2, 1.6, 0.3); wall(2.1, ENTRY[1] + 0.2, 1.6, 0.3);
    const T: [number, number, number][] = [], B: [number, number, number][] = []; for (let i = 0; i < 2600 && (T.length < 150 || B.length < 150); i++) { const x = -27 + rnd(i + 300) * 52, z = 85.5 + rnd(i + 3300) * 76; if (T.length < 150 && !roomsAt(x, z, 1.75).length && roomsAt(x, z, 7).length && !T.some((q) => Math.hypot(q[0] - x, q[1] - z) < 1.9)) T.push([x, z, 0.85 + rnd(i) * 0.75]); else if (B.length < 150 && !roomsAt(x, z, 0.45).length && roomsAt(x, z, 1.5).length && !B.some((q) => Math.hypot(q[0] - x, q[1] - z) < 0.8)) B.push([x, z, 0.6 + rnd(i) * 0.6]); }
    const tr = inst(land, new THREE.CylinderGeometry(0.17, 0.27, 2.6, 6), mat(0x5d4334), T.length, true), lf = inst(land, new THREE.ConeGeometry(1.35, 2.5, 8), mat(0x436b4a, { flatShading: true }), T.length * 2, true), bu = inst(land, new THREE.IcosahedronGeometry(0.42, 1), mat(0x567f4c, { flatShading: true }), B.length); T.forEach(([x, z, s], i) => { Q.setFromEuler(E.set(0, rnd(i) * 6, 0)); tr.setMatrixAt(i, M.compose(V.set(x, 1.2 * s, z), Q, S.set(s, s, s))); for (let k = 0; k < 2; k++) lf.setMatrixAt(i * 2 + k, M.compose(V.set(x, (3 + k * 1.45) * s, z), Q, S.setScalar(s * (1 - k * 0.28)))); }); B.forEach(([x, z, s], i) => { Q.setFromEuler(E.set(rnd(i), rnd(i + 3) * 6, 0)); bu.setMatrixAt(i, M.compose(V.set(x, 0.16 * s, z), Q, S.set(s, s * 0.8, s))); }); }
  // 水渠：从雪山来，到坑边就断了
  { const st = mat(0x98a3ac), w = mat(0x3f9ad4, { emissive: 0x1c5f8c, emissiveIntensity: 0.4 }); const [x, z] = CANAL; for (const s of [-1, 1]) add(land, new THREE.BoxGeometry(0.22, 0.36, 9), st, x + s * 0.7, 0.18, z + 4.4, true); add(land, new THREE.BoxGeometry(1.2, 0.2, 9), w, x, 0.12, z + 4.4); keep(ph.box(world(x, 0.3, z + 2.5), { x: 1.7, y: 1, z: 5 })).setCollisionGroups(NO_CAM); }
  // 八块叶子石座
  const seatM: THREE.MeshStandardMaterial[] = [], seatG: THREE.Group[] = []; { const sh = new THREE.Shape(); sh.moveTo(0, -0.95); sh.bezierCurveTo(0.95, -0.5, 0.75, 0.55, 0, 1.05); sh.bezierCurveTo(-0.75, 0.55, -0.95, -0.5, 0, -0.95); const g = new THREE.ExtrudeGeometry(sh, { depth: 0.36, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 1, curveSegments: 8 }); g.rotateX(-Math.PI / 2); geos.push(g); SEATS.forEach((p, i) => { const m = mat(0x8d968c); seatM.push(m); const h = new THREE.Group(); h.position.set(p[0], 0, p[1]); h.rotation.y = Math.atan2(PIT[0] - p[0], PIT[1] - p[1]) + Math.PI; land.add(h); const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; h.add(o); meshes++; seatG.push(h); keep(ph.cylinder(world(p[0], 0.25, p[1]), 0.72, 0.5)).setCollisionGroups(NO_CAM); void i; }); }
  // 石碑、笔记石、放掌机的石头
  { const st = mat(0x9aa39c); add(land, new THREE.BoxGeometry(1.1, 1.7, 0.36), st, STELE[0], 0.85, STELE[1], true).rotation.y = -0.5; keep(ph.box(world(STELE[0], 0.9, STELE[1]), { x: 1.1, y: 1.8, z: 0.4 }, -0.5)).setCollisionGroups(NO_CAM); add(land, new THREE.CylinderGeometry(0.55, 0.68, 0.75, 8), st, CAMERA[0], 0.37, CAMERA[1], true); keep(ph.cylinder(world(CAMERA[0], 0.5, CAMERA[1]), 0.6, 1)).setCollisionGroups(NO_CAM); add(land, new THREE.DodecahedronGeometry(0.66, 0), st, NOTE[0], 0.35, NOTE[1], true); keep(ph.cylinder(world(NOTE[0], 0.4, NOTE[1]), 0.6, 0.9)).setCollisionGroups(NO_CAM); }

  // ---- 大树：树干、树枝、树冠、垂下来的根 ----
  const leafM = mat(0x5a7d58, { flatShading: true, emissive: 0xffb93a, emissiveIntensity: 0 }), barkM = mat(0x7a5638), roots = new THREE.Group(), clod = new THREE.Group(); tree.add(roots, clod);
  { add(tree, new THREE.CylinderGeometry(1.75, 2.2, 11, 16), barkM, 0, 5.6, 0, true); add(tree, new THREE.CylinderGeometry(2.2, TRUNK_R, 1.6, 16), barkM, 0, 0.75, 0, true); for (let i = 0; i < 7; i++) { const a = (i / 7) * 6.283 + 0.4, o = add(tree, new THREE.CylinderGeometry(0.28, 0.75, 6.4, 7), barkM, Math.sin(a) * 2.6, 12.4, Math.cos(a) * 2.6, true); o.rotation.set(Math.cos(a) * 0.72, 0, -Math.sin(a) * 0.72); }
    for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.283 + 0.2, o = add(tree, new THREE.CylinderGeometry(0.2, 0.62, 3.4, 7), barkM, Math.sin(a) * 3.3, 0.28, Math.cos(a) * 3.3, true); o.rotation.set(Math.cos(a) * 1.32, 0, -Math.sin(a) * 1.32); }
    const n = 34, c = inst(tree, new THREE.IcosahedronGeometry(1, 2), leafM, n, true); for (let i = 0; i < n; i++) { const a = i * 2.4, k = i / n, R = 7.4 * Math.sqrt(k), s = 2.3 + rnd(i) * 1.5; Q.setFromEuler(E.set(rnd(i) * 3, rnd(i + 1) * 6, 0)); c.setMatrixAt(i, M.compose(V.set(Math.sin(a) * R, 16.4 + (1 - k) * 3.6 + rnd(i + 8) * 1.6, Math.cos(a) * R), Q, S.set(s, s * 0.82, s))); } }
  { const e = mat(0x7a5f45, { flatShading: true }), L: THREE.Mesh[] = [], put = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, to: THREE.Group) => { geos.push(g); const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; to.add(o); meshes++; return o; }; L.push(put(new THREE.CylinderGeometry(5.4, 4.2, 1.5, 18), e, 0, -0.75, 0, clod)); const k = put(new THREE.ConeGeometry(4.2, 2.6, 12), e, 0, -2.7, 0, clod); k.rotation.x = Math.PI; L.push(k); const m = bake(clod, L, 'ch7_clod'); if (m) { geos.push(m.geometry); mats.push(m.material as THREE.Material); }
    const cyl = new THREE.CylinderGeometry(0.09, 0.2, 1, 7); geos.push(cyl); for (let i = 0; i < 8; i++) { const o = new THREE.Mesh(cyl, barkM); roots.add(o); meshes++; } }

  // 不会动的零件合成一个网格
  for (const [g, l] of still) { const m = bake(g, l, 'ch7_' + g.name); if (m) { geos.push(m.geometry); mats.push(m.material as THREE.Material); meshes += 1 - l.length; } }
  let farK = 0, place: 'sky' | 'ground' = 'sky', ty = 0, tyTo = 0, glow = 0, glowTo = 0; const seatK = SEATS.map(() => 0), A = new THREE.Vector3(), B = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), G = new THREE.Color(0x5a7d58), GOLD = new THREE.Color(0xd9b03c);
  /** 八条根：从大树底下垂到每块石座前面 */
  const hang = (t: number) => { roots.children.forEach((o, i) => { const p = SEATS[i], k = (PIT_R + 1.1) / Math.hypot(p[0] - PIT[0], p[1] - PIT[1]); A.set((p[0] - PIT[0]) * 0.32, -1.6, (p[1] - PIT[1]) * 0.32); const low = 0.95 - ty; B.set((p[0] - PIT[0]) * k + Math.sin(t * 0.8 + i) * 0.08, ty > 20 ? (i % 4 ? -9 - i : 1.4 - ty) : low, (p[1] - PIT[1]) * k); const d = B.clone().sub(A), L = d.length(); o.position.copy(A).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(UP, d.normalize().negate()); o.scale.set(1, L, 1); }); };
  const api: Ch7Shell = {
    root, world, spawn: { pos: world(SPAWN[0], 0.05, SPAWN[1]), yaw: Math.PI }, stats: { regions: 2, colliders: cols.size, meshes }, tree,
    roots, clod, seats: seatG, lights, lumps: [sky, land].flatMap((g) => g.children.filter((o) => (o as THREE.Mesh).isMesh || (o as THREE.InstancedMesh).isInstancedMesh)), span: (id) => bridges[id].g, lit: (id) => !!litK[id], seatNow: (i) => seatK[i], get farNow() { return farK; }, get glow() { return glow; }, get place() { return place; }, get treeNow() { return ty; },
    mode(m) { place = m; sky.visible = m === 'sky'; land.visible = m === 'ground'; roots.visible = clod.visible = m === 'ground'; if (m === 'sky') { ty = tyTo = 0; tree.position.set(TREE[0], 0, TREE[1]); } else tree.position.set(PIT[0], ty, PIT[1]); },
    bridge(id, open, now = false) { const b = bridges[id]; if (b.open !== open) { b.open = open; if (open) { b.gate.forEach(drop); b.gate = []; } else b.gate = b.make(); } if (now) b.k = open ? 1 : 0; b.lamp.color.setHex(open ? 0xffcf6a : 0x59656e); },
    isOpen: (id) => bridges[id].open,
    treeY(y, now = false) { tyTo = y; if (now) ty = y; }, shine(k, now = false) { glowTo = k; if (now) glow = k; }, isleLight(id, on) { litK[id] = on; isleLamp[id].color.setHex(on ? 0xffcf6a : 0x4a545e); },
    seat(i, k) { seatK[i] = k; seatM[i].color.setHex(k === 2 ? 0xffd257 : k === 1 ? 0xc9b56a : 0x8d968c); seatM[i].emissive.setHex(k ? 0xffa51e : 0); seatM[i].emissiveIntensity = k === 2 ? 0.75 : k === 1 ? 0.22 : 0; },
    far(k) { farK = k; farM.color.setHex(0x8a97a8).lerp(GOLD, k); farM.color.multiplyScalar(1 + k * 0.5); },
    update(dt, t) {
      for (const k of ISLES) { const b = bridges[k], w = b.open ? 1 : 0; if (b.k !== w) b.k += Math.max(-dt, Math.min(dt * 0.9, w - b.k)); const e = 1 - b.k * b.k * (3 - 2 * b.k); b.g.position.y = -0.75 * e + Math.sin(t * 1.3 + b.g.position.x) * 0.1 * e; b.g.rotation.z = Math.sin(t * 1.1 + b.g.position.z) * 0.09 * e; }
      if (place === 'ground') { if (ty !== tyTo) { const d = tyTo - ty, v = Math.min(Math.abs(d), dt * Math.max(0.6, Math.abs(d) * 2.6)); ty += Math.sign(d) * v; } tree.position.set(PIT[0], ty + (ty > 0.2 ? Math.sin(t * 0.6) * Math.min(0.35, ty * 0.04) : 0), PIT[1]); roots.visible = clod.visible = ty > 0.6; if (roots.visible) hang(t); }
      if (glow !== glowTo) glow += Math.max(-dt * 0.4, Math.min(dt * 0.4, glowTo - glow)); leafM.color.copy(G).lerp(GOLD, glow * 0.75); leafM.emissiveIntensity = glow * 0.55; seatM.forEach((m, i) => { if (seatK[i] === 1) m.emissiveIntensity = 0.22 + Math.sin(t * 3 + i) * 0.14; });
    },
    dispose() { for (const c of cols) ph.remove(c); cols.clear(); scene.remove(root); for (const i of insts) i.dispose(); for (const g of geos) g.dispose(); for (const m of mats) m.dispose(); },
  };
  api.mode('sky'); return api;
}
const RINGW = 11.4;
