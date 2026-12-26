// 试玩用的跳段清单（右下按钮和面板样式在 src/ui2）。
import { FRESH3, type Ch3Save } from './ch3_state';

export function jumpList(): [string, Ch3Save][] {
  const S = (o: Partial<Ch3Save>): Ch3Save => Object.assign(FRESH3(), o), a = { kit: true, flies: [0, 1, 2], note: true }, b = { ...a, segs: 2 };
  const bal = { guess: 0, tried: [0, 2], concl: 0, done: true }, beam = { guess: 0, tried: [0, 1, 2], concl: 1, done: true }, seats = { front: 'jiaxun', back: 'tangtuan', left: 'paipai', right: 'hanhan' } as const;
  return [['开头：点亮提灯、跟着球走', S({})], ['踩叶子过湖', S({ ...a, stage: 'leaf' })], ['修好码头', S({ ...b, stage: 'latch' })], ['小船模型、排座位', S({ ...b, stage: 'seat' })], ['划船遇大鱼', S({ ...b, stage: 'seat', sorry: true, balance: bal, seats })],
    ['灯塔里的迷宫', S({ ...b, stage: 'maze', sorry: true, balance: bal, seats, leaves: ['jiaxun'] })], ['让灯照得更远', S({ ...b, stage: 'lamps', sorry: true, balance: bal, seats, gears: [true, true, true], leaves: ['jiaxun', 'jiashuo'] })], ['只练传球点灯', S({ ...b, stage: 'lamps', sorry: true, balance: bal, seats, gears: [true, true, true], beam, backs: true, order: true, leaves: ['jiaxun', 'jiashuo'] })]];
}
