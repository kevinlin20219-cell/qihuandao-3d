// 第六章灰盒的声音：风（听得出从哪边来）、门后的「咚咚」、冰裂、滚雪球、水、雪橇铃……全部现场合成，没有录音文件。
// 正式的音乐、音效、配音等文字定稿以后再做。总开关跟着喇叭和 M 键走；网址带 ?music=0 时整个关掉。
import type { Ch6Play } from './chapter6_play';
import type { XZ } from './ch6_layout';

export interface Snd { at?: XZ; vol?: number; /** 声音传多远（米），默认 45 */ far?: number }
export class Ch6Sound {
  private ac: AudioContext | null = null; private out!: GainNode; private noise!: AudioBuffer; private poll = 0; private on = true; private last = { x: 0, z: 0 }; private stepD = 0; private wind: GainNode | null = null; private side: StereoPannerNode | null = null; private tone: BiquadFilterNode | null = null; private gale = 0; private from = 0;
  private wake = () => { if (this.ac?.state === 'suspended') void this.ac.resume(); }; private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); };
  /** 测试用：放过哪些声音 */
  log: string[] = [];
  constructor(private P: Ch6Play) {
    if (new URLSearchParams(location.search).get('music') === '0') return;
    try {
      const ac = this.ac = new (window.AudioContext || (window as any).webkitAudioContext)(); this.out = ac.createGain(); this.out.gain.value = 0.8; const lim = ac.createDynamicsCompressor(); this.out.connect(lim).connect(ac.destination);
      this.noise = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); const d = this.noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      const w = ac.createBufferSource(), f = ac.createBiquadFilter(); w.buffer = this.noise; w.loop = true; f.type = 'bandpass'; f.frequency.value = 420; f.Q.value = 0.5; this.wind = ac.createGain(); this.wind.gain.value = 0.02; this.tone = f; this.side = ac.createStereoPanner(); w.connect(f).connect(this.wind).connect(this.side).connect(this.out); w.start();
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
  /** 风：k = 多大（0…1），from = 从哪边来（-1 左 … 1 右，按镜头算） */
  blow(k: number, from: number) { this.gale = k; this.from = from; }
  /** 门后面的水撞门 */
  thud(o: Snd = {}) { const D = this.dest('thud', { far: 60, ...o }); if (!D) return; this.osc(D, 82, 0.8, 0.5, 'sine', 0.004, 46); this.hiss(D, 240, 0.2, 0.3, 0.7); }
  crack(o: Snd = {}) { const D = this.dest('crack', o); if (!D) return; for (let i = 0; i < 4; i++) this.hiss(D, 3400 - i * 500, 0.3, 0.05, 2, 0.002, i * 0.05); this.osc(D, 1900, 0.12, 0.12, 'triangle', 0.002, 700); }
  roll(o: Snd = {}) { const D = this.dest('roll', o); if (!D) return; this.hiss(D, 480, 0.35, 1, 0.6, 0.15, 0, 260); }
  /** 一阵大风「呼——」 */
  gust(o: Snd = {}) { const D = this.dest('gust', o); if (!D) return; this.hiss(D, 420, 0.5, 1.5, 0.7, 0.3, 0, 900); }
  puff(o: Snd = {}) { const D = this.dest('puff', o); if (!D) return; this.hiss(D, 900, 0.22, 0.3, 0.6, 0.02); }
  water(o: Snd = {}) { const D = this.dest('water', { far: 70, ...o }); if (!D) return; this.hiss(D, 700, 0.3, 1.8, 0.6, 0.3, 0, 1100); for (let i = 0; i < 5; i++) this.osc(D, 420 + i * 90, 0.05, 0.12, 'sine', 0.01, 640 + i * 60, i * 0.22); }
  valve(o: Snd = {}) { const D = this.dest('valve', { far: 60, ...o }); if (!D) return; this.osc(D, 180, 0.35, 0.4, 'triangle', 0.02, 260); this.hiss(D, 1400, 0.16, 0.4, 1, 0.05); }
  tick(o: Snd = {}) { const D = this.dest('tick', o); if (!D) return; this.osc(D, 1400, 0.12, 0.05, 'triangle', 0.002, 1100); }
  /** 冰格子「叮」 */
  ding(i = 0) { const D = this.dest('ding', {}); if (!D) return; this.osc(D, 880 * [1, 1.125, 1.25, 1.5][i % 4], 0.16, 0.7); this.osc(D, 2640, 0.04, 0.3); }
  bells(o: Snd = {}) { const D = this.dest('bells', o); if (!D) return; for (let i = 0; i < 3; i++) this.osc(D, 2093 + (i % 2) * 260, 0.07, 0.22, 'sine', 0.002, 2093, i * 0.13); }
  horn() { const D = this.dest('horn', {}); if (!D) return; this.osc(D, 392, 0.1, 0.25, 'sawtooth', 0.03); this.osc(D, 523, 0.1, 0.4, 'sawtooth', 0.03, 523, 0.24); }
  hum(o: Snd = {}) { const D = this.dest('hum', { far: 50, ...o }); if (!D) return; this.osc(D, 98, 0.35, 1.5, 'triangle', 0.3, 74); this.hiss(D, 200, 0.1, 1.3, 1, 0.4); }
  kick() { const D = this.dest('kick', {}); if (!D) return; this.osc(D, 240, 0.4, 0.12, 'sine', 0.002, 110); this.hiss(D, 1500, 0.12, 0.05); }
  good() { const D = this.dest('good', {}); if (!D) return; [523.25, 659.25, 880].forEach((f, i) => this.osc(D, f, 0.14, 0.5, 'triangle', 0.006, f, i * 0.09)); }
  soft() { const D = this.dest('soft', {}); if (!D) return; this.osc(D, 330, 0.13, 0.3, 'triangle', 0.01, 262); }
  beat(last: boolean) { const D = this.dest('beat', {}); if (!D) return; this.osc(D, last ? 784 : 523, 0.26, 0.4, 'triangle'); }

  update(dt: number) {
    if ((this.poll -= dt) <= 0) { this.poll = 0.3; let mute = false; try { mute = localStorage.getItem('qhd_mute') === '1'; } catch { /* */ } this.on = !mute; if (this.ac) this.out.gain.setTargetAtTime(mute ? 0 : this.P.g.ui.busy() ? 0.55 : 0.85, this.ac.currentTime, 0.15); }
    if (this.ac && this.wind) { const T = this.ac.currentTime; this.wind.gain.setTargetAtTime(0.016 + this.gale * 0.4, T, 0.25); this.side?.pan.setTargetAtTime(this.from * 0.85, T, 0.2); this.tone?.frequency.setTargetAtTime(380 + this.gale * 520, T, 0.3); }
    // 踩雪「咯吱咯吱」
    const p = this.P.local(), d = Math.hypot(p.x - this.last.x, p.z - this.last.z), v = d / Math.max(dt, 1e-3); this.last = { x: p.x, z: p.z }; if (d > 1.2 || v < 0.5 || this.P.busy) this.stepD = Math.min(this.stepD, 0.4);
    else if ((this.stepD += d) > (this.P.running ? 0.95 : 0.66)) { this.stepD = 0; const D = this.dest(this.P.running ? 'run' : 'step', {}); if (D) this.hiss(D, this.P.running ? 1500 : 1250, this.P.running ? 0.16 : 0.1, 0.11, 1.6, 0.02); }
  }
  dispose() { removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.ac) { (window as any).__qhdOwnMusic = false; void this.ac.close(); } this.ac = null; }
}
