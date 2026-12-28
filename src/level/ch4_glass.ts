// 第四章两张实验桌上的玻璃和水：细管、大盆、四只玻璃杯、一只黑罩子。水是真的按厚度上色：薄处清、厚处蓝绿，看得见水底的木头。
import * as THREE from 'three';

const VERT = `varying vec3 vN, vP, vW; varying float vH; void main() { vH = length(modelMatrix[1].xyz); vN = normalize(mat3(modelMatrix) * normal); vP = position; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const END = '\n  #include <tonemapping_fragment>\n  #include <colorspace_fragment>\n}';
const ROOM = `vec3 room(vec3 d) { vec3 c = mix(vec3(.16, .26, .13), vec3(.38, .52, .40), smoothstep(-.10, .30, d.y)); c = mix(c, vec3(.74, .90, .98), smoothstep(.28, .75, d.y)); float az = atan(d.x, d.z); return c * (.90 + .16 * sin(az * 5. + 1.) * sin(az * 3.)); }`;
/** 一筒水：几何是高 1 的圆柱，竖着缩放到水深；r 是半径，dye 是颜色深浅（细管里要深一点，不然看不见水），solid 是盖住后面的程度（杯子里泡着豆子，要小一点） */
export function waterMat(T: { value: number }, sun: THREE.Vector3, r: number, dye = 1, solid = .97, big = false) { // big：大水盆，看得见盆后面折过来的花草、斜着的光、上亮下深
  return new THREE.ShaderMaterial({ transparent: true, defines: big ? { BIG: '' } : {}, uniforms: { uT: T, uS: { value: sun }, uR: { value: r }, uK: { value: dye }, uA: { value: solid } }, vertexShader: VERT, fragmentShader: `varying vec3 vN, vP, vW; varying float vH; uniform float uT, uR, uK, uA; uniform vec3 uS;
${ROOM}
float caus(vec2 p) { p *= 13. * sqrt(.42 / max(uR, .12)); float a = sin(p.x + sin(p.y * 1.3 + uT * .7) * 1.3 + uT * .4), b = sin(p.y * 1.1 - uT * .5 + sin(p.x * .9 - uT * .3) * 1.4); return pow(1. - abs(a * b), 7.); }
vec3 floorC(vec3 h) { float g = .86 + .14 * sin(h.z * 95. + sin(h.x * 9.) * 1.5); return vec3(.60, .345, .165) * g * (.72 + 1.25 * caus(h.xz)); }
void main() { vec3 E = normalize(cameraPosition - vW), N = normalize(vN); float top = step(.5, N.y); vec3 A = vec3(3.1, .62, .50) * uK;
  vec3 p = vec3(vP.x, (vP.y + .5) * vH, vP.z), rd = refract(-E, N, .75); float a = max(dot(rd.xz, rd.xz), 1e-4), b = dot(p.xz, rd.xz), c = dot(p.xz, p.xz) - uR * uR, tw = (-b + sqrt(max(b * b - a * c, 0.))) / a, tf = rd.y < -1e-3 ? -p.y / rd.y : 99., tt = rd.y > 1e-3 ? (vH - p.y) / rd.y : 99., th = max(min(tw, min(tf, tt)), 0.); vec3 h = p + rd * th, back;
  if (tf <= tw && tf < tt) back = floorC(h) * mix(1., .62, smoothstep(.86, 1., length(h.xz) / uR)); else if (tt < tw) back = room(vec3(rd.x, -rd.y, rd.z)) * .75 + vec3(.10, .16, .16); else { vec3 q = normalize(vec3(rd.x, rd.y * .5, rd.z)); back = room(q) * (.94 + .30 * caus(vec2(h.x + h.z * .6, h.y))) * mix(.72, 1., smoothstep(0., .10, h.y)); }
#ifdef BIG
  A *= .62; if (tf > tw && tt >= tw) { float az = atan(rd.x, rd.z) * 9., b1 = sin(az * 1.7 + 1.) * .5 + sin(az * 4.3) * .3 + sin(az * 9.1 + 2.) * .2, y9 = h.y / vH + b1 * .10; vec3 g9 = mix(vec3(.20, .34, .12), vec3(.52, .64, .30), smoothstep(-.5, .6, b1)); g9 = mix(g9, vec3(.86, .52, .62), smoothstep(.55, .75, sin(az * 2.3 + 4.) * .6 + sin(az * 6.1) * .4) * smoothstep(.35, .55, y9)); back = mix(vec3(.36, .24, .13), g9, smoothstep(.10, .34, y9)) * mix(.80, 1.45, smoothstep(.2, 1., y9)); }
  { float ry = p.x * 7. + (p.y - vH) * 3.4, sh = pow(.5 + .5 * sin(ry + sin(ry * .37 + uT * .22) * 2. + uT * .16), 5.) * smoothstep(.0, vH, p.y); back += vec3(.62, .74, .58) * sh * .55; }
#endif
  vec3 col = back * exp(-A * th) + vec3(.012, .115, .135) * (1. - exp(-th * 2.6 * uK)); 
#ifdef BIG
  col *= mix(vec3(.62, .74, .80), vec3(1.10, 1.08, 1.02), smoothstep(-.02, vH, p.y));
#endif
  float nv = abs(dot(N, E)), f = .03 + .97 * pow(1. - nv, 5.); vec3 R = reflect(-E, N);
  if (top < .5) { col *= mix(.50, 1., smoothstep(.0, .42, nv)); float d = vH * (.5 - vP.y), w = fwidth(d); col = mix(col, vec3(.035, .20, .235), smoothstep(.024 + w, .010, d) * .55); col = mix(col, vec3(.86, 1.02, 1.), smoothstep(.0055 + w, .004, d) * .90); }
  else { float rr = length(vP.xz) / uR, rp = sin(rr * uR * 95. - uT * 2.2) * .02 * (1. - rr); N = normalize(N + vec3(vP.x, 0., vP.z) / uR * rp); R = reflect(-E, N); f = .05 + .95 * pow(1. - abs(dot(N, E)), 4.); col = mix(col, room(vec3(R.x, max(R.y, .05), R.z)) * 1.05, f) + vec3(1., .92, .74) * pow(max(dot(R, uS), 0.), 220.) * 1.6; col = mix(col, vec3(.80, .97, .96), smoothstep(.93, .985, rr) * .75); f = 0.; }
  gl_FragColor = vec4(mix(col, room(R), f * .5), mix(uA, min(uA + .12, .94), top));${END}` });
}
/** 水位尺里的水（方的水柱）：h 是水深、w 是宽。水面一道亮线，上浅下深，几缕慢慢晃的光，左边一条玻璃反光 */
export function gaugeWater(T: { value: number }, h: number, w: number) {
  return new THREE.ShaderMaterial({ uniforms: { uT: T, uH: { value: h }, uW: { value: w } }, vertexShader: 'varying vec3 vP, vN; void main() { vP = position; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 vP, vN; uniform float uT, uH, uW;
void main() { float d = uH * .5 - vP.y, x = vP.z / uW, w = fwidth(vP.y); vec3 c = mix(vec3(.045, .235, .340), vec3(.010, .075, .150), smoothstep(0., .95, d)); float s = sin(vP.y * 13. + sin(vP.z * 9. + uT * .5) * 1.6 + uT * .35) * sin(vP.z * 17. - vP.y * 5. + uT * .3); c += vec3(.03, .08, .09) * pow(max(s, 0.), 3.) * smoothstep(.02, .16, d); c *= .74 + .26 * smoothstep(.5, .34, abs(x));
  c = mix(c, vec3(.010, .085, .130), smoothstep(.052 + w, .020, d) * .55); c = mix(c, vec3(.48, .76, .80), smoothstep(.016 + w, .012, d)); c += vec3(.16, .22, .23) * smoothstep(.022, .006, abs(vP.z - uW * .5 + min(.045, uW * .22))) * smoothstep(.03, .07, d); if (vN.y > .5) c = vec3(.16, .42, .50);
  gl_FragColor = vec4(c, 1.);${END}` });
}
/** 玻璃：边上一道深绿一道亮，中间几乎看不见，竖着一条反光。ticks 是刻度数字；smoke 是烟黑色（黑罩子） */
export function glassMat(sun: THREE.Vector3, ticks: THREE.Texture | null, smoke = false) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, forceSinglePass: false, side: THREE.DoubleSide, defines: { ...(ticks ? { TICKS: '' } : {}), ...(smoke ? { SMOKE: '' } : {}) }, uniforms: { uS: { value: sun }, tN: { value: ticks } }, vertexShader: VERT, fragmentShader: `varying vec3 vN, vP, vW; uniform vec3 uS; uniform sampler2D tN;
${ROOM}
void main() { vec3 E = normalize(cameraPosition - vW), N = normalize(vN); if (dot(N, E) < 0.) N = -N; float d = dot(N, E), front = float(gl_FrontFacing), cap = step(.9, abs(vN.y)); vec3 R = reflect(-E, N); float f = .04 + .96 * pow(1. - d, 4.), edge = smoothstep(.34, .10, d), hot = smoothstep(.22, .0, abs(d - .30)) * .5;
  float hq = max(dot(normalize(R.xz + 1e-4), normalize(uS.xz)), 0.), hl = (pow(hq, 180.) * .75 + pow(hq, 22.) * .10) * (1. - cap) * smoothstep(.0, .25, d) * smoothstep(.85, .45, abs(vN.y)); vec3 col = mix(vec3(.060, .200, .180), vec3(.86, 1., .97), smoothstep(.02, .24, d)); float a = clamp(edge * .60 + f * .35 + .035, 0., .85); col = mix(col, room(R), .35); col = mix(col, vec3(1.12, 1.06, .94), clamp(hl * 1.3, 0., 1.)); a = max(a, hl * .80);
#ifdef SMOKE
  a = mix(.60, .93, pow(1. - d, 1.6)); col = mix(vec3(.022, .026, .030), room(R) * .55, f * .8) + vec3(1., .94, .80) * (hl * .55 + pow(max(dot(R, uS), 0.), 60.) * .6); if (front < .5) a *= .35;
#else
  a *= mix(.45, 1., front) * (1. - cap * .55);
#endif
#ifdef TICKS
  { float an = atan(vN.x, vN.z), v9 = (vW.y - .80) * 10., ty = fract(v9), i9 = floor(v9), big = step(.5, mod(i9, 2.)), fw = fwidth(vW.y) * 10., rR = length(vP.xz), x4 = (an - .50) * rR; float tk = smoothstep(.062 + fw, .062, abs(ty - .5)) * smoothstep(.003, -.003, abs(x4) - mix(.026, .046, big) * mix(.7, 1.6, step(.2, rR)));
    if (rR > .2 && big > .5) { float n4 = floor(i9 * .5), yy = (ty - .5) * .1; vec2 d4 = vec2((x4 - .128) / .090 + .5, yy / .099 + .5); if (n4 >= 0. && n4 < 5. && d4.x > 0. && d4.x < 1. && d4.y > 0. && d4.y < 1.) tk = max(tk, texture2D(tN, vec2((n4 + d4.x) / 5., d4.y)).a); }
    tk *= front * (1. - cap); col = mix(col, vec3(.010, .070, .095), tk); a = max(a, tk * .96); }
#endif
  gl_FragColor = vec4(col, a);${END}` });
}
/** 刻度上的数字 1–5 */
export function tickTex() { const cv = document.createElement('canvas'); cv.width = 320; cv.height = 64; const c = cv.getContext('2d')!; c.font = '700 60px Arial, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; for (let i = 0; i < 5; i++) c.fillText(String(i + 1), 32 + i * 64, 35); const t = new THREE.CanvasTexture(cv); t.anisotropy = 8; return t; }
/** 四只玻璃杯合成一件：厚底、卷口；原点在桌子正中 */
export function beakers(xs: number[], y: number) {
  const g = new THREE.LatheGeometry([[0, .002], [.128, .002], [.139, .008], [.143, .022], [.158, .292], [.166, .306], [.176, .314], [.177, .322], [.170, .326], [.160, .320], [.152, .300]].map((p) => new THREE.Vector2(p[0], p[1])), 30), P: number[] = [], N: number[] = [], I: number[] = [], p = g.attributes.position, n = g.attributes.normal, ix = g.index!;
  xs.forEach((x, k) => { for (let i = 0; i < p.count; i++) { P.push(p.getX(i) + x, p.getY(i) + y, p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); } for (let i = 0; i < ix.count; i++) I.push(ix.getX(i) + k * p.count); }); g.dispose(); const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setIndex(I); return o;
}
/** 黑罩子：钟形，下沿卷边 */
export function dome() { const p: [number, number][] = [[.218, .0], [.222, .008], [.214, .016], [.209, .03], [.209, .30]]; for (let i = 1; i <= 9; i++) { const a = i / 9 * Math.PI / 2; p.push([Math.max(.209 * Math.cos(a), .0), .30 + .165 * Math.sin(a)]); } return new THREE.LatheGeometry(p.map((q) => new THREE.Vector2(q[0], q[1])), 34); }
