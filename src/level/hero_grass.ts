// 通用精修的草（tools/envart/hero/green_def.py 的 grass、grassT、grassS）：在各章自己的草材质上再加一层，不改引擎。
// 用法：世界类 load() 成功以后 `addGrass(this)`。颜色仍是本章的草地色，这里只管叶片上的明暗：根暗、尖亮、中间一条折痕、每片深浅冷暖不一样，亮处不冲成白纸条。
import * as THREE from 'three';
export interface GrassOpts { /** 根上多暗，0–1，越小越暗 */ root?: number; /** 最亮能到多少（线性亮度），夜里小一点 */ top?: number; /** 每片叶子颜色差多少 */ vary?: number }
export function addGrass(world: unknown, o: GrassOpts = {}): boolean {
  const w = world as { group: THREE.Group }, R = (o.root ?? .62).toFixed(3), T = (o.top ?? .30).toFixed(3), V = (o.vary ?? 1).toFixed(3), S = new Set<THREE.Material>();
  w.group.traverse((x) => { const m = x as THREE.InstancedMesh; if (m.isInstancedMesh && /w_grass/.test(m.name)) S.add(m.material as THREE.Material); });
  for (const m of S) {
    const f0 = m.onBeforeCompile, k0 = m.customProgramCacheKey.bind(m); m.customProgramCacheKey = () => k0() + 'hg' + R + T + V;
    m.onBeforeCompile = (s, r) => {
      f0.call(m, s, r);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vGu;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvGu = uv.x;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vGu;')
        .replace('#include <alphatest_fragment>', `if (length(vViewPosition) < 13.) { vec3 fg = cross(dFdx(vViewPosition), dFdy(vViewPosition)); if (abs(dot(normalize(fg + 1e-9), normalize(vViewPosition))) < .26) discard; } /* 侧着只剩一条线的草叶不画：细到不足一个像素，会断成一串黑点 */
{ float t = clamp(vC.a, 0., 1.), nr = smoothstep(16., 5., length(vViewPosition)), rb = vC.b - .5; vec3 g = diffuseColor.rgb;
  g *= mix(1., mix(${R}, 1.12, smoothstep(.0, .75, t)), nr * .85 + .15); g *= 1. + ${V} * rb * vec3(.34, .20, -.10); g = mix(g, g * vec3(1.16, 1.05, .62), smoothstep(.62, 1., t) * nr * .55); /* 尖上暖一点 */
  if (fract(vC.b * 13.7) > .93) g = mix(g, vec3(dot(g, vec3(.4, .5, .1))) * vec3(1.35, 1.05, .52), .55 * ${V}); /* 十来片里一片干黄 */
  g *= mix(1., mix(.86, 1.06, smoothstep(.42, .60, vGu)), nr * smoothstep(1., .75, t)); /* 当中一道折痕：一半亮一半暗 */
  float l = dot(g, vec3(.3, .6, .1)); g *= min(1., (${T} + max(0., l - ${T}) * .25) / max(l, 1e-4)); diffuseColor.rgb = g; }
#include <alphatest_fragment>`)
        .replace('#include <opaque_fragment>', `{ float l = dot(outgoingLight, vec3(.3, .6, .1)), c = ${(((o.top ?? .30) * 2.1)).toFixed(3)}; if (l > c) outgoingLight *= (c + (l - c) * .30) / l; } // 逆光、正晒都不发白\n#include <opaque_fragment>`);
    };
    m.needsUpdate = true;
  }
  return S.size > 0;
}
