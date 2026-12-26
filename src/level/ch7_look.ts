// 第七章的天空、光和雾：有极光的深夜 → 天边发粉 → 太阳出来；派派走进雾里时四周全白。收起第一章的背景，离开时全部还原。
import * as THREE from 'three';

export type Sky = 'haze' | 'night' | 'white' | 'dawn' | 'gold';
interface Tone { sky: number; fog: [number, number]; sun: number; sunK: number; hi: number; lo: number; hemi: number; ex: number; aurora: number }
const T: Record<Sky, Tone> = {
  haze: { sky: 0x6f84a2, fog: [2.5, 20], sun: 0xb9ccf4, sunK: 0.95, hi: 0x9db4dc, lo: 0x55698a, hemi: 1.2, ex: 1.12, aurora: 0 },
  night: { sky: 0x22375f, fog: [60, 260], sun: 0xc4d6ff, sunK: 1.25, hi: 0x9db8e4, lo: 0x5f7596, hemi: 1.2, ex: 1.14, aurora: 1 },
  white: { sky: 0xdfe6ee, fog: [0.6, 6.5], sun: 0xe6ecf6, sunK: 0.9, hi: 0xe6edf6, lo: 0xb4bfcf, hemi: 1.35, ex: 0.95, aurora: 0 },
  dawn: { sky: 0xe3b9bd, fog: [55, 240], sun: 0xffc9a4, sunK: 1.9, hi: 0xf0dbe2, lo: 0xa99db4, hemi: 1.1, ex: 1, aurora: 0.12 },
  gold: { sky: 0xf6d9a4, fog: [70, 280], sun: 0xffe0a4, sunK: 2.7, hi: 0xfff0d6, lo: 0xb7b48c, hemi: 1.1, ex: 1, aurora: 0 },
};
export class SkyLook {
  private un: (() => void)[] = []; private f: THREE.Fog | null = null; private bg = new THREE.Color(T.night.sky); private sun: THREE.DirectionalLight | null = null; private hemi: THREE.HemisphereLight | null = null; private r?: THREE.WebGLRenderer;
  private aur: THREE.Mesh[] = []; private c = new THREE.Color(); private k = 0; private t = 0; sky: Sky = 'night'; /** 这一帧是不是直接跳到新的天色 */ jump = false; /** 脚下是什么颜色：雪地往上反蓝光，草地反绿光（人物身上看得出来） */ ground: number | null = null; private g2 = new THREE.Color(); /** 大雾散开多少：0 只看得见几米 … 1 看得见整个平台 */ thin = 0;
  constructor(root: THREE.Group) {
    const q = (window as any).__qhd, sc = q?.scene as THREE.Scene | undefined; if (!sc) return;
    for (const n of ['backdrop', 'sun_rays']) { const o = sc.getObjectByName(n); if (o) { const v = o.visible; o.visible = false; this.un.push(() => { o.visible = v; }); } }
    const bg = sc.background, f = this.f = sc.fog as THREE.Fog | null, fs = f ? [f.color.getHex(), f.near, f.far] : null; sc.background = this.bg; this.un.push(() => { sc.background = bg; if (f && fs) { f.color.setHex(fs[0]); f.near = fs[1]; f.far = fs[2]; } });
    const r = this.r = q.renderer as THREE.WebGLRenderer, so = q.sunOff, ex = r.toneMappingExposure; q.sunOff = [18, 30, 16]; this.un.push(() => { (window as any).__qhd.sunOff = so; r.toneMappingExposure = ex; });
    sc.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as unknown as THREE.HemisphereLight; if (!l.isLight) return; const c0 = l.color.getHex(), k0 = l.intensity; this.un.push(() => { l.color.setHex(c0); l.intensity = k0; });
      if (h.isHemisphereLight) { const g0 = h.groundColor.getHex(); this.un.push(() => h.groundColor.setHex(g0)); this.hemi = h; } else if (l.isDirectionalLight && l.castShadow) this.sun = l; else if (l.isDirectionalLight) { l.color.setHex(0xeaf2ff); l.intensity = k0 * 0.4; } else l.color.setHex(0xfff2e6); });
    for (const ps of q.composer?.passes ?? []) { if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.4; b.strength = 0.14; this.un.push(() => { b.threshold = a; b.strength = c; }); }
      const u = (ps as { uniforms?: Record<string, { value: any }> }).uniforms; if (u?.warmDark && u.gold) { const a = u.warmDark.value.clone(), b = u.gold.value.clone(); for (const v of [u.warmDark.value, u.gold.value]) { const m = (v.x + v.y + v.z) / 3; if (Number.isFinite(m)) v.set(v.x * 0.15 + m * 0.85, v.y * 0.15 + m * 0.85, v.z * 0.15 + m * 0.85); } this.un.push(() => { u.warmDark.value.copy(a); u.gold.value.copy(b); }); } }
    const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) { const v = G.value; G.value = 1e-6; this.un.push(() => { G.value = v; }); }
    // 极光：三条弯弯的光带，挂在大门后面的天上
    for (let k = 0; k < 3; k++) { const n = 60, pos: number[] = [], col: number[] = [], idx: number[] = []; for (let i = 0; i <= n; i++) { const u = i / n, x = (u - 0.5) * 210, z = -128 - k * 13 + Math.sin(u * 7 + k * 2) * 13; for (let s = 0; s < 3; s++) { pos.push(x, 26 + k * 9 + Math.sin(u * 5 + k) * 6 + s * (13 + k * 3), z); const e = Math.sin(u * Math.PI); this.c.setHex(s === 0 ? 0x2fe39a : s === 1 ? 0x4fd7c8 : 0x7a6ae0).multiplyScalar(e * [0.95, 0.5, 0][s]); col.push(this.c.r, this.c.g, this.c.b); if (i < n && s < 2) { const a = i * 3 + s; idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); } } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); const m = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false, toneMapped: false }), o = new THREE.Mesh(g, m); o.name = 'ch7_aurora'; o.frustumCulled = false; o.visible = false; root.add(o); this.aur.push(o); this.un.push(() => { o.removeFromParent(); g.dispose(); m.dispose(); }); }
  }
  set(s: Sky, now = false) { this.sky = s; if (now) this.k = 1; }
  update(dt: number, now = false) {
    const to = T[this.sky], u = now || this.k === 1 ? 1 : Math.min(1, dt * 0.8); this.jump = u === 1; this.k = 0; this.t += dt; const mix = (c: THREE.Color, h: number) => c.lerp(this.c.setHex(h), u), go = (a: number, b: number) => a + (b - a) * u;
    mix(this.bg, to.sky); if (this.f) { this.f.color.copy(this.bg); this.f.near = go(this.f.near, to.fog[0]); this.f.far = go(this.f.far, to.fog[1] + (this.sky === 'white' ? this.thin * 22 : 0)); }
    if (this.sun) { mix(this.sun.color, to.sun); this.sun.intensity = go(this.sun.intensity, to.sunK); } if (this.hemi) { mix(this.hemi.color, to.hi); this.g2.setHex(to.lo); if (this.ground !== null) this.g2.lerp(this.c.setHex(this.ground), 0.6); this.hemi.groundColor.lerp(this.g2, u); this.hemi.intensity = go(this.hemi.intensity, to.hemi); } if (this.r) this.r.toneMappingExposure = go(this.r.toneMappingExposure, to.ex);
    this.aur.forEach((o, i) => { const m = o.material as THREE.MeshBasicMaterial; m.opacity = go(m.opacity, to.aurora * (0.72 + Math.sin(this.t * 0.7 + i * 2) * 0.22)); o.visible = m.opacity > 0.01; o.position.x = Math.sin(this.t * 0.13 + i) * 5; });
  }
  dispose() { for (const f of this.un.reverse()) f(); this.un = []; }
}
