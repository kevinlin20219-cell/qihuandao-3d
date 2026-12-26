// 实验笔记（2 页）：我猜 / 我看到（按试过的结果画）/ 我的结论。
import { note, tabs, trio } from '../ui2/chapter_ui';
import type { Ch5Save } from './ch5_state';
import { LINES, tabletSvg } from './ch5_gate';
import { PITCH_CONCL, PITCH_GUESS, PITCH_TRY, pitchSvg, SKIN_CONCL, SKIN_GUESS, SKIN_TRY, skinSvg } from './ch5_tests';

export function notesPage(s: Ch5Save, page: number) {
  const top = tabs(['竹管长短', '鼓面上的花瓣', '旧石碑'], page), n = page === 0 ? s.pitch : s.skin, l = n.tried.slice().sort();
  if (page === 2) return top + (s.words < 3 ? '<p class="q">这块石碑还没读完。</p><p>它在雾林尽头，木门的旁边。</p>' : `<div class="fig">${tabletSvg(3)}</div>` + note('eye', '意思是', LINES.map((l) => l.zh).join('，') + '。') + note('bulb', '我认识了', 'RUN 跑，KNOCK 敲，THREE 三，STOP 停，LISTEN 听，FRIEND 朋友。'));
  if (!n.done) return top + `<p class="q">这个实验还没做完。</p><p>${page === 0 ? '三根小竹管在湖边大树旁的架子上。' : '小鼓在大鼓肚兽住的小岛上。'}</p>`;
  return top + (page === 0
    ? note('think', '我猜', `${PITCH_GUESS[n.guess ?? 0]}声音最高`) + note('eye', '我看到', trio(l.map((i) => [pitchSvg(i), PITCH_TRY[i]]))) + note('bulb', '我的结论', PITCH_CONCL[0] + '。<div class="nt2">粗细也会改变声音，这次没有试。</div>')
    : note('think', '我猜', `按住鼓面，声音${SKIN_GUESS[n.guess ?? 0]}`) + note('eye', '我看到', trio(l.map((i) => [skinSvg(i), SKIN_TRY[i]]))) + note('bulb', '我的结论', SKIN_CONCL[0] + '。'));
}
