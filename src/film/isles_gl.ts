// 主界面的动态画面（WebGL2）：山谷底图、七座岛、花瓣光点鸟群，一块画布画完。在 Worker 里跑，游戏在后台加载时也不卡；Worker 用不了就在页面里跑（isles_live.ts）。
// 每张图配一张灰度遮罩，上下叠四格。底图：云 / 水 / 草 / 空；岛：摆动 / 水流 / 灯火 / 水车前面的东西。做法见 tools/film/README.md
export interface Lay { w: number; h: number; dpr: number; bg: number[]; isles: { x: number; y: number; w: number; h: number }[]; path: number[] }
export interface Pics { bg: ImageBitmap; bgm: ImageBitmap; isles: ImageBitmap[]; masks: ImageBitmap[]; wheel: ImageBitmap; wm: number[] }
const HEAD = `#version 300 es
precision highp float; uniform float T; uniform vec2 V;
float h1(float n){ return fract(sin(n)*43758.5453); }
float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
`;
const QUAD = HEAD + `uniform vec4 R; out vec2 q; void main(){ vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1); q=c; vec2 p=(R.xy+c*R.zw)/V*2.-1.; gl_Position=vec4(p.x,-p.y,0,1); }`;
const BG = HEAD + `in vec2 q; out vec4 o; uniform sampler2D A,M; uniform vec2 P;
float m(vec2 u,float k){ return texture(M,vec2(u.x,(clamp(u.y,.004,.996)+k)*.25)).r; }
void main(){
  vec2 u=(q-.5)*.982+.5+P*mix(1.,.25,smoothstep(.75,.4,q.y)); float c=m(u,0.),w=m(u,1.),g=m(u,2.); vec2 d=vec2(0);
  float dp=clamp((u.y-.72)*3.6,.12,1.), wind=ns(vec2(u.x*3.2-T*.34,u.y*7.+T*.05)), gust=smoothstep(.42,.85,wind);
  d.x+=g*dp*(.0011+.0026*gust)*(sin(T*2.1+u.x*70.+u.y*40.)+.6*sin(T*3.7+u.x*171.));
  d+=w*vec2(ns(vec2(u.x*70.,u.y*210.-T*1.3))-.5,ns(vec2(u.x*60.+9.,u.y*190.+T*1.1))-.5)*vec2(.0035,.0030);
  float a=fract(T*.022),b=fract(a+.5); vec2 f=vec2(.062,.004)*c; vec3 s1=texture(A,u+d-f*(a-.5)).rgb,s2=texture(A,u+d-f*(b-.5)).rgb; vec3 col=mix(s1,s2,abs(a-.5)*2.);
  col*=1.+g*(gust-.35)*.30*dp;
  float sp=ns(vec2(u.x*260.,u.y*620.-T*1.6))*ns(vec2(u.x*190.+T*.9,u.y*480.)); col+=w*vec3(1.,.93,.78)*(pow(sp,5.)*2.6*(.4+.9*ns(vec2(u.x*14.+T*.12,u.y*30.)))+(ns(vec2(u.x*26.-T*.2,u.y*120.-T*.5))-.5)*.10);
  float sh=smoothstep(.50,.80,ns(vec2(u.x*2.1-T*.045,u.y*3.4))); col*=1.-.20*sh*smoothstep(.34,.48,u.y)*(1.-.4*g);
  vec2 r=(u-vec2(.93,-.16))*vec2(1.78,1.); float an=atan(r.x,r.y), rl=length(r); float ry=ns(vec2(an*15.+T*.07,1.))*ns(vec2(an*34.-T*.05,7.)); ry=smoothstep(.10,.72,ry); col+=vec3(1.,.80,.50)*ry*.155*smoothstep(1.85,.25,rl)*(1.-.75*g);
  o=vec4(col,1.); }`;
const ISLE = HEAD + `in vec2 q; out vec4 o; uniform sampler2D A,M,W; uniform float S,I; uniform vec2 C; uniform vec4 K; uniform float H; float LA,LM; // 贴图的清晰度级别在 main 开头一次算好。在 if 里让显卡自己算，图框边上会取错，冒出细线（云端软件渲染看不出来）
float m(vec2 u,float k){ return textureLod(M,vec2(u.x,(clamp(u.y,.004,.996)+k)*.25),LM).r; }
vec4 tx(vec2 u){ vec2 e=step(vec2(0),u)*step(u,vec2(1)); return textureLod(A,u,LA)*e.x*e.y; }
void main(){
  vec2 u=(q-.5)*1.24+.5; vec2 dx=dFdx(u),dy=dFdy(u); float px=max(dot(dx,dx),dot(dy,dy)); vec2 sa=vec2(textureSize(A,0)),sm=vec2(textureSize(M,0))*vec2(1.,.25); LA=clamp(.5*log2(px*max(sa.x*sa.x,sa.y*sa.y)+1e-9),0.,3.); LM=clamp(.5*log2(px*max(sm.x*sm.x,sm.y*sm.y)+1e-9),0.,3.); float ph=I*2.7; bool in_=u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.; vec4 c=vec4(0);
  if(in_){
    float sw=m(u,0.), wt=m(u,1.), gl=m(u,2.); float g=.55+.9*ns(vec2(u.x*2.4-T*.42+ph,u.y*1.7+T*.08));
    vec2 d=sw*g*vec2(sin(T*1.9+u.x*11.+u.y*8.+ph)+.55*sin(T*3.9+u.x*31.+u.y*17.),.45*cos(T*2.3+u.x*17.+ph))*.0052;
    c=tx(u-d);
    if(H>.5){ vec2 r=mat2(K.xy,K.zw)*(u-C); float L=length(r); if(L<2.02){ float a=-T*.42; vec2 z=mat2(cos(a),sin(a),-sin(a),cos(a))*r; mat2 B=inverse(mat2(K.xy,K.zw)); vec4 k=textureLod(W,B*z+C,LA); k*=1.-m(u,3.); c=c*(1.-k.a)+k; } }
    if(wt>.12){ float v=wt>.8?1.:wt>.45?.42:.0; float a=fract(T*(.55+.5*v)+.0),b=fract(a+.5); float l=.055*v; vec2 u1=u-vec2(0,l*(a-.5)),u2=u-vec2(0,l*(b-.5)); vec4 s1=m(u1,1.)>.3?tx(u1):c, s2=m(u2,1.)>.3?tx(u2):c; vec4 f=mix(s1,s2,abs(a-.5)*2.); float e=smoothstep(.12,.4,wt); c=mix(c,f,e*step(.01,v));
      float n=ns(vec2(u.x*(v>.9?95.:38.),u.y*(v>.9?9.:22.)-T*(v>.9?5.2:2.6*(v+.12)))); c.rgb+=c.a*e*(n-.5)*(v>.9?.34:.30); float sp=ns(vec2(u.x*150.,u.y*210.-T*1.5))*ns(vec2(u.x*120.+T,u.y*170.)); c.rgb+=c.a*e*(1.-step(.9,v))*pow(sp,5.)*2.6; }
    float fl=1.05+.13*sin(T*2.1+ns(u*26.+ph)*17.); c.rgb*=mix(1.,fl,gl*.8);
    float ha=textureLod(M,vec2(u.x,(clamp(u.y,.03,.97)+2.)*.25),4.).r; c.rgb+=vec3(1.,.72,.32)*ha*(.30+.16*sin(T*1.7+ph))*max(c.a,.35); c.a=max(c.a,min(1.,ha*.25));
  }
  vec3 col=c.rgb*(.95+.15*S);
  float a5=in_||true?textureLod(A,clamp(u+vec2(0,-.028),.0,1.),4.6).a:0.; vec2 ed=smoothstep(vec2(-.12),vec2(.06),u)*smoothstep(vec2(1.12),vec2(.94),u); a5*=ed.x*ed.y;
  float a6=textureLod(A,clamp(u,0.,1.),4.2).a*ed.x*ed.y; vec4 bk=mix(vec4(.17*.5,.10*.5,.05*.5,.5)*a5*.62,vec4(1.,.86,.48,.0)*a6*(.80+.12*sin(T*2.4)),S); float a2=textureLod(A,clamp(u,0.,1.),2.6).a*ed.x*ed.y; bk=mix(bk,vec4(1.,.88,.50,1.),S*smoothstep(.06,.34,a2)*.96);
  o=vec4(col,c.a)+bk*(1.-c.a); }`;
const DOT = HEAD + `layout(location=0) in vec4 a; uniform float D; out float k; out float f; void main(){ f=a.x>.58&&a.y<.5?mix(1.,.55,smoothstep(.5,.36,a.y)):1.; vec2 p=mix(a.xy,a.zw,fract(T*.55))*V; p=p/V*2.-1.; gl_Position=vec4(p.x,-p.y,0,1); k=pow(.5+.5*sin(float(gl_VertexID)*.16-T*2.6),3.); gl_PointSize=D*13.; }`;
const DOTF = HEAD + `in float k; in float f; out vec4 o; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=smoothstep(.50,.40,r), b=smoothstep(.72,.54,r), g=.30*smoothstep(1.,.3,r)*k; vec4 c=vec4(.36,.22,.08,1.)*b*.80; c=mix(c,vec4(mix(vec3(1.,.80,.36),vec3(1.,.95,.72),k),1.),a); o=c+vec4(1.,.80,.40,.0)*g*(1.-c.a); o*=f; }`;
const PT = HEAD + `uniform float D; out vec3 k; void main(){ float i=float(gl_VertexID),a=h1(i*1.31+2.),b=h1(i*2.17+5.),c=h1(i*3.73+9.); float pet=step(46.,i); // 前 46 个是光点，后面是花瓣
  float sp=mix(.006+.010*c,.020+.030*c,pet); vec2 p=vec2(fract(a+T*sp),pet>.5?fract(b+T*(.018+.022*a)):fract(b-T*(.004+.010*a))); p.x=p.x*1.1-.05; p.y=p.y*1.1-.05; p+=vec2(.016*sin(T*(.6+c)+i),.020*sin(T*(.5+a)+i*2.)); 
  gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0,1); float n=c*c; gl_PointSize=D*(pet>.5?9.+17.*n:7.+15.*n); k=vec3(pet,T*(.8+1.6*a)+i,(pet>.5?.92:.55+.45*sin(T*(1.+2.*b)+i))); }`;
const PTF = HEAD + `in vec3 k; out vec4 o; void main(){ vec2 p=gl_PointCoord*2.-1.; if(k.x<.5){ float r=length(p); o=vec4(1.,.84,.46,.0)*(smoothstep(.28,.0,r)+.34*smoothstep(1.,.0,r))*k.z; return; }
  float s=sin(k.y*.7),c=cos(k.y*.7); p=mat2(c,s,-s,c)*p; p.y/=.30+.62*abs(sin(k.y)); float r=length(p*vec2(1.,1.65)+vec2(0,.18*p.x*p.x)); float a=smoothstep(.92,.74,r)*smoothstep(-.02,.10,length(p-vec2(.92,0))-.14); vec3 col=mix(vec3(.98,.70,.80),vec3(1.,.93,.94),.5+.5*p.x*c); o=vec4(col*a,a)*k.z; }`;
const BIRD = HEAD + `uniform float D; out vec3 k; void main(){ float i=float(gl_VertexID),g=step(5.,i),n=i-g*5.; float cyc=fract(T/(36.+g*13.)+g*.47+.62); float di=g>.5?-1.:1.; vec2 b=vec2(1.12-1.3*cyc,.17+.11*g-.08*cyc+.010*sin(T*.6+g)); if(g>.5) b.x=1.-b.x; float side=mod(n,2.)<.5?1.:-1., row=ceil(n*.5); b+=vec2(row*.017*di+.004*h1(i),row*side*.013+.004*sin(T*.9+i*2.)); gl_Position=vec4(b.x*2.-1.,1.-b.y*2.,0,1); gl_PointSize=D*(25.-7.*g)*(.8+.45*h1(i+3.)); k=vec3(sin(T*(5.2+1.4*h1(i))+i*1.7),smoothstep(0.,.05,cyc)*smoothstep(1.,.95,cyc)*(1.-.25*g)*smoothstep(.36,.46,b.x),gl_PointSize); }`;
const BIRDF = HEAD + `in vec3 k; out vec4 o; void main(){ vec2 p=gl_PointCoord*2.-1.; float x=abs(p.x)/.92, w=.30*k.x; float y=-(.24+w)*sin(min(x,1.)*2.5)+.10*x; float th=mix(.085,.030,x); float e=3./k.z; float a=smoothstep(th+e,th-e*.2,abs(p.y-y))*smoothstep(1.02,.94,x); a=max(a,smoothstep(1.+e*4.,1.-e*2.,length((p-vec2(0,-.02))/vec2(.07,.15)))); a*=.74*k.y; o=vec4(vec3(.42,.376,.44)*.82*a,a); }`;

export class Scene {
  private gl: WebGL2RenderingContext; private pr: Record<string, { p: WebGLProgram; u: Record<string, WebGLUniformLocation | null> }> = {}; private tx: WebGLTexture[] = []; private vao: WebGLVertexArrayObject; private buf: WebGLBuffer; private n = 0; private L: Lay | null = null;
  private S = new Float32Array(8); private par = [0, 0]; sel = 1; hov = 0; aim = [0, 0]; scale = 1; private last = 0; private wm: number[];
  constructor(private cv: HTMLCanvasElement | OffscreenCanvas, P: Pics) {
    const gl = cv.getContext('webgl2', { alpha: false, antialias: false, depth: false, powerPreference: 'low-power' }) as WebGL2RenderingContext | null; if (!gl) throw new Error('没有 WebGL2'); this.gl = gl; this.wm = P.wm;
    const mk = (name: string, vs: string, fs: string) => { const p = gl.createProgram()!; for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]] as const) { const o = gl.createShader(t)!; gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(name + ' ' + gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(name + ' ' + gl.getProgramInfoLog(p)); const u: Record<string, WebGLUniformLocation | null> = {}; for (const k of ['T', 'V', 'R', 'A', 'M', 'W', 'P', 'S', 'I', 'C', 'K', 'H', 'D']) u[k] = gl.getUniformLocation(p, k); this.pr[name] = { p, u }; };
    mk('bg', QUAD, BG); mk('isle', QUAD, ISLE); mk('dot', DOT, DOTF); mk('pt', PT, PTF); mk('bird', BIRD, BIRDF);
    const tex = (b: ImageBitmap) => { const t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); b.close?.(); return t; };
    this.tx = [tex(P.bg), tex(P.bgm), tex(P.wheel), ...P.isles.map(tex), ...P.masks.map(tex)]; this.vao = gl.createVertexArray()!; this.buf = gl.createBuffer()!; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }
  lay(L: Lay) { this.L = L; const gl = this.gl, a = new Float32Array(Math.max(0, L.path.length - 2) * 2); for (let i = 0; i + 3 < L.path.length; i += 2) a.set(L.path.slice(i, i + 4), i * 2); this.n = a.length / 4; gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null); }
  draw(ms: number) {
    const L = this.L, gl = this.gl; if (!L) return; const T = ms / 1000, dt = Math.min(.1, T - this.last); this.last = T; const k = L.dpr * this.scale, W = Math.max(2, Math.round(L.w * k)), H = Math.max(2, Math.round(L.h * k)); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; } gl.viewport(0, 0, W, H);
    const use = (n: string) => { const q = this.pr[n]; gl.useProgram(q.p); gl.uniform1f(q.u.T, T % 3600); gl.uniform2f(q.u.V, L.w, L.h); gl.uniform1f(q.u.D, k); return q.u; }, bind = (i: number, t: WebGLTexture, u: WebGLUniformLocation | null) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(u, i); };
    for (let i = 0; i < 2; i++) this.par[i] += (this.aim[i] - this.par[i]) * Math.min(1, dt * 2.4);
    let u = use('bg'); bind(0, this.tx[0], u.A); bind(1, this.tx[1], u.M); gl.uniform4fv(u.R, L.bg); gl.uniform2f(u.P, this.par[0] * .0075, this.par[1] * .0045); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    use('bird'); gl.drawArrays(gl.POINTS, 0, 9);
    use('dot'); gl.bindVertexArray(this.vao); gl.drawArrays(gl.POINTS, 0, this.n); gl.bindVertexArray(null);
    for (const n of [7, 2, 5, 3, 4, 1, 6]) {
      const r = L.isles[n - 1], on = this.sel === n ? 1 : this.hov === n ? .45 : 0; this.S[n] += (on - this.S[n]) * Math.min(1, dt * 7); const s = this.S[n], z = (n === 7 ? .95 + .10 * s : 1 + .08 * s) * 1.24, y = r.y - Math.sin(T * 1.05 + n * .9) * r.h * .011 - 10 * s;
      u = use('isle'); bind(0, this.tx[2 + n], u.A); bind(1, this.tx[9 + n], u.M); bind(2, this.tx[2], u.W); gl.uniform4f(u.R, r.x - r.w * z / 2, y - r.h * z / 2, r.w * z, r.h * z); gl.uniform1f(u.S, this.S[n]); gl.uniform1f(u.I, n); gl.uniform1f(u.H, n === 6 ? 1 : 0); gl.uniform2f(u.C, this.wm[0], this.wm[1]); gl.uniform4f(u.K, this.wm[2], this.wm[3], this.wm[4], this.wm[5]); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    use('pt'); gl.drawArrays(gl.POINTS, 0, 46 + 40);
  }
  end() { this.gl.getExtension('WEBGL_lose_context')?.loseContext(); }
}
/** 自己转起来；太慢就降一点清晰度（最多降到 0.75），闲下来再升回去；一直很慢才报 slow，换回静态图 */
export function drive(sc: Scene, say: (m: string) => void, force: boolean) {
  let id = 0, off = false, n = 0, t0 = 0, first = true, hold = false, ok = 0, bad = 0; const f = (t: number) => { if (off) return; id = requestAnimationFrame(f); if (hold) { t0 = 0; return; } sc.draw(t); if (first) { first = false; say('ready'); }
    if (!t0) { t0 = t; n = 0; } else if (++n >= 40) { const a = (t - t0) / n; t0 = t; n = 0; if (force) return; if (a > 48) { ok = 0; if (sc.scale > .8) sc.scale = Math.max(.75, sc.scale - .13); else if (a > 140 && ++bad > 2) { off = true; say('slow'); } } else { bad = 0; if (a < 22 && sc.scale < 1 && ++ok > 1) { ok = 0; sc.scale = Math.min(1, sc.scale + .13); } } } };
  id = requestAnimationFrame(f); return { hold: (h: boolean) => { hold = h; }, stop: () => { off = true; cancelAnimationFrame(id); sc.end(); } };
}
