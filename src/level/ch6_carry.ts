// 抱小苗的接口（用户 12-26 21:38：第五章画好的抱苗动作还没合进主分支，这边先留好接口，合好了再接）。
// 先是佑佑抱着；坐雪橇时交给北北，一直抱到最后。这里只管「谁抱着、是不是在欢呼、要不要举起来」，花盆和手的动作由接进来的那一头画。
//
// 第五章合进来以后这样接（ch6 自己的文件里加，不用改第五章）：
//   import { Hold } from './ch5_hold';
//   const h = new Hold(花盆, 半径, 缩放);   // 花盆挂到 P.root
//   P.carry.hook = { update: (a, dt, o) => { 花盆.visible = !!a; if (a) h.update(a, dt, o); }, dispose: () => … };
import type { Actor } from '../actor';
import type { CharId } from '../data/characters';
import type { Ch6Play } from './chapter6_play';

export interface CarryHook { /** 每帧叫一次，在所有人的动作（坐下、走路）摆好之后。a = 抱着的人，null = 现在没人抱、花盆收起来 */ update(a: Actor | null, dt: number, o: { cheer: boolean; raise: boolean }): void; dispose?(): void }
export class Carry {
  hook: CarryHook | null = null;
  constructor(private P: Ch6Play) {}
  /** 现在该谁抱 */
  who(): CharId { return this.P.s.stage === 'sled' || this.P.past('sled') ? 'beibei' : 'youyou'; }
  update(dt: number) { if (!this.hook) return; const id = this.who(), a = this.P.g.actors[id]; this.hook.update(a && !this.P.isFlying(id) ? a : null, dt, { cheer: this.P.sled.mode === 'slide', raise: false }); }
  dispose() { this.hook?.dispose?.(); this.hook = null; }
}
