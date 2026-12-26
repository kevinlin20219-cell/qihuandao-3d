// 羊皮书和木门（用户 12-26 09:28 加的，10:14 改成手写的羊皮书、英文加难）：很久以前来过的人留下一封手写的英文信，纸破了五个洞。只有欧弟看得懂。
// 掉下来的碎纸片夹在书里：看意思、看洞的大小，一片片补回去；再照信上说的做：不要跑、敲三下、安静地等。门里也敲三下，门就开了。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { CharId } from '../data/characters';
import type { Task } from '../ui2/ui2';
import { seen } from '../ui2/chapter_ui';
import type { Ch5Play } from './chapter5_play';
import { BOOK, DOOR, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';

/** 信的原文，{n} = 第 n 个破洞 */
const LETTER = ['To whoever finds this page:', 'I came here when the great tree still sang.', 'Now its song is {0}, and the flowers will', 'not {1}. Do not run, for small ears are', '{2} nearby. Knock three times, then', 'wait in {3}. Only those who {4}', 'will find the way.'], SIGN = '— One who walked before you';
export const LETTER_ZH = '我来这里的时候，大树还会唱歌。现在它的歌丢了，花也不肯开。不要跑，小耳朵在附近睡觉。敲三下，安静地等。会听的人，才找得到路。';
const DO = ['不要跑', '敲三下', '安静地等'];
/** 五个洞：正确的词、印刷体的那半句、欧弟怎么问、补对以后怎么说 */
const HOLES: { word: string; en: string; ask: string; ok: string }[] = [
  { word: 'lost', en: 'Now its song is ____.', ask: '大树以前会唱歌。现在它的歌怎么了？', ok: 'lost，丢了。它的歌丢了！' },
  { word: 'open', en: 'The flowers will not ____.', ask: '花苞都合着。花不肯做什么？', ok: 'open，打开。花不肯开了。' },
  { word: 'sleeping', en: 'Small ears are ____ nearby.', ask: '附近有小耳朵。它们在做什么？', ok: 'sleeping，在睡觉。怪不得不能跑！' },
  { word: 'silence', en: 'Knock three times, then wait in ____.', ask: '敲三下门，然后要怎么等？', ok: 'silence，安静。敲三下，安静地等！' },
  { word: 'listen', en: 'Only those who ____ will find the way.', ask: '什么样的人，才找得到路？', ok: 'listen，听。会听的人才找得到路！' },
];
export const HOLE_N = HOLES.length;
/** 碎纸片：五片对的，两片别处掉来的 */
const SCRAPS = ['silver', 'open', 'listen', 'late', 'sleeping', 'lost', 'silence'];
const MEAN: Record<string, string> = { lost: '丢了', open: '打开', sleeping: '在睡觉', silence: '安静', listen: '听', silver: '银色的', late: '迟到' };
const ODD: Record<string, string> = { '0late': '歌又不会迟到！', '0open': '那花怎么还合着？', '1late': '花又不用上学！', '2silence': '有点像，可是读不通。', '3silver': '字长得真像！再想想意思。', '4silver': '我们又不是银色的！' };
/** 放错了：先告诉你这个词是什么意思，再说哪里不对（洞的大小、读不通） */
const why = (k: number, w: string) => { const d = w.length - HOLES[k].word.length; return `${w} 是「${MEAN[w]}」。${d >= 2 ? '洞太小，放不下。' : d <= -2 ? '洞太大，会掉出来。' : ODD[k + w] ?? '放在这里读不通。'}`; };

// ---------- 手写字和羊皮纸 ----------
const INK = "'QHD Ink'", PAPER_URL = new URL('./ch5_parchment.webp', import.meta.url).href, INK_URL = new URL('./ch5_ink.woff2', import.meta.url).href;
let ready: Promise<HTMLImageElement> | null = null;
/** 手写字体和羊皮纸底图，第一次进第五章时才下载 */
const load = () => ready ??= Promise.all([new FontFace('QHD Ink', `url(${INK_URL})`).load().then((f) => document.fonts.add(f)), new Promise<HTMLImageElement>((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = PAPER_URL; })]).then(([, im]) => im);
/** 每个字的宽度（tools/envart/ch5/parchment.py 量的） */
const ADV: Record<string, number> = { ',': 0.296, '.': 0.258, ':': 0.214, D: 0.734, I: 0.802, K: 0.479, N: 0.87, O: 0.493, T: 0.486, a: 0.422, b: 0.437, c: 0.34, d: 0.508, e: 0.335, f: 0.453, g: 0.44, h: 0.462, i: 0.231, k: 0.468, l: 0.249, m: 0.667, n: 0.435, o: 0.335, p: 0.5, r: 0.38, s: 0.468, t: 0.258, u: 0.475, v: 0.392, w: 0.646, y: 0.521, '—': 0.603 };
const FS = 32, SP = 0.36, width = (w: string) => [...w].reduce((a, c) => a + (ADV[c] ?? 0.45), 0);
interface Word { t: string; x: number; y: number; r: number; hole: number; w: number }
/** 每个词的位置：一行行排开，上下和斜度都抖一点点，像手写的 */
const WORDS: Word[] = LETTER.flatMap((l, i) => { let x = 58 + [0, 14, 4, 0, 6, 2, 4][i]; return l.split(' ').map((t, k) => { const m = /^\{(\d)\}(.?)$/.exec(t), n = Math.sin(i * 7.3 + k * 2.9), W = m ? HOLES[+m[1]].word : t, w = width(W) * FS, o: Word = { t: W, x, y: 64 + i * 40.5 + n * 1.4 + k * 0.25, r: n * 0.9, hole: m ? +m[1] : -1, w }; x += w + (m?.[2] ? 8 : 0) + SP * FS + (m ? 5 : 0); return o; }); });
const DOT = LETTER.flatMap((l) => l.split(' ')).map((t) => /^\{\d\}(.)$/.exec(t)?.[1] ?? '');
/** 撕破的洞：一圈不整齐的边 */
const rip = (x: number, y: number, w: number, h: number, seed: number) => { const P: string[] = [], R = (k: number) => { const s = Math.sin(seed * 91.7 + k * 47.3) * 43758.5; return s - Math.floor(s); }, n = Math.max(4, Math.round(w / 13)); for (let i = 0; i <= n; i++) P.push(`${(x + (w * i) / n).toFixed(1)} ${(y + (R(i) - 0.5) * 6).toFixed(1)}`); P.push(`${(x + w + 3 * R(40)).toFixed(1)} ${(y + h * 0.5).toFixed(1)}`); for (let i = n; i >= 0; i--) P.push(`${(x + (w * i) / n).toFixed(1)} ${(y + h + (R(i + 20) - 0.5) * 6).toFixed(1)}`); P.push(`${(x - 3 * R(41)).toFixed(1)} ${(y + h * 0.5).toFixed(1)}`); return 'M' + P.join('L') + 'Z'; };
/** 前人随手画的：会唱歌的大树、睡着的小兽 */
const SKETCH = '<g fill="none" stroke="#6b4322" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" opacity=".8"><g transform="translate(478 20) scale(.8)"><path d="M20 56c3-10 3-18 1-27M34 56c-3-9-3-18 0-27M14 57c8-2 18-2 27 0"/><path d="M20 30C8 32 2 24 7 17 4 8 13 2 20 6c5-7 17-6 20 1 9-1 14 8 9 15 2 7-7 11-14 8-5 3-11 3-15 0z"/><path d="M62 24v-14l9-2v13M62 24a3 2.4 0 1 1-1-2M71 21a3 2.4 0 1 1-1-2M82 34v-11M82 34a3 2.400 0 1 1-1-2"/></g><g transform="translate(414 30) scale(.9)"><path d="M4 30C2 14 14 6 26 8c13 1 20 11 18 22zM14 10l1-8 6 6M12 20q3 3 6 0M22 20q3 3 6 0"/><path d="M50 10h6l-6 7h6M61 1h5l-5 6h5"/></g></g>';
/** 整张羊皮书；前 n 个洞已经补好，now = 正在补的洞（边上发亮） */
export function letterSvg(n: number, now = -1) {
  const s = WORDS.map((w, i) => {
    const at = `transform="rotate(${w.r.toFixed(2)} ${w.x.toFixed(1)} ${w.y.toFixed(1)})"`, dot = DOT[i] ? `<text x="${(w.x + w.w + 6).toFixed(1)}" y="${w.y.toFixed(1)}">${DOT[i]}</text>` : ''; if (w.hole < 0) return `<text x="${w.x.toFixed(1)}" y="${w.y.toFixed(1)}" ${at}>${w.t}</text>`;
    const d = rip(w.x - 5, w.y - 25, w.w + 10, 35, w.hole + 1); if (w.hole >= n) return `<path d="${d}" fill="${w.hole === now ? '#fff3c4' : '#5b4630'}" stroke="${w.hole === now ? '#e08a00' : '#3f2c18'}" stroke-width="${w.hole === now ? 3 : 1.5}"${w.hole === now ? '' : ' fill-opacity=".72"'}/>${dot}`;
    return `<path d="${d}" fill="#f6e2b4" stroke="#a87a42" stroke-width="1.5"/><text x="${w.x.toFixed(1)}" y="${w.y.toFixed(1)}" ${at} fill="#7a2f0a">${w.t}</text>${dot}`;
  }).join('');
  return `<svg viewBox="0 0 640 360" style="display:block;width:auto;max-width:100%;height:auto;max-height:38vh;margin:0 auto 8px;filter:drop-shadow(0 3px 4px rgba(60,40,10,.35))" role="img" aria-label="手写的英文信"><image href="${PAPER_URL}" width="640" height="360"/><g font-family="${INK},cursive" font-size="${FS}" fill="#432710" style="font-kerning:none">${s}<text x="588" y="307" text-anchor="end" font-size="24">${SIGN}</text></g>${SKETCH}</svg>`;
}

export class Gate implements Part {
  stages: Part['stages'] = ['gate']; private leaf: THREE.Group[] = []; private wall: RAPIER.Collider | null = null; private k = 0; private n = 0; private t = 0; private wrong: string[] = []; private dead = false; private cv = document.createElement('canvas'); private tex: THREE.CanvasTexture;
  constructor(private P: Ch5Play) {
    const [x, z] = DOOR, W = 1.25;
    for (const s of [-1, 1]) {
      const g = new THREE.Group(); g.position.set(x + s * W, 0, z); P.root.add(g); this.leaf.push(g); for (let i = 0; i < 4; i++) { const h = 1.86 - (3 - i) * 0.05 + (i === 0 ? -0.08 : 0); P.box(-s * (0.16 + i * 0.31), h / 2 + 0.06, 0, 0.29, h, 0.09, i % 2 ? 0x8a6244 : 0x7d583d, 0, g); } for (const y of [0.45, 1.4]) P.box(-s * 0.62, y, 0.07, 1.16, 0.12, 0.06, 0x5f4330, 0, g); P.box(-s * 1.1, 0.98, 0.1, 0.1, 0.22, 0.06, 0xc9a15a, 0, g); P.merge(g);
      P.still(P.box(x + s * W, 1.02, z, 0.16, 2.04, 0.16, 0x5f4330)); for (let i = 0; i < 6; i++) P.still(P.mesh(new THREE.CylinderGeometry(0.075, 0.075, 1.5 + (i % 2) * 0.12, 8), P.std(i % 2 ? 0xa9c06a : 0x98b05c), x + s * (W + 0.2 + i * 0.19), 0.78, z)); P.still(P.box(x + s * (W + 0.66), 1.12, z + 0.08, 1.25, 0.07, 0.05, 0x5f4330)); P.col(x + s * (W + 0.64), 1, z, 1.3, 2, 0.3);
    }
    // 门边的旧书架：斜斜的板子上摊着一本羊皮书
    const [sx, sz] = BOOK, g = new THREE.Group(); g.position.set(sx, 0, sz); g.rotation.y = -0.16; P.root.add(g); for (const q of [-0.55, 0.55]) { P.box(q, 0.44, -0.16, 0.11, 0.9, 0.11, 0x5f4330, 0, g); P.box(q, 0.05, -0.05, 0.14, 0.1, 0.7, 0x5f4330, 0, g); } P.box(0, 0.34, -0.16, 1.1, 0.09, 0.07, 0x6f4f37, 0, g);
    const top = new THREE.Group(); top.position.set(0, 0.98, 0); top.rotation.x = 0.62; g.add(top); P.box(0, -0.05, 0, 1.72, 0.07, 1.06, 0x6f4f37, 0, top); P.box(0, 0.02, 0.51, 1.72, 0.1, 0.05, 0x5f4330, 0, top); P.box(0, 0.005, -0.02, 1.6, 0.05, 0.94, 0x4a2a1a, 0, top); P.merge(g);
    this.cv.width = 1024; this.cv.height = 576; this.tex = P.track(new THREE.CanvasTexture(this.cv)); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4; const f = P.mesh(new THREE.PlaneGeometry(1.56, 0.88), P.track(new THREE.MeshStandardMaterial({ map: this.tex, transparent: true, roughness: 1 })), 0, 0.036, -0.02, top); f.rotation.x = -Math.PI / 2; f.castShadow = false; P.col(sx, 0.6, sz, 1.7, 1.2, 0.8, -0.16); this.draw();
  }
  private get open() { return this.P.past('gate'); }
  /** 场景里那本书上的字 */
  private draw() {
    void load().then((im) => {
      if (this.dead) return; const n = this.P.s.words, c = this.cv.getContext('2d')!; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 1024, 576); c.scale(1.6, 1.6); c.drawImage(im, 0, 0, 640, 360); c.textBaseline = 'alphabetic'; c.font = `${FS}px ${INK}`; c.fillStyle = '#432710';
      WORDS.forEach((w, i) => { if (w.hole >= 0) { const p = new Path2D(rip(w.x - 5, w.y - 25, w.w + 10, 35, w.hole + 1)); c.fillStyle = w.hole < n ? '#f6e2b4' : '#4a3320'; c.fill(p); c.fillStyle = '#432710'; if (DOT[i]) c.fillText(DOT[i], w.x + w.w + 6, w.y); if (w.hole >= n) return; c.fillStyle = '#7a2f0a'; } c.fillText(w.t, w.x, w.y); c.fillStyle = '#432710'; });
      c.font = `24px ${INK}`; c.textAlign = 'right'; c.fillText(SIGN, 588, 307); c.textAlign = 'left'; this.tex.needsUpdate = true;
    }).catch(() => { ready = null; });
  }
  dispose() { this.dead = true; }
  restore() { this.n = 0; this.t = 0; this.wrong = []; this.k = this.open ? 1 : 0; this.draw(); this.shut(); }
  private shut() { if (this.open) { this.P.uncol(this.wall); this.wall = null; } else this.wall ??= this.P.col(DOOR[0], 1, DOOR[1], 2.6, 2, 0.3); }
  private get nearBook() { return this.P.dist([BOOK[0], BOOK[1] + 0.8]) < 1.9; }
  private get nearDoor() { return this.P.dist(DOOR) < 2.3; }
  update(dt: number) {
    const P = this.P, s = P.s, w = P.g.active; if (P.busy || P.panelOpen) return;
    if (s.words < HOLE_N) { if (this.nearDoor || P.dist(BOOK) < 4) P.then(w, '门关着。旁边放着一本好旧的书！', 2.8, 'gate0'); return; }
    if (!this.n) return; this.t += dt; const v = Math.hypot(P.g.leader.vel.x, P.g.leader.vel.z); if (P.running) return this.again('羊皮书上写着：不要跑！');
    if (this.n < 3) { if (this.t > 3.5) this.again(`才敲了${['', '一', '两'][this.n]}下。从头再敲。`); return; }
    if (this.t > 0.5 && v > 0.4) return this.again('差一点！安静地等，别走开。'); P.bar('嘘……安静地等', this.t / 2.4, w); if (this.t > 2.4) this.answer();
  }
  private again(t: string) { const P = this.P; this.n = 0; this.t = 0; P.bar(null); P.err(); P.snd.soft(); P.now(P.g.active, t, 2.2); }
  private knock() { const P = this.P; if (this.n >= 3) { this.again('多敲了一下，门没有声音。再来。'); return; } this.n++; this.t = 0; P.snd.knock({ at: DOOR }); P.fx.ring(DOOR[0], DOOR[1] + 0.3, 1, { y: 1.1 }); P.g.leader.faceTo(P.W(DOOR[0], DOOR[1])); }
  /** 门里也敲三下，然后打开 */
  private answer() {
    const P = this.P, tap = () => { P.snd.knock({ at: [DOOR[0], DOOR[1] - 1.5], vol: 0.8 }); P.fx.ring(DOOR[0], DOOR[1] - 0.6, 0, { y: 1.1 }); }; this.n = 0; P.bar(null); P.g.ui.clearLines(); P.now(null, '（咚，咚，咚。门里也敲了三下！）', 2.2);
    P.play([[0.3, tap], [0.85, tap], [1.4, tap], [2.4, () => { P.goto('pipes'); this.shut(); P.snd.good(); P.snd.door({ at: DOOR }); P.fx.gust([0, -1], 1.6); P.now('oudi', '门开了！羊皮书说得对！', 2); P.talk([['paipai', '门里的人是谁呀？……没有人。', 2.4], ['beibei', '会不会是大树在回答我们？', 2.4], ['hanhan', '前面有块空地，中间有一座石头琴。', 2.8], ['paipai', '旁边三棵樱花树上的竹管，也不响了。', 2.6]]); }]]);
  }
  // ---------- 读羊皮书 ----------
  private read(msg = '', done = false) {
    const P = this.P, s = P.s, i = s.words, close = () => { P.snd.hush(); P.closePanel(); }, say = (t: string) => seen(`<b>欧弟：</b>${t}`);
    P.snd.page(); const bad = this.wrong[this.wrong.length - 1]; P.snd.tell('oudi', i >= HOLE_N ? [...(msg ? [msg] : []), ...LETTER_ZH.split('。').filter(Boolean).map((t) => t + '。')] : bad ? [`${bad}，${MEAN[bad]}。`] : [...(msg ? [msg] : []), HOLES[i].ask]);
    if (i >= HOLE_N) {
      P.panel('羊皮书', letterSvg(HOLE_N) + say((msg ? msg + '<br>' : '') + LETTER_ZH) + '<div class="row end"><button data-a="go">照着做</button></div>', { go: () => { close(); if (done) P.talk([['oudi', '羊皮书没写名字，只写：比你们先来的人。', 2.6], ['beibei', '大树的歌丢了……我们帮它找回来。', 2.8], ['hanhan', '欧弟，你怎么看得懂英文？', 2.2], ['oudi', '看球赛学的呀！', 2]]); } }); return;
    }
    const H = HOLES[i], left = SCRAPS.filter((w) => !HOLES.slice(0, i).some((h) => h.word === w));
    P.panel(`羊皮书 · ${i + 1}/${HOLE_N} 哪片碎纸能补上这个洞`, letterSvg(i, i) + say(`${msg ? msg + '<br>' : ''}<span style="letter-spacing:.02em">${H.en}</span>${msg && this.wrong.length ? '' : `<br>${H.ask}`}`) + `<div class="cards tx" style="--n:4">${left.map((w, k) => `<button data-a="w${SCRAPS.indexOf(w)}"${this.wrong.includes(w) ? ' disabled' : ''}><kbd class="kn">${k + 1}</kbd><span style="font:400 1.5em/1 ${INK},cursive;color:#5a2c10;margin:0 -10px 0 -8px;white-space:nowrap">${w}</span></button>`).join('')}<button data-a="close"><kbd class="kn">${left.length + 1}</kbd>先不读</button></div>`, { close, ...Object.fromEntries(left.map((w) => ['w' + SCRAPS.indexOf(w), () => {
      if (w !== H.word) { this.wrong.push(w); P.snd.soft(); this.read(why(i, w)); return; } this.wrong = []; s.words++; P.save(); P.progress(); this.draw(); P.snd.good(); this.read(H.ok, s.words >= HOLE_N);
    }])) });
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active;
    if (this.nearBook) { if (w === 'oudi' || s.words >= HOLE_N) { this.read(); return true; } P.now(w, ({ hanhan: '是手写的英文，弯弯的。欧弟看得懂！', beibei: '纸又黄又脆……让欧弟来看看。', paipai: '书破了五个洞。英文要问欧弟！' } as Partial<Record<CharId, string>>)[w] ?? '是英文。让欧弟来看看。', 2.6); return true; }
    if (!this.nearDoor) return false; if (s.words < HOLE_N) { P.now(w, '推不开。先看看旁边的书架。', 2.2); P.err(); return true; } this.knock(); return true;
  }
  /** 还在找风铃的时候就走到门这里来了 */
  free() { const P = this.P; if (P.s.stage !== 'bells' || !(this.nearDoor || this.nearBook)) return false; P.now(P.g.active, '雾太浓了，先把风铃都找到。', 2.2); return true; }
  anim(dt: number) { const to = this.open ? 1 : 0; this.k += Math.max(-dt, Math.min(dt * 0.8, to - this.k)); const e = this.k * this.k * (3 - 2 * this.k); this.leaf.forEach((g, i) => { g.rotation.y = (i ? 1 : -1) * -1.7 * e; }); }
  step(): Step { return this.P.s.words < HOLE_N ? 'read' : 'knock'; }
  target(st: Step): XZ | null { return st === 'read' ? [BOOK[0], BOOK[1] + 1] : [DOOR[0], DOOR[1] + 1]; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'read') return { title: '读懂羊皮书', tip: this.nearBook ? P.next('oudi', '按 [E] 读羊皮书') : '走到木门旁边的书架', n: [s.words, HOLE_N, '补好'] };
    return { title: '照羊皮书说的做', tip: this.n >= 3 ? '安静地等，别走开' : this.nearDoor ? '按 [E] 敲门' : '走到木门前面', list: DO.map((text, i) => ({ done: i === 1 && this.n >= 3, text })) };
  }
  keys(k: [string, string][]) { if (this.nearBook) k.push(['E', '读羊皮书']); else if (this.nearDoor) k.push(['E', this.P.s.words < HOLE_N ? '推门' : '敲门']); }
}
