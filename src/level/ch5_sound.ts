// 第五章的声音：背景音乐（按段落换曲、两秒交叉淡化）、春天的环境声、音效。全部自制：曲子和音效由 tools/audio/ch5/ 生成；没下载到时退回现场合成的灰盒声音。
// 总开关跟着喇叭和 M 键走；说话时音乐自动压低；孩子弹琴、大家合奏时音乐让开。网址带 ?music=0 时整个关掉。
import type { Ch5Play } from './chapter5_play';
import type { XZ } from './ch5_layout';

export interface Snd { at?: XZ; vol?: number; /** 声音传多远（米），默认 45 */ far?: number }
/** 石琴的三块石头：叶、月、星（《樱花》前三句只用到这三个音） */
export const STONES = [440, 493.88, 523.25];
/** 三根音管：越短声音越高 */
export const PIPES = [164.81, 220, 329.63];

type Track = 'path' | 'mist' | 'book' | 'tiptoe' | 'stones' | 'belly' | 'finale';
interface Idx { sfx: Record<string, [number, number]>; rate: number; music: Record<string, { file: string; len: number }> }
const BASE = 'audio/ch5/';
export class Ch5Sound {
  private idx: Idx | null = null; private pcm: Int16Array | null = null; private bufs = new Map<string, AudioBuffer>(); private songs = new Map<string, Promise<AudioBuffer | null>>(); private mus: GainNode | null = null; private amb: GainNode | null = null; private cur: { name: Track; g: GainNode; next: number; src: AudioBufferSourceNode[] } | null = null; private loops = new Map<string, GainNode>(); private dead = false; private birdT = 6; private musOn = true; /** 测试用：没找到的声音 */ missing: string[] = [];
  private ac: AudioContext | null = null; private out!: GainNode; private noise!: AudioBuffer; private poll = 0; private on = true; private last = { x: 0, z: 0 }; private stepD = 0; private wind: GainNode | null = null;
  private wake = () => { if (this.ac?.state === 'suspended') void this.ac.resume(); }; private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); };
  /** 测试用：放过哪些声音 */
  log: string[] = [];
  /** 接上第五章的配音；总配音本还没下载完就过一会儿再试 */
  private voiced = false; private get book() { return (window as any).__qhdLines as { add(u: string): Promise<void>; speak(w: string, t: string): number; stop(): void } | undefined; }
  private voice() { const v = this.voiced ? null : this.book; if (v) { this.voiced = true; for (const u of ['voice_ch5_v001', 'voice_ch5s_v001', 'voice_ch5g_v001']) v.add(`voice/${u}/voice_index.json`).catch((e: unknown) => console.warn('第五章配音没加载到', u, e)); } }
  private tellT = 0; telling = false;
  /** 面板里的话（羊皮书）没有字幕条，配音从这里一句接一句念；关掉面板就停 */
  tell(who: string, L: string[]) { this.hush(); const v = this.book; if (!v) return; const go = () => { const t = L.shift(); if (!t) { this.telling = false; return; } this.telling = true; this.tellT = window.setTimeout(go, (v.speak(who, t) || 0.05) * 1000 + 240); }; go(); }
  /** 数拍子：三、二、一，跟着石头声一起念 */
  count(who: string, w: string) { const c = ({ 3: '三', 2: '二', 1: '一' } as Record<string, string>)[w] ?? w; this.book?.speak(who, c); }
  hush() { if (!this.telling) return; clearTimeout(this.tellT); this.telling = false; this.book?.stop(); }
  constructor(private P: Ch5Play) {
    this.voice(); if (new URLSearchParams(location.search).get('music') === '0') return;
    try {
      const ac = this.ac = new (window.AudioContext || (window as any).webkitAudioContext)(); this.out = ac.createGain(); this.out.gain.value = 0.8; const lim = ac.createDynamicsCompressor(); this.out.connect(lim).connect(ac.destination);
      this.noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = this.noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const w = ac.createBufferSource(), f = ac.createBiquadFilter(); w.buffer = this.noise; w.loop = true; f.type = 'bandpass'; f.frequency.value = 420; f.Q.value = 0.5; this.wind = ac.createGain(); this.wind.gain.value = 0.02; w.connect(f).connect(this.wind).connect(this.out); w.start();
      this.mus = ac.createGain(); this.mus.gain.value = 0; this.mus.connect(ac.destination); this.amb = ac.createGain(); this.amb.gain.value = 0; this.amb.connect(ac.destination); void this.load();
      addEventListener('pointerdown', this.wake); addEventListener('keydown', this.wake); document.addEventListener('visibilitychange', this.hide); this.wake(); (window as any).__qhdOwnMusic = true;
    } catch { this.ac = null; }
  }
  private async load() {
    try { const [i, b] = await Promise.all([fetch(BASE + 'index.json').then((r) => { if (!r.ok) throw new Error('' + r.status); return r.json(); }), fetch(BASE + 'sfx.wasm').then((r) => r.arrayBuffer())]); if (this.dead) return; this.idx = i as Idx; this.pcm = new Int16Array(b); this.wind?.gain.setTargetAtTime(0, this.ac!.currentTime, 0.5); } catch (e) { console.warn('第五章的声音没加载到，先用现场合成的', e); }
  }
  private clip(n: string) {
    let b = this.bufs.get(n); if (b) return b; const r = this.idx?.sfx[n]; if (!r || !this.pcm || !this.ac) { if (this.idx && !this.missing.includes(n)) this.missing.push(n); return null; }
    b = this.ac.createBuffer(1, r[1], this.idx!.rate); const d = b.getChannelData(0); for (let i = 0; i < r[1]; i++) d[i] = this.pcm[r[0] + i] / 32768; this.bufs.set(n, b); return b;
  }
  /** 放一个做好的音效；没有就返回 false，用现场合成的顶上。rate = 变速（音高） */
  private smp(D: { g: GainNode; ac: AudioContext; t: number }, n: string, vol = 1, rate = 1, dur = 0) {
    const b = this.clip(n); if (!b) return false; const s = D.ac.createBufferSource(), g = D.ac.createGain(); s.buffer = b; s.playbackRate.value = rate; g.gain.value = vol; if (dur) { g.gain.setValueAtTime(vol, D.t + dur); g.gain.setTargetAtTime(0, D.t + dur, 0.09); } s.connect(g).connect(D.g); s.start(D.t); return true;
  }
  private song(n: Track) { let s = this.songs.get(n); if (!s) { const f = this.idx?.music[n]; s = f ? fetch(BASE + f.file).then((r) => r.arrayBuffer()).then((b) => this.ac!.decodeAudioData(b)).catch(() => null) : Promise.resolve(null); this.songs.set(n, s); } return s; }
  /** 现在该放哪一首 */
  private want(): Track { const s = this.P.s, st = s.stage; return st === 'arrive' ? 'path' : st === 'bells' ? 'mist' : st === 'gate' ? 'book' : st === 'pipes' ? 'tiptoe' : st === 'drum' ? 'belly' : s.sung ? 'finale' : 'stones'; }
  private play(n: Track) {
    const ac = this.ac!, old = this.cur, g = ac.createGain(), t = ac.currentTime; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(1, t + (old ? 2 : 1.2)); g.connect(this.mus!); this.cur = { name: n, g, next: 0, src: [] }; this.log.push('♪' + n);
    if (old) { old.g.gain.cancelScheduledValues(t); old.g.gain.setTargetAtTime(0, t, 0.7); setTimeout(() => { for (const s of old.src) try { s.stop(); } catch { /* */ } old.g.disconnect(); if (old.name !== this.cur?.name) this.songs.delete(old.name); }, 3600); }
  }
  /** 曲子首尾相接：下一遍在上一遍的余音里开始 */
  private roll() {
    const c = this.cur!, ac = this.ac!; if (c.next && ac.currentTime < c.next - 1.5) return; const at = c.next || ac.currentTime + 0.05; if (!c.next) c.next = ac.currentTime + 1e6;
    void this.song(c.name).then((b) => { if (!b && !this.dead && !this.missing.includes('♪' + c.name)) this.missing.push('♪' + c.name); if (!b || this.cur !== c || this.dead) return; const s = ac.createBufferSource(), t0 = Math.max(at, ac.currentTime + 0.02); s.buffer = b; s.connect(c.g); s.start(t0); c.src.push(s); if (c.src.length > 3) c.src.shift(); c.next = t0 + this.idx!.music[c.name].len; });
    if (c.next > ac.currentTime + 1e5) return; c.next = at + this.idx!.music[c.name].len;
  }
  private loop(n: string, v: number) { let g = this.loops.get(n); const ac = this.ac!; if (!g) { if (v <= 0.001) return; const b = this.clip(n); if (!b) return; g = ac.createGain(); g.gain.value = 0; const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.connect(g).connect(this.amb!); s.start(); this.loops.set(n, g); } g.gain.setTargetAtTime(v, ac.currentTime, 0.5); }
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
  bell(o: Snd = {}) { const D = this.dest('bell', { far: 60, ...o }); if (!D) return; if (this.smp(D, 'bell', 0.8)) return; for (const [m, v, d] of [[1, 0.22, 1.9], [2.76, 0.12, 1.1], [5.4, 0.05, 0.5]]) this.osc(D, 1568 * m, v, d); }
  /** 石琴：f = 频率 */
  stone(f: number, o: Snd = {}) { const D = this.dest('stone', { far: 90, ...o }); if (!D) return; if (this.smp(D, 'stone', 0.75, f / 440)) return; this.osc(D, f, 0.32, 1.5, 'sine'); this.osc(D, f * 2, 0.08, 0.9); this.osc(D, f * 4.02, 0.05, 0.25); this.hiss(D, 3200, 0.05, 0.03, 0.8); }
  /** 竹管：呜—— */
  pipe(f: number, dur = 1.4, o: Snd = {}) { const D = this.dest('pipe', { far: 90, ...o }); if (!D) return; if (this.smp(D, 'pipe', 0.65, f / 220, dur)) return; this.osc(D, f, 0.26, dur, 'triangle', 0.09); this.osc(D, f * 2, 0.05, dur * 0.8, 'sine', 0.12); this.hiss(D, f * 3, 0.05, dur * 0.7, 2, 0.06); }
  drum(o: Snd = {}, big = true) { const D = this.dest('drum', { far: 70, ...o }); if (!D) return; if (this.smp(D, big ? 'drum' : 'drum_s', big ? 1 : 0.8)) return; this.osc(D, big ? 130 : 210, 0.75, big ? 0.55 : 0.3, 'sine', 0.003, big ? 58 : 120); this.hiss(D, 700, 0.16, 0.05, 0.7); }
  /** 手按住鼓面：闷闷的一声 */
  mute(o: Snd = {}) { const D = this.dest('mute', o); if (!D) return; if (this.smp(D, 'mute', 0.8)) return; this.osc(D, 190, 0.4, 0.09, 'sine', 0.003, 150); }
  belly(o: Snd = {}, k = 1) { const D = this.dest('belly', { far: 60, ...o }); if (!D) return; if (this.smp(D, 'belly', 0.8, k)) return; this.osc(D, 190 * k, 0.5, 0.2, 'sine', 0.004, 105 * k); this.osc(D, 380 * k, 0.1, 0.09, 'triangle', 0.003, 210 * k); }
  snore(o: Snd = {}) { const D = this.dest('snore', { far: 24, ...o }); if (!D) return; if (this.smp(D, 'snore', 0.5, 0.94 + Math.random() * 0.12)) return; this.osc(D, 74, 0.16, 0.95, 'sawtooth', 0.3, 60); this.hiss(D, 260, 0.13, 0.95, 1.6, 0.35); }
  gust() { const D = this.dest('gust', {}); if (!D) return; if (this.smp(D, 'gust', 0.8)) return; this.hiss(D, 380, 0.5, 1.6, 0.7, 0.3, 0, 900); }
  leaves(o: Snd = {}) { const D = this.dest('leaves', { far: 30, ...o }); if (!D) return; if (this.smp(D, 'leaves', 0.7)) return; for (let i = 0; i < 4; i++) this.hiss(D, 4200, 0.07, 0.24, 0.8, 0.06, i * 0.19); }
  /** 敲木门 */
  knock(o: Snd = {}) { const D = this.dest('knock', { far: 40, ...o }); if (!D) return; if (this.smp(D, 'knock', 0.9)) return; this.osc(D, 250, 0.6, 0.13, 'sine', 0.002, 150); this.osc(D, 520, 0.16, 0.06, 'triangle', 0.002, 380); this.hiss(D, 1200, 0.14, 0.03, 0.8); }
  peck(o: Snd = {}) { const D = this.dest('peck', { far: 34, ...o }); if (!D) return; if (this.smp(D, 'peck', 0.8)) return; for (let i = 0; i < 5; i++) this.osc(D, 860, 0.16, 0.05, 'square', 0.002, 640, i * 0.085); }
  kick() { const D = this.dest('kick', {}); if (!D) return; if (this.smp(D, 'kick', 0.8)) return; this.osc(D, 240, 0.4, 0.12, 'sine', 0.002, 110); this.hiss(D, 1500, 0.12, 0.05); }
  splash(o: Snd = {}) { const D = this.dest('splash', o); if (!D) return; if (this.smp(D, 'splash', 0.8)) return; this.hiss(D, 900, 0.3, 0.7, 0.7, 0.02, 0, 420); }
  glint(o: Snd = {}) { const D = this.dest('glint', o); if (!D) return; if (this.smp(D, 'glint', 0.6)) return; [1320, 1760, 2217].forEach((f, i) => this.osc(D, f, 0.09, 0.5, 'sine', 0.004, f, i * 0.07)); }
  good() { const D = this.dest('good', {}); if (!D) return; if (this.smp(D, 'good', 0.6)) return; [523.25, 659.25, 880].forEach((f, i) => this.osc(D, f, 0.14, 0.5, 'triangle', 0.006, f, i * 0.09)); }
  soft() { const D = this.dest('soft', {}); if (!D) return; if (this.smp(D, 'soft', 0.7)) return; this.osc(D, 330, 0.13, 0.3, 'triangle', 0.01, 262); }
  yawn(o: Snd = {}) { const D = this.dest('yawn', o); if (!D) return; if (this.smp(D, 'yawn', 0.8)) return; this.osc(D, 210, 0.2, 1.3, 'triangle', 0.3, 120); this.hiss(D, 500, 0.08, 1.2, 1, 0.4); }
  /** 一片花开了 */
  bloom(o: Snd = {}) { const D = this.dest('bloom', { far: 80, ...o }); if (D) this.smp(D, 'bloom', 0.75); }
  door(o: Snd = {}) { const D = this.dest('door', { far: 40, ...o }); if (D) this.smp(D, 'door', 0.8); }
  /** 叶笛：薄薄的「吱——」 */
  flute(f: number, o: Snd = {}) { const D = this.dest('flute', o); if (!D) return; if (this.smp(D, 'flute', 0.6, f / 880)) return; this.osc(D, f, 0.16, 0.5, 'sawtooth', 0.03, f * 1.02); this.osc(D, f * 2.01, 0.07, 0.42, 'square', 0.03); this.hiss(D, f * 2, 0.05, 0.4, 2, 0.02); }
  /** 宝宝：咕？ */
  squeak(o: Snd = {}) { const D = this.dest('squeak', { far: 30, ...o }); if (!D) return; if (this.smp(D, 'squeak', 0.7)) return; this.osc(D, 420, 0.22, 0.22, 'triangle', 0.02, 760); }
  page() { const D = this.dest('page', {}); if (D) this.smp(D, 'page', 0.7); }
  beat(last: boolean) { const D = this.dest('beat', {}); if (!D) return; if (this.smp(D, 'stone', 0.6, (last ? STONES[2] : STONES[0]) * 2 / 440)) return; this.osc(D, last ? STONES[2] * 2 : STONES[0] * 2, 0.3, 0.7); }

  update(dt: number) {
    this.voice();
    const P = this.P, ac = this.ac, p = P.local();
    if ((this.poll -= dt) <= 0) {
      this.poll = 0.3; let mute = false, m = true; try { mute = localStorage.getItem('qhd_mute') === '1'; m = localStorage.getItem('qhd_music') !== '0'; } catch { /* */ } this.on = !mute; this.musOn = m && !mute;
      if (ac) {
        const say = P.g.ui.busy() || this.telling, T = ac.currentTime, song = (P.tree as unknown as { song: number }).song >= 0, band = P.s.stage === 'chorus' && P.s.root && !P.s.sung, play = song || !!P.shout || (P.harp as unknown as { seq: unknown }).seq; // 大家自己在奏乐的时候，背景音乐让开
        this.out.gain.setTargetAtTime(mute ? 0 : say ? 0.6 : 0.9, T, 0.15); this.mus!.gain.setTargetAtTime(this.musOn && !play ? (band ? 0.12 : say ? 0.24 : 0.55) : 0, T, play ? 0.25 : say ? 0.18 : 0.7); this.amb!.gain.setTargetAtTime(mute ? 0 : say ? 0.3 : 0.5, T, 0.4);
        if (this.idx) { const lake = Math.max(0, Math.min(1, p.z > -20 ? 1 - (p.z + 20) / 16 : p.z > -64 ? 1 : 1 - (-64 - p.z) / 12)), bam = Math.max(0, 1 - Math.min(Math.hypot(p.x - 14, p.z - 22), Math.hypot(p.x + 14, p.z - 22), Math.hypot(p.x + 21, p.z), Math.hypot(p.x - 21, p.z)) / 14), mist = P.look5.mist; this.loop('amb_wind', 0.5 + 0.2 * (1 - mist)); this.loop('amb_lake', lake * 0.85); this.loop('amb_bamboo', bam * 0.6); }
      }
    }
    if (ac && this.idx && this.pcm && ac.state === 'running') {
      const w = this.want(); if ((P.tree as unknown as { song: number }).song < 0 || this.cur?.name !== 'stones') { if (this.cur?.name !== w) this.play(w); } this.roll();
      // 鸟叫：听风铃的时候不叫，免得孩子听错
      if ((this.birdT -= dt) <= 0) { this.birdT = 9 + Math.random() * 13; if (P.s.stage !== 'bells' && !P.g.ui.busy()) { const a = Math.random() * 6.28, at: XZ = [p.x + Math.cos(a) * 16, p.z + Math.sin(a) * 16], D = this.dest('bird', { at, far: 60 }); if (D) this.smp(D, Math.random() < 0.4 ? 'uguisu' : 'bird_' + (1 + Math.floor(Math.random() * 3)), 0.55, 0.95 + Math.random() * 0.1); } }
    }
    // 脚步：慢走几乎听不见，跑起来「啪嗒啪嗒」；草地、泥路、木头不一样
    const d = Math.hypot(p.x - this.last.x, p.z - this.last.z), v = d / Math.max(dt, 1e-3); this.last = { x: p.x, z: p.z }; if (d > 1.2 || v < 0.5 || P.busy) this.stepD = Math.min(this.stepD, 0.4);
    else if ((this.stepD += d) > (P.running ? 0.95 : 0.66)) { this.stepD = 0; const D = this.dest(P.running ? 'run' : 'step', {}); if (D) { const n = 1 + Math.floor(Math.random() * 3), wood = p.z < -24 && p.z > -62 && Math.hypot(p.x - 10, p.z + 34) > 3.4 && Math.hypot(p.x + 8, p.z + 46) > 4.4, way = Math.abs(p.x) < 2 && p.z > 8 || Math.hypot(p.x, p.z + 1) < 4; if (!this.smp(D, `step_${wood ? 'w' : way ? 'd' : 'g'}_${n}`, P.running ? 0.30 : 0.07, 0.94 + Math.random() * 0.12)) this.hiss(D, P.running ? 520 : 900, P.running ? 0.12 : 0.025, 0.08, 0.8, 0.005); } }
  }
  dispose() { this.dead = true; this.bufs.clear(); this.songs.clear(); this.loops.clear(); this.pcm = null; removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.ac) { (window as any).__qhdOwnMusic = false; void this.ac.close(); } this.ac = null; }
}
