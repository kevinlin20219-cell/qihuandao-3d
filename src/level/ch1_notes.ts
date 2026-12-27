// 第一章的实验笔记（两页）和新内容的三级提示。提示：第 1 级问一句，第 2 级镜头转过去，第 3 级直接说做法。
import type { CharId } from '../data/characters';
import { note, tabs, trio } from '../ui2/chapter_ui';
import type { Ch1Extra } from './ch1_extra';
import { PULL_CONCL, PULL_TRY, pullSvg } from './ch1_test';

export function notesHtml(x: Ch1Extra, page: number) {
  const top = tabs(['垫什么最省力', '林子里的秘密'], page); if (page === 1) return top + x.side.html(); const n = x.s.test.done ? x.s.test : x.keep.test;
  if (!n) return top + `<p class="q">这个实验还没做。</p><p>${x.st >= 4 ? '小木桌在桥头，右边的草地上。' : '过了巨石，桥头有一张小木桌。'}</p>`;
  return top + note('think', '我猜', `${PULL_TRY[n.guess ?? 0]}，最省力`) + note('eye', '我看到', trio([0, 1, 2].map((i) => [pullSvg(i), PULL_TRY[i]]))) + note('bulb', '我的结论', PULL_CONCL[1] + '。');
}

type Tier = [CharId, string][];
export const X1_HINTS: Record<string, Tier> = {
  winch0: [['tangtuan', '齿轮里是不是卡了东西？'], ['hanhan', '派派眼睛最尖，让她看看绞盘。'], ['paipai', '按 3 换我，站到绞盘旁，按 Q。']],
  winch1: [['paipai', '松果还卡着，怎么办呀？'], ['hanhan', '站到绞盘旁边，把它取出来。'], ['hanhan', '站到绞盘旁边，按 E。']],
  stone: [['hanhan', '架子空了，石头掉到哪了？'], ['paipai', '草地里有一块方方的石头。'], ['tangtuan', '按 1 换我，站到石头旁，按 E。']],
  test: [['paipai', '什么东西垫着，会自己滚？'], ['hanhan', '去小木桌，先做个实验。'], ['hanhan', '三种都拉一次，再比橡皮筋。']],
  logs: [['tangtuan', '刚才哪一种会滚？'], ['hanhan', '木料堆有两堆，拿会滚的。'], ['hanhan', '拿圆的那一堆，按 E。']],
  under: [['tangtuan', '木头要垫在哪里？'], ['hanhan', '抱到配重石旁边去。'], ['hanhan', '站到配重石旁边，按 E。']],
  roll: [['hanhan', '后面滚出来的圆木，该放到哪？'], ['paipai', '抱起来，跑到石头前面。'], ['hanhan', '放到黄色的地方，再让开。']],
  aim: [['hanhan', '石头要拐弯，圆木该怎么放？'], ['paipai', '圆木往哪边斜，石头往哪边转。'], ['hanhan', '按 D，转到箭头变绿，再按 E。']],
  push: [['tangtuan', '圆木放好了，就轮到我了。'], ['hanhan', '汤团要贴在石头后面。'], ['hanhan', '站到石头后面，按住 E。']],
  note: [['paipai', '苔鹿身后的石头，写着什么？'], ['hanhan', '那块石头上刻着一片叶子。'], ['hanhan', '按 1 换汤团，走过去按 E。']],
};
