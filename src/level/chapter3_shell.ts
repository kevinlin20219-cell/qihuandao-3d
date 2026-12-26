// 第三章灰盒地图：只管「哪里能走、哪里不能走」和夜湖的样子，不含玩法。做法和 chapter2_shell.ts 一样：
// 看得见的矮坎 + 看不见的 2 m 挡墙挡在水边，外缘是 2.5 m 土坡；要打开的口子（gate）默认关着，由玩法打开。
// 离开章节时把自己建的碰撞体、网格、几何体和材质全部释放。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../physics';
import { CAMPFIRE, CH3_ORIGIN, LEAF_X, LATCH_Z, REED, SPAWN, TOWER, TOWER_R, WALK, WATER_Y } from './ch3_layout';

type Kind = 'water' | 'outer' | 'rope';
/** 边线 x0,z0 → x1,z1（水平或竖直）；side = 墙往哪边偏（+1 往 x/z 增大方向）：水边的矮坎偏在岸上，土坡偏在可走区外 */
interface Edge { a: [number, number]; b: [number, number]; kind: Kind; side: 1 | -1; gate?: GateId }
export type GateId = 'dark' | 'latch' | 'star';
const L0 = LEAF_X - 0.9, L1 = LEAF_X + 0.9; // 浮叶路口子的两边
const E = (x0: number, z0: number, x1: number, z1: number, kind: Kind, side: 1 | -1, gate?: GateId): Edge => ({ a: [x0, z0], b: [x1, z1], kind, side, gate });
const EDGES: Edge[] = [
  // A 林岸营火
  E(-12, 28, -12, 44, 'outer', -1), E(12, 28, 12, 44, 'outer', 1), E(-12, 44, 12, 44, 'outer', 1),
  E(-12, 28, 12, 28, 'rope', 1, 'dark'),                                   // 灯没点亮以前不往湖边走
  // B 湖岸
  E(-26, 28, -12, 28, 'outer', 1), E(12, 28, 26, 28, 'outer', 1), E(-26, 16, -26, 28, 'outer', -1), E(26, 16, 26, 28, 'outer', 1),
  E(-26, 16, -21.5, 16, 'water', 1), E(-18.5, 16, 12.5, 16, 'water', 1), E(15.5, 16, 26, 16, 'water', 1),
  // 救援码头
  E(-21.5, 9, -21.5, 16, 'water', 1), E(-18.5, 9, -18.5, 16, 'water', -1), E(-21.5, 9, L0, 9, 'water', 1), E(L1, 9, -18.5, 9, 'water', 1),
  E(-21.5, LATCH_Z, -18.5, LATCH_Z, 'rope', 1, 'latch'),
  // 中间平台
  E(-21.5, -2, -21.5, 1, 'water', 1), E(-18.5, -2, -18.5, 1, 'water', -1),
  E(-21.5, -2, L0, -2, 'water', 1), E(L1, -2, -18.5, -2, 'water', 1), E(-21.5, 1, L0, 1, 'water', -1), E(L1, 1, -18.5, 1, 'water', -1),
  // C 湖心小岛
  E(-25, -18, -25, -10, 'water', 1), E(-15, -18, -15, -10, 'water', -1), E(-25, -18, -15, -18, 'water', 1),
  E(-25, -10, L0, -10, 'water', -1), E(L1, -10, -15, -10, 'water', -1),
  // 小船码头
  E(12.5, 10, 12.5, 16, 'water', 1), E(15.5, 10, 15.5, 16, 'water', -1), E(12.5, 10, 15.5, 10, 'water', 1),
  // E 灯塔岛和星光路
  E(-6, -64, -6, -42, 'water', 1), E(22, -64, 22, -42, 'water', -1), E(-6, -42, 22, -42, 'water', -1),
  E(-6, -64, 4, -64, 'water', 1), E(12, -64, 22, -64, 'water', 1), E(4, -64, 12, -64, 'water', 1, 'star'),
  E(4, -76, 4, -64, 'water', 1), E(12, -76, 12, -64, 'water', -1), E(4, -76, 12, -76, 'water', 1),
];

export interface Ch3Gate { readonly open: boolean; setOpen(v: boolean): void }
export interface Ch3Shell {
  root: THREE.Group; world(x: number, y: number, z: number): THREE.Vector3;
  spawn: { pos: THREE.Vector3; yaw: number }; gates: Record<GateId, Ch3Gate>;
  stats: { regions: number; colliders: number; meshes: number };
  /** 星光路：没通以前看不见 */
  starRoad: THREE.Mesh; water: THREE.Mesh;
  update(dt: number, t: number): void; dispose(): void;
}

export function buildChapter3Shell(scene: THREE.Scene, ph: Physics): Ch3Shell {
  const root = new THREE.Group(); root.name = 'chapter3_shell'; root.position.copy(CH3_ORIGIN); scene.add(root);
  const geos: THREE.BufferGeometry[] = [], mats: THREE.Material[] = [], cols = new Set<RAPIER.Collider>();
  const world = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).add(CH3_ORIGIN);
  const mat = (c: number, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, ...extra }); mats.push(m); return m; };
  let meshes = 0;
  const add = (name: string, g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number) => { geos.push(g); const o = new THREE.Mesh(g, m); o.name = 'ch3_' + name; o.position.set(x, y, z); o.receiveShadow = true; root.add(o); meshes++; return o; };
  const solid = (x: number, y: number, z: number, sx: number, sy: number, sz: number) => { const c = ph.box(world(x, y, z), { x: sx, y: sy, z: sz }); cols.add(c); return c; };

  let starRoad!: THREE.Mesh;
  for (const r of WALK) {
    const [x0, x1, z0, z1] = r.xz, m = r.id === 'star_road' ? mat(r.color, { emissive: 0x3f62b8, emissiveIntensity: 0.45 }) : mat(r.color);
    const o = add(r.id, new THREE.BoxGeometry(x1 - x0, 1, z1 - z0), m, (x0 + x1) / 2, -0.5, (z0 + z1) / 2); solid(o.position.x, -0.5, o.position.z, x1 - x0, 1, z1 - z0);
    if (r.id === 'star_road') { starRoad = o; o.visible = false; }
  }
  const curbM = mat(0x9a8a64), bermM = mat(0x4f5a48), ropeM = mat(0xc9a45a);
  const parts: Record<GateId, { meshes: THREE.Mesh[]; boxes: number[][]; cols: (RAPIER.Collider | null)[] }> = { dark: { meshes: [], boxes: [], cols: [] }, latch: { meshes: [], boxes: [], cols: [] }, star: { meshes: [], boxes: [], cols: [] } };
  EDGES.forEach((e, i) => {
    const alongX = e.a[1] === e.b[1], len = Math.abs(alongX ? e.b[0] - e.a[0] : e.b[1] - e.a[1]), mx = (e.a[0] + e.b[0]) / 2, mz = (e.a[1] + e.b[1]) / 2;
    const piece = (off: number, w: number, h: number, m: THREE.Material | null) => {
      const x = alongX ? mx : mx + e.side * off, z = alongX ? mz + e.side * off : mz, sx = alongX ? len : w, sz = alongX ? w : len;
      const o = m ? add(`edge_${i}`, new THREE.BoxGeometry(sx, h, sz), m, x, h / 2, z) : null; const box = [x, h / 2, z, sx, h, sz], c = solid(x, h / 2, z, sx, h, sz);
      if (e.gate) { const p = parts[e.gate]; if (o) p.meshes.push(o); p.boxes.push(box); p.cols.push(c); }
    };
    if (e.kind === 'outer') piece(1, 2, 2.5, bermM);
    else { piece(0.2, 0.4, e.kind === 'rope' ? 0.5 : 0.35, e.kind === 'rope' ? ropeM : curbM); piece(0.1, 0.2, 2, null); }
  });
  // 浮叶路两边的隐形扶手：孩子只要管「什么时候走」，不会往旁边掉
  for (const [z0, z1] of [[-10, -2], [1, 9]]) for (const x of [L0 - 0.05, L1 + 0.05]) solid(x, 1, (z0 + z1) / 2, 0.1, 2, z1 - z0);
  const gates = {} as Record<GateId, Ch3Gate>;
  for (const id of Object.keys(parts) as GateId[]) {
    const p = parts[id]; let open = false;
    gates[id] = { get open() { return open; }, setOpen(v) {
      if (v === open) return; open = v; for (const m of p.meshes) m.visible = !v;
      p.cols.forEach((c, i) => { if (v) { if (c) { ph.remove(c); cols.delete(c); } p.cols[i] = null; } else { const b = p.boxes[i]; p.cols[i] = solid(b[0], b[1], b[2], b[3], b[4], b[5]); } });
    } };
  }

  // 湖水：只看不走；半透明，鱼影从下面透上来
  const water = add('water', new THREE.PlaneGeometry(220, 220), mat(0x17364c, { roughness: 0.72, transparent: true, opacity: 0.8, depthWrite: false }), 0, WATER_Y, -20); water.rotation.x = -Math.PI / 2;
  const bed = add('bed', new THREE.PlaneGeometry(220, 220), mat(0x0c1c26), 0, WATER_Y - 4, -20); bed.rotation.x = -Math.PI / 2;
  // 营火、灯塔、芦苇滩
  const fire = add('campfire', new THREE.ConeGeometry(0.5, 0.9, 8), mat(0xe08a3a, { emissive: 0xff8a2a, emissiveIntensity: 1.4 }), CAMPFIRE[0], 0.45, CAMPFIRE[1]);
  add('tower', new THREE.CylinderGeometry(TOWER_R * 0.55, TOWER_R, 14, 20), mat(0xd8d2c4), TOWER[0], 7, TOWER[1]);
  cols.add(ph.cylinder(world(TOWER[0], 4, TOWER[1]), TOWER_R, 8));
  const reedG = new THREE.ConeGeometry(0.12, 1.8, 4), reeds = new THREE.InstancedMesh(reedG, mat(0x4d6a45), 150); geos.push(reedG); reeds.name = 'ch3_reeds';
  // 岸后面的一圈树影：让夜里看得出「湖在中间」
  const treeG = new THREE.ConeGeometry(2.2, 9, 7), trees = new THREE.InstancedMesh(treeG, mat(0x1c2c2a), 46); geos.push(treeG); trees.name = 'ch3_trees';
  const rnd = (i: number) => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); }, M = new THREE.Matrix4();
  for (let i = 0; i < 150; i++) reeds.setMatrixAt(i, M.makeTranslation(REED[0] + rnd(i) * (REED[1] - REED[0]), 0.35 + rnd(i + 500) * 0.3, REED[2] + rnd(i + 900) * (REED[3] - REED[2])));
  for (let i = 0; i < 46; i++) { const s = i % 2 ? 1 : -1, k = Math.floor(i / 2) / 22; const x = k < 0.5 ? s * (15 + rnd(i) * 4 + k * 26) : s * (30 + rnd(i) * 6), z = k < 0.5 ? 32 + rnd(i + 40) * 14 : 30 - (k - 0.5) * 60; trees.setMatrixAt(i, M.makeScale(1, 0.8 + rnd(i + 9) * 0.6, 1).setPosition(x, 4.2, z)); }
  root.add(reeds, trees); meshes += 2;
  // 星星
  const sg = new THREE.BufferGeometry(), sp = new Float32Array(1200); geos.push(sg);
  for (let i = 0; i < 400; i++) { const a = rnd(i + 3) * Math.PI * 2, h = 0.12 + rnd(i + 77) * 1.3, r = 260; sp[i * 3] = Math.cos(a) * Math.cos(h) * r; sp[i * 3 + 1] = Math.sin(h) * r; sp[i * 3 + 2] = Math.sin(a) * Math.cos(h) * r - 20; }
  sg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); const sm = new THREE.PointsMaterial({ color: 0xdfe8ff, size: 1.6, sizeAttenuation: true, fog: false }); mats.push(sm);
  const stars = new THREE.Points(sg, sm); stars.name = 'ch3_stars'; root.add(stars); meshes++;

  return {
    root, world, gates, starRoad, water, spawn: { pos: world(SPAWN[0], 0.05, SPAWN[1]), yaw: Math.PI },
    stats: { regions: WALK.length, colliders: cols.size, meshes },
    update(_dt, t) { (fire.material as THREE.MeshStandardMaterial).emissiveIntensity = 1.3 + Math.sin(t * 7) * 0.2 + Math.sin(t * 13) * 0.1; water.position.y = WATER_Y + Math.sin(t * 0.9) * 0.02; },
    dispose() { for (const c of cols) ph.remove(c); cols.clear(); scene.remove(root); reeds.dispose(); trees.dispose(); for (const g of geos) g.dispose(); for (const m of mats) m.dispose(); },
  };
}
