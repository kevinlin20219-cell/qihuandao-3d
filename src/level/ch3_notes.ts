// 实验笔记（2 页 + 支线进度 1 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import type { Ch3Save, TestNote } from './ch3_state';
import { BACKS, BALANCE_CONCL, BALANCE_GUESS, BALANCE_TRY, BEAM_CONCL, balanceSvg, beamSvg } from './ch3_tests';

const box = (t: string, b: string) => `<div style="border:1.5px dashed #b49a6a;border-radius:10px;padding:8px 12px;margin:8px 0"><b>${t}</b><div style="margin-top:4px">${b}</div></div>`;
const seen = (n: TestNote, svg: (i: number) => string, names: readonly string[]) => `<div style="display:flex;flex-wrap:wrap;gap:8px">${n.tried.slice().sort().map((i) => `<div style="font-size:12px;text-align:center">${svg(i)}<br>${names[i]}</div>`).join('')}</div>`;
export function notesPage(s: Ch3Save, page: number, side = '') {
  const tabs = `<p><button data-a="p0" ${page === 0 ? 'class="on"' : ''}>第 1 页 · 船怎样坐才稳</button> <button data-a="p1" ${page === 1 ? 'class="on"' : ''}>第 2 页 · 灯怎样照得更远</button> <button data-a="p2" ${page === 2 ? 'class="on"' : ''}>第 3 页 · 湖边的秘密</button></p>`;
  if (page === 2) return tabs + side;
  const n = page === 0 ? s.balance : s.beam;
  if (!n.done) return tabs + `<p>还没做完这个实验。${page === 0 ? '小船模型在湖岸东边的木桌上。' : '实验台在灯塔岛上。'}</p>`;
  return tabs + (page === 0
    ? box('我猜', `最重的汤团坐${BALANCE_GUESS[n.guess ?? 0]}最稳`) + box('我看到', seen(n, (i) => balanceSvg(i, 150), BALANCE_TRY)) + box('我的结论', BALANCE_CONCL[0] + '。')
    : box('我猜', `灯后面放「${BACKS[n.guess ?? 0]}」照得最远`) + box('我看到', seen(n, (i) => beamSvg(i, 160), BACKS)) + box('我的结论', BEAM_CONCL[1] + '。'));
}
