// 第三章：存档结构、玩法分段的接口。各段（萤火灯 / 浮叶 / 小船 / 迷宫 / 灯塔）各写一个文件，都实现 Part，由 chapter3_play.ts 按阶段调用。
import type * as THREE from 'three';
import type { CharId } from '../data/characters';
import type { Actor } from '../actor';
import type { Task } from '../ui2/ui2';
import type { Seat, XZ } from './ch3_layout';
import { FRESH_SIDE, type SideSave } from './ch3_side';

export type Ch3Stage = 'lantern' | 'meet' | 'leaf' | 'latch' | 'seat' | 'cross' | 'maze' | 'lamps' | 'spirit' | 'done';
export type Dir = 'L' | 'R' | 'U' | 'D';
export interface TestNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export interface Ch3Save {
  v: 1; time: number; stage: Ch3Stage; leaves: CharId[];
  kit: boolean; flies: number[]; note: boolean;            // 空瓶和网、捉到的萤火虫、看过足球上的纸条
  segs: number; fails: number; relaxed: boolean;           // 扣住了几段浮叶、本段湿脚次数、是否放宽
  sorry: boolean; balance: TestNote; seats: Partial<Record<Seat, CharId>>;
  arrows: (Dir | null)[]; gears: boolean[];                // 迷宫六个岔口的箭头、三处齿轮
  beam: TestNote; backs: boolean; order: boolean; lampFails: number; stone: boolean;
  side: SideSave;                                          // 支线
}
const note = (): TestNote => ({ guess: null, tried: [], concl: null, done: false });
export const FRESH3 = (): Ch3Save => ({ v: 1, time: 0, stage: 'lantern', leaves: [], kit: false, flies: [], note: false, segs: 0, fails: 0, relaxed: false,
  sorry: false, balance: note(), seats: {}, arrows: [null, null, null, null, null, null], gears: [false, false, false], beam: note(), backs: false, order: false, lampFails: 0, stone: false, side: FRESH_SIDE() });

export type Step = 'kit' | 'flies' | 'note' | 'follow' | 'lid' | 'pump' | 'eye' | 'leaves' | 'catch' | 'board' | 'latch' | 'dock' | 'balance' | 'seat' | 'row' | 'stop'
  | 'map' | 'crawl' | 'beam' | 'backs' | 'order' | 'relay' | 'watch' | 'exit' | 'done';

/** 一段玩法。返回 true 表示「这个键我处理了」 */
export interface Part {
  stages: Ch3Stage[];
  /** 每帧都调（道具动画），不管现在是不是这一段 */
  anim(dt: number, t: number): void;
  /** 只在自己的阶段调 */
  update(dt: number, t: number): void;
  /** 接管移动（划船）：返回 true 就不走平常的走路 */
  drive?(dt: number, t: number, locked: boolean): boolean;
  e?(): boolean; q?(): boolean; f?(): boolean; g?(): boolean;
  step(): Step; target(st: Step): XZ | null; task(st: Step): Task;
  keys?(k: [string, string][]): void;
  /** 掉进水里后回到哪里（局部坐标）；不管就返回 null */
  safe?(a: Actor): XZ | null;
  /** 脚低于这个高度就算湿了脚 */
  wetY?(a: Actor): number | null;
  /** 第三级提示时顺手做的事（例如直接画好箭头） */
  help?(st: Step): void;
  dispose?(): void;
}
export type V3 = THREE.Vector3;
