// 第一章的界面：照《界面与文字标准 v1》（剪纸贴纸风，公用代码在 src/ui2/）。
// 任务卡永远告诉孩子「下一步谁做、按哪个键」；按键条只写现在能用的键；口令、限时、面板、结算都用公用的那一套。
// 有配音的台词不在这里，一个字都不改；这里只有界面上的字。
import * as THREE from 'three';
import { addPic, closePanel, finale, MAP_BTN, menuTool, openPanel, pic, tool, type Task } from '../ui2/ui2';
import { chapterOpen, jumpHtml, Tags, TRIAL } from '../ui2/chapter_ui';
import { CHARS, type CharId } from '../data/characters';
import type { ItemId, Pad } from './chapter1';
import type { Game } from '../game';
import { jumpNames, jumpTo } from './ch1_jump';
import { notesHtml } from './ch1_notes';

// 物品和机关的小图（48×40，两色平涂）：背包、机关面板、结算用同一张
const HK = (x: number, y: number, s: number) => `<g transform="translate(${x} ${y}) scale(${s})" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M10 8v11c0 11 15 11 15 1v-3" stroke="#4d5a60" stroke-width="6.5"/><path d="M10 8v11c0 11 15 11 15 1v-3" stroke="#a5b1b6" stroke-width="3"/><circle cx="10" cy="5.500" r="3.600" stroke="#4d5a60" stroke-width="3"/></g>`;
const LEAF = (x: number, y: number, r: number, c = '#5da23c') => `<path transform="translate(${x} ${y}) rotate(${r})" d="M0 0C3-5 9-5 12 0 9 5 3 5 0 0z" fill="${c}" stroke="#2f6b2c" stroke-width="1.3"/>`;
addPic({
  hook: HK(7, 3, 1.02),
  vine: ['#4b5f22', '#93ad4a'].map((c, i) => `<path d="M35 31c-6 5-18 6-24 1C4 26 8 12 21 10s22 9 15 17-19 5-19-3 9-9 13-5" fill="none" stroke="${c}" stroke-width="${i ? 3.4 : 6.6}" stroke-linecap="round"/>`).join('') + LEAF(34, 12, -42) + LEAF(35, 31, 12),
  hookrope: `<ellipse cx="29" cy="14" rx="13" ry="9.500" fill="none" stroke="#7d5a24" stroke-width="7"/><ellipse cx="29" cy="14" rx="13" ry="9.500" fill="none" stroke="#d3a14f" stroke-width="4.400" stroke-dasharray="4 2.2"/><path d="M17 17c-3 1-4 3-4 5" fill="none" stroke="#7d5a24" stroke-width="5" stroke-linecap="round"/>${HK(5, 18, .74)}`,
  winch: '<path d="M7 36V17l5-4v23zM36 36V13l5 4v19z" fill="#7a4d26"/><rect x="10" y="14" width="28" height="15" rx="5" fill="#c98f4e"/><path d="M16 14v15M21 14v15M26 14v15M31 14v15" stroke="#8a5526" stroke-width="2.200"/><path d="M41 21h4v-9" fill="none" stroke="#4d5a60" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
  weight: '<path d="M24 3v9" stroke="#8a5526" stroke-width="3"/><path d="M17 13c0-4 3-6 7-6s7 2 7 6" fill="none" stroke="#4d5a60" stroke-width="3"/><path d="M9 14h30l3 21H6z" fill="#74828a" stroke="#3a464b" stroke-width="2.200" stroke-linejoin="round"/><path d="M10 15h28l.7 5H9.300z" fill="#a3b0b4"/><path d="M14 27h8M27 31h7" stroke="#46535a" stroke-width="2.200" stroke-linecap="round"/>',
  clip: '<path d="M10 23c0-5 6-8 14-8s14 3 14 8" fill="none" stroke="#b97a00" stroke-width="7"/><path d="M10 23c0-5 6-8 14-8s14 3 14 8" fill="none" stroke="#ffc838" stroke-width="3.600"/><rect x="17" y="2" width="14" height="36" rx="3" fill="#8a5526"/><path d="M21 5v30M27 5v30" stroke="#a86c38" stroke-width="2"/><path d="M10 23c0 5 6 8 14 8s14-3 14-8" fill="none" stroke="#b97a00" stroke-width="7"/><path d="M10 23c0 5 6 8 14 8s14-3 14-8" fill="none" stroke="#ffc838" stroke-width="3.600"/><path d="M37 27c4 3 5 7 9 8" fill="none" stroke="#d3a14f" stroke-width="3.500" stroke-linecap="round"/>',
  gate: '<path d="M4 37V20C4 9 13 3 24 3s20 6 20 17v17H34V21c0-5-4-8-10-8s-10 3-10 8v16z" fill="#a9b2b4"/><path d="M14 9l4 6M34 9l-4 6M4 24h10M34 24h10M24 3v10" stroke="#6d797b" stroke-width="1.700"/><path d="M14 37V21c0-5 4-8 10-8s10 3 10 8v16z" fill="#dff0c8"/><path d="M5 18c4 1 5 5 3 9M43 17c-4 1-5 4-3 8" stroke="#3c8d4c" stroke-width="3" fill="none" stroke-linecap="round"/>',
  pinecone: '<path d="M24 5c9 3 12 11 11 19-1 8-6 12-11 12s-10-4-11-12C12 16 15 8 24 5z" fill="#6b3f1c"/><path d="M24 7l5 4-5 5-5-5zM17 13l5 4-4 6-5-5zM31 13l-5 4 4 6 5-5zM24 18l5 5-5 6-5-6zM16 25l5 3-2 5-5-4zM32 25l-5 3 2 5 5-4zM24 30l3 3-3 3-3-3z" fill="#c07f45" stroke="#6b3f1c" stroke-width="1.200" stroke-linejoin="round"/><path d="M24 6V2" stroke="#6b3f1c" stroke-width="3" stroke-linecap="round"/>',
  logs: '<g stroke="#7a4d26" stroke-width="2.200"><circle cx="13" cy="28" r="8.500" fill="#e9b978"/><circle cx="34" cy="28" r="8.500" fill="#e9b978"/><circle cx="23.500" cy="13" r="8.500" fill="#f0cd93"/></g><g fill="none" stroke="#b07a42" stroke-width="1.700"><circle cx="13" cy="28" r="4"/><circle cx="34" cy="28" r="4"/><circle cx="23.500" cy="13" r="4"/></g>',
  table: '<path d="M4 20h40v5H4z" fill="#c98f4e" stroke="#7a4d26" stroke-width="1.600"/><path d="M8 25l-2 12M40 25l2 12" stroke="#8a5526" stroke-width="4" stroke-linecap="round"/><path d="M11 9h12v11H11z" fill="#c9c2b4" stroke="#6d797b" stroke-width="1.800"/><path d="M23 14.500c5-4 9-4 13 0-4 4-8 4-13 0z" fill="none" stroke="#e8512b" stroke-width="2.200"/>',
  note: '<path d="M6 33C4 18 11 6 24 6s20 12 18 27c-8 4-28 4-36 0z" fill="#9aa5a6" stroke="#5f6c70" stroke-width="2"/><path d="M17 29C15 18 22 12 33 12c0 12-5 19-16 17z" fill="none" stroke="#3f4b4e" stroke-width="2.600" stroke-linejoin="round"/><path d="M17 29c4-6 8-9 12-12" stroke="#3f4b4e" stroke-width="2" fill="none" stroke-linecap="round"/>',
  scope: '<path d="M22 24L12 38M26 24l10 14M24 24v14" stroke="#8a5526" stroke-width="3" stroke-linecap="round"/><path d="M8 20L32 7l5 9-24 12z" fill="#c8733c" stroke="#7a4d26" stroke-width="1.800" stroke-linejoin="round"/><path d="M31 5l5-3 7 13-5 3z" fill="#ffc838" stroke="#8a5a00" stroke-width="1.800" stroke-linejoin="round"/><path d="M6 19l3-1 4 9-3 1z" fill="#ffc838" stroke="#8a5a00" stroke-width="1.600" stroke-linejoin="round"/>',
  nest: '<path d="M6 21h36c0 9-8 15-18 15S6 30 6 21z" fill="#a8743c" stroke="#5f3d1f" stroke-width="1.800"/><path d="M8 25h32M11 29.500h26M16 33h16" stroke="#6d4522" stroke-width="1.800"/><path d="M4 21c6-4 34-4 40 0" fill="none" stroke="#7d5a24" stroke-width="4" stroke-linecap="round"/><path d="M14.500 19c-.5-9 3-14.500 9.500-14.500S34 10 33.500 19z" fill="#fff3c4" stroke="#8a5a1c" stroke-width="1.600"/><path d="M15.300 11.500C16.500 6.500 19.500 4 24 4s7.500 2.500 8.700 7.500c-5-2.600-12.400-2.600-17.400 0z" fill="#5aa0d4" stroke="#2f6b9c" stroke-width="1.300"/><path d="M22 4.500l.5-3 1.500 2 1.500-2 .5 3z" fill="#8cc6ea"/><circle cx="19.500" cy="13.600" r="1.900" fill="#2a1a14"/><circle cx="28.500" cy="13.600" r="1.900" fill="#2a1a14"/><circle cx="20.100" cy="13" r=".6" fill="#fff"/><circle cx="29.100" cy="13" r=".6" fill="#fff"/><path d="M21.800 15.300h4.400L24 18.300z" fill="#ff9f2e" stroke="#b9650f" stroke-width=".8" stroke-linejoin="round"/>',
  squirrel: '<path d="M33 34C46 32 47 12 35 6c-4-2-8 0-8 3 8 1 9 9 3 14z" fill="#c8692a" stroke="#6b3412" stroke-width="1.800" stroke-linejoin="round"/><path d="M10 35c0-8 2-12 7-14-5-1-8-4-7-8 1-3 4-5 8-5l1-4 4 4c4 1 6 5 5 9-1 3-3 5-3 7 3 2 6 6 6 11z" fill="#dd8a43" stroke="#6b3412" stroke-width="1.800" stroke-linejoin="round"/><circle cx="17" cy="13" r="1.500" fill="#14342a"/><path d="M15 35c0-6 2-9 5-10 2 2 3 6 3 10z" fill="#fbe3c0"/>',
  bridge: '<path d="M5 34V9M43 34V9" stroke="#7a4d26" stroke-width="4" stroke-linecap="round"/><path d="M5 12c10 9 28 9 38 0" fill="none" stroke="#d3a14f" stroke-width="2.600"/><path d="M5 26c10 7 28 7 38 0" fill="none" stroke="#8a5526" stroke-width="6"/><path d="M12 28.500v-12M20 31V18.500M28 31V18.500M36 28.500v-12" stroke="#d3a14f" stroke-width="1.700"/><path d="M11 27l1 4M18 29.500l.5 4M25 30v4M32 29l-.5 4M38 26.500l-1 4" stroke="#e3b679" stroke-width="1.700"/>',
  deer: '<path d="M16 15C9 13 7 8 8 3M12 11C8 11 5 9 4 6M32 15c7-2 9-7 8-12M36 11c4 0 7-2 8-5" fill="none" stroke="#8a5526" stroke-width="3" stroke-linecap="round"/><path d="M13 19c-4-1-7 0-8 2 2 2 5 3 9 2zM35 19c4-1 7 0 8 2-2 2-5 3-9 2z" fill="#b3702f"/><path d="M24 12c7 0 11 4 11 9 0 7-6 16-11 16S13 28 13 21c0-5 4-9 11-9z" fill="#c8813c"/><path d="M24 25c4 0 6 3 6 6s-3 6-6 6-6-3-6-6 2-6 6-6z" fill="#f3dcb4"/><circle cx="18.500" cy="21.500" r="1.900" fill="#14342a"/><circle cx="29.500" cy="21.500" r="1.900" fill="#14342a"/><path d="M21.500 30h5l-2.500 3z" fill="#14342a"/><circle cx="8" cy="3.500" r="2.300" fill="#7fb24a"/><circle cx="40" cy="3.500" r="2.300" fill="#7fb24a"/>',
});
const ITEM: Record<ItemId, { name: string; icon: string; pic: string }> = { iron_hook: { name: '铁钩', icon: '', pic: 'hook' }, vine_rope: { name: '藤条', icon: '', pic: 'vine' }, hook_rope: { name: '钩绳', icon: '', pic: 'hookrope' }, pinecone: { name: '松果', icon: '', pic: 'pinecone' } };
const L_ = (done: boolean, text: string, who?: CharId | null) => ({ done, text, who: who ?? undefined });
const XZ = (p: THREE.Vector3, x: number, z: number) => Math.hypot(p.x - x, p.z - z);

let g_wait = '';
export class Ch1Hud {
  private el: HTMLDivElement | null = null; private tags = new Tags(() => Object.values(this.g.actors)); private hot = ''; private panelOn = false; private panelAt = new THREE.Vector3();
  constructor(private g: Game) { this.show(); }
  /** 第一章打开（开始、从第二章回来） */
  show() {
    const g = this.g; g.ui.theme(true);
    if (this.el) return; const d = this.el = document.createElement('div'); d.id = 'ch1hud'; d.className = 'qtools'; d.style.cssText = 'position:fixed;right:18px;bottom:18px;z-index:25;display:none;gap:10px';
    d.innerHTML = menuTool() + tool('data-h="notes"', 'book', '笔记', 'N') + tool('data-h="hint"', 'bulb', '提示', 'H') + (TRIAL ? tool('data-h="jump" title="试玩用：直接跳到某一段"', 'skip', '跳段').replace('class="tb"', 'class="tb sm"') : ''); d.addEventListener('mousedown', (e) => e.stopPropagation());
    d.addEventListener('click', (e) => { const b = (e.target as HTMLElement).closest('button'); if (!b?.dataset.h) return; e.stopPropagation(); if (b.dataset.h === 'notes') this.notes(); else if (b.dataset.h === 'jump') this.jump(); else g.hint(); b.blur(); });
    document.body.appendChild(d);
  }
  /** 去第二章：收起自己的按钮，喇叭还给页面 */
  hide() { this.closePanel(); this.tags.off(); g_wait = ''; const sb = document.getElementById('sndBtn'); if (sb && this.el?.contains(sb)) document.body.appendChild(sb); this.el?.remove(); this.el = null; }
  item(i: ItemId) { return ITEM[i]; }
  name(i: ItemId) { return ITEM[i].name; }
  get panelOpen() { return this.panelOn; }
  closePanel() { if (!this.panelOn) return; closePanel(); this.panelOn = false; (window as any).__qhdPanel = false; }
  /** 实验笔记：第 1 页小实验，第 2 页林子里的秘密 */
  notes(page = 0) { const g = this.g; if (this.panelOn || g.cinematic || g.x1.lock) return; const show = (p: number) => this.panel('实验笔记', notesHtml(g.x1, p) + '<div class="row end"><button data-a="close">合上笔记</button></div>', { p0: () => show(0), p1: () => show(1), close: () => this.closePanel() }); show(page); }
  /** 试玩用：跳到某一段 */
  private jump() { const g = this.g, L = jumpNames(), acts: Record<string, () => void> = { close: () => this.closePanel() }; if (this.panelOn || g.cinematic) return; L.forEach((_, i) => { acts['j' + i] = () => jumpTo(i, () => { g.noSave = true; }); }); this.panel('跳到某一段（试玩用）', jumpHtml('第一章', L).replace('再点「第一章」进来', '再点「继续冒险」进来'), acts); }
  panel(title: string, html: string, acts: Record<string, (el: HTMLElement) => void>, kind: 'leaf' | 'water' | 'fine' = 'leaf') { if (!this.panelOn) { (window as any).__qhdPanel = true; this.g.input.releaseLock?.(); } this.panelOn = true; openPanel('ch1panel', title, html, acts, kind); }

  /** 每帧：任务卡、按键条、名牌；喇叭按钮和提示按钮排在一起 */
  tick(onBridge: boolean) {
    const g = this.g, sb = document.getElementById('sndBtn'); if (this.el) { const on = !document.getElementById('objective')!.hidden; if ((this.el.style.display !== 'none') !== on) this.el.style.display = on ? 'flex' : 'none'; if (sb && on && sb.parentElement !== this.el) this.el.prepend(sb); }
    if (g.input.pressed('KeyN')) this.notes(); this.task(); this.keys();
    this.tags.tick(g.ui.current?.who, !this.panelOn && !g.cinematic && !g.x1.side.open);
    const W = g.wind; if (onBridge && W.phase !== 'calm') { const left = W.phase === 'warn' ? W.t + 2 : W.t; g.ui.gauge('paipai', '起风了，先别动', left / 3.4); document.getElementById('hold2')?.classList.add('rest'); this.windOn = true; } else if (this.windOn) { this.windOn = false; g.ui.gauge(null, null); }
  }
  private windOn = false;
  /** 苔鹿低头的几秒 */
  deer(left: number | null, low = false) { if (left === null) { if (this.deerOn) this.g.ui.gauge(null, null); this.deerOn = false; return; } this.deerOn = true; const near = XZ(this.g.leader.pos, .3, -83.2) < 2; this.g.ui.gauge('paipai', !low ? '它要低头了，准备好' : near ? '快取下断木！' : '快走到苔鹿面前！', left / 4, low && near ? 'E' : '', low && near); }
  private deerOn = false;

  // ---------- 左上任务卡 ----------
  /** 下一步该谁做：不是现在这个人就先换人 */
  private next(id: CharId, go: string) { const g = this.g; return g.active === id ? go : `按 [${g.squad.indexOf(id) + 1}] 换${CHARS[id].name}`; }
  private nearPad(list: Pad[], r: number) { const p = this.g.leader.pos; return list.some((k) => k.pos.distanceTo(p) < r); }
  private task() {
    const g = this.g, L = g.level, p = g.leader.pos, S = g.stage as number, has = (i: ItemId) => g.bag.includes(i), sh = '数到 1，就按 [E]', x = g.x1, fix = x.focus(), n3 = [(['rope', 'winch', 'weight'] as const).filter((f) => x.ok(f)).length, 3, '修好的机关'] as [number, number, string], own = x.task((id, go) => this.next(id, go)); let k: Task;
    if (own) k = own;
    else if (!g.gateOpen && S === 0) { const [a, b] = L.gate.pads; k = { title: '打开石门', list: [L_(!!a.occupant, '踩住左边的踏石', a.occupant), L_(!!b.occupant, '踩住右边的踏石', b.occupant)], tip: g.shout ? sh : a.occupant && b.occupant ? this.next('hanhan', '按 [F] 喊口令') : (g_wait = g.followers().find((q) => q.goal && [a, b].some((d) => q.goal!.distanceTo(d.pos) < .1))?.def.name ?? '') ? `等${g_wait}走过去` : this.next('hanhan', '按 [F] 派人去踩') }; }
    else if (S === 0) k = { title: '找到去吊桥的路', tip: XZ(p, 0, -11) < 7.5 ? this.next('paipai', '按 [Q] 举起放大镜') : '沿着小路，往前走' };
    else if (S === 1) k = { title: '藤蔓后面有路', tip: p.distanceTo(L.vine.pos) < 3 ? '按 [E] 拨开藤蔓' : '走到藤蔓前面' };
    else if (S === 2) k = { title: '推开巨石', tip: L.boulder.gone || L.boulder.progress >= .45 ? '巨石滚走了！' : this.next('tangtuan', this.nearBoulder() ? '按住 [E]，再按 [W] 推' : '走到巨石跟前') };
    else if (S === 3) k = { title: '石板上刻着什么？', tip: this.next('tangtuan', p.distanceTo(L.winch.pos) < 3 ? '按 [Q] 仔细看石板' : '走到石板旁边') };
    else if (S === 4 && fix) {
      const hk = has('iron_hook'), vn = has('vine_rope'), hr = has('hook_rope'), near = this.pickNear();
      k = { title: hr ? '装上钩绳' : '做一个钩绳', n: n3, list: hr ? undefined : [L_(hk, '找到铁钩'), L_(vn, '找到藤条'), L_(false, '在木盒里做钩绳')], tip: hr ? (this.atClip() ? '按 [E] 装上钩绳' : '去桥头，找断了的绳扣') : near ? '按 [E] 捡起来' : hk && vn ? (this.atBench() ? '按 [E] 做钩绳' : '去桥头，找插橙旗的木盒') : !hk ? '铁钩在悬崖边的木桩上' : '去刚才的藤蔓那里，找藤条' };
    } else if (S === 4) {
      const [w, c, r] = L.pads, busy = g.followers().filter((a) => a.goal || a.holding).length, all = !!(w.occupant && c.occupant && r.occupant);
      k = { title: '把吊桥升起来', list: [L_(!!w.occupant, '汤团守住绞盘', 'tangtuan'), L_(!!c.occupant, '守住配重石', c.occupant), L_(!!r.occupant, '守住绳扣', r.occupant)], tip: g.shout ? sh : all ? this.next('hanhan', '都站好了！按 [F] 喊口令') : this.next('hanhan', busy >= 2 ? '你也站进空着的圈里' : this.nearPad(L.pads.filter((q) => !q.occupant && !g.followers().some((a) => a.goal && a.goal.distanceTo(q.pos) < .1)), 3.2) ? '按 [F] 派人守这里' : '走到没人守的光圈旁') };
    } else if (S === 5) k = { title: '走过吊桥', tip: g.wind.phase !== 'calm' ? '松开按键，抓紧绳子' : p.z < -49 ? '起风了，就停下来' : '从桥头走上吊桥' };
    else if (S === 6) {
      const D = L.deerState, lure = L.lures.find((q) => q.occupant), calm = !!D.calmPad.occupant || (g.active === 'paipai' && XZ(p, .3, -83) < 2.4);
      k = { title: '帮苔鹿取下断木', list: [L_(!!lure || D.freed, '一个人站到苔花上', lure?.occupant), L_(calm || D.freed, '派派陪在它身边', 'paipai'), L_(D.freed, '取下鹿角上的断木')], tip: D.freed ? '它不疼了！' : lure && calm ? (D.low > .8 ? (XZ(p, .3, -83.2) < 2 ? '快！按 [E] 取下断木' : '快走到苔鹿面前') : '等苔鹿低下头') : this.next('hanhan', this.nearPad([...L.lures, D.calmPad].filter((q) => !q.occupant), 3.2) ? '按 [F] 派人过去' : '走到发光的圈旁边') };
    } else k = { title: '苔鹿让开了路' };
    this.hot = /\[(.+?)\]/.exec(k.tip ?? '')?.[1] ?? ''; g.ui.task(k);
  }
  private nearBoulder() { const B = this.g.level.boulder; return this.g.leader.pos.distanceTo(B.mesh.position) < B.radius + 1.3; }
  private pickNear() { const p = this.g.leader.pos; return this.g.level.pickups.find((k) => k.visible && !k.taken && XZ(p, k.pos.x, k.pos.z) < 1.6 && Math.abs(k.pos.y - p.y) < 1.2); }
  private atBench() { return this.g.leader.pos.distanceTo(this.g.level.workbench.pos) < 1.8; }
  private atClip() { return this.g.leader.pos.distanceTo(this.g.level.pads[2].pos) < 2; }

  // ---------- 左下按键条 ----------
  /** 现在按 E 会做什么（和 Game.interact 的条件一致）；旁边没有能动的东西就是空 */
  private eDo(): string {
    const g = this.g, L = g.level, p = g.leader.pos, S = g.stage as number;
    if (g.shout) return '动手'; const x = g.x1.eDo(); if (x) return x; if (this.pickNear()) return '捡起来';
    if (this.atBench() && g.bag.includes('iron_hook') && g.bag.includes('vine_rope')) return '做钩绳';
    if (S >= 4 && !L.ropeclipFix.fixed && g.bag.includes('hook_rope') && this.atClip()) return '装上钩绳';
    if (S === 6 && !L.deerState.freed && L.deerState.low > .8 && XZ(p, .3, -83.2) < 2) return '取下断木';
    if (S === 1 && p.distanceTo(L.vine.pos) < 3) return '拨开藤蔓'; if (S === 2 && g.active === 'tangtuan' && !L.boulder.gone && this.nearBoulder()) return '推巨石'; return '';
  }
  private keys() {
    const g = this.g, L = g.level, S = g.stage as number, k: [string, string][] = g.shout ? [] : g.x1.keys() ?? [['W A S D', '走'], ['Shift', '跑'], ['空格', '跳'], ['1 2 3', '换人']];
    if (g.active === 'paipai' && !g.x1.lock) k.push(['Q', g.observing ? '收起放大镜' : '放大镜']);
    if (g.active === 'tangtuan' && L.winch.mesh.visible && S >= 3 && g.leader.pos.distanceTo(L.winch.pos) < 3) k.push(['Q', '看石板']);
        const e = this.eDo(); if (e) k.push(['E', e]);
    if (g.active === 'hanhan' && !g.shout) { if (!g.gateOpen && g.leader.pos.z > 13.5) k.push(['F', L.gate.pads.every((q) => q.occupant) ? '喊口令' : '派人']); else if (S === 4 && g.x1.allOk) { if (L.pads.every((q) => q.occupant)) k.push(['F', '喊口令']); else if (this.nearPad(L.pads, 4)) k.push(['F', '派人']); } else if (S === 6 && this.nearPad([...L.lures, L.deerState.calmPad], 3.2)) k.push(['F', '派人']); }
    const h = this.hot, hot = g.shout ? (g.shout.beat >= 3 ? 'E' : '') : h === 'E' ? (e ? 'E' : '') : h; // 数拍的时候，喊到最后一声才亮
    g.ui.keys(k.map(([a, n]) => [a, n, hot && (a === hot || (/^\d$/.test(hot) && /^\d/.test(a) && a.includes(hot))) ? hot : undefined]));
  }

  // ---------- 喊口令 ----------
  shout(beat: number, win: number) { this.g.ui.shout({ who: 'hanhan', words: ['3', '2', '1'], step: 1, win, key: 'E', again: 'F', tip: '数到 1 再按', now: '现在按！' }, beat); }

  // ---------- 汤团看懂机关 ----------
  winch() {
    this.panelAt.copy(this.g.leader.pos); const c = (p: string, n: string, s: string) => `<div class="pick info">${pic(p)}${n}<small>${s}</small></div>`;
    this.panel('汤团看懂了机关', `<p class="q">三处机关要同时有人守，吊桥才升得起来。</p><div class="cards">${c('winch', '绞盘', '很重，要汤团来转')}${c('weight', '配重石', '压住另一头')}${c('clip', '绳扣', '把桥扣牢')}</div><div class="row end"><button data-a="ok">知道了</button></div>`, { ok: () => this.closePanel() });
  }

  // ---------- 结算 ----------
  finish() {
    const g = this.g, m = Math.floor(g.time / 60), s = Math.round(g.time % 60), ch2 = chapterOpen(2) && !!(window as any).__DEFAULT_MODELS?.ch2art;
    const again = () => this.panel('从头再玩一次？', '<p class="q">这一章的进度会从头开始，光之叶也要重新找。</p><div class="row end"><button class="alt" data-a="yes">从头开始</button><button data-a="no">先不了</button></div>', { no: result, yes: () => { g.clearSave(); location.reload(); } });
    const result = () => this.panel('第一章完成！', finale('苔鹿让开了路，还回头等着你们。', g.squad, g.leaves, [['gate', '石门'], ['bridge', '吊桥'], ['deer', '苔鹿']], `亮起了 ${g.leaves.length} 片光之叶。　用时 ${m ? `${m} 分 ` : ''}${s} 秒`)
      + `<div class="row" style="justify-content:center">${ch2 ? '<button data-a="next">去第二章</button><button class="alt" data-a="again">再玩一次</button>' : '<button data-a="again">再玩一次</button>'}${MAP_BTN}</div>`, { again, next: () => { this.closePanel(); g.onNext?.(); } }, 'fine');
    result();
  }
}
