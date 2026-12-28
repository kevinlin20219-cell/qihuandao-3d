// 实验笔记（2 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import { note, tabs, trio } from '../ui2/chapter_ui';
import type { Side7 } from './ch7_side';
import type { Ch7Save } from './ch7_state';
import { ROOT_CONCL, ROOT_GUESS, ROOT_TRY, rootSvg, STR_CONCL, STR_GUESS, STR_TRY, strSvg } from './ch7_tests';

export function notesPage(s: Ch7Save, page: number, side?: Side7) {
  const gift = !!side && (side.open || s.side.shards.length > 0);
  const small = (v: string) => v.replace('<svg ', '<svg style="height:calc(74px*var(--u))" '), top = tabs(['草根抓住土', '八根藤', ...(gift ? ['大树的礼物'] : [])], page), n = page === 0 ? s.root : s.strand, l = n.tried.slice().sort();
  if (page === 2 && side) return top + side.html();
  if (!n.done) return top + `<p class="q">这个实验还没做完。</p><p>${page === 0 ? '两只木盘，在小温室的岛上。' : '挂石头的架子，在雪地水车的岛上。'}</p>`;
  return top + (page === 0
    ? note('think', '我猜', n.guess === 2 ? '两只冲走的一样多' : `${ROOT_GUESS[n.guess ?? 0]}会被冲走`) + note('eye', '我看到', trio(l.map((i) => [small(rootSvg(i)), ROOT_TRY[i]]))) + note('bulb', '我的结论', ROOT_CONCL[0] + '。<div class="nt2">在家也能试：一个盒子种草，一个只放土。</div>')
    : note('think', '我猜', `${STR_GUESS[n.guess ?? 0]}，挂得最多`) + note('eye', '我看到', trio(l.map((i) => [small(strSvg(i)), STR_TRY[i]]))) + note('bulb', '我的结论', STR_CONCL[0] + '。<div class="nt2">用棉线也能试，下面垫一块布，别砸到脚。</div>'));
}
