// W7：喷嚏花弹射。欧弟被花意外弹上去 → 大家第一次认真听他的怪主意 → 一个站花上、一个挠，把人弹上去 → 剩下最后一个人没人帮他挠：换到上面，让欧弟一脚把球踢到花上。
// 用户定：这是会合的唯一办法；失败 3 次自动放宽，保证过得去。
import * as THREE from 'three';
import type { Task } from '../ui2/ui2';
import { CHARS, type CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { FLOWERS, LAND, OUT, UP_Y, type XZ } from './ch4_layout';
import type { Part, Step, Team } from './ch4_state';
import { Sneeze } from './ch4_sneeze';

export class Flower implements Part {
  stages: Part['stages'] = ['flower'];
  flowers: Sneeze[]; private rider: { id: CharId; k: number } | null = null; private going = false;
  constructor(private P: Ch4Play) { this.flowers = FLOWERS.map((f) => new Sneeze(P, f, 1.35)); }
  private get easy() { return this.P.s.ffails >= 3; }
  private get left() { return this.P.members('down'); }
  restore() { /* 谁在上面由 chapter4_play 的 restore 摆好 */ }
  /** 站在花上的人自己走开了 */
  stepDown(id: CharId) { if (this.rider?.id !== id) return; const f = FLOWERS[this.rider.k]; this.rider = null; this.P.place(id, [f[0] + 0.4, f[1] + 1.9], this.P.g.actors[id].yaw); }
  /** 欧弟的意外：站在花边比划，花突然打喷嚏 */
  private idea() {
    const P = this.P, a = P.g.actors.oudi, f = FLOWERS[0]; this.going = true; P.now('oudi', '你们看，这朵花跟门口那朵一样！我站上去——', 2.2); P.setSquad(['beibei', 'jiashuo'], 'beibei'); P.pins.set('oudi', { p: P.W(f[0], f[1], this.flowers[0].top), yaw: 0 }); a.yaw = 0;
    P.shot([1.5, 2.6, 2.5], [2.2, 3.4, 3], [-6, 2.6, -9], 5.4);
    P.play([[1.9, () => { this.flowers[0].burst(); P.now(null, '（阿————嚏！！）', 1.4); P.fly('oudi', LAND, 1.8, 2.6, () => { P.s.up.push('oudi'); P.save(); P.now('oudi', '哇——！再来一次！', 1.8); }); }],
      [5.6, () => {
        this.going = false; P.progress(); P.setTeam('down', 'beibei'); P.talk([['tangtuan', '欧弟！你怎么上来的？！', 1.8], ['oudi', '一个人站花上，一个人挠它！就飞上来啦！', 2.8], ['jiaxun', '别闹。', 1.4], ['hanhan', '……等一下。欧弟，你再说一遍。', 2.6], ['oudi', '等花鼓到最大，挠它的花心。喷嚏最响，飞得最高！', 3.2], ['hanhan', '好，我们听欧弟的。', 2.2], ['beibei', '北北和甲溯，一个站上去，一个来挠。', 2.4]]);
      }]]);
  }
  private near(a = this.P.g.leader, r = 3) { const d = FLOWERS.map((f) => this.P.dist(f, a)), k = d[0] <= d[1] ? 0 : 1; return d[k] < r ? k : -1; }
  update(dt: number) {
    const P = this.P, s = P.s; if (this.going) return; this.flowers.forEach((f) => f.tick(dt, this.easy));
    if (!s.up.length) { if (P.team === 'down' && this.near(P.g.leader, 5) >= 0) this.idea(); return; }
    const R = this.rider; if (R && !P.pins.has(R.id) && !P.busy) this.rider = null;
    if (R && P.team === 'down' && P.g.active !== R.id && P.dist(FLOWERS[R.k]) < 3) P.bar(...this.flowers[R.k].label(this.easy)); else P.bar(null, 0);
  }
  /** 落在哪里：挑一个离大家都远一点的空位，不和别人叠在一起 */
  private spot(): XZ { const P = this.P, C: XZ[] = [0, 1, 2, 3, 4, 5].map((i) => [LAND[0] - 1.2 + (i % 3) * 1.4, LAND[1] + 0.5 - Math.floor(i / 3) * 1.2]), far = (c: XZ) => Math.min(...P.members('up').map((id) => P.dist(c, P.g.actors[id]))); return C.reduce((b, c) => (far(c) > far(b) ? c : b)); }
  private launch(k: number) {
    const P = this.P, id = this.rider!.id, last = this.left.length === 1; this.rider = null; P.bar(null, 0); this.flowers[k].burst(); P.now(null, '（阿————嚏！！）', 1.2); P.shot([1.5, 2.6, 2.5], [2.2, 3.4, 3], [-5.4, 2.8, -9.5], 2.8);
    if (!last) P.setSquad(this.left.filter((x) => x !== id), this.left.find((x) => x !== id)!); this.going = true;
    P.fly(id, this.spot(), 1.8, 2.6, () => {
      this.going = false; P.s.up.push(id); P.s.ffails = 0; P.save(); P.progress(); if (last) { this.together(id); return; }
      P.now(id, id === 'jiashuo' ? '哇啊——！我飞起来啦！' : '……呼。原来飞起来是这样的。', 2); if (id === 'jiashuo') P.then('jiaxun', '接住你了。下次先跟我说一声！', 2.2); const r = this.left[0]; P.then(r, r === 'jiashuo' ? '那……我呢？没有人帮我挠了。' : '下面只剩我一个人了……没有人帮我挠。', 2.8); P.then('hanhan', '别急，一起想办法。上面谁够得着花？', 2.8);
    });
  }
  private together(id: CharId) {
    const P = this.P; P.clearPosts(); P.goto('robot'); P.regroup(id); P.look(0); P.ball.foot(); OUT.forEach((x, i) => P.place(x, [3 + i * 1.2, -14.4], -Math.PI / 2));
    P.now('jiashuo', '哥哥！', 1.4); P.talk([[null, '（甲溯扑过去抱住甲寻。甲寻没有躲开。）', 2.8], ['hanhan', '到齐了！欧弟，你的主意真好。', 2.4], ['oudi', '嘿嘿，我早说了嘛！', 1.8], ['paipai', '我们找到外面的梯子，也上来了！', 2.2], ['jiaxun', '浇水的就是它……水枪乱喷，靠不近。', 2.6], ['paipai', '那边杆子上有个红色按钮，好高。', 2.4]]);
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active; if (this.going || !s.up.length || P.team !== 'down') return false; const k = this.near(); if (k < 0) return false;
    if (this.rider) { if (this.rider.id === w) { P.pins.delete(w); this.stepDown(w); P.now(w, '我先下来。', 1.2); } else P.now(w, `${CHARS[this.rider.id].name}站好了。花鼓到最大，就按 F 挠它！`, 2.2); return true; }
    this.rider = { id: w, k }; P.pins.set(w, { p: P.W(FLOWERS[k][0], FLOWERS[k][1], this.flowers[k].top), yaw: Math.PI }); P.progress(); P.now(w, '我站好了！软软的……', 1.6); if (this.left.length > 1) { const o = this.left.find((x) => x !== w)!; P.then('oudi', `换${CHARS[o].name}来，等花鼓到最大再挠它！`, 2.8); } return true;
  }
  f() {
    const P = this.P, w = P.g.active; if (this.going || !P.s.up.length) return false; const R = this.rider;
    if (P.team === 'up') { P.now(w, w === 'oudi' ? '在上面挠不到……按 Q，我的球踢得到！' : '在上面够不着花。', 2.2); P.err(); return true; }
    if (!R) { P.now(w, '先按 E，让一个人站到花上。', 1.8); return true; } if (R.id === w) { P.now(w, this.left.length > 1 ? '我站在花上，自己挠不到花心。换个人来挠！' : '我自己挠不到花心……谁能帮帮我？', 2.4); P.err(); return true; }
    if (P.dist(FLOWERS[R.k]) > 3) { P.now(w, '走到花旁边，才挠得到它。', 1.8); return true; }
    const r = this.flowers[R.k].judge(this.easy); if (r === 'ok') { this.launch(R.k); return true; }
    P.s.ffails++; P.save(); P.err(); this.flowers[R.k].burst(0.3); P.now(R.id, P.s.ffails === 3 ? '哎哟。……它鼓得慢一点了，再来！' : r === 'early' ? '哎哟，只颠了一下。早了一点！' : '哎哟，只颠了一下。晚了一点！', 2); return true;
  }
  q() {
    const P = this.P; if (P.g.active !== 'oudi' || this.going || !P.s.up.length || P.team !== 'up') return false; if (P.ball.busy) return true; const p = P.local(); if (p.z > -11.5 && p.x < -13) { /* 栈桥上也看得见花 */ }
    const k = this.rider ? this.rider.k : 0, f = FLOWERS[k], last = this.left.length === 1; P.ball.foot(); P.g.leader.faceTo(P.W(f[0], f[1])); this.going = true;
    P.now('oudi', this.rider ? '看我的——接球！' : '看我的！', 1.4); P.ball.kick(new THREE.Vector3(f[0], this.flowers[k].top, f[1] - (this.rider ? 0.4 : 0)), 1, 1.6, () => {
      this.going = false; const R = this.rider; const home = () => P.ball.kick(new THREE.Vector3(LAND[0] + 1.6, UP_Y + 0.17, LAND[1] + 0.6), 1, 2, () => P.ball.foot());
      if (R && last) { home(); this.launch(k); return; } this.flowers[k].burst(0.5); home();
      if (R) { P.now(R.id, '哎哟！……还是让下面的人来挠吧，看得更准。', 2.4); return; } P.now('oudi', '花打喷嚏了！可是花上没有人。', 2.2); if (last) P.then(this.left[0], '等等，按 G 换到我这里，我先站上去！', 2.8); P.err();
    }); return true;
  }
  anim(dt: number) { this.flowers.forEach((f) => f.anim(dt, this.easy)); }
  step(): Step { const P = this.P, s = P.s; return !s.up.length ? 'idea' : !this.rider ? 'ride' : this.left.length > 1 ? 'tickle' : 'last'; }
  target(): XZ | null { return FLOWERS[this.rider?.k ?? 0]; }
  fNow() { return !!this.rider && this.flowers[this.rider.k].now(this.easy); }
  task(st: Step): Task {
    const P = this.P, R = this.rider, n: Task['n'] = [P.s.up.length, 3, '上来了'], o = R && this.left.find((x) => x !== R.id), title = '到上面会合';
    return ({ idea: { title, tip: P.on('down', '楼梯断了，去看看大粉花') }, ride: { title, tip: P.on('down', '走到大粉花旁，按 [E] 站上去'), n }, tickle: { title, tip: P.on('down', o && P.g.active === R!.id ? P.next(o, '') : R && P.dist(FLOWERS[R.k]) > 3 ? '走到花旁边' : '花鼓到最大，按 [F] 挠它'), n }, last: { title, tip: P.next('oudi', '对着那朵花，按 [Q] 踢球'), n } } as Partial<Record<Step, Task>>)[st] ?? { title };
  }
  keys(k: [string, string][]) { const P = this.P, w = P.g.active, R = this.rider; if (!P.s.up.length) return; if (P.team === 'down') { if (R?.id === w) k.push(['E', '下来']); else if (R && P.dist(FLOWERS[R.k]) < 3) k.push(['F', '挠花']); else if (!R && this.near() >= 0) k.push(['E', '站到花上']); } else if (w === 'oudi') k.push(['Q', '踢球']); }
  other(t: Team) { const P = this.P; if (!P.s.up.length) return null; if (t === 'down') return this.rider ? `${CHARS[this.rider.id].name}站在花上等着` : this.left.length === 1 ? '只剩一个人，没人挠花' : null; return P.s.up.includes('oudi') ? '欧弟抱着球，看着下面' : null; }
}
