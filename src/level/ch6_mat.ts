// 第六章美术的材质：雪地、木头石头冰（一种材质画所有零件）、天空、云海、水。
// 环境光、灯光、远处的影子都是在 Blender 里烘好的（tools/envart/ch6/bake6.py），这里只负责上色；太阳在近处用实时影子。
import * as THREE from 'three';
import type { Sky } from './ch6_look';

export const SUN6 = new THREE.Vector3(-21, 16, 9).normalize();
/** 云海有多高 */
export const CLOUD_Y = -9.2;
const c3 = (h: number, k = 1) => new THREE.Color(h).multiplyScalar(k);
interface Tone { sun: THREE.Color; hi: THREE.Color; lo: THREE.Color; zen: THREE.Color; hor: THREE.Color; glow: THREE.Color; cloud: THREE.Color; cshade: THREE.Color; fog: [number, number, number]; lamp: number; lit: number; wisp: number; star: number; aur: number; spark: number; mist: number }
export const TONES: Record<Sky, Tone> = {
  day: { sun: c3(0xffecd0, 0.90), hi: c3(0x86b2ee, 0.62), lo: c3(0xb4c6e0, 0.44), zen: c3(0x2f74bd, 0.95), hor: c3(0xb9d9ee, 1.0), glow: c3(0xfff2d8, 0.5), cloud: c3(0xf4f8fc, 1.0), cshade: c3(0xa4c0dd, 0.92), fog: [48, 330, 0.72], lamp: 0.55, lit: 1.0, wisp: 0.85, star: 0, aur: 0, spark: 1, mist: 1 },
  gold: { sun: c3(0xffd2a0, 0.96), hi: c3(0x8db4ee, 0.62), lo: c3(0xbcc6de, 0.44), zen: c3(0x2f7ccb, 0.95), hor: c3(0xf3dcc8, 1.0), glow: c3(0xffb868, 0.78), cloud: c3(0xfff0de, 0.98), cshade: c3(0x8fa6d2, 0.86), fog: [70, 400, 0.46], lamp: 1.1, lit: 1.25, wisp: 0.65, star: 0, aur: 0, spark: 1, mist: 1 },
  storm: { sun: c3(0xdfe9f6, 0.30), hi: c3(0xb0c4dc, 0.62), lo: c3(0xa6b6c9, 0.44), zen: c3(0xb1c0d1, 0.86), hor: c3(0xb4c3d3, 0.86), glow: c3(0xdfe8f2, 0.05), cloud: c3(0xc3cfdc, 0.86), cshade: c3(0x93a5ba, 0.8), fog: [8, 76, 0.93], lamp: 2.9, lit: 1.75, wisp: 0.2, star: 0, aur: 0, spark: 0.1, mist: 1 },
  dusk: { sun: c3(0xffb27a, 1.12), hi: c3(0x86a4ea, 0.60), lo: c3(0xb2aed6, 0.42), zen: c3(0x4f7ac6, 0.86), hor: c3(0xfbd0b8, 0.98), glow: c3(0xffa066, 0.85), cloud: c3(0xfdd9c8, 0.95), cshade: c3(0x8488c4, 0.80), fog: [60, 380, 0.55], lamp: 1.9, lit: 1.35, wisp: 0.7, star: 0.12, aur: 0, spark: 0.7, mist: 1 },
  night: { sun: c3(0x9dc0ff, 0.40), hi: c3(0x4a78c0, 0.34), lo: c3(0x3f5f94, 0.20), zen: c3(0x0b1c40, 0.85), hor: c3(0x2f5688, 0.80), glow: c3(0x9fc4ff, 0.10), cloud: c3(0x7f9fcb, 0.55), cshade: c3(0x33507f, 0.55), fog: [40, 310, 0.70], lamp: 3.0, lit: 1.5, wisp: 0.25, star: 1, aur: 1, spark: 0.8, mist: 1 },
  room: { sun: c3(0xd4e4ff, 1.5), hi: c3(0xd6d4dc, 0.44), lo: c3(0xb09a8c, 0.34), zen: c3(0x1c130e, 1), hor: c3(0x1c130e, 1), glow: c3(0x1c130e, 0), cloud: c3(0x1c130e, 1), cshade: c3(0x1c130e, 1), fog: [60, 200, 0.2], lamp: 2.5, lit: 1.1, wisp: 0, star: 0, aur: 0, spark: 0, mist: 0 },
};
const u = <T>(value: T) => ({ value });
export type Uni = ReturnType<typeof uniforms6>;
export function uniforms6(origin: THREE.Vector3) {
  return { uO: u(origin.clone()), uSun: u(SUN6.clone()), uSunC: u(new THREE.Color()), uHi: u(new THREE.Color()), uLo: u(new THREE.Color()), uZen: u(new THREE.Color()), uHor: u(new THREE.Color()), uGlow: u(new THREE.Color()), uCloud: u(new THREE.Color()), uCShade: u(new THREE.Color()), uFogP: u(new THREE.Vector4(48, 330, 0.7, -3.0)), uLampC: u(new THREE.Color()), uLit: u(1), uWisp: u(0), uStar: u(0), uAur: u(0), /** 极光：多亮、升到多高、飘到哪儿、粉紫多少 */ uAurP: u(new THREE.Vector4(1, 1, 0, 0.35)), uSpk: u(1), uT: u(0), uGust: u(0), /** 鹿的步子：相位、幅度 */ uRun: u(new THREE.Vector2()), uFt: u(Array.from({ length: 8 }, () => new THREE.Vector3(1e4, 0, 1e4))),
    tA: u(null as THREE.Texture | null), tB: u(null as THREE.Texture | null), tG: u(null as THREE.Texture | null), tL: u(null as THREE.Texture | null), tN: u(null as THREE.Texture | null), tF: u(null as THREE.Texture | null), tM: u(null as THREE.Texture | null), tHC: u(null as THREE.Texture | null), tHN: u(null as THREE.Texture | null) };
}
/** 从一种天色慢慢走到另一种；k = 这一步走多少（1 = 直接到） */
export function toneTo(U: Uni, s: Sky, k: number) {
  const t = TONES[s], g = (o: { value: number }, v: number) => { o.value += (v - o.value) * k; };
  U.uSunC.value.lerp(t.sun, k); U.uHi.value.lerp(t.hi, k); U.uLo.value.lerp(t.lo, k); U.uZen.value.lerp(t.zen, k); U.uHor.value.lerp(t.hor, k); U.uGlow.value.lerp(t.glow, k); U.uCloud.value.lerp(t.cloud, k); U.uCShade.value.lerp(t.cshade, k);
  const f = U.uFogP.value; f.x += (t.fog[0] - f.x) * k; f.y += (t.fog[1] - f.y) * k; f.z += (t.fog[2] - f.z) * k; LAMP.setRGB(1, 0.56, 0.22).multiplyScalar(t.lamp); U.uLampC.value.lerp(LAMP, k); g(U.uLit, t.lit); g(U.uWisp, t.wisp); g(U.uStar, t.star); g(U.uAur, t.aur); g(U.uSpk, t.spark);
}
const LAMP = new THREE.Color();

const HEAD = /* glsl */`
uniform vec3 uO,uSun,uSunC,uHi,uLo,uZen,uHor,uGlow,uCloud,uCShade,uLampC; uniform vec4 uFogP,uAurP; uniform float uLit,uWisp,uStar,uAur,uSpk,uT,uGust; uniform sampler2D tN;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec3 horizon6(vec3 d){ float s=max(dot(normalize(vec3(d.x,0.,d.z)+1e-5),normalize(vec3(uSun.x,0.,uSun.z))),0.); return uHor+uGlow*(pow(s,5.)*.34); }
/** 云海漫上来的雾 + 远处的空气 */
vec3 fog6(vec3 c,vec3 w,float dep){ vec3 d=normalize(w-cameraPosition); float m=smoothstep(uFogP.w,uFogP.w-7.5,w.y)*smoothstep(5.,40.,dep); c=mix(c,mix(uCloud,uCShade,.35),m*.97); float f=smoothstep(uFogP.x,uFogP.y,dep)*uFogP.z; f=max(f,smoothstep(8.,170.,dep)*.34*exp(-max(w.y-1.,0.)*.055)); return mix(c,horizon6(d),f); }
`;
const LIT = /* glsl */`
uniform mediump sampler2DArray tA,tB;
/** 近处用实时影子，影子贴图的边上换成烘好的 */
float sun6(float baked){
#ifdef BAKESUN
  return baked;
#endif
#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
  vec4 q=vDirectionalShadowCoord[0]; vec2 e=abs(q.xy/q.w-.5)*2.; float k=smoothstep(.78,.96,max(e.x,e.y)); if(k>=1.) return baked;
  DirectionalLightShadow L=directionalLightShadows[0]; return mix(getShadow(directionalShadowMap[0],L.shadowMapSize,L.shadowIntensity,L.shadowBias,L.shadowRadius,q),baked,k);
#else
  return baked;
#endif
}
vec3 lit6(vec3 al,vec3 N,vec3 V,float ro,float gi,float la,float sv,float sn,float ic){
  float nl=dot(N,uSun),w=mix(.06,.20,sn),d=max(0.,(nl+w)/(1.+w)),nv=clamp(dot(N,V),.03,1.);
  vec3 am=mix(uLo,uHi,N.y*.5+.5)*gi+mix(uSunC,vec3(dot(uSunC,vec3(.333))),.45)*vec3(.96,1.,1.06)*.27*(.12+.88*gi)*(.66-.34*N.y);
  vec3 c=al*(uSunC*d*sv+am+uLampC*la);
  c+=al*uSunC*vec3(.05,.10,.20)*sn*sv*smoothstep(-.75,.1,nl)*(1.-d);                               // 雪里透过来的一点蓝
  c+=ic*al*(uSunC*vec3(.35,.62,.80)*(.25+.75*sv)*pow(max(dot(-V,normalize(uSun+N*.35)),0.),2.)*.55+uHi*.30);          // 冰透光
  vec3 H=normalize(uSun+V); float nh=clamp(dot(N,H),0.,1.),a=max(ro*ro,.03),q=nh*nh*(a*a-1.)+1.,D=a*a/(3.1416*q*q),F=.04+.96*pow(1.-clamp(dot(H,V),0.,1.),5.); c+=uSunC*sv*min(D*F*.7,5.)*max(nl,0.);
  float R=reflect(-V,N).y,fr=(.04+.96*pow(1.-nv,4.5))*(1.-ro*.86); c+=mix(uLo*.8,mix(uHor,uZen,clamp(R*1.4,0.,1.)),clamp(R*1.6+.5,0.,1.))*fr*gi*(.7+ic);
  return c+uHi*al*pow(1.-nv,3.)*.22*gi;
}
/** 脚边的接触阴影：每个人脚下一圈暗 */
uniform vec3 uFt[8];
float feet6(vec3 p,float dep){ if(dep>22.) return 1.; float a=1.; for(int i=0;i<8;i++){ vec3 d=p-uFt[i]; a=min(a,smoothstep(.02,.46,length(d.xz))+smoothstep(.10,.35,abs(d.y))); } return mix(.36,1.,min(a,1.)); }
/** 雪面的亮晶晶 */
float spark6(vec3 p,vec3 N,vec3 V,float dep,float sv){ if(dep>20.) return 0.; vec2 q=p.xz*34.+p.y*21.,i=floor(q),f=fract(q)-.5; float r=h21(i),r2=h21(i+7.7); if(r<.90) return 0.; vec3 n=normalize(N+vec3(r2-.5,.0,fract(r*57.)-.5)*1.5); float s=smoothstep(.93,.995,dot(n,normalize(uSun+V))); return s*smoothstep(.30,.0,length(f+vec2(r2-.5,fract(r2*31.)-.5)*.4))*(1.-smoothstep(8.,20.,dep))*sv*uSpk; }
`;
const VARY = /* glsl */`varying vec3 vWP; varying vec3 vWN; varying float vDep; varying vec4 vC6; varying vec3 vB6; varying vec2 vU6; flat varying float vL6; varying vec3 vI6;`;
const FRAG0 = /* glsl */`
#include <common>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
${VARY}
${HEAD}
${LIT}`;
const END = `\n  #include <tonemapping_fragment>\n  #include <colorspace_fragment>\n}`;
/** 任意坐标的贴图：xz、xy、zy 三个方向混 */
const TRI = /* glsl */`
void tri6(float L,vec3 p,vec3 N,float s,out vec4 A,out vec4 B,out vec3 n){ vec3 w=pow(abs(N),vec3(5.)); w/=w.x+w.y+w.z; vec4 a0=texture(tA,vec3(p.xz*s,L)),a1=texture(tA,vec3(p.xy*s,L)),a2=texture(tA,vec3(p.zy*s,L)),b0=texture(tB,vec3(p.xz*s,L)),b1=texture(tB,vec3(p.xy*s,L)),b2=texture(tB,vec3(p.zy*s,L));
  A=a0*w.y+a1*w.z+a2*w.x; B=b0*w.y+b1*w.z+b2*w.x; vec2 q0=b0.xy*2.-1.,q1=b1.xy*2.-1.,q2=b2.xy*2.-1.; n=vec3(q0.x,0.,q0.y)*w.y+vec3(q1.x,q1.y,0.)*w.z+vec3(0.,q2.y,q2.x)*w.x; }
`;

function patch(m: THREE.MeshStandardMaterial, U: Uni, key: string, frag: string, defs = '') {
  m.customProgramCacheKey = () => 'ch6_' + key + defs;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${defs}\n${VARY}\nattribute vec4 aC; attribute vec4 aB; attribute vec2 aU;\n#ifdef SCAT\nattribute vec3 aI;\n#endif\nuniform float uT,uGust;
#ifdef HERO
flat varying vec2 vYw; varying float vHy;
#endif
#ifdef GALLOP
uniform vec2 uRun;
#endif`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\n#ifdef GALLOP\n  { vec4 G=GALLOP; vec3 o=transformed*G.w+G.xyz; float sx=sign(o.x);\n  if(uRun.y>.001){ float fr=step(0.,o.z),hz=mix(-.46,.40,fr),k=smoothstep(.94,.64,o.y)*step(abs(o.z),.72)*smoothstep(.12,.26,abs(o.z)),ph=uRun.x+(1.-fr)*2.5+sx*.55,a=(sin(ph)*.78+.10)*uRun.y*k,b=max(0.,cos(ph))*1.25*uRun.y*smoothstep(.56,.36,o.y); vec2 d=vec2(o.y-.92,o.z-hz); float ky=-.44; if(d.x<ky){ float r=d.x-ky; d=vec2(ky+r*cos(b),d.y+r*sin(b)); } float s=sin(a),c=cos(a); o.y=.92+d.x*c+d.y*s; o.z=hz+d.y*c-d.x*s; }\n  /* 站着：慢慢转头、点头，偶尔抖一下耳朵、甩一下尾巴；跑起来头跟着步子点 */ float q=smoothstep(1.02,1.46,o.y)*smoothstep(.34,.62,o.z),ear=smoothstep(.14,.36,abs(o.x))*step(1.6,o.y)*step(o.y,1.84)*step(.55,o.z)*step(o.z,.80),tl=smoothstep(-.63,-.74,o.z)*step(.95,o.y);\n  o.y+=ear*sin(uT*31.)*.045*pow(max(0.,sin(uT*.83+sx*1.4)),30.); o.x+=tl*sin(uT*17.)*.045*pow(max(0.,sin(uT*.61+.8)),12.);\n  float ya=q*(.20*sin(uT*.41)*smoothstep(-.2,.5,sin(uT*.23+1.))+.03*sin(uT*1.1))*(1.-uRun.y*.8),pi=q*(.035*sin(uT*.73)+.07*sin(uRun.x+.8)*uRun.y); vec2 e=vec2(o.x,o.z-.55); o.x=e.x*cos(ya)+e.y*sin(ya); o.z=.55+e.y*cos(ya)-e.x*sin(ya); e=vec2(o.y-1.30,o.z-.55); o.y=1.30+e.x*cos(pi)-e.y*sin(pi); o.z=.55+e.y*cos(pi)+e.x*sin(pi);\n  transformed=(o-G.xyz)/G.w; }\n#endif\n#if defined(SCAT) && defined(SWAY)\n  { float k=max(position.y+.6,0.); vec3 o=instanceMatrix[3].xyz; transformed.x+=sin(uT*(1.1+uGust*3.)+o.x*.7+o.z+position.y*2.)*k*k*(.010+.030*uGust); transformed.z+=cos(uT*(.9+uGust*2.)+o.z*.6)*k*k*(.006+.016*uGust); }\n#endif`)
      .replace('#include <project_vertex>', `#include <project_vertex>\n  { vec4 w=vec4(transformed,1.);\n#ifdef USE_INSTANCING\n  w=instanceMatrix*w;\n#endif\n  vWP=(modelMatrix*w).xyz; } vWN=normalize((vec4(transformedNormal,0.)*viewMatrix).xyz); vDep=-mvPosition.z; vC6=vec4(aC.rgb*aC.rgb*1.6,aC.a); vB6=vec3(aB.x,aB.y*aB.y*4.,aB.z); vL6=floor(aB.w*255.+.5); vU6=aU/512.; vI6=vec3(1.);\n#ifdef SCAT\n  vI6=aI;\n#endif\n#ifdef HERO\n  vYw=normalize(instanceMatrix[0].xz); vHy=((instanceMatrix*vec4(transformed,1.)).y-instanceMatrix[3].y)/clamp(length(instanceMatrix[1].xyz),.25,1.);\n#endif\n#ifdef USE_INSTANCING_COLOR\n  vC6.rgb*=instanceColor.rgb;\n#endif`);
    s.fragmentShader = defs + '\n' + frag;
  };
  return m;
}
const S = '1./1.6';
const SNOWG = /* glsl */`uniform sampler2D tG,tL;
/** 雪地本身的样子：成片的风纹、踩出来的路、烘好的明暗。雪堆的边上也用它，接缝就看不见了 */
void snow6(vec3 p,vec3 Ng,float dep,float gi0,float sv0,out vec3 al,out vec3 N,out float gi,out float la,out float sv){
  gi=gi0; sv=sv0; la=0.; float tr=0.; N=Ng; vec2 q=(p.xz-vec2(-48.,-112.))/vec2(76.,168.); vec2 e=min(q,1.-q); float im=smoothstep(0.,.03,min(e.x,e.y)),sd=smoothstep(.84,.60,abs(Ng.y)),ig=im*(1.-sd); /* 陡坡上不套平地的法线图 */
  if(im>0.){ vec3 g=texture(tG,q).rgb,l=texture(tL,q).rgb; tr=g.b*ig; gi=mix(gi,l.r,im); sv=mix(sv,l.b,im); la=l.g*l.g*.5*im; N=normalize(N+vec3(g.x*2.-1.,0.,g.y*2.-1.)*1.25*ig); }
  vec4 a0=texture(tA,vec3(p.xz*(${S}),0.)),b0=texture(tB,vec3(p.xz*(${S}),0.)); if(sd>0.){ /* 陡的雪坡从侧面贴，不拖长 */ vec2 v=abs(Ng.x)>abs(Ng.z)?p.zy:p.xy; a0=mix(a0,texture(tA,vec3(v*(${S}),0.)),sd); b0=mix(b0,texture(tB,vec3(v*(${S}),0.)),sd); } vec4 b1=texture(tB,vec3(mat2(.8,.6,-.6,.8)*p.xz/6.3,0.)); vec3 w0=texture(tN,p.xz*.021+p.y*.012).rgb,w1=texture(tN,p.xz*.074+.37+p.y*.05).rgb; float wind=smoothstep(.44,.68,w0.r*.65+w1.g*.35)*(1.-tr),nr=1.-smoothstep(5.,24.,dep);
  vec2 n=(b0.xy*2.-1.)*(.16+.55*wind+.30*tr)*(1.-smoothstep(10.,45.,dep)*.7)+(b1.xy*2.-1.)*(.35+.5*wind); vec2 un=vec2(texture(tN,p.xz*.055+vec2(.012,0.)).b-texture(tN,p.xz*.055-vec2(.012,0.)).b,texture(tN,p.xz*.055+vec2(0.,.012)).b-texture(tN,p.xz*.055-vec2(0.,.012)).b); n-=un*3.0; { /* 风吹出来的一道道雪棱：顺着风很长，横着风很密 */ float fl=smoothstep(.93,.985,Ng.y),wa=(texture(tN,p.xz*.0085).g-.5)*7.; vec2 wd=vec2(.86,.51); vec2 r=vec2(dot(p.xz,wd),dot(p.xz,vec2(-wd.y,wd.x))+wa); vec2 k=vec2(r.x*.030,r.y*.19+w1.r*.10); float h0=texture(tN,k).r,h1=texture(tN,k+vec2(0.,.012)).r; float a=(h1-h0)*(2.2+5.2*wind)*(1.-tr)*fl*(1.-smoothstep(25.,75.,dep)); n+=vec2(-wd.y,wd.x)*a; }
  al=mix(vec3(1.),a0.rgb*2.,.35+.5*wind)*vec3(.80,.845,.915); N=normalize(N+vec3(n.x,0.,n.y)); al*=mix(vec3(1.),vec3(.965,.985,1.01),smoothstep(.35,.7,w0.b)); al*=.93+.12*w1.b; float tk=smoothstep(.12,.70,tr); al*=mix(vec3(1.),vec3(.50,.61,.76),tk*(.72+.28*w1.r)); al*=mix(1.,.86+.28*b0.w,nr*(.35+.4*tr)); 
}
`;
const PITS = 'const vec2 PITS[7]=vec2[7](vec2(-13.,34.5),vec2(-10.7,31.5),vec2(-8.3,28.5),vec2(-5.75,26.05),vec2(-4.,23.),vec2(-2.,20.5),vec2(0.,18.));\n';
const PROP = FRAG0 + TRI + PITS + '#ifdef HERO\nuniform sampler2D tHC,tHN; flat varying vec2 vYw; varying float vHy;\n#endif\n' + '#ifndef SCAT\n' + SNOWG + '#endif\n' + /* glsl */`
vec3 bump6(vec3 N,vec3 p,vec2 uv,vec2 n,float k){ vec3 a=dFdx(p),b=dFdy(p); vec2 s=dFdx(uv),t=dFdy(uv); vec3 q=cross(b,N),r=cross(N,a),T=q*s.x+r*t.x,B=q*s.y+r*t.y; float d=max(dot(T,T),dot(B,B)); return !(d>1e-16)?N:normalize(N+(T*n.x+B*n.y)*inversesqrt(d)*k); }
void main(){
#ifdef CLIPY
  if(vWP.y>CLIPY) discard;
#endif
  vec3 Ng=normalize(vWN),V=normalize(cameraPosition-vWP),p=vWP-uO; float L=vL6,T=L; if(L>11.5&&L<12.5){ L=6.; T=10.; } vec3 col=max(vC6.rgb,0.)*vI6.x;
#ifdef FOL
  if(L>12.5){                                                                                    // 雪松的针叶：镂空的贴图（tools/envart/ch6/bough6.py）
    float Y=L-2.; vec4 A=texture(tA,vec3(vU6,Y)),B=texture(tB,vec3(vU6,Y)); vec2 a=dFdx(vU6)*512.,b=dFdy(vU6)*512.; float lod=.5*log2(max(max(dot(a,a),dot(b,b)),1.)),k=clamp((B.w-(.5-.030*lod))/max(fwidth(B.w),.004)+.5,0.,1.); if(k<.30) discard;
    float bk=gl_FrontFacing?1.:0.,nr=1.-smoothstep(14.,60.,vDep)*.6,sn=A.a,ao=mix(.30,1.,B.z); vec3 N=normalize(bump6(Ng,vWP,vU6,B.xy*2.-1.,.75*nr)); vec3 al=mix(A.rgb*A.rgb*col*vec3(1.06,1.04,.98),vec3(.80,.85,.925),sn);
    float gi=clamp(vB6.x*1.05,0.,1.)*vI6.z*ao*mix(.66,1.,bk),sv=sun6(vB6.z*vI6.y)*(.35+.65*vB6.x)*mix(.45,1.,B.z)*mix(.55,1.,bk);
    vec3 c=lit6(al,N,V,.78,gi,vB6.y,sv,sn*.9,0.); c+=al*(1.-sn)*uSunC*sv*pow(max(dot(-V,uSun),0.),2.)*.9; if(sn>.6) c+=uSunC*spark6(p,Ng,V,vDep,sv)*1.2;
    gl_FragColor=vec4(fog6(c,vWP,vDep),k); ${END.slice(0, -2)}
    return; }
#endif
  if(L>9.5&&L<10.5){ float fl=.92+.08*sin(uT*7.+p.x*3.+p.z*5.)*sin(uT*4.3+p.x); float fc=pow(clamp(dot(Ng,V),0.,1.),1.6); vec3 e=pow(col,vec3(1.,1.45,1.9))*uLit*fl*mix(.80,1.55,fc); e+=vec3(.55,.42,.20)*fc*fc*uLit*.8; gl_FragColor=vec4(mix(e,fog6(e,vWP,vDep),.55),1.); ${END.slice(0, -2)}
    return; }
  vec4 A,B; vec3 N; float wd=0.; float near=1.-smoothstep(16.,70.,vDep)*.7; float cu=clamp(length(fwidth(Ng))/max(length(fwidth(vWP)),1e-4)*.020-.12,0.,1.)*(1.-smoothstep(10.,34.,vDep));
#ifdef HERO
  /* 通用精修的石头（site/models/hero_v1）：手绘的颜色和法线在图集里。原来长青苔的地方，这一章是积雪 */
  float hm=0.; { vec3 h=texture(tHN,vU6).xyz*2.-1.; if(vC6.r>.5) h.x=-h.x; vec4 hc=texture(tHC,vU6); hm=hc.a; vec3 nW=normalize(vec3(h.x*vYw.x-h.z*vYw.y,h.y,h.x*vYw.y+h.z*vYw.x)); vec4 A2,B2; vec3 n2; tri6(1.,p,nW,1./2.6,A2,B2,n2); N=normalize(mix(nW,normalize(nW+n2*.42*near),1.)); float g=dot(hc.rgb,vec3(.3,.55,.15)); vec3 st=mix(vec3(g),hc.rgb,.30)*vec3(.80,.90,1.06); st=pow(st,vec3(1.35))*mix(.95,.80,vC6.g); A=vec4(st*(.70+.60*A2.g)*.5,.86); B=vec4(.5,.5,mix(1.,B2.z,.35),.5+.4*(A2.g-.5)); col=vI6.xxx; }
  if(true){} else
#endif
  if(L>.5&&L<1.5){ vec3 n,n2; vec4 A2,B2; tri6(1.,p,Ng,1./3.3,A,B,n); tri6(1.,p+5.3,Ng,1./10.,A2,B2,n2); A.rgb=vec3(.5)+(A.rgb-.5)*.20+(A2.rgb-.5)*.55; B.z=mix(1.,B2.z,.4); N=normalize(Ng+(n*.12+n2*.42)*near); { /* 斜着的岩层：大石面上看得出一道道 */ float q=fract((p.y+p.x*.22-p.z*.13+texture(tN,p.xz*.05).r*1.6)*.62),e=smoothstep(.0,.10,q)*smoothstep(1.,.55,q); float sd=smoothstep(.85,.5,abs(Ng.y)); A.rgb*=mix(1.,.84+.24*e,sd); N=normalize(N+vec3(0.,(smoothstep(.70,1.,q)-smoothstep(.16,.0,q))*-.28*sd*near,0.)); } }
  else if(L>10.5){ vec3 n; tri6(4.,p,Ng,1./2.4,A,B,n); N=normalize(Ng+n*.34*near); }
  else if(L<.5){ vec2 q=(p.xz+p.y*vec2(.31,.47))*(${S}); A=texture(tA,vec3(q,0.)); B=texture(tB,vec3(q,0.)); vec2 n=B.xy*2.-1.; N=normalize(Ng+vec3(n.x,0.,n.y)*.55*near); }
  else { A=texture(tA,vec3(vU6,T)); B=texture(tB,vec3(vU6,T)); wd=L>1.5&&L<3.5?1.:0.; N=bump6(Ng,vWP,vU6,B.xy*2.-1.,mix(.9,L<2.5?1.45:1.10,wd)*near); }
  vec3 al=col*A.rgb*2.; if(L>.5&&L<1.5){ float s0=smoothstep(.85,.45,abs(Ng.y)),d0=texture(tN,vec2((p.x-p.z)*.13,p.y*.035)).g,d1=texture(tN,vec2((p.x+p.z)*.45,p.y*.16)).r; float fr=smoothstep(.50,.70,d0*.7+d1*.3)*.50*s0; al=mix(al*1.12,vec3(.62,.70,.82),fr); } float ro=A.a,cav=L>.5&&L<1.5?mix(1.,smoothstep(.0,.62,B.z)*.5+.5,.30):mix(1.,smoothstep(.0,.62,B.z)*mix(.5,.72,wd)+mix(.5,.28,wd),.75),sn=0.,ic=L>4.5&&L<5.5?1.:0.;
  float gi=pow(clamp(vB6.x*1.06,0.,1.),.92)*vI6.z,la=vB6.y,sv=vB6.z*vI6.y;
#ifdef SCAT
  if(L<.5) gi=max(gi,vI6.z);
#endif
  #ifdef SCAT
  if(L>.5&&L<1.5) gi=max(gi,.34);
#endif
  if(wd>.5){ /* 木头：棱角磨得发亮，漆面的棱上露出底木；暗处也看得见木纹 */ float g0=.55+.9*B.w,k=cu*clamp(g0,0.,1.); if(L<2.5){ al*=1.12+.75*(1.-smoothstep(.02,.16,dot(al,vec3(.333))));
#ifdef BAKESUN
 al=mix(al,col*1.02,.45);
#endif
 al=mix(al,al*1.75+vec3(.030,.022,.014),k*.75); } else al=mix(al,mix(al*1.5,vec3(.30,.21,.135),.45),k*.62); ro=mix(ro,ro*.82,k); gi=max(gi,.30); }
  if(ic>.5){ al*=vec3(.84,.99,1.09); gi=min(1.,gi*1.35+.16); }
  if(L<.5&&abs(Ng.y)<.80){ vec3 n; vec4 B3,A3; tri6(0.,p,Ng,${S},A3,B3,n); float k=smoothstep(.80,.55,abs(Ng.y)); al=mix(al,col*A3.rgb*2.,k); N=normalize(mix(N,normalize(Ng+n*.45*near),k)); }
  float sa=vC6.a;
#if defined(HERO)&&!defined(WALL)
  /* 石头脚边：雪拥上来盖住底边，高高低低的 */
  float hf=smoothstep(.04+.46*smoothstep(.30,.72,texture(tN,p.xz*.33).r*.75+texture(tN,p.xz*.8).g*.25),-.02,vHy); sa=max(sa,hf);
#endif
  if(L<.5){ sn=1.; al=min(al,vec3(1.))*vec3(.80,.85,.925); ro=.62; cav=1.; }
  else if(sa>.01&&!(L>5.5&&L<6.5&&vC6.a<.4)){                                                                                      // 落在上面的雪：朝上的、凹进去的先积
    float up=Ng.y*.75+N.y*.25+(B.w-.5)*.34; 
#ifdef HERO
 up=Ng.y*.30+N.y*.62+(hm-.35)*.42+(vC6.g>.5?.0:.20);
#ifndef WALL
 up+=1.5*hf*hf;
#endif
#endif
 if(L>.5&&L<1.5) up+=(texture(tN,p.xz*.21+p.y*.05).r-.5)*.85-.06; float t=mix(1.12,.26,sqrt(max(sa,0.))); sn=smoothstep(t,t+.16,up); if(sn>0.){ vec4 a=texture(tA,vec3(p.xz*(${S}),0.)); al=mix(al,a.rgb*2.*vec3(.80,.85,.925),sn); ro=mix(ro,.62,sn); N=normalize(mix(N,Ng,sn*.7)); cav=mix(cav,1.,sn); ic*=1.-sn;
#ifdef SCAT
    gi=mix(gi,max(gi,.94*vI6.z),sn);
#else
    gi=mix(gi,min(gi*1.12,1.),sn);
#endif
    } }
  if(L>5.5&&L<6.5) gi=min(1.,gi*.8+.22);
#ifndef SCAT
  if(L>.5&&L<1.5) gi=max(gi,.40);
#endif
#ifndef SCAT
  if(L<.5&&vC6.a>.004){ vec3 a2,N2; float g2,l2,s2; snow6(p,Ng,vDep,gi,sv,a2,N2,g2,l2,s2); float k=vC6.a; al=mix(al,a2,k); N=normalize(mix(N,N2,k)); gi=mix(gi,clamp(.20+g2*.86,0.,1.),k); la=mix(la,l2,k); sv=mix(sv,s2,k); }
  if((L<.5||L>4.5&&L<5.5)&&abs(p.y)<2.&&p.z>15.&&p.z<38.&&p.x<3.){ /* 冰坑的沿：往里斜下去，向光的一边亮、背光的一边蓝；冰的边上糊着一层薄雪 */ vec2 o=vec2(9.); for(int i=0;i<7;i++){ vec2 q=p.xz-PITS[i]; if(dot(q,q)<dot(o,o)) o=q; } float r=length(o)+(texture(tN,p.xz*.42).r-.5)*.34,k=smoothstep(1.62,1.30,r)*smoothstep(.55,.90,r); vec2 e=o/max(length(o),.01);
    if(L<.5){ N=normalize(N-vec3(e.x,0.,e.y)*k*.95); gi*=mix(1.,.80,k); float sh=smoothstep(.45,-.65,dot(-e,normalize(uSun.xz))); al*=mix(vec3(1.),vec3(.56,.70,.90),sh*smoothstep(.62,.85,r)*smoothstep(2.05,1.35,r)); al*=mix(vec3(1.),vec3(.80,.90,1.),smoothstep(1.05,.70,r)); }
    else if(ic<.5){ /* 冰边上的雪：坑底，靠背光那面坑壁的在影子里 */ float sh=smoothstep(.55,-.55,dot(-e,normalize(uSun.xz))); al*=mix(vec3(.86,.93,1.),vec3(.50,.66,.88),sh); al*=mix(1.,.90,smoothstep(.95,.70,r)); sv*=1.-.55*sh; }
    else { float f=smoothstep(.62,.98,r+(texture(tN,p.xz*1.7).g-.5)*.40); al=mix(al,vec3(.74,.82,.92),f*.85); ro=mix(ro,.7,f); ic*=1.-f; N=normalize(N-vec3(e.x,0.,e.y)*f*.5); } }
#endif
  sv=sun6(sv); if(ic>.5&&Ng.y>.6) sv=mix(.24,1.,sv);
#ifndef SCAT
  if(ic>.5&&Ng.y>.9){ /* 平铺的冰面：看得见里面深一层的裂纹和气泡，越平着看越照出天色 */ vec2 q=(p.xz-V.xz/max(V.y,.2)*.16)*mat2(.8,.6,-.6,.8); vec3 a1=texture(tA,vec3(q/2.3,5.)).rgb,a2=texture(tA,vec3((q-V.xz/max(V.y,.2)*.22)/4.1,5.)).rgb; al*=vec3(.66,.86,.98)*(.45+a1*a2*2.4); ro=.10; N=normalize(mix(Ng,N,.35)); float s1=texture(tN,vec2(p.x*.050+p.z*.021,p.z*.115)).r*.62+texture(tN,p.xz*.31).g*.38,dr=smoothstep(.54,.74,s1); al=mix(al,vec3(.80,1.02,1.30),dr*.42); al*=.90+.24*texture(tN,p.xz*.035+.4).b; ro=mix(ro,.55,dr); ic*=1.-.6*dr; }
#endif

#ifdef BAKESUN
  { vec2 lp=vec2(0.,10.5); float s0=1.; for(int i=0;i<8;i++){ vec3 q=uFt[i]; if(abs(q.y-60.)>2.) continue; vec2 a=q.xz-lp; float r=length(a); a/=max(r,.01); vec2 e=p.xz-lp; float t=dot(e,a),w=abs(dot(e,vec2(-a.y,a.x))); if(Ng.y>.6&&p.y<61.){ float k=smoothstep(r-.05,r+.12,t)*(1.-smoothstep(r+.7,r+2.2,t)),hw=.20+.10*(t-r); s0=min(s0,1.-.72*k*(1.-smoothstep(hw*.6,hw*1.25,w))); } } la*=s0; }
#endif
#ifdef GALLOP
 { float nt=clamp(uLampC.r*1.4,0.,1.); gi=min(1.6,gi*(1.+.45*nt)); la=max(la,.055*nt*(.35+.65*clamp(1.-N.y,0.,1.))); }
#endif
 if(Ng.y>.6){ float ft=feet6(p,vDep); gi*=ft; sv*=mix(1.,ft,.6); } vec3 c=lit6(al,N,V,ro,gi*cav,la,sv*mix(cav,1.,.5),sn,ic); if(sn>.5) c+=uSunC*spark6(p,Ng,V,vDep,sv)*1.6;
#ifndef SCAT
  if(ic>.5&&Ng.y>.9&&sn<.5){ float f=pow(1.-clamp(dot(N,V),0.,1.),2.6); vec3 r=reflect(-V,N); c=mix(c,mix(horizon6(r),uZen,smoothstep(.05,.7,r.y))*(.80+.35*texture(tN,p.xz*.09).r),clamp(f*.70,0.,.46))*vec3(.88,.96,1.04); c+=uLampC*la*.35; }
#endif
  if(L<8.5&&L>7.5||L<9.5&&L>8.5) c+=0.;
  gl_FragColor=vec4(fog6(c,vWP,vDep),1.);` + END;
const GROUND = FRAG0 + TRI + SNOWG + /* glsl */`
void main(){
  vec3 Ng=normalize(vWN),V=normalize(cameraPosition-vWP),p=vWP-uO,N=Ng; float rk=vC6.a,gi=vB6.x,sv=vB6.z,la=0.;
  vec3 al;   snow6(p,Ng,vDep,gi,sv,al,N,gi,la,sv); float ro=.62;
  float sn=1.;
  if(rk>.02){ vec4 A,B; vec3 nn; float sc=1./3.4;
    
    vec3 Nf=normalize(cross(dFdx(vWP),dFdy(vWP))); /* 按真实的坡面选贴图方向，免得拖成条纹 */ tri6(1.,p+texture(tN,p.xz*.03).xyz*.8,Nf,1./3.6,A,B,nn); { vec4 A2,B2; vec3 n2; tri6(1.,p+3.7,Nf,1./10.,A2,B2,n2); A.rgb*=mix(vec3(1.),A2.rgb*2.,.8); nn=nn*.8+n2*.9; B.w=mix(B.w,B2.w,.5); }
     vec3 r=vec3(.225,.245,.275)*A.rgb*2.; vec3 Nr=normalize(Ng+nn*1.1); 
    float up=Nr.y*.22+Ng.y*.78+(texture(tN,p.xz*.11).b-.5)*.22;
     float m=rk*(1.-smoothstep(.60,.80,up)); al=mix(al,r,m); ro=mix(ro,A.a,m); N=normalize(mix(N,Nr,max(m,rk*.5))); sn=1.-m; gi*=mix(1.,smoothstep(0.,.6,B.z)*.45+.55,m); }
  sv=sun6(sv); float ft=feet6(p,vDep); sv*=mix(1.,ft,.6);
  vec3 c=lit6(al,N,V,ro,clamp(.20+gi*.86,0.,1.)*ft,la,sv,sn,0.);
  c+=uSunC*spark6(p,Ng,V,vDep,sv)*sn*1.6;
  gl_FragColor=vec4(fog6(c,vWP,vDep),1.);` + END;

/** 雪松：正反两面都画，边缘交给多重采样去抹平 */
export function folMat(U: Uni, inst: boolean) { const m = propMat(U, (inst ? '#define SCAT\n#define SWAY\n' : '') + '#define FOL'); m.side = THREE.DoubleSide; m.shadowSide = THREE.DoubleSide; m.alphaToCoverage = true; return m; }
/** 雪松的影子也要按针叶的轮廓镂空 */
export function folDepth(U: Uni) {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'ch6_foldepth';
  m.onBeforeCompile = (s) => { s.uniforms.tB = U.tB; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aB; attribute vec2 aU; varying vec2 vU6; flat varying float vL6;').replace('#include <begin_vertex>', '#include <begin_vertex>\n  vU6=aU/512.; vL6=floor(aB.w*255.+.5);'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nprecision mediump sampler2DArray; uniform mediump sampler2DArray tB; varying vec2 vU6; flat varying float vL6;').replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n  if(vL6>12.5&&texture(tB,vec3(vU6,vL6-2.)).w<.46) discard;'); };
  return m;
}
/** 冰柱：透得见后面，边上亮、根上发白，一圈圈的鼓包会闪 */
const ICE6 = FRAG0 + /* glsl */`
vec3 env6(vec3 d){ return mix(mix(uLo*1.25,horizon6(d),smoothstep(-.45,.05,d.y)),uZen*1.05,smoothstep(.02,.75,d.y)); }
void main(){
  vec3 N0=normalize(vWN),V=normalize(cameraPosition-vWP),p=vWP-uO; float y=vU6.y,rt=vC6.a,nr=1.-smoothstep(3.,14.,vDep);
  vec3 w=texture(tN,vec2(vU6.x*2.+p.x*.31,y*2.3+p.z*.17)).rgb,w2=texture(tN,vec2(p.x*.9+p.z*.7,y*.8)).rgb; float rp=sin(y*105.+w.r*11.+w2.r*9.+p.x*17.);
  vec3 N=normalize(N0+vec3(0.,rp*.09,0.)*nr+(w-.5)*vec3(.55,.35,.55)*(.35+.65*nr)); float nv=clamp(dot(N,V),0.,1.),nv0=clamp(dot(N0,V),0.,1.),F=.03+.75*pow(1.-nv,5.);
  float gi=clamp(vB6.x,0.,1.),sv=vB6.z,la=vB6.y; vec3 R=reflect(-V,N),T=refract(-V,N,.76); T=normalize(T-N*.42); 
  float sk=texture(tN,vec2(vU6.x*2.6+p.x*.4,y*.55+p.z*.3)).b; vec3 thr=env6(T)*vec3(.74,.92,1.04)*mix(.50,1.12,smoothstep(.10,.80,nv0))*(.78+.44*sk),milk=vec3(.78,.90,.98)*mix(.70,1.08,smoothstep(.05,.9,nv0))*(uHi*.75+uLo*.55)*gi+uSunC*vec3(.80,.92,1.)*sv*(.22+.62*pow(max(dot(-V,uSun),0.),2.))+uLampC*la*vec3(1.,.8,.5);
  float m=clamp(rt*.50+smoothstep(.56,.84,w2.g+w.b*.25)*.22+smoothstep(.55,.80,sk)*.16,0.,1.),core=pow(nv0,3.),a=mix(.12,.80,m); a=max(a,mix(.62,.08,smoothstep(.0,.50,nv0))*(1.-.55*rt)); vec3 c=mix(thr,milk,mix(.18,.90,m)); c+=thr*.18*(1.-core);
  a=max(a,F); c=mix(c,env6(R)*1.08,F*.85); vec3 H=normalize(uSun+V); float nh=max(dot(N,H),0.); vec3 s=uSunC*sv*(pow(nh,260.)*5.+pow(nh,22.)*.62)+uLampC*la*(.25+pow(1.-nv,2.))*.55;
#ifdef BLOCK
  s*=.16; a=max(a,.60+.22*(1.-nv0)); c=mix(c,vec3(.50,.76,.94)*(.72+.30*nv0)*dot(uHi*.75+uLo*.55+uSunC*.12,vec3(.45)),.80); /* 冻着碎片的整块冰：和旁边的冰一个颜色，不像玻璃罩 */
#endif
  float glint=smoothstep(.70,.86,w2.b)*smoothstep(.62,.97,nh)*nr; s+=uSunC*sv*glint*.9; vec3 o=fog6(c*a+s,vWP,vDep); gl_FragColor=vec4(mix(o,o*a,smoothstep(20.,60.,vDep)),a);` + END;
export function iceMat(U: Uni, defs = '') { const m = patch(new THREE.MeshStandardMaterial({ roughness: 0.1, transparent: true, depthWrite: false }), U, 'icicle', ICE6, defs); m.premultipliedAlpha = true; return m; }
export const propMat = (U: Uni, defs = '') => patch(new THREE.MeshStandardMaterial({ roughness: 0.9, shadowSide: THREE.FrontSide }), U, 'prop', PROP, defs);
export const groundMat = (U: Uni) => patch(new THREE.MeshStandardMaterial({ roughness: 0.9 }), U, 'ground', GROUND);
/** 远山：轮廓靠网格；山脊、雪沟、雪石分界、影子、天光都在绕场地一圈的两张贴图里（mount6.py） */
const FARF = /* glsl */`
vec3 far6(vec3 c,vec3 w,float dep){ vec3 d=normalize(w-cameraPosition); float m=smoothstep(uFogP.w,uFogP.w-9.,w.y); c=mix(c,mix(uCloud,uCShade,.35),m*.97); float near=smoothstep(uFogP.x,uFogP.y,dep)*uFogP.z,f=(1.-exp(-max(dep-75.,0.)/255.))*.66*smoothstep(.2,.7,uFogP.z); f=max(f,.30*exp(-max(w.y+2.,0.)*.060)); f=mix(near,f,smoothstep(90.,250.,uFogP.y)); return mix(c,horizon6(d),f); }`;
const FARG = FRAG0 + TRI + FARF + /* glsl */`
uniform sampler2D tF,tM;
void main(){
  vec3 V=normalize(cameraPosition-vWP),p=vWP-uO; vec2 c=p.xz-vec2(0.,-30.),u=vec2(atan(c.x,-c.y)*.15915494,log(length(c)/98.)*.68150); vec2 gx=dFdx(u),gy=dFdy(u); gx.x-=floor(gx.x+.5); gy.x-=floor(gy.x+.5);
  vec4 a=textureGrad(tF,u,gx,gy),b=textureGrad(tM,u,gx,gy); vec2 q=a.xy*2.-1.; vec3 Ng=normalize(vec3(q.x,sqrt(max(.03,1.-dot(q,q))),q.y));
  float n1=texture(tN,p.xz*.031+p.y*.021).r-.5,n2=texture(tN,vec2(p.x+p.z,p.y*1.4)*.021).g-.5,dt=1.-smoothstep(150.,300.,vDep); vec4 A,B,A2,B2; vec3 nn,n3; tri6(1.,p+texture(tN,p.xz*.006).xyz*3.,Ng,1./46.,A,B,nn); tri6(1.,p+texture(tN,p.xz*.02).xyz*3.,Ng,1./15.,A2,B2,n3);
  float h=mix(B.w,B2.w,.45*dt)-.5,w=.030+.00030*vDep; /* 岩层：一道一道斜着的棱，棱上积雪，棱下露石 */ float ly=p.y+n1*3.2+p.x*.16-p.z*.10,s1=fract(ly*.118),s2=fract(ly*.305+n2*.8),l1=smoothstep(.0,.16,s1)*smoothstep(1.,.62,s1),l2=smoothstep(.0,.22,s2)*smoothstep(1.,.55,s2),lf=(1.-smoothstep(210.,360.,vDep))*(.12+.60*smoothstep(.42,.68,texture(tN,p.xz*.011+p.y*.006).b)); float rk=smoothstep(.5-w,.5+w,a.z+n1*.05+n2*.08+h*.12+((l1-.55)*.12+(l2-.5)*.06*dt)*lf);
  vec3 r=vec3(.150,.176,.226)*mix(vec3(1.),A.rgb*2.,.26)*mix(vec3(1.),A2.rgb*2.,.07*dt); r*=mix(vec3(.70,.76,.88),vec3(1.20,1.16,1.12),b.z); r*=.90+.22*smoothstep(-.3,.3,h); r*=mix(1.,(.80+.28*l1)*(.92+.13*l2),lf); vec3 al=mix(vec3(.84,.885,.95),r,rk);
  vec3 N=normalize(Ng+(nn*.30+n3*.07*dt)*mix(.10,1.,rk)+vec3(0.,(smoothstep(.70,1.,s1)-smoothstep(.22,.0,s1))*-.24*rk*lf,0.)); float gi=clamp(.20+b.x*.86,0.,1.)*mix(1.,.72+.40*smoothstep(0.,.6,B.z),rk); vec3 o=lit6(al,N,V,mix(.7,.86,rk),gi,0.,smoothstep(.08,.92,b.y),1.-rk,0.);
  gl_FragColor=vec4(far6(o,vWP,vDep),1.);` + END;
export const farMat = (U: Uni) => patch(new THREE.MeshStandardMaterial({ roughness: 0.9 }), U, 'far', FARG);
/** 山脚的远林 */
export const woodMat = (U: Uni) => patch(new THREE.MeshStandardMaterial({ roughness: 0.9 }), U, 'wood', FRAG0 + FARF + `void main(){ vec3 N=normalize(vWN),V=normalize(cameraPosition-vWP); vec3 c=lit6(vC6.rgb*vI6.x,N,V,.9,vB6.x*vI6.z,0.,smoothstep(.35,.75,vI6.z),.3,0.); gl_FragColor=vec4(far6(c,vWP,vDep),1.);` + END, '#define SCAT');

const plain = (U: Uni, vs: string, fs: string, o: Partial<THREE.ShaderMaterialParameters> = {}, extra: Record<string, { value: unknown }> = {}) => new THREE.ShaderMaterial({ uniforms: { ...U, ...extra } as unknown as Record<string, THREE.IUniform>, vertexShader: vs, fragmentShader: HEAD + fs, ...o });
/** 天空：渐变 + 太阳 + 薄云 + 星星 + 极光 */
export function skyMesh(U: Uni) {
  const m = plain(U, `varying vec3 vD; void main(){ vD=position; vec4 q=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position=q.xyww; gl_Position.z*=.999999; }`, /* glsl */`
varying vec3 vD;
void main(){ vec3 d=normalize(vD); float y=max(d.y,0.); vec3 c=mix(horizon6(d),uZen,pow(clamp(y*1.18,0.,1.),.58)); float s=max(dot(d,uSun),0.); c+=uGlow*(pow(s,7.)*.30+pow(s,60.)*.55)+uSunC*smoothstep(.99935,.99972,s)*3.*step(.2,uGlow.r);
  vec2 p=d.xz/(d.y+.16); float n=texture(tN,p*.055+uT*.0009).r*.62+texture(tN,p*.13-uT*.0013).g*.38; float w=smoothstep(.40,.92,n+.05*sin(p.x*.9))*smoothstep(.03,.30,d.y)*uWisp; c=mix(c,mix(uCShade,uCloud*1.04+uGlow*pow(s,3.)*.35,smoothstep(.5,.8,n)),w*.85);
  if(uStar>.02){ vec3 a=abs(d); vec2 q=(a.y>a.x&&a.y>a.z?d.xz/a.y:a.x>a.z?d.zy/a.x:d.xy/a.z)*64.; vec2 i=floor(q),f=fract(q)-.5; float r=h21(i); float t=step(.955,r)*smoothstep(.10,.0,length(f+vec2(h21(i+3.)-.5,h21(i+9.)-.5)*.7))*(.55+.45*sin(uT*2.+r*400.)); c+=t*uStar*vec3(.85,.93,1.)*1.1*smoothstep(.02,.3,d.y); }
  if(uAur>.01&&d.y>.02){ vec3 g=vec3(0.); float jt=h21(gl_FragCoord.xy*.731+fract(uT)*17.); for(int i=0;i<26;i++){ float h=(float(i)+jt*.8)/26.,k=(1.+h*1.15)/(d.y+.10); vec2 q=d.xz*k*.115+vec2(uAurP.z*.0022,uAurP.z*.0012); float e=texture(tN,q*.55).r-.5+(texture(tN,q*1.7+.3).g-.5)*.42; float ray=texture(tN,vec2(q.x*13.+uAurP.z*.011,q.y*13.)).r*.6+texture(tN,vec2(q.x*31.-uAurP.z*.017,q.y*31.)).g*.4; float b=exp(-abs(e)*21.)*mix(1.,smoothstep(.30,.72,ray)*1.75,.35+.35*uAurP.w)*(.45+.9*texture(tN,vec2(q.x*4.1+uAurP.z*.006,q.y*4.1)).b); g+=b*mix(mix(vec3(.10,.95,.52),vec3(.38,.36,1.),smoothstep(.12,.85,h)),vec3(1.,.28,.72),smoothstep(.45,1.,h)*uAurP.w*.75)*(1.-h*mix(.72,.45,uAurP.w)); } float rv=smoothstep(uAurP.y*1.25+.02,uAurP.y*1.25-.28,d.y+(texture(tN,d.xz*.9).r-.5)*.16); g*=.0554*uAur*uAurP.x; g=g/(1.+dot(g,vec3(.30,.42,.28))*.75); c+=g*rv*smoothstep(.02,.18,d.y)*smoothstep(1.02,.55,d.y)*(.35+.65*smoothstep(.35,-.7,d.z)); }
  gl_FragColor=vec4(c,1.);` + END, { side: THREE.BackSide, depthWrite: false, fog: false });
  const o = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 20), m); o.name = 'ch6_sky'; o.frustumCulled = false; o.renderOrder = -100; return o;
}
/** 云海：起伏的一整片，慢慢地飘 */
export function cloudMesh(U: Uni) {
  const g = new THREE.PlaneGeometry(1000, 1000, 74, 74); g.rotateX(-Math.PI / 2);
  const m = plain(U, /* glsl */`uniform sampler2D tN; uniform float uT; uniform vec3 uO; varying vec3 vW; varying float vD,vH; void main(){ vec4 w=modelMatrix*vec4(position,1.); vec2 p=w.xz-uO.xz; float h=texture(tN,p*.0052+uT*.0012).r*.7+texture(tN,p*.0131-uT*.0010).g*.3; vH=h; w.y+=(h-.52)*(3.5+9.5*smoothstep(26.,95.,length(p-vec2(0.,-36.)))); vW=w.xyz; vec4 q=viewMatrix*w; vD=-q.z; gl_Position=projectionMatrix*q; }`, /* glsl */`
varying vec3 vW; varying float vD,vH;
float H6(vec2 p){ return texture(tN,p*.0052+uT*.0012).r*.7+texture(tN,p*.0131-uT*.0010).g*.3+(texture(tN,p*.036+uT*.002).b-.5)*.26+(texture(tN,p*.095-uT*.003).r-.5)*.07; }
void main(){ vec2 p=vW.xz-uO.xz; float h=H6(p),e=2.6; vec3 n=normalize(vec3(h-H6(p+vec2(e,0.)),.075,h-H6(p+vec2(0.,e)))); float l=clamp(dot(n,uSun)*.62+.46,0.,1.); float bg=texture(tN,p*.0031-uT*.0006).b; vec3 c=mix(uCShade*.94,uCloud,smoothstep(.40,.88,l)*(.45+.55*smoothstep(.38,.62,bg)))*(.76+.38*smoothstep(.34,.70,h)); /* 谷底多半在影子里，偏冷；只有浪尖是亮的 */ c+=uSunC*.10*pow(l,3.);
  vec3 d=normalize(vW-cameraPosition); float f=smoothstep(60.,430.,vD)*max(uFogP.z,.86); f=max(f,smoothstep(uFogP.x,uFogP.y,vD)*uFogP.z); c*=mix(vec3(.50,.60,.80),vec3(1.),smoothstep(18.,120.,vD)); c=mix(c,horizon6(d),f); gl_FragColor=vec4(c,1.);` + END, { fog: false });
  const o = new THREE.Mesh(g, m); o.name = 'ch6_clouds'; o.frustumCulled = false; o.renderOrder = -50; return o;
}
/** 木屋烟囱里冒出来的烟：十几团软圆片，越飘越大越淡 */
export function smokeMesh(U: Uni, at: THREE.Vector3) {
  const n = 14, g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute('position', q.getAttribute('position')); g.setAttribute('uv', q.getAttribute('uv')); g.instanceCount = n; g.setAttribute('aP', new THREE.InstancedBufferAttribute(Float32Array.from({ length: n }, (_, i) => i / n), 1));
  const m = plain(U, `attribute float aP; uniform float uT; varying vec2 vQ; varying float vA,vD; varying vec3 vW; void main(){ float k=fract(uT*.055+aP); vQ=uv*2.-1.; vA=smoothstep(0.,.10,k)*pow(1.-k,1.6); vec3 c=(modelMatrix*vec4(k*k*2.6+sin(k*7.+aP*20.)*.22*k,k*5.4,-k*k*1.7+cos(k*6.+aP*9.)*.2*k,1.)).xyz; vec4 v=viewMatrix*vec4(c,1.); v.xy+=position.xy*(.45+k*2.7); vW=c; vD=-v.z; gl_Position=projectionMatrix*v; }`, `varying vec2 vQ; varying float vA,vD; varying vec3 vW; void main(){ float r=length(vQ); float n=texture(tN,vQ*.13+vW.xy*.05+uT*.01).r; float a=smoothstep(1.,.15,r+(n-.5)*.9)*vA*.42; vec3 c=mix(uCShade,uCloud,.55+.35*vQ.x*-1.)*.98; gl_FragColor=vec4(fog6(c,vW,vD),a);` + END, { transparent: true, depthWrite: false, fog: false });
  const o = new THREE.Mesh(g, m); o.position.copy(at); o.name = 'ch6_smoke'; o.frustumCulled = false; o.renderOrder = 6; return o;
}
/** 会发光的雪山水。flow = 1 顺着本地 z 流（水渠），0 = 一池水，2 = 往下落 */
export function waterMat(U: Uni, flow: 0 | 1 | 2) {
  return plain(U, `varying vec3 vP,vW,vN; varying float vD; void main(){ vP=position; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vec4 q=viewMatrix*w; vD=-q.z; gl_Position=projectionMatrix*q; }`, /* glsl */`
varying vec3 vP,vW,vN; varying float vD; uniform float uFlow;
void main(){ vec3 p=vW-uO,V=normalize(cameraPosition-vW); vec2 a,b; if(uFlow>.5){ a=vec2(vP.x*1.4+vP.y,vP.z*.32-uT*.62); b=vec2(vP.x*2.3-vP.y,vP.z*.71-uT*1.05); } else { a=p.xz*.11+uT*.016; b=p.zx*.23-uT*.021; }
  vec3 x=texture(tN,a).rgb,y=texture(tN,b).rgb; vec2 n=(x.xy-.5)+(y.yz-.5); vec3 N=normalize(vN+vec3(n.x,0.,n.y)*(uFlow>.5?.75:.42)); float nv=clamp(dot(N,V),.04,1.),fr=.03+.97*pow(1.-nv,5.); vec3 R=reflect(-V,N); float night=uStar;
  float k=uFlow>.5?1.:smoothstep(1.02,.35,length(vP.xy)/12.5); vec3 deep=mix(vec3(.10,.46,.60),vec3(.015,.16,.34),k)*(uHi*1.5+uSunC*.55); vec3 sky=mix(uHor,uZen,clamp(R.y*1.3,0.,1.)); vec3 c=mix(deep,sky,fr*.85); c+=uSunC*pow(max(dot(R,uSun),0.),180.)*3.;
  float cr=uFlow>.5?smoothstep(.60,.80,x.x*.6+y.y*.55):pow(clamp(1.-abs(texture(tN,p.xz*.075+x.xy*.10+uT*.012).r-texture(tN,p.zx*.068-y.xy*.10-uT*.010).g)*1.35,0.,1.),9.)*.9; c+=mix(vec3(.10,.42,.55),vec3(.70,.88,1.),cr)*(uFlow>.5?.30:.09)*(uHi+uSunC*.4)*2.; c+=vec3(.04,.42,.62)*night*(uFlow>.5?.70:.34)*(.55+.9*cr); if(uFlow>.5) c+=vec3(.5,.7,.85)*smoothstep(.55,.9,cr)*.35*(uHi+uSunC*.5);
  if(uFlow<.5){ vec3 lp[6]; lp[0]=vec3(-9.6,2.95,-88.); lp[1]=vec3(-11.6,2.95,-95.4); lp[2]=vec3(-6.6,2.95,-102.2); lp[3]=vec3(6.9,2.95,-102.); lp[4]=vec3(11.7,2.95,-94.8); lp[5]=vec3(9.4,2.95,-87.6); vec3 rr=reflect(-V,normalize(vN+vec3(n.x,0.,n.y)*.16));
    for(int i=0;i<6;i++){ vec3 l=normalize(lp[i]-p); vec2 a2=normalize(rr.xz+1e-5),b2=normalize(l.xz+1e-5); float az=pow(max(dot(a2,b2),0.),900.),el=exp(-abs(rr.y-l.y)*9.); c+=vec3(1.,.50,.16)*uLampC.r*az*el*.85; }
    float fz=smoothstep(-90.,-103.,p.z)*smoothstep(9.,5.,abs(p.x+n.x*3.)); c+=(uHi*1.2+uSunC*.4+night*vec3(.03,.12,.22))*fz*(.30+.35*x.z); { /* 极光映在水里：一道道竖着拉长的绿和紫，被水纹扰碎 */ vec3 q=reflect(-V,normalize(vN+vec3(n.x,0.,n.y)*.22)); float az=atan(q.x,-q.z),up=clamp(q.y,0.,1.),s1=texture(tN,vec2(az*.42+uAurP.z*.0016,.31)).r,s2=texture(tN,vec2(az*2.6-uAurP.z*.004,.77)).g,cu=smoothstep(.38,.72,s1)*(.35+.95*smoothstep(.25,.75,s2)),rv=smoothstep(uAurP.y*1.25+.10,uAurP.y*1.25-.35,up); c+=uAur*uAurP.x*rv*cu*mix(vec3(.05,.62,.36),vec3(.46,.16,.52),smoothstep(.22,.70,up)*(.35+.65*uAurP.w))*(.16+.9*fr); } float e=length(vP.xy)/12.5; c*=mix(1.12,.50,smoothstep(.15,.92,e)); float ed=smoothstep(.86,.99,e+(x.z-.5)*.12); c=mix(c,vec3(.45,.80,.92)*(uHi*1.5+uSunC*.5+uLampC*.02),ed*.65); }
  gl_FragColor=vec4(fog6(c,vW,vD),1.);` + END, { fog: false }, { uFlow: { value: flow } });
}
/** 贴在雪面上的压痕（正片叠底）：远了慢慢淡掉，不压过雾 */
export function decalMat(U: Uni, map: THREE.Texture) {
  // 压痕有深浅：迎着太阳的那面坑壁亮一点，背着的暗一点。混合方式是“乘两倍”，0.5 不变
  return plain(U, `uniform vec3 uSun; varying vec2 vQ,vS; varying float vD,vF; void main(){ vQ=uv; vF=clamp(length(instanceMatrix[1].xyz),0.,1.); vec2 s=normalize(uSun.xz); vec3 a=instanceMatrix[0].xyz,b=instanceMatrix[2].xyz; vS=vec2(dot(a.xz,s)/dot(a,a),-dot(b.xz,s)/dot(b,b))*.022; vec4 q=viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.); vD=-q.z; gl_Position=projectionMatrix*q; vec4 e=projectionMatrix*(q+vec4(0.,0.,.06,0.)); gl_Position.z=e.z/e.w*gl_Position.w; }`, `varying vec2 vQ,vS; varying float vD,vF; uniform sampler2D uM; void main(){ float k=vF*(1.-smoothstep(min(uFogP.x*.35,18.),min(uFogP.y*.5,52.),vD)); float d=(texture(uM,vQ-vS).r-texture(uM,vQ+vS).r)*(1.-smoothstep(9.,20.,vD))*clamp(uSunC.r*1.3,.25,1.); vec3 c=mix(vec3(1.),texture(uM,vQ).rgb,k)*(1.+d*k*vec3(.62,.56,.46)); gl_FragColor=vec4(clamp(c,0.,2.)*.5,1.); }`, { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.SrcColorFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, fog: false }, { uM: { value: map } });
}
/** 可以四方连续的软噪声（R、G、B 三张不一样的），云、极光、水、远山都用它 */
export function noiseTex() {
  const n = 256, D = new Uint8Array(n * n * 4), g: Float32Array[] = []; let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let c = 0; c < 3; c++) { const o = new Float32Array(n * n); let amp = 1, sum = 0; for (let f = 4; f <= 64; f *= 2) { const L = Float32Array.from({ length: f * f }, rnd), at = (x: number, y: number) => L[(y % f) * f + (x % f)]; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u0 = (x / n) * f, v0 = (y / n) * f, i = Math.floor(u0), j = Math.floor(v0), a = u0 - i, b = v0 - j, p = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b); o[y * n + x] += amp * ((at(i, j) * (1 - p) + at(i + 1, j) * p) * (1 - q) + (at(i, j + 1) * (1 - p) + at(i + 1, j + 1) * p) * q); } sum += amp; amp *= 0.52; } for (let i = 0; i < o.length; i++) o[i] = 0.5 + (o[i] / sum - 0.5) * 1.75; g.push(o); }
  for (let i = 0; i < n * n; i++) { for (let c = 0; c < 3; c++) D[i * 4 + c] = Math.max(0, Math.min(255, g[c][i] * 255)); D[i * 4 + 3] = 255; }
  const t = new THREE.DataTexture(D, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
