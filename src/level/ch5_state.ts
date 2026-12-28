// 第五章：存档结构、玩法分段的接口。每段玩法一个文件，都实现 Part，由 chapter5_play.ts 按阶段调用。
import type { CharId } from '../data/characters';
import type { XZ } from './ch5_layout';
import type { Task } from '../ui2/ui2';

export type Ch5Stage = 'arrive' | 'bells' | 'gate' | 'pipes' | 'play' | 'path1' | 'mirror' | 'path2' | 'drum' | 'path3' | 'chorus' | 'done';
export const ORDER: Ch5Stage[] = ['arrive', 'bells', 'gate', 'pipes', 'play', 'path1', 'mirror', 'path2', 'drum', 'path3', 'chorus', 'done'];
export type PipeId = 'leaf' | 'moon' | 'star';
export interface TestNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export interface Ch5Save {
  v: 1; time: number; stage: Ch5Stage;
  woke: boolean;                                    // 见过第一只小兽被吵醒，四个人出发了
  bells: number;                                    // 敲响了几只风铃（按顺序）
  words: number;                                    // 羊皮书补好了几个洞
  pipes: PipeId[]; lfails: number; mfails: number; moss: boolean; pitch: TestNote; // 打开的音管；叶管、月管失败几次；苔藓小路；实验一
  bars: number;                                     // 石琴弹对了几句
  roads: number;                                    // 固定了几段路
  spied: boolean; shards: number[]; mirror: 0 | 1 | 2; lantern: boolean; // 派派看见反光；捡到的镜片；镜子拼好、转对；灯笼盖踢开
  skin: TestNote; calm: boolean;                    // 实验二；大鼓肚兽安静了
  root: boolean; voices: CharId[]; cfails: number; sung: boolean; stone: boolean;
  side: Side5Save;
}
/** 支线（ch5_side.ts）：碎片、音符石（找到、摆好、走到第几块、唱过）、叶笛、自由弹弹完的曲子、说过的话 */
export interface Side5Save { shards: number[]; notes: number[]; laid: boolean; step: number; sang: boolean; flute: boolean; songs: number[]; seen: string[] }
export const FRESH_SIDE5 = (): Side5Save => ({ shards: [], notes: [], laid: false, step: 0, sang: false, flute: false, songs: [], seen: [] });
/** 七块音符石的音，从低到高；「森林之歌」用到的六个音，加一个高音收尾 */
export const FOREST7 = [329.63, 349.23, 440, 493.88, 523.25, 659.25, 880];
const note = (): TestNote => ({ guess: null, tried: [], concl: null, done: false });
export const FRESH5 = (): Ch5Save => ({ v: 1, time: 0, stage: 'arrive', woke: false, bells: 0, words: 0, pipes: [], lfails: 0, mfails: 0, moss: false, pitch: note(), bars: 0, roads: 0,
  spied: false, shards: [], mirror: 0, lantern: false, skin: note(), calm: false, root: false, voices: [], cfails: 0, sung: false, stone: false, side: FRESH_SIDE5() });

export type Step = 'walk' | 'quiet' | 'bell' | 'read' | 'knock' | 'trees' | 'drum' | 'beat' | 'sneak' | 'moon' | 'pitch' | 'hang' | 'sit' | 'play' | 'road' | 'back' | 'spy' | 'shards' | 'fix' | 'turn' | 'lantern'
  | 'skin' | 'hug' | 'root' | 'voice' | 'count' | 'stone' | 'exit' | 'watch' | 'done';

/** 一段玩法。e/q/f 返回 true 表示「这个键我处理了」 */
export interface Part {
  stages: Ch5Stage[];
  /** 读档或刚进章节时，把这一段的东西摆成存档里的样子 */
  restore(): void;
  /** 每帧都调（道具动画），不管现在是不是这一段 */
  anim(dt: number, t: number): void;
  /** 只在自己的阶段调 */
  update(dt: number, t: number): void;
  e?(): boolean; q?(): boolean; f?(): boolean;
  step(): Step; target(st: Step): XZ | null; task(st: Step): Task;
  /** 现在按 F 就有用（按键条上的 F 亮起来） */
  fNow?(): boolean;
  keys?(k: [string, string][]): void;
  /** 第三级提示时顺手做的事 */
  help?(st: Step): void;
  /** 演出或面板以外、也不许走动的时候（坐着弹琴） */
  locked?(): boolean;
  dispose?(): void;
}
