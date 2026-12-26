// 第三章·小助手与星光湖：灰盒坐标（章节局部坐标，米，Y 向上；从南往北走 = z 变小）。整章平移到世界 X = CH3_ORIGIN.x。
// 依据：项目文档《第三章设计与任务单 v0.1》第 8 节。只放数字，不放逻辑。
import * as THREE from 'three';
import type { CharId } from '../data/characters';

export const CH3_ORIGIN = new THREE.Vector3(6000, 0, 0);
export type Rect = [number, number, number, number]; // x0, x1, z0, z1
export type XZ = [number, number];
export const WATER_Y = -0.35;

export const WALK: { id: string; xz: Rect; color: number }[] = [
  { id: 'A_camp', xz: [-12, 12, 28, 44], color: 0x7f8a68 },
  { id: 'B_shore', xz: [-26, 26, 16, 28], color: 0x7a8468 },
  { id: 'C_islet', xz: [-25, -15, -18, -10], color: 0x848a6c },
  { id: 'P1', xz: [-21.5, -18.5, -2, 1], color: 0x8a6a48 },
  { id: 'rescue_pier', xz: [-21.5, -18.5, 9, 16], color: 0x8a6a48 },
  { id: 'boat_pier', xz: [12.5, 15.5, 10, 16], color: 0x8a6a48 },
  { id: 'E_isle', xz: [-6, 22, -64, -42], color: 0x7f8a72 },
  { id: 'star_road', xz: [4, 12, -76, -64], color: 0x5f78b0 },
];

export const SPAWN: XZ = [0, 40];
export const CAMPFIRE: XZ = [3, 41], KIT: XZ = [5, 39];
export const FIREFLIES: XZ[] = [[-8, 34], [8, 35], [-3, 30]];
/** 足球：从黑暗里滚来停在 BALL_STOP，看完纸条后沿这条路一段一段滚到欧弟脚边 */
export const BALL_ROAD: XZ[] = [[1, 33], [3, 26], [9, 23.5], [15, 22.5], [20.2, 21.2]];
export const OUDI: XZ = [21, 22];
export const PUMP: XZ = [-14, 18], PUMP_ST: XZ[] = [[-15.92, 18.05], [-12.08, 18.05]], PUMP_LID_Y = 2.6;
/** 浮叶路：x = -20，每段 4 片 */
export const LEAF_X = -20, LEAF_R = 0.8;
export const LEAF_Z: number[][] = [[-8.88, -6.96, -5.04, -3.12], [2.12, 4.04, 5.96, 7.88]];
export const CATCH: XZ[] = [[-18.75, -0.6], [-18.75, 9.9]];          // 两处止回扣
export const PLAT: XZ[] = [[-20, -11.2], [-20, -0.5], [-20, 9.8]];  // 湿脚后回到哪里：小岛边、中间平台、码头头上
export const BROTHERS: XZ[] = [[-20, -14], [-19, -14.8]];
export const BOARD: XZ = [-20.6, 10.8], HATCH: XZ = [-19.4, 10.8], LATCH_Z = 11.8;
// 小船
export const TABLE: XZ = [8, 19], BOAT_E: XZ = [14, 11];
export const ROUTE: XZ[] = [[14, 7.3], [18, 1], [10, -8], [0, -16], [4, -28], [8, -40.4]];
export const REED: Rect = [9, 17, -22, -12];
export const CLUMPS = [{ d: 23.1, u: 0.95 }, { d: 41.1, u: -0.95 }];   // 航线上的两丛芦苇：沿航线的距离、偏左(-) / 偏右(+)
export const FISH = [{ d: 14.1, circle: false }, { d: 32.1, circle: false }, { d: 35.6, circle: false }, { d: 47.6, circle: true }];
export type Seat = 'front' | 'back' | 'left' | 'right';
export const SEATS: Seat[] = ['front', 'back', 'left', 'right'];
export const CREW: CharId[] = ['tangtuan', 'hanhan', 'paipai', 'jiaxun'];
export const TILT_OK = 8;                                            // 左右差几公斤以内算稳
export const LANDING: XZ = [8, -44.5];
// 灯塔岛
export const TOWER: XZ = [8, -56], TOWER_R = 3, WINDOW: XZ = [8, -52.2];
export const BENCH: XZ = [14, -47];
export const LAMPS: XZ[] = [[-4, -55], [-3, -45], [3, -43.8]];
export const LAMP_ST: XZ[] = [[-2.9, -55], [-1.9, -45.4], [3.2, -45]]; // 守灯的人站哪里
export const LAMP_WHO: CharId[] = ['tangtuan', 'youyou', 'beibei'];
export const KICK_ST: XZ = [3, -52];
export const SPIRIT: XZ[] = [[-15.6, -55], [-10, -44], [-1, -34], [-6, -28]];
export const STONE: XZ = [11, -65.9], EXIT_Z = -73.5;
// 灯塔底座里的迷宫：单独一间，放在很远的地方（湖区的地形、树、水都够不着）
export const MAZE_AT: XZ = [600, 600], CELL = 1.1;
// ---------- 支线 ----------
/** 六盏小路灯：前四盏在湖岸，后两盏在灯塔岛 */
export const SLAMPS: XZ[] = [[-10.2, 32.2], [10.4, 37.4], [-24.4, 25.2], [24.0, 25.6], [20.0, -61.8], [-4.2, -62.0]];
/** 碎片：岸边灯笼旁；樱花树上 [x, z, 高, 落地 x, 落地 z] */
export const SHARD_1: XZ = [24.4, 19.0], SHARD_TREE = [-19.3, 28.9, 3.9, -18.6, 26.4] as const, WRECK: XZ = [-8.5, -22];
/** 甲寻的挑战：小旗子、八颗星星（最短路线约 92 米） */
export const FLAG: XZ = [-4.5, 25], STARS: XZ[] = [[-22, 20], [-16, 26], [-7, 18.6], [3, 26], [8.6, 32], [-5, 36.5], [3.4, 18.8], [20.5, 20]];
/** 过湖以后坐船来回：在灯塔岛哪里上船 */
export const FERRY_E: XZ = [9.6, -43.0];
