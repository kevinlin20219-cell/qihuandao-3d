// 右下角按钮（笔记 / 提示 / 跳段）和面板样式；试玩用的跳段清单。
import type { Ch3Play } from './chapter3_play';
import { FRESH3, type Ch3Save } from './ch3_state';

const CSS = `#ch3panel{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:60;width:min(580px,92vw);max-height:88vh;overflow:auto;padding:16px 22px;border-radius:18px;background:rgba(246,239,220,.98);color:#24382b;font:16px/1.55 "PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif;box-shadow:0 10px 40px rgba(0,0,0,.45);border:2px solid rgba(122,90,50,.7)}
#ch3panel h3{margin:0 0 6px;font-size:19px}#ch3panel p{margin:8px 0}#ch3panel .seen{background:#e8f0dc;border-radius:8px;padding:6px 10px}
#ch3panel button{padding:8px 14px;border-radius:10px;border:2px solid #7a5a32;background:#fffaf0;color:#24382b;font:600 15px/1.35 inherit;font-family:inherit;cursor:pointer;text-align:left}#ch3panel button:hover{background:#f0e2bf}#ch3panel button:disabled{opacity:.45;cursor:default}#ch3panel button.on{background:#2f5a3e;color:#fff}
#ch3hud{position:fixed;right:18px;bottom:18px;z-index:25;display:flex;gap:10px}#ch3hud button{height:44px;padding:0 14px;border-radius:12px;border:2px solid rgba(122,90,50,.7);background:rgba(246,239,220,.95);color:#24382b;font:600 15px sans-serif;cursor:pointer}`;
export function buildHud(P: Ch3Play) {
  if (!document.getElementById('ch3css')) { const st = document.createElement('style'); st.id = 'ch3css'; st.textContent = CSS; document.head.appendChild(st); }
  const d = document.createElement('div'); d.id = 'ch3hud'; d.innerHTML = '<button data-h="notes">📒 笔记 N</button><button data-h="hint" title="提示（H）">？</button><button data-h="jump" title="试玩用：直接跳到某一段">⏩ 跳段</button>';
  d.addEventListener('mousedown', (e) => e.stopPropagation());
  d.addEventListener('click', (e) => { const h = (e.target as HTMLElement).closest('button')?.dataset.h; if (!h) return; e.stopPropagation(); if (h === 'hint') P.hint(); else if (h === 'notes') P.openNotes(); else P.openJump(); });
  document.body.appendChild(d); return d;
}
export function jumpList(): [string, Ch3Save][] {
  const S = (o: Partial<Ch3Save>): Ch3Save => Object.assign(FRESH3(), o), a = { kit: true, flies: [0, 1, 2], note: true }, b = { ...a, segs: 2 };
  const bal = { guess: 0, tried: [0, 2], concl: 0, done: true }, beam = { guess: 0, tried: [0, 1, 2], concl: 1, done: true }, seats = { front: 'jiaxun', back: 'tangtuan', left: 'paipai', right: 'hanhan' } as const;
  return [['开头：萤火灯、足球带路', S({})], ['浮叶救援：压泵、换队', S({ ...a, stage: 'leaf' })], ['码头连接扣', S({ ...b, stage: 'latch' })], ['排座位（道歉、小船模型）', S({ ...b, stage: 'seat' })], ['过湖遇大鱼（座位已排好，按 E 出发）', S({ ...b, stage: 'seat', sorry: true, balance: bal, seats })],
    ['灯塔迷宫', S({ ...b, stage: 'maze', sorry: true, balance: bal, seats, leaves: ['jiaxun'] })], ['让灯照得更远、传球点灯', S({ ...b, stage: 'lamps', sorry: true, balance: bal, seats, gears: [true, true, true], leaves: ['jiaxun', 'jiashuo'] })], ['只练传球点灯', S({ ...b, stage: 'lamps', sorry: true, balance: bal, seats, gears: [true, true, true], beam, backs: true, order: true, leaves: ['jiaxun', 'jiashuo'] })]];
}
