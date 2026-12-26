// 实验笔记（2 页 + 湖边的秘密 1 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import { note, tabs, trio } from '../ui2/chapter_ui';
import type { Ch3Save } from './ch3_state';
import { BACKS, BEAM_SAY, BALANCE_CONCL, BALANCE_GUESS, BEAM_CONCL, balanceSvg, beamSvg } from './ch3_tests';

const SAT = ['汤团坐左边', '汤团坐右边', '汤团坐中间'];
export function notesPage(s: Ch3Save, page: number, side = '') {
  const top = tabs(['小船怎样坐', '灯怎样照远', '湖边的秘密'], page); if (page === 2) return top + side;
  const n = page === 0 ? s.balance : s.beam, l = n.tried.slice().sort();
  if (!n.done) return top + `<p class="q">这个实验还没做完。</p><p>${page === 0 ? '小船模型在湖边的木桌上。' : '实验台在灯塔岛上。'}</p>`;
  return top + (page === 0
    ? note('think', '我猜', `汤团坐${BALANCE_GUESS[n.guess ?? 0]}最稳`) + note('eye', '我看到', trio(l.map((i) => [balanceSvg(i), SAT[i]]))) + note('bulb', '我的结论', BALANCE_CONCL[1] + '。最重的坐中间。')
    : note('think', '我猜', BEAM_SAY[n.guess ?? 0]) + note('eye', '我看到', trio(l.map((i) => [beamSvg(i), BACKS[i]]))) + note('bulb', '我的结论', BEAM_CONCL[1] + '。'));
}
