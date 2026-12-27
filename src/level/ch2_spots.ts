// 第二章新内容（12-26「加内容」）的坐标和存档字段。坐标都是本章的局部坐标（整章再平移到 x+3000），落点用 tests/ch12_design_check.py 核对过。
// 第二章的阶段名和存档版本都不变：新进度放在存档的 x 里，旧存档没有它也照样读得进。
export type XZ = [number, number];
export type V3 = [number, number, number];

// ---------- 四根漂木：0 青苔木、1 红皮木、2 白桦木、3 大枯木（从上到下，只有这一种先后能拿光） ----------
export interface LogDef { name: string; pic: string; /** 系绳子的一头、另一头 */ a: V3; b: V3; r: number; /** 拿走以后躺在哪 */ toA: V3; toB: V3 }
export const LOGS: LogDef[] = [
  { name: '青苔木', pic: 'logm', a: [5.6, -.28, -32.6], b: [-4.6, .77, -28.4], r: .30, toA: [23, .30, -38.9], toB: [12, .30, -38.3] },
  { name: '红皮木', pic: 'logr', a: [-5.7, -.28, -29.6], b: [4.4, .66, -28.3], r: .27, toA: [-20.7, .28, -38.5], toB: [-10.6, .28, -39.2] },
  { name: '白桦木', pic: 'logb', a: [5.6, -.25, -29.8], b: [-4.4, .40, -25.3], r: .23, toA: [17.5, .24, -34.5], toB: [16.2, .24, -23.6] },
  { name: '大枯木', pic: 'logd', a: [-5.2, -.28, -25.9], b: [5.2, -.28, -26.3], r: .36, toA: [-4.95, -.22, -36.2], toB: [-4.35, -.22, -25.9] },
];
/** 谁压着谁：[上面的, 下面的, 交叉的地方] */
export const OVER: [number, number, XZ][] = [[0, 1, [-2.64, -29.21]], [1, 2, [2.74, -28.51]], [2, 3, [-2.87, -25.99]]];
/** 岸边的绳桩：第几根、站哪里、哪一岸 */
export const STAKES: { log: number; at: XZ; side: 'west' | 'east' }[] = [
  { log: 0, at: [7.0, -32.6], side: 'east' }, { log: 2, at: [7.0, -29.6], side: 'east' }, { log: 3, at: [7.0, -26.8], side: 'east' },
  { log: 1, at: [-7.0, -29.8], side: 'west' }, { log: 3, at: [-7.0, -27.0], side: 'west' }];
/** 派派在哪儿看、北北在哪儿摸、佑佑读的古碑 */
export const SEE: XZ = [-7.6, -28.4], FEEL: XZ = [7.2, -30.6], STELE: XZ = [10.5, -33];

// ---------- 上游的石钮、去瀑布的石头路 ----------
export const BTN_W: XZ = [-7, -38.2], BTN_E: XZ = [7, -38.2];
export const PATH: XZ[] = [[-5.3, -39.3], [-4.2, -40.7], [-3.2, -42.2], [-2.3, -43.8], [-1.4, -45.4], [-.6, -47.0], [.1, -48.6], [.8, -50.2], [1.4, -51.8], [1.9, -53.3], [2.35, -54.6]];
/** 瀑布洞口：站在石头路最后一块上按 E */
export const MOUTH: XZ = [2.35, -54.6];
/** 山洞是单独一间，放在很远的地方，黑一下屏切过去 */
export const CAVE: XZ = [-400, 0];
/** 三股水（山洞里的坐标）：滴水、细流、大水柱 */
export const FLOWS: XZ[] = [[-4.25, -1.45], [-4.05, 1.45], [4.15, -.35]];

// ---------- 碎片、笔记石 ----------
export const CHERRY: XZ = [20.2, -17.4], RING: XZ = [-17, -31], NOTE2: XZ = [37.4, 70.4];
/** 红皮木拖上岸以后，树洞那一头 */
export const RED: XZ = [-9.9, -38.9];

/** 存在本章存档里的新进度 */
export interface X2Save {
  /** 汤团试过撑闸门，知道上游卡住了 */ seen: boolean;
  /** 三条线索：派派看、北北摸、佑佑读 */ clue: number[];
  /** 拿走了几根漂木（0–4，按先后） */ got: number;
  /** 石钮按开了、瀑布拉开了 */ falls: boolean;
  /** 小水车放在哪股水下面：-1 还在地上 */ wheel: number; /** 山洞亮了 */ lit: boolean;
  /** 蘑菇圈下面：北北摸过了、汤团搬开了 */ felt: boolean; slab: boolean;
  /** 章末的笔记石读过了 */ note: boolean;
  /** 说过一次就不再说的话 */ said: string[];
}
export const FRESH_X2 = (): X2Save => ({ seen: false, clue: [0, 0, 0], got: 0, falls: false, wheel: -1, lit: false, felt: false, slab: false, note: false, said: [] });
/** 旧存档、缺字段的存档补成完整的。已经走过石头路第一段的（或更后面的阶段），算漂木已经拿光 */
export function fixX2(v: unknown, stage: string, segs: number): X2Save {
  const f = FRESH_X2(), o = (v && typeof v === 'object' ? v : {}) as Partial<X2Save>, num = (x: unknown, lo: number, hi: number, d: number) => (typeof x === 'number' && Number.isFinite(x) ? Math.max(lo, Math.min(hi, Math.round(x))) : d);
  const s: X2Save = { seen: !!o.seen, clue: [0, 1, 2].map((i) => (Array.isArray(o.clue) && o.clue[i] ? 1 : 0)), got: num(o.got, 0, 4, 0), falls: !!o.falls, wheel: num(o.wheel, -1, 2, -1), lit: !!o.lit, felt: !!o.felt, slab: !!o.slab, note: !!o.note, said: Array.isArray(o.said) ? o.said.filter((k) => typeof k === 'string').slice(0, 60) : f.said };
  if (stage !== 'tracks' && (stage !== 'spotted' || segs > 0)) { s.seen = true; s.clue = [1, 1, 1]; s.got = 4; }
  if (stage === 'tracks') { s.seen = false; s.clue = [0, 0, 0]; s.got = 0; } if (s.got > 0) s.seen = true; if (stage === 'done') s.note = true; if (s.lit) { s.falls = true; s.wheel = 2; }
  return s;
}

/** 单独存的一份：从头再玩时，拿过的碎片不会丢 */
export interface Keep2 { v: 1; shards: number[] }
const KEEP = 'qhd3d_ch2_keep_v1';
export function readKeep2(): Keep2 { try { const o = JSON.parse(localStorage.getItem(KEEP) ?? 'null'); if (o && o.v === 1 && Array.isArray(o.shards)) return { v: 1, shards: [...new Set(o.shards.filter((n: unknown) => Number.isInteger(n) && (n as number) >= 0 && (n as number) < 4))] as number[] }; } catch { /* 存不了就只记在这一次里 */ } return { v: 1, shards: [] }; }
export function writeKeep2(k: Keep2) { try { localStorage.setItem(KEEP, JSON.stringify(k)); } catch { /* 无痕窗口 */ } }
