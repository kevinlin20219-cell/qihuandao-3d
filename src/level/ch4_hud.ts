// 右下角按钮（笔记 / 提示 / 跳段）、「另一队在干什么」小牌、面板样式；试玩用的跳段清单。
import type { Ch4Play } from './chapter4_play';
import { FRESH4, type Ch4Save } from './ch4_state';

const CSS = `#ch4panel{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:60;width:min(600px,92vw);max-height:88vh;overflow:auto;padding:16px 22px;border-radius:18px;background:rgba(246,239,220,.98);color:#24382b;font:16px/1.55 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;box-shadow:0 10px 40px rgba(0,0,0,.45);border:2px solid rgba(122,90,50,.7)}
#ch4panel h3{margin:0 0 6px;font-size:19px}#ch4panel p{margin:8px 0}#ch4panel .seen{background:#e8f0dc;border-radius:8px;padding:6px 10px}
#ch4panel button{padding:8px 14px;border-radius:10px;border:2px solid #7a5a32;background:#fffaf0;color:#24382b;font:600 15px/1.35 inherit;font-family:inherit;cursor:pointer;text-align:left}#ch4panel button:hover{background:#f0e2bf}#ch4panel button:disabled{opacity:.45;cursor:default}#ch4panel button.on{background:#2f5a3e;color:#fff}
#ch4hud{position:fixed;right:18px;bottom:18px;z-index:25;display:flex;gap:10px}#ch4hud button{height:44px;padding:0 14px;border-radius:12px;border:2px solid rgba(122,90,50,.7);background:rgba(246,239,220,.95);color:#24382b;font:600 15px sans-serif;cursor:pointer}
#ch4team{position:fixed;left:16px;top:84px;z-index:24;max-width:250px;padding:8px 12px;border-radius:12px;border:2px solid rgba(122,90,50,.5);background:rgba(246,239,220,.9);color:#24382b;font:14px/1.45 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;pointer-events:none}`;
export function buildHud(P: Ch4Play) {
  if (!document.getElementById('ch4css')) { const st = document.createElement('style'); st.id = 'ch4css'; st.textContent = CSS; document.head.appendChild(st); }
  const d = document.createElement('div'); d.id = 'ch4hud'; d.innerHTML = '<button data-h="notes">📒 笔记 N</button><button data-h="hint" title="提示（H）">？</button><button data-h="jump" title="试玩用：直接跳到某一段">⏩ 跳段</button>';
  d.addEventListener('mousedown', (e) => e.stopPropagation());
  d.addEventListener('click', (e) => { const h = (e.target as HTMLElement).closest('button')?.dataset.h; if (!h) return; e.stopPropagation(); if (h === 'hint') P.hint(); else if (h === 'notes') P.openNotes(); else P.openJump(); });
  const chip = document.createElement('div'); chip.id = 'ch4team'; chip.hidden = true; document.body.append(d, chip); const bag = document.getElementById('bag'); if (bag) bag.style.bottom = '76px'; /* 给右下角按钮让位，离开章节时还原 */ return { hud: d, chip };
}
export function jumpList(): [string, Ch4Save][] {
  const S = (o: Partial<Ch4Save>): Ch4Save => Object.assign(FRESH4(), o), a = { demo: true }, b: Partial<Ch4Save> = { ...a, piles: [0, 1, 2], head: true, pipe: 3, pokes: 3 };
  const level = { guess: 1, tried: [0, 1, 2], concl: 1, done: true }, sprout = { guess: 1, tried: [0, 1, 2, 3], concl: 2, done: true }, c = { ...b, level, round: 1 as const, pond: 2 }, d = { ...c, felt: [0, 1, 2], sprout }, e = { ...d, pot: true, bell: true }, up = ['oudi', 'beibei', 'jiashuo'] as Ch4Save['up'], f = { ...e, up, red: true };
  return [['开头：门口的喷嚏花', S({})], ['分成两队：疏通刷', S({ ...a, stage: 'drain' })], ['水往哪边流（实验一）', S({ ...b, stage: 'level' })], ['上下水阀', S({ ...b, level, stage: 'valves' })], ['种子库：活种子（实验二）', S({ ...c, stage: 'seed' })], ['种下旅行幼苗', S({ ...d, stage: 'plant' })],
    ['喷嚏花会合', S({ ...e, stage: 'flower' })], ['机器人：水枪和站位', S({ ...e, up, stage: 'robot' })], ['机器人：只练最后一个舱', S({ ...f, posted: true, cabins: 2, stage: 'robot' })], ['一起唱歌、结尾', S({ ...f, posted: true, cabins: 3, stage: 'sing' })]];
}
