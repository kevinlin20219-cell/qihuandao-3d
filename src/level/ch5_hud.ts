// 第五章自己的小图、谱子牌、石琴上的记号、试玩用的跳段清单（样式都用 src/ui2，这里只画图形）。
import type * as THREE from 'three';
import { addPic } from '../ui2/ui2';
import type { Ch5Play } from './chapter5_play';
import { FRESH5, type Ch5Save } from './ch5_state';

/** 叶、月、星三个记号（24×24）：叶最低，月在中间，星最高 */
const SHAPE = ['M4 20C3 9 9 3 21 3c0 12-6 18-15 17z', 'M14.5 2.6a9.6 9.6 0 1 0 7 13.4A8 8 0 0 1 14.500 2.600z', 'M12 2.500l2.8 6 6.5.8-4.8 4.5 1.3 6.500L12 17.100l-5.8 3.2 1.3-6.500L2.7 9.300l6.5-.8z'];
export const SYM = ['叶', '月', '星'], SYM_COL = ['#3c8d4c', '#3b78b2', '#d98a00'], KEYS = ['J', 'K', 'L'];
export const BARS = [[0, 0, 1], [0, 0, 1], [0, 1, 2, 1]];
export const symbol = (i: number, color = SYM_COL[i]) => `<path d="${SHAPE[i]}" fill="${color}"/>`;
const paint = (c: CanvasRenderingContext2D, i: number, x: number, y: number, s: number, col = SYM_COL[i]) => { c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.fill(new Path2D(SHAPE[i])); c.restore(); };
const card = (c: CanvasRenderingContext2D, w: number, h: number) => { c.fillStyle = '#d8bd8a'; c.beginPath(); c.roundRect(4, 10, w - 8, h - 12, 22); c.fill(); c.fillStyle = '#fdefcd'; c.beginPath(); c.roundRect(4, 4, w - 8, h - 16, 22); c.fill(); };
/** 树干上亮出来的一页谱子：第几页用花瓣数表示 */
export function pageSprite(P: Ch5Play, k: number, x: number, y: number, z: number): THREE.Sprite {
  const top = (o: THREE.Sprite) => { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 0; o.material.polygonOffsetUnits = -70000; return o; }; // 谱子往镜头这边让一点（十米远处约四米）：不被旁边的花挡住，也不会画到近处的人脸上
  return top(P.sign((c) => { card(c, 384, 168); BARS[k].forEach((n, i) => paint(c, n, 40 + i * 82 + (BARS[k].length < 4 ? 34 : 0), 34, 2.9)); c.fillStyle = '#f08ab4'; for (let i = 0; i <= k; i++) { c.beginPath(); c.ellipse(192 + (i - k / 2) * 30, 128, 11, 8, 0, 0, 7); c.fill(); } }, 384, 168, 1.05, x, y, z));
}
/** 石琴每块石头上方的记号 + 按键 */
export function stoneSprite(P: Ch5Play, i: number, x: number, y: number, z: number, parent: THREE.Object3D): THREE.Sprite {
  return P.sign((c) => { card(c, 128, 200); paint(c, i, 25, 16, 3.2); c.fillStyle = '#14342a'; c.beginPath(); c.roundRect(34, 106, 60, 60, 14); c.fill(); c.fillStyle = '#fffef8'; c.font = '700 44px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(KEYS[i], 64, 138); }, 128, 200, 0.5, x, y, z, parent);
}
let done = false;
export function addPics() {
  if (done) return; done = true; addPic({
    c5score: '<path d="M9 4h26l5 5v27H9z" fill="#fdefcd" stroke="#8a5a00" stroke-width="2" stroke-linejoin="round"/><path d="M15 15h18M15 21h18M15 27h12" stroke="#c9a56a" stroke-width="2"/><circle cx="19" cy="21" r="3.4" fill="#3c8d4c"/><circle cx="28" cy="15" r="3.4" fill="#d98a00"/>',
    c5shard: '<path d="M8 30L17 6l12 8-6 21z" fill="#c8f0f4" stroke="#5b7680" stroke-width="2" stroke-linejoin="round"/><path d="M31 32l-3-12 13-6-2 15z" fill="#8fdbe6" stroke="#5b7680" stroke-width="2" stroke-linejoin="round"/><path d="M15 25l6-13" stroke="#fffef8" stroke-width="2.500" stroke-linecap="round"/>',
    c5chime: '<path d="M10 22C10 11 16 5 24 5s14 6 14 17z" fill="#f7bccd" stroke="#b0476e" stroke-width="2" stroke-linejoin="round"/><path d="M24 22v7" stroke="#b0476e" stroke-width="2"/><path d="M20 29h8v9h-8z" fill="#fdefcd" stroke="#8a5a00" stroke-width="1.500"/>',
    c5harp: '<path d="M4 30h40l-3 7H7z" fill="#8a5a38"/><path d="M8 14h9v17H8z" fill="#5f6c70"/><path d="M20 11h9v20h-9z" fill="#77868a"/><path d="M32 8h8v23h-8z" fill="#5f6c70"/><path d="M10 17h4M22 14h4M34 11h3" stroke="#c4d6db" stroke-width="2" stroke-linecap="round"/>',
    c5drum: '<ellipse cx="24" cy="20" rx="17" ry="16" fill="#b5493a"/><ellipse cx="24" cy="20" rx="12.500" ry="12" fill="#f3e3c0" stroke="#7a2c20" stroke-width="2"/><path d="M6 6l12 9M42 6L30 15" stroke="#8a5a38" stroke-width="3.500" stroke-linecap="round"/><path d="M10 34l-3 4M38 34l3 4" stroke="#6b4a34" stroke-width="4" stroke-linecap="round"/>',
    c5sakura: `<g transform="translate(24 20)">${[0, 72, 144, 216, 288].map((a) => `<path d="M0 0C-9-5-8-15-2-17L0-14l2-3C8-15 9-5 0 0z" fill="#f59ab8" transform="rotate(${a})"/>`).join('')}<circle r="3.4" fill="#ffd34a"/></g>`,
  });
}

/** 试玩用：每一段一份存档 */
export function jumpList(): [string, Ch5Save][] {
  const S = (o: Partial<Ch5Save>): Ch5Save => Object.assign(FRESH5(), o), pitch = { guess: 2, tried: [0, 1, 2], concl: 0, done: true }, skin = { guess: 0, tried: [0, 1, 2], concl: 0, done: true };
  const a: Partial<Ch5Save> = { woke: true }, b: Partial<Ch5Save> = { ...a, bells: 3 }, b2: Partial<Ch5Save> = { ...b, words: 5 }, c: Partial<Ch5Save> = { ...b2, pipes: ['leaf', 'moon', 'star'], pitch }, d: Partial<Ch5Save> = { ...c, bars: 3 }, e: Partial<Ch5Save> = { ...d, roads: 1 }, f: Partial<Ch5Save> = { ...e, spied: true, shards: [0, 1, 2], mirror: 2, lantern: true }, g: Partial<Ch5Save> = { ...f, roads: 2 }, h: Partial<Ch5Save> = { ...g, skin, calm: true, roads: 3 };
  return [['开头：樱花小路', S({})], ['雾里听风铃', S({ ...a, stage: 'bells' })], ['羊皮书和木门', S({ ...b, stage: 'gate' })], ['三棵樱花树', S({ ...b2, stage: 'pipes' })], ['北北弹石头琴', S({ ...c, stage: 'play' })], ['第一段花瓣路', S({ ...d, stage: 'path1' })], ['拼镜子、照亮路', S({ ...e, stage: 'mirror' })],
    ['大鼓肚兽、实验二', S({ ...g, stage: 'drum' })], ['最后一段花瓣路', S({ ...g, skin, calm: true, stage: 'path3' })], ['大树：四个人合奏', S({ ...h, stage: 'chorus' })], ['花全开了、结尾', S({ ...h, root: true, voices: ['hanhan', 'beibei', 'oudi', 'paipai'], sung: true, stage: 'chorus' })], ['支线：花开以后找秘密', S({ ...h, root: true, voices: ['hanhan', 'beibei', 'oudi', 'paipai'], sung: true, stone: true, stage: 'chorus' })]];
}
