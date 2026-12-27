// 第六章自己的小图、试玩用的跳段清单（样式都用 src/ui2，这里只画图形）。
import { addPic } from '../ui2/ui2';
import { FRESH6, type Ch6Save } from './ch6_state';
import type { Side6Save } from './ch6_side';
import { COURT, COURT2, LOCK } from './ch6_grid';
import { PIPES } from './ch6_windows';

let done = false;
export function addPics() {
  if (done) return; done = true; addPic({
    c6book: '<path d="M8 6h28a4 4 0 0 1 4 4v26H12a4 4 0 0 1-4-4z" fill="#2f6f96" stroke="#19334d" stroke-width="2" stroke-linejoin="round"/><path d="M12 36a4 4 0 0 1 0-6h28" fill="#fdf6e4" stroke="#19334d" stroke-width="2"/><circle cx="24" cy="17" r="6" fill="none" stroke="#ffd257" stroke-width="3"/><path d="M28.500 21.500l5 5" stroke="#ffd257" stroke-width="3.500" stroke-linecap="round"/>',
    c6view: '<rect x="6" y="6" width="36" height="32" rx="4" fill="#fdf6e4" stroke="#8a5a00" stroke-width="2"/><path d="M12 12h8v8h8v8h8v6H12z" fill="#2f87c0"/><path d="M12 20h24M12 28h24M20 12v22M28 12v22" stroke="#8fb0c8" stroke-width="1.200"/>',
    c6page: '<path d="M9 4h26l5 5v29H9z" fill="#fdf6e4" stroke="#8a5a00" stroke-width="2" stroke-linejoin="round"/><path d="M15 13h17M15 20h17" stroke="#7a5a32" stroke-width="3" stroke-linecap="round"/><ellipse cx="32" cy="30" rx="5" ry="6.500" fill="#b9a07a"/><path d="M29.500 30q2.500-4 5 0M30 33q2-3 4 0" stroke="#7a5a32" stroke-width="1.200" fill="none"/>',
    c6map: '<path d="M6 9l11-4 13 4 12-4v27l-12 4-13-4-11 4z" fill="#f3e3c0" stroke="#8a5a00" stroke-width="2" stroke-linejoin="round"/><path d="M12 28c6 0 5-9 11-9s5-8 13-8" fill="none" stroke="#2f87c0" stroke-width="3.500" stroke-linecap="round"/>',
    c6pipe: '<path d="M5 14h18v10h9v14H22V25H5z" fill="#d8caa6" stroke="#6b5a34" stroke-width="2" stroke-linejoin="round"/><path d="M10 18l4 2M18 17l3 3M26 28l3 3" stroke="#a5803c" stroke-width="2" stroke-linecap="round"/><path d="M36 30q6 6 2 9-5 1-5-3 0-3 3-6z" fill="#3f9ad4"/>',
    c6lock: '<path d="M8 20h14v16H8zM27 14h14v16H27z" fill="#ffd257" stroke="#8a5a00" stroke-width="2" stroke-linejoin="round"/><path d="M11 20v-5a4 4 0 0 1 8 0M30 14V9a4 4 0 0 1 8 0" fill="none" stroke="#59656e" stroke-width="3"/><circle cx="15" cy="27" r="2.500" fill="#8a5a00"/><circle cx="34" cy="21" r="2.500" fill="#8a5a00"/>',
  });
}

/** 从起点走到终点的一条安全路（跳段时当作「走过的格子」） */
const path = (g: typeof COURT) => { const k = [g.start]; for (let i = 0; i < 36; i++) { const n = g.next(k); if (n === null) break; k.push(n); } return k; };
/** 试玩用：每一段一份存档 */
export function jumpList(): [string, Ch6Save, Partial<Side6Save>?][] {
  const S = (o: Partial<Ch6Save>): Ch6Save => Object.assign(FRESH6(), o), freeze = { guess: 0, tried: [0, 1, 2], concl: 0, done: true }, saw = { guess: 2, tried: [0, 1, 2], concl: 0, done: true };
  const a: Partial<Ch6Save> = { met: true, book: true }, b: Partial<Ch6Save> = { ...a, cross: [0, 1] }, c: Partial<Ch6Save> = { ...b, clue: true, whyOk: true, freeze }, d: Partial<Ch6Save> = { ...c, frost: [0, 1, 2], round: 2, pipe: PIPES[1].slice() }, e: Partial<Ch6Save> = { ...d, saw, mended: true }, f: Partial<Ch6Save> = { ...e, cround: 1, known: path(COURT2), at: COURT2.goal }, g: Partial<Ch6Save> = { ...f, pages: [0, 1, 2], order: true, valves: 3 }, h: Partial<Ch6Save> = { ...g, wall: 3, rescued: true }, i: Partial<Ch6Save> = { ...h, fork: 3, asked: true }, j: Partial<Ch6Save> = { ...i, gsaw: ['hands', 'seep', 'ear'], braced: true }, k: Partial<Ch6Save> = { ...j, ball: true, wiped: true, line: path(LOCK), upper: true, dug: true, open: true };
  return [['开头：雪山上的红房子', S({})], ['雪地脚印', S({ ...a, stage: 'tracks' })], ['裂开的水管、实验一', S({ ...b, stage: 'crack' })], ['派派的三扇冰窗', S({ ...c, stage: 'windows' })], ['木屑冰、补水管', S({ ...d, stage: 'mend' })], ['风口广场第一轮', S({ ...e, stage: 'court' })], ['风口广场第二轮', S({ ...e, stage: 'court', cround: 1, known: [COURT2.start], at: COURT2.start })], ['三座塔', S({ ...f, stage: 'towers' })], ['风暴云桥', S({ ...g, stage: 'bridge' })],
    ['佑佑驾雪橇', S({ ...h, stage: 'sled' })], ['石巨人', S({ ...i, stage: 'giant' })], ['双锁石门', S({ ...j, stage: 'locks' })], ['水来了、结案', S({ ...k, stage: 'water' })],
    ['支线：小风车', S({ ...f, stage: 'towers' }), { shards: [0], seen: ['mill'] }], ['支线：倒挂的仓库', S({ ...g, stage: 'bridge' }), { shards: [0, 1], seen: ['mill'], toy: true, dug: [0] }], ['支线：夜里点灯', S({ ...k, stage: 'done', closed: true, thanked: true }), { shards: [0, 1, 2], seen: ['mill', 'store', 'room'], toy: true, dug: [0], pulled: ['tangtuan', 'paipai', 'jiaxun', 'jiashuo'], lift: true, room: 3 }]];
}
