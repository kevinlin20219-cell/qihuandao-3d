// 第四章：存档结构、玩法分段的接口。各段（门口 / 排水 / 水阀 / 种子 / 喷嚏花 / 机器人）各写一个文件，都实现 Part，由 chapter4_play.ts 按阶段调用。
import type { CharId } from '../data/characters';
import type { XZ } from './ch4_layout';
import type { Task } from '../ui2/ui2';
import { FRESH_SIDE4, type Side4Save } from './ch4_side';

export type Ch4Stage = 'gate' | 'flood' | 'drain' | 'level' | 'valves' | 'seed' | 'plant' | 'flower' | 'robot' | 'sing' | 'done';
export const ORDER: Ch4Stage[] = ['gate', 'flood', 'drain', 'level', 'valves', 'seed', 'plant', 'flower', 'robot', 'sing', 'done'];
export interface TestNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export interface Ch4Save {
  v: 1; time: number; stage: Ch4Stage;
  demo: boolean;                                              // 看过足球被喷上天
  piles: number[]; head: boolean; pipe: 0 | 1 | 2 | 3; pokes: number; // 清掉的落叶、刷头、长铁管（0 还在架子上 1 上面拿着 2 挂在缺口 3 下面接住）、捅了几下
  level: TestNote; round: 0 | 1; pond: number; vfails: number; // 实验一、水阀转到第几轮、转盘指着哪里
  felt: number[]; sprout: TestNote; pot: boolean; bell: boolean; // 摸过的种子盘、实验二、选对花盆、拨过钟罩
  up: CharId[]; ffails: number;                                // 被花弹上去的人
  red: boolean; posted: boolean; cabins: number; rfails: number; stone: boolean; sung: boolean;
  side: Side4Save;                                            // 支线
}
const note = (): TestNote => ({ guess: null, tried: [], concl: null, done: false });
export const FRESH4 = (): Ch4Save => ({ v: 1, time: 0, stage: 'gate', demo: false, piles: [], head: false, pipe: 0, pokes: 0, level: note(), round: 0, pond: 1, vfails: 0,
  felt: [], sprout: note(), pot: false, bell: false, up: [], ffails: 0, red: false, posted: false, cabins: 0, rfails: 0, stone: false, sung: false, side: FRESH_SIDE4() });

export type Step = 'door' | 'sneeze' | 'hall' | 'leaves' | 'rack' | 'pass' | 'catch' | 'brush' | 'level' | 'man' | 'call' | 'gauge' | 'dial' | 'touch' | 'sprout'
  | 'pot' | 'bell' | 'shade' | 'idea' | 'ride' | 'tickle' | 'last' | 'button' | 'posts' | 'enter' | 'crawl' | 'pipe' | 'pull' | 'stone' | 'sing' | 'watch' | 'exit' | 'done';
export type Team = 'up' | 'down';

/** 一段玩法。e/q/f/g 返回 true 表示「这个键我处理了」 */
export interface Part {
  stages: Ch4Stage[];
  /** 读档或刚进章节时，把这一段的东西摆成存档里的样子 */
  restore(): void;
  /** 每帧都调（道具动画），不管现在是不是这一段 */
  anim(dt: number, t: number): void;
  /** 只在自己的阶段调 */
  update(dt: number, t: number): void;
  e?(): boolean; q?(): boolean; f?(): boolean; g?(): boolean;
  step(): Step; target(st: Step): XZ | null; task(st: Step): Task;
  /** 现在按 F 就有用（按键条上的 F 亮起来） */
  fNow?(): boolean;
  keys?(k: [string, string][]): void;
  /** 屏幕角落：另一队现在在干什么 */
  other?(t: Team): string | null;
  /** 第三级提示时顺手做的事 */
  help?(st: Step): void;
  dispose?(): void;
}
