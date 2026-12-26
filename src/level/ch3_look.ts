// 第三章的夜晚：调暗全场的灯、换夜空、收起第一章的背景；离开时全部还原。提灯是一盏跟着领队走的点光。
// 夜里不是全黑：半球光保证路和水边一直看得清，提灯只负责「身边更亮」。
import * as THREE from 'three';

export interface NightLook { lantern: THREE.PointLight; restore(): void }
export function applyNight(root: THREE.Group): NightLook {
  const q = (window as any).__qhd, un: (() => void)[] = [];
  const lantern = new THREE.PointLight(0xffc774, 9, 9, 1.3); lantern.name = 'ch3_lantern'; root.add(lantern); un.push(() => { lantern.removeFromParent(); lantern.dispose(); });
  const sc = q?.scene as THREE.Scene | undefined, r = q?.renderer as THREE.WebGLRenderer | undefined; if (!sc || !r) return { lantern, restore: () => un.forEach((f) => f()) };
  for (const n of ['backdrop', 'sun_rays']) { const o = sc.getObjectByName(n); if (o) { const v = o.visible; o.visible = false; un.push(() => { o.visible = v; }); } }
  sc.traverse((o) => {
    const l = o as THREE.DirectionalLight; if (!l.isLight || (o as unknown) === lantern) return;
    const c = l.color.getHex(), i = l.intensity; un.push(() => { l.color.setHex(c); l.intensity = i; });
    if ((l as unknown as THREE.HemisphereLight).isHemisphereLight) { const h = l as unknown as THREE.HemisphereLight, g = h.groundColor.getHex(); un.push(() => h.groundColor.setHex(g)); h.color.setHex(0x8fb0e0); h.groundColor.setHex(0x2a3540); h.intensity = 0.95; }
    else if (l.isDirectionalLight && l.castShadow) { l.color.setHex(0x9fbcf0); l.intensity = 0.75; }      // 月光
    else if (l.isDirectionalLight) { l.color.setHex(0xa9c0ea); l.intensity = i * 0.35; }
  });
  { const bg = sc.background, f = sc.fog as THREE.Fog | null, fs = f ? [f.color.getHex(), f.near, f.far] : null, e = r.toneMappingExposure;
    const c = document.createElement('canvas'); c.width = 4; c.height = 256; const x = c.getContext('2d')!, gr = x.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, '#0a1430'); gr.addColorStop(0.55, '#1a2f55'); gr.addColorStop(1, '#2c4a6c'); x.fillStyle = gr; x.fillRect(0, 0, 4, 256);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; sc.background = t; if (f) { f.color.setHex(0x223a58); f.near = 18; f.far = 120; } r.toneMappingExposure = 1.15;
    un.push(() => { sc.background = bg; t.dispose(); if (f && fs) { f.color.setHex(fs[0]); f.near = fs[1]; f.far = fs[2]; } r.toneMappingExposure = e; }); }
  const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) { const v = G.value; G.value = 1e-6; /* 设成 0 主循环就不再更新光晕，会留着上一帧的 */ un.push(() => { G.value = v; }); }
  return { lantern, restore: () => { for (const f of un.reverse()) f(); } };
}
