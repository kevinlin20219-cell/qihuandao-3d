// 主界面动态画面的 Worker：收图、收布局，自己转
import { Scene, drive, type Lay, type Pics } from './isles_gl';
let sc: Scene | null = null, d: ReturnType<typeof drive> | null = null; const post = (m: string) => (self as unknown as Worker).postMessage(m);
self.onmessage = (e: MessageEvent) => { const m = e.data as { ping?: number; cv?: OffscreenCanvas; pics?: Pics; lay?: Lay; force?: boolean; sel?: number; hov?: number; aim?: number[]; hold?: boolean; stop?: boolean };
  if (m.ping) { post('hi'); return; }
  try { if (m.cv && m.pics && m.lay) { sc = new Scene(m.cv, m.pics); sc.lay(m.lay); d = drive(sc, post, !!m.force); } else if (m.lay) sc?.lay(m.lay); if (sc) { if (m.sel) sc.sel = m.sel; if (m.hov !== undefined) sc.hov = m.hov; if (m.aim) sc.aim = m.aim; } if (m.hold !== undefined) d?.hold(m.hold); if (m.stop) { d?.stop(); self.close(); } } catch (x) { post('bad ' + x); } };
