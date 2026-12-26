// 第五章灰盒的声音：风铃、竹管、大鼓、石琴、呼噜、花瓣风……全部现场合成，没有录音文件（用户 12-26 同意灰盒就带声音，不然没法试玩）。
// 正式的音乐、音效、配音等文字定稿以后再做。总开关跟着喇叭和 M 键走；网址带 ?music=0 时整个关掉。
import type { Ch5Play } from './chapter5_play';
import type { XZ } from './ch5_layout';

export interface Snd { at?: XZ; vol?: number; /** 声音传多远（米），默认 45 */ far?: number }
/** 石琴的三块石头：叶、月、星（《樱花》前三句只用到这三个音） */
export const STONES = [440, 493.88, 523.25];
/** 三根音管：越短声音越高 */
export const PIPES = [164.81, 220, 329.63];

export class Ch5Sound {
  private ac: AudioContext | null = null; private out!: GainNode; private noise!: AudioBuffer; private poll = 0; private on = true; private last = { x: 0, z: 0 }; private stepD = 0; private wind: GainNode | null = null;
  private wake = () => { if (this.ac?.state === 'suspended') void this.ac.resume(); }; private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); };
  /** 测试用：放过哪些声音 */
  log: string[] = [];
  constructor(private P: Ch5Play) {
    if (new URLSearchParams(location.search).get('music') === '0') return;
    try {
      const ac = this.ac = new (window.AudioContext || (window as any).webkitAudioContext)(); this.out = ac.createGain(); this.out.gain.value = 0.8; const lim = ac.createDynamicsCompressor(); this.out.connect(lim).connect(ac.destination);
      this.noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = this.noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const w = ac.createBufferSource(), f = ac.createBiquadFilter(); w.buffer = this.noise; w.loop = true; f.type = 'bandpass'; f.frequency.value = 420; f.Q.value = 0.5; this.wind = ac.createGain(); this.wind.gain.value = 0.02; w.connect(f).connect(this.wind).connect(this.out); w.start();
      addEventListener('pointerdown', this.wake); addEventListener('keydown', this.wake); document.addEventListener('visibilitychange', this.hide); this.wake(); (window as any).__qhdOwnMusic = true;
    } catch { this.ac = null; }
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
  bell(o: Snd = {}) { const D = this.dest('bell', { far: 60, ...o }); if (!D) return; for (const [m, v, d] of [[1, 0.22, 1.9], [2.76, 0.12, 1.1], [5.4, 0.05, 0.5]]) this.osc(D, 1568 * m, v, d); }
  /** 石琴：f = 频率 */
  stone(f: number, o: Snd = {}) { const D = this.dest('stone', { far: 90, ...o }); if (!D) return; this.osc(D, f, 0.32, 1.5, 'sine'); this.osc(D, f * 2, 0.08, 0.9); this.osc(D, f * 4.02, 0.05, 0.25); this.hiss(D, 3200, 0.05, 0.03, 0.8); }
  /** 竹管：呜—— */
  pipe(f: number, dur = 1.4, o: Snd = {}) { const D = this.dest('pipe', { far: 90, ...o }); if (!D) return; this.osc(D, f, 0.26, dur, 'triangle', 0.09); this.osc(D, f * 2, 0.05, dur * 0.8, 'sine', 0.12); this.hiss(D, f * 3, 0.05, dur * 0.7, 2, 0.06); }
  drum(o: Snd = {}, big = true) { const D = this.dest('drum', { far: 70, ...o }); if (!D) return; this.osc(D, big ? 130 : 210, 0.75, big ? 0.55 : 0.3, 'sine', 0.003, big ? 58 : 120); this.hiss(D, 700, 0.16, 0.05, 0.7); }
  /** 手按住鼓面：闷闷的一声 */
  mute(o: Snd = {}) { const D = this.dest('mute', o); if (!D) return; this.osc(D, 190, 0.4, 0.09, 'sine', 0.003, 150); }
  belly(o: Snd = {}, k = 1) { const D = this.dest('belly', { far: 60, ...o }); if (!D) return; this.osc(D, 190 * k, 0.5, 0.2, 'sine', 0.004, 105 * k); this.osc(D, 380 * k, 0.1, 0.09, 'triangle', 0.003, 210 * k); }
  snore(o: Snd = {}) { const D = this.dest('snore', { far: 24, ...o }); if (!D) return; this.osc(D, 74, 0.16, 0.95, 'sawtooth', 0.3, 60); this.hiss(D, 260, 0.13, 0.95, 1.6, 0.35); }
  gust() { const D = this.dest('gust', {}); if (!D) return; this.hiss(D, 380, 0.5, 1.6, 0.7, 0.3, 0, 900); }
  leaves(o: Snd = {}) { const D = this.dest('leaves', { far: 30, ...o }); if (!D) return; for (let i = 0; i < 4; i++) this.hiss(D, 4200, 0.07, 0.24, 0.8, 0.06, i * 0.19); }
  /** 敲木门 */
  knock(o: Snd = {}) { const D = this.dest('knock', { far: 40, ...o }); if (!D) return; this.osc(D, 250, 0.6, 0.13, 'sine', 0.002, 150); this.osc(D, 520, 0.16, 0.06, 'triangle', 0.002, 380); this.hiss(D, 1200, 0.14, 0.03, 0.8); }
  peck(o: Snd = {}) { const D = this.dest('peck', { far: 34, ...o }); if (!D) return; for (let i = 0; i < 5; i++) this.osc(D, 860, 0.16, 0.05, 'square', 0.002, 640, i * 0.085); }
  kick() { const D = this.dest('kick', {}); if (!D) return; this.osc(D, 240, 0.4, 0.12, 'sine', 0.002, 110); this.hiss(D, 1500, 0.12, 0.05); }
  splash(o: Snd = {}) { const D = this.dest('splash', o); if (!D) return; this.hiss(D, 900, 0.3, 0.7, 0.7, 0.02, 0, 420); }
  glint(o: Snd = {}) { const D = this.dest('glint', o); if (!D) return; [1320, 1760, 2217].forEach((f, i) => this.osc(D, f, 0.09, 0.5, 'sine', 0.004, f, i * 0.07)); }
  good() { const D = this.dest('good', {}); if (!D) return; [523.25, 659.25, 880].forEach((f, i) => this.osc(D, f, 0.14, 0.5, 'triangle', 0.006, f, i * 0.09)); }
  soft() { const D = this.dest('soft', {}); if (!D) return; this.osc(D, 330, 0.13, 0.3, 'triangle', 0.01, 262); }
  yawn(o: Snd = {}) { const D = this.dest('yawn', o); if (!D) return; this.osc(D, 210, 0.2, 1.3, 'triangle', 0.3, 120); this.hiss(D, 500, 0.08, 1.2, 1, 0.4); }
  beat(last: boolean) { const D = this.dest('beat', {}); if (!D) return; this.osc(D, last ? STONES[2] * 2 : STONES[0] * 2, 0.3, 0.7); }

  update(dt: number) {
    if ((this.poll -= dt) <= 0) { this.poll = 0.3; let mute = false; try { mute = localStorage.getItem('qhd_mute') === '1'; } catch { /* */ } this.on = !mute; if (this.ac) this.out.gain.setTargetAtTime(mute ? 0 : this.P.g.ui.busy() ? 0.55 : 0.85, this.ac.currentTime, 0.15); }
    // 脚步：慢走几乎听不见，跑起来「啪嗒啪嗒」
    const p = this.P.local(), d = Math.hypot(p.x - this.last.x, p.z - this.last.z), v = d / Math.max(dt, 1e-3); this.last = { x: p.x, z: p.z }; if (d > 1.2 || v < 0.5 || this.P.busy) this.stepD = Math.min(this.stepD, 0.4);
    else if ((this.stepD += d) > (this.P.running ? 0.95 : 0.66)) { this.stepD = 0; const D = this.dest(this.P.running ? 'run' : 'step', {}); if (D) this.hiss(D, this.P.running ? 520 : 900, this.P.running ? 0.3 : 0.05, 0.08, 0.8, 0.005); }
  }
  dispose() { removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.ac) { (window as any).__qhdOwnMusic = false; void this.ac.close(); } this.ac = null; }
}
