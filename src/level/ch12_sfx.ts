// 第一、二章新加内容的小音效：全部用 WebAudio 现场合成，没有音频文件。跟着总的「声音」开关走（qhd_mute）。
type Env = [number, number][];
let ac: AudioContext | null = null, noiseBuf: AudioBuffer | null = null, out: GainNode | null = null;
function ctx() {
  if (!ac) { const C = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext; if (!C) return null; ac = new C(); out = ac.createGain(); out.gain.value = .5; out.connect(ac.destination); noiseBuf = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = noiseBuf.getChannelData(0); let s = 11; for (let i = 0; i < d.length; i++) { s = (s * 16807) % 2147483647; d[i] = s / 1073741823 - 1; } }
  if (ac.state !== 'running') void ac.resume(); return ac;
}
const gain = (t: number, e: Env) => { const g = ac!.createGain(); g.gain.setValueAtTime(.0001, t); for (const [dt, v] of e) g.gain.linearRampToValueAtTime(Math.max(.0001, v), t + dt); g.connect(out!); return g; };
/** 一个音：从 f0 滑到 f1 */
const tone = (t: number, f0: number, f1: number, dur: number, vol: number, type: OscillatorType = 'sine') => { const o = ac!.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); o.connect(gain(t, [[.006, vol], [dur * .4, vol * .35], [dur, 0]])); o.start(t); o.stop(t + dur + .03); };
/** 一阵沙沙声：过一个带通，从 f0 滑到 f1 */
const hiss = (t: number, f0: number, f1: number, q: number, dur: number, vol: number, at = .02) => { const s = ac!.createBufferSource(); s.buffer = noiseBuf; s.loop = true; s.playbackRate.value = .8 + Math.random() * .4; const f = ac!.createBiquadFilter(); f.type = 'bandpass'; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur); s.connect(f).connect(gain(t, [[at, vol], [dur * .5, vol * .6], [dur, 0]])); s.start(t, Math.random() * .5); s.stop(t + dur + .03); };
const S: Record<string, (t: number) => void> = {
  pick: (t) => { hiss(t, 900, 1800, 1.2, .10, .16); tone(t + .02, 330, 520, .10, .14, 'triangle'); },
  drop: (t) => { tone(t, 210, 95, .14, .42, 'triangle'); hiss(t, 700, 260, .9, .10, .30, .004); tone(t + .11, 160, 90, .08, .16, 'triangle'); },
  tick: (t) => { tone(t, 760, 620, .045, .16, 'square'); hiss(t, 2400, 1800, 2, .03, .10, .003); },
  roll: (t) => { for (let i = 0; i < 5; i++) { const u = t + i * .10; tone(u, 130 - i * 6, 85, .10, .20 - i * .028, 'triangle'); hiss(u, 420, 260, 1.1, .09, .12, .01); } },
  found: (t) => { tone(t, 660, 660, .16, .16); tone(t + .11, 990, 990, .30, .17); },
  shard: (t) => { [784, 988, 1175, 1568].forEach((f, i) => { tone(t + i * .085, f, f, .55, .15); tone(t + i * .085, f * 2.01, f * 2.01, .28, .045); }); },
  stone: (t) => { hiss(t, 180, 320, 1.4, .85, .55, .12); hiss(t, 620, 480, 2.2, .75, .16, .10); tone(t + .82, 95, 52, .22, .42, 'triangle'); },
  pull: (t) => { for (let i = 0; i < 4; i++) tone(t + i * .055 + Math.random() * .02, 150 + i * 24, 210 + i * 30, .07, .085, 'sawtooth'); hiss(t, 500, 900, 1.6, .30, .16, .06); },
  splash: (t) => { hiss(t, 1700, 480, .7, .55, .42, .012); hiss(t + .05, 3200, 1300, .8, .40, .16, .03); tone(t, 170, 70, .20, .28); for (let i = 0; i < 3; i++) tone(t + .20 + i * .09, 520 + i * 130, 900 + i * 160, .06, .06); },
};
export function sfx12(name: string) {
  try { if (localStorage.getItem('qhd_mute') === '1') return; } catch { /* 无痕窗口 */ }
  const f = S[name]; if (!f || (window as unknown as { __qhdManual?: boolean }).__qhdManual) return; const a = ctx(); if (a) f(a.currentTime + .01);
}
