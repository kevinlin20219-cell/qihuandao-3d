// 灯塔底座迷宫的样子：砂岩石板地、砖墙、墙顶上的黄铜大齿轮和铜管。全部在着色器里画，光只有甲溯身边一圈 + 修好的齿轮四周（看得多远和灰盒时一样，难度不变）。
import * as THREE from 'three';

export interface MazeLook { mat(kind: 'floor' | 'wall' | 'brass' | 'gate' | 'base' | 'far' | 'pipe'): THREE.ShaderMaterial; light(px: number, pz: number, gears: ([number, number] | null)[], t: number): void; gear(r: number, teeth: number, h: number): THREE.BufferGeometry; dispose(): void }
const FS = `varying vec3 vW, vN, vC; uniform vec4 uL[4]; uniform float uT; uniform int uK; uniform sampler2D uG; uniform vec3 uGO; uniform vec2 uGN;
float openAt(vec2 c) { return texture2D(uG, (c + .5) / uGN).r; }
/** 离最近的「过道 / 墙」交界多远（米）；want = 要找的是过道(1)还是墙(0) */
float edge(vec2 q, float want) { vec2 g = (q - uGO.xy) / uGO.z + .5, c = floor(g), f = fract(g); float d = 9.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) { if (x == 0 && y == 0) continue; vec2 o = vec2(float(x), float(y)); if (abs(openAt(c + o) - want) > .5) continue; vec2 e = max(max(o - f, f - o - 1.), 0.); d = min(d, length(e)); } return d * uGO.z; }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
vec4 brick(vec2 p, vec2 s, float gap) { p /= s; float row = floor(p.y); p.x += mod(row, 2.) * .5 + (h2(vec2(row, 3.)) - .5) * .3; vec2 i = vec2(floor(p.x), row), f = fract(p); vec2 e = min(f, 1. - f) * s; float g = smoothstep(gap * .4, gap, min(e.x, e.y)); return vec4(g, h2(i), h2(i + 17.), min(e.x, e.y)); }
void main() {
  vec3 n = normalize(vN), c; float up = step(.5, n.y); vec2 q = vW.xz; float dirt = vn(q * 1.7) * .6 + vn(q * 6.3) * .4, spec = 0.;
  if (uK == 0) { vec4 b = brick(q + vec2(.13, .4), vec2(.62, .46), .030); c = mix(vec3(.330, .295, .255), vec3(.500, .440, .360), b.y) * (.72 + .46 * dirt) * (.94 + .12 * vn(q * 22.)); c = mix(c * .34, c, b.x); float cr = smoothstep(.04, .0, abs(vn(q * 2.6 + 9.) - .5)) * step(.62, b.z); c *= 1. - cr * .35; c = mix(c, vec3(.19, .25, .10), smoothstep(.62, .80, dirt) * .55); c *= mix(.42, 1., smoothstep(.0, .30, edge(q, 0.))); /* 墙根的影子 */ }
  else if (uK == 1) { vec2 p = up > .5 ? q : vec2(abs(n.x) > .5 ? vW.z : vW.x, vW.y * 1.0 + .02); if (up > .5) { float ed = edge(q, 1.); vec4 b = brick(q + vec2(.31, .07), vec2(.50, .34), .026); c = mix(vec3(.100, .088, .094), vec3(.200, .160, .140), b.y) * (.70 + .55 * dirt) * (.90 + .2 * vn(q * 19.)); c = mix(c * .38, c, b.x); c = mix(c, vec3(.070, .115, .050), smoothstep(.56, .78, vn(q * 1.3 + 4.) * .7 + dirt * .3) * .65);
      if (ed < .15) { float along = fract((abs(fract((q.x - uGO.x) / uGO.z + .5) - .5) > abs(fract((q.y - uGO.y) / uGO.z + .5) - .5) ? q.y : q.x) / .42); vec3 cp = mix(vec3(.36, .30, .235), vec3(.47, .39, .30), vn(q * 3.)) * (.78 + .4 * dirt); cp *= smoothstep(.0, .05, min(along, 1. - along)) * .6 + .4; cp *= mix(1.30, .85, smoothstep(.0, .05, ed)); c = mix(cp, c, smoothstep(.135, .15, ed)); c *= mix(1., .55, smoothstep(.13, .15, ed) * (1. - smoothstep(.15, .19, ed))); } }
    else { vec4 b = brick(p, vec2(.36, .152), .020); c = mix(vec3(.20, .125, .085), vec3(.36, .235, .155), b.y) * (.74 + .5 * dirt); c = mix(c * .35, c, b.x); c *= mix(.45, 1., smoothstep(.0, .45, vW.y)); if (vW.y > .40) c *= 1.35; } }
  else if (uK == 4) { vec2 w = q - vec2(600.); float R = length(w), an = atan(w.y, w.x); float row = floor(R / 1.5), n1 = floor(6.28318 * (row + .5) * 1.5 / 2.4 + .5); vec2 bp = vec2((an / 6.28318 + .5) * n1 + mod(row, 2.) * .5, R / 1.5); vec2 fb = min(fract(bp), 1. - fract(bp)) * vec2(2.4, 1.5); float g = smoothstep(.02, .09, min(fb.x, fb.y)); vec2 id = floor(bp); c = mix(vec3(.014, .018, .032), vec3(.026, .031, .050), h2(id)) * (.75 + .5 * dirt); c = mix(c * .5, c, g); float bm = abs(fract(an / 6.28318 * 12.) - .5) * 6.28318 / 12. * R; c = mix(vec3(.034, .023, .018) * (.8 + .4 * vn(vec2(R * .7, an * 30.))), c, smoothstep(.20, .23, bm)); c *= mix(1.25, .35, smoothstep(8., 17., R)); gl_FragColor = vec4(c, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    return; }
  else if (uK == 5) { /* 远处的大铁齿轮：一圈圈车削纹、暗铜的包边、边上只有一线冷光 */ float R = length(vC.xz), an = atan(vC.z, vC.x), ln = .5 + .5 * sin(R * 74.), br = vn(vec2(R * 46., an * 2.)); c = mix(vec3(.030, .032, .042), vec3(.056, .056, .066), .35 + .65 * up) * (.86 + .20 * br) * (.94 + .10 * ln); float gv = smoothstep(.020, .008, abs(fract(R / .62) - .5) * .62); c *= 1. - gv * .55 * up; c = mix(c, vec3(.074, .048, .026) * (.8 + .3 * br), smoothstep(.30, .10, abs(fract(R / 1.24) - .5)) * .55 * up); c = mix(c, vec3(.030, .058, .052), smoothstep(.66, .90, vn(q * 1.1 + 3.)) * .35);
    { float sl = 1. - abs(n.y); vec3 H = normalize(vec3(-.35, .80, .50)), V = normalize(vec3(0., 1., .45)); c += vec3(.075, .105, .165) * smoothstep(.10, .60, sl) * smoothstep(1.0, .55, sl) * (.5 + .5 * max(0., dot(normalize(vec3(n.x, .0001, n.z)), vec3(-.6, 0., .8)))); c += vec3(.16, .13, .10) * pow(max(dot(n, H), 0.), 14.) * (.35 + .9 * pow(.5 + .5 * sin(an * 2. + 1.2), 3.)) * up * .55; } gl_FragColor = vec4(c, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    return; }
  else if (uK == 2 || uK == 6) { c = mix(vec3(.36, .205, .070), vec3(.66, .42, .15), .30 + .5 * up) * (.66 + .5 * vn(q * 9.)) * (.86 + .2 * vn(q * 34.)); c = mix(c, vec3(.12, .30, .24), smoothstep(.62, .84, vn(q * 4.3 + 7.)) * .45); spec = uK == 6 ? .35 : 1.; if (uK == 6) c *= .50; }
  else { vec2 p = up > .5 ? q : vec2(abs(n.x) > .5 ? vW.z : vW.x, vW.y); float pl = abs(fract(p.x * 3.6) - .5); c = vec3(.62, .17, .08) * (.75 + .4 * h2(vec2(floor(p.x * 3.6), 1.))) * (.8 + .4 * dirt); c *= smoothstep(.49, .44, pl); vec2 f = abs(fract((p - .0) / vec2(1.1, .8)) - .5); if (up < .5 && abs(f.y - .30) < .055) c = vec3(.17, .17, .19) * (.8 + .5 * dirt); if (up > .5) { vec2 z = fract(q / 1.1 + .5) - .5; float x = min(abs(z.x - z.y), abs(z.x + z.y)); c = mix(vec3(1.0, .78, .42), c, smoothstep(.045, .065, x)); } }
  float vis = 0.; vec3 lit = vec3(0.);
  for (int i = 0; i < 4; i++) { if (uL[i].w <= 0.) continue; vec3 d = vec3(uL[i].x - vW.x, uL[i].y - vW.y, uL[i].z - vW.z); float r = length(d.xz) + (i > 0 ? .8 : 0.); float v = 1. - smoothstep(1.5, 3.3, r); float nl = max(dot(n, normalize(d)), 0.); vis = max(vis, v); lit += (i == 0 ? vec3(1.12, .86, .56) : vec3(1.00, .58, .25)) * v * (.30 + .85 * nl); if (spec > 0.) { vec3 H = normalize(normalize(d) + vec3(0., .89, .45)); lit += v * spec * (pow(max(dot(n, H), 0.), 60.) * vec3(2.3, 1.75, 1.0) + pow(max(dot(n, H), 0.), 9.) * vec3(.55, .38, .18)); } }
  float pd = length(vW.xz - uL[0].xz); float dim = uK == 0 ? mix(.150, .040, smoothstep(2.8, 5.0, pd)) : uK == 3 ? .34 : uK == 2 ? .30 : .20; vec3 cold = mix(vec3(.62, .74, 1.), vec3(1.), vis); gl_FragColor = vec4(c * (lit * (.93 + .07 * sin(uT * 6.)) + dim * (1. - vis) * cold * 1.5), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
export function mazeLook(origin: THREE.Vector3, grid: string[], at: [number, number], cell: number): MazeLook {
  const gw = grid[0].length, gh = grid.length, gd = new Uint8Array(gw * gh); grid.forEach((row, y) => [...row].forEach((ch, x) => { gd[y * gw + x] = ch === '#' ? 0 : 255; })); const gt = new THREE.DataTexture(gd, gw, gh, THREE.RedFormat); gt.needsUpdate = true;
  const uL = { value: Array.from({ length: 4 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uT = { value: 0 }, res: { dispose(): void }[] = [gt], O = { value: origin }, uG = { value: gt }, uGO = { value: new THREE.Vector3(at[0], at[1], cell) }, uGN = { value: new THREE.Vector2(gw, gh) };
  return {
    mat(kind) {
      const m = new THREE.ShaderMaterial({ uniforms: { uL, uT, uG, uGO, uGN, uO: O, uK: { value: ['floor', 'wall', 'brass', 'gate', 'base', 'far', 'pipe'].indexOf(kind) } }, vertexShader: 'varying vec3 vW, vN, vC; uniform vec3 uO; void main() { mat4 M = modelMatrix;\n#ifdef USE_INSTANCING\n  M = modelMatrix * instanceMatrix;\n#endif\n  vec4 w = M * vec4(position, 1.); vW = w.xyz - uO; vN = normalize(mat3(M) * normal); vC = position; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: FS }); res.push(m); return m;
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
