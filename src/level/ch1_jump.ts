// 第一章试玩用的「跳段」（只在试玩页或网址带 ?jump 时出现，正式版没有）：写一份存档，刷新页面。
import { writeChapter } from '../runtime/chapter_save';
import { FRESH_X1, type X1Save } from './ch1_spots';

type At = [number, number, number, number];
const TEST = { guess: 2, tried: [0, 1, 2], concl: 1, done: true }, AT = 'qhd_ch1_at';
/** 名字、阶段、存档点、绳扣好了没有、新进度、站的地方 [x, 高, z, 朝向] */
const L: [string, number, string, boolean, Partial<X1Save>, At?][] = [
  ['桥头：三处机关都坏了', 4, 'bridgehead', false, {}],
  ['配重石：推石头、做实验', 4, 'bridgehead', true, { winch: 2 }, [4.4, 1.6, -40.4, -.9]],
  ['滚木接力', 4, 'bridgehead', true, { winch: 2, weight: 2, test: TEST }, [-4.6, 1.6, -33.4, 2.6]],
  ['滚木接力：要拐弯了', 4, 'bridgehead', true, { winch: 2, weight: 3, seg: 2, test: TEST }, [4.2, 1.6, -40.2, 2.4]],
  ['三处都好了，喊口令', 4, 'bridgehead', true, { winch: 2, weight: 4, seg: 8, test: TEST }],
  ['松鼠带路', 4, 'bridgehead', true, { winch: 2, cone: true, sq: 1 }, [-5, 1.6, -43.4, 3.6]],
  ['小小鸟和鸟窝', 4, 'bridgehead', true, { winch: 2, weight: 4, seg: 8, test: TEST }, [15.5, .2, -7.4, 1.2]],
  ['悬崖边的望远镜', 4, 'bridgehead', true, { winch: 2, weight: 4, seg: 8, test: TEST }, [-22.6, .2, -8, -1.9]],
  ['花田里的碎片', 4, 'bridgehead', true, { winch: 2, weight: 4, seg: 8, test: TEST }, [-6.5, .2, 1.4, -.9]],
  ['读苔鹿身后的石头', 6, 'far', true, { winch: 2, weight: 4, seg: 8, test: TEST, deer: true }, [0, 1.7, -82.5, 3.14]],
];
export const jumpNames = () => L.map((q) => q[0]);
export function jumpTo(i: number, noSave: () => void) {
  const [, stage, cp, rope, x, at] = L[i], done = ['iron_hook', 'vine_rope']; noSave();
  try { localStorage.removeItem('qhd3d_ch1_keep_v1'); if (at) sessionStorage.setItem(AT, JSON.stringify(at)); else sessionStorage.removeItem(AT); } catch { /* 存不了就从存档点开始 */ }
  writeChapter('ch1', { stage, cp, leaves: stage > 4 ? ['tangtuan', 'hanhan', 'paipai'] : ['tangtuan'], time: 300, falls: 0, gate: true, bag: rope ? [] : done, got: done, rope, x: { ...FRESH_X1(), ...x } }); location.reload();
}
/** 刷新以后站到哪；只用一次 */
export function jumpAt(): At | null { try { const s = sessionStorage.getItem(AT); sessionStorage.removeItem(AT); const a = JSON.parse(s ?? 'null'); return Array.isArray(a) && a.length === 4 && a.every((n) => typeof n === 'number') ? (a as At) : null; } catch { return null; } }
