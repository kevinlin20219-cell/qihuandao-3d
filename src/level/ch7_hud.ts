// 第七章自己的小图、试玩用的跳段清单（样式都用 src/ui2，这里只画图形）。
import { addPic } from '../ui2/ui2';
import { FRESH7, FRESH_SIDE7, type Ch7Save } from './ch7_state';
import type { CharId } from '../data/characters';

const O = 'stroke="#5a3d14" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"';
export const PICS: Record<string, string> = {
  c7rope: `<path d="M12 33c-6-6-4-16 5-18s17 3 15 11-13 9-16 3 4-10 9-6" fill="none" stroke="#b07a3c" stroke-width="4"/><path d="M30 14V6m0 0q8 0 8 6t-6 5" fill="none" stroke="#59656e" stroke-width="4" stroke-linecap="round"/>`,
  c7oar: `<path d="M8 35L30 13" stroke="#8a5526" stroke-width="5" stroke-linecap="round"/><path d="M28 16c-1-6 4-12 13-13 1 8-4 14-11 15z" fill="#c98f4e" ${O}/>`,
  c7badge: `<circle cx="24" cy="21" r="14" fill="#ffc838" ${O}/><path d="M18 27l9-9m1-5a5 5 0 1 0 3 6" fill="none" stroke="#5a3d14" stroke-width="3.500" stroke-linecap="round"/>`,
  c7stick: `<path d="M9 33L30 12M39 33L18 12" stroke="#b07a3c" stroke-width="4" stroke-linecap="round"/><circle cx="31" cy="10" r="5" fill="#e8512b" ${O}/><circle cx="17" cy="10" r="5" fill="#e8512b" ${O}/>`,
  c7bell: `<path d="M12 28c2-3 3-6 3-11a9 9 0 0 1 18 0c0 5 1 8 3 11z" fill="#f08ab4" ${O}/><circle cx="24" cy="32" r="3.500" fill="#ffc838" ${O}/><path d="M24 8V4" ${O}/>`,
  c7book: `<rect x="7" y="6" width="34" height="28" rx="4" fill="#fdf6e4" ${O}/><path d="M13 27l8-10 6 6 4-4 6 8" fill="none" stroke="#2f7a40" stroke-width="3" stroke-linejoin="round"/><circle cx="33" cy="13" r="3" fill="#ffc838"/>`,
  c7game: `<rect x="5" y="10" width="38" height="20" rx="7" fill="#4f7fa8" ${O}/><rect x="16" y="14" width="16" height="12" rx="2" fill="#dff3f8"/><path d="M8 20h5M10.500 17.500v5" stroke="#fdf6e4" stroke-width="2.500"/><circle cx="38" cy="20" r="2.500" fill="#ffc838"/>`,
  c7ball: `<circle cx="24" cy="20" r="14" fill="#fffdf5" ${O}/><path d="M24 14l6 4.500-2.300 7h-7.400L18 18.500z" fill="#2b2f35"/><path d="M24 14V6M30 18.500l7-3M27.700 25.500l4 6M20.300 25.500l-4 6M18 18.500l-7-3" stroke="#2b2f35" stroke-width="2"/>`,
  c7atlas: `<path d="M24 9c-5-4-12-4-18-2v26c6-2 13-2 18 2 5-4 12-4 18-2V7c-6-2-13-2-18 2z" fill="#fdf6e4" ${O}/><path d="M24 9v26" ${O}/><path d="M15 24c-4-5 0-10 0-10s4 5 0 10z" fill="#3c8d4c"/>`,
  c7fist: `<path d="M12 17q0-5 5-5h12q7 0 7 8v4q0 9-9 9h-6q-9 0-9-8z" fill="#f3c08f" ${O}/><path d="M18 12v8M24 12v8M30 13v7M12 22h10" ${O} fill="none"/>`,
  c7way: `<path d="M8 35c2-9 14-6 15-13S13 14 18 6" fill="none" stroke="#c98f4e" stroke-width="7" stroke-linecap="round"/><path d="M30 8h9v6h-9zM30 6v18" fill="#e8512b" ${O}/>`,
  c7glass: `<circle cx="20" cy="17" r="10" fill="#dff3f8" stroke="#8a5a00" stroke-width="4"/><path d="M28 25l10 10" stroke="#8a5a00" stroke-width="5" stroke-linecap="round"/>`,
  c7note: `<path d="M18 30V8l18-3v22" fill="none" stroke="#7a3d8c" stroke-width="4" stroke-linejoin="round"/><ellipse cx="13" cy="31" rx="6" ry="4.500" fill="#7a3d8c"/><ellipse cx="31" cy="28" rx="6" ry="4.500" fill="#7a3d8c"/>`,
  c7hole: `<path d="M4 35V19Q4 6 24 6t20 13v16z" fill="#a9a08c" ${O}/><path d="M16 35v-8q0-7 8-7t8 7v8z" fill="#3a2f28"/>`,
  c7drum: `<path d="M9 14v14c0 4 7 7 15 7s15-3 15-7V14" fill="#c8432f" ${O}/><ellipse cx="24" cy="14" rx="15" ry="6.500" fill="#fdf6e4" ${O}/><path d="M9 28l8-9 7 14 7-14 8 9" fill="none" stroke="#ffc838" stroke-width="2"/>`,
  c7photo: `<rect x="6" y="7" width="36" height="28" rx="2" fill="#fffdf5" ${O}/><path d="M10 11h28v17H10z" fill="#9fd0e4"/><circle cx="18" cy="21" r="4" fill="#e8512b"/><circle cx="27" cy="21" r="4" fill="#ffc838"/><path d="M12 28q12-7 24 0z" fill="#3c8d4c"/>`,
  c7hook: `<path d="M5 31c5 7 15 3 13-5s-12-6-11 1 12 7 19-3" fill="none" stroke="#b07a3c" stroke-width="4" stroke-linecap="round"/><path d="M26 24L36 8" stroke="#8a5526" stroke-width="4" stroke-linecap="round"/><path d="M36 9q-10-9-14 2M36 9q11 1 7 12M36 9V-0" fill="none" stroke="#4d6578" stroke-width="4" stroke-linecap="round"/><circle cx="36" cy="9" r="3.500" fill="#ffc838" ${O}/>`,
  c7flag: `<path d="M12 37V5" stroke="#8a5526" stroke-width="4" stroke-linecap="round"/><path d="M13 6h26l-7 8 7 8H13z" fill="#e8512b" ${O}/>`,
  c7boat: `<path d="M5 25h38l-7 11H12z" fill="#c98f4e" ${O}/><path d="M24 4v20" stroke="#8a5526" stroke-width="3"/><path d="M26 5q14 6 13 17H26z" fill="#fffdf5" ${O}/><path d="M22 9q-10 5-11 13h11z" fill="#9fd0e4" ${O}/>`,
  c7gear: `<g fill="#b98324" ${O}>${[0, 45, 90, 135].map((a) => `<rect x="20.500" y="3" width="7" height="34" rx="2" transform="rotate(${a} 24 20)"/>`).join('')}<circle cx="24" cy="20" r="12"/></g><circle cx="24" cy="20" r="5" fill="#fdf6e4" ${O}/>`,
  c7lamp: `<path d="M9 14h20v16H9z" fill="#d9a441" ${O}/><path d="M29 17l12-5v20l-12-5z" fill="#ffe08a" ${O}/><path d="M7 30h24v5H7z" fill="#8a5526" ${O}/><path d="M13 14q6-14 12 0" fill="none" stroke="#5a3d14" stroke-width="3"/><circle cx="19" cy="22" r="4" fill="#fffdf5" ${O}/>`,
  c7tree: `<path d="M21 36c1-6 1-10 0-15h6c-1 5-1 9 0 15z" fill="#8a5526" ${O}/><path d="M24 3c9 0 17 5 17 12s-8 10-17 10S7 22 7 15 15 3 24 3z" fill="#e0b53c" ${O}/>`,
};
/** 每个人一路用过的东西 */
export const ITEM: Record<CharId, [string, string]> = { tangtuan: ['c7rope', '钩绳'], youyou: ['c7oar', '船桨'], jiashuo: ['c7badge', '小小检修员徽章'], hanhan: ['c7stick', '鼓槌'], beibei: ['c7bell', '花铃'], paipai: ['c7book', '画本'], jiaxun: ['c7game', '掌机'], oudi: ['c7ball', '足球'] };
let done = false; export function addPics() { if (!done) { done = true; addPic(PICS); } }

/** 试玩用：每一段一份存档 */
export function jumpList(): [string, Ch7Save][] {
  const S = (o: Partial<Ch7Save>): Ch7Save => Object.assign(FRESH7(), o), T = { guess: 0, tried: [0, 1], concl: 0, done: true }, V = { guess: 2, tried: [0, 1, 2], concl: 0, done: true };
  const a: Partial<Ch7Save> = { given: true, leg: 3, met: true, told: true, picked: ['glass', 'wheel', 'cherry', 'gear'], stage: 'isles' }, half1 = { booked: true, vine: true, up: true, rot: [2, 1, 2, 0, 2, 0, 1, 0, 2], seen: true, heard: true, note: 4, drum: true, gate: 3 };
  const h = (g: 0 | 1 | 2, w: 0 | 1 | 2, c: 0 | 1 | 2, r: 0 | 1 | 2) => ({ half: { glass: g, wheel: w, cherry: c, gear: r } }), full: Partial<Ch7Save> = { ...a, ...half1, ...h(2, 2, 2, 2), root: T, strand: V, tight: [1, 4, 6], round: 3, dials: [0, 1] }, f2: Partial<Ch7Save> = { ...full, fround: 2 }, p: Partial<Ch7Save> = { ...f2, sat: true }, r: Partial<Ch7Save> = { ...p, pstep: 6, soil: 8 }, u: Partial<Ch7Save> = { ...r, slid: true, seats: [0, 1, 2, 3, 4, 5, 6, 7] };
  return [['开头：佑佑提灯带路', S({})], ['小路：第三个岔口（有风）', S({ given: true, leg: 2 })], ['大圆坑', S({ given: true, leg: 3, stage: 'pit' })], ['大家说说自己会什么', S({ given: true, leg: 3, met: true, stage: 'pairs' })], ['四座岛：全部从头', S(a)], ['小温室、雪地水车的后一半', S({ ...a, ...half1, ...h(1, 1, 0, 0), note: 0, seen: false, heard: false, drum: false, gate: 0 })], ['樱花石琴、齿轮小门的后一半', S({ ...full, isle: 'cherry', ...h(2, 2, 1, 1), round: 0, dials: [2, 4] })], ['雾醒了', S({ ...full, stage: 'fog', isle: 'gear' })], ['派派走进雾里', S({ ...f2, stage: 'walk' })], ['佑佑种幼苗', S({ ...p, stage: 'plant' })], ['滑下来、八叶环', S({ ...r, stage: 'ring' })], ['一起拉', S({ ...u, stage: 'pull' })], ['天亮、合影', S({ ...u, stage: 'done', asked: true, pulls: 3 })], ...((v: Partial<Ch7Save>): [string, Ch7Save][] => [['支线：四块碎片，在天上', S({ ...v, side: { ...FRESH_SIDE7(), sky: true } })], ['支线：有投影灯，去树顶', S({ ...v, side: { ...FRESH_SIDE7(), shards: [0, 1, 2, 3], wheel: 2, swept: true, turn: 0, cards: [1, 2, 3], lamp: true } })], ['支线：在树顶点灯', S({ ...v, side: { ...FRESH_SIDE7(), shards: [0, 1, 2, 3], wheel: 2, swept: true, turn: 0, cards: [1, 2, 3], lamp: true, up: true, eyes: [0, 1, 2, 3, 4, 5], pic: true } })]])({ ...u, stage: 'done', asked: true, pulls: 3, dawn: true, stone: true, photo: true, over: true })];
}
