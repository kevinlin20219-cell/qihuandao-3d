// 通用精修的石砖、木板：给任何道具、墙面、地板的材质贴上手绘的一层（site/models/hero_v1/hero_brick、hero_plank，tools/envart/hero/wall.py 画的）。不用展 UV，按模型自己的坐标贴；原来的颜色、灯光照旧，只乘上深浅和高低。
// 用法：const t = await wallMap('plank'); paintWall(材质, t, { size: 1.5 }); 离开本章时 t.dispose()。
import * as THREE from 'three';
export interface WallOpts { /** 一张盖多少米：木板 1.5（六块板宽）、石砖 2.4（六层）是原大 */ size?: number; /** 转 90°，木板换个方向 */ turn?: boolean; /** 贴得多重，默认 1 */ amount?: number; /** 高低明显多少，默认 1 */ relief?: number; /** 按世界坐标贴：几件拼在一起要对得上时用 */ world?: boolean; /** 错开一点，免得几件一模一样 */ shift?: [number, number] }
export async function wallMap(kind: 'plank' | 'brick', base = 'models/hero_v1/') { const t = await new THREE.TextureLoader().loadAsync(`${base}hero_${kind}.webp`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 6; return t; }
export function paintWall(m: THREE.Material, map: THREE.Texture, o: WallOpts = {}) {
  const f = (x: number) => x.toFixed(4), S = f(1 / (o.size ?? 1.5)), old = m.onBeforeCompile, key = m.customProgramCacheKey.call(m), [a, b] = o.shift ?? [0, 0];
  m.onBeforeCompile = (s, r) => { old.call(m, s, r); s.uniforms.tWall = { value: map };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp, vWn;').replace('#include <project_vertex>', `#include <project_vertex>
{ vec4 q = vec4(transformed, 1.); vec3 n = objectNormal;
#ifdef USE_INSTANCING
  q = instanceMatrix * q; n = mat3(instanceMatrix) * n;
#endif
  ${o.world ? 'q = modelMatrix * q; n = mat3(modelMatrix) * n;' : ''} vWp = q.xyz; vWn = n; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tWall; varying vec3 vWp, vWn; float wH0, wHx, wHy;`).replace('#include <color_fragment>', `#include <color_fragment>
{ vec3 n = abs(vWn), px = dFdx(vWp), py = dFdy(vWp); vec2 u, ux, uy;
  if (n.y > max(n.x, n.z)) { u = vWp.xz; ux = px.xz; uy = py.xz; } else if (n.x > n.z) { u = vWp.zy; ux = px.zy; uy = py.zy; } else { u = vWp.xy; ux = px.xy; uy = py.xy; }
  ${o.turn ? 'u = u.yx; ux = ux.yx; uy = uy.yx;' : ''} u = u * vec2(1., -1.) * ${S} + vec2(${f(a)}, ${f(b)}); ux *= vec2(1., -1.) * ${S}; uy *= vec2(1., -1.) * ${S};
  vec4 w = textureGrad(tWall, u, ux, uy); wH0 = w.a; wHx = textureGrad(tWall, u + ux, ux, uy).a - w.a; wHy = textureGrad(tWall, u + uy, ux, uy).a - w.a; diffuseColor.rgb *= mix(vec3(1.), w.rgb * 4., ${f(o.amount ?? 1)}); }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, normal), r2 = cross(normal, sx); float d = dot(sx, r1), k = ${f(.016 * (o.relief ?? 1))} * (1. - smoothstep(10., 28., length(vViewPosition))); normal = normalize(abs(d) * normal - sign(d) * (wHx * r1 + wHy * r2) * k * (gl_FrontFacing ? 1. : -1.)); }`); };
  m.customProgramCacheKey = () => `${key}heroWall${JSON.stringify(o)}`; m.needsUpdate = true;
}
