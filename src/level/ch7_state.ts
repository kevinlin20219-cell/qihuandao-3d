// 第七章：存档结构、玩法分段的接口。每段玩法一个文件，都实现 Part，由 chapter7_play.ts 按阶段调用。
import type { CharId } from '../data/characters';
import type { IsleId, XZ } from './ch7_layout';
import type { Task } from '../ui2/ui2';

export type Ch7Stage = 'lead' | 'pit' | 'pairs' | 'isles' | 'fog' | 'walk' | 'plant' | 'ring' | 'pull' | 'done';
export const ORDER: Ch7Stage[] = ['lead', 'pit', 'pairs', 'isles', 'fog', 'walk', 'plant', 'ring', 'pull', 'done'];
export interface TestNote { guess: number | null; tried: number[]; concl: number | null; done: boolean }
export interface Ch7Save {
  v: 1; time: number; stage: Ch7Stage;
  given: boolean; leg: number;                         // 小苗还给佑佑了；点亮了几盏路灯（三盏）
  met: boolean; told: boolean; picked: IsleId[];      // 走到坑边；说过自己会什么；分好的路牌
  isle: IsleId; half: Record<IsleId, 0 | 1 | 2>;      // 现在在哪座岛；每座岛做到哪（1 = 前一半做完、东西送出去了，2 = 全做完）
  booked: boolean; vine: boolean; kfails: number; root: TestNote;         // 小温室
  up: boolean; rot: number[]; strand: TestNote; tight: number[];          // 雪地水车
  seen: boolean; heard: boolean; note: number; round: number;             // 樱花石琴
  drum: boolean; gate: number; dials: [number, number];                   // 齿轮小门
  fround: 0 | 1 | 2; sat: boolean;                    // 雾吹了几轮；派派坐下来了
  pstep: 0 | 1 | 2 | 3 | 4 | 5 | 6; soil: number;     // 种幼苗：0 数人 1 去接甲溯 2 一起回来 3 挖坑 4 放苗 5 一人一捧土 6 浇水
  slid: boolean; seats: number[]; asked: boolean; pulls: number; pfails: number;
  dawn: boolean; stone: boolean; photo: boolean; over: boolean; side: Side7Save;
}
/** 支线：天亮以后做的事。从头再玩也保留 */
export interface Side7Save {
  shards: number[]; /** 上次停在天上还是地面 */ sky: boolean;
  a: number; b: number; pours: number;                 // 量水：大壶、小壶里几勺；倒错过几次
  wheel: 0 | 1 | 2; wtry: number;                      // 水车：第几轮；重来过几次
  swept: boolean; turn: number; dug: number[];         // 石板扫开了；图转到哪；挖过哪几处
  cards: [number, number, number];                     // 三张纸片插在第几个卡口（-1 没插）
  lamp: boolean; up: boolean; eyes: number[]; pic: boolean; lit: boolean; // 投影灯；到过树顶；看过的望远孔；树顶合影；点过灯
}
export const FRESH_SIDE7 = (): Side7Save => ({ shards: [], sky: false, a: 0, b: 0, pours: 0, wheel: 0, wtry: 0, swept: false, turn: 1, dug: [], cards: [-1, -1, -1], lamp: false, up: false, eyes: [], pic: false, lit: false });
const note = (): TestNote => ({ guess: null, tried: [], concl: null, done: false });
export const FRESH7 = (): Ch7Save => ({ v: 1, time: 0, stage: 'lead', given: false, leg: 0, met: false, told: false, picked: [], isle: 'glass', half: { glass: 0, wheel: 0, cherry: 0, gear: 0 }, booked: false, vine: false, kfails: 0, root: note(), up: false, rot: [0, 1, 2, 2, 0, 0, 1, 3, 1], strand: note(), tight: [],
  seen: false, heard: false, note: 0, round: 0, drum: false, gate: 0, dials: [2, 4], fround: 0, sat: false, pstep: 0, soil: 0, slid: false, seats: [], asked: false, pulls: 0, pfails: 0, dawn: false, stone: false, photo: false, over: false, side: FRESH_SIDE7() });

/** 演出放到一半就关掉网页：存档会停在两段中间（事情做完了，还没切到下一段）。读档时直接接到下一段，免得没事可做 */
export function settle(s: Ch7Save, watered: (rot: number[]) => boolean): Ch7Save {
  s.side = Object.assign(FRESH_SIDE7(), s.side); // 旧存档没有支线这一格
  const h = s.half; if (h.wheel === 0 && watered(s.rot)) h.wheel = 1; if (h.cherry === 0 && s.note >= 4) h.cherry = 1; if (h.cherry === 1 && s.round >= 3) h.cherry = 2; if (h.gear === 1 && s.dials[0] === 0 && s.dials[1] === 1) h.gear = 2;
  if (s.stage === 'pairs' && s.picked.length >= 4) s.stage = 'isles'; if (s.stage === 'isles' && Object.values(h).every((v) => v === 2)) { s.stage = 'fog'; s.fround = 0; } if (s.stage === 'plant' && s.pstep === 5 && s.soil >= 8) s.pstep = 6; if (s.stage === 'ring' && s.seats.length >= 8) s.stage = 'pull'; if (s.stage === 'pull' && s.pulls >= 3) s.stage = 'done'; return s;
}

export type Step = 'l_walk' | 'l_look' | 'l_lamp' | 'l_wait' | 'l_out' | 'walk' | 'root0' | 'signs' | 'g_book' | 'g_pick' | 'g_kick' | 'g_test' | 'g_pour' | 'w_up' | 'w_push' | 'w_test' | 'w_tight' | 'w_haul' | 'c_see' | 'c_hear' | 'c_play' | 'c_look' | 'c_find' | 'r_drum' | 'r_go' | 'r_run' | 'r_lever' | 'r_hold' | 'r_in' | 'r_dial' | 'wait' | 'fin'
  | 'f_wheel' | 'f_cherry' | 'p_walk' | 'p_sit' | 'p_call' | 'y_count' | 'y_fetch' | 'y_back' | 'y_dig' | 'y_put' | 'y_soil' | 'y_water' | 's_slide' | 's_place' | 'u_ask' | 'u_pull' | 'd_stone' | 'd_photo' | 'd_free' | 'watch' | 'done'
  | 'v_find' | 'v_down' | 'v_arch' | 'v_water' | 'v_pull1' | 'v_pull2' | 'v_sweep' | 'v_map' | 'v_dig' | 'v_shade' | 'v_eye' | 'v_pic' | 'v_light' | 'v_top';

/** 一段玩法。e/q/f 返回 true 表示「这个键我处理了」 */
export interface Part {
  stages: Ch7Stage[];
  /** 读档或刚进章节时，把这一段的东西摆成存档里的样子 */
  restore(): void;
  /** 每帧都调（道具动画），不管现在是不是这一段 */
  anim(dt: number, t: number): void;
  /** 只在自己的阶段（四座岛：只在自己那座岛）调 */
  update(dt: number, t: number): void;
  /** 人物动作算好以后再调：坐下、蹲下、手里拿东西 */
  late?(): void;
  e?(): boolean; q?(): boolean; f?(): boolean; key?(): boolean;
  step(): Step; target(st: Step): XZ | null; task(st: Step): Task;
  /** 现在按 F 就有用 */
  fNow?(): boolean;
  keys?(k: [string, string][]): void;
  /** 第三级提示时顺手做的事 */
  help?(st: Step): void;
  /** 演出或面板以外、也不许走动的时候 */
  locked?(): boolean;
  /** 走路快慢（派派在雾里走得慢） */
  pace?(): number;
  dispose?(): void;
}
export type Who = CharId;
