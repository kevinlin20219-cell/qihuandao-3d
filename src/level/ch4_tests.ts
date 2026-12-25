// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：水往哪边流（只看水面高低，不看水多水少）。实验二：种子发芽要什么（四杯豆子一样、冷热一样，①③④ 和 ② 都只差一样东西）。
import type { Ch4Play } from './chapter4_play';
import { quiz } from '../ui2/chapter_ui';

// ---------- 实验一：细高管（宽 18）和大宽盆（宽 112）用软管连着；最后的水面按两边的宽窄算出来，画得和真的一样 ----------
const TW = 18, BW = 112, LV = [[92, 34], [22, 58], [48, 48]]; // 三次试验：[细管水面, 大盆水面]（离底的高度）
export const LEVEL_TRY = ['细管水面高', '大盆水面高', '两边一样高'];
export const LEVEL_GUESS = ['从细管流向大盆', '从大盆流向细管', '不流'];
export const LEVEL_CONCL = ['水从多的一边，流到少的一边', '水从高的一边，流到低的一边', '水总是往细管子里流'];
export function levelSvg(i: number, w = 250) {
  const [a, b] = LV[i], end = (a * TW + b * BW) / (TW + BW), Y = (h: number) => 116 - h, dash = (x: number, y: number, l: number) => `<path d="M${x} ${y} h${l}" stroke="#c8552a" stroke-width="2" stroke-dasharray="4 3"/>`;
  const arrow = i === 2 ? '<text x="108" y="149" font-size="15" text-anchor="middle" fill="#8a3a12">没有流动</text>' : `<path d="M${i === 0 ? '72 141 H128 m-9 -6 l9 6 l-9 6' : '128 141 H72 m9 -6 l-9 6 l9 6'}" fill="none" stroke="#c8552a" stroke-width="4"/>`;
  return `<svg viewBox="0 0 240 156" width="${w}"><rect x="40" y="${Y(end)}" width="${TW}" height="${end}" fill="#6fb6d6"/><rect x="112" y="${Y(end)}" width="${BW}" height="${end}" fill="#6fb6d6"/><path d="M49 116 V128 H168 V116" fill="none" stroke="#6fb6d6" stroke-width="7"/><path d="M40 12 V116 H${40 + TW} V12 M112 40 V116 H${112 + BW} V40" fill="none" stroke="#4a5a60" stroke-width="3"/>${dash(28, Y(a), TW + 24)}${dash(104, Y(b), BW + 16)}${arrow}<text x="16" y="${Math.max(12, Y(a) - 4)}" font-size="0">原来</text></svg>`;
}
const LEVEL_SEE = ['水从细管流进大盆，一样高就停了。', '水从大盆流进细管，一样高就停了。', '一点也没流。水面本来就一样高。'];

// ---------- 实验二 ----------
export const SPROUT_TRY = ['干土', '湿土', '湿土盖罩子', '泡在水底'];
export const SPROUT_GUESS = ['会发芽', '不会发芽'];
export const SPROUT_CONCL = ['水越多，发芽越快', '没有光，就不能发芽', '要有水，也要有空气。没有光也能发芽'];
const SPROUT_SEE = ['没有发芽。它没有喝到水。', '发芽了！长出了两片小叶子。', '发芽了！就是颜色有点黄。', '没有发芽。水底没有空气，它喘不过气。'];
export function sproutSvg(i: number, w = 230) {
  const soil = ['#c9a878', '#7a5636', '#7a5636', '#7a5636'][i], up = i === 1 || i === 2, leaf = i === 1 ? '#6fae4a' : '#d8cf6a';
  return `<svg viewBox="${i === 2 ? '34 22 132 92' : '19 22 122 92'}" width="${w}"><path d="M46 30 L54 108 H106 L114 30" fill="${i === 3 ? '#a9d4e2' : '#eef4f0'}" stroke="#4a5a60" stroke-width="3"/><path d="M${i === 3 ? '53 92 L54.2 107 H105.8 L107 92Z' : '50.5 72 L54.2 107 H105.8 L109.5 72Z'}" fill="${soil}"/>${i === 0 ? '<path d="M62 78 l8 10 l-5 9 M92 76 l-6 12 l8 8" stroke="#8a6a40" stroke-width="2" fill="none"/>' : ''}<ellipse cx="80" cy="${i === 3 ? 88 : 80}" rx="${i === 3 ? 11 : 8}" ry="${i === 3 ? 7 : 5.5}" fill="${i === 3 ? '#b9b48a' : '#8fae5a'}"/>${up ? `<path d="M80 78 C76 62 84 54 80 40 M80 84 q-4 8 2 14" stroke="${i === 1 ? '#cfe0a0' : '#eee6b0'}" stroke-width="4" fill="none"/><ellipse cx="70" cy="38" rx="11" ry="6" fill="${leaf}" transform="rotate(20 70 38)"/><ellipse cx="90" cy="38" rx="11" ry="6" fill="${leaf}" transform="rotate(-20 90 38)"/>` : ''}${i === 2 ? '<g transform="rotate(9 140 108)"><path d="M122 108V54a18 18 0 0 1 36 0v54z" fill="#2c3136" opacity=".9"/><path d="M130 60a10 10 0 0 1 7-10" stroke="#7a858d" stroke-width="4" fill="none" stroke-linecap="round"/><circle cx="140" cy="32" r="4.500" fill="none" stroke="#2c3136" stroke-width="3.500"/></g>' : ''}${i === 3 ? '<circle cx="70" cy="50" r="2.5" fill="#fff"/><circle cx="92" cy="42" r="2" fill="#fff"/>' : ''}</svg>`;
}

/** 猜之前看的图：夹子还夹着，水面是原来的样子 */
const levelAsk = `<svg viewBox="0 0 240 156"><rect x="40" y="${116 - LV[0][0]}" width="${TW}" height="${LV[0][0]}" fill="#6fb6d6"/><rect x="112" y="${116 - LV[0][1]}" width="${BW}" height="${LV[0][1]}" fill="#6fb6d6"/><path d="M49 116 V128 H168 V116" fill="none" stroke="#6fb6d6" stroke-width="7"/><path d="M40 12 V116 H${40 + TW} V12 M112 40 V116 H${112 + BW} V40" fill="none" stroke="#4a5a60" stroke-width="3"/><path d="M84 118v20" stroke="#cb3c18" stroke-width="9" stroke-linecap="round"/><text x="84" y="154" font-size="13" text-anchor="middle" fill="#14342a">夹子</text></svg>`;
const cupAsk = '<svg viewBox="0 0 260 124"><circle cx="34" cy="34" r="15" fill="#ffc838"/><path d="M34 8v6M34 54v6M8 34h6M54 34h6M16 16l4 4M48 48l4 4M16 52l4-4M48 20l4-4" stroke="#ffc838" stroke-width="4" stroke-linecap="round"/><path d="M134 120V58a44 44 0 0 1 88 0v62z" fill="#2c3136" opacity=".62" stroke="#14181b" stroke-width="4"/><circle cx="178" cy="8" r="5" fill="none" stroke="#14181b" stroke-width="4"/><path d="M154 60L160 114H196L202 60" fill="#eef4f0" stroke="#4a5a60" stroke-width="3"/><path d="M157 86L160 113H196L199 86Z" fill="#7a5636"/><ellipse cx="178" cy="96" rx="9" ry="6.500" fill="#b7c98a" stroke="#5f7a35" stroke-width="1.500"/><g stroke="#e39a00" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M66 40L118 56M109 47l10 9-13 4"/><path d="M62 58L116 82M108 72l9 10-13 2"/><path d="M50 72L114 108M107 97l8 11-13 0"/></g></svg>';
export const levelTest = (P: Ch4Play, onTry: (i: number) => void, done: () => void) => quiz(P, { note: P.s.level, name: '水往哪边流', kind: 'water', ask: '松开夹子，水往哪边流？', pic: levelAsk, guess: LEVEL_GUESS, tries: LEVEL_TRY, svg: (i) => levelSvg(i), see: LEVEL_SEE, lead: '松开夹子看一看。红虚线是原来的水面。', min: 3, enough: () => true, more: '三种都试一次', compare: '水往高的一边流，还是低的一边流？', foot: '红虚线是原来的水面。', concl: LEVEL_CONCL, right: 1, wrong: { 0: '第一次，细管里的水很少。水往哪边流了？', 2: '第一次，水是流进细管，还是流出来？' }, onTry, done });
export const sproutTest = (P: Ch4Play, onTry: (i: number) => void, done: () => void) => quiz(P, { note: P.s.sprout, name: '种子发芽要什么', ask: '一杯豆子盖着黑罩子，没有光。它会发芽吗？', pic: cupAsk, guess: SPROUT_GUESS, tries: SPROUT_TRY, svg: (i) => sproutSvg(i), see: SPROUT_SEE, lead: '拨一圈玻璃罩，就过了三天。打开看看。', min: 4, enough: () => true, more: '四杯都看一看', compare: '哪两杯发芽了？它们都有什么？', concl: SPROUT_CONCL, right: 2, wrong: { 0: '泡在水底的那一杯，发芽了吗？', 1: '盖黑罩子的那一杯，发芽了吗？' }, onTry, done });
