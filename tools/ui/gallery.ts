// 界面样张：不开 3D，用真实的 ui.ts / chapter2_play 画每一种界面状态，背景用游戏截图。给美术评审和改样式用。
import { UI } from '../../src/ui';
import { Ch2Play } from '../../src/level/chapter2_play';
import { CHAPTER1_SQUAD, CharId } from '../../src/data/characters';
import { toolInner } from '../../src/ui2/ui2';
const ui = new UI(), ALL: CharId[] = ['tangtuan', 'hanhan', 'paipai', 'youyou', 'beibei'];
const old = new URLSearchParams(location.search).has('old');
const g: any = { ui, input: {}, active: 'paipai', squad: CHAPTER1_SQUAD, leaves: ['tangtuan', 'hanhan'], actors: {}, ch2Time: 754, observing: false };
const mk = (o: any = {}): any => Object.assign(Object.create(Ch2Play.prototype), { g, s: { stage: 'tracks', clues: [], segs: 0, leaves: ['beibei', 'youyou'], carry: { dry: 0, soaked: 0, rope: false, oar: false }, float: { guess: ['干浮木', '泡水木'], done: false, tries: 0 }, lever: { guess: 1, tried: [], done: false } }, tracks: { clues: [{ found: true }, { found: false }, { found: false }] }, posted: { brace: true, lever: false }, sensed: [true, false, false], team: 'west', turtle: { heard: true, seen: false }, window: { k: 1 }, raft: null, panelEl: null, shout: null, leverRig: { plank: {}, fulc: {} }, sample: { w1: {}, w2: {} }, save() {}, progress() {}, stepErr: 0, bagSig: '', refreshLeaves() {} }, o);
const step = (k: any, st: string, e = '') => { k.currentStep = () => st; k.eDo = () => e; k.objective(); k.updateKeys(); };
ui.showHud(true); if (!old) ui.theme(true);
const snd = document.createElement('button'); snd.id = 'sndBtn'; if (!old) { snd.className = 'tb'; snd.innerHTML = toolInner('sound', '声音'); snd.style.cssText = 'position:fixed;z-index:25;cursor:pointer'; document.body.appendChild(snd); mk().buildHud(); }
const hudOf = (sq: CharId[], a: CharId) => { g.squad = sq; g.active = a; ui.party(sq, a); ui.leaves(['tangtuan', 'hanhan']); };
const S = (who: CharId, words: string[], beat: number, o: any = {}) => { for (let i = 0; i <= beat; i++) ui.shout({ who, words, step: 0.9, win: 0.9, tip: '', now: '', ...o }, i); };
const R3 = { to: 'beibei', tip: '数到 1，水就退', now: '北北，快走！' }, RF = { key: 'F', low: true, tip: '喊到「用力」再按', now: '现在按！' }, RE = { key: 'E', tip: '数到「压」再按', now: '现在按！' };
let P: any = null; const pan = (f: (k: any) => void, o: any = {}) => { P = mk(o); f(P); };
const click = (a: string) => (document.querySelector(`#ch2panel [data-a="${a}"]`) as HTMLElement).click();
const say = (who: CharId | null, t: string, at?: [number, number]) => { ui.anchor = at ? () => ({ x: innerWidth * at[0], y: innerHeight * at[1] }) : null; ui.say(who, t, 9, undefined, true); ui.update(0.01); };
const T: Record<string, () => void> = {
  tracks() { hudOf(CHAPTER1_SQUAD, 'paipai'); step(mk(), 'tracks'); say('paipai', '看！水从这里流下来，脚印也往河边去了。', [0.5, 0.55]); },
  shout0() { hudOf(CHAPTER1_SQUAD, 'hanhan'); step(mk({ posted: { brace: true, lever: true }, shout: { t: 0 } }), 'shout'); S('hanhan', ['3', '2', '1'], 0, R3); },
  shout1() { hudOf(CHAPTER1_SQUAD, 'hanhan'); step(mk({ posted: { brace: true, lever: true }, shout: { t: 0 } }), 'shout'); S('hanhan', ['3', '2', '1'], 1, R3); },
  shout2() { hudOf(CHAPTER1_SQUAD, 'hanhan'); step(mk({ posted: { brace: true, lever: true }, shout: { t: 0 } }), 'shout'); S('hanhan', ['3', '2', '1'], 2, R3); },
  ok() { hudOf(CHAPTER1_SQUAD, 'hanhan'); step(mk({ posted: { brace: true, lever: true }, shout: { t: 0 } }), 'shout'); S('hanhan', ['3', '2', '1'], 2, R3); ui.countEnd('ok'); },
  raft1() { hudOf(ALL, 'youyou'); step(mk({ raft: { sec: 2, rhythm: { beat: 2 } } }), 'paddle'); S('youyou', ['划', '划', '用力'], 1, RF); },
  raft2() { hudOf(ALL, 'youyou'); step(mk({ raft: { sec: 2, rhythm: { beat: 3 } } }), 'paddle'); S('youyou', ['划', '划', '用力'], 2, RF); },
  turtle2() { hudOf(ALL, 'tangtuan'); const k = mk(); k.turtle.rhythm = { beat: 3 }; step(k, 'heartbeat', '压船桨'); S('beibei', ['咚', '咚', '压'], 2, RE); },
  miss() { hudOf(ALL, 'tangtuan'); step(mk(), 'heartbeat'); S('beibei', ['咚', '咚', '压'], 2, RE); ui.countEnd('miss'); },
  rescue() { hudOf(['youyou', 'beibei'], 'beibei'); const k = mk({ team: 'east' }); k.s.stage = 'spotted'; step(k, 'post_lever'); say('beibei', '这块石头下面的水声，和别的不一样。', [0.52, 0.5]); },
  window() { hudOf(['youyou', 'beibei'], 'beibei'); const k = mk({ team: 'east' }); k.s.stage = 'spotted'; step(k, 'window'); ui.timed('beibei', '北北，快走过石头！', 0.72, 4); },
  window2() { hudOf(['youyou', 'beibei'], 'beibei'); const k = mk({ team: 'east' }); k.s.stage = 'spotted'; step(k, 'window'); ui.timed('beibei', '北北，快走过石头！', 0.3, 2); },
  gather() { hudOf(ALL, 'tangtuan'); const k = mk(); k.s.stage = 'reunited'; k.s.carry = { dry: 2, soaked: 1, rope: true, oar: false }; step(k, 'gather', '做实验'); k.refreshBag(); say('tangtuan', '浮木！……不过不是所有木头都能浮吧？'); },
  bub() { hudOf(ALL, 'paipai'); say('youyou', '拉！水退了——北北，走！', [0.3, 0.6]); },
  turtle() { hudOf(ALL, 'paipai'); const k = mk(); k.s.stage = 'turtle'; step(k, 'see_stone'); ui.toast('声音：开'); say('hanhan', '河中间那只石龟在乱转，掀起好大的浪——出口被挡住了。', [0.3, 0.6]); },
  float1() { hudOf(ALL, 'tangtuan'); pan((k) => k.openFloat()); (document.querySelector('#ch2panel input') as HTMLInputElement).checked = true; },
  float2() { hudOf(ALL, 'tangtuan'); pan((k) => k.openFloat()); click('guess'); },
  float3() { hudOf(ALL, 'tangtuan'); pan((k) => k.openFloat()); click('guess'); click('next'); },
  float4() { hudOf(ALL, 'tangtuan'); pan((k) => k.openFloat()); click('guess'); click('next'); click('next'); },
  lever2() { hudOf(ALL, 'tangtuan'); pan((k) => k.openLever()); click('g0'); click('t1'); },
  notes0() { hudOf(ALL, 'paipai'); const k = mk(); k.s.float.done = true; k.openNotes(0); },
  notes1() { hudOf(ALL, 'paipai'); const k = mk(); k.s.lever = { guess: 1, tried: [0, 2], done: true }; k.openNotes(1); },
  jump() { hudOf(ALL, 'paipai'); mk().openJump(); },
  done() { hudOf(ALL, 'paipai'); const k = mk(); k.s.leaves = ['beibei', 'youyou', 'paipai']; k.finish(); say('hanhan', '大家跟上，灯塔就在前面。'); },
};
(window as any).__names = Object.keys(T);
(window as any).__show = async (n: string, bg: string) => { await Promise.all([document.fonts.load('700 20px "QHD Round"', '三'), document.fonts.load('400 20px "QHD Round"', '三')]); document.getElementById('view')!.style.cssText = `background:url(${bg}) center/cover`; T[n](); return getComputedStyle(document.body).getPropertyValue('--u'); };
