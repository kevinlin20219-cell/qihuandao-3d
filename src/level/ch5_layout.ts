// 第五章·听见旋律的森林：灰盒坐标（章节局部坐标，米，Y 向上；从南往北走 = z 变小）。整章平移到世界 X = CH5_ORIGIN.x。
// 依据：项目文档《第五章设计与任务单 v0.1》第 9 节。只放数字和「这里算哪一块」，不放玩法。
import * as THREE from 'three';
import type { CharId } from '../data/characters';

export const CH5_ORIGIN = new THREE.Vector3(-3000, 0, 0);
export type Rect = [number, number, number, number]; // x0, x1, z0, z1
export type XZ = [number, number];
export type RoomId = 'path' | 'mist' | 'neck' | 'glade' | 'west' | 'east' | 'shore' | 'isle1' | 'isle2' | 'tree' | 'road0' | 'road1' | 'road2' | 'exit';

/** 方块形的可走区 */
export const RECTS: { id: RoomId; xz: Rect; color: number }[] = [
  { id: 'path', xz: [-6, 6, 34, 52], color: 0xcbb79a },
  { id: 'mist', xz: [-18, 18, 12, 34], color: 0x9aa896 },
  { id: 'neck', xz: [-2.5, 2.5, 8, 12], color: 0xb8a888 },
  { id: 'glade', xz: [-8, 8, -8, 8], color: 0xc4b592 },
  { id: 'west', xz: [-24, -8, -7, 7], color: 0xa3ab86 },
  { id: 'east', xz: [8, 24, -7, 7], color: 0xa3ab86 },
  { id: 'shore', xz: [-9, 9, -24, -8], color: 0xb3ae8c },
  { id: 'tree', xz: [-14, 14, -86, -62], color: 0xbcae93 },
];
export const ISLES: { id: RoomId; at: XZ; r: number }[] = [{ id: 'isle1', at: [10, -34], r: 3.5 }, { id: 'isle2', at: [-8, -46], r: 4.5 }];
export const LAKE: Rect = [-24, 24, -62, -24], WATER_Y = -0.28;

/** 三段花瓣路：从哪里到哪里（端点都压在岸上一点点） */
const seg = (a: XZ, ra: number, b: XZ, rb: number): { a: XZ; b: XZ } => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / d, (b[1] - a[1]) / d]; return { a: [a[0] + u[0] * ra, a[1] + u[1] * ra], b: [b[0] - u[0] * rb, b[1] - u[1] * rb] }; };
export const ROADS = [seg([3, -24], 0, ISLES[0].at, 3.5), seg(ISLES[0].at, 3.5, ISLES[1].at, 4.5), seg(ISLES[1].at, 4.5, [-2, -62], 0)];
export const ROAD_W = 2.1;
/** 走在第 k 段花瓣路上的位置：u = 0 起点 … 1 终点，off = 偏离中线多少米 */
export function onRoad(k: number, x: number, z: number) { const { a, b } = ROADS[k], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), u = ((x - a[0]) * dx + (z - a[1]) * dz) / (L * L), off = Math.abs((x - a[0]) * dz - (z - a[1]) * dx) / L; return { u, off, len: L }; }
/** 树枝桥：结尾从巨树岛往上走 */
export const EXIT = { a: [9.5, -82.4] as XZ, b: [20, -86.6] as XZ, up: 3.2 };

/** 两块地方之间的口子（一条线段）；road = 要等花瓣路或树根桥 */
export const LINKS: { a: RoomId; b: RoomId; p: XZ; q: XZ }[] = [
  { a: 'path', b: 'mist', p: [-5, 34], q: [5, 34] }, { a: 'mist', b: 'neck', p: [-1.6, 12], q: [1.6, 12] }, { a: 'neck', b: 'glade', p: [-1.6, 8], q: [1.6, 8] },
  { a: 'glade', b: 'west', p: [-8, -6], q: [-8, 6] }, { a: 'glade', b: 'east', p: [8, -6], q: [8, 6] }, { a: 'glade', b: 'shore', p: [-7, -8], q: [7, -8] },
  { a: 'shore', b: 'road0', p: ROADS[0].a, q: ROADS[0].a }, { a: 'road0', b: 'isle1', p: ROADS[0].b, q: ROADS[0].b }, { a: 'isle1', b: 'road1', p: ROADS[1].a, q: ROADS[1].a }, { a: 'road1', b: 'isle2', p: ROADS[1].b, q: ROADS[1].b },
  { a: 'isle2', b: 'road2', p: ROADS[2].a, q: ROADS[2].a }, { a: 'road2', b: 'tree', p: ROADS[2].b, q: ROADS[2].b },
];
/** 这个位置属于哪几块（在口子上会同时属于两块） */
export function roomsAt(x: number, z: number, m = 0.3): RoomId[] {
  const L: RoomId[] = []; for (const r of RECTS) if (x > r.xz[0] - m && x < r.xz[1] + m && z > r.xz[2] - m && z < r.xz[3] + m) L.push(r.id);
  for (const s of ISLES) if (Math.hypot(x - s.at[0], z - s.at[1]) < s.r + m) L.push(s.id);
  ROADS.forEach((_, k) => { const o = onRoad(k, x, z); if (o.u > -0.02 && o.u < 1.02 && o.off < ROAD_W / 2 + m) L.push(('road' + k) as RoomId); });
  return L;
}
export function floorY(x: number, z: number): number { const { a, b, up } = EXIT, dx = b[0] - a[0], dz = b[1] - a[1], u = ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz); return u > 0 && x > 9 && z < -80 ? Math.min(1, u) * up : 0; }

export const FOUR: CharId[] = ['beibei', 'hanhan', 'oudi', 'paipai'], TEA: CharId[] = ['tangtuan', 'youyou', 'jiaxun', 'jiashuo'];
export const ALL: CharId[] = [...FOUR, ...TEA];
export const SPAWN: XZ = [0, 50], HUT: XZ = [3.6, 39.5], TEA_AT: XZ[] = [[2, 42], [4, 42.3], [1.2, 40.2], [2.4, 38.2]];
// 小兽：第一只；围着叶管树的三只；月管树下的两只；小岛二上的大家伙
export const BEAST0: XZ = [-1.5, 35.6], BACK0: XZ = [0, 43.5];
export const BELLS: XZ[] = [[-8, 30], [9, 24], [-4, 16.5]], PECKER: XZ = [14, 28.5], BAMBOO: XZ = [-14, 20];
/** 雾林尽头的木门、门边放羊皮书的旧书架 */
export const DOOR: XZ = [0, 10], BOOK: XZ = [3.5, 13.1];
export const HARP: XZ = [0, -1], HARP_ST: XZ = [0, 0.3];
export const LEAF_TREE: XZ = [-20, 1], DRUM: XZ = [-11, -5], DRUM_ST: XZ = [-11.1, -3.7], STOP_W: XZ = [-9.5, 0.5], RING = 3.3;
export const BEASTS_W: XZ[] = [[-16.7, 1], [-21.7, -1.9], [-21.7, 3.9]], DANCE: XZ[] = [[-13.6, -4.6], [-13.2, -6], [-8.9, -5.9]];
export const MOSS: XZ[] = [[-12, 5.6], [-14, 5.9], [-16, 6], [-18, 5.9], [-19.7, 5.4], [-19.9, 3.9]];
export const MOON_TREE: XZ = [19, 1], KICK: XZ = [10.5, 0], BEASTS_E: XZ[] = [[17.6, 4], [20.6, -1.8]], MOON_LID: [number, number, number] = [18.1, 4.6, 1];
export const STAR_TREE: XZ = [-5, -17.5], TABLE1: XZ = [-1, -12.5];
export const LAMPS: XZ[] = [[4.6, -21.5], [12.55, -35.55], [-5.2, -44.2], [-4, -63.2]];
export const MIRROR: XZ = [8.2, -35], SHARDS: XZ[] = [[10.6, -36.7], [12.6, -34.4], [9.3, -31.6]];
export const TABLE2: XZ = [-10, -44], BIG: XZ = [-4.9, -47.9], HUG: XZ = [-6.15, -47.1];
export const BIGTREE: XZ = [0, -77], ROOTS: XZ[] = [[-6.2, -73.2], [0, -71.9], [6.2, -73.2]], LIVE_ROOT = 2;
/** 合奏的四个位置：鼓、石琴、左音管、右音管 */
export const DRUM2: XZ = [0, -70.4], HARP2: XZ = [3.6, -70.2], PIPE_L: XZ = [-7, -71.5], PIPE_R: XZ = [7.4, -71.6];
export const SEATS: Partial<Record<CharId, XZ>> = { hanhan: [0, -69.2], beibei: [3.6, -69], oudi: [-7, -70.4], paipai: [7.4, -70.5] };
export const SUIKIN: XZ = [-11.5, -65], MAT: XZ = [11, -64.7], STONE: XZ = [11.8, -74];
/** 要绕着走的大件：中心、半宽、半深（已经加上人的身位）。石琴两处、大鼓和小鼓 */
const BULK: [XZ, number, number][] = [[HARP, 1.36, 0.66], [HARP2, 1.36, 0.66], [DRUM, 1.16, 0.91], [DRUM2, 0.9, 0.8]];
/** 从 a 走到 b，正好被石琴或大鼓挡住时，先走到它的哪个角；没挡住就直接去 b */
export function skirt(a: XZ, b: XZ): XZ {
  for (const [c, hw, hd] of BULK) {
    const cut = (p: XZ, q: XZ) => { let t0 = 0, t1 = 1; for (const [o, d, h] of [[p[0] - c[0], q[0] - p[0], hw], [p[1] - c[1], q[1] - p[1], hd]]) { if (Math.abs(d) < 1e-6) { if (Math.abs(o) >= h) return false; continue; } const u = (-h - o) / d, v = (h - o) / d; t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v)); } return t1 - t0 > 1e-3; };
    if (!cut(a, b)) continue; const K: XZ[] = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => [c[0] + x * (hw + 0.06), c[1] + z * (hd + 0.06)]), len = (p: XZ, q: XZ) => Math.hypot(p[0] - q[0], p[1] - q[1]); let best = b, bd = 1e9;
    for (let i = 0; i < 4; i++) { if (cut(a, K[i]) && len(a, K[i]) > 0.15) continue; if (!cut(K[i], b)) { const d = len(a, K[i]) + len(K[i], b); if (d < bd) { bd = d; best = len(a, K[i]) > 0.15 ? K[i] : b; } } for (const j of [(i + 1) % 4, (i + 3) % 4]) if (!cut(K[j], b)) { const d = len(a, K[i]) + len(K[i], K[j]) + len(K[j], b); if (d < bd) { bd = d; best = len(a, K[i]) > 0.15 ? K[i] : K[j]; } } }
    return best;
  }
  return b;
}
