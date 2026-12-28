// 第六章的天空、光和雾：晴天 → 金色的下午 → 暴风雪 → 粉紫色的黄昏 → 有极光的夜晚。收起第一章的背景，离开时全部还原。
import * as THREE from 'three';

export type Sky = 'day' | 'gold' | 'storm' | 'dusk' | 'night' | 'room';
interface Tone { sky: number; fog: [number, number]; sun: number; sunK: number; hi: number; lo: number; hemi: number; ex: number; aurora: number }
const T: Record<Sky, Tone> = {
  day: { sky: 0xaed3ee, fog: [60, 240], sun: 0xfff3e2, sunK: 2.5, hi: 0xe8f2ff, lo: 0xb7c6d8, hemi: 1.15, ex: 0.92, aurora: 0 },
  gold: { sky: 0xd9d3cf, fog: [55, 220], sun: 0xffdca6, sunK: 2.6, hi: 0xf4ecec, lo: 0xb9bfd2, hemi: 1.05, ex: 0.94, aurora: 0 },
  storm: { sky: 0x9fb0c2, fog: [9, 62], sun: 0xdfe8f4, sunK: 1.0, hi: 0xdbe6f2, lo: 0x9dadc0, hemi: 1.2, ex: 0.92, aurora: 0 },
  dusk: { sky: 0xd9b7c9, fog: [50, 210], sun: 0xffc3a6, sunK: 2.0, hi: 0xe9dcf0, lo: 0xa9a7c8, hemi: 1.1, ex: 0.98, aurora: 0 },
  night: { sky: 0x1d3358, fog: [45, 230], sun: 0xbcd4ff, sunK: 1.15, hi: 0x8fb0dc, lo: 0x54709a, hemi: 1.15, ex: 1.12, aurora: 1 },
  // 倒挂的小屋里面：只有灯光
  room: { sky: 0x1c130e, fog: [40, 120], sun: 0xffd9a8, sunK: 0.35, hi: 0xffe6c4, lo: 0xb98a5e, hemi: 1.75, ex: 1.0, aurora: 0 },
};
export class SnowLook {
  private un: (() => void)[] = []; private f: THREE.Fog | null = null; private bg = new THREE.Color(T.day.sky); private sun: THREE.DirectionalLight | null = null; private hemi: THREE.HemisphereLight | null = null; private r?: THREE.WebGLRenderer;
  private aur: THREE.Mesh[] = []; private c = new THREE.Color(); private k = 0; private t = 0; sky: Sky = 'day';
  constructor(root: THREE.Group) {
    const q = (window as any).__qhd, sc = q?.scene as THREE.Scene | undefined; if (!sc) return;
    for (const n of ['backdrop', 'sun_rays', 'life']) { const o = sc.getObjectByName(n); if (o) { const v = o.visible; o.visible = false; this.un.push(() => { o.visible = v; }); } }
    const bg = sc.background, f = this.f = sc.fog as THREE.Fog | null, fs = f ? [f.color.getHex(), f.near, f.far] : null; sc.background = this.bg; this.un.push(() => { sc.background = bg; if (f && fs) { f.color.setHex(fs[0]); f.near = fs[1]; f.far = fs[2]; } });
    const r = this.r = q.renderer as THREE.WebGLRenderer, so = q.sunOff, ex = r.toneMappingExposure; q.sunOff = [18, 30, 16]; this.un.push(() => { (window as any).__qhd.sunOff = so; r.toneMappingExposure = ex; });
    sc.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as unknown as THREE.HemisphereLight; if (!l.isLight) return; const c0 = l.color.getHex(), k0 = l.intensity; this.un.push(() => { l.color.setHex(c0); l.intensity = k0; });
      if (h.isHemisphereLight) { const g0 = h.groundColor.getHex(); this.un.push(() => h.groundColor.setHex(g0)); this.hemi = h; } else if (l.isDirectionalLight && l.castShadow) this.sun = l; else if (l.isDirectionalLight) { l.color.setHex(0xeaf2ff); l.intensity = k0 * 0.4; } else l.color.setHex(0xfff2e6); });
    for (const ps of q.composer?.passes ?? []) { if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.4; b.strength = 0.14; this.un.push(() => { b.threshold = a; b.strength = c; }); }
      const u = (ps as { uniforms?: Record<string, { value: any }> }).uniforms; if (u?.warmDark && u.gold) { const a = u.warmDark.value.clone(), b = u.gold.value.clone(); for (const v of [u.warmDark.value, u.gold.value]) { const m = (v.x + v.y + v.z) / 3; if (Number.isFinite(m)) v.set(v.x * 0.15 + m * 0.85, v.y * 0.15 + m * 0.85, v.z * 0.15 + m * 0.85); } this.un.push(() => { u.warmDark.value.copy(a); u.gold.value.copy(b); }); } }
    const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) { const v = G.value; G.value = 1e-6; this.un.push(() => { G.value = v; }); }
    // 极光：三条弯弯的光带，挂在大门后面的天上
    for (let k = 0; k < 3; k++) { const n = 60, pos: number[] = [], col: number[] = [], idx: number[] = []; for (let i = 0; i <= n; i++) { const u = i / n, x = (u - 0.5) * 210, z = -128 - k * 13 + Math.sin(u * 7 + k * 2) * 13; for (let s = 0; s < 3; s++) { pos.push(x, 26 + k * 9 + Math.sin(u * 5 + k) * 6 + s * (13 + k * 3), z); const e = Math.sin(u * Math.PI); this.c.setHex(s === 0 ? 0x2fe39a : s === 1 ? 0x4fd7c8 : 0x7a6ae0).multiplyScalar(e * [0.95, 0.5, 0][s]); col.push(this.c.r, this.c.g, this.c.b); if (i < n && s < 2) { const a = i * 3 + s; idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); } } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); const m = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false }), o = new THREE.Mesh(g, m); o.name = 'ch6_aurora'; o.frustumCulled = false; o.visible = false; root.add(o); this.aur.push(o); this.un.push(() => { o.removeFromParent(); g.dispose(); m.dispose(); }); }
  }
  set(s: Sky, now = false) { this.sky = s; if (now) this.k = 1; }
  update(dt: number, now = false) {
    const to = T[this.sky], u = now || this.k === 1 ? 1 : Math.min(1, dt * 0.55); this.k = 0; this.t += dt; const mix = (c: THREE.Color, h: number) => c.lerp(this.c.setHex(h), u), go = (a: number, b: number) => a + (b - a) * u;
    mix(this.bg, to.sky); if (this.f) { this.f.color.copy(this.bg); this.f.near = go(this.f.near, to.fog[0]); this.f.far = go(this.f.far, to.fog[1]); }
    if (this.sun) { mix(this.sun.color, to.sun); this.sun.intensity = go(this.sun.intensity, to.sunK); } if (this.hemi) { mix(this.hemi.color, to.hi); mix(this.hemi.groundColor, to.lo); this.hemi.intensity = go(this.hemi.intensity, to.hemi); } if (this.r) this.r.toneMappingExposure = go(this.r.toneMappingExposure, to.ex);
    this.aur.forEach((o, i) => { const m = o.material as THREE.MeshBasicMaterial; m.opacity = go(m.opacity, to.aurora * (0.72 + Math.sin(this.t * 0.7 + i * 2) * 0.22)); o.visible = m.opacity > 0.01; o.position.x = Math.sin(this.t * 0.13 + i) * 5; });
  }
  dispose() { for (const f of this.un.reverse()) f(); this.un = []; }
}
