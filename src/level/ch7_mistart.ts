// 雾之心的样子：一整朵抱着大树的云，边上毛茸茸的；光影和场景一起烘好，灯照得到。闭着的眼睛、腮红、嘴画在云面上。
// 只有「变得很大、派派走进去」那一段还用玩法里的一堆雾团。着色器一行中间不能写 //。
import * as THREE from 'three';
import type { Ch7Art } from './ch7_art';
import type { Ch7Play } from './chapter7_play';
import { TREE } from './ch7_layout';
import { FOG, NOISE, type Uni } from './ch7_mat';

interface Look { off: number; k: number; t0: number; size: number; face: [number, number, number, number]; op: { value: number }; br: { value: number }; mouth: { value: number } }
/** k = 1 是里面实的那一层（边上按多重采样化开），小于 1 是外面毛茸茸的几层 */
function cloud7(U: Uni, o: Look) {
  const core = o.k >= 1; return new THREE.ShaderMaterial({ uniforms: { ...U, uOff: { value: o.off }, uSz: { value: o.size }, uK: { value: o.k }, uT0: { value: o.t0 }, uFace: { value: new THREE.Vector4(...o.face) }, uOp: o.op, uBr: o.br, uMouth: o.mouth }, defines: core ? { CORE: 1 } : {}, transparent: !core, depthWrite: core, alphaToCoverage: core, vertexShader: `
attribute vec4 aL; uniform float uT, uOff, uSz, uBr; varying vec3 vW, vN, vP, vO; varying vec4 vL; void main() { vP = position / uSz; vO = normal; vL = aL * aL * vec4(1.25, 4., 1.25, 0.); vL.w = floor(aL.w * 255. + .5); float b = uBr - .5; vec3 p = position + normal * uSz * (uOff + .030 * (sin(uT * .7 + vP.x * 1.7 + vP.y * 1.3) + sin(uT * .5 - vP.z * 1.5 + vP.x * .6))); p *= vec3(1. + .045 * b, 1. + .085 * b, 1. + .045 * b); vec4 w = modelMatrix * vec4(p, 1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`, fragmentShader: `
uniform vec3 uSky, uGnd, uSun, uLamp, uCl, uClD; uniform vec4 uFace; uniform vec4 uSkyK; uniform float uG[32], uT, uOp, uK, uT0, uA2C, uMouth; varying vec3 vW, vN, vP, vO; varying vec4 vL; ${FOG} ${NOISE}
float arc(vec2 p, float r) { p.y = -p.y; return p.y > 0. ? abs(length(p) - r) : length(vec2(abs(p.x) - r, p.y)); }
void main() {
  vec3 V = normalize(cameraPosition - vW), N = normalize(vN); float nv = max(dot(N, V), 0.); vec2 dr = vec2(uT * .05, -uT * .035); float n = fb(vP.xy * 2.1 + vP.z * .9 + dr) * .55 + fb(vP.zy * 2.3 - vP.x * .7 + 4.3 + dr) * .45, n2 = vn(vP.xz * 7. + vP.y * 5. + dr * 3.);
  float lk = uG[int(vL.w + .5) & 31]; vec3 bn = normalize(N + (vec3(n2, n, vn(vP.zy * 6.)) - .5) * .5);
  vec3 c = mix(uGnd, uSky, bn.y * .5 + .5) * (vL.x * 1.25 + .10) + uSun * vL.z * (.35 + .85 * clamp(dot(bn, uL) * .6 + .4, 0., 1.)) + uLamp * pow(vL.y, .78) * lk * 1.15; c = c * vec3(.95, .97, 1.) + mix(uClD, uCl, clamp(bn.y * .5 + .5, 0., 1.)) * (.10 + .16 * vL.x); c *= .80 + .42 * n;
  vec2 f = (vP.xy - uFace.xy) / uFace.z; float fz = step(uFace.w, vP.z) * smoothstep(.12, .40, vO.z), fd = 1.;
  if (fz > .0) { vec2 a = vec2(abs(f.x), f.y); float bl = exp(-dot((a - vec2(1.38, -.30)) * vec2(1.7, 2.6), (a - vec2(1.38, -.30)) * vec2(1.7, 2.6)) * 1.9); c = mix(c, c * vec3(1.30, .72, .78) + uLamp * .0, bl * .72 * fz);
    float d = min(arc(a - vec2(.84, .16), .34) - .062, mix(arc(f - vec2(0., -.24), .135) - .042, abs(length((f - vec2(0., -.34)) * vec2(1.15, 1.)) - .085) - .05, uMouth)); fd = d;
#ifdef CORE
    float e = max(fwidth(d), .012); c = mix(c, vec3(.045, .065, .125) + c * .10, smoothstep(e, -e, d) * fz); if (uMouth > .5) c = mix(c, vec3(.05, .055, .10), smoothstep(.06, .03, length((f - vec2(0., -.34)) * vec2(1.15, 1.))) * fz);
#endif
  }
  float al; 
#ifdef CORE
  al = 1.;
#else
  al = uK * smoothstep(.02, .78, nv) * smoothstep(uT0, uT0 + .26, n * .72 + n2 * .28) * clamp(uOp * 1.1, 0., 1.); al *= smoothstep(.25, 1.2, length(cameraPosition - vW)); al *= mix(1., smoothstep(-.02, .20, fd), fz * .9); if (al < .004) discard;
#endif
  c *= mix(1., .66, uSkyK.w); gl_FragColor = vec4(fogged(c, vW), al);
}` });
}
export class MistArt {
  body = new THREE.Group(); small = new THREE.Group(); private br = { value: 0.5 }; private br2 = { value: 0.5 }; private mouth = { value: 0 }; private op2 = { value: 1 }; private one = { value: 1 }; private zero = { value: 0 }; private hat = new THREE.Vector3();
  constructor(A: Ch7Art, private P: Ch7Play) {
    const make = (n: string, G: THREE.Object3D, size: number, face: Look['face'], br: { value: number }, op: { value: number }, mouth: { value: number }, L: [number, number, number][]) => { const g = A.geo(n); L.forEach(([off, k, t0], i) => { const m = P.track(cloud7(A.U, { off, k, t0, size, face, br, op, mouth })), o = new THREE.Mesh(g, m); o.name = 'c7a_mist' + i; o.renderOrder = i ? 3 + i * 0.1 : 0; o.frustumCulled = false; G.add(o); }); };
    make('mistbody', this.body, 1, [0, 2.02, 1, 3.6], this.br, this.one, this.mouth, [[-0.05, 1, 0], [0.06, 0.62, 0.30], [0.15, 0.36, 0.44]]); this.body.position.set(TREE[0], 0, TREE[1]); A.sky.add(this.body);
    { const t = P.tex((c) => { const g = c.createRadialGradient(64, 64, 8, 64, 64, 63); g.addColorStop(0, 'rgba(8,12,34,.62)'); g.addColorStop(0.55, 'rgba(8,12,34,.46)'); g.addColorStop(1, 'rgba(8,12,34,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }, 128, 128), o = new THREE.Mesh(P.track(new THREE.PlaneGeometry(9.4, 5.6)), P.track(new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8 }))); o.rotation.x = -Math.PI / 2; o.position.set(0, 0.10, 3.3); o.renderOrder = 1; o.name = 'c7a_mistshade'; this.body.add(o); } // 云朵压在草地上的影子
    make('mistlet', this.small, 0.1, [0, 0.10, 0.78, 0.8], this.br2, this.op2, this.zero, [[-0.04, 1, 0], [0.10, 0.6, 0.30]]); A.both.add(this.small);
  }
  /** 每帧：哪一种样子、呼吸到哪、嘴张不张 */
  update() {
    const P = this.P, m = P.mist as any, md = m.mode as string, c = m.chest as number, sky = P.sh.place === 'sky'; this.br.value += (c - this.br.value) * 0.2; this.br2.value = c; this.body.visible = sky && (md === 'sleep' || md === 'blow' || md === 'pant'); this.mouth.value += ((md === 'blow' || md === 'pant') && !m.inhale ? 1 : 0) - this.mouth.value > 0 ? 0.12 : -0.12; this.mouth.value = Math.max(0, Math.min(1, this.mouth.value));
    this.small.visible = md === 'cloud' && !P.side.crown.end.on; if (this.small.visible) { const a = P.g.actors.paipai; m.hat(this.hat); this.small.position.copy(this.hat); { const q = P.side.sense, w = q.k * Math.abs(Math.sin(m.t * 3.2)), y0 = a ? a.yaw : 0; this.small.position.y += 0.055 + Math.sin(m.t * 1.4) * 0.006 + w * 0.06; this.small.scale.set(1 - w * 0.10, 1 + w * 0.22, 1 - w * 0.10); this.small.rotation.y = y0 + Math.atan2(Math.sin(q.yaw - y0), Math.cos(q.yaw - y0)) * q.k; } this.op2.value = m.mt.opacity; }
    if (md !== 'big') { m.im.visible = false; m.face.visible = false; }
  }
}
