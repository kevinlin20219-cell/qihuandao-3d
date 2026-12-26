// 第四章的声音：背景音乐（按段落换曲、两秒交叉淡化）、温室环境声、音效、口令喊声。全部自制：曲子和音效由 tools/audio/ch4/ 生成。
// 主线的音效不在各段玩法里写：watch() 每帧比较存档和道具状态，谁变了就放谁的声音，所以玩法文件不用改。支线的在 ch4_side.ts 里直接调。
// 总开关跟着左下角的喇叭和 M 键走；说话时音乐自动压低。网址带 ?music=0 时整个关掉。
import type { CharId } from '../data/characters';
import type { Ch4Play } from './chapter4_play';
import { BUTTON, DRAIN, FLOWER0, FLOWERS, HATCH, NURSERY, RACK, ROBOT, SHADE, TABLE2, UP_Y, VALVE_D, VALVE_U, type XZ } from './ch4_layout';

export interface SfxOpt { at?: XZ; n?: number; vol?: number }
type Track = 'yard' | 'garden' | 'seed' | 'flower' | 'robot' | 'belly' | 'finale' | 'dome';
interface Idx { sfx: Record<string, [number, number]>; rate: number; music: Record<string, { file: string; len: number; gain?: number }> }
/** 第四章的配音包，进章节时接到总配音本后面 */
const VOICE = 'voice/voice_ch4_v001/voice_index.json';
const BASE = 'audio/ch4/', WHO: Partial<Record<CharId, string>> = { hanhan: 'hh' };
export class Ch4Audio {
  private ac: AudioContext | null = null; private master!: GainNode; private mus!: GainNode; private amb!: GainNode; private fx!: GainNode; private idx: Idx | null = null; private pcm: Int16Array | null = null;
  private bufs = new Map<string, AudioBuffer>(); private songs = new Map<string, Promise<AudioBuffer | null>>(); private cur: { name: Track; g: GainNode; next: number; src: AudioBufferSourceNode[] } | null = null;
  private loops = new Map<string, GainNode>(); private dead = false; private wake = () => { if (this.ac?.state === 'suspended') void this.ac.resume(); }; private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); }; /* 切到别的页面就停声 */ private poll = 0; private on = { mus: true, fx: true }; private stepD = 0; private last = { x: 0, z: 0 };
  /** 测试用：放过的音效、曲子 */
  log: string[] = []; missing: string[] = [];
  constructor(private P: Ch4Play) {
    this.voice();
    if (new URLSearchParams(location.search).get('music') === '0') return;
    try { const ac = this.ac = new (window.AudioContext || (window as any).webkitAudioContext)(), G = (v: number, to: AudioNode) => { const g = ac.createGain(); g.gain.value = v; g.connect(to); return g; }; this.master = G(1, ac.destination); this.mus = G(0, this.master); this.amb = G(0, this.master); this.fx = G(0.9, this.master); } catch { this.ac = null; return; }
    addEventListener('pointerdown', this.wake); addEventListener('keydown', this.wake); document.addEventListener('visibilitychange', this.hide); this.wake(); (window as any).__qhdOwnMusic = true; void this.load();
  }
  private async load() {
    try { const [i, b] = await Promise.all([fetch(BASE + 'index.json').then((r) => r.json()), fetch(BASE + 'sfx.wasm').then((r) => r.arrayBuffer())]); if (this.dead) return; this.idx = i as Idx; this.pcm = new Int16Array(b); this.song('yard'); } catch (e) { console.warn('第四章的声音没加载到', e); }
  }
  private song(n: Track) { let s = this.songs.get(n); if (!s) { const f = this.idx?.music[n]; s = f ? fetch(BASE + f.file).then((r) => r.arrayBuffer()).then((b) => this.ac!.decodeAudioData(b)).catch(() => null) : Promise.resolve(null); this.songs.set(n, s); } return s; }
  private clip(n: string) {
    let b = this.bufs.get(n); if (b) return b; const r = this.idx?.sfx[n]; if (!r || !this.pcm || !this.ac) { if (this.idx && !this.missing.includes(n)) this.missing.push(n); return null; }
    b = this.ac.createBuffer(1, r[1], this.idx!.rate); const d = b.getChannelData(0); for (let i = 0; i < r[1]; i++) d[i] = this.pcm[r[0] + i] / 32768; this.bufs.set(n, b); return b;
  }
  sfx(name: string, o: SfxOpt = {}) {
    const ac = this.ac; if (!ac || !this.on.fx) return; const v = `${name}_${o.n ?? 1}`, b = this.clip(this.idx?.sfx[v] ? v : name); if (!b) return; this.log.push(name); if (this.log.length > 4000) this.log.splice(0, 2000);
    const s = ac.createBufferSource(); s.buffer = b; s.playbackRate.value = /^(step|crawl|bounce|leaves|scrub|puff)/.test(name) ? 0.94 + Math.random() * 0.12 : 1; const g = ac.createGain(); let k = o.vol ?? 1, pan = 0;
    if (o.at) { const p = this.P.local(), dx = o.at[0] - p.x, dz = o.at[1] - p.z, d = Math.hypot(dx, dz), y = this.P.cam?.yaw ?? 0; k *= 1 / (1 + Math.max(0, d - 3) * 0.12); if (d > 45) return; pan = Math.max(-0.7, Math.min(0.7, (dx * Math.cos(y) - dz * Math.sin(y)) / Math.max(5, d))); }
    g.gain.value = k; if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; s.connect(g).connect(p).connect(this.fx); } else s.connect(g).connect(this.fx); s.start();
  }
  shout(who: CharId, word: string) { let v = true; try { v = localStorage.getItem('qhd_voice') !== '0'; } catch { /* */ } if (v) this.sfx(`v_${WHO[who] ?? 'hh'}_${word}`); }
  /** 现在该放哪一首 */
  private want(): Track {
    const P = this.P, st = P.s.stage; if (P.side.run) return 'dome'; if (P.robot.inside) return 'belly';
    return st === 'gate' || st === 'flood' ? 'yard' : st === 'drain' || st === 'level' || st === 'valves' ? 'garden' : st === 'seed' || st === 'plant' ? 'seed' : st === 'flower' ? 'flower' : st === 'robot' ? 'robot' : P.s.sung || this.singing ? 'finale' : 'seed';
  }
  private singing = false;
  private play(n: Track) {
    const ac = this.ac!, old = this.cur, g = ac.createGain(), t = ac.currentTime; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(this.idx!.music[n]?.gain ?? 1, t + (old ? 2 : 1)); g.connect(this.mus); this.cur = { name: n, g, next: 0, src: [] }; this.log.push('♪' + n);
    if (old) { old.g.gain.cancelScheduledValues(t); old.g.gain.setTargetAtTime(0, t, 0.7); setTimeout(() => { for (const s of old.src) try { s.stop(); } catch { /* */ } old.g.disconnect(); if (old.name !== this.cur?.name) this.songs.delete(old.name); }, 3600); }
  }
  /** 曲子首尾相接：下一遍在上一遍的余音里开始 */
  private roll() {
    const c = this.cur!, ac = this.ac!; if (c.next && ac.currentTime < c.next - 1.5) return; const at = c.next || ac.currentTime + 0.05; if (!c.next) c.next = ac.currentTime + 1e6;
    void this.song(c.name).then((b) => { if (!b && !this.dead && !this.missing.includes('♪' + c.name)) this.missing.push('♪' + c.name); if (!b || this.cur !== c || this.dead) return; const s = ac.createBufferSource(), t0 = Math.max(at, ac.currentTime + 0.02); s.buffer = b; s.connect(c.g); s.start(t0); c.src.push(s); if (c.src.length > 3) c.src.shift(); c.next = t0 + this.idx!.music[c.name].len; });
    if (c.next > ac.currentTime + 1e5) return; c.next = at + this.idx!.music[c.name].len;
  }
  private loop(n: string, v: number, tc = 0.35) { let g = this.loops.get(n); const ac = this.ac!; if (!g) { if (v <= 0.001) return; const b = this.clip(n); if (!b) return; g = ac.createGain(); g.gain.value = 0; const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.connect(g).connect(this.amb); s.start(); this.loops.set(n, g); } g.gain.setTargetAtTime(v, ac.currentTime, tc); }
  /** 接上第四章的配音；一进章节就接，总配音本还没下载完就过一会儿再试 */
  private voiced = false;
  private voice() { const v = this.voiced ? null : (window as any).__qhdLines as { add(u: string): Promise<void> } | undefined; if (v) { this.voiced = true; v.add(VOICE).catch((e: unknown) => console.warn('第四章配音没加载到', e)); } }
  update(dt: number, _t: number) {
    this.voice();
    const ac = this.ac, P = this.P; if (!ac || !this.idx || !this.pcm) return;
    if ((this.poll -= dt) <= 0) { this.poll = 0.3; let mute = false, m = true; try { mute = localStorage.getItem('qhd_mute') === '1'; m = localStorage.getItem('qhd_music') !== '0'; } catch { /* */ } this.on.fx = !mute; this.on.mus = m && !mute;
      const say = P.g.ui.busy(), T = ac.currentTime; this.mus.gain.setTargetAtTime(this.on.mus ? (say ? 0.45 : 1.0) : 0, T, say ? 0.18 : 0.6); this.amb.gain.setTargetAtTime(this.on.fx ? (say ? 0.3 : 0.42) : 0, T, 0.4); this.fx.gain.setTargetAtTime(this.on.fx ? 0.9 : 0, T, 0.1);
      const p = P.local(), inn = P.robot.inside, out = p.z > 36 || P.s.stage === 'done', wet = P.sh.waterY > 0.05 && p.z < 26 ? (p.y < 1.5 ? 1 : 0.45) : 0, bot = !P.past('robot') && !P.s.red && P.s.stage !== 'gate' ? Math.max(0, 1 - Math.hypot(p.x - ROBOT[0], p.z - ROBOT[1]) / 30) : 0;
      this.loop('amb_yard', inn ? 0 : out ? 0.9 : 0.12); this.loop('amb_house', inn ? 0 : out ? 0.15 : 0.85); this.loop('amb_water', inn ? 0 : wet * 0.8); this.loop('amb_spray', inn ? 0 : bot); this.loop('amb_belly', inn ? 1 : 0); }
    { // 北北的哼唱：肚子里有歌声才能往前爬，她换气歌就停；守着耳朵时在外面也听得到。大家一起唱时更响
      const R = P.robot, sing = R.inside ? R.humming : P.s.stage === 'robot' && P.manned('beibei') ? 0.35 : 0; this.loop('hum_loop', this.on.fx ? sing * 2.1 : 0, 0.10); }
    this.watch();
    const w = this.want(); if (this.cur?.name !== w) this.play(w); this.roll();
    { // 脚步：走一步响一下；草地、木板、石板、水里、铁皮上不一样
      const p = P.local(), d = Math.hypot(p.x - this.last.x, p.z - this.last.z), v = d / Math.max(dt, 1e-3); this.last = { x: p.x, z: p.z }; if (d > 1.2 || v < 0.5 || P.busy) this.stepD = Math.min(this.stepD, 0.4); else if ((this.stepD += d) > (P.robot.inside ? 0.52 : v > 3.4 ? 0.98 : 0.66)) { this.stepD = 0; const wet = P.sh.waterY > 0.08 && p.y < 0.6 && p.z < 24.5; this.sfx(P.robot.inside ? 'crawl' : wet ? 'step_wet' : p.y > 2 || (p.x > 14 && p.z < 9) ? 'step_w' : p.z > 26 && p.z < 36 ? 'step_s' : 'step_g', { vol: wet ? 0.5 : v > 3.4 ? 0.36 : 0.24, n: 1 + Math.floor(Math.random() * 3) }); } }
  }
  private was: Record<string, number> = {}; private first = true;
  /** 数值变了（默认只看变大）就放声音 */
  private on_(k: string, v: number, f: (v: number) => void, any = false) { const w = this.was[k]; this.was[k] = v; if (!this.first && w !== undefined && (any ? v !== w : v > w)) f(v); }
  private watch() {
    const P = this.P, s = P.s, b = (x: unknown) => (x ? 1 : 0), R = P.robot, U = UP_Y;
    this.singing = R.singing; void U;
    this.on_('door', b(P.sh.gates.door.open), () => { this.sfx('clang', { at: [0, 36] }); setTimeout(() => this.sfx('door', { at: [0, 36] }), 350); });
    this.on_('surge', b(P.gate.waveT >= 0 && P.gate.waveT < 9 && s.stage === 'flood'), () => this.sfx('surge'));
    this.on_('dropped', b(P.past('flood')), () => this.sfx('splash'));
    this.on_('piles', s.piles.length, () => this.sfx('leaves')); this.on_('head', b(s.head), () => this.sfx('pick')); this.on_('pipe', s.pipe, (v) => this.sfx(v === 1 ? 'scrape' : v === 2 ? 'metal' : 'ok', { at: v === 1 ? RACK : undefined })); this.on_('pokes', s.pokes, (v) => { this.sfx('scrub', { at: DRAIN }); if (v >= 3) setTimeout(() => this.sfx('drain', { at: DRAIN }), 500); });
    this.on_('pond', s.pond, () => this.sfx('dial'), true); this.on_('round', s.round, () => { this.sfx('wheel', { at: P.team === 'up' ? VALVE_U : VALVE_D }); this.sfx('drain', { at: DRAIN }); }); this.on_('valved', b(P.past('valves')), () => { this.sfx('wheel', { at: VALVE_D }); this.sfx('drain', { at: DRAIN }); setTimeout(() => this.sfx('win'), 900); });
    this.on_('vfails', s.vfails, () => this.sfx('soft')); this.on_('felt', s.felt.length, () => this.sfx(s.felt.includes(2) ? 'alive' : 'touch')); this.on_('tried', s.level.tried.length + s.sprout.tried.length, () => this.sfx(s.stage === 'level' ? 'drain' : 'touch', { vol: 0.6 })); this.on_('concl', b(s.level.done) + b(s.sprout.done), () => this.sfx('right'));
    this.on_('pot', b(s.pot), () => this.sfx('right')); this.on_('bell', b(s.bell), () => this.sfx('bell', { at: TABLE2 })); this.on_('shade', b(P.past('plant')), () => { this.sfx('curtain', { at: SHADE }); setTimeout(() => this.sfx('green', { at: NURSERY }), 1400); });
    { const F = [P.gate.flower, ...P.flower.flowers]; F.forEach((f, i) => this.on_('puff' + i, f.blow, () => { const at = i ? FLOWERS[i - 1] : FLOWER0; if (f.force >= 0.45) this.sfx('sneeze', { at, n: i ? 2 : 1 }); else if (P.dist(at) < 12) this.sfx('puff', { at, vol: 0.5 }); })); }
    this.on_('ball', b(P.ball.busy), () => this.sfx('kick', { at: [P.ball.pos.x, P.ball.pos.z] })); this.on_('ballR', b(P.ball.mode === 'rest'), () => this.sfx('bounce', { at: [P.ball.pos.x, P.ball.pos.z] })); this.on_('fly', P.flying, () => this.sfx('fly')); this.on_('landed', -P.flying, () => this.sfx('land'));
    this.on_('up', s.up.length, () => this.sfx('ok')); this.on_('red', b(s.red), () => { this.sfx('clang', { at: [BUTTON[0], BUTTON[2]] }); this.sfx('button', { at: [BUTTON[0], BUTTON[2]] }); }); this.on_('posts', P.posts.size, () => this.sfx('step_w')); this.on_('lid', b(P.manned('tangtuan') && s.stage === 'robot'), () => this.sfx('hatch', { at: HATCH }));
    this.on_('in', b(R.inside), () => this.sfx('hatch')); this.on_('cabins', s.cabins, () => { this.sfx('pull'); this.sfx('steam', { vol: 0.6 }); }); this.on_('rfails', s.rfails, () => this.sfx('steam')); this.on_('tugs', R.tugs, () => this.sfx('tug')); this.on_('breath', b(R.inside && R.humming === 0 && !R.tugging), () => this.sfx('stomp', { vol: 0.8 })); this.on_('off', b(s.stage === 'sing'), () => { if (!s.sung) this.sfx('off'); });
    this.on_('stone', b(s.stone), () => this.sfx('right')); this.on_('wake', b(R.awake > 0), () => this.sfx('wake')); this.on_('sung', b(s.sung), () => this.sfx('badge')); this.on_('done', b(s.stage === 'done'), () => this.sfx('finish')); this.on_('panel', b(P.panelOpen), () => this.sfx('open'));
    { const S = P.shout; this.on_('beat', S ? S.beat : 0, (v) => { if (!S) return; const w = S.words[v - 1]; this.sfx(v < S.words.length ? 'beep' : 'go'); this.shout('hanhan', ({ '3': '三', '2': '二' } as Record<string, string>)[w] ?? w); }); }
    this.first = false;
  }
  dispose() { this.dead = true; removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.ac) { (window as any).__qhdOwnMusic = false; void this.ac.close(); } this.ac = null; this.bufs.clear(); this.songs.clear(); this.loops.clear(); this.pcm = null; }
}
