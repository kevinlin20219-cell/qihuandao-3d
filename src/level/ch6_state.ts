// 第六章：存档结构、玩法分段的接口。每段玩法一个文件，都实现 Part，由 chapter6_play.ts 按阶段调用。
import type { CharId } from '../data/characters';
import type { XZ } from './ch6_layout';
import type { Task } from '../ui2/ui2';

export type Ch6Stage = 'arrive' | 'tracks' | 'crack' | 'windows' | 'mend' | 'court' | 'towers' | 'bridge' | 'sled' | 'giant' | 'locks' | 'water' | 'done';
export const ORDER: Ch6Stage[] = ['arrive', 'tracks', 'crack', 'windows', 'mend', 'court', 'towers', 'bridge', 'sled', 'giant', 'locks', 'water', 'done'];
export interface TestNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export type Cell3 = [number, number, number];
export interface Ch6Save {
  v: 1; time: number; stage: Ch6Stage;
  met: boolean; book: boolean;                      // 进过营地；拿到推理本
  cross: number[];                                  // 看清了哪几处脚印交叉
  clue: boolean; why: number[]; whyOk: boolean; freeze: TestNote; // 裂口的线索；试过哪几个原因；实验一
  frost: number[]; round: 0 | 1 | 2; pipe: Cell3[]; // 擦亮的冰窗；接好了几轮；现在接到一半的水管
  saw: TestNote; pour: number[]; mended: boolean;   // 实验二；倒过哪几条线；水管装好了
  cround: 0 | 1; at: number; known: number[]; flags: number[]; // 风口广场：第几轮、站在哪格、走过哪些、插了哪些旗（格号 = j*边长+i）
  pages: number[]; order: boolean; valves: number; vfails: number; // 三座塔
  wall: number; bfails: number; rescued: boolean;   // 云桥
  fork: 0 | 1 | 2 | 3; asked: boolean; forgot: number; // 雪橇走到哪：0 木屋 1 岔口一 2 岔口二 3 坡顶
  gsaw: string[]; gwhy: number[]; braced: boolean;  // 石巨人
  ball: boolean; wiped: boolean; line: number[]; upper: boolean; dug: boolean; lfails: number; open: boolean; // 双锁
  closed: boolean; thanked: boolean; stone: boolean;
}
const note = (): TestNote => ({ guess: null, tried: [], concl: null, done: false });
export const FRESH6 = (): Ch6Save => ({ v: 1, time: 0, stage: 'arrive', met: false, book: false, cross: [], clue: false, why: [], whyOk: false, freeze: note(), frost: [], round: 0, pipe: [], saw: note(), pour: [], mended: false,
  cround: 0, at: 2, known: [], flags: [], pages: [], order: false, valves: 0, vfails: 0, wall: 0, bfails: 0, rescued: false, fork: 0, asked: false, forgot: 0, gsaw: [], gwhy: [], braced: false,
  ball: false, wiped: false, line: [], upper: false, dug: false, lfails: 0, open: false, closed: false, thanked: false, stone: false });

export type Step = 'walk' | 'book' | 'go' | 'cross' | 'order' | 'spot' | 'why' | 'freeze' | 'frost' | 'mould' | 'build' | 'saw' | 'pour' | 'enter' | 'court' | 'court2' | 'handle' | 'pages' | 'plan' | 'call' | 'valve' | 'hide' | 'cross3' | 'save' | 'leave'
  | 'ask' | 'ride' | 'fork1' | 'fork2' | 'top' | 'slide' | 'near' | 'clues' | 'guess' | 'ball' | 'wipe' | 'line' | 'dig' | 'count' | 'case' | 'thank' | 'stone' | 'view' | 'watch' | 'done'
  // 支线（ch6_side.ts、ch6_store.ts、ch6_lamps.ts）
  | 'sMill' | 'sWind' | 'sVent' | 'sTry' | 'sPlan' | 'sPull' | 'sDown' | 'sRoom' | 'sDraw' | 'sCups' | 'sOut' | 'sLamp';

/** 一段玩法。e/q/f 返回 true 表示「这个键我处理了」 */
export interface Part {
  stages: Ch6Stage[];
  /** 读档或刚进章节时，把这一段的东西摆成存档里的样子 */
  restore(): void;
  /** 每帧都调（道具动画），不管现在是不是这一段 */
  anim(dt: number, t: number): void;
  /** 只在自己的阶段调 */
  update(dt: number, t: number): void;
  /** 人物动作算好以后再调：坐下、蹲下这类姿势 */
  late?(): void;
  e?(): boolean; q?(): boolean; f?(): boolean;
  /** 其他按键（岔口的 A / D、接水管的数字和退格）；返回 true = 处理了 */
  key?(): boolean;
  step(): Step; target(st: Step): XZ | null; task(st: Step): Task;
  /** 现在按 F 就有用（按键条上的 F 亮起来） */
  fNow?(): boolean;
  keys?(k: [string, string][]): void;
  /** 第三级提示时顺手做的事 */
  help?(st: Step): void;
  /** 演出或面板以外、也不许走动的时候（坐在雪橇上、在模子前接水管） */
  locked?(): boolean;
  /** 这一段的天色 */
  dispose?(): void;
}
export type Who = CharId;
