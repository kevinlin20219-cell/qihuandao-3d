// 试玩用的跳段清单（右下按钮、另一队在干什么、面板样式都在 src/ui2）。
import { FRESH4, type Ch4Save } from './ch4_state';

export function jumpList(): [string, Ch4Save][] {
  const S = (o: Partial<Ch4Save>): Ch4Save => Object.assign(FRESH4(), o), a = { demo: true }, b: Partial<Ch4Save> = { ...a, piles: [0, 1, 2], head: true, pipe: 3, pokes: 3 };
  const level = { guess: 1, tried: [0, 1, 2], concl: 1, done: true }, sprout = { guess: 1, tried: [0, 1, 2, 3], concl: 2, done: true }, c = { ...b, level, round: 1 as const, pond: 2 }, d = { ...c, felt: [0, 1, 2], sprout }, e = { ...d, pot: true, bell: true }, up = ['oudi', 'beibei', 'jiashuo'] as Ch4Save['up'], f = { ...e, up, red: true };
  return [['开头：门口的喷嚏花', S({})], ['分成两队：做长刷子', S({ ...a, stage: 'drain' })], ['实验：水往哪边流', S({ ...b, stage: 'level' })], ['一起转阀门', S({ ...b, level, stage: 'valves' })], ['种子库：找活种子', S({ ...c, stage: 'seed' })], ['种下旅行幼苗', S({ ...d, stage: 'plant' })],
    ['喷嚏花弹上去', S({ ...e, stage: 'flower' })], ['机器人：停水枪、站位', S({ ...e, up, stage: 'robot' })], ['机器人：最后一间', S({ ...f, posted: true, cabins: 2, stage: 'robot' })], ['一起唱歌、结尾', S({ ...f, posted: true, cabins: 3, stage: 'sing' })],
    ['滑藤、三连弹、瞭望台', S({ ...f, posted: true, cabins: 3, stage: 'sing', stone: true, sung: true, side: { ...FRESH4().side, seen: ['tri'] } })]];
}
