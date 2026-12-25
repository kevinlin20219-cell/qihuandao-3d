// 第四章·种子温室的秘密：灰盒坐标（章节局部坐标，米，Y 向上；从南往北走 = z 变小）。整章平移到世界 X = CH4_ORIGIN.x。
// 依据：项目文档《第四章设计与任务单 v0.1》第 8 节。上层（高 3 米）和下层（高 0）在俯视图上互不重叠，所以距离都只算水平方向。只放数字，不放逻辑。
import * as THREE from 'three';
import type { CharId } from '../data/characters';

export const CH4_ORIGIN = new THREE.Vector3(9000, 0, 0);
export type Rect = [number, number, number, number]; // x0, x1, z0, z1
export type XZ = [number, number];
export const UP_Y = 3;

export const WALK: { id: string; xz: Rect; y: number; color: number }[] = [
  { id: 'A_yard', xz: [-10, 10, 36, 52.7], y: 0, color: 0x9a9a70 },
  { id: 'hall', xz: [-5, 5, 26, 36], y: 0, color: 0xb0a484 },
  { id: 'landing', xz: [-17, -11, 18, 30], y: UP_Y, color: 0xb98a5a },
  { id: 'west_bridge', xz: [-17, -14, -12, 18], y: UP_Y, color: 0xb98a5a },
  { id: 'north_deck', xz: [-17, 8, -24, -12], y: UP_Y, color: 0xb08456 },
  { id: 'garden', xz: [-11, 14, -9, 24], y: 0, color: 0x7f9a5c },
  { id: 'seed_room', xz: [14, 24, -4, 8], y: 0, color: 0xa89a78 },
  { id: 'outside', xz: [24.6, 30, -4, 8], y: 0, color: 0x8a9a68 },
  { id: 'exit_road', xz: [8, 18, -21, -15], y: UP_Y, color: 0xa99cc8 },
];
export const STAIRS: Rect = [-11, -5, 26.5, 29.5];
/** 这个位置的地面有多高 */
export function floorY(x: number, z: number): number {
  if (x > STAIRS[0] && x < STAIRS[1] && z > STAIRS[2] && z < STAIRS[3]) return ((STAIRS[1] - x) / (STAIRS[1] - STAIRS[0])) * UP_Y;
  for (const r of WALK) if (r.y > 0 && x > r.xz[0] - 0.5 && x < r.xz[1] + 0.5 && z > r.xz[2] - 0.5 && z < r.xz[3] + 0.5) return r.y;
  return 0;
}

export const UP: CharId[] = ['tangtuan', 'hanhan', 'jiaxun'], DOWN: CharId[] = ['beibei', 'oudi', 'jiashuo'];
export const SIX: CharId[] = [...UP, ...DOWN], OUT: CharId[] = ['paipai', 'youyou'];
export const SPAWN: XZ = [0, 45];
// 花坛和盆栽（tools/envart/ch4/plan4.py 照抄这两份：这边管碰撞，那边管模型）
export const PLANTERS: Rect[] = [[10.3, 13.7, 19.7, 23.7], [-1.6, 3.4, 22, 23.7], [-10.7, -9.2, 9.6, 16.4], [12.3, 13.7, 11.2, 17], [10.6, 13.7, -8.7, -6.2], [1, 7.6, -8.7, -7.3], [-10.7, -9.5, -8.7, -1]];
export const POTS: XZ[] = [[-6.7, 37.4], [6.7, 37.4], [4.35, 27.1], [4.4, 30.2], [4.35, 33.4], [-4.4, 34.8], [-4.35, 31.6], [-8.4, 38.2], [23.2, 6.9], [14.9, 6.9], [14.9, -3], [23.35, -1.2], [23.35, -.25]];
export const POTS_UP: [number, number, number][] = [[-13.4, -23.3, 2.4], [-16.1, -20.6, 1.3], [-16.2, -18.2, 1], [6.9, -23, .85], [-16.2, -23.1, .8], [6.6, -20.9, 1]]; // 北平台：x、z、宽
// 水面：开头 → 排水口捅开 → 第一轮阀 → 全排走
export const WATER = [0.28, 0.21, 0.12, -0.4];

// 门口
export const FLOWER0: XZ = [4, 39], DOOR: XZ = [0, 36], LATCH: [number, number, number] = [0, 3.2, 36.35];
export const DROP: XZ = [-6, 20];                                   // 下队被水冲到哪里
// 排水口和疏通刷
export const BED: Rect = [3.5, 9, 12.5, 17], BED_Y = 1.14;           // 花台底下只有 1.14 米高：甲溯（1.08 米）进得去，别人进不去
export const BED_IN: XZ = [6, 17.7], PILES: XZ[] = [[4.6, 15.8], [6.4, 13.8], [8.1, 15.4]], HEAD: XZ = [8.2, 13.4];
export const RACK: XZ = [-15.9, 12], GAP: XZ = [-14.5, 6], CATCH: XZ = [-10.3, 6], DRAIN: XZ = [9, 9.6];
// 实验一、水阀
export const TABLE1: XZ = [2, 8];
export const VALVE_U: XZ = [-16.3, -1], VALVE_U_ST: XZ = [-15.4, -1], GAUGE: XZ = [-16.5, -6];
export const VALVE_D: XZ = [9, 0.2], VALVE_D_ST: XZ[] = [[8.2, 1.2], [9.8, 1.2]], DIAL: XZ = [12.6, -2.2];
export const PONDS = ['高水塔', '门前水池', '地下水窖'];
// 种子库、苗床
export const SEED_DOOR: [number, number] = [0.5, 3.5];               // x=14 墙上的门，z 从几到几
export const TRAYS: XZ[] = [[17, -2.8], [19.5, -2.8], [22, -2.8]], ALIVE = 2, TABLE2: XZ = [20, 5.6];
export const NURSERY: XZ = [3, -1], SHADE: XZ = [-16.5, 1.9];
// 喷嚏花、北平台
export const FLOWERS: XZ[] = [[-7, -5], [-2, -6]], LAND: XZ = [-5, -14.2];
export const ROBOT: XZ = [-6, -20.4], BUTTON: [number, number, number] = [3.4, 7.2, -23.2], SPRAY_Z = -16.3;
export const HUM: XZ = [-9.8, -17.4], LID: XZ = [-4, -17.4], HATCH: XZ = [-5, -17.4], WINDOW: XZ = [-1.6, -17.4];
export const STONE: XZ = [5.5, -13.4], EXIT_X = 15.5;
// 机器人肚子里：单独一间，放在很远的地方，从侧面看，三个舱从左到右
export const BELLY: XZ = [600, 600], CABIN = 7.6, CABIN_L = 7.1, NICHE = [2.2, 4.4], DANGER: [number, number][] = [[0.65, 1.7], [2.7, 3.9]], PIPE_X = [5.2, 5.85, 6.5];
