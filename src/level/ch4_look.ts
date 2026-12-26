// 第四章的白天温室：换成明亮的天空和淡淡的水汽，收起第一章的背景；离开时全部还原。
import * as THREE from 'three';
export function applyGreenhouse(): () => void {
  const q = (window as any).__qhd, un: (() => void)[] = [], sc = q?.scene as THREE.Scene | undefined; if (!sc) return () => {};
  for (const n of ['backdrop', 'sun_rays']) { const o = sc.getObjectByName(n); if (o) { const v = o.visible; o.visible = false; un.push(() => { o.visible = v; }); } }
  const bg = sc.background, f = sc.fog as THREE.Fog | null, fs = f ? [f.color.getHex(), f.near, f.far] : null;
  const c = document.createElement('canvas'); c.width = 4; c.height = 256; const x = c.getContext('2d')!, gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#7fb6d6'); gr.addColorStop(0.55, '#cfe8e2'); gr.addColorStop(1, '#e9f0d2'); x.fillStyle = gr; x.fillRect(0, 0, 4, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; sc.background = t; if (f) { f.color.setHex(0xd2e6da); f.near = 40; f.far = 170; }
  un.push(() => { sc.background = bg; t.dispose(); if (f && fs) { f.color.setHex(fs[0]); f.near = fs[1]; f.far = fs[2]; } });
  const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) { const v = G.value; G.value = 1e-6; un.push(() => { G.value = v; }); }
  return () => { for (const f of un.reverse()) f(); };
}
