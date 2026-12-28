// 主界面的循环曲（tools/film/menu_music.py 合成，site/film/menu.mp3）。片子放完、停在片名那一帧就起；进章节、重看片子时淡出。跟着游戏的声音开关走（qhd_mute、qhd_music）
let ctx: AudioContext | null = null, out: GainNode | null = null, on = false, buf: Promise<ArrayBuffer> | null = null; const VOL = .62, L = 60, PAD = .2;
const get = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } }, put = (k: string, v: string) => { try { localStorage.setItem(k, v); } catch { /* */ } };
export const musicOff = () => get('qhd_mute') === '1' || get('qhd_music') === '0';
export function preloadMusic() { buf ??= fetch('film/menu.mp3').then((r) => { if (!r.ok) throw new Error('menu.mp3 ' + r.status); return r.arrayBuffer(); }); buf.catch(() => { buf = null; }); }
const wake = () => { ctx?.resume().catch(() => { /* */ }); }, EV = ['pointerdown', 'keydown'] as const;
const vis = () => { if (!ctx) return; if (document.hidden) ctx.suspend().catch(() => { /* */ }); else wake(); };
export function startMusic() {
  if (on || musicOff()) return; on = true; preloadMusic(); let c: AudioContext; try { c = new AudioContext(); } catch { on = false; return; } ctx = c; const g = c.createGain(); out = g; g.gain.value = 0; g.connect(c.destination);
  EV.forEach((e) => addEventListener(e, wake, true)); document.addEventListener('visibilitychange', vis); // 浏览器要有一次点按才许出声
  buf!.then((b) => c.decodeAudioData(b.slice(0))).then((b) => { if (ctx !== c) return; const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + L; s.connect(g); s.start(0, PAD); g.gain.setValueAtTime(0, c.currentTime); g.gain.linearRampToValueAtTime(VOL, c.currentTime + 2.2); }).catch((e) => { console.warn('主界面音乐', e); if (ctx === c) stopMusic(0); });
}
export function stopMusic(fade = 1.1) {
  if (!on) return; on = false; const c = ctx, g = out; ctx = null; out = null; EV.forEach((e) => removeEventListener(e, wake, true)); document.removeEventListener('visibilitychange', vis);
  if (c && g) { const t = c.currentTime; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + fade); setTimeout(() => c.close().catch(() => { /* */ }), fade * 1000 + 120); }
}
export function toggleMusic() { if (on) { put('qhd_music', '0'); stopMusic(.4); } else { put('qhd_music', '1'); put('qhd_mute', '0'); startMusic(); } return on; }
