// 音符石的光（用户 12-27 14:42：「7块音符需要发光，这样提示显眼一点」）：地上一圈暖粉色的光晕，往上一束淡淡的光，几颗光点慢慢飘上去。
// 七块一起一次绘制；收走的就灭。只是画面，不碰玩法。
import * as THREE from 'three';

export class NoteGlow {
  readonly mesh: THREE.InstancedMesh; private k: THREE.InstancedBufferAttribute; private m: THREE.ShaderMaterial; private M = new THREE.Matrix4();
  constructor(n: number) {
    const P: number[] = [], U: number[] = [], K: number[] = [], I: number[] = []; const quad = (c: number[][], part: number) => { const v = P.length / 3; c.forEach((q, i) => { P.push(...q); U.push(i === 1 || i === 2 ? 1 : -1, i >= 2 ? 1 : -1); K.push(part); }); I.push(v, v + 1, v + 2, v, v + 2, v + 3); };
    quad([[-1.5, .05, 1.5], [1.5, .05, 1.5], [1.5, .05, -1.5], [-1.5, .05, -1.5]], 0); quad([[-.70, .16, 0], [.70, .16, 0], [.70, 2.6, 0], [-.70, 2.6, 0]], 1);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('part', new THREE.Float32BufferAttribute(K, 1)); g.setIndex(I); this.k = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); g.setAttribute('aK', this.k);
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, side: THREE.DoubleSide, uniforms: { uT: { value: 0 } },
      vertexShader: `attribute float part; attribute vec2 aK; varying vec2 vU; varying float vP, vK, vH; void main() { vU = uv; vP = part; vK = aK.x; vH = aK.y; vec4 c = modelMatrix * vec4(instanceMatrix[3].xyz, 1.); vec3 p = position; vec4 w = c; if (part > .5) { vec2 r = normalize(vec2(viewMatrix[0][0], viewMatrix[2][0])); w.xyz += vec3(r.x * p.x, p.y, r.y * p.x); } else w.xyz += p; float d = distance(cameraPosition, w.xyz); vK *= mix(.50, 1.9, smoothstep(2.5, 18., d)) * smoothstep(.8, 2.2, d); gl_Position = projectionMatrix * viewMatrix * w; if (part < .5) gl_Position.z -= .0006 * gl_Position.w; if (vK < .01) gl_Position = vec4(0., 0., 2., 1.); }`,
      fragmentShader: `varying vec2 vU; varying float vP, vK, vH; uniform float uT; void main() { float a; vec3 c;
  if (vP < .5) { float r = length(vU), br = .5 + .5 * sin(uT * 2.1 + vH * 6.); a = exp(-r * r * 4.2) * .10 * smoothstep(.27, .44, r) + smoothstep(.10, .0, abs(r - .46 - .34 * fract(uT * .32 + vH))) * .50 * (1. - fract(uT * .32 + vH)); a *= (.80 + .20 * br) * smoothstep(1., .75, r); c = mix(vec3(1., .17, .36), vec3(1., .62, .30), exp(-r * r * 5.)); }
  else { float y = clamp(vU.y * .5 + .5, 0., 1.), x = clamp(vU.x, -1., 1.); /* 抗锯齿会把值外推到 0–1 以外，开方就成了非法数，整屏变黑 */ a = exp(-x * x * 9.) * pow(max(0., 1. - y), 1.35) * smoothstep(0., .16, y) * .95; c = mix(vec3(1., .52, .16), vec3(1., .20, .42), y); for (int k = 0; k < 6; k++) { float h = fract(sin(float(k) * 17.3 + vH * 41.) * 437.5), t = fract(uT * (.13 + .07 * h) + h * 3.1); vec2 q = vec2(x * .62 - (h - .5) * .62 - .05 * sin(uT * 1.3 + h * 9.), (y - t * .92) * 2.1); float s7 = exp(-dot(q, q) * 1500.) * 1.7 * smoothstep(0., .12, t) * (1. - t * t); a += s7; c = mix(c, vec3(1., .90, .62), min(1., s7)); } }
  a *= vK; gl_FragColor = vec4(c * a * 2.0, min(.70, a * .42)); /* 多加少盖：是光照在草上，不是一圈褐色的脏印 */
  #include <colorspace_fragment>
}` });
    this.mesh = new THREE.InstancedMesh(g, this.m, n); this.mesh.name = 'ch5_noteglow'; this.mesh.frustumCulled = false; this.mesh.renderOrder = 13;
  }
  set(i: number, x: number, y: number, z: number, k: number) { this.mesh.setMatrixAt(i, this.M.makeTranslation(x, y, z)); this.k.setXY(i, k, (i * .377) % 1); }
  tick(t: number, any: boolean) { this.mesh.visible = any; this.m.uniforms.uT.value = t; if (any) { this.mesh.instanceMatrix.needsUpdate = true; this.k.needsUpdate = true; } }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mesh.dispose(); this.m.dispose(); }
}
