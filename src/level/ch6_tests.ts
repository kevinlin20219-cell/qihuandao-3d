// 两个小实验（先猜 → 试 → 比一比 → 说结论）。选错结论只是「再看一眼」，不扣分、不退进度。
// 实验一：水结冰会变大（三个一样的瓶子，只有水多少不同）。实验二：木屑冰（三根一样粗的冰条，只有木屑多少不同）。
// 实验二的依据：美国陆军 SR-60 报告，零下 15 度时掺 14% 木浆的冰抗断强度约 1100 psi，纯冰约 620 psi；石头数只是示意。
import type { Ch6Play } from './chapter6_play';
import { DEFS, quiz } from '../ui2/chapter_ui';

export const FREEZE_TRY = ['装满水', '装大半瓶', '空瓶子'], FREEZE_GUESS = ['装满水的', '装大半瓶的', '空瓶子'], FREEZE_CONCL = ['水结成冰会变大，把瓶子撑裂', '天太冷，瓶子自己会裂', '冰太重，把瓶子压裂了'];
const FREEZE_SEE = ['啪！瓶子裂开了，冰鼓了出来。', '冰面比原来高了一截，瓶子没裂。', '什么也没有发生。'];
const bottle = (x: number) => `M${x - 26} 132V62q0-14 14-20V24h24v18q14 6 14 20v70z`;
/** 一个瓶子冻过以后的样子 */
export function freezeSvg(i: number, w = 230) {
  const lv = [44, 68, 0][i];
  return `<svg viewBox="0 0 240 144" width="${w}">${DEFS}<path class="nf" d="${bottle(120)}" fill="#eef6fa"/>${lv ? `<path class="nf" d="M97 129V${lv + 18}q0-6 6-10V${lv}h34v${8}q6 4 6 10v${129 - lv - 18}z" fill="#bfe3f4"/><path class="nf" d="M104 118l12-22M124 112l14-24M108 88l10-14" stroke="#ffffff" stroke-width="4" stroke-linecap="round"/>` : ''}<path d="${bottle(120)}" fill="none" stroke="#5b7680" stroke-width="5" stroke-linejoin="round"/><rect x="105" y="14" width="30" height="13" rx="4" fill="#b98324"/>${i === 0 ? '<path d="M96 60l12 14-9 12 14 12-6 16" fill="none" stroke="#c0392b" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><path d="M142 50l-9 16 10 12-8 18" fill="none" stroke="#c0392b" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>' : ''}${i === 1 ? '<path d="M152 84h22" stroke="#c8552a" stroke-width="3" stroke-dasharray="5 4"/><path d="M164 82V72m-5 5l5-6 5 6" stroke="#c8552a" stroke-width="3" fill="none"/>' : ''}</svg>`;
}
const freezeAsk = `<svg viewBox="0 0 270 144">${DEFS}${[60, 96].map((lv, i) => `<path class="nf" d="M${27 + i * 90} 129V${lv - (i ? 0 : 18)}h${46}v${129 - lv + (i ? 0 : 18)}z" fill="url(#wtr)"/>`).join('')}${[50, 140, 230].map((x) => `<path d="${bottle(x)}" fill="none" stroke="#5b7680" stroke-width="5" stroke-linejoin="round"/><rect x="${x - 15}" y="14" width="30" height="13" rx="4" fill="#b98324"/>`).join('')}</svg>`;
export const freezeTest = (P: Ch6Play, onTry: (i: number) => void, done: () => void) => quiz(P, { note: P.s.freeze, name: '水结冰会怎样', kind: 'water', ask: '三个瓶子一样大，拿去冻一夜。哪个会裂？', pic: freezeAsk, guess: FREEZE_GUESS, tries: FREEZE_TRY, svg: (i) => freezeSvg(i), see: FREEZE_SEE, lead: '一个一个放到寒风口冻一冻。', min: 3, enough: () => true, more: '三个都冻一次', compare: '哪一个裂了？冰面有什么变化？', concl: FREEZE_CONCL, right: 0, wrong: { 1: '空瓶子也冻了一夜，它裂了吗？', 2: '大半瓶里也有冰，它裂了吗？' }, onTry, done });

export const SAW_TRY = ['清水冰', '加一点木屑', '加很多木屑'], SAW_GUESS = ['清水冰', '加一点木屑的', '加很多木屑的'], SAW_CONCL = ['冰里掺了细木屑，就不容易断', '不管掺什么，冰都一样容易断', '加一点点就够，多加没有用'], SAW_N = [5, 7, 9];
const SAW_SEE = ['挂到第 5 块石头，咔，断了。', '挂到第 7 块石头，才断。', '挂到第 9 块石头，才断。'];
/** 一根冰条架在两头，中间挂石头 */
export function sawSvg(i: number, w = 230) {
  const n = SAW_N[i], dots = [0, 16, 46][i];
  return `<svg viewBox="0 0 240 144" width="${w}">${DEFS}<path d="M34 46v92M206 46v92" stroke="#8a6446" stroke-width="11" stroke-linecap="round"/><rect x="24" y="22" width="192" height="24" rx="7" fill="#cfeaf6" stroke="#5a9cc0" stroke-width="3"/>${Array.from({ length: dots }, (_, k) => `<path class="nf" d="M${32 + ((k * 47) % 174)} ${28 + ((k * 13) % 14)}l5 2" stroke="#b07a3c" stroke-width="2.500" stroke-linecap="round"/>`).join('')}<path d="M120 46v16" stroke="#7a5a40" stroke-width="4"/>${Array.from({ length: n }, (_, k) => `<rect x="${94 + (k % 3) * 18}" y="${64 + Math.floor(k / 3) * 21}" width="17" height="19" rx="5" fill="${k % 2 ? '#8b97a1' : '#76828c'}"/>`).join('')}<path d="M116 20l8 13-7 13" fill="none" stroke="#c0392b" stroke-width="4" stroke-linejoin="round"/><text x="212" y="104" font-size="26" font-weight="700" text-anchor="end" fill="#8a3a12">${n}</text></svg>`;
}
const sawAsk = `<svg viewBox="0 0 260 120">${[0, 1, 2].map((i) => `<rect x="24" y="${14 + i * 34}" width="212" height="24" rx="7" fill="#cfeaf6" stroke="#5a9cc0" stroke-width="3"/>${Array.from({ length: [0, 14, 44][i] }, (_, k) => `<path d="M${34 + ((k * 47) % 190)} ${20 + i * 34 + ((k * 13) % 13)}l5 2" stroke="#b07a3c" stroke-width="2.500" stroke-linecap="round"/>`).join('')}`).join('')}</svg>`;
export const sawTest = (P: Ch6Play, onTry: (i: number) => void, done: () => void) => quiz(P, { note: P.s.saw, name: '木屑冰', ask: '三根冰条一样粗。哪一根最结实？', pic: sawAsk, guess: SAW_GUESS, tries: SAW_TRY, svg: (i) => sawSvg(i), see: SAW_SEE, lead: '在中间挂石头，看挂几块才断。', min: 3, enough: () => true, more: '三根都挂一次', compare: '数一数，哪根挂的石头最多？', concl: SAW_CONCL, right: 0, wrong: { 1: '清水冰挂了几块？加木屑的呢？', 2: '加一点和加很多，挂的一样多吗？' }, onTry, done });
