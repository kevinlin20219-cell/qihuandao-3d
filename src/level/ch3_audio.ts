// 第三章的声音：背景音乐（按段落换曲、两秒交叉淡化）、夜晚环境声、音效、口令喊声。全部自制：曲子和音效由 tools/audio/ch3/ 生成。
// 总开关跟着左下角的喇叭和 M 键走；说话时音乐自动压低。网址带 ?music=0 时整个关掉。
import type { CharId } from '../data/characters';
import type { Ch3Play } from './chapter3_play';
import { CAMPFIRE, LEAF_X, type XZ } from './ch3_layout';

export interface SfxOpt { at?: XZ; n?: number; vol?: number; /** 音高：原样的几倍 */ rate?: number }
type Track = 'night' | 'rescue' | 'sorry' | 'boat' | 'maze' | 'tower' | 'finale' | 'race';
interface Idx { sfx: Record<string, [number, number]>; rate: number; music: Record<string, { file: string; len: number; gain?: number }> }
/** 第三章的配音包，进章节时接到总配音本后面 */
const VOICE = ['voice/voice_ch3_v001/voice_index.json', 'voice/voice_ch3s_v001/voice_index.json'];
const BASE = 'audio/ch3/', WHO: Partial<Record<CharId, string>> = { hanhan: 'hh', jiaxun: 'jx' };
export class Ch3Audio {
  private ac: AudioContext | null = null; private master!: GainNode; private mus!: GainNode; private amb!: GainNode; private fx!: GainNode; private idx: Idx | null = null; private pcm: Int16Array | null = null;
  private bufs = new Map<string, AudioBuffer>(); private songs = new Map<string, Promise<AudioBuffer | null>>(); private cur: { name: Track; g: GainNode; next: number; src: AudioBufferSourceNode[] } | null = null;
  private loops = new Map<string, GainNode>(); private dead = false; private wake = () => { if (this.ac?.state === 'suspended') void this.ac.resume(); }; private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); }; /* 切到别的页面就停声 */ private poll = 0; private on = { mus: true, fx: true }; private stepD = 0; private last = { x: 0, z: 0 };
  /** 测试用：放过的音效、曲子 */
  log: string[] = []; missing: string[] = [];
  constructor(private P: Ch3Play) {
    this.voice();
    if (new URLSearchParams(location.search).get('music') === '0') return;
    try { const ac = this.ac = new (window.AudioContext || (window as any).webkitAudioContext)(), G = (v: number, to: AudioNode) => { const g = ac.createGain(); g.gain.value = v; g.connect(to); return g; }; this.master = G(1, ac.destination); this.mus = G(0, this.master); this.amb = G(0, this.master); this.fx = G(0.9, this.master); } catch { this.ac = null; return; }
    addEventListener('pointerdown', this.wake); addEventListener('keydown', this.wake); document.addEventListener('visibilitychange', this.hide); this.wake(); (window as any).__qhdOwnMusic = true; void this.load();
  }
  private async load() {
    try { const [i, b] = await Promise.all([fetch(BASE + 'index.json').then((r) => r.json()), fetch(BASE + 'sfx.wasm').then((r) => r.arrayBuffer())]); if (this.dead) return; this.idx = i as Idx; this.pcm = new Int16Array(b); this.song('night'); } catch (e) { console.warn('第三章的声音没加载到', e); }
  }
  private song(n: Track) { let s = this.songs.get(n); if (!s) { const f = this.idx?.music[n]; s = f ? fetch(BASE + f.file).then((r) => r.arrayBuffer()).then((b) => this.ac!.decodeAudioData(b)).catch(() => null) : Promise.resolve(null); this.songs.set(n, s); } return s; }
  private clip(n: string) {
    let b = this.bufs.get(n); if (b) return b; const r = this.idx?.sfx[n]; if (!r || !this.pcm || !this.ac) { if (this.idx && !this.missing.includes(n)) this.missing.push(n); return null; }
    b = this.ac.createBuffer(1, r[1], this.idx!.rate); const d = b.getChannelData(0); for (let i = 0; i < r[1]; i++) d[i] = this.pcm[r[0] + i] / 32768; this.bufs.set(n, b); return b;
  }
  sfx(name: string, o: SfxOpt = {}) {
    const ac = this.ac; if (!ac || !this.on.fx) return; const v = `${name}_${o.n ?? 1}`, b = this.clip(this.idx?.sfx[v] ? v : name); if (!b) return; this.log.push(name); if (this.log.length > 4000) this.log.splice(0, 2000);
    const s = ac.createBufferSource(); s.buffer = b; s.playbackRate.value = o.rate ? o.rate : /^(step|pump|oar|bounce)/.test(name) ? 0.94 + Math.random() * 0.12 : 1; const g = ac.createGain(); let k = o.vol ?? 1, pan = 0;
    if (o.at) { const p = this.P.local(), dx = o.at[0] - p.x, dz = o.at[1] - p.z, d = Math.hypot(dx, dz), y = this.P.cam?.yaw ?? 0; k *= 1 / (1 + Math.max(0, d - 3) * 0.12); if (d > 45) return; pan = Math.max(-0.7, Math.min(0.7, (dx * Math.cos(y) - dz * Math.sin(y)) / Math.max(5, d))); }
    g.gain.value = k; if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; s.connect(g).connect(p).connect(this.fx); } else s.connect(g).connect(this.fx); s.start();
  }
  shout(who: CharId, word: string) { let v = true; try { v = localStorage.getItem('qhd_voice') !== '0'; } catch { /* */ } if (v) this.sfx(`v_${WHO[who] ?? 'hh'}_${word}`); }
  /** 现在该放哪一首 */
  private want(): Track {
    const P = this.P, s = P.s; if (P.side.race?.phase === 'run') return 'race'; if (P.side.ashore) return 'night';
    return s.stage === 'leaf' || s.stage === 'latch' ? 'rescue' : s.stage === 'seat' ? (s.sorry && !s.balance.done ? 'sorry' : 'night') : s.stage === 'cross' ? 'boat' : s.stage === 'maze' ? 'maze' : s.stage === 'lamps' ? 'tower' : s.stage === 'spirit' || s.stage === 'done' ? 'finale' : 'night';
  }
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
  private loop(n: string, v: number) { let g = this.loops.get(n); const ac = this.ac!; if (!g) { if (v <= 0.001) return; const b = this.clip(n); if (!b) return; g = ac.createGain(); g.gain.value = 0; const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.connect(g).connect(this.amb); s.start(); this.loops.set(n, g); } g.gain.setTargetAtTime(v, ac.currentTime, 0.35); }
  /** 接上第三章的配音；一进章节就接，总配音本还没下载完就过一会儿再试 */
  private voiced = false;
  private voice() { const v = this.voiced ? null : (window as any).__qhdLines as { add(u: string): Promise<void> } | undefined; if (v) { this.voiced = true; for (const u of VOICE) v.add(u).catch((e: unknown) => console.warn('第三章配音没加载到', e)); } }
  update(dt: number, _t: number) {
    this.voice();
    const ac = this.ac, P = this.P; if (!ac || !this.idx || !this.pcm) return;
    if ((this.poll -= dt) <= 0) { this.poll = 0.3; let mute = false, m = true; try { mute = localStorage.getItem('qhd_mute') === '1'; m = localStorage.getItem('qhd_music') !== '0'; } catch { /* */ } this.on.fx = !mute; this.on.mus = m && !mute;
      const say = P.g.ui.busy(), T = ac.currentTime; this.mus.gain.setTargetAtTime(this.on.mus ? (say ? 0.26 : 0.6) : 0, T, say ? 0.18 : 0.6); this.amb.gain.setTargetAtTime(this.on.fx ? (say ? 0.22 : 0.32) : 0, T, 0.4); this.fx.gain.setTargetAtTime(this.on.fx ? 0.9 : 0, T, 0.1);
      const p = P.local(), inn = P.maze.inside, f = Math.hypot(p.x - CAMPFIRE[0], p.z - CAMPFIRE[1]), wet = P.boat.riding || Math.abs(p.x - LEAF_X) < 6 && p.z < 16 ? 1 : p.z < 28 && p.z > 14 ? Math.max(0.15, 1 - (p.z - 15) / 14) : p.z < -40 ? 0.45 : 0.08;
      this.loop('amb_night', inn ? 0 : 0.8); this.loop('amb_lake', inn ? 0 : wet); this.loop('amb_fire', inn ? 0 : Math.max(0, 1 - f / 11) * 1.1); this.loop('amb_tower', inn ? 0.9 : 0); }
    const w = this.want(); if (this.cur?.name !== w) this.play(w); this.roll();
    { // 脚步：走一步响一下，草地、木板、石板不一样
      const p = P.local(), d = Math.hypot(p.x - this.last.x, p.z - this.last.z), v = d / Math.max(dt, 1e-3); this.last = { x: p.x, z: p.z }; if (P.boat.riding || d > 1.2 || v < 0.5) this.stepD = Math.min(this.stepD, 0.4); else if ((this.stepD += d) > (v > 3.4 ? 0.98 : 0.66)) { this.stepD = 0; const wood = p.z > -2.1 && p.z < 16 && p.x < 16; this.sfx(P.maze.inside ? 'step_s' : wood ? 'step_w' : 'step_g', { vol: v > 3.4 ? 0.34 : 0.22 }); } }
  }
  dispose() { this.dead = true; removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.ac) { (window as any).__qhdOwnMusic = false; void this.ac.close(); } this.ac = null; this.bufs.clear(); this.songs.clear(); this.loops.clear(); this.pcm = null; }
}
