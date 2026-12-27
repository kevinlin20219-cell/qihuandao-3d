// 第二章新内容的小图、三级提示、笔记第 3 页。提示：第 1 级问一句，第 2 级指给你看，第 3 级直接说做法。
import type { CharId } from '../data/characters';
import { phrases } from '../ui2/chapter_ui';
import { addPic, pic } from '../ui2/ui2';
import type { Ch2Extra } from './ch2_extra';
import { leafSvg } from './ch1_side';
import { LOGS } from './ch2_spots';

/** 一根斜着的木头：皮、皮上的花纹、断面 */
const LOG = (a: string, b: string, end: string, mark: string) => `<g transform="rotate(-14 24 20)"><rect x="3" y="11" width="40" height="18" rx="8" fill="${a}" stroke="${b}" stroke-width="2.200"/>${mark}<ellipse cx="41" cy="20" rx="5" ry="8.800" fill="${end}" stroke="${b}" stroke-width="2"/><ellipse cx="41" cy="20" rx="2.200" ry="4.200" fill="none" stroke="${b}" stroke-width="1.400"/></g>`;
addPic({
  logm: LOG('#7d6238', '#4b3a1c', '#e2bd84', '<path d="M6 13c3-5 9-4 11-1 3-4 9-3 11 1 2-2 6-2 8 1-2 4-6 5-9 3-3 4-9 4-12 1-4 2-8 1-9-5z" fill="#6fae38" stroke="#47771f" stroke-width="1.500" stroke-linejoin="round"/>'),
  logr: LOG('#c0532c', '#6d2611', '#f0c48c', '<path d="M9 16l7 2-2 6M20 14l6 3-3 7M30 15l5 3-2 6" fill="none" stroke="#8b3216" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>'),
  logb: LOG('#f4efe2', '#6b6457', '#eccf9d', '<path d="M8 16h7M18 23h8M26 15h7M11 24h4M31 23h4" stroke="#2f2a26" stroke-width="2.600" stroke-linecap="round"/>'),
  logd: LOG('#a4937c', '#574a3a', '#d8c3a0', '<path d="M7 17c8-2 15 2 27-1M8 24c9 1 16-2 26 0" fill="none" stroke="#6e5f4b" stroke-width="1.800" stroke-linecap="round"/><path d="M15 12l-2-7M27 12l3-6" stroke="#574a3a" stroke-width="3.600" stroke-linecap="round"/>'),
  glass: '<path d="M29 26l11 11" stroke="#8a5a00" stroke-width="7" stroke-linecap="round"/><path d="M29 26l11 11" stroke="#ffc838" stroke-width="3.500" stroke-linecap="round"/><circle cx="19" cy="16" r="12.500" fill="#dff3f6" stroke="#8a5a00" stroke-width="5"/><circle cx="19" cy="16" r="12.500" fill="none" stroke="#ffc838" stroke-width="2.200"/><path d="M12 14c1-4 4-6 8-6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>',
  palm: '<path d="M14 24V11a3 3 0 0 1 6 0V6a3 3 0 0 1 6 0v4a3 3 0 0 1 6 0v4a3 3 0 0 1 6 0v12c0 7-5 12-12 12-6 0-9-3-12-8l-5-8c-2-4 2-6 5-3z" fill="#ffd9b0" stroke="#a8622c" stroke-width="2.400" stroke-linejoin="round"/><path d="M20 11v9M26 10v10M32 14v7" stroke="#a8622c" stroke-width="2" stroke-linecap="round"/>',
  stele: '<path d="M11 37V13C11 6 16 3 24 3s13 3 13 10v24z" fill="#a3aeb0" stroke="#566469" stroke-width="2.200" stroke-linejoin="round"/><path d="M17 12h14M17 18h14M17 24h9" stroke="#3f4b4e" stroke-width="2.600" stroke-linecap="round"/><path d="M6 37h36" stroke="#7fb24a" stroke-width="4" stroke-linecap="round"/>',
  knob: '<path d="M6 30c0-5 8-8 18-8s18 3 18 8-8 8-18 8S6 35 6 30z" fill="#8b979a" stroke="#4f5d61" stroke-width="2"/><path d="M12 24v-7c0-4 5-7 12-7s12 3 12 7v7c0 4-5 6-12 6s-12-2-12-6z" fill="#a9b4b6" stroke="#4f5d61" stroke-width="2"/><ellipse cx="24" cy="17" rx="12" ry="6.500" fill="#c3cccd" stroke="#4f5d61" stroke-width="2"/><path d="M19 19c-1-4 3-6 9-6 0 5-4 8-9 6z" fill="none" stroke="#3f4b4e" stroke-width="1.800"/>',
  mill: '<circle cx="24" cy="20" r="11" fill="none" stroke="#8a5a00" stroke-width="5"/><circle cx="24" cy="20" r="11" fill="none" stroke="#ffc838" stroke-width="2"/><path d="M24 2v36M6 20h36M11.300 7.300l25.400 25.400M36.700 7.300L11.300 32.700" stroke="#7a4d26" stroke-width="5.500"/><path d="M24 2v36M6 20h36M11.300 7.300l25.400 25.400M36.700 7.300L11.300 32.700" stroke="#d9a562" stroke-width="2.600"/><circle cx="24" cy="20" r="3.600" fill="#5f6c70"/>',
  shroom: '<path d="M18 24h12l2 11c0 3-16 3-16 0z" fill="#fbeed2" stroke="#a88a5c" stroke-width="1.800"/><path d="M5 23C5 12 13 5 24 5s19 7 19 18c-6 4-32 4-38 0z" fill="#e8512b" stroke="#8f2a10" stroke-width="2.200" stroke-linejoin="round"/><circle cx="17" cy="14" r="3" fill="#fff6e0"/><circle cx="29" cy="11" r="2.400" fill="#fff6e0"/><circle cx="33" cy="18" r="2.600" fill="#fff6e0"/>',
});

type Tier = [CharId, string][];
export const X2_HINTS: Record<string, Tier> = {
  jam_see: [['hanhan', '这几根木头，谁压着谁？'], ['paipai', '这边的河岸上，我能看清两处。'], ['paipai', '按 3 换我，去上游河边按 Q。']],
  jam_feel: [['beibei', '看不清的地方，能摸出来吗？'], ['beibei', '这边的木头，我伸手摸得到。'], ['beibei', '走到上游河边，换我按 Q。']],
  jam_read: [['youyou', '那块古碑上，会不会写着办法？'], ['youyou', '草地里那块古碑，我会读。'], ['youyou', '走到古碑旁边，换我按 E。']],
  jam_pull0: [['hanhan', '最上面的，是哪一根？'], ['paipai', '青苔木压着红皮木，它在最上面。'], ['hanhan', '去佑佑那边，拉青苔木，按 E。']],
  jam_pull1: [['hanhan', '青苔木拉走了，下一根是谁？'], ['paipai', '红皮木上面，现在空了。'], ['hanhan', '去汤团那边，拉红皮木，按 E。']],
  jam_pull2: [['beibei', '浪来的时候，木头会怎样？'], ['youyou', '白桦木的绳子，在我这边。'], ['beibei', '按 E 拉白桦木，浪来了按 F。']],
  jam_pull3: [['hanhan', '最后一根最重，要几个人拉？'], ['hanhan', '汤团抓一头，北北抓另一头。'], ['hanhan', '都抓好了，按 F，数到 1 按 E。']],
  knob: [['youyou', '两个石钮隔着河，要几个人？'], ['hanhan', '派佑佑和北北去对岸吧。'], ['hanhan', '按 2 换我，站到石钮旁，按 F。']],
  count: [['hanhan', '两边怎么才能一起按下去？'], ['hanhan', '我来喊口令，一起数。'], ['hanhan', '按 F 开始数，数到 1 按 E。']],
  path: [['paipai', '瀑布后面，黑黑的是什么？'], ['hanhan', '踩着石头，往瀑布那边走。'], ['hanhan', '走到瀑布前面，按 E 进去。']],
  mill0: [['paipai', '地上有个小水车，是干什么的？'], ['hanhan', '把它抱起来，放到水流下面试试。'], ['hanhan', '走到小水车旁，按 E 抱起来。']],
  mill1: [['hanhan', '哪一股水，力气最大？'], ['paipai', '右边那股水，哗啦啦的。'], ['hanhan', '放到右边的大水柱下面，按 E。']],
  slab: [['paipai', '蘑菇围成一圈，中间有什么？'], ['beibei', '让我摸摸石板。'], ['hanhan', '换北北按 Q，再换汤团按 E。']],
  note2: [['paipai', '出口旁边那块石头，写着什么？'], ['hanhan', '石头上刻着一片叶子。'], ['hanhan', '按 1 换汤团，走过去按 E。']],
};

/** 笔记第 3 页「上游的秘密」：四格碎片拼叶子，挑漂木的先后，小水车 */
export function secretHtml(x: Ch2Extra) {
  const n = x.keep.shards, s = x.s, tip = n.length === 4 ? '四块拼成了一片叶子！' : !n.includes(0) ? '对岸的樱花树下，有东西在闪。' : !n.includes(1) ? '上游有一圈蘑菇，中间有石板。' : !n.includes(2) ? '红皮木的树洞里，看一看。' : '瀑布后面，好像有个洞。';
  const row = (p: string, name: string, k: number, all: number, t: string) => `<div class="col">${pic(p)}<div><b>${name}</b><span class="pp2" role="img" aria-label="${k}/${all}">${Array.from({ length: all }, (_, i) => `<i class="${i < k ? 'on' : ''}"></i>`).join('')}</span><div>${phrases(t)}</div></div></div>`;
  return row('gem', '岛之碎片', n.length, 4, tip) + `<div style="text-align:center;margin:2px 0 8px">${leafSvg(n)}</div>`
    + row(LOGS[Math.min(3, s.got)].pic, '拉开木头', s.got, 4, s.got >= 4 ? '先拉上面的，再拉下面的。' : s.got ? `拉走了${LOGS.slice(0, s.got).map((q) => q.name).join('、')}。` : s.seen ? '先拉最上面的那根。' : '水闸那边，还没去看。')
    + row('mill', '小水车', s.lit ? 1 : 0, 1, s.lit ? '水越多、越急，推得越有力。' : s.falls ? '山洞里黑黑的，哪股水推得动它？' : '两岸各有一个石钮，要一起按。');
}
