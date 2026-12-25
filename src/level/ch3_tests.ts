// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：船怎样坐才稳（只比左右两边谁重）。实验二：灯怎样照得更远（灯和位置不变，只换灯后面的东西）。
import type { Ch3Play } from './chapter3_play';
import { CHARS, type CharId } from '../data/characters';
import { quiz } from '../ui2/chapter_ui';
import { avaUrl } from '../ui2/ui2';

/** 船尾看过去的小船模型：左右小人越重越往哪边歪 */
/** 一个木头小人：越重越高越宽，头是他的头像。y = 脚的高度 */
function doll(x: number, kg: number, n: string, foot = 70) { const id = (Object.keys(CHARS) as CharId[]).find((k) => CHARS[k].name === n)!, h = 8 + kg * 0.42, w = 9 + kg * 0.36, r = 12.5, y = foot - h - r + 3; return `<rect x="${x - w / 2}" y="${foot - h}" width="${w}" height="${h}" rx="6" fill="#c98a5a" stroke="#8a5526" stroke-width="1.500"/><circle cx="${x}" cy="${y}" r="${r + 1.6}" fill="#fffef8"/><svg x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" viewBox="0 0 40 40"><defs><clipPath id="hd40"><circle cx="20" cy="20" r="20"/></clipPath></defs><image href="${avaUrl(id)}" width="40" height="40" clip-path="url(#hd40)"/></svg>`; }
export function boatSvg(l: [string, number] | null, r: [string, number] | null, mid: string[], w = 250) {
  const d = (l?.[1] ?? 0) - (r?.[1] ?? 0), a = Math.max(-16, Math.min(16, -d * (Math.abs(d) <= 9 ? 0.25 : 0.75)));
  return `<svg viewBox="0 0 220 124" width="${w}"><rect x="0" y="86" width="220" height="38" rx="8" fill="#8fc7d2"/><g transform="rotate(${a} 110 84)"><path d="M24 70 H196 L172 98 H48Z" fill="#a87a48" stroke="#6a4a28" stroke-width="2"/>${mid.map((n, i) => doll(mid.length > 1 ? 92 + i * 36 : 110, 34, n)).join('')}${l ? doll(48, l[1], l[0]) : ''}${r ? doll(172, r[1], r[0]) : ''}<rect x="86" y="80" width="48" height="8" rx="4" fill="#eef7e0"/><circle cx="${110 - a * 1.2}" cy="84" r="4" fill="#4a9a5a"/></g></svg>`;
}
const LAY = [
  { t: '汤团坐左边，派派坐右边', l: ['汤团', 45], r: ['派派', 27], m: ['涵涵', '甲寻'], see: '船往左边歪了一大截！' },
  { t: '派派坐左边，汤团坐右边', l: ['派派', 27], r: ['汤团', 45], m: ['涵涵', '甲寻'], see: '这次往右边歪了一大截！' },
  { t: '汤团坐中间，涵涵和派派坐两边', l: ['涵涵', 35], r: ['派派', 27], m: ['汤团', '甲寻'], see: '船几乎是平的，稳稳的。' },
] as const;
export const balanceSvg = (i: number, w = 230) => { const L = LAY[i]; return boatSvg(L.l as unknown as [string, number], L.r as unknown as [string, number], [...L.m], w); };
export const BALANCE_GUESS = ['左边', '右边', '中间'], BALANCE_CONCL = ['两边差不多重，船就稳。最重的坐中间', '坐得越靠边，船越稳', '重的人坐哪里都一样'];
export const BALANCE_TRY = LAY.map((x) => x.t);

export const BACKS = ['什么都不放', '平镜子', '弯的反光碗'], BEAM_CONCL = ['灯后面放什么都一样远', '反光碗把光收成一束，照得最远', '镜子越平，照得越远'];
const BEAM_SEE = ['光往四处散开，只照到最近的木牌。', '光被挡回来一些，照到了中间的木牌。', '光收成一束，最远的木牌也亮了！'];
export function beamSvg(i: number, w = 300) {
  const n = [1, 2, 3][i], half = [34, 22, 7][i], len = [70, 130, 205][i];
  return `<svg viewBox="0 0 260 90" width="${w}"><rect width="260" height="90" rx="8" fill="#1c2f4c"/><path d="M34 45 L${34 + len} ${45 - half} V${45 + half}Z" fill="#ffe08a" opacity=".55"/>${i === 0 ? '<circle cx="34" cy="45" r="24" fill="#ffe08a" opacity=".3"/>' : i === 1 ? '<rect x="16" y="26" width="4" height="38" fill="#cfe6ee"/>' : '<path d="M30 22 Q8 45 30 68" fill="none" stroke="#cfe6ee" stroke-width="5"/>'}<circle cx="34" cy="45" r="7" fill="#fff4c0"/>${[95, 160, 228].map((x, k) => `<rect x="${x}" y="32" width="10" height="26" rx="2" fill="${k < n ? '#ffe9a0' : '#4a5a70'}"/><text x="${x + 5}" y="78" font-size="13" text-anchor="middle" fill="#dfe8f4">${['近', '中', '远'][k]}</text>`).join('')}</svg>`;
}

/** 猜之前看的图：四个小人从重到轻；一盏灯和三块还没亮的木牌 */
const balanceAsk = `<svg viewBox="0 0 220 66">${(['汤团', '涵涵', '甲寻', '派派'] as const).map((n, i) => doll(38 + i * 48, [45, 35, 31, 27][i], n, 62)).join('')}<path d="M8 63H212" stroke="#8a5526" stroke-width="3" stroke-linecap="round"/></svg>`;
const beamAsk = `<svg viewBox="0 0 260 76"><rect width="260" height="76" rx="8" fill="#1c2f4c"/><rect x="12" y="16" width="12" height="44" rx="4" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="4 4"/><circle cx="44" cy="38" r="9" fill="#ffd873"/>${[95, 160, 228].map((x, k) => `<rect x="${x}" y="22" width="10" height="26" rx="2" fill="#5b6d86"/><text x="${x + 5}" y="66" font-size="13" text-anchor="middle" fill="#dfe8f4">${['近', '中', '远'][k]}</text>`).join('')}</svg>`;
export function balanceTest(P: Ch3Play, done: () => void) {
  quiz(P, { note: P.s.balance, name: '小船模型', kind: 'water', ask: '汤团最重，派派最轻。汤团坐在哪里，船最稳？', pic: balanceAsk, guess: BALANCE_GUESS, lead: '一个一个试，看船往哪边歪。', tries: ['汤团坐左边', '汤团坐右边', '汤团坐中间'], svg: (i) => balanceSvg(i), see: LAY.map((x) => x.see), min: 2, enough: (t) => t.includes(2) && (t.includes(0) || t.includes(1)), more: '坐边上、坐中间，都试一次',
    compare: '哪一次船最平？汤团坐在哪里？', concl: BALANCE_CONCL, right: 0, wrong: { 1: '汤团坐到边上的时候，船往哪边歪？', 2: '汤团坐边上和坐中间，船一样平吗？' }, done });
}
export function beamTest(P: Ch3Play, onTry: (i: number) => void, done: () => void) {
  quiz(P, { note: P.s.beam, name: '让灯照得更远', kind: 'water', ask: '灯后面放什么，能照到最远的木牌？', pic: beamAsk, guess: BACKS, lead: '灯不动，只换灯后面的东西。', tries: BACKS, svg: (i) => beamSvg(i, 230), see: BEAM_SEE, min: 3, enough: () => true, more: '三种都试一次', compare: '哪一次，最远的木牌也亮了？', concl: BEAM_CONCL, right: 1, wrong: { 0: '看看木牌：每次亮的块数一样多吗？', 2: '平镜子照到了哪一块？反光碗呢？' }, onTry, done });
}
