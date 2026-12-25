// 实验笔记（2 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import type { Ch4Save, TestNote } from './ch4_state';
import { LEVEL_CONCL, LEVEL_GUESS, LEVEL_TRY, levelSvg, SPROUT_CONCL, SPROUT_GUESS, SPROUT_TRY, sproutSvg } from './ch4_tests';

const box = (t: string, b: string) => `<div style="border:1.5px dashed #b49a6a;border-radius:10px;padding:8px 12px;margin:8px 0"><b>${t}</b><div style="margin-top:4px">${b}</div></div>`;
const seen = (n: TestNote, svg: (i: number, w?: number) => string, names: string[], w: number) => `<div style="display:flex;flex-wrap:wrap;gap:8px">${n.tried.slice().sort().map((i) => `<div style="font-size:12px;text-align:center;width:${w}px">${svg(i, w)}<br>${names[i]}</div>`).join('')}</div>`;
export function notesPage(s: Ch4Save, page: number) {
  const tabs = `<p><button data-a="p0" ${page === 0 ? 'class="on"' : ''}>第 1 页 · 水往哪边流</button> <button data-a="p1" ${page === 1 ? 'class="on"' : ''}>第 2 页 · 种子发芽要什么</button></p>`, n = page === 0 ? s.level : s.sprout;
  if (!n.done) return tabs + `<p>还没做完这个实验。${page === 0 ? '两个水罐在花圃中间的木桌上。' : '四杯豆子在种子库里。'}</p>`;
  return tabs + (page === 0
    ? box('我猜', LEVEL_GUESS[n.guess ?? 0]) + box('我看到', seen(n, levelSvg, LEVEL_TRY, 150)) + box('我的结论', LEVEL_CONCL[1] + '。')
    : box('我猜', `盖着黑罩子的那杯${SPROUT_GUESS[n.guess ?? 0]}`) + box('我看到', seen(n, sproutSvg, SPROUT_TRY, 112)) + box('我的结论', SPROUT_CONCL[2] + '。<div style="font-size:12px;color:#7a6a4a;margin-top:4px">有少数种子不一样，比如有的能在水里发芽。</div>'));
}
