// 第一章的小实验：石头下面垫什么最省力（什么都不垫 / 方木 / 圆木）。
// 公平比较：石头、橡皮筋都不变，只换下面垫的东西；方木和圆木一样高。橡皮筋拉得越长，用的力气越大（格数是示意）。
import { quiz, type QuizHost, type QuizNote } from '../ui2/chapter_ui';

export const PULL_TRY = ['什么都不垫', '垫方木', '垫圆木'], PULL_CONCL = ['垫高一点，就省力', '圆木会滚，石头跟着走，最省力', '垫了木头，石头就变轻'];
const LEN = [9, 7, 2], SEE = ['橡皮筋拉得老长，石头才动一点点。', '还是很费劲。方木垫着，自己不会动。', '圆木滚起来了！轻轻一拉就走。'];
const U = 15, Y = 92; // 一格多宽、地面在哪
const stone = (x: number, y: number) => `<path d="M${x + 3} ${y - 42}h46l5 5v32l-4 5H${x + 4}l-4-5v-31z" fill="#e6cf94" stroke="#6d5a30" stroke-width="2.200" stroke-linejoin="round"/><path class="nf" d="M${x + 4} ${y - 40}h44l4 5H${x + 1}z" fill="#fbeec4"/><path class="nf" d="M${x + 11} ${y - 20}h12M${x + 29} ${y - 12}h11M${x + 34} ${y - 26}h9" stroke="#b99f60" stroke-width="2" stroke-linecap="round"/><circle cx="${x + 54}" cy="${y - 20}" r="4.500" fill="none" stroke="#6d5a30" stroke-width="2.600"/>`;
const roll = (x: number, r = 7) => `<circle cx="${x}" cy="${Y - r}" r="${r}" fill="#e0aa66" stroke="#7a4d26" stroke-width="2.200"/><circle class="nf" cx="${x}" cy="${Y - r}" r="${r * .45}" fill="none" stroke="#a86c38" stroke-width="1.600"/>`;
const beam = (x: number, r = 7) => `<rect x="${x - r}" y="${Y - r * 2}" width="${r * 2}" height="${r * 2}" rx="1.500" fill="#e0aa66" stroke="#7a4d26" stroke-width="2.200"/><path class="nf" d="M${x - r + 3} ${Y - r}h${r * 2 - 6}" stroke="#a86c38" stroke-width="1.600"/>`;
/** 橡皮筋：一圈，拉得越长越细；右边一只小手拉着 */
function band(x0: number, y: number, n: number) {
  const x1 = x0 + n * U, h = 5.500 - n * .32, w = 3.6 - n * .16;
  return `<path d="M${x0} ${y}C${x0 + 6} ${y - h * 1.6} ${x1 - 6} ${y - h * 1.6} ${x1} ${y}C${x1 - 6} ${y + h * 1.6} ${x0 + 6} ${y + h * 1.6} ${x0} ${y}z" fill="none" stroke="#e8512b" stroke-width="${w.toFixed(1)}" stroke-linejoin="round"/><path d="M${x1 + 20} ${y - 8}h26v16h-26z" fill="#6f7a3a"/><path d="M${x1 - 3} ${y - 9}c8-4 20-3 25 1v16c-5 4-17 5-25 1-3-5-3-13 0-18z" fill="#f3cfae" stroke="#a0663a" stroke-width="1.700"/><path class="nf" d="M${x1 + 3} ${y - 4}h10M${x1 + 3} ${y + 1}h10M${x1 + 3} ${y + 6}h9" stroke="#a0663a" stroke-width="1.500" stroke-linecap="round"/>`;
}
/** 一次拉的样子：i = 0 不垫、1 方木、2 圆木 */
export function pullSvg(i: number, w = 230) {
  const n = LEN[i], h = i ? 14 : 0, y = Y - h, bx = 81, by = y - 20, ticks = Array.from({ length: 10 }, (_, k) => `<path class="nf" d="M${bx + k * U} 106v${k % 5 ? 5 : 8}" stroke="#4b6157" stroke-width="${k <= n ? 2 : 1.300}" stroke-opacity="${k <= n ? 1 : .45}"/>`).join('');
  return `<svg viewBox="0 0 282 132" width="${w}"><rect width="282" height="132" rx="8" fill="#eef3d6"/><path d="M0 ${Y}h282v11H0z" fill="#b98a5a"/><path class="nf" d="M0 ${Y}h282v3H0z" fill="#d8ac78"/>${i === 1 ? [34, 54, 72].map((x) => beam(x)).join('') : i === 2 ? [33, 53, 73].map((x) => roll(x)).join('') : ''}${stone(24, y)}${band(bx, by, n)}`
    + (i === 2 ? '<path d="M8 60c-4 5-4 12 0 17M15 57c-5 7-5 16 0 23" fill="none" stroke="#7a4d26" stroke-width="2.200" stroke-linecap="round" class="nf"/>' : '') + `${ticks}<path class="nf" d="M${bx} 110h${n * U}" stroke="#e8512b" stroke-width="4" stroke-linecap="round"/><text x="${bx + n * U + 9}" y="122" font-size="17" font-weight="700" fill="#14342a">${n} 格</text></svg>`;
}
/** 猜之前先看的图：一块小方石、三种垫法 */
const ASK = `<svg viewBox="0 0 282 84"><g transform="translate(0 -14)"><path d="M0 ${Y}h282v6H0z" fill="#b98a5a"/>${stone(8, Y)}<g transform="translate(92 0)">${stone(0, Y - 14)}${beam(10)}${beam(28)}${beam(46)}</g><g transform="translate(186 0)">${stone(0, Y - 14)}${roll(10)}${roll(28)}${roll(46)}</g></g></svg>`;
export function pullTest(P: QuizHost, note: QuizNote, done: () => void) {
  quiz(P, { note, name: '小木桌上的实验', ask: '石头下面垫什么，拉起来最省力？', pic: ASK, guess: PULL_TRY, lead: '石头和橡皮筋不换，只换下面垫的。', tries: PULL_TRY, svg: (i) => pullSvg(i), see: SEE, min: 3, enough: () => true, more: '三种都试一次',
    compare: '哪一次，橡皮筋最短？', foot: '橡皮筋越长，用的力气越大。', concl: PULL_CONCL, right: 1, wrong: { 0: '方木和圆木一样高。两次一样省力吗？', 2: '石头还是那一块。垫方木的时候，轻了吗？' }, done });
}
