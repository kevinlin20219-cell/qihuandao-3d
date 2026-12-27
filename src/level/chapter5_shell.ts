// 第五章灰盒地图：哪里能走、花湖、三段花瓣路 / 树根桥、樱花林（花苞 → 开花），不含玩法。做法和 chapter4_shell.ts 一样。
// 挡人的墙只挡角色、不挡镜头。离开章节时把自己建的碰撞体、网格、几何体和材质全部释放。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../physics';
import { bake } from './ch5_bake';
import { BELLS, BIGTREE, CH5_ORIGIN, EXIT, HUT, ISLES, LAKE, LEAF_TREE, MOON_TREE, RECTS, ROADS, ROAD_W, SPAWN, STAR_TREE, WATER_Y, type XZ } from './ch5_layout';

/** 只和角色碰撞，镜头射线穿过去 */
export const NO_CAM = (0x0001 << 16) | 0x0002;
export type RoadState = 'none' | 'petal' | 'root';
/** 樱花分片开：0 小径、1–3 三只风铃、4 叶管、5 月管、6 星管、7 湖边和小岛、8 巨树岛 */
export const ZONES = 9;

export interface Ch5Shell {
  root: THREE.Group; world(x: number, y: number, z: number): THREE.Vector3; spawn: { pos: THREE.Vector3; yaw: number };
  stats: { regions: number; colliders: number; meshes: number };
  /** 第 z 片花开几成（0 花苞 … 1 全开）；now = 立刻 */
  bloom(z: number, k: number, now?: boolean): void; readonly blooms: number[];
  road(k: number, s: RoadState): void; roadState(k: number): RoadState;
  /** 花瓣聚起来几成（0 散 … 1 成路）、快停了没有（变黄） */
  petals(k: number, gather: number, warn: boolean): void;
  openExit(v: boolean): void;
  /** 正式美术用：灰盒里要换掉的零件、湖面、花瓣；开花的快慢（每秒几成）；art = 树冠不用再上色 */
  water: THREE.Mesh; lakeP: THREE.InstancedMesh; exitG: THREE.Group; roots: THREE.Group[]; rate: number; art: boolean;
  update(dt: number, t: number): void; dispose(): void;
}
const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
/** 雾林里的树（有碰撞）：不挡在两只风铃之间 */
export const MIST_TREES: XZ[] = [[-14, 31], [0.8, 30.8], [4.6, 29.6], [13, 32], [16, 22], [1, 23], [-13, 25], [-16, 15], [-9.5, 19], [5.8, 17.6], [9.5, 18.6], [14, 15], [8.4, 14.1]];

export function buildChapter5Shell(scene: THREE.Scene, ph: Physics): Ch5Shell {
  const root = new THREE.Group(); root.name = 'chapter5_shell'; root.position.copy(CH5_ORIGIN); scene.add(root);
  const geos: THREE.BufferGeometry[] = [], mats: THREE.Material[] = [], insts: THREE.InstancedMesh[] = [], cols = new Set<RAPIER.Collider>(); let meshes = 0;
  const world = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).add(CH5_ORIGIN);
  const mat = (c: number, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, ...extra }); mats.push(m); return m; };
  const add = (name: string, g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, shadow = false) => { geos.push(g); const o = new THREE.Mesh(g, m); o.name = 'ch5_' + name; o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = shadow; root.add(o); meshes++; return o; };
  const keep = (c: RAPIER.Collider) => { cols.add(c); return c; }, drop = (c: RAPIER.Collider | null) => { if (c && cols.delete(c)) ph.remove(c); };
  const wall = (x: number, z: number, sx: number, sz: number, rot = 0) => { const c = ph.box(world(x, 1.2, z), { x: sx, y: 3.4, z: sz }, rot); c.setCollisionGroups(NO_CAM); return keep(c); };
  const inst = (name: string, g: THREE.BufferGeometry, m: THREE.Material, n: number, shadow = false) => { geos.push(g); const o = new THREE.InstancedMesh(g, m, n); o.name = 'ch5_' + name; o.castShadow = shadow; o.receiveShadow = shadow; o.frustumCulled = false; root.add(o); insts.push(o); meshes++; return o; };
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), E = new THREE.Euler(), C = new THREE.Color();

  // ---- 地面 ----
  for (const r of RECTS) { const [x0, x1, z0, z1] = r.xz; add(r.id, new THREE.BoxGeometry(x1 - x0, 1, z1 - z0), mat(r.color), (x0 + x1) / 2, -0.5, (z0 + z1) / 2); keep(ph.box(world((x0 + x1) / 2, -0.5, (z0 + z1) / 2), { x: x1 - x0, y: 1, z: z1 - z0 })); }
  for (const s of ISLES) { add(s.id, new THREE.CylinderGeometry(s.r, s.r + 0.5, 1, 28), mat(0xb8b08c), s.at[0], -0.5, s.at[1]); keep(ph.cylinder(world(s.at[0], -0.5, s.at[1]), s.r, 1)); }
  { const [x0, x1, z0, z1] = LAKE; keep(ph.box(world((x0 + x1) / 2, -1.8, (z0 + z1) / 2), { x: x1 - x0 + 8, y: 1, z: z1 - z0 })); }                                   // 湖底：掉下去也有地方落脚，随后被花瓣漂回岸边
  { const g = add('ground', new THREE.PlaneGeometry(260, 260), mat(0x8f9d74), 0, -0.62, -18); g.rotation.x = -Math.PI / 2; }
  const waterM = mat(0x8cc3d8, { transparent: true, opacity: 0.86, roughness: 0.35 }); let water!: THREE.Mesh; { const [x0, x1, z0, z1] = LAKE, w = water = add('water', new THREE.PlaneGeometry(x1 - x0, z1 - z0), waterM, (x0 + x1) / 2, WATER_Y, (z0 + z1) / 2); w.rotation.x = -Math.PI / 2; }
  { const m = mat(0x7f9a64), [x0, x1, z0, z1] = LAKE; for (const s of [-1, 1]) add('bank', new THREE.BoxGeometry(3, 0.8, z1 - z0 + 6), m, s < 0 ? x0 - 1.4 : x1 + 1.4, -0.36, (z0 + z1) / 2); }

  // ---- 挡人的边：一条线段一堵矮树篱 ----
  const hedgeM = mat(0x6d8a55), hedge = (x0: number, z0: number, x1: number, z1: number, vis = true) => {
    const L = Math.hypot(x1 - x0, z1 - z0), rot = Math.atan2(x1 - x0, z1 - z0), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; if (L < 0.05) return; wall(mx, mz, 0.2, L, rot);
    if (vis) { const o = add('hedge', new THREE.BoxGeometry(0.7, 0.8, L), hedgeM, mx, 0.3, mz, true); o.rotation.y = rot; }
  };
  const H: [number, number, number, number][] = [
    [-6, 34, -6, 52], [6, 34, 6, 52], [-6, 52, 6, 52], [-18, 34, -6, 34], [6, 34, 18, 34], [-18, 12, -18, 34], [18, 12, 18, 34], [-18, 12, -2.5, 12], [2.5, 12, 18, 12], [-2.5, 8, -2.5, 12], [2.5, 8, 2.5, 12],
    [-8, 8, -2.5, 8], [2.5, 8, 8, 8], [-8, 7, -8, 8], [8, 7, 8, 8], [-8, -8, -8, -7], [8, -8, 8, -7], [-24, -7, -24, 7], [-24, -7, -8, -7], [-24, 7, -8, 7], [24, -7, 24, 7], [8, -7, 24, -7], [8, 7, 24, 7],
    [-9, -24, -9, -8], [9, -24, 9, -8], [-9, -8, -8, -8], [8, -8, 9, -8], [-14, -86, -14, -62], [14, -82.6, 14, -62], [14, -86, 14, -85.6], [-14, -86, 14, -86],
  ];
  for (const h of H) hedge(...h);
  const G = ROAD_W / 2 + 0.35, mouth = [ROADS[0].a, ROADS[0].b, ROADS[1].a, ROADS[1].b, ROADS[2].a, ROADS[2].b];
  hedge(-9, -24, mouth[0][0] - G, -24, false); hedge(mouth[0][0] + G, -24, 9, -24, false); hedge(-14, -62, mouth[5][0] - G, -62, false); hedge(mouth[5][0] + G, -62, 14, -62, false);
  // 小岛边上一圈：路口留空
  ISLES.forEach((s, i) => { const N = 26, w = (2 * Math.PI * s.r) / N; for (let k = 0; k < N; k++) { const a = ((k + 0.5) / N) * Math.PI * 2, x = s.at[0] + Math.cos(a) * s.r, z = s.at[1] + Math.sin(a) * s.r; if ([mouth[i * 2 + 1], mouth[i * 2 + 2]].some((q) => Math.hypot(q[0] - x, q[1] - z) < G + w / 2)) continue; wall(x, z, 0.2, w + 0.06, -a); } });

  // ---- 三段路：路面、路口的挡墙、两边的挡墙 ----
  const PN = 190, rootM = mat(0x7a5a45), roads = ROADS.map(({ a, b }, k) => {
    const dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), rot = Math.atan2(dx, dz), mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, nx = dz / L, nz = -dx / L;
    for (const s of [-1, 1]) wall(mx + nx * s * (ROAD_W / 2 + 0.1), mz + nz * s * (ROAD_W / 2 + 0.1), 0.2, L - 0.2, rot);
    const bridge = new THREE.Group(); bridge.name = 'ch5_roots' + k; bridge.position.set(mx, 0, mz); bridge.rotation.y = rot; root.add(bridge); bridge.visible = false;
    const pl = new THREE.BoxGeometry(ROAD_W, 0.22, L + 0.7); geos.push(pl); const p = new THREE.Mesh(pl, rootM); p.position.y = -0.12; p.receiveShadow = true; bridge.add(p); const rg = new THREE.CylinderGeometry(0.16, 0.22, L + 1, 7); geos.push(rg); for (const s of [-1, 1]) { const o = new THREE.Mesh(rg, rootM); o.rotation.x = Math.PI / 2; o.position.set(s * (ROAD_W / 2 + 0.05), 0.02, 0); o.castShadow = true; bridge.add(o); } meshes += 3;
    return { a, b, L, rot, mx, mz, nx, nz, state: 'petal' as RoadState, deck: null as RAPIER.Collider | null, gates: [] as RAPIER.Collider[], bridge, k: 0, warn: false, grow: 1, dirty: true };
  });
  const setRoad = (k: number, st: RoadState) => {
    const r = roads[k]; if (r.state === st) return; r.state = st; r.bridge.visible = st === 'root'; r.grow = 0; r.dirty = true;
    if (st === 'none') { drop(r.deck); r.deck = null; for (const [i, q] of [r.a, r.b].entries()) { const s = i ? 1 : -1, ux = (r.b[0] - r.a[0]) / r.L, uz = (r.b[1] - r.a[1]) / r.L; r.gates.push(wall(q[0] - ux * s * 0.12, q[1] - uz * s * 0.12, G * 2 + 1.2, 0.2, r.rot)); } }
    else { for (const g of r.gates) drop(g); r.gates = []; if (!r.deck) r.deck = keep(ph.box(world(r.mx, -0.16, r.mz), { x: ROAD_W + 0.2, y: 0.3, z: r.L + 0.9 }, r.rot)); }
  };
  [0, 1, 2].forEach((k) => setRoad(k, 'none'));
  // 湖面的花瓣：每段路一群（聚成路 / 散开），外加一群一直漂着的
  const petalG = new THREE.CircleGeometry(0.17, 6); petalG.rotateX(-Math.PI / 2); petalG.scale(1, 1, 0.72);
  const petalM = new THREE.MeshBasicMaterial({ color: 0xffffff }); mats.push(petalM); const lakeP = inst('lake_petals', petalG, petalM, PN * 3 + 170);
  const pink = (i: number) => C.setHSL(0.94 + rnd(i) * 0.02, 0.86, 0.72 + rnd(i + 5) * 0.09);
  const drawRoad = (k: number) => {
    const r = roads[k], root_ = r.state === 'root', g = root_ ? 1 : r.k, e = g * g * (3 - 2 * g);
    for (let i = 0; i < PN; i++) {
      const u = (i + 0.5) / PN, off = (rnd(i * 3 + k) - 0.5) * (ROAD_W - 0.1), px = r.a[0] + (r.b[0] - r.a[0]) * u + r.nx * off, pz = r.a[1] + (r.b[1] - r.a[1]) * u + r.nz * off;
      const sx = px + (rnd(i + 31 * k + 7) - 0.5) * 11, sz = pz + (rnd(i + 17 * k + 91) - 0.5) * 9, y = root_ ? 0.02 : WATER_Y + 0.03 + e * 0.27 + (i % 3) * 0.006, s = 1 + e * 0.9 - (root_ ? (i % 3 ? 1.9 : api?.art ? 1.42 : 0.6) : 0);
      M.compose(V.set(sx + (px - sx) * e, y, Math.max(-61.8, Math.min(-24.2, sz)) * (1 - e) + pz * e), Q.setFromEuler(E.set(0, rnd(i) * 6.28 + (1 - e) * 2, 0)), S.set(s, 1, s)); lakeP.setMatrixAt(k * PN + i, M); lakeP.setColorAt(k * PN + i, r.warn && !root_ ? C.setHex(0xffd34a) : pink(i + k * 50));
    }
    lakeP.instanceMatrix.needsUpdate = true; if (lakeP.instanceColor) lakeP.instanceColor.needsUpdate = true;
  };
  for (let i = 0; i < 170; i++) { M.compose(V.set(-23.4 + rnd(i + 300) * 46.8, WATER_Y + 0.02, -24.6 - rnd(i + 700) * 37), Q.setFromEuler(E.set(0, rnd(i) * 6.28, 0)), S.set(1, 1, 1)); lakeP.setMatrixAt(PN * 3 + i, M); lakeP.setColorAt(PN * 3 + i, pink(i)); }
  roads.forEach((_, k) => drawRoad(k));

  // ---- 樱花林 ----
  interface Tree { x: number; z: number; s: number; zone: number; solid?: boolean; weep?: boolean }
  const T: Tree[] = [], BZ: [XZ, number][] = [[BELLS[0], 1], [BELLS[1], 2], [BELLS[2], 3]];
  for (const [x, z] of MIST_TREES) T.push({ x, z, s: 1, zone: BZ.reduce((b, q) => (Math.hypot(q[0][0] - x, q[0][1] - z) < Math.hypot(b[0][0] - x, b[0][1] - z) ? q : b))[1], solid: true });
  T.push({ x: LEAF_TREE[0], z: LEAF_TREE[1], s: 1.35, zone: 4, solid: true }, { x: MOON_TREE[0], z: MOON_TREE[1], s: 1.35, zone: 5, solid: true }, { x: STAR_TREE[0], z: STAR_TREE[1], s: 1.35, zone: 6, solid: true });
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) T.push({ x: s * (7.7 + rnd(i + (s > 0 ? 9 : 0)) * 0.9), z: 51 - i * 3.1, s: 1.05, zone: 0 });
  { // 路外面：一圈随手种的
    const inside = (x: number, z: number, m: number) => RECTS.some((r) => x > r.xz[0] - m && x < r.xz[1] + m && z > r.xz[2] - m && z < r.xz[3] + m) || (x > LAKE[0] - 1.5 && x < LAKE[1] + 1.5 && z > LAKE[2] && z < LAKE[3]);
    for (let i = 0; T.length < 122 && i < 900; i++) {
      const x = (rnd(i + 40) - 0.5) * 78, z = 58 - rnd(i + 940) * 152; if (inside(x, z, 1.9) || Math.abs(x) > 39 || T.some((t) => Math.hypot(t.x - x, t.z - z) < 4.6) || (x > 8 && z < -78)) continue;
      const zone = z > 33 ? 0 : z > 10 ? BZ.reduce((b, q) => (Math.hypot(q[0][0] - x, q[0][1] - z) < Math.hypot(b[0][0] - x, b[0][1] - z) ? q : b))[1] : z > -9 ? (x < 0 ? 4 : 5) : z > -24 ? 6 : z > -60 ? 7 : 8;
      T.push({ x, z, s: 0.9 + rnd(i) * 0.55, zone });
    }
  }
  const BL = 5, trunkM = mat(0x6b5146), trunk = inst('trunks', new THREE.CylinderGeometry(0.2, 0.34, 3, 7), trunkM, T.length, true), crownM = mat(0xffffff, { roughness: 1 }), crown = inst('crowns', new THREE.IcosahedronGeometry(1.25, 1), crownM, T.length * BL, true);
  T.forEach((t, i) => { trunk.setMatrixAt(i, M.compose(V.set(t.x, 1.5 * t.s - 0.3, t.z), Q.setFromEuler(E.set(0, rnd(i) * 6, 0)), S.set(t.s, t.s, t.s))); if (t.solid) keep(ph.cylinder(world(t.x, 1.4, t.z), t.s > 1.2 ? 0.55 : 0.36, 3)); });
  // 巨树：粗树干 + 一条条垂下来的花枝
  { const o = add('big_trunk', new THREE.CylinderGeometry(1.5, 2.6, 12, 14), trunkM, BIGTREE[0], 5.6, BIGTREE[1], true); o.scale.set(1, 1, 1); keep(ph.cylinder(world(BIGTREE[0], 3, BIGTREE[1]), 2.7, 7)); }
  const WN = 46, WB = 5, weep = inst('weeping', new THREE.IcosahedronGeometry(0.85, 1), crownM, WN * WB + 26, true);
  const zoneOf = new Array<number>(ZONES).fill(0), wantZ = new Array<number>(ZONES).fill(0), bud = new THREE.Color(0xa8968c), c2 = new THREE.Color();
  const paint = (zone: number) => {
    if (api?.art) return; const k = zoneOf[zone], e = k * k * (3 - 2 * k);
    T.forEach((t, i) => { if (t.zone !== zone) return; for (let b = 0; b < BL; b++) { const a = b * 2.5 + i, r = b ? 1.15 : 0, s = t.s * (0.66 + 0.4 * e) * (b ? 0.86 + rnd(i * 5 + b) * 0.3 : 1.15); crown.setMatrixAt(i * BL + b, M.compose(V.set(t.x + Math.cos(a) * r * t.s, (3.5 + (b % 2) * 0.5 + (b ? 0 : 0.6)) * t.s - 0.3, t.z + Math.sin(a) * r * t.s), Q.setFromEuler(E.set(a, a * 2, 0)), S.set(s, s * 0.8, s))); crown.setColorAt(i * BL + b, c2.copy(bud).lerp(pink(i * 5 + b), e)); } });
    crown.instanceMatrix.needsUpdate = true; if (crown.instanceColor) crown.instanceColor.needsUpdate = true;
    if (zone === 8) {
      let n = 0; for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 1.2 + rnd(i) * 5, s = (2 + rnd(i + 3) * 1.1) * (0.7 + 0.4 * e); weep.setMatrixAt(n, M.compose(V.set(BIGTREE[0] + Math.cos(a) * r, 12 + rnd(i + 8) * 3 - r * 0.25, BIGTREE[1] + Math.sin(a) * r), Q.setFromEuler(E.set(a, a, 0)), S.set(s, s * 0.75, s))); weep.setColorAt(n++, c2.copy(bud).lerp(pink(i), e)); }
      for (let i = 0; i < WN; i++) { const a = (i / WN) * Math.PI * 2, R = 6.4 + (i % 3) * 1.1; for (let b = 0; b < WB; b++) { const s = (0.62 - b * 0.07) * (0.6 + 0.5 * e); weep.setMatrixAt(n, M.compose(V.set(BIGTREE[0] + Math.cos(a) * (R + b * 0.12), 10.6 - b * (1.35 + (i % 4) * 0.12), BIGTREE[1] + Math.sin(a) * (R + b * 0.12)), Q.setFromEuler(E.set(a, b, 0)), S.set(s, s * 1.5, s))); weep.setColorAt(n++, c2.copy(bud).lerp(pink(i + b * 3), e)); } }
      weep.instanceMatrix.needsUpdate = true; if (weep.instanceColor) weep.instanceColor.needsUpdate = true;
    }
  };
  let api: Ch5Shell | null = null; for (let z = 0; z < ZONES; z++) paint(z);

  // ---- 茶亭：四根柱子一个屋顶，三张小凳 ----
  { const [x, z] = HUT, wood = mat(0x8a6446), roof = mat(0x5e6f78); for (const [a, b] of [[-1.5, -1.5], [1.5, -1.5], [-1.5, 1.5], [1.5, 1.5]]) { add('hut', new THREE.BoxGeometry(0.16, 2.6, 0.16), wood, x + a, 1.3, z + b, true); wall(x + a, z + b, 0.2, 0.2); } const o = add('hut_roof', new THREE.ConeGeometry(3, 1.1, 4), roof, x, 3.1, z, true); o.rotation.y = Math.PI / 4; for (const [a, b] of [[-0.7, 0.8], [0.8, 0.5], [0.4, -0.8]]) add('stool', new THREE.CylinderGeometry(0.24, 0.24, 0.36, 10), wood, x + a, 0.18, z + b, true); }
  // 树枝桥：结尾往上走的斜坡
  const exitG = new THREE.Group(); root.add(exitG); let exitGate: RAPIER.Collider | null = wall(14, -84.1, 0.2, 3.2), exitDeck: RAPIER.Collider | null = null;
  { const { a, b, up } = EXIT, L = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[0] - a[0], b[1] - a[1]), g = new THREE.BoxGeometry(2.2, 0.3, Math.hypot(L, up)); geos.push(g); const o = new THREE.Mesh(g, trunkM); o.rotation.set(-Math.atan2(up, L), rot, 0, 'YXZ'); o.position.set((a[0] + b[0]) / 2, up / 2 - 0.13, (a[1] + b[1]) / 2); o.castShadow = o.receiveShadow = true; exitG.add(o); meshes++; exitG.visible = false; }

  // 不会动的零件（地面、小岛、岸、树篱、茶亭）合成一个网格
  { const L = root.children.filter((o) => (o as THREE.Mesh).isMesh && !(o as THREE.InstancedMesh).isInstancedMesh && !['ch5_water', 'ch5_ground', 'ch5_big_trunk'].includes(o.name)) as THREE.Mesh[], m = bake(root, L, 'ch5_land'); if (m) { geos.push(m.geometry); mats.push(m.material as THREE.Material); meshes += 1 - L.length; } }

  let time = 0;
  api = {
    water, lakeP, exitG, roots: roads.map((r) => r.bridge), rate: 0.5, art: false,
    root, world, spawn: { pos: world(SPAWN[0], 0.05, SPAWN[1]), yaw: Math.PI }, stats: { regions: RECTS.length + ISLES.length, colliders: cols.size, meshes },
    blooms: zoneOf, bloom(z, k, now = false) { wantZ[z] = k; if (now) { zoneOf[z] = k; paint(z); } },
    road: setRoad, roadState: (k) => roads[k].state,
    petals(k, g, w) { const r = roads[k]; if (Math.abs(r.k - g) > 1e-3 || r.warn !== w) { r.k = g; r.warn = w; r.dirty = true; } },
    openExit(v) {
      exitG.visible = v; if (!v) return; drop(exitGate); exitGate = null; if (exitDeck) return;
      const { a, b, up } = EXIT, L = Math.hypot(b[0] - a[0], b[1] - a[1]), rot = Math.atan2(b[0] - a[0], b[1] - a[1]); exitDeck = keep(ph.box(world((a[0] + b[0]) / 2, up / 2 - 0.15, (a[1] + b[1]) / 2), { x: 2.2, y: 0.3, z: Math.hypot(L, up) }, rot, -Math.atan2(up, L)));
      const nx = Math.cos(rot), nz = -Math.sin(rot); for (const s of [-1, 1]) { const c = ph.box(world((a[0] + b[0]) / 2 + nx * s * 1.2, 2.4, (a[1] + b[1]) / 2 + nz * s * 1.2), { x: 0.2, y: 5, z: L }, rot); c.setCollisionGroups(NO_CAM); keep(c); } wall(b[0], b[1], 2.6, 0.2, rot);
    },
    update(dt, t) {
      time = t; for (let z = 0; z < ZONES; z++) if (Math.abs(zoneOf[z] - wantZ[z]) > 1e-3) { zoneOf[z] += Math.max(-dt * api!.rate, Math.min(dt * api!.rate, wantZ[z] - zoneOf[z])); paint(z); }
      roads.forEach((r, k) => { if (r.state === 'root' && r.grow < 1) { r.grow = Math.min(1, r.grow + dt * 0.9); const e = r.grow * r.grow * (3 - 2 * r.grow); r.bridge.scale.set(1, 1, Math.max(0.02, e)); r.bridge.position.y = -0.5 * (1 - e); } if (r.dirty) { r.dirty = false; drawRoad(k); } });
      lakeP.position.y = Math.sin(time * 1.1) * 0.006;
    },
    dispose() { for (const c of cols) ph.remove(c); cols.clear(); scene.remove(root); for (const i of insts) i.dispose(); for (const g of geos) g.dispose(); for (const m of mats) m.dispose(); },
  };
  return api;
}
