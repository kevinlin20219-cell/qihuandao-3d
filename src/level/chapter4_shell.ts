// 第四章灰盒地图：只管「哪里能走、哪里不能走」、上下两层、水位和温室的样子，不含玩法。做法和 chapter3_shell.ts 一样。
// 挡人的墙都只挡角色、不挡镜头（碰撞分组里去掉镜头射线），这样在 3 米宽的栈桥上镜头不会被栏杆顶到脸上。
// 离开章节时把自己建的碰撞体、网格、几何体和材质全部释放。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { Physics } from '../physics';
import { CH4_ORIGIN, PLANTERS, POTS, POTS_UP, SEED_DOOR, SPAWN, SPRAY_Z, STAIRS, UP_Y, WALK, WATER } from './ch4_layout';

/** 只和角色碰撞，镜头射线穿过去 */
export const NO_CAM = (0x0001 << 16) | 0x0002;
type Kind = 'glass' | 'rail' | 'hedge';
export type GateId = 'door' | 'stairs' | 'seed' | 'spray' | 'exit';
/** 边线 a → b（水平或竖直）；side = 墙往哪边偏（+1 往 x/z 增大方向），y = 那一层的地面高 */
interface Edge { a: [number, number]; b: [number, number]; kind: Kind; side: 1 | -1; y: number; gate?: GateId }
const E = (x0: number, z0: number, x1: number, z1: number, kind: Kind, side: 1 | -1, y = 0, gate?: GateId): Edge => ({ a: [x0, z0], b: [x1, z1], kind, side, y, gate });
const U = UP_Y, [S0, S1, S2, S3] = STAIRS;
const EDGES: Edge[] = [
  // 温室门口
  E(-10, 36, -10, 52.7, 'hedge', -1), E(10, 36, 10, 52.7, 'hedge', 1), E(-10, 52.7, 10, 52.7, 'hedge', 1), E(-10, 36, -1.5, 36, 'glass', -1), E(1.5, 36, 10, 36, 'glass', -1), E(-1.5, 36, 1.5, 36, 'hedge', -1, 0, 'door'),
  // 门厅
  E(5, 26, 5, 36, 'glass', 1), E(-5, 26, 5, 26, 'glass', -1), E(-5, 26, -5, S2, 'glass', -1), E(-5, S3, -5, 36, 'glass', -1),
  // 楼梯两边（断了以后由 stairs 口子在楼梯口拦住）
  E(S0, S2, S1, S2, 'glass', -1), E(S0, S3, S1, S3, 'glass', 1), E(S0, S2, S0, S3, 'rail', 1, U, 'stairs'), E(S1, S2, S1, S3, 'rail', -1, 0, 'stairs'),
  // 上层：楼梯口、西栈桥
  E(-17, -24, -17, 30, 'glass', -1, U), E(-17, 30, -11, 30, 'glass', 1, U), E(-11, 18, -11, S2, 'rail', 1, U), E(-11, S3, -11, 30, 'rail', 1, U), E(-14, 18, -11, 18, 'rail', -1, U), E(-14, -12, -14, 18, 'rail', 1, U),
  // 上层：北平台、出口小路
  E(-14, -12, 8, -12, 'rail', 1, U), E(-17, -24, 8, -24, 'glass', -1, U), E(8, -24, 8, -21, 'glass', 1, U), E(8, -15, 8, -12, 'rail', 1, U), E(8, -21, 8, -15, 'rail', 1, U, 'exit'), E(-17, SPRAY_Z, 8, SPRAY_Z, 'rail', -1, U, 'spray'),
  E(8, -21, 18, -21, 'rail', -1, U), E(8, -15, 18, -15, 'rail', 1, U), E(18, -21, 18, -15, 'rail', 1, U),
  // 下层花圃
  E(-11, -9, -11, 24, 'glass', -1), E(-11, 24, 14, 24, 'glass', 1), E(-11, -9, 14, -9, 'glass', -1), E(14, -9, 14, SEED_DOOR[0], 'glass', 1), E(14, SEED_DOOR[1], 14, 24, 'glass', 1), E(14, SEED_DOOR[0], 14, SEED_DOOR[1], 'hedge', 1, 0, 'seed'),
  // 种子库
  E(14, -4, 24, -4, 'glass', -1), E(14, 8, 24, 8, 'glass', 1), E(24, -4, 24, 8, 'glass', 1),
];

export interface Ch4Gate { readonly open: boolean; setOpen(v: boolean): void }
export interface Ch4Shell {
  root: THREE.Group; water: THREE.Mesh[]; stairs: THREE.Group; world(x: number, y: number, z: number): THREE.Vector3;
  spawn: { pos: THREE.Vector3; yaw: number }; gates: Record<GateId, Ch4Gate>;
  stats: { regions: number; colliders: number; meshes: number };
  /** 花圃里的水面现在多高；setWater(高度, 立刻) */
  readonly waterY: number; setWater(y: number, now?: boolean): void;
  /** 楼梯被水冲断 */
  breakStairs(): void;
  update(dt: number, t: number): void; dispose(): void;
}

export function buildChapter4Shell(scene: THREE.Scene, ph: Physics): Ch4Shell {
  const root = new THREE.Group(); root.name = 'chapter4_shell'; root.position.copy(CH4_ORIGIN); scene.add(root);
  const geos: THREE.BufferGeometry[] = [], mats: THREE.Material[] = [], cols = new Set<RAPIER.Collider>();
  const world = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).add(CH4_ORIGIN);
  const mat = (c: number, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => { const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.95, ...extra }); mats.push(m); return m; };
  let meshes = 0;
  const add = (name: string, g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, shadow = false) => { geos.push(g); const o = new THREE.Mesh(g, m); o.name = 'ch4_' + name; o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = shadow; root.add(o); meshes++; return o; };
  const wall = (x: number, y: number, z: number, sx: number, sy: number, sz: number) => { const c = ph.box(world(x, y, z), { x: sx, y: sy, z: sz }); c.setCollisionGroups(NO_CAM); cols.add(c); return c; };

  // 只挡镜头的墙：花圃南边、东边的玻璃墙后面。人本来就走不到那里；镜头退到墙就停，不再钻到玻璃和藤叶外面去
  for (const [x, z, sx, sz] of [[9.6, 24.5, 9, 0.1], [-8.1, 24.5, 5.8, 0.1], [14.5, 16.2, 0.1, 15.6], [14.5, -6.6, 0.1, 4.8]]) cols.add(ph.box(world(x, 2.6, z), { x: sx, y: 6, z: sz }));
  for (const r of WALK) {
    const [x0, x1, z0, z1] = r.xz, h = r.y > 0 ? 0.4 : 1, o = add(r.id, new THREE.BoxGeometry(x1 - x0, h, z1 - z0), mat(r.color), (x0 + x1) / 2, r.y - h / 2, (z0 + z1) / 2, r.y > 0);
    cols.add(ph.box(world(o.position.x, o.position.y, o.position.z), { x: x1 - x0, y: h, z: z1 - z0 }));
  }
  // 楼梯底下的地：楼梯断了以后掉下来也踩得到
  { const [x0, x1, z0, z1] = STAIRS, o = add('under_stairs', new THREE.BoxGeometry(x1 - x0, 1, z1 - z0), mat(0x8f8a6c), (x0 + x1) / 2, -0.52, (z0 + z1) / 2); cols.add(ph.box(world(o.position.x, -0.52, o.position.z), { x: x1 - x0, y: 1, z: z1 - z0 })); }
  // 花坛、盆栽：靠边放，走不进去
  { const m = mat(0x7a9a5a); for (const [x0, x1, z0, z1] of PLANTERS) { add('planter', new THREE.BoxGeometry(x1 - x0, 0.5, z1 - z0), m, (x0 + x1) / 2, 0.25, (z0 + z1) / 2, true); wall((x0 + x1) / 2, 0.7, (z0 + z1) / 2, x1 - x0, 1.6, z1 - z0); }
    for (const [x, z] of POTS) { add('planter', new THREE.CylinderGeometry(0.4, 0.34, 0.9, 10), m, x, 0.45, z, true); wall(x, 0.7, z, 0.72, 1.6, 0.72); }
    for (const [x, z, w] of POTS_UP) { const d = Math.min(w, 0.95); add('planter', new THREE.BoxGeometry(w, 0.8, d), m, x, UP_Y + 0.4, z, true); wall(x, UP_Y + 0.7, z, w, 1.6, d); } }
  // 外面的草地：只看不走
  { const g = add('ground', new THREE.PlaneGeometry(260, 260), mat(0x86a066), 0, -0.55, 5); g.rotation.x = -Math.PI / 2; }

  // 楼梯：斜坡碰撞 + 看得见的台阶
  const run = S1 - S0, ang = Math.atan2(U, run), stairM = mat(0xa9784a), stairs = new THREE.Group(); stairs.name = 'ch4_stairs'; root.add(stairs);
  let ramp: RAPIER.Collider | null = ph.box(world((S0 + S1) / 2, U / 2 - 0.17, (S2 + S3) / 2), { x: S3 - S2, y: 0.3, z: Math.hypot(run, U) }, Math.PI / 2, ang); cols.add(ramp);
  { const g = new THREE.BoxGeometry(run / 10, 0.3, S3 - S2 - 0.1); geos.push(g); for (let i = 0; i < 10; i++) { const o = new THREE.Mesh(g, stairM); o.position.set(S1 - (i + 0.5) * (run / 10), (i + 0.5) * (U / 10) - 0.15, (S2 + S3) / 2); o.receiveShadow = o.castShadow = true; stairs.add(o); meshes++; } }

  const brickM = mat(0xa58a6c), glassM = mat(0xcfeaf0, { transparent: true, opacity: 0.16, depthWrite: false, roughness: 0.2, side: THREE.DoubleSide }), frameM = mat(0x6f8f86), railM = mat(0x8a5f38), hedgeM = mat(0x5d7f43), vineM = mat(0x4f7a38);
  const posts: [number, number, number][] = [];
  const ids: GateId[] = ['door', 'stairs', 'seed', 'spray', 'exit'];
  const parts = Object.fromEntries(ids.map((k) => [k, { meshes: [] as THREE.Object3D[], boxes: [] as number[][], cols: [] as (RAPIER.Collider | null)[] }])) as Record<GateId, { meshes: THREE.Object3D[]; boxes: number[][]; cols: (RAPIER.Collider | null)[] }>;
  EDGES.forEach((e, i) => {
    const alongX = e.a[1] === e.b[1], len = Math.abs(alongX ? e.b[0] - e.a[0] : e.b[1] - e.a[1]); if (len < 0.01) return;
    const mx = (e.a[0] + e.b[0]) / 2, mz = (e.a[1] + e.b[1]) / 2, own: THREE.Object3D[] = [];
    const vis = (y: number, h: number, w: number, m: THREE.Material) => { const off = e.side * w / 2; own.push(add(`edge_${i}`, new THREE.BoxGeometry(alongX ? len : w, h, alongX ? w : len), m, alongX ? mx : mx + off, e.y + y + h / 2, alongX ? mz + off : mz, h > 0.3 && m !== glassM)); };
    if (e.gate === 'spray') { /* 水枪喷出来的水由机器人那一段画 */ }
    else if (e.kind === 'glass') { vis(0, 0.45, 0.2, brickM); vis(0.45, 2.3, 0.06, glassM); vis(2.75, 0.12, 0.14, frameM); }
    else if (e.kind === 'rail') { vis(0.86, 0.1, 0.1, railM); vis(0.42, 0.07, 0.07, railM); if (!e.gate) { const n = Math.max(1, Math.round(len / 2)); for (let k = 0; k <= n; k++) { const u = k / n; posts.push([e.a[0] + (e.b[0] - e.a[0]) * u, e.y, e.a[1] + (e.b[1] - e.a[1]) * u]); } } }
    else vis(0, e.gate ? 2.75 : 1.3, e.gate ? 0.3 : 1.4, e.gate ? vineM : hedgeM);
    const h = 2.6, off = e.side * 0.1, tall = e.kind === 'glass' && (e.a[1] === S2 || e.a[1] === S3) && e.b[1] === e.a[1] ? 3.2 : 0; // 楼梯两边的墙要高到上层
    const box = [alongX ? mx : mx + off, e.y + (h + tall) / 2, alongX ? mz + off : mz, alongX ? len : 0.2, h + tall, alongX ? 0.2 : len], c = wall(box[0], box[1], box[2], box[3], box[4], box[5]);
    if (e.gate) { const p = parts[e.gate]; p.meshes.push(...own); p.boxes.push(box); p.cols.push(c); }
  });
  const postG = new THREE.BoxGeometry(0.1, 0.95, 0.1), postI = new THREE.InstancedMesh(postG, railM, posts.length), M = new THREE.Matrix4(); geos.push(postG); postI.name = 'ch4_posts'; postI.castShadow = true;
  posts.forEach(([x, y, z], i) => postI.setMatrixAt(i, M.makeTranslation(x, y + 0.475, z))); root.add(postI); meshes++;
  // 上层下面的柱子
  const legs: [number, number][] = []; for (let z = -22; z <= 28; z += 5) legs.push([-16.6, z], [z < 18 ? -14.3 : -11.4, z]); for (let x = -10; x <= 7; x += 5.5) legs.push([x, -12.4], [x, -23.6]);
  const legG = new THREE.BoxGeometry(0.3, U - 0.4, 0.3), legI = new THREE.InstancedMesh(legG, railM, legs.length); geos.push(legG); legI.name = 'ch4_legs'; legI.castShadow = true;
  legs.forEach(([x, z], i) => legI.setMatrixAt(i, M.makeTranslation(x, (U - 0.4) / 2, z))); root.add(legI); meshes++;

  const gates = {} as Record<GateId, Ch4Gate>;
  for (const id of ids) {
    const p = parts[id]; let open = false;
    gates[id] = { get open() { return open; }, setOpen(v) {
      if (v === open) return; open = v; for (const m of p.meshes) m.visible = !v;
      p.cols.forEach((c, i) => { if (v) { if (c) { ph.remove(c); cols.delete(c); } p.cols[i] = null; } else { const b = p.boxes[i]; p.cols[i] = wall(b[0], b[1], b[2], b[3], b[4], b[5]); } });
    } };
  }
  gates.stairs.setOpen(true);

  // 玻璃穹顶骨架：几道拱 + 两圈横梁
  { const arc = new THREE.TorusGeometry(29, 0.16, 5, 40, Math.PI); geos.push(arc); for (let k = 0; k < 6; k++) { const o = new THREE.Mesh(arc, frameM); o.name = 'ch4_dome'; o.position.set(1, 0, 3); o.scale.y = 0.55; o.rotation.y = ((k + 0.5) / 6) * Math.PI; root.add(o); meshes++; }
    for (const [r, y] of [[25.1, 8], [14.5, 13.8]]) { const o = add('ring', new THREE.TorusGeometry(r, 0.13, 5, 56), frameM, 1, y, 3); o.rotation.x = Math.PI / 2; } }
  // 疯长的植物：路外面的一圈
  const rnd = (i: number) => { const v = Math.sin(i * 127.1) * 43758.5453; return v - Math.floor(v); };
  const bushG = new THREE.ConeGeometry(0.9, 3.2, 6), bush = new THREE.InstancedMesh(bushG, mat(0x4c7d3f), 70); geos.push(bushG); bush.name = 'ch4_bush'; bush.castShadow = true;
  for (let i = 0; i < 70; i++) {
    const s = 0.6 + rnd(i) * 0.9; let x: number, z: number;
    if (i < 14) { x = -12.6 + rnd(i + 9) * 0.5; z = -8 + i * 1.9; } else if (i < 26) { x = -9 + (i - 14) * 1.9; z = -10.6; } else if (i < 40) { x = 15.5 + rnd(i) * 7; z = i % 2 ? 10 + rnd(i + 5) * 10 : -6 - rnd(i + 5) * 5; } else { const a = rnd(i + 70) * Math.PI * 2; x = 1 + Math.cos(a) * (32 + rnd(i) * 10); z = 3 + Math.sin(a) * (32 + rnd(i) * 10); if (Math.abs(x) < 14 && z > 20) x += 26 * Math.sign(x || 1); }
    bush.setMatrixAt(i, M.makeScale(s, s, s).setPosition(x, 1.6 * s - 0.5, z));
  }
  root.add(bush); meshes++;

  // 花圃里的水：半透明的一片，水位跟着玩法升降
  const waterM = mat(0x5fa9b8, { transparent: true, opacity: 0.55, roughness: 0.75, depthWrite: false });
  const w1 = add('water', new THREE.PlaneGeometry(25, 33), waterM, 1.5, 0, 7.5), w2 = add('water2', new THREE.PlaneGeometry(10, 12), waterM, 19, 0, 2); w1.rotation.x = w2.rotation.x = -Math.PI / 2;
  let wy = WATER[3], want = wy;

  let snap = -1;
  return {
    root, water: [w1, w2], stairs, world, gates, spawn: { pos: world(SPAWN[0], 0.05, SPAWN[1]), yaw: Math.PI },
    stats: { regions: WALK.length, colliders: cols.size, meshes },
    get waterY() { return wy; }, setWater(y, now = false) { want = y; if (now) wy = y; },
    breakStairs() { if (ramp) { ph.remove(ramp); cols.delete(ramp); ramp = null; } gates.stairs.setOpen(false); snap = 0; },
    update(dt, t) {
      wy += Math.max(-dt * 0.12, Math.min(dt * 0.12, want - wy)); const y = wy + Math.sin(t * 1.4) * 0.008; w1.position.y = w2.position.y = y; w1.visible = w2.visible = wy > -0.02;
      if (snap >= 0 && snap < 1) { snap = Math.min(1, snap + dt * 0.8); stairs.children.forEach((o, i) => { o.position.y = Math.max(-0.1 - i * 0.02, (i + 0.5) * (U / 10) - 0.15 - snap * snap * 4); o.rotation.z = snap * (i % 2 ? 0.5 : -0.35); }); }
    },
    dispose() { for (const c of cols) ph.remove(c); cols.clear(); scene.remove(root); postI.dispose(); legI.dispose(); bush.dispose(); for (const g of geos) g.dispose(); for (const m of mats) m.dispose(); },
  };
}
