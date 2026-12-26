// 每个卡点三级提示：问一句 → 指给你看（同时亮起光柱）→ 直接说做法。多数由茶亭的四个人从纸杯电话里说。
// 文字照「界面与文字标准 v1」：一句最多 18 个字；不写东南西北；写「按 E」，屏幕上会自动画成键帽。
import type { CharId } from '../data/characters';
import type { Step } from './ch5_state';
const one = (w: CharId, t: string): [CharId, string][] => [[w, t], [w, t], [w, t]];
export const HINTS: Record<Step, [CharId, string][]> = {
  walk: [['youyou', '风铃声从哪边来？'], ['tangtuan', '樱花路一直往前。'], ['tangtuan', '沿着樱花路往前走。']],
  quiet: [['jiaxun', '你刚才是走，还是跑？'], ['tangtuan', '从旁边绕，离它远一点。'], ['tangtuan', '不按 Shift，慢慢走进雾里。']],
  bell: [['youyou', '叮的一声，从哪边来？'], ['jiaxun', '花瓣是从风铃那边飘来的。'], ['youyou', '往花瓣飘来的那边走，再按 E。']],
  read: [['jiaxun', '羊皮书上的英文，谁看得懂？'], ['youyou', '先想意思，再看洞有多大。'], ['tangtuan', '换欧弟，走到书架旁按 E。']],
  knock: [['youyou', '羊皮书上说了哪三件事？'], ['jiaxun', '敲三下，然后安静地等。'], ['tangtuan', '在门前按 E 敲三下，站着别动。']],
  trees: [['tangtuan', '哪棵树还没有开花？'], ['youyou', '石头琴旁边，三棵樱花树挂着竹管。'], ['tangtuan', '走到亮起来的那棵树下。']],
  drum: [['jiashuo', '它们最喜欢听什么声音呀？'], ['tangtuan', '那边有一面大鼓！'], ['tangtuan', '换涵涵，走到大鼓旁按 E。']],
  beat: [['jiaxun', '听涵涵的拍子。'], ['jiaxun', '看上面的横条，变红再敲。'], ['tangtuan', '横条变红就按 F，一共三次。']],
  sneak: [['youyou', '谁的脚步最轻？'], ['tangtuan', '鼓一响，小兽就离开那棵树。'], ['tangtuan', '换北北，走到樱花树下按住 E。']],
  moon: [['jiaxun', '什么时候它们听不见球声？'], ['youyou', '呼噜最响的时候，横条会变红。'], ['tangtuan', '换欧弟，横条变红就按 Q。']],
  pitch: [['jiaxun', '长的和短的，声音一样吗？'], ['youyou', '湖边的架子上有三根竹管。'], ['tangtuan', '走到架子旁按 E，三根都吹一吹。']],
  hang: [['jiaxun', '刚才哪一根声音最高？'], ['youyou', '竹管越短，声音越高。'], ['tangtuan', '叶子挂最长的，月亮挂中间的，星星挂最短的。']],
  sit: [['youyou', '谁最会弹琴？'], ['tangtuan', '石头琴在空地中间，可沉啦！'], ['tangtuan', '换北北，走到石头琴旁按 E。']],
  play: [['paipai', '哪块石头先亮？'], ['paipai', '叶子声音最低，星星声音最高。'], ['paipai', '哪块石头亮，就按它上面的键。']],
  road: [['jiaxun', '琴声停的时候，花瓣会怎样？'], ['youyou', '花瓣聚起来，就是一条路。'], ['tangtuan', '花瓣聚好就走，变黄了快上岸。']],
  back: [['jiashuo', '咦？！琴声怎么没有了？'], ['tangtuan', '北北离开石头琴了。'], ['tangtuan', '让北北回到石头琴旁，按 E。']],
  spy: [['jiaxun', '镜子碎了，碎片掉在哪里？'], ['youyou', '派派的眼睛最尖。'], ['tangtuan', '换派派，按 Q 找反光。']],
  shards: [['jiashuo', '有没有东西一闪一闪的呀？'], ['youyou', '三块碎片都在这座小岛上。'], ['tangtuan', '走到发亮的碎片旁，按 E。']],
  fix: [['jiaxun', '碎片齐了，放回哪里？'], ['youyou', '岛边有一个空木框。'], ['tangtuan', '走到木框旁边，按 E。']],
  turn: [['jiaxun', '光要照到哪里去？'], ['youyou', '对面小岛上有一盏灯笼。'], ['tangtuan', '在镜子旁按 E，照亮对面的灯笼。']],
  lantern: [['jiaxun', '灯笼盖着盖子，怎么打开？'], ['youyou', '好远啊，用什么够得着？'], ['tangtuan', '换欧弟，按 Q 踢开灯笼盖。']],
  skin: [['jiaxun', '怎么让一面鼓不响？'], ['hanhan', '小岛上有一面小鼓。'], ['hanhan', '走到小鼓旁按 E，三种都试试。']],
  hug: [['hanhan', '它的肚皮，像不像一面鼓？'], ['hanhan', '按住鼓面，声音就停。'], ['hanhan', '换派派，走到它前面按住 E。']],
  root: [['beibei', '哪条树根里还有声音？'], ['paipai', '有声音，花瓣就会跳。'], ['hanhan', '走到每条大树根旁，按 E 撒花瓣。']],
  voice: [['hanhan', '现在轮到谁？'], ['hanhan', '看左边的单子，还差谁。'], ['hanhan', '走到亮着的圈里，按 E。']],
  count: [['hanhan', '这次谁来数拍子？'], ['hanhan', '换北北，按 F 开始数拍子。'], ['hanhan', '看着 3、2、1，数到 1 就按 F。']],
  stone: [['jiaxun', '那块石头上好像有字。'], ['youyou', '就在大树旁边。'], ['tangtuan', '走到有字的石头旁，按 E。']],
  exit: [['youyou', '树枝弯下来了！'], ['tangtuan', '树枝搭成了一座桥。'], ['tangtuan', '走上树枝搭的桥。']],
  watch: one('paipai', '看，花在开！'), done: one('hanhan', '第五章完成！'),
};
