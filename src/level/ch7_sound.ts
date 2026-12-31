// 第七章的声音：背景音乐（按剧情换曲、两秒交叉淡化）、配音本、音效。曲子由 tools/audio/ch7/ 生成；音效（雾的呼吸、石琴、鼓、水、大树的根……）现场合成。
// 说话时音乐压低；喊口令、弹石琴、听树根、敲鼓的时候音乐让开。总开关跟着喇叭和 M 键走；网址带 ?music=0 时音乐和音效关掉（配音还在）。
import type { Ch7Play } from './chapter7_play';
import type { XZ } from './ch7_layout';

export interface Snd { at?: XZ; vol?: number; /** 声音传多远（米），默认 45 */ far?: number }
type Track = 'trail' | 'lull' | 'garden' | 'craft' | 'fog' | 'seed' | 'pull' | 'finale';
const BASE = 'audio/ch7/', VOICE = 'voice/voice_ch7_v001/voice_index.json';
export class Ch7Sound {
  private songs = new Map<string, Promise<AudioBuffer | null>>(); private music: Record<string, { file: string; len: number }> | null = null; private mus: GainNode | null = null; private cur: { name: Track; g: GainNode; next: number; src: AudioBufferSourceNode[] } | null = null; private dead = false; private musOn = true; /** 测试用：没找到的曲子 */ missing: string[] = [];
  private ac: AudioContext | null = null; private out!: GainNode; private noise!: AudioBuffer; private poll = 0; private on = true; private last = { x: 0, z: 0 }; private stepD = 0; private wind: GainNode | null = null; private side: StereoPannerNode | null = null; private tone: BiquadFilterNode | null = null; private gale = 0; private from = 0; private exhale = true;
  private wake = () => { if (this.ac?.state === 'suspended') void this.ac.resume(); }; private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); };
  /** 测试用：放过哪些声音 */
  log: string[] = [];
  /** 接上第七章的配音；总配音本还没下载完就过一会儿再试 */
  private voiced = false; private get book() { return (window as any).__qhdLines as { add(u: string): Promise<void>; speak(w: string, t: string): number } | undefined; }
  private voice() { const v = this.voiced ? null : this.book; if (v) { this.voiced = true; v.add(VOICE).catch((e: unknown) => console.warn('第七章配音没加载到', e)); } }
  /** 数拍子：三、二、一 */
  count(who: string, w: string) { this.book?.speak(who, ({ 3: '三', 2: '二', 1: '一' } as Record<string, string>)[w] ?? w); }
  constructor(private P: Ch7Play) {
    this.voice();
    if (new URLSearchParams(location.search).get('music') === '0') return;
    try {
      const ac = this.ac = new (window.AudioContext || (window as any).webkitAudioContext)(); this.out = ac.createGain(); this.out.gain.value = 0.8; const lim = ac.createDynamicsCompressor(); this.out.connect(lim).connect(ac.destination);
      this.noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = this.noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const w = ac.createBufferSource(), f = ac.createBiquadFilter(); w.buffer = this.noise; w.loop = true; f.type = 'bandpass'; f.frequency.value = 420; f.Q.value = 0.5; this.wind = ac.createGain(); this.wind.gain.value = 0.02; this.tone = f; this.side = ac.createStereoPanner(); w.connect(f).connect(this.wind).connect(this.side).connect(this.out); w.start();
      this.mus = ac.createGain(); this.mus.gain.value = 0; this.mus.connect(lim); void this.load();
      addEventListener('pointerdown', this.wake); addEventListener('keydown', this.wake); document.addEventListener('visibilitychange', this.hide); this.wake(); (window as any).__qhdOwnMusic = true;
    } catch { this.ac = null; }
  }
  private async load() { try { const r = await fetch(BASE + 'index.json'); if (!r.ok) throw new Error('' + r.status); const j = await r.json(); if (!this.dead) this.music = j.music; } catch (e) { console.warn('第七章的音乐没加载到', e); } }
  private song(n: Track) { let s = this.songs.get(n); if (!s) { const f = this.music?.[n]; s = f ? fetch(BASE + f.file).then((r) => r.arrayBuffer()).then((b) => this.ac!.decodeAudioData(b)).catch(() => null) : Promise.resolve(null); this.songs.set(n, s); } return s; }
  /** 现在该放哪一首 */
  private want(): Track { const s = this.P.s; if (s.stage === 'isles') return s.isle === 'glass' || s.isle === 'cherry' ? 'garden' : 'craft'; return ({ lead: 'trail', pit: 'trail', pairs: 'lull', fog: 'fog', walk: s.sat ? 'lull' : 'trail', plant: 'seed', ring: 'pull', pull: 'pull', done: 'finale' } as Record<string, Track>)[s.stage] ?? 'trail'; }
  /** 这会儿音乐要让开：喊口令、自己弹石琴、听树根的心跳、按鼓点 */
  private hush() { const st = this.P.part()?.step?.(); return !!this.P.shout || st === 'c_play' || st === 'c_hear' || st === 'r_drum' || st === 'r_run'; }
  private play(n: Track) {
    const ac = this.ac!, old = this.cur, g = ac.createGain(), t = ac.currentTime; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(1, t + (old ? 2 : 1.2)); g.connect(this.mus!); this.cur = { name: n, g, next: 0, src: [] }; this.log.push('♪' + n);
    if (old) { old.g.gain.cancelScheduledValues(t); old.g.gain.setTargetAtTime(0, t, 0.7); setTimeout(() => { for (const s of old.src) try { s.stop(); } catch { /* */ } old.g.disconnect(); if (old.name !== this.cur?.name) this.songs.delete(old.name); }, 3600); }
  }
  private reel: { g: GainNode; src: AudioBufferSourceNode[] } | null = null;
  /** 结束动画：片尾曲按 [什么时候放、从哪里放、放多久] 剪着放；null = 放完了，换回平常的 */
  film(cuts: [number, number, number][] | null) {
    const ac = this.ac; if (this.reel) { const r = this.reel; this.reel = null; if (ac) { r.g.gain.setTargetAtTime(0, ac.currentTime, 0.4); setTimeout(() => { for (const s of r.src) try { s.stop(); } catch { /* */ } r.g.disconnect(); }, 2500); } } if (!ac || !cuts) return;
    const old = this.cur; this.cur = null; if (old) { old.g.gain.cancelScheduledValues(ac.currentTime); old.g.gain.setTargetAtTime(0, ac.currentTime, 0.5); setTimeout(() => { for (const s of old.src) try { s.stop(); } catch { /* */ } old.g.disconnect(); }, 3000); }
    const g = ac.createGain(), t0 = ac.currentTime + 0.1, R = (this.reel = { g, src: [] as AudioBufferSourceNode[] }); g.connect(this.mus!); this.log.push('♪film'); void this.song('finale').then((b) => { if (!b || this.reel !== R || this.dead) return; const late = Math.max(0, ac.currentTime + 0.03 - t0); for (const [w, o, d] of cuts) { const skip = Math.max(0, late - w), s = ac.createBufferSource(), k = ac.createGain(), a = t0 + w + skip; if (skip >= d) continue; s.buffer = b; k.gain.setValueAtTime(0.0001, a); k.gain.linearRampToValueAtTime(1, a + 0.08); k.gain.setValueAtTime(1, t0 + w + d - 0.02); k.gain.linearRampToValueAtTime(0.0001, t0 + w + d + 0.3); s.connect(k).connect(g); s.start(a, o + skip, d - skip + 0.4); R.src.push(s); } });
  }
  /** 曲子首尾相接：下一遍在上一遍的余音里开始 */
  private again() {
    const c = this.cur!, ac = this.ac!; if (c.next && ac.currentTime < c.next - 1.5) return; const at = c.next || ac.currentTime + 0.05; c.next = ac.currentTime + 1e6;
    void this.song(c.name).then((b) => { if (!b) { if (!this.dead && !this.missing.includes('♪' + c.name)) this.missing.push('♪' + c.name); return; } if (this.cur !== c || this.dead) return; const s = ac.createBufferSource(), t0 = Math.max(at, ac.currentTime + 0.02); s.buffer = b; s.connect(c.g); s.start(t0); c.src.push(s); if (c.src.length > 3) c.src.shift(); c.next = t0 + this.music![c.name].len; });
  }
  /** 从哪里传来：远了变小，左右耳朵听得出方向 */
  private dest(name: string, o: Snd): { g: GainNode; ac: AudioContext; t: number } | null {
    this.log.push(name); if (this.log.length > 3000) this.log.splice(0, 1500); const ac = this.ac; if (!ac || !this.on || ac.state !== 'running') return null;
    const g = ac.createGain(); let k = o.vol ?? 1, pan = 0;
    if (o.at) { const p = this.P.local(), dx = o.at[0] - p.x, dz = o.at[1] - p.z, d = Math.hypot(dx, dz), y = this.P.cam?.yaw ?? 0, far = o.far ?? 45; if (d > far * 1.6) return null; k *= 1 / (1 + Math.max(0, d - 3) * (4 / far)); pan = Math.max(-0.85, Math.min(0.85, (dx * Math.cos(y) - dz * Math.sin(y)) / Math.max(4, d))); }
    g.gain.value = k; if (pan && ac.createStereoPanner) { const p = ac.createStereoPanner(); p.pan.value = pan; g.connect(p).connect(this.out); } else g.connect(this.out);
    setTimeout(() => g.disconnect(), 6000); return { g, ac, t: ac.currentTime + 0.01 };
  }
  private osc(D: { g: GainNode; ac: AudioContext; t: number }, f: number, vol: number, dur: number, type: OscillatorType = 'sine', attack = 0.004, to = f, at = 0) {
    const o = D.ac.createOscillator(), g = D.ac.createGain(), t = D.t + at; o.type = type; o.frequency.setValueAtTime(f, t); if (to !== f) o.frequency.exponentialRampToValueAtTime(to, t + dur * 0.6);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + attack); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(D.g); o.start(t); o.stop(t + dur + 0.05);
  }
  private hiss(D: { g: GainNode; ac: AudioContext; t: number }, f: number, vol: number, dur: number, q = 1, attack = 0.01, at = 0, to = f) {
    const s = D.ac.createBufferSource(), b = D.ac.createBiquadFilter(), g = D.ac.createGain(), t = D.t + at; s.buffer = this.noise; s.loop = true; b.type = 'bandpass'; b.frequency.setValueAtTime(f, t); if (to !== f) b.frequency.linearRampToValueAtTime(to, t + dur); b.Q.value = q;
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + attack); g.gain.linearRampToValueAtTime(0.0001, t + dur); s.connect(b).connect(g).connect(D.g); s.start(t, Math.random()); s.stop(t + dur + 0.05);
  }
  /** 雾的呼吸：k = 现在多大声（0…1），out = 正在呼气 */
  breath(k: number, out: boolean, pan = 0) { this.gale = k * (out ? 1 : 0.55); this.from = pan; this.exhale = out; }
  puff(o: Snd = {}) { const D = this.dest('puff', o); if (!D) return; this.hiss(D, 700, 0.2, 0.5, 0.6, 0.05, 0, 420); }
  /** 跺脚：咚的一下，带一点土 */
  stomp(o: Snd = {}) { const D = this.dest('stomp', o); if (!D) return; this.osc(D, 128, 0.7, 0.16, 'sine', 0.002, 54); this.hiss(D, 300, 0.3, 0.12, 0.8, 0.004, 0, 190); }
  water(o: Snd = {}) { const D = this.dest('water', { far: 70, ...o }); if (!D) return; this.hiss(D, 700, 0.3, 1.8, 0.6, 0.3, 0, 1100); for (let i = 0; i < 5; i++) this.osc(D, 420 + i * 90, 0.05, 0.12, 'sine', 0.01, 640 + i * 60, i * 0.22); }
  tick(o: Snd = {}) { const D = this.dest('tick', o); if (!D) return; this.osc(D, 1400, 0.12, 0.05, 'triangle', 0.002, 1100); }
  /** 三块石琴：叶、月、星（音高和第五章一样由低到高） */
  harp(i: number, o: Snd = {}) { const D = this.dest('harp', { far: 60, ...o }); if (!D) return; const f = [392, 523.25, 659.25][i]; this.osc(D, f, 0.3, 1.1, 'sine', 0.004); this.osc(D, f * 2.76, 0.07, 0.4, 'sine', 0.002); this.osc(D, f * 5.4, 0.025, 0.16, 'sine', 0.002); }
  /** 鼓：咚 */
  drum(o: Snd = {}) { const D = this.dest('drum', { far: 60, ...o }); if (!D) return; this.osc(D, 150, 0.55, 0.3, 'sine', 0.002, 68); this.hiss(D, 420, 0.12, 0.06); }
  /** 树根里的心跳：很闷 */
  pulse() { const D = this.dest('pulse', {}); if (!D) return; this.osc(D, 82, 0.6, 0.34, 'sine', 0.01, 52); this.osc(D, 164, 0.12, 0.2, 'sine', 0.01, 104); }
  cog(o: Snd = {}) { const D = this.dest('cog', o); if (!D) return; this.osc(D, 210, 0.1, 0.09, 'square', 0.004, 150); this.hiss(D, 1800, 0.05, 0.05); }
  stone(o: Snd = {}) { const D = this.dest('stone', o); if (!D) return; this.hiss(D, 260, 0.45, 0.42, 1.2, 0.04, 0, 180); }
  creak(o: Snd = {}) { const D = this.dest('creak', { far: 60, ...o }); if (!D) return; this.osc(D, 130, 0.16, 0.7, 'sawtooth', 0.08, 176); this.hiss(D, 500, 0.1, 0.6, 2, 0.1); }
  snap(o: Snd = {}) { const D = this.dest('snap', o); if (!D) return; this.hiss(D, 2200, 0.3, 0.07, 0.8, 0.002); this.osc(D, 620, 0.12, 0.08, 'triangle', 0.002, 240); }
  thud() { const D = this.dest('thud', {}); if (!D) return; this.osc(D, 70, 0.9, 1.1, 'sine', 0.004, 34); this.hiss(D, 160, 0.4, 0.7, 0.7, 0.01); }
  shutter() { const D = this.dest('shutter', {}); if (!D) return; this.hiss(D, 3200, 0.22, 0.04, 1, 0.002); this.hiss(D, 2200, 0.2, 0.06, 1, 0.002, 0.09); }
  /** 长一片叶子 */
  leaf(n = 0) { const D = this.dest('leaf', {}); if (!D) return; const f = 523.25 * Math.pow(2, [0, 2, 4, 5, 7, 9, 11, 12][n % 8] / 12); this.osc(D, f, 0.18, 0.9, 'triangle', 0.01); this.osc(D, f * 1.5, 0.08, 0.7, 'sine', 0.02, f * 1.5, 0.12); }
  horn() { const D = this.dest('horn', {}); if (!D) return; this.osc(D, 392, 0.1, 0.25, 'sawtooth', 0.03); this.osc(D, 523, 0.1, 0.4, 'sawtooth', 0.03, 523, 0.24); }
  kick() { const D = this.dest('kick', {}); if (!D) return; this.osc(D, 240, 0.4, 0.12, 'sine', 0.002, 110); this.hiss(D, 1500, 0.12, 0.05); }
  good() { const D = this.dest('good', {}); if (!D) return; [523.25, 659.25, 880].forEach((f, i) => this.osc(D, f, 0.14, 0.5, 'triangle', 0.006, f, i * 0.09)); }
  soft() { const D = this.dest('soft', {}); if (!D) return; this.osc(D, 330, 0.13, 0.3, 'triangle', 0.01, 262); }
  beat(last: boolean) { const D = this.dest('beat', {}); if (!D) return; this.osc(D, last ? 784 : 523, 0.26, 0.4, 'triangle'); }
  /** 天亮、大树亮起来 */
  glow() { const D = this.dest('glow', {}); if (!D) return; [261.6, 329.6, 392, 523.25, 659.25].forEach((f, i) => this.osc(D, f, 0.1, 3.2, 'sine', 0.5, f, i * 0.35)); }

  update(dt: number) {
    this.voice();
    if ((this.poll -= dt) <= 0) { this.poll = 0.3; let mute = false, m = true; try { mute = localStorage.getItem('qhd_mute') === '1'; m = localStorage.getItem('qhd_music') !== '0'; } catch { /* */ } this.on = !mute; this.musOn = m && !mute; if (this.ac) { const say = this.P.g.ui.busy() || !!this.P.side?.crown.end.talking, off = this.hush(), t = this.ac.currentTime; this.mus!.gain.setTargetAtTime(!this.musOn ? 0 : off ? 0.1 : say ? (this.reel ? 0.4 : 0.24) : this.reel ? 0.75 : 0.55, t, off ? 0.25 : say ? 0.18 : 0.7); this.out.gain.setTargetAtTime(mute ? 0 : say ? 0.55 : 0.85, t, 0.15); } }
    if (this.ac && this.music && this.ac.state === 'running' && !this.reel) { const w = this.want(); if (this.cur?.name !== w) this.play(w); this.again(); }
    if (this.ac && this.wind) { const T = this.ac.currentTime; this.wind.gain.setTargetAtTime(0.012 + this.gale * 0.3, T, 0.3); this.side?.pan.setTargetAtTime(this.from * 0.85, T, 0.2); this.tone?.frequency.setTargetAtTime(this.exhale ? 300 : 620, T, 0.35); }
    // 脚步：草地上轻轻的
    const p = this.P.local(), d = Math.hypot(p.x - this.last.x, p.z - this.last.z), v = d / Math.max(dt, 1e-3); this.last = { x: p.x, z: p.z }; if (d > 1.2 || v < 0.5 || this.P.busy) this.stepD = Math.min(this.stepD, 0.4);
    else if ((this.stepD += d) > (this.P.running ? 0.95 : 0.66)) { this.stepD = 0; const D = this.dest(this.P.running ? 'run' : 'step', {}); if (D) this.hiss(D, this.P.running ? 900 : 760, this.P.running ? 0.12 : 0.08, 0.09, 1.2, 0.015); }
  }
  dispose() { this.dead = true; this.songs.clear(); removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.ac) { (window as any).__qhdOwnMusic = false; void this.ac.close(); } this.ac = null; }
}
