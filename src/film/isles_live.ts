// 主界面动态画面的开关：先显示静态图（isles_map.ts 里的 <img>），图和遮罩下好、画出第一帧，再淡入动态画布。任何一步不行就留在静态图。?live=0 关，?live=1 强制开
import { Scene, drive, type Lay, type Pics } from './isles_gl';
export interface Live { set(m: { sel?: number; hov?: number; aim?: number[] }): void; lay(): void; stop(): void }
export function startLive(box: HTMLElement, dir: string, spots: { x: number; y: number; w: number }[], wm: number[]): Live | null {
  const q = new URLSearchParams(location.search).get('live'); if (q === '0' || matchMedia('(prefers-reduced-motion:reduce)').matches || typeof createImageBitmap !== 'function') return null;
  const cv = document.createElement('canvas'); cv.className = 'live'; box.appendChild(cv); let gone = false, send: ((m: Record<string, unknown>, tr?: Transferable[]) => void) | null = null; const wait: Record<string, unknown> = {};
  const lay = (): Lay => { const w = innerWidth, h = innerHeight, k = Math.max(w / 1920, h / 1080), bw = 1920 * k, bh = 1080 * k, path = box.querySelector<SVGPathElement>('.way .d'), pts: number[] = [];
    if (path) { const n = path.getTotalLength(), P: number[][] = []; let L = 0; for (let i = 0; i <= 700; i++) { const a = path.getPointAtLength(n * i / 700), x = a.x / 100 * w, y = a.y / 100 * h; if (i) L += Math.hypot(x - P[i - 1][0], y - P[i - 1][1]); P.push([x, y, L]); } let j = 1; for (let s = 0; s < L; s += 16) { while (j < 700 && P[j][2] < s) j++; const a = P[j - 1], b = P[j], f = (s - a[2]) / Math.max(1e-6, b[2] - a[2]); pts.push((a[0] + (b[0] - a[0]) * f) / w, (a[1] + (b[1] - a[1]) * f) / h); } }
    return { w, h, dpr: Math.min(devicePixelRatio || 1, 1.5, 2400 / w), bg: [(w - bw) / 2, (h - bh) * .6, bw, bh], path: pts, isles: spots.map((s, i) => { const sw = (h <= 660 ? .93 : 1) * Math.min(s.w / 100 * w, s.w * 1.7778 / 100 * h); return { x: s.x / 100 * w, y: s.y / 100 * h - (h <= 660 && s.y > 60 ? 16 : 0), w: sw, h: i === 6 ? sw * .8 : sw }; }) }; };
  const stop = () => { gone = true; send?.({ stop: true }); send = null; box.classList.remove('live'); cv.remove(); }, hear = (m: string) => { if (m === 'ready') box.classList.add('live'); else { console.warn('动态画面', m); stop(); } };
  const vis = () => { if (gone) { document.removeEventListener('visibilitychange', vis); return; } send?.({ hold: document.hidden }); }; document.addEventListener('visibilitychange', vis);
  const get = async (n: string) => { const r = await fetch(dir + n); if (!r.ok) throw new Error(n + ' ' + r.status); return createImageBitmap(await r.blob(), { premultiplyAlpha: 'premultiply' }); };
  (async () => {
    const [bg, bgm, wheel, ...o] = await Promise.all(['map.jpg', 'm0.webp', 'wheel.webp', ...[1, 2, 3, 4, 5].map((n) => n + '.webp'), '6w.webp', '7.webp', ...[1, 2, 3, 4, 5, 6, 7].map((n) => 'm' + n + '.webp')].map(get)); if (gone) return;
    const pics: Pics = { bg, bgm, wheel, isles: o.slice(0, 7), masks: o.slice(7), wm }, first = { lay: lay(), force: q === '1' };
    const local = () => { const sc = new Scene(cv, pics); sc.lay(first.lay); const d = drive(sc, hear, first.force); send = (m) => { if (m.lay) sc.lay(m.lay as Lay); if (m.sel) sc.sel = m.sel as number; if (m.hov !== undefined) sc.hov = m.hov as number; if (m.aim) sc.aim = m.aim as number[]; if (m.hold !== undefined) d.hold(m.hold as boolean); if (m.stop) d.stop(); }; };
    let W: Worker | null = null; if (typeof OffscreenCanvas !== 'undefined' && 'transferControlToOffscreen' in cv) { try { W = new Worker(new URL('./isles_worker.ts', import.meta.url), { type: 'module' }); const w = W; await new Promise<void>((ok, no) => { w.onerror = () => no(new Error('Worker 打不开')); w.onmessage = () => ok(); w.postMessage({ ping: 1 }); setTimeout(() => no(new Error('Worker 没回应')), 4000); }); } catch (e) { console.warn(String(e)); W?.terminate(); W = null; } } if (gone) { W?.terminate(); return; }
    if (W) { const w = W, c = cv.transferControlToOffscreen(); w.onmessage = (e) => hear(e.data as string); send = (m) => w.postMessage(m); w.postMessage({ cv: c, pics, ...first }, [c, bg, bgm, wheel, ...o]); } else local();
    send!(wait);
  })().catch((e) => { if (!gone) { console.warn('动态画面没开', e); stop(); } });
  return { set: (m) => { if (send) send(m); else Object.assign(wait, m); }, lay: () => send?.({ lay: lay() }), stop };
}
