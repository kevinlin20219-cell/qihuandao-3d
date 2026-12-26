// 第一、二章自己的背景音乐（用户 12-26）：按剧情换曲，两秒交叉淡化；风声和鸟叫也在这里。曲子全部自制，由 tools/audio/ch1/、tools/audio/ch2/ 生成。
// 曲子没下载好以前，公用的那首（src/music.ts）照常放；第一首真正响起来时才让它收声（window.__qhdOwnMusic），不会有一段没声音。
// 自己计时（每 0.1 秒看一次），不靠游戏逐帧推动：停在过关面板、暂停页时，曲子照样接得上。
// 总开关跟着左下角的喇叭和 M 键走；说话时音乐自动压低。网址 ?music=old 用回原来的那首，?music=0 整个关掉。
import type { Game } from '../game';

export interface TuneCfg {
  base: string;
  /** 现在该放哪一首 */
  want(cur: string | null): string;
  /** 接下来多半会用到哪一首：先把文件下好，不解码 */
  next: Record<string, string>;
  /** 平时的风（和 music.ts 里 MOODS 的 wind 同一个刻度）、鸟叫多少 */
  wind: Record<string, number>; birds: Record<string, number>;
  gust?(): boolean;
  busy(): boolean;
  /** 场景加载完了没有：没完先不抢下载 */
  ready(): boolean;
}
interface Idx { music: Record<string, { file: string; len: number }> }
const W = window as any, OUT = 1.4, WIND_K = 0.9, GUST = 0.16; // 风的大小照 music.ts：用户 11-03 调到 0.9，别改轻

export class ChapterTune {
  private ac: AudioContext | null = null; private mus!: GainNode; private windG!: GainNode; private windF!: BiquadFilterNode; private idx: Idx | null = null;
  private files = new Map<string, Promise<ArrayBuffer | null>>(); private songs = new Map<string, AudioBuffer>(); private busyLoad = ''; private retry = 0;
  private cur: { name: string; g: GainNode; next: number; src: AudioBufferSourceNode[] } | null = null;
  private dead = false; private started = false; private wait = 0; private poll = 0; private gusting = false; private fx = true; private timer = 0; private last = performance.now();
  private wake = () => { if (this.ac?.state === 'suspended' && !document.hidden) void this.ac.resume(); };
  private hide = () => { if (this.ac) void (document.hidden ? this.ac.suspend() : this.ac.resume()); }; // 切到别的页面就停声
  /** 测试用：放过的曲子、没下到的文件 */
  log: string[] = []; missing: string[] = [];
  constructor(private C: TuneCfg) {
    const q = new URLSearchParams(location.search).get('music'); if (q === '0' || q === 'old') { this.dead = true; return; }
    addEventListener('pointerdown', this.wake); addEventListener('keydown', this.wake); document.addEventListener('visibilitychange', this.hide); W.__qhdTune = this;
    this.timer = window.setInterval(() => { const n = performance.now(), dt = Math.min(1, (n - this.last) / 1000); this.last = n; this.tick(dt); }, 100);
  }
  get playing() { return this.cur?.name ?? null; }
  /** 测试用：现在的音量 */
  get levels() { return { music: this.mus?.gain.value ?? 0, wind: this.windG?.gain.value ?? 0, state: this.ac?.state ?? 'none', own: W.__qhdOwnMusic === this, songs: this.songs.size }; }

  private async load() {
    try { this.idx = await fetch(this.C.base + 'index.json').then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); }); } catch (e) { console.warn('章节音乐没加载到，先放原来那首', e); setTimeout(() => { if (!this.dead) void this.load(); }, 15000); return; }
    if (this.dead) return;
    try {
      const ac = this.ac = new (W.AudioContext || W.webkitAudioContext)() as AudioContext, G = (v: number, to: AudioNode) => { const g = ac.createGain(); g.gain.value = v; g.connect(to); return g; };
      this.mus = G(0, ac.destination); this.windG = G(0, ac.destination); if (document.hidden) void ac.suspend(); else this.wake();
      const nb = ac.createBuffer(1, ac.sampleRate * 4, ac.sampleRate), d = nb.getChannelData(0); let b = 0; for (let i = 0; i < d.length; i++) { b = 0.985 * b + 0.15 * (Math.random() * 2 - 1); d[i] = b; }
      const s = ac.createBufferSource(); s.buffer = nb; s.loop = true; this.windF = ac.createBiquadFilter(); this.windF.type = 'bandpass'; this.windF.frequency.value = 500; this.windF.Q.value = 0.7; s.connect(this.windF).connect(this.windG); s.start();
    } catch (e) { this.ac = null; console.warn('章节音乐无法启动', e); }
  }
  private file(n: string) {
    let f = this.files.get(n); if (!f) { const m = this.idx?.music[n]; f = m ? fetch(this.C.base + m.file).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.arrayBuffer(); }).catch(() => null) : Promise.resolve(null); this.files.set(n, f); } return f;
  }
  /** 把一首解码好；没下到就过一会儿再试，期间上一首（或公用的那首）继续放 */
  private async fetchSong(n: string) {
    this.busyLoad = n; const raw = await this.file(n); this.files.delete(n); let buf: AudioBuffer | null = null; if (raw && !this.dead && this.ac) try { buf = await this.ac.decodeAudioData(raw); } catch { /* 文件坏了 */ }
    this.busyLoad = ''; if (this.dead) return; if (buf) this.songs.set(n, buf); else { this.retry = 10; if (!this.missing.includes(n)) this.missing.push(n); }
  }
  private play(n: string) {
    const ac = this.ac!, old = this.cur, g = ac.createGain(), t = ac.currentTime; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(1, t + (old ? 2 : 1.2)); g.connect(this.mus); this.cur = { name: n, g, next: 0, src: [] }; this.log.push(n); W.__qhdOwnMusic = this;
    if (old) { old.g.gain.cancelScheduledValues(t); old.g.gain.setTargetAtTime(0, t, 0.7); setTimeout(() => { for (const s of old.src) try { s.stop(); } catch { /* */ } old.g.disconnect(); if (old.name !== this.cur?.name) this.songs.delete(old.name); }, 3600); }
    const nx = this.C.next[n]; if (nx) setTimeout(() => { if (!this.dead && this.cur?.name === n && !this.songs.has(nx)) void this.file(nx); }, 6000);
  }
  /** 曲子首尾相接：下一遍在上一遍的余音里开始 */
  private roll() {
    const c = this.cur, ac = this.ac!, b = c && this.songs.get(c.name); if (!c || !b || (c.next && ac.currentTime < c.next - 1.5)) return;
    const s = ac.createBufferSource(), t0 = Math.max(c.next, ac.currentTime + 0.05); s.buffer = b; s.connect(c.g); s.start(t0); c.src.push(s); if (c.src.length > 3) c.src.shift(); c.next = t0 + this.idx!.music[c.name].len;
  }
  /** 鸟叫：两三声快速上滑的短音，随机左右（和 music.ts 一样） */
  private bird() {
    const ac = this.ac!, pan = ac.createStereoPanner?.(); if (pan) { pan.pan.value = Math.random() * 1.6 - 0.8; pan.connect(ac.destination); } const base = 2600 + Math.random() * 1600, n = 2 + Math.floor(Math.random() * 3), t = ac.currentTime + 0.05;
    for (let i = 0; i < n; i++) { const s = t + i * (0.09 + Math.random() * 0.05), o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(base, s); o.frequency.exponentialRampToValueAtTime(base * (1.3 + Math.random() * 0.4), s + 0.06); g.gain.setValueAtTime(0.0001, s); g.gain.linearRampToValueAtTime(0.018 * OUT, s + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, s + 0.08); o.connect(g).connect(pan ?? ac.destination); o.start(s); o.stop(s + 0.1); if (i === n - 1) o.onended = () => pan?.disconnect(); }
  }
  private tick(dt: number) {
    if (this.dead) return;
    if (!this.started) { this.wait += dt; if (!this.C.ready() && this.wait < 60) return; this.started = true; void this.load(); return; }
    const ac = this.ac; if (!ac || !this.idx || ac.state !== 'running') return; // 网页还没放行声音：公用的那首照旧
    this.retry -= dt; const w = this.C.want(this.cur?.name ?? null);
    if (this.cur?.name !== w) { if (this.songs.has(w)) this.play(w); else if (!this.busyLoad && this.retry <= 0) void this.fetchSong(w); }
    this.roll(); if (!this.cur) return;
    const T = ac.currentTime, gust = !!this.C.gust?.(), turn = gust !== this.gusting; this.gusting = gust;
    if ((this.poll -= dt) <= 0 || turn) {
      this.poll = 0.3; let mute = false, m = true; try { mute = localStorage.getItem('qhd_mute') === '1'; m = localStorage.getItem('qhd_music') !== '0'; } catch { /* 无痕窗口 */ } this.fx = !mute;
      const say = this.C.busy(), v = !m || mute ? 0 : (say ? 0.26 : 0.6) * (gust ? 0.55 : 1); this.mus.gain.setTargetAtTime(v, T, say || gust ? 0.18 : 0.6); // 音量照第三章；阵风来时音乐再让一让，风声是提示
      this.windG.gain.setTargetAtTime(this.fx ? (gust ? GUST : this.C.wind[w] ?? 0.015) * WIND_K * OUT : 0, T, gust ? 0.3 : turn ? 1.5 : 1.2); if (Math.random() < 0.06) this.windF.frequency.setTargetAtTime(380 + Math.random() * 400, T, 3);
    }
    if (this.fx && !gust && Math.random() < 0.1 * (this.C.birds[w] ?? 1) * dt) this.bird();
  }
  dispose() {
    if (W.__qhdTune === this) W.__qhdTune = null; removeEventListener('pointerdown', this.wake); removeEventListener('keydown', this.wake); document.removeEventListener('visibilitychange', this.hide); if (this.dead) return; this.dead = true; clearInterval(this.timer);
    if (W.__qhdOwnMusic === this) W.__qhdOwnMusic = false; // 只收回自己的：第三章以后进章节时会先占上
    const ac = this.ac; this.ac = null; this.cur = null; this.songs.clear(); this.files.clear(); if (ac) { const t = ac.currentTime; for (const g of [this.mus, this.windG]) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(0, t, 0.12); } setTimeout(() => void ac.close(), 600); }
  }
}

// ---------- 第一章 ----------
// 第一章的场景一直留在内存里，不会释放，所以声音自己看着：进了别的章就收掉，回来再新建。
const BOULDER = 2, POINTS = 4, BRIDGE = 5, DEER = 6, DONE = 7; // = game.ts 的 Stage（从那边引进来会绕成一圈）
let ch1: ChapterTune | null = null, envOk = false, envAsked = false;
export function wakeCh1Audio() {
  if (ch1) return; const Q = W.__qhd as { game?: Game; playing?: boolean } | undefined, g = Q?.game; if (!g || !Q!.playing || g.chapter !== 'ch1') return;
  if (!envAsked) { envAsked = true; void Promise.resolve(W.__qhdEnvWait).catch(() => 0).then(() => { envOk = true; }); }
  ch1 = new ChapterTune({
    base: 'audio/ch1/', next: { gate: 'boulder', boulder: 'bridge', bridge: 'deer', deer: 'finale' }, wind: { gate: 0.015, boulder: 0.015, bridge: 0.07, deer: 0.02, finale: 0.01 }, birds: { gate: 1.2, boulder: 1, bridge: 0.2, deer: 0.7, finale: 1.4 },
    want: (c) => { const st = g.stage as number, z = g.leader.pos.z; return st >= DONE ? 'finale' : st >= DEER || z < -66 ? 'deer' : st >= BRIDGE || (st >= POINTS && z < (c === 'bridge' ? -36 : -40)) ? 'bridge' : st >= BOULDER ? 'boulder' : 'gate'; },
    gust: () => g.wind.phase === 'gust', busy: () => g.ui.busy(), ready: () => envOk,
  });
  const id = window.setInterval(() => { if (g.chapter !== 'ch1') { clearInterval(id); ch1?.dispose(); ch1 = null; } }, 150);
}
