// 实验笔记（2 页）+ 推理本（1 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import { note, seen, tabs, trio } from '../ui2/chapter_ui';
import { ORDER, type Ch6Save, type Ch6Stage } from './ch6_state';
import { FREEZE_CONCL, FREEZE_GUESS, FREEZE_TRY, freezeSvg, SAW_CONCL, SAW_GUESS, SAW_TRY, sawSvg } from './ch6_tests';

export function notesPage(s: Ch6Save, page: number, side = '') {
  const small = (v: string) => v.replace('<svg ', '<svg style="height:calc(70px*var(--u))" '), top = tabs(['水结冰会怎样', '木屑冰', '推理本', '雪山的秘密'], page), n = page === 0 ? s.freeze : s.saw, l = n.tried.slice().sort(), past = (st: Ch6Stage) => ORDER.indexOf(s.stage) > ORDER.indexOf(st);
  if (page === 3) return top + side;
  if (page === 2) {
    if (!s.book) return top + '<p class="q">这本推理本还在红房子的墙边。</p>'; const L: string[] = [];
    if (past('tracks')) L.push('<b>雪地脚印：</b>雪橇先来，然后大圆坑，最后驯鹿。'); if (s.whyOk) L.push('<b>裂开的水管：</b>是里面的水冻裂的。'); if (past('court')) L.push('<b>风口广场：</b>数字是几，旁边就有几个风口。'); if (s.order) L.push('<b>三座塔：</b>先鹿塔，再熊塔，最后狐狸塔。'); if (s.braced) L.push('<b>石巨人：</b>它在顶门，叫我们别靠近。'); if (s.closed) L.push('<b>结案：</b>冰堵住了水管，水挤在门后，石巨人来顶门。');
    return top + (L.length ? L.map(seen).join('') : '<p class="q">还是空白的。</p><p>先去雪地里找线索。</p>');
  }
  if (!n.done) return top + `<p class="q">这个实验还没做完。</p><p>${page === 0 ? '三个瓶子在裂开的水管旁边。' : '三根冰条在红棚子前的长桌上。'}</p>`;
  return top + (page === 0
    ? note('think', '我猜', `${FREEZE_GUESS[n.guess ?? 0]}会裂`) + note('eye', '我看到', trio(l.map((i) => [small(freezeSvg(i)), FREEZE_TRY[i]]))) + note('bulb', '我的结论', FREEZE_CONCL[0] + '。<div class="nt2">在家想试，请大人帮忙，用塑料瓶，不用玻璃瓶。</div>')
    : note('think', '我猜', `${SAW_GUESS[n.guess ?? 0]}最结实`) + note('eye', '我看到', trio(l.map((i) => [small(sawSvg(i)), SAW_TRY[i]]))) + note('bulb', '我的结论', SAW_CONCL[0] + '。<div class="nt2">要用细细的木屑，大块的刨花不行。</div>'));
}
