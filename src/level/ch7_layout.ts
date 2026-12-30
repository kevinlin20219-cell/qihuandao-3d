// 第七章·不同的本领，点亮奇幻岛：灰盒坐标（章节局部坐标，米，Y 向上；往前走 = z 变小）。整章平移到世界 X = CH7_ORIGIN.x。
// 依据：项目文档《第七章设计与任务单 v0.1》第 11 节。只放数字和「这里算哪一块」，不放玩法。
// 地面（大圆坑）和天上（平台、四座岛）分成两块，同一时间只显示一块；大树只有一棵，切换时搬过去。
import * as THREE from 'three';
import type { CharId } from '../data/characters';

export const CH7_ORIGIN = new THREE.Vector3(-9000, 0, 0);
export type XZ = [number, number];
export type Rect = [number, number, number, number]; // x0, x1, z0, z1
export type IsleId = 'glass' | 'wheel' | 'cherry' | 'gear';
export type RoomId = `t_${number}` | `e_${number}` | 'ground' | 'plat' | IsleId | 'b_glass' | 'b_wheel' | 'b_cherry' | 'b_gear' | 'cave' | 'den' | 'crown';

export const ISLES: IsleId[] = ['glass', 'wheel', 'cherry', 'gear'];
export const TEAM: Record<IsleId, CharId[]> = { glass: ['youyou', 'oudi'], wheel: ['tangtuan', 'jiaxun'], cherry: ['paipai', 'beibei'], gear: ['jiashuo', 'hanhan'] };
export const ISLE_NAME: Record<IsleId, string> = { glass: '小温室', wheel: '雪地水车', cherry: '樱花石琴', gear: '齿轮小门' };
export const ALL: CharId[] = ['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei', 'oudi', 'jiaxun', 'jiashuo'];

// ---- 天上 ----
export const TREE: XZ = [0, -30], DECK_R = 11, TRUNK_R = 3.2, ISLE_R = 7.5, BRIDGE_W = 2.2;
export const ISLE: Record<IsleId, XZ> = { glass: [-20, -12], wheel: [-20, -48], cherry: [20, -12], gear: [20, -48] };
const dir = (k: IsleId): XZ => { const c = ISLE[k], dx = c[0] - TREE[0], dz = c[1] - TREE[1], L = Math.hypot(dx, dz); return [dx / L, dz / L]; };
/** 桥的两头：p 在大树平台边，q 在小岛边；u = 从平台指向小岛 */
export const BRIDGE = Object.fromEntries(ISLES.map((k) => { const u = dir(k), c = ISLE[k]; return [k, { u, p: [TREE[0] + u[0] * DECK_R, TREE[1] + u[1] * DECK_R] as XZ, q: [c[0] - u[0] * ISLE_R, c[1] - u[1] * ISLE_R] as XZ }]; })) as Record<IsleId, { u: XZ; p: XZ; q: XZ }>;
/** 路牌：桥头旁边（站在平台上看，偏一点） */
export const SIGN = Object.fromEntries(ISLES.map((k) => { const u = dir(k), s = u[0] < 0 ? 1 : -1; return [k, [TREE[0] + u[0] * 9.3 + u[1] * 1.9 * s, TREE[1] + u[1] * 9.3 - u[0] * 1.9 * s] as XZ]; })) as Record<IsleId, XZ>;
export const BED: XZ = [0, -22.6], SIT: XZ = [0, -25.6], SLIDE: XZ = [3.9, -20.4], /** 弯树根旁的木牌 */ SLIDE_SIGN: XZ = [2.2, -19.9];
/** 八个人站在大树前面 */
export const FRONT: Record<CharId, XZ> = { hanhan: [0, -20.4], tangtuan: [-1.6, -20.9], paipai: [1.6, -20.9], jiaxun: [-3.2, -21.6], jiashuo: [-2.6, -20.2], youyou: [3, -21.4], beibei: [2.7, -20.1], oudi: [4.3, -21.9] };
/** 种幼苗时大家围着苗床站（甲溯不在，他在桥头） */
export const ROUND: Record<CharId, XZ> = { youyou: [0, -20.9], tangtuan: [-2.3, -23.4], hanhan: [-2.4, -22], paipai: [2.4, -22], beibei: [2.3, -23.4], oudi: [1.6, -20.8], jiaxun: [-1.6, -20.8], jiashuo: [0.8, -20.5] };
export const LATE: XZ = [BRIDGE.gear.p[0] - BRIDGE.gear.u[0] * 1.2, BRIDGE.gear.p[1] - BRIDGE.gear.u[1] * 1.2];

// 小温室
export const HOUSE: XZ = [-23.4, -14.6], RACK: XZ = [-20.6, -17.4], RACK_DX = [-1.6, 0, 1.6], KICK: XZ = [-18.6, -14.8], TEST1: XZ = [-16.6, -10.2], SPOUT: XZ = [-25.4, -10.4], POT: XZ = [-20.4, -7.6];
// 雪地水车
export const WHEEL: XZ = [-24.2, -50.4], SLAB: XZ = [-18.6, -51.2], SLAB_P = 1.6, SLAB_S = 0.86, TOWER: XZ = [-14.8, -49.2], TOWER_H = 1.4, TEST2: XZ = [-16.4, -45.2], STAKE: XZ = [-21, -42.6], ROPE: XZ = [-24.6, -46.6];
export const slab = (r: number, c: number): XZ => [SLAB[0] + (c - 1) * SLAB_P, SLAB[1] + (r - 1) * SLAB_P];
export const STRAND = Array.from({ length: 8 }, (_, i) => -26.1 + i * 0.42), STRAND_Z = -47.3;
// 樱花石琴
export const SAKURA: XZ = [24.2, -14.8], HARP: XZ = [17, -9.4], PULSE: XZ = [21.6, -7.4], PETAL: XZ = [20, -16.6], WATCH: XZ = [21.2, -11.6];
// 齿轮小门
export const HUT: XZ = [23.4, -51], DOOR: XZ = [21.2, -48.6], DRUM: XZ = [16.4, -46.6], LAMP: XZ = [20.4, -42.8], HORN: XZ = [15.6, -50.6];
/** 齿轮房和里面的小间：单独放在很远的地方，从侧面看 */
export const CAVE: Rect = [300, 317, -1.1, 1.1], COGS = [304, 308, 312], CELLS = [301.6, 306, 310, 314], LEVER: XZ = [315.8, 0], DEN: Rect = [330, 337, -1.4, 1.4], DIALS: XZ[] = [[332, -0.9], [335, -0.9]];

// ---- 地面 ----
/** 开头的林间小路：起点 → 岔口 → 路灯 → 岔口 → 路灯 → 岔口 → 路灯 → 大圆坑。at = 小空地的中心，r = 半径（用户 12-26 加：佑佑提灯带路） */
export const TRAIL: { at: XZ; r: number }[] = [{ at: [0, 152], r: 4 }, { at: [0, 140], r: 3.1 }, { at: [-9, 131], r: 3.3 }, { at: [8.5, 132.5], r: 2.4 }, { at: [-8, 119.5], r: 3.1 }, { at: [1.5, 111.5], r: 3.3 }, { at: [-16, 112.5], r: 2.4 }, { at: [3, 101], r: 3.8 }, { at: [-5, 93], r: 3.3 }, { at: [4.6, 89.8], r: 2.2 }, { at: [13, 96.4], r: 2.4 }];
export const ENTRY: XZ = [0, 84.1], TRAIL_W = 2.4;
/** 三段路，每段：从哪出发、岔口、路灯、死路 */
export const LEGS = [{ from: 0, fork: 1, lamp: 2, dead: [3] }, { from: 2, fork: 4, lamp: 5, dead: [6] }, { from: 5, fork: 7, lamp: 8, dead: [9, 10] }];
/** 小路：两块空地之间的一段（b = -1 是走出去到大圆坑） */
export const EDGES = ([[0, 1], [1, 2], [1, 3], [2, 4], [4, 5], [4, 6], [5, 7], [7, 8], [7, 9], [7, 10], [8, -1]] as [number, number][]).map(([a, b]) => { const A = TRAIL[a], B = b < 0 ? { at: ENTRY, r: 0 } : TRAIL[b], dx = B.at[0] - A.at[0], dz = B.at[1] - A.at[1], L = Math.hypot(dx, dz), u: XZ = [dx / L, dz / L]; return { a, b, u, p: [A.at[0] + u[0] * A.r, A.at[1] + u[1] * A.r] as XZ, q: [B.at[0] - u[0] * B.r, B.at[1] - u[1] * B.r] as XZ, len: L - A.r - B.r }; });
export const edge = (a: number, b: number) => EDGES.findIndex((e) => e.a === a && e.b === b);

export const GROUND: Rect = [-18, 18, 42, 84], PIT: XZ = [0, 62], PIT_R = 6, RING_R = 9.2;
export const SPAWN: XZ = [0, 81], CANAL: XZ = [-6, 79.5], STELE: XZ = [6.5, 76], ROOT: XZ = [0, 69.4], NOTE: XZ = [0, 51.2], CAMERA: XZ = [9.6, 46.6], PHOTO: XZ = [0, 46.5];
/** 八块叶子石座，和第几块是谁的 */
export const SEAT_OF: CharId[] = ['tangtuan', 'paipai', 'youyou', 'hanhan', 'jiashuo', 'jiaxun', 'beibei', 'oudi'];
const at = (i: number, r: number): XZ => { const a = ((22.5 + 45 * i) * Math.PI) / 180; return [PIT[0] + r * Math.sin(a), PIT[1] + r * Math.cos(a)]; };
export const SEATS: XZ[] = SEAT_OF.map((_, i) => at(i, RING_R)), SEAT_ST: XZ[] = SEAT_OF.map((_, i) => at(i, RING_R + 1.35)), HOLD_ST: XZ[] = SEAT_OF.map((_, i) => at(i, RING_R - 1.45));
/** 支线：树冠观景台，在地面那棵大树的顶上。on = 现在人在上面 */
export const CROWN: { at: XZ; y: number; r: number; on: boolean } = { at: [0, 62], y: 27.15, r: 3.4, on: false };
/** 大树离地多高：开头、放好东西以后、每拉一次以后 */
export const TREE_Y = [26, 10.5, 7, 3.5, 0];

const inR = (r: Rect, x: number, z: number, m: number) => x > r[0] - m && x < r[1] + m && z > r[2] - m && z < r[3] + m;
/** 这个位置属于哪几块（在口子上会同时属于两块） */
export function roomsAt(x: number, z: number, m = 0.3): RoomId[] {
  if (CROWN.on && Math.hypot(x - CROWN.at[0], z - CROWN.at[1]) < CROWN.r + 0.6 + m) return ['crown'];
  const L: RoomId[] = []; if (inR(GROUND, x, z, m) && Math.hypot(x - PIT[0], z - PIT[1]) > PIT_R - m) L.push('ground'); if (inR(CAVE, x, z, m)) L.push('cave'); if (inR(DEN, x, z, m)) L.push('den');
  if (z > 82 && x < 200) { TRAIL.forEach((n, i) => { if (Math.hypot(x - n.at[0], z - n.at[1]) < n.r + m) L.push(`t_${i}`); }); EDGES.forEach((e, i) => { const a = (x - e.p[0]) * e.u[0] + (z - e.p[1]) * e.u[1], b = Math.abs((x - e.p[0]) * e.u[1] - (z - e.p[1]) * e.u[0]); if (a > -0.6 - m && a < e.len + 0.6 + m && b < TRAIL_W / 2 + m) L.push(`e_${i}`); }); return L; }
  const d = Math.hypot(x - TREE[0], z - TREE[1]); if (d < DECK_R + m && d > TRUNK_R - m) L.push('plat');
  for (const k of ISLES) { if (Math.hypot(x - ISLE[k][0], z - ISLE[k][1]) < ISLE_R + m) L.push(k); const { u, p, q } = BRIDGE[k], a = (x - p[0]) * u[0] + (z - p[1]) * u[1], b = Math.abs((x - p[0]) * u[1] - (z - p[1]) * u[0]), len = Math.hypot(q[0] - p[0], q[1] - p[1]); if (a > -0.5 - m && a < len + 0.5 + m && b < BRIDGE_W / 2 + m) L.push(('b_' + k) as RoomId); }
  return L;
}
export function floorY(x: number, z: number) { return CROWN.on && Math.hypot(x - CROWN.at[0], z - CROWN.at[1]) < CROWN.r + 0.6 ? CROWN.y : Math.abs(x - TOWER[0]) < 0.62 && Math.abs(z - TOWER[1]) < 0.62 ? TOWER_H : 0; }
/** 两块地方之间的口子 */
export const LINKS: { a: RoomId; b: RoomId; at: XZ }[] = ISLES.flatMap((k) => [{ a: 'plat' as RoomId, b: ('b_' + k) as RoomId, at: BRIDGE[k].p }, { a: ('b_' + k) as RoomId, b: k as RoomId, at: BRIDGE[k].q }]).concat(EDGES.flatMap((e, i) => [{ a: `t_${e.a}` as RoomId, b: `e_${i}` as RoomId, at: e.p }, { a: `e_${i}` as RoomId, b: (e.b < 0 ? 'ground' : `t_${e.b}`) as RoomId, at: e.q }]));
/** 要绕着走的圆：大树干、大圆坑 */
export const ROUNDS: { room: RoomId; c: XZ; r: number }[] = [{ room: 'plat', c: TREE, r: TRUNK_R + 0.75 }, { room: 'ground', c: PIT, r: PIT_R + 1.1 }];
