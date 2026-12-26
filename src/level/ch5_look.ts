// 第五章的天空和雾：收起第一章的背景，换成春天的淡蓝天；雾林里雾很浓，敲响一只风铃就散一片。离开时全部还原。
import * as THREE from 'three';

const SKY = new THREE.Color(0xd3e6ee), MIST = new THREE.Color(0xe6e4ea);
export class SakuraLook {
  private un: (() => void)[] = []; private sc?: THREE.Scene; private bg = SKY.clone(); private f: THREE.Fog | null = null; private near = 45; private far = 150;
  /** 现在看得清多远（米，从镜头算起） */
  get sight() { return this.far; }
  constructor() {
    const q = (window as any).__qhd, sc = this.sc = q?.scene as THREE.Scene | undefined; if (!sc) return;
    for (const n of ['backdrop', 'sun_rays']) { const o = sc.getObjectByName(n); if (o) { const v = o.visible; o.visible = false; this.un.push(() => { o.visible = v; }); } }
    const bg = sc.background, f = this.f = sc.fog as THREE.Fog | null, fs = f ? [f.color.getHex(), f.near, f.far] : null; sc.background = this.bg;
    this.un.push(() => { sc.background = bg; if (f && fs) { f.color.setHex(fs[0]); f.near = fs[1]; f.far = fs[2]; } });
    // 春天上午的光：第一章的太阳是橙色的，会把粉色的花照成棕色
    const r = q.renderer as THREE.WebGLRenderer, so = q.sunOff, ex = r.toneMappingExposure; q.sunOff = [16, 34, 18]; r.toneMappingExposure = 1.08; this.un.push(() => { (window as any).__qhd.sunOff = so; r.toneMappingExposure = ex; });
    sc.traverse((o) => { const l = o as THREE.DirectionalLight, h = o as unknown as THREE.HemisphereLight; if (!l.isLight) return; const c0 = l.color.getHex(), k0 = l.intensity; this.un.push(() => { l.color.setHex(c0); l.intensity = k0; });
      if (h.isHemisphereLight) { const g0 = h.groundColor.getHex(); this.un.push(() => h.groundColor.setHex(g0)); h.color.setHex(0xeef3ff); h.groundColor.setHex(0xc9b3ae); h.intensity = 1.25; } else if (l.isDirectionalLight && l.castShadow) { l.color.setHex(0xfff0e0); l.intensity = 2.7; } else if (l.isDirectionalLight) { l.color.setHex(0xf0ecff); l.intensity = k0 * 0.5; } else l.color.setHex(0xfff2e6); });
    for (const ps of q.composer?.passes ?? []) { if ('threshold' in ps && 'strength' in ps) { const b = ps as { threshold: number; strength: number }, a = b.threshold, c = b.strength; b.threshold = 1.25; b.strength = 0.18; this.un.push(() => { b.threshold = a; b.strength = c; }); }
      const u = (ps as { uniforms?: Record<string, { value: any }> }).uniforms; if (u?.warmDark && u.gold) { const a = u.warmDark.value.clone(), b = u.gold.value.clone(); for (const v of [u.warmDark.value, u.gold.value]) { const m = (v.x + v.y + v.z) / 3; if (Number.isFinite(m)) v.set(v.x * 0.25 + m * 0.75, v.y * 0.25 + m * 0.75, v.z * 0.25 + m * 0.75); } this.un.push(() => { u.warmDark.value.copy(a); u.gold.value.copy(b); }); } }
    const G = (window as any).__qhdSunGlow as { value: number } | undefined; if (G) { const v = G.value; G.value = 1e-6; this.un.push(() => { G.value = v; }); }
  }
  /** mist：0 = 晴天，1 = 浓雾 */
  update(dt: number, mist: number, now = false) {
    const k = now ? 1 : Math.min(1, dt * 1.6), n = mist > 0 ? 45 + (2.5 - 45) * mist : 45, fr = 150 + (12.5 - 150) * mist; this.near += (n - this.near) * k; this.far += (fr - this.far) * k;
    const m = Math.max(0, Math.min(1, (150 - this.far) / 137.5)); this.bg.copy(SKY).lerp(MIST, m); if (this.f) { this.f.color.copy(this.bg); this.f.near = this.near; this.f.far = this.far; }
  }
  dispose() { for (const f of this.un.reverse()) f(); this.un = []; }
}
