// 第六章·云顶双锁水源站（雪山）：灰盒坐标（章节局部坐标，米，Y 向上；从南往北走 = z 变小）。整章平移到世界 X = CH6_ORIGIN.x。
// 依据：项目文档《第六章设计与任务单 v0.1》第 11 节。只放数字和「这里算哪一块」，不放玩法。
import * as THREE from 'three';
import type { CharId } from '../data/characters';

export const CH6_ORIGIN = new THREE.Vector3(-6000, 0, 0);
export type Rect = [number, number, number, number]; // x0, x1, z0, z1
export type XZ = [number, number];
export type RoomId = 'yard' | 'snow' | 'ramp1' | 'court' | 'terrace' | 'ramp2' | 'bridge' | 'gate' | 'pool';
export const Y1 = 1.2, Y2 = 3;

/** 能走的地方；y = 高度，坡道的高度由 floorY 算 */
export const RECTS: { id: RoomId; xz: Rect; y: number; color: number }[] = [
  { id: 'yard', xz: [-11, 11, 36, 50], y: 0, color: 0xeef3f8 },
  { id: 'snow', xz: [-16, 16, 16, 36], y: 0, color: 0xe9f0f7 },
  { id: 'ramp1', xz: [-2.5, 2.5, 11, 16], y: 0, color: 0xc9d6e2 },
  { id: 'court', xz: [-5.5, 5.5, 0, 11], y: Y1, color: 0xb9d4e6 },
  { id: 'terrace', xz: [-20, 20, -20, 0], y: Y1, color: 0xe9f0f7 },
  { id: 'ramp2', xz: [-2.5, 2.5, -25, -20], y: Y1, color: 0xc9d6e2 },
  { id: 'bridge', xz: [-2.6, 2.6, -57, -25], y: Y2, color: 0xb7a48c },
  { id: 'gate', xz: [-13, 13, -75, -57], y: Y2, color: 0xe4ecf4 },
  { id: 'pool', xz: [-9, 9, -82, -75], y: Y2, color: 0xd3e2ee },
];
/** 两块地方之间的口子（一条线段） */
export const LINKS: { a: RoomId; b: RoomId; p: XZ; q: XZ }[] = [
  { a: 'yard', b: 'snow', p: [-8, 36], q: [8, 36] }, { a: 'snow', b: 'ramp1', p: [-1.7, 16], q: [1.7, 16] }, { a: 'ramp1', b: 'court', p: [-1.7, 11], q: [1.7, 11] },
  { a: 'court', b: 'terrace', p: [1.7, 0], q: [2.7, 0] }, { a: 'terrace', b: 'ramp2', p: [-1.7, -20], q: [1.7, -20] }, { a: 'ramp2', b: 'bridge', p: [-1.7, -25], q: [1.7, -25] },
  { a: 'bridge', b: 'gate', p: [-1.7, -57], q: [1.7, -57] }, { a: 'gate', b: 'pool', p: [-1.8, -75], q: [1.8, -75] },
];
/** 这个位置属于哪几块（在口子上会同时属于两块） */
export function roomsAt(x: number, z: number, m = 0.3): RoomId[] { const L: RoomId[] = []; for (const r of RECTS) if (x > r.xz[0] - m && x < r.xz[1] + m && z > r.xz[2] - m && z < r.xz[3] + m) L.push(r.id); return L; }
/** 石水房旁边的台阶（通往上面窗）：[x0, x1, z0, z1, 高] */
export const STEPS: [number, number, number, number, number][] = [[6.5, 8, 23.5, 24.3, 0.3], [6.5, 8, 22.7, 23.5, 0.6], [6.5, 8.4, 21, 22.7, 0.9]];
export function floorY(x: number, z: number): number {
  for (const s of STEPS) if (x > s[0] && x < s[1] && z > s[2] && z < s[3]) return s[4];
  if (z > 11 && z < 16 && Math.abs(x) < 2.6) return ((16 - z) / 5) * Y1; if (z > -25 && z <= -20 && Math.abs(x) < 2.6) return Y1 + ((-20 - z) / 5) * (Y2 - Y1);
  if (z >= 16) return 0; if (z > -20) return z > 11 ? 0 : Y1; return Y2;
}

export const FOUR: CharId[] = ['tangtuan', 'paipai', 'jiaxun', 'jiashuo'], HOME: CharId[] = ['hanhan', 'youyou', 'beibei', 'oudi'];
export const ALL: CharId[] = [...FOUR, ...HOME];
// 木屋营地
export const SPAWN: XZ = [0, 48], CABIN: XZ = [-7, 42], BOOK: XZ = [-4.42, 41.3], BOOK_ST: XZ = [-3.4, 41.3], WHEEL: XZ = [8.5, 43], DEER: XZ = [5.8, 38.4];
export const HOME_AT: XZ[] = [[-2.8, 43], [-3.9, 44.9], [-1.6, 44.2], [-5, 45.6]];
// 雪地脚印：大圆坑一串、雪橇两道、驯鹿蹄印一串
export const PITS = { a: [-13, 34.5] as XZ, b: [0, 18] as XZ, n: 9 }, SLED_LINE = { a: [-15.4, 25] as XZ, b: [3.6, 34.3] as XZ }, HOOF = { a: [6, 26.6] as XZ, b: [-8, 21.6] as XZ };
export const CROSS: XZ[] = [[-8.3, 28.5], [-4, 23]];
// 裂水管、实验一、石水房和三扇窗、模子
export const PIPE: XZ = [6.4, 27.2], TABLE1: XZ = [3.4, 30.6], HOUSE: XZ = [10, 22], HOUSE_S = 3.2, HOUSE_H = 1.5;
export const WINS: XZ[] = [[10, 24.6], [12.6, 22], [7.6, 21.8]], MOULD: XZ = [3.2, 20.6], MOULD_ST: XZ = [3.2, 22.1];
export const SHED: XZ = [-10.5, 20.4], TABLE2: XZ = [-7.4, 24.6], VAT: XZ = [-10.2, 22.4];
// 风口广场：5×5，每格 2.2 米；第 0 行在南边
export const CELL = 2.2, cellAt = (i: number, j: number): XZ => [-5.5 + CELL * (i + 0.5), 11 - CELL * (j + 0.5)], cellOf = (x: number, z: number): [number, number] => [Math.floor((x + 5.5) / CELL), Math.floor((11 - z) / CELL)];
export const HANDLE: XZ = [3.9, 0.7], HANDLE2: XZ = [-4.5, 10], COURT_BACK: XZ = [0, 12.4];
// 三座塔：鹿、熊、狐狸
export const TOWERS: { id: 'deer' | 'bear' | 'fox'; at: XZ; st: XZ; page: XZ; who: CharId }[] = [
  { id: 'deer', at: [-15, -9], st: [-15, -6.9], page: [-12.9, -7.2], who: 'paipai' }, { id: 'bear', at: [4.5, -14.8], st: [4.5, -12.7], page: [2.3, -13], who: 'tangtuan' }, { id: 'fox', at: [15, -9], st: [15, -6.7], page: [12.6, -7.4], who: 'jiashuo' },
];
/** 狐狸塔、大门下锁的矮洞：只有 1.14 米高，甲溯（1.08 米）进得去 */
export const LOW_Y = 1.14, FOX_HOLE: Rect = [13.9, 16.1, -7.5, -5.7], LOCK_HOLE: Rect = [-8.6, -6.4, -75, -73];
export const CALL: XZ = [0, -5.5];
// 云桥：三堵石墙；风从哪边来（+1 = 往右吹，躲右边）
export const WALLS = [-32, -41, -50], WIND = [1, -1, 1], WALL_L = 3;
// 大门平台
export const GIANT: XZ = [0, -72.6], HANDS: XZ = [0, -69.8], BRACE: XZ = [2.7, -73.9], LOCK_U: XZ = [8.2, -74.6], LOCK_U_ST: XZ = [8.2, -73.4], LOCK_D: XZ = [-7.5, -74.3], LOCK_D_ST: XZ = [-7.5, -74], SEEP: XZ = [-3.6, -73.8];
export const EAR: XZ = [4.4, -73.6], SLED_STOP: XZ = [-9, -61], STONE: XZ = [10.5, -60.5], VIEW: XZ = [0, -80.5];
export const HOME_G: XZ[] = [[-2.4, -64.6], [-3.6, -65.4], [2.6, -65], [3.8, -65.8]];

// 雪橇路 [x, z, 高]
type P3 = [number, number, number];
export const SLED: P3[] = [[-10.5, 45.5, 0.05], [-19, 45, 0.1], [-25, 39, 0.4], [-26, 32, 1], [-32, 24, 2], [-34, 13, 3.1], [-33, 3, 4.1], [-27, -6, 5.2], [-26, -15, 6.1], [-30, -24, 7], [-35, -34, 6], [-31, -45, 4.8], [-22, -54, 3.4], [-9, -61, 3.05]];
export const FORK = [3, 6, 9];                                                        // 岔口一、岔口二、坡顶是第几个点
export const LOOP1: P3[] = [[-26, 32, 1], [-21.8, 25.6, 1.2], [-20.6, 18, 1.5], [-24, 13.6, 1.8], [-27.6, 18.6, 1.6], [-26, 32, 1]], DEAD2: P3[] = [[-33, 3, 4.1], [-38.5, -4, 4.7], [-40, -11, 5]];
export const SLED_W = 3.6;
