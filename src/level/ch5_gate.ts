// 旧石碑和木门（用户 12-26 09:28 加的）：以前来过的人在石碑上留了三行英文，有的字母磨掉了。只有欧弟看得懂。
// 看剩下的字母、格子数和旁边刻的小画，把三个词补齐；再照石碑说的做：不要跑、敲三下、停下来听。门里也敲三下，门就开了。
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import type { CharId } from '../data/characters';
import { option, type Task } from '../ui2/ui2';
import { seen } from '../ui2/chapter_ui';
import type { Ch5Play } from './chapter5_play';
import { DOOR, TABLET, type XZ } from './ch5_layout';
import type { Part, Step } from './ch5_state';

/** 每行：原文（word 是磨掉的那个词，只剩第一个字母）、意思、三个可选的词、选了以后欧弟怎么念 */
export const LINES: { text: string; word: string; zh: string; pick: string[]; say: Record<string, string> }[] = [
  { text: 'DO NOT RUN', word: 'RUN', zh: '不要跑', pick: ['EAT', 'RUN', 'SIT'], say: { EAT: '「不要吃」？我又没想吃它！', SIT: '「不要坐」？可是开头是 R 呀。', RUN: '对上了！这一行是：不要跑！' } },
  { text: 'KNOCK THREE TIMES', word: 'THREE', zh: '敲三下', pick: ['TWO', 'TEN', 'THREE'], say: { TWO: '「敲两下」？可是有五个格子。', TEN: '「敲十下」？手会痛的！', THREE: '对上了！这一行是：敲三下！' } },
  { text: 'STOP AND LISTEN', word: 'LISTEN', zh: '停下来听', pick: ['LISTEN', 'LOOK', 'LAUGH'], say: { LOOK: '「停下来看」？可是画的是耳朵。', LAUGH: '「停下来笑」？哈哈，格子不够！', LISTEN: '对上了！这一行是：停下来听！' } },
];
const ART = [
  '<circle cx="34" cy="9" r="6"/><path d="M31 17L23 30l10 7-4 14M23 30L10 36M29 21l-11-1-5 8M30 21l8 7 8-3"/><path d="M2 14h9M0 23h7" stroke-width="3"/>',
  '<path d="M9 52V14Q9 3 26 3T43 14V52z"/><path d="M19 18v18M26 18v18M33 18v18" stroke-width="5"/>',
  '<path d="M12 24C10 9 20 2 29 3c10 1 16 11 11 21-4 8-8 9-9 16-1 8-11 11-15 4"/><path d="M20 22c0-8 5-11 9-10 6 1 6 8 2 12-3 3-6 4-5 8" stroke-width="3"/><path d="M50 10q6 9 0 20M56 5q9 14 0 30" stroke-width="3"/>',
];
const CW = 26;
/** 石碑：每个字母占一格。前 n 行已经补好；now = 正在补的那一行（格子发亮） */
export function tabletSvg(n: number, now = -1) {
  const row = (i: number) => {
    const L = LINES[i], at = L.text.indexOf(L.word), y = 58 + i * 58; let s = '';
    [...L.text].forEach((c, k) => {
      if (c === ' ') return; const x = 34 + k * CW, gap = k >= at && k < at + L.word.length, ok = i < n, first = k === at, on = i === now;
      if (gap && !ok) s += `<rect x="${x + 1.5}" y="${y - 27}" width="${CW - 3}" height="35" rx="5" fill="${on ? '#fff1b8' : '#a9ada6'}" stroke="${on ? '#d98a00' : '#8a9088'}" stroke-width="2"${on ? '' : ' stroke-dasharray="4 4"'}/>`;
      if (!gap || ok || first) s += `<text x="${x + CW / 2}" y="${y}" fill="${gap && ok ? '#b4540a' : gap && on ? '#7a4a00' : '#33413b'}">${c}</text>`;
    });
    return s + `<g transform="translate(492 ${y - 42}) scale(.92)" fill="none" stroke="#4b5a53" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${ART[i]}</g>`;
  };
  return `<svg viewBox="0 0 580 252" width="470"><path d="M14 34Q18 8 60 9L520 5q46 2 50 40l5 150q-2 48-46 50L52 248q-40-2-45-44z" fill="#c6cac2" stroke="#8d948c" stroke-width="4"/><path d="M470 6l-9 13 6 9M12 150l12 5-3 11" fill="none" stroke="#8d948c" stroke-width="3"/><g font-family="'QHD Round',sans-serif" font-weight="700" font-size="28" text-anchor="middle">${[0, 1, 2].map(row).join('')}<text x="290" y="228" font-size="19" fill="#5b6961" letter-spacing="3">FROM A FRIEND</text></g></svg>`;
}

export class Gate implements Part {
  stages: Part['stages'] = ['gate']; private leaf: THREE.Group[] = []; private wall: RAPIER.Collider | null = null; private k = 0; private n = 0; private t = 0; private wrong: string[] = []; private drawn = -1; private cv = document.createElement('canvas'); private tex: THREE.CanvasTexture;
  constructor(private P: Ch5Play) {
    const [x, z] = DOOR, W = 1.25;
    for (const s of [-1, 1]) {
      const g = new THREE.Group(); g.position.set(x + s * W, 0, z); P.root.add(g); this.leaf.push(g); for (let i = 0; i < 4; i++) { const h = 1.86 - (3 - i) * 0.05 + (i === 0 ? -0.08 : 0); P.box(-s * (0.16 + i * 0.31), h / 2 + 0.06, 0, 0.29, h, 0.09, i % 2 ? 0x8a6244 : 0x7d583d, 0, g); } for (const y of [0.45, 1.4]) P.box(-s * 0.62, y, 0.07, 1.16, 0.12, 0.06, 0x5f4330, 0, g); P.box(-s * 1.1, 0.98, 0.1, 0.1, 0.22, 0.06, 0xc9a15a, 0, g); P.merge(g);
      P.still(P.box(x + s * W, 1.02, z, 0.16, 2.04, 0.16, 0x5f4330)); for (let i = 0; i < 6; i++) P.still(P.mesh(new THREE.CylinderGeometry(0.075, 0.075, 1.5 + (i % 2) * 0.12, 8), P.std(i % 2 ? 0xa9c06a : 0x98b05c), x + s * (W + 0.2 + i * 0.19), 0.78, z)); P.still(P.box(x + s * (W + 0.66), 1.12, z + 0.08, 1.25, 0.07, 0.05, 0x5f4330)); P.col(x + s * (W + 0.64), 1, z, 1.3, 2, 0.3);
    }
    const [sx, sz] = TABLET, g = new THREE.Group(); g.position.set(sx, 0, sz); g.rotation.y = -0.18; P.root.add(g); const st = P.mesh(new THREE.BoxGeometry(1.9, 1.3, 0.34), P.std(0xb4b9b0), 0, 0.72, 0, g); st.rotation.x = -0.08; P.box(0, 0.09, 0.05, 2.15, 0.2, 0.7, 0x8f958c, 0, g); P.box(-0.7, 1.33, 0, 0.5, 0.12, 0.3, 0x7f9a62, 0, g); P.merge(g);
    this.cv.width = 580; this.cv.height = 384; this.tex = P.track(new THREE.CanvasTexture(this.cv)); this.tex.colorSpace = THREE.SRGBColorSpace; const f = P.mesh(new THREE.PlaneGeometry(1.8, 1.19), P.track(new THREE.MeshStandardMaterial({ map: this.tex, transparent: true, roughness: 1 })), 0, 0.735, 0.18, g); f.rotation.x = -0.08; f.castShadow = false; P.col(sx, 0.7, sz, 1.9, 1.4, 0.5, -0.18); this.draw();
  }
  private get open() { return this.P.past('gate'); }
  /** 场景里那块石碑上的字：补好的词是金色的 */
  private draw() {
    const n = this.P.s.words, c = this.cv.getContext('2d')!; if (n === this.drawn) return; this.drawn = n; c.clearRect(0, 0, 580, 384); c.font = '700 40px "QHD Round",sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    LINES.forEach((L, i) => { const at = L.text.indexOf(L.word), cw = 32, x0 = 290 - (L.text.length * cw) / 2, y = 78 + i * 88; [...L.text].forEach((ch, k) => { if (ch === ' ') return; const gap = k >= at && k < at + L.word.length, x = x0 + (k + 0.5) * cw; if (gap && i >= n && k > at) { c.strokeStyle = 'rgba(70,82,76,.5)'; c.lineWidth = 3; c.strokeRect(x - 12, y - 18, 24, 36); return; } c.fillStyle = gap && i < n ? '#b4540a' : '#36443e'; c.fillText(ch, x, y); }); });
    c.font = '700 26px "QHD Round",sans-serif'; c.fillStyle = '#5b6961'; c.fillText('FROM A FRIEND', 290, 344); this.tex.needsUpdate = true;
  }
  restore() { this.n = 0; this.t = 0; this.wrong = []; this.k = this.open ? 1 : 0; this.draw(); this.shut(); }
  private shut() { if (this.open) { this.P.uncol(this.wall); this.wall = null; } else this.wall ??= this.P.col(DOOR[0], 1, DOOR[1], 2.6, 2, 0.3); }
  private get nearStone() { return this.P.dist([TABLET[0], TABLET[1] + 0.7]) < 1.9; }
  private get nearDoor() { return this.P.dist(DOOR) < 2.3; }
  update(dt: number) {
    const P = this.P, s = P.s, w = P.g.active; if (P.busy || P.panelOpen) return;
    if (s.words < 3) { if (this.nearDoor || P.dist(TABLET) < 4) P.then(w, '门关着。旁边有块旧石碑，上面有字！', 2.8, 'gate0'); return; }
    if (!this.n) return; this.t += dt; const v = Math.hypot(P.g.leader.vel.x, P.g.leader.vel.z); if (P.running) return this.again('石碑上写着：不要跑！');
    if (this.n < 3) { if (this.t > 3.5) this.again(`才敲了 ${this.n} 下。从头再敲。`); return; }
    if (this.t > 0.5 && v > 0.4) return this.again('差一点！站着别动，听一听。'); P.bar('嘘……听一听', this.t / 2.4, w); if (this.t > 2.4) this.answer();
  }
  private again(t: string) { const P = this.P; this.n = 0; this.t = 0; P.bar(null); P.err(); P.snd.soft(); P.now(P.g.active, t, 2.2); }
  private knock() { const P = this.P; if (this.n >= 3) { this.again('多敲了一下，门没有声音。再来。'); return; } this.n++; this.t = 0; P.snd.knock({ at: DOOR }); P.fx.ring(DOOR[0], DOOR[1] + 0.3, 1, { y: 1.1 }); P.g.leader.faceTo(P.W(DOOR[0], DOOR[1])); }
  /** 门里也敲三下，然后打开 */
  private answer() {
    const P = this.P, tap = () => { P.snd.knock({ at: [DOOR[0], DOOR[1] - 1.5], vol: 0.8 }); P.fx.ring(DOOR[0], DOOR[1] - 0.6, 0, { y: 1.1 }); }; this.n = 0; P.bar(null); P.g.ui.clearLines(); P.now(null, '（咚，咚，咚。门里也敲了三下！）', 2.2);
    P.play([[0.3, tap], [0.85, tap], [1.4, tap], [2.4, () => { P.goto('pipes'); this.shut(); P.snd.good(); P.fx.gust([0, -1], 1.6); P.now('oudi', '门开了！石碑说得对！', 2); P.talk([['paipai', '门里的人是谁呀？……没有人。', 2.4], ['hanhan', '前面有块空地，中间有一座石头琴。', 2.8]]); }]]);
  }
  // ---------- 读石碑 ----------
  private read(msg = '', done = false) {
    const P = this.P, s = P.s, i = s.words, close = () => P.closePanel();
    if (i >= 3) {
      P.panel('旧石碑', `<p class="q">石碑读完了：${LINES.map((l) => l.zh).join('，')}。</p><div class="fig">${tabletSvg(3)}</div>` + (msg ? seen(`欧弟：${msg}`) : '') + '<div class="row end"><button data-a="go">照着做</button></div>', { go: () => { close(); if (done) P.talk([['oudi', '最后写着：来自一个朋友。', 2.4], ['paipai', '以前也有人来过这里！', 2.2], ['hanhan', '欧弟，你怎么看得懂英文？', 2.2], ['oudi', '看球赛学的呀！', 2]]); } }); return;
    }
    const L = LINES[i], say = msg || ['有的字母磨掉了。看看旁边刻的小画！', '数一数，磨掉的词有几个格子？', '就剩最后一行啦！'][i];
    P.panel(`旧石碑 · ${i + 1}/3 哪个词放得进去`, `<div class="fig">${tabletSvg(i, i)}</div>${seen(`欧弟：${say}`)}` + L.pick.map((w, k) => { const o = option('w' + k, k + 1, w); return this.wrong.includes(w) ? o.replace('<button ', '<button disabled ') : o; }).join('') + '<div class="row end"><button class="alt" data-a="close">先不读</button></div>', { close, ...Object.fromEntries(L.pick.map((w, k) => ['w' + k, () => {
      if (w !== L.word) { this.wrong.push(w); P.snd.soft(); this.read(L.say[w]); return; } this.wrong = []; s.words++; P.save(); P.progress(); this.draw(); P.snd.good(); this.read(L.say[w] + ['', '下一行，数一数有几个格子。', '只剩最后一行啦！', ''][s.words], s.words >= 3);
    }])) });
  }
  e() {
    const P = this.P, s = P.s, w = P.g.active;
    if (this.nearStone) { if (w === 'oudi' || s.words >= 3) { this.read(); return true; } P.now(w, ({ hanhan: '是英文，还缺了好多字母。欧弟看得懂！', beibei: '字磨得好浅……让欧弟来看看。', paipai: '旁边刻着小画。英文要问欧弟！' } as Partial<Record<CharId, string>>)[w] ?? '是英文。让欧弟来看看。', 2.6); return true; }
    if (!this.nearDoor) return false; if (s.words < 3) { P.now(w, '推不开。先看看旁边的旧石碑。', 2.2); P.err(); return true; } this.knock(); return true;
  }
  /** 还在找风铃的时候就走到门这里来了 */
  free() { const P = this.P; if (P.s.stage !== 'bells' || !(this.nearDoor || this.nearStone)) return false; P.now(P.g.active, '雾太浓了，先把风铃都找到。', 2.2); return true; }
  anim(dt: number) { const to = this.open ? 1 : 0; this.k += Math.max(-dt, Math.min(dt * 0.8, to - this.k)); const e = this.k * this.k * (3 - 2 * this.k); this.leaf.forEach((g, i) => { g.rotation.y = (i ? 1 : -1) * -1.7 * e; }); }
  step(): Step { return this.P.s.words < 3 ? 'read' : 'knock'; }
  target(st: Step): XZ | null { return st === 'read' ? [TABLET[0], TABLET[1] + 0.9] : [DOOR[0], DOOR[1] + 1]; }
  task(st: Step): Task {
    const P = this.P, s = P.s; if (st === 'read') return { title: '读懂旧石碑', tip: this.nearStone ? P.next('oudi', '按 [E] 读石碑') : '走到木门旁边的旧石碑', n: [s.words, 3, '补好'] };
    return { title: '照石碑说的做', tip: this.n >= 3 ? '站着别动，听一听' : this.nearDoor ? '按 [E] 敲门' : '走到木门前面', list: LINES.map((l, i) => ({ done: i === 1 && this.n >= 3, text: l.zh })) };
  }
  keys(k: [string, string][]) { if (this.nearStone) k.push(['E', '读石碑']); else if (this.nearDoor) k.push(['E', this.P.s.words < 3 ? '推门' : '敲门']); }
}
