// 机器人肚子里的样子：铜板铆钉墙、格栅地板、齿轮、管道，每个舱顶上一盏暖灯。全部在着色器里画，光自己算（不加真灯，别的材质不用重新编译）。
import * as THREE from 'three';
import { BELLY, CABIN } from './ch4_layout';

export type BellyKind = 'wall' | 'floor' | 'metal' | 'hazard' | 'safe' | 'door' | 'pipe' | 'void' | 'fire' | 'water' | 'heart';
const FS = `varying vec3 vW, vN; varying vec2 vUv; uniform vec3 uC; uniform float uT, uSing; uniform int uK;
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
// 舱外面：黑乎乎的机器里，一排排大齿轮和管子的影子在慢慢转
float gearS(vec2 p, vec2 o, float r, float te, float sp) { p -= o; float d = length(p), a = atan(p.y, p.x) + uT * sp; float ed = r * (1. + .10 * smoothstep(-.25, .25, sin(a * te))); float s = smoothstep(ed, ed - .05, d) * smoothstep(r * .16, r * .19, d); float hole = smoothstep(r * .42, r * .46, d) * smoothstep(r * .78, r * .74, d) * smoothstep(.20, .32, abs(sin(a * 2.5))); return s * (1. - hole); }
void main() { if (uK == 7) { // 剖面外头：隔着一层雾看见的温室——上面透亮，下面是花圃的绿，几条穹顶的肋、几团虚掉的叶子和光斑
    vec2 p = vW.xy; float x = p.x - ${BELLY[0].toFixed(1)}, y = p.y - 1.3; vec3 b = mix(vec3(.10, .22, .13), vec3(.30, .46, .40), smoothstep(-3.2, 1.2, y)); b = mix(b, vec3(.62, .78, .76), smoothstep(1.2, 4.2, y)); for (int k = 0; k < 2; k++) { float s = 1.3 + float(k) * .9; vec2 u = vec2(x * .55 * s + float(k) * 7., y * .55 * s); vec2 i = floor(u), f = fract(u) - .5; float r = .30 + .16 * h2(i + 2.); float d = length(f - (vec2(h2(i), h2(i + 5.)) - .5) * .3); b = mix(b, mix(vec3(.13, .30, .12), vec3(.42, .56, .24), h2(i + 9.)), smoothstep(r, r * .35, d) * .42 * step(.35, h2(i + 4.))); }
    float rib = smoothstep(.16, .05, abs(fract(x / 3.1 + y * .05) - .5) * 3.1) * smoothstep(.8, 2.2, y); b = mix(b, vec3(.70, .78, .70), rib * .35); vec2 q = vec2(x * .42, y * .42 + uT * .01); vec2 i2 = floor(q), f2 = fract(q) - .5; float bk = smoothstep(.17, .13, length(f2 - (vec2(h2(i2 + 1.), h2(i2 + 6.)) - .5) * .6)) * step(.68, h2(i2 + 12.)); b += vec3(.20, .17, .09) * bk; gl_FragColor = vec4(b, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  return; }
  if (uK == 8) { vec2 p = (vW.xy - vec2(${(BELLY[0] + 3.3).toFixed(1)}, .36)); float n = vn(vec2(p.x * 5., p.y * 3.4 - uT * 3.)) * .6 + vn(vec2(p.x * 11., p.y * 7. - uT * 5.2)) * .4; float f = n + .62 - p.y * .92; vec3 q = mix(vec3(.16, .02, .01), vec3(1.25, .30, .04), smoothstep(.45, .80, f)); q = mix(q, vec3(1.9, 1.15, .35), smoothstep(.82, 1.12, f)); gl_FragColor = vec4(q, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  return; }
  if (uK == 9) { vec2 p = vW.xy; vec3 q = mix(vec3(.015, .13, .19), vec3(.05, .42, .48), smoothstep(.30, 1.4, p.y)); q += vec3(.10, .30, .30) * smoothstep(.62, .75, vn(vec2(p.x * 3. + sin(p.y * 4. + uT), p.y * 2. - uT * .3))) * .5; for (int k = 0; k < 3; k++) { float s = 2.6 + float(k) * 1.6; vec2 u = vec2(p.x * s + sin(p.y * 5. + float(k)) * .15, p.y * s - uT * (.8 + .3 * float(k))); vec2 i = floor(u), f = fract(u) - .5; float r = .10 + .18 * h2(i); float d = length(f - (vec2(h2(i + 3.), h2(i + 5.)) - .5) * .4); q += vec3(.35, .75, .75) * step(.62, h2(i + 9.)) * (smoothstep(.035, .0, abs(d - r)) + .8 * smoothstep(.05, .0, length(f - (vec2(h2(i + 3.), h2(i + 5.)) - .5) * .4 - vec2(-r, r) * .4))); } gl_FragColor = vec4(q, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  return; }
  if (uK > 1 && uK != 4 && uK < 7 && vW.y > 2.83) discard; vec3 n = normalize(vN), c = uC; vec2 q = abs(n.z) > .6 ? vW.xy : abs(n.y) > .6 ? vW.xz : vW.zy; float d = vn(q * 2.1) * .6 + vn(q * 7.) * .4, spec = .35, bump = 0.; vec3 em = vec3(0.);
  if (uK == 0) { vec2 s = vec2(1.267, .93), p = q / s; p.x += .5 * mod(floor(p.y), 2.); vec2 i = floor(p), f = fract(p); vec2 e = min(f, 1. - f) * s; float m = min(e.x, e.y); c = mix(vec3(.235, .135, .078), vec3(.36, .215, .125), h2(i)) * (.62 + .62 * d); c = mix(c, vec3(.20, .36, .31), smoothstep(.60, .85, vn(q * 1.3 + 4.) * .7 + (1. - f.y) * .25 + d * .18) * .75); c *= mix(.32, 1., smoothstep(.006, .024, m)); c *= 1. + .35 * smoothstep(.045, .025, m) * smoothstep(.0, .03, e.y) * step(f.y, .5) * 0.;
    float cb = clamp(floor((vW.x - ${BELLY[0].toFixed(1)}) / ${CABIN.toFixed(2)}), 0., 2.); c *= cb < .5 ? vec3(1.12, .92, .78) : cb < 1.5 ? vec3(.50, 1.02, 1.12) : vec3(1.22, .86, .92); float ms = smoothstep(1.0, .0, vW.y + (d - .5) * 1.1); c = mix(c, vec3(.075, .115, .025) * (.7 + .6 * vn(q * 21.)), ms * .85); vec2 r = vec2(abs(e.x - .07), abs(fract(q.y / .186) - .5) * .186); float rv = e.x < .14 ? length(r) : length(vec2(abs(fract(q.x / .211) - .5) * .211, e.y - .07)); c = mix(c, c * 1.9 + .03, smoothstep(.030, .022, rv)); c *= 1. - .5 * smoothstep(.022, .030, rv) * smoothstep(.046, .032, rv); }
  else if (uK == 1) { vec2 p = q * 5.2; vec2 f = fract(p + .5 * mod(floor(p.yx), 2.)) - .5; float a = mod(floor(p.x) + floor(p.y), 2.) < .5 ? 1. : -1.; float bar = smoothstep(.09, .05, abs(f.x * .7071 + a * f.y * .7071)) * smoothstep(.36, .30, abs(f.x * .7071 - a * f.y * .7071)); float fw = smoothstep(.10, .45, fwidth(p.x) + fwidth(p.y)); bar = mix(bar, .33, fw); c = mix(vec3(.15, .165, .17), vec3(.21, .225, .23), bar) * (.7 + .5 * d); c = mix(c, vec3(.08, .12, .03), smoothstep(.58, .74, d) * .5); if (abs(n.z) > .6) { c = mix(vec3(.62, .43, .10), vec3(.07), step(.5, fract((q.x + q.y) * 1.9))) * (.6 + .5 * d); } spec = .6; }
  else if (uK == 3) { // 冲压机的锤头：红漆铁壳，漆皮磨掉露出钢，四边一排铆钉，下沿黄黑警示条
    vec2 ge = min(vUv, 1. - vUv); float ed = min(ge.x, ge.y), n2 = vn(q * 13.); c = mix(vec3(.60, .075, .040), vec3(.50, .055, .030), d); c *= mix(.78, 1.08, smoothstep(0., 1., vUv.y)); c *= mix(.45, 1., smoothstep(.006, .016, abs(ed - .085))); /* 一整块红漆铁，里面压一道框线 */
    float wear = smoothstep(.030, .012, ed + (n2 - .5) * .008); c = mix(c, vec3(.46, .49, .50), wear); float rv = length(ge - .045); c = mix(c, vec3(.66, .62, .50), smoothstep(.020, .013, rv));
    if (vUv.y < .22 && abs(n.y) < .6) { c = mix(vec3(.80, .54, .07), vec3(.045), smoothstep(.46, .50, fract((q.x + q.y) * 2.4)) * smoothstep(1., .96, fract((q.x + q.y) * 2.4))) * (.82 + .3 * d); c *= mix(.4, 1., smoothstep(.0, .02, .22 - vUv.y)); } if (n.z > .6) { vec2 t = (vUv - vec2(.5, .60)) * vec2(1.0, 1.2); float tr = max(abs(t.x) * 1.732 + t.y, -t.y * 2. ) - .02; tr = max(abs(t.x) * .866 + t.y * .5, -t.y) - .115; c = mix(c, vec3(.05), smoothstep(.028, .016, tr)); c = mix(c, vec3(.92, .66, .10) * (.85 + .3 * d), smoothstep(.006, -.006, tr)); float ex = min(max(abs(t.x) - .016, abs(t.y - .035) - .062), length(t - vec2(0., -.068)) - .019); c = mix(c, vec3(.05), smoothstep(.006, -.004, ex)); } /* 小心压到：黄三角 */ spec = 1.2; }
  else if (uK == 4) { float g = .5 + .5 * sin(uT * 2.2), bx = abs(fract((q.x - ${BELLY[0].toFixed(1)}) / ${CABIN.toFixed(2)}) * ${CABIN.toFixed(2)} - 3.3) - 1.1; vec2 t = vec2(bx, q.y); float ar = max(abs(t.x) - .46, t.y > 1.55 ? length(vec2(t.x, (t.y - 1.55) * .92)) - .47 : -1.); if (n.z < .6 || ar > 0.) discard; // 小拱里面：一片柔柔的绿光，中间一片叶子
    float r = length(vec2(t.x, (t.y - 1.35) * .8)); c = vec3(.02, .05, .02); em = mix(vec3(.10, .34, .10), vec3(.32, .78, .26), smoothstep(1.2, .1, r)) * (.72 + .28 * g) * (.86 + .28 * d); em *= mix(.45, 1., smoothstep(.0, -.09, ar)); vec2 l = vec2(t.x, t.y - 1.38); float w = .17 * pow(max(0., sin(3.1416 * clamp((l.y + .30) / .60, 0., 1.))), .75) * step(abs(l.y), .30), lf = smoothstep(.012, -.012, abs(l.x) - w), ve = smoothstep(.014, .004, abs(l.x)) + smoothstep(.012, .004, abs(fract((l.y - abs(l.x) * .8) * 7.) - .5) * .14) * step(.02, abs(l.x)); em = mix(em, vec3(.86, 1.25, .52), lf * .9); em *= 1. - .35 * lf * clamp(ve, 0., 1.); }
  else if (uK == 5) { vec2 p = q * vec2(3., 1.2); c = vec3(.27, .32, .335) * (.7 + .5 * d); float rv = length(abs(fract(q * vec2(4., 3.2)) - .5) - vec2(.36, .36)); c = mix(c, c * 1.8, smoothstep(.10, .06, rv)); if (uC.z > .9) { vec2 hs = vec2(1.75, 1.05), hf = fract(q / hs), he = min(hf, 1. - hf) * hs; c = mix(vec3(.070, .088, .092), vec3(.040, .092, .088), d) * (.6 + .5 * d); c *= mix(.35, 1., smoothstep(.006, .03, min(he.x, he.y))); float hr = min(length(vec2(abs(fract(q.y / .21) - .5) * .21, he.x - .08)), length(vec2(abs(fract(q.x / .25) - .5) * .25, he.y - .08))); c = mix(c, c * 2.1, smoothstep(.028, .018, hr)); } else if (abs(q.y - 1.3) < .16) c = mix(vec3(.75, .50, .10), vec3(.06), step(.5, fract((q.x + q.y + vW.z) * 2.6))) * (.7 + .4 * d); spec = .6; }
  else if (uK == 10) { c = vec3(.72, .09, .10) * (.85 + .3 * d); spec = 1.1; em = vec3(.42, .05, .05) * (.35 + .65 * pow(max(0., sin(uT * mix(11., 5.2, uSing))), 6.)); }
  else c *= .74 + .5 * d;
  vec3 V = normalize(vec3(0., .1, 1.)); float x = vW.x - ${BELLY[0].toFixed(1)}; float ci = clamp(floor(x / ${CABIN.toFixed(2)}), 0., 2.); vec3 lit = vec3(0.);
  for (int k = -1; k < 2; k++) { vec3 L = vec3(${BELLY[0].toFixed(1)} + (ci + float(k)) * ${CABIN.toFixed(2)} + 3.3, 2.38, ${BELLY[1].toFixed(1)} + .10) - vW; float r = length(L); float a = 1. / (1. + r * r * .16); vec3 lc = ci + float(k) < .5 ? vec3(1.62, .92, .40) : ci + float(k) < 1.5 ? vec3(.92, 1.26, 1.18) : vec3(1.62, .92, .72); lit += lc * a * (.28 + .92 * max(dot(n, L / r), 0.)); lit += vec3(1.6, 1.1, .6) * a * spec * pow(max(dot(n, normalize(L / r + V)), 0.), 22.); }
  lit += vec3(.13, .19, .25) * (.35 + .65 * max(n.z, 0.)) + vec3(.25, .13, .30) * uSing * (.4 + .3 * sin(uT * 3. - x * .8)) * max(n.z, 0.) * .5; if (uK == 0) { float sh = smoothstep(2.75, 1.9, vW.y) * smoothstep(-.1, .7, vW.y), fx = abs(fract(x / ${CABIN.toFixed(2)}) * ${CABIN.toFixed(2)} - 3.3); lit *= (.27 + .50 * sh) * mix(1., .40, smoothstep(1.1, 3.4, fx)); } if (uK == 1) lit *= .82; // 后墙压暗，人和机关跳出来
  gl_FragColor = vec4(c * lit * 1.12 + em, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export interface BellyLook { mat(kind: BellyKind, color?: number): THREE.ShaderMaterial; gear(r: number, teeth: number, h: number): THREE.BufferGeometry; tick(t: number, sing: number): void; dispose(): void }
export function bellyLook(origin: THREE.Vector3): BellyLook {
  const uT = { value: 0 }, uSing = { value: 1 }, res: { dispose(): void }[] = [], cache = new Map<string, THREE.ShaderMaterial>();
  return {
    mat(kind, color = 0x9a6a3a) {
      const key = kind + color; let m = cache.get(key); if (m) return m; const c = new THREE.Color(color); m = new THREE.ShaderMaterial({ uniforms: { uT, uSing, uO: { value: origin }, uC: { value: new THREE.Vector3(c.r, c.g, c.b) }, uK: { value: ['wall', 'floor', 'metal', 'hazard', 'safe', 'door', 'pipe', 'void', 'fire', 'water', 'heart'].indexOf(kind) } }, vertexShader: 'varying vec3 vW, vN; varying vec2 vUv; uniform vec3 uO; void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz - uO; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: FS }); cache.set(key, m); res.push(m); return m;
    },
    /** 立着的齿轮（面朝 +z） */
    gear(r, teeth, h) {
      const s = new THREE.Shape(), n = teeth * 4; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, q = i % 4 < 2 ? r : r * .82, e = (i % 4 === 0 ? .25 : i % 4 === 1 ? -.25 : 0) / n * Math.PI * 2; s[i ? 'lineTo' : 'moveTo'](Math.cos(a + e) * q, Math.sin(a + e) * q); }
      for (let k = 0; k < 5; k++) { const a0 = (k / 5) * Math.PI * 2 + .22, a1 = ((k + 1) / 5) * Math.PI * 2 - .22, p = new THREE.Path(); p.absarc(0, 0, r * .64, a0, a1, false); p.absarc(0, 0, r * .26, a1 - .12, a0 + .12, true); p.closePath(); s.holes.push(p); }
      const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: true, bevelSize: r * .025, bevelThickness: r * .03, bevelSegments: 1, curveSegments: 5 }); res.push(g); return g;
    },
    tick(t, sing) { uT.value = t; uSing.value += (sing - uSing.value) * .1; },
    dispose() { for (const r of res) r.dispose(); cache.clear(); },
  };
}
