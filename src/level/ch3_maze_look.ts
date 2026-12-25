// 灯塔底座迷宫的样子：砂岩石板地、砖墙、墙顶上的黄铜大齿轮和铜管。全部在着色器里画，光只有甲溯身边一圈 + 修好的齿轮四周（看得多远和灰盒时一样，难度不变）。
import * as THREE from 'three';

export interface MazeLook { mat(kind: 'floor' | 'wall' | 'brass' | 'gate'): THREE.ShaderMaterial; light(px: number, pz: number, gears: ([number, number] | null)[], t: number): void; gear(r: number, teeth: number, h: number): THREE.BufferGeometry; dispose(): void }
const FS = `varying vec3 vW, vN, vC; uniform vec4 uL[4]; uniform float uT; uniform int uK;
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
vec4 brick(vec2 p, vec2 s, float gap) { p /= s; float row = floor(p.y); p.x += mod(row, 2.) * .5 + (h2(vec2(row, 3.)) - .5) * .3; vec2 i = vec2(floor(p.x), row), f = fract(p); vec2 e = min(f, 1. - f) * s; float g = smoothstep(gap * .4, gap, min(e.x, e.y)); return vec4(g, h2(i), h2(i + 17.), min(e.x, e.y)); }
void main() {
  vec3 n = normalize(vN), c; float up = step(.5, n.y); vec2 q = vW.xz; float dirt = vn(q * 1.7) * .6 + vn(q * 6.3) * .4, spec = 0.;
  if (uK == 0) { vec4 b = brick(q + vec2(.13, .4), vec2(.62, .46), .030); c = mix(vec3(.60, .47, .30), vec3(.86, .71, .48), b.y) * (.80 + .32 * dirt) * (.94 + .12 * vn(q * 22.)); c = mix(c * .34, c, b.x); float cr = smoothstep(.04, .0, abs(vn(q * 2.6 + 9.) - .5)) * step(.62, b.z); c *= 1. - cr * .35; c = mix(c, vec3(.30, .36, .16), smoothstep(.66, .82, dirt) * .45); }
  else if (uK == 1) { vec2 p = up > .5 ? q : vec2(abs(n.x) > .5 ? vW.z : vW.x, vW.y * 1.0 + .02); vec4 b = up > .5 ? brick(p, vec2(.40, .275), .028) : brick(p, vec2(.36, .152), .020); c = mix(vec3(.17, .115, .085), vec3(.33, .225, .155), b.y) * (.74 + .5 * dirt); c = mix(c * .35, c, b.x); if (up < .5) c *= mix(.45, .95, smoothstep(.0, .45, vW.y)); else c = mix(c, vec3(.16, .20, .09), smoothstep(.60, .80, vn(q * 1.1 + 4.) * .7 + dirt * .3) * .55); }
  else if (uK == 2) { c = mix(vec3(.62, .38, .11), vec3(.92, .66, .26), .35 + .5 * up) * (.72 + .4 * vn(q * 9.)); spec = 1.; }
  else { vec2 p = up > .5 ? q : vec2(abs(n.x) > .5 ? vW.z : vW.x, vW.y); float pl = abs(fract(p.x * 3.6) - .5); c = vec3(.62, .17, .08) * (.75 + .4 * h2(vec2(floor(p.x * 3.6), 1.))) * (.8 + .4 * dirt); c *= smoothstep(.49, .44, pl); vec2 f = abs(fract((p - .0) / vec2(1.1, .8)) - .5); if (up < .5 && abs(f.y - .30) < .055) c = vec3(.17, .17, .19) * (.8 + .5 * dirt); if (up > .5) { vec2 z = fract(q / 1.1 + .5) - .5; float x = min(abs(z.x - z.y), abs(z.x + z.y)); c = mix(vec3(1.0, .78, .42), c, smoothstep(.045, .065, x)); } }
  float vis = 0.; vec3 lit = vec3(0.);
  for (int i = 0; i < 4; i++) { if (uL[i].w <= 0.) continue; vec3 d = vec3(uL[i].x - vW.x, uL[i].y - vW.y, uL[i].z - vW.z); float r = length(d.xz) + (i > 0 ? .8 : 0.); float v = 1. - smoothstep(1.5, 3.3, r); float nl = max(dot(n, normalize(d)), 0.); vis = max(vis, v); lit += (i == 0 ? vec3(1.18, .96, .66) : vec3(1.15, .72, .32)) * v * (.30 + 1.05 * nl); if (spec > 0.) lit += v * pow(nl, 12.) * vec3(1.6, 1.2, .7); }
  float dim = uK == 0 ? .030 : uK == 3 ? .34 : .115; vec3 cold = mix(vec3(.62, .74, 1.), vec3(1.), vis); gl_FragColor = vec4(c * (lit * (.93 + .07 * sin(uT * 6.)) + dim * (1. - vis) * cold * 1.5), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export function mazeLook(origin: THREE.Vector3): MazeLook {
  const uL = { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uT = { value: 0 }, res: { dispose(): void }[] = [], O = { value: origin };
  return {
    mat(kind) {
      const m = new THREE.ShaderMaterial({ uniforms: { uL, uT, uO: O, uK: { value: ['floor', 'wall', 'brass', 'gate'].indexOf(kind) } }, vertexShader: 'varying vec3 vW, vN, vC; uniform vec3 uO; void main() { mat4 M = modelMatrix;\n#ifdef USE_INSTANCING\n  M = modelMatrix * instanceMatrix;\n#endif\n  vec4 w = M * vec4(position, 1.); vW = w.xyz - uO; vN = normalize(mat3(M) * normal); vC = vec3(1.); gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: FS }); res.push(m); return m;
    },
    light(px, pz, gears, t) { uL.value[0].set(px, 1.0, pz, 1); gears.forEach((g, i) => uL.value[i + 1].set(g ? g[0] : 0, .9, g ? g[1] : 0, g ? 1 : 0)); uT.value = t; },
    /** 平放的齿轮（y 向上）：齿、轮辐、中间的孔 */
    gear(r, teeth, h) {
      const s = new THREE.Shape(), n = teeth * 4; for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2, q = i % 4 < 2 ? r : r * .82, e = (i % 4 === 0 ? .25 : i % 4 === 1 ? -.25 : 0) / n * Math.PI * 2; s[i ? 'lineTo' : 'moveTo'](Math.cos(a + e) * q, Math.sin(a + e) * q); }
      for (let k = 0; k < 5; k++) { const a0 = (k / 5) * Math.PI * 2 + .22, a1 = ((k + 1) / 5) * Math.PI * 2 - .22, p = new THREE.Path(); p.absarc(0, 0, r * .64, a0, a1, false); p.absarc(0, 0, r * .26, a1 - .12, a0 + .12, true); p.closePath(); s.holes.push(p); }
      const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: true, bevelSize: r * .025, bevelThickness: r * .03, bevelSegments: 1, curveSegments: 5 }); g.rotateX(-Math.PI / 2); res.push(g); return g;
    },
    dispose() { for (const r of res) r.dispose(); },
  };
}
