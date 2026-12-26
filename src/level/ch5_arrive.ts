// Y4 前半：樱花小径。八个人顺着风铃声走来 → 甲溯大喊，吵醒第一只小兽，花瓣风把大家吹回茶亭 → 四个人出发，学会「慢慢走不响，跑和跳会响」。
import type { Task } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { ALL, BACK0, BEAST0, FOUR, TEA, TEA_AT, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';
import { Beast } from './ch5_beast';

export class Arrive implements Part {
  stages: Part['stages'] = ['arrive']; beast: Beast; back: XZ = BACK0; private t = 0;
  constructor(private P: Ch5Play) { this.beast = new Beast(P, BEAST0, 1, 0.3); P.beasts.push(this.beast); }
  restore() { const P = this.P; this.beast.put(BEAST0, 'sleep'); this.beast.hears = P.s.woke && P.s.stage === 'arrive' || P.s.stage === 'bells'; if (P.s.stage === 'arrive' && !P.s.woke) P.talk([['hanhan', '听，风铃声！就在这条路上！', 2.6], ['paipai', '好多樱花树……可是前面的花都没开。', 3], ['youyou', '小苗也在往那边看呢！', 2.2]]); }
  update() {
    const P = this.P, p = P.local(); if (!P.s.woke) { if (p.z < 44.6 && !P.busy) this.meet(); else if (!P.busy && (this.t -= 1 / 60) <= 0) { this.t = 0.4; TEA.forEach((id, i) => P.send(id, [Math.max(-5, Math.min(5, p.x + (i % 2 ? 1.5 : -1.5) * (1 + (i >> 1) * 0.4))), Math.min(51.4, p.z + 0.4 + (i >> 1) * 1.1)])); } return; }
    if (p.z < 33.2 && !P.busy) { P.goto('bells'); P.now('beibei', '我们走过来了……它没醒。', 2); P.talk([['paipai', '雾好大，什么都看不见。', 2.2], ['beibei', '听——风铃在响。', 2.2], ['oudi', '叮的一声，是从那边来的！', 2.4], ['tangtuan', '喂喂？我们在电话这头听着呢！', 2.6]]); }
  }
  /** 甲溯大喊一声，小兽醒了 */
  private meet() {
    const P = this.P, a = P.g.actors, b = this.beast; b.hears = false; P.g.ui.clearLines(); P.send('jiashuo', [0.2, 37.8]); P.shot([-3.4, 2.4, 45], [-3.1, 1.8, 42.6], [-0.4, 0.8, 37], 5.6);
    P.play([[0.5, () => P.now('jiashuo', '哥哥你看！那是什么？！', 1.6)], [2, () => { b.mode = 'awake'; P.now(null, '（咚咚咚！它醒了，拍起了肚皮！）', 2); }], [3.7, () => { P.fx.gust([0.1, 1], 2); P.snd.gust(); ALL.forEach((id, i) => { const to: XZ = FOUR.includes(id) ? [-2.6 + FOUR.indexOf(id) * 1.1, 43.2] : TEA_AT[TEA.indexOf(id)]; P.float(id, to, 1.5 + (i % 3) * 0.12, 1.1, undefined, 'idle'); }); }],
      [5.7, () => {
        b.sleep(); b.hears = true; P.s.woke = true; P.save(); P.progress(); for (const id of ALL) a[id].goal = null; TEA.forEach((id) => P.g.actors[id].faceTo(P.W(0, 36))); P.look(0);
        P.now('jiaxun', '吵得我耳朵疼！叫它噪音兽吧！', 2.2); P.talk([['paipai', '它又睡着了……是我们先吵到它的。', 2.6], ['hanhan', '这里不能喊，人也不能太多。', 2.4], ['hanhan', '北北脚步最轻，欧弟踢得准，派派眼睛尖。', 3], ['hanhan', '我也去。我不喊，我轻轻敲鼓！', 2.4], ['tangtuan', '那我们守着茶亭。', 1.8], ['jiaxun', '带上纸杯电话！线拉直了就听得见。', 2.8]]);
      }]]);
  }
  anim() { /* 小兽自己会动 */ }
  step(): Step { return this.P.s.woke ? 'quiet' : 'walk'; }
  target(st: Step): XZ | null { return st === 'walk' ? [0, 42] : [2.8, 34.4]; }
  task(st: Step): Task { return st === 'walk' ? { title: '顺着风铃声走', tip: '沿着樱花路往前走' } : { title: '别吵醒它', tip: '不按 [Shift]，慢慢走过去' }; }
}
