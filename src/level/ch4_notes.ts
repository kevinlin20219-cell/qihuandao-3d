// 实验笔记（2 页 + 支线进度 1 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import { note, tabs, trio } from '../ui2/chapter_ui';
import type { Ch4Save } from './ch4_state';
import { LEVEL_CONCL, LEVEL_GUESS, LEVEL_TRY, levelSvg, SPROUT_CONCL, SPROUT_GUESS, SPROUT_TRY, sproutSvg } from './ch4_tests';

export function notesPage(s: Ch4Save, page: number, side = '') {
  const top = tabs(['水往哪边流', '种子发芽要什么', '温室的秘密'], page), n = page === 0 ? s.level : s.sprout, l = n.tried.slice().sort();
  if (page === 2) return top + side;
  if (!n.done) return top + `<p class="q">这个实验还没做完。</p><p>${page === 0 ? '两个水罐在花圃中间的木桌上。' : '四杯豆子在种子库里。'}</p>`;
  return top + (page === 0
    ? note('think', '我猜', LEVEL_GUESS[n.guess ?? 0]) + note('eye', '我看到', trio(l.map((i) => [levelSvg(i), LEVEL_TRY[i]]))) + note('bulb', '我的结论', LEVEL_CONCL[1] + '。一样高就停。')
    : note('think', '我猜', `盖着黑罩子的那杯${SPROUT_GUESS[n.guess ?? 0]}`) + note('eye', '我看到', trio(l.map((i) => [sproutSvg(i), SPROUT_TRY[i]]))) + note('bulb', '我的结论', SPROUT_CONCL[2] + '。<div class="nt2">天太冷，种子也不发芽。也有几种种子，泡在水里也能发芽。</div>'));
}
