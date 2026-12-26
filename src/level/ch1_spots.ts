// 第一章新内容（12-26「加内容」）的坐标和存档字段。坐标都是世界坐标，落点用 tests/ch12_design_check.py 核对过。
// 第一章的阶段编号 0–7 不增不改：新进度放在存档的 x 里，旧存档没有它也照样读得进。
import type { QuizNote } from '../ui2/chapter_ui';

export type XZ = [number, number];
/** 桥头平地的高度 */
export const GY = 1.5;
/** 绞盘：松果卡在右边的铜圈和木架中间 */
export const WINCH: XZ = [-5, -46], CONE: [number, number, number] = [-4.27, 2.34, -46.52];
/** 配重架前面站人的地方、配重石装好以后的中心 */
export const RACK: XZ = [5, -45.7], SEAT: [number, number, number] = [5, 1.85, -46.9];
/** 实验的小木桌；圆木堆、方木堆 */
export const TABLE: XZ = [6.2, -38.5], ROUND: XZ = [-6.2, -35.4], SQUARE: XZ = [-3.9, -36.6];

// ---------- 滚木的路线：先往左，拐一个弯，再往架子里推 ----------
const X0 = 7.7, Z0 = -42.2, R = 0.75, XC = 5.75, L1 = X0 - XC, ARC = R * Math.PI / 2, L2 = 46.9 + Z0 - R; // L2：从弯出来到架子
export const TOTAL = L1 + ARC + L2, STONE0: XZ = [X0, Z0];
/** 每一段停在哪（米）：两段直的、一个弯、五段直的 */
export const STOPS = [0, L1 / 2, L1, L1 + ARC, ...[1, 2, 3, 4, 5].map((i) => L1 + ARC + L2 * i / 5)];
/** 第几段是拐弯（从 0 数） */
export const TURN = 2;
/** 路线上走了 s 米的地方：位置、朝向（和人物 yaw 同一种角度）；lat = 往左边偏几米，前面 / 后面超出去的按直线接 */
export function along(s: number, lat = 0): { x: number; z: number; yaw: number } {
  let x: number, z: number, hx: number, hz: number;
  if (s < L1) { x = X0 - s; z = Z0; hx = -1; hz = 0; }
  else if (s < L1 + ARC) { const a = (s - L1) / R; x = XC - R * Math.sin(a); z = Z0 - R + R * Math.cos(a); hx = -Math.cos(a); hz = -Math.sin(a); }
  else { x = XC - R; z = Z0 - R - (s - L1 - ARC); hx = 0; hz = -1; }
  return { x: x + hz * lat, z: z - hx * lat, yaw: Math.atan2(hx, hz) }; // 往左 = 面朝前进方向时的左手边
}

// ---------- 四处探索 ----------
/** 花田里的碎片 */
export const FLOWER: XZ = [-12.5, 6.0];
/** 望远镜（悬崖边的观景台）：镜筒朝外 */
export const SCOPE: XZ = [-26.1, -9.9], SCOPE_AT: XZ = [-25.2, -9.4];
/** 掉在地上的小小鸟、鸟窝、托举时站的地方 */
export const CHICK: XZ = [18.2, -5.5], NEST: [number, number, number] = [20.72, 2.22, -2.62], NEST_AT: XZ = [20.36, -2.98];
/** 笔记石（苔鹿身后，场景里早就摆着） */
export const NOTE: XZ = [-3.28, -90.1], NOTE_AT: XZ = [-2.8, -87.9];

/** 存在本章存档里的新进度 */
export interface X1Save {
  /** 0 没动过，1 看见松果了，2 取出来了 */ winch: 0 | 1 | 2;
  /** 0 没发现，1 知道推不动，2 实验做完了，3 圆木垫好了（正在滚），4 装回架子 */ weight: 0 | 1 | 2 | 3 | 4;
  /** 滚木走完几段 */ seg: number;
  test: QuizNote;
  /** 苔鹿让开了、笔记石读过了 */ deer: boolean; note: boolean;
  /** 松果还在手上 */ cone: boolean;
  /** 望远镜里找到的三样（0 人影 1 灯塔 2 玻璃屋）、底座推开了 */ scope: number[]; base: boolean;
  /** 0 小小鸟在地上，1 送回窝里了 */ nest: 0 | 1;
  /** 松鼠：0 没出来，1 盯着松果，2–4 正带路（第几站），5 到树洞了 */ sq: number;
  /** 说过一次就不再说的话 */ seen: string[];
}
export const FRESH_X1 = (): X1Save => ({ winch: 0, weight: 0, seg: 0, test: { guess: null, tried: [], concl: null, done: false }, deer: false, note: false, cone: false, scope: [], base: false, nest: 0, sq: 0, seen: [] });
/** 旧存档或缺字段的存档：补成完整的。stage = 主线阶段编号，已经升过桥的（≥5）算新主线做过了 */
export function fixX1(v: unknown, stage: number): X1Save {
  const f = FRESH_X1(), o = (v && typeof v === 'object' ? v : {}) as Partial<X1Save>, int = (x: unknown, lo: number, hi: number) => (typeof x === 'number' && Number.isFinite(x) ? Math.max(lo, Math.min(hi, Math.round(x))) : lo), list = (x: unknown, hi: number) => (Array.isArray(x) ? [...new Set(x.filter((n) => Number.isInteger(n) && n >= 0 && n <= hi))] as number[] : []);
  const t = (o.test && typeof o.test === 'object' ? o.test : f.test) as QuizNote, s: X1Save = { winch: int(o.winch, 0, 2) as X1Save['winch'], weight: int(o.weight, 0, 4) as X1Save['weight'], seg: int(o.seg, 0, 8), test: { guess: Number.isInteger(t.guess) ? t.guess : null, tried: list(t.tried, 2), concl: Number.isInteger(t.concl) ? t.concl : null, done: !!t.done }, deer: !!o.deer, note: !!o.note, cone: !!o.cone, scope: list(o.scope, 2), base: !!o.base, nest: int(o.nest, 0, 1) as 0 | 1, sq: int(o.sq, 0, 5), seen: Array.isArray(o.seen) ? o.seen.filter((k) => typeof k === 'string').slice(0, 60) : [] };
  if (stage >= 5) { s.winch = 2; s.weight = 4; }
  if (s.weight >= 3 && s.seg >= 8) s.weight = 4; if (s.weight < 3) s.seg = 0; if (stage < 6) s.deer = false;
  return s;
}

/** 单独存的一份：通关会清掉本章存档，碎片和望远镜里看到的东西不能跟着没了 */
export interface Keep { v: 1; shards: number[]; scope: number[]; test: QuizNote | null }
const KEEP = 'qhd3d_ch1_keep_v1';
export function readKeep(): Keep {
  try { const o = JSON.parse(localStorage.getItem(KEEP) ?? 'null'); if (o && o.v === 1) return { v: 1, shards: Array.isArray(o.shards) ? [...new Set(o.shards.filter((n: unknown) => Number.isInteger(n) && (n as number) >= 0 && (n as number) < 4))] as number[] : [], scope: Array.isArray(o.scope) ? o.scope.filter((n: unknown) => n === 0 || n === 1 || n === 2) : [], test: o.test && Array.isArray(o.test.tried) ? o.test : null }; } catch { /* 存不了就只记在这一次里 */ }
  return { v: 1, shards: [], scope: [], test: null };
}
export function writeKeep(k: Keep) { try { localStorage.setItem(KEEP, JSON.stringify(k)); } catch { /* 无痕窗口 */ } }
