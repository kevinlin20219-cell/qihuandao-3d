// 造型核心：把一串「形状 + 混合方式」算成网格上的距离值，再给顶点贴合与法线。gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sdf.c -o sdf.so -lm
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define NP 96
typedef struct { int type, comb, mir, n; float k; float T[12]; float a[NP]; } Op;
enum { ELL=0, CONE=1, BOX=2, CYL=3, TORUS=4, PLANE=5, LOFT=6, POLY=7, EXTR=8, FOLD=20, PUSH=30, POP=31, OFFS=32, SHELL=33 };
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float smn(float a,float b,float k){ if(k<=1e-6f) return mn(a,b); float h=mx(k-fabsf(a-b),0.f)/k; return mn(a,b)-h*h*k*.25f; }
static inline float smx(float a,float b,float k){ return -smn(-a,-b,k); }
static float rcone(const float*p,const float*a,const float*b,float r1,float r2){
  float ba[3],pa[3]; for(int i=0;i<3;i++){ba[i]=b[i]-a[i];pa[i]=p[i]-a[i];}
  float l2=ba[0]*ba[0]+ba[1]*ba[1]+ba[2]*ba[2]+1e-12f, rr=r1-r2,a2=l2-rr*rr,il2=1.f/l2;
  float y=pa[0]*ba[0]+pa[1]*ba[1]+pa[2]*ba[2],z=y-l2; float v[3],x2=0; for(int i=0;i<3;i++){v[i]=pa[i]*l2-ba[i]*y;x2+=v[i]*v[i];}
  if(a2<=0){ float d1=0,d2=0; for(int i=0;i<3;i++){float q=p[i]-b[i];d1+=pa[i]*pa[i];d2+=q*q;} return mn(sqrtf(d1)-r1,sqrtf(d2)-r2);}
  float y2=y*y*l2,z2=z*z*l2,k=(rr>0?1:rr<0?-1:0)*rr*rr*x2;
  if((z>0?1:-1)*a2*z2>k) return sqrtf(x2+z2)*il2-r2; if((y>0?1:-1)*a2*y2<k) return sqrtf(x2+y2)*il2-r1;
  return (sqrtf(x2*a2*il2)+y*rr)*il2-r1; }
static float poly2(const float*v,int n,float x,float y){ // 多边形二维距离（负=里面）
  float d=1e9f; float s=1; for(int i=0,j=n-1;i<n;j=i,i++){ float ex=v[2*j]-v[2*i],ey=v[2*j+1]-v[2*i+1],wx=x-v[2*i],wy=y-v[2*i+1]; float t=cl((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12f),0,1); float bx=wx-ex*t,by=wy-ey*t; d=mn(d,bx*bx+by*by);
    int c1=y>=v[2*i+1],c2=y<v[2*j+1],c3=ex*wy>ey*wx; if((c1&&c2&&c3)||(!c1&&!c2&&!c3)) s=-s; } return s*sqrtf(d); }
static float h31(int x,int y,int z){ unsigned h=x*374761393u+y*668265263u+z*2147483647u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffffff)/16777216.f; }
static float vnoise(float x,float y,float z){ int ix=floorf(x),iy=floorf(y),iz=floorf(z); float fx=x-ix,fy=y-iy,fz=z-iz; fx=fx*fx*fx*(fx*(fx*6-15)+10);fy=fy*fy*fy*(fy*(fy*6-15)+10);fz=fz*fz*fz*(fz*(fz*6-15)+10);
  float r=0; for(int c=0;c<8;c++){int a=c&1,b=(c>>1)&1,d=c>>2; r+=h31(ix+a,iy+b,iz+d)*(a?fx:1-fx)*(b?fy:1-fy)*(d?fz:1-fz);} return r; }
static float prim(const Op*o,const float*P){
  float q[3]={P[0],P[1],P[2]}; if(o->mir) q[0]=fabsf(q[0]); const float*T=o->T,*a=o->a; float p[3]; for(int i=0;i<3;i++) p[i]=T[4*i]*q[0]+T[4*i+1]*q[1]+T[4*i+2]*q[2]+T[4*i+3];
  switch(o->type){
  case ELL:{ float k0=0,k1=0; for(int i=0;i<3;i++){float u=p[i]/a[i];k0+=u*u;u/=a[i];k1+=u*u;} k0=sqrtf(k0);k1=sqrtf(k1); if(k1<1e-6f) return -mn(a[0],mn(a[1],a[2])); return k0*(k0-1)/k1; }
  case CONE: return rcone(p,a,a+3,a[6],a[7]);
  case BOX:{ float s=0,m=-1e9f; for(int i=0;i<3;i++){float d=fabsf(p[i])-a[i]+a[3]; m=mx(m,d); d=mx(d,0); s+=d*d;} return sqrtf(s)+mn(m,0)-a[3]; }
  case CYL:{ float dx=sqrtf(p[0]*p[0]+p[2]*p[2])-a[0]+a[2],dy=fabsf(p[1])-a[1]+a[2]; float x=mx(dx,0),y=mx(dy,0); return mn(mx(dx,dy),0)+sqrtf(x*x+y*y)-a[2]; }
  case TORUS:{ float x=sqrtf(p[0]*p[0]+p[2]*p[2])-a[0],y=p[1]/a[2]; float l=sqrtf(x*x+y*y); return (l-a[1])*mn(1,a[2]); }
  case PLANE: return p[0]*a[0]+p[1]*a[1]+p[2]*a[2]-a[3];
  case LOFT:{ int n=o->n; float y=p[1]; const float*s=a+1; float t=0; int i=0; float yc=cl(y,s[0],s[(n-1)*6]); while(i<n-2&&yc>s[(i+1)*6]) i++; const float*A=s+i*6,*B=A+6; t=(yc-A[0])/(B[0]-A[0]+1e-9f);
      float v[5]; for(int c=0;c<5;c++){ float y0=A[1+c],y1=B[1+c],h=B[0]-A[0]; float m0=i>0?(y1-(A-6)[1+c])/(B[0]-(A-6)[0]):(y1-y0)/h, m1=i<n-2?((B+6)[1+c]-y0)/((B+6)[0]-A[0]):(y1-y0)/h; float t2=t*t,t3=t2*t; v[c]=(2*t3-3*t2+1)*y0+(t3-2*t2+t)*h*m0+(-2*t3+3*t2)*y1+(t3-t2)*h*m1; }
      float rx=mx(v[2],1e-4f),rz=mx(v[3],1e-4f),e=v[4]; float ux=fabsf(p[0]-v[0])/rx,uz=fabsf(p[2]-v[1])/rz; float L; if(e<2.02f&&e>1.98f) L=sqrtf(ux*ux+uz*uz); else L=powf(powf(ux+1e-6f,e)+powf(uz+1e-6f,e),1.f/e);
      float gx=ux/rx,gz=uz/rz,g=sqrtf(gx*gx+gz*gz)/mx(sqrtf(ux*ux+uz*uz),1e-5f); float d=L>1e-4f?(L-1)/mx(g,1e-3f):-mn(rx,rz); float r=a[0]; float cap=mx(s[0]-y,y-s[(n-1)*6]); return smx(d,cap,r); }
  case POLY:{ float d=1e9f; for(int i=0;i+1<o->n;i++) d=smn(d,rcone(p,a+4*i,a+4*i+4,a[4*i+3],a[4*i+7]),0); return d; }
  case EXTR:{ float d=poly2(a+2,o->n,p[0],p[1])+a[1],w=fabsf(p[2])-a[0]+a[1]; float x=mx(d,0),y=mx(w,0); return mn(mx(d,w),0)+sqrtf(x*x+y*y)-a[1]; }
  } return 1e9f; }
static float ev(const Op*o,int n,const float*P){ float st[16],stk; int s=0; st[0]=1e3f; (void)stk;
  for(int i=0;i<n;i++,o++){ switch(o->type){
    case PUSH: st[++s]=1e3f; break;
    case POP:{ float d=st[s--]; st[s]=o->comb==0?smn(st[s],d,o->k):o->comb==1?smx(st[s],-d,o->k):smx(st[s],d,o->k); } break;
    case OFFS: st[s]-=o->a[0]; break; case SHELL: st[s]=fabsf(st[s])-o->a[0]; break;
    case FOLD:{ if(st[s]>.05f) break; const float*a=o->a,*T=o->T; float q[3]={P[0],P[1],P[2]}; if(o->mir) q[0]=fabsf(q[0]); float dx=(q[0]-a[1])/a[4],dy=(q[1]-a[2])/a[5],dz=(q[2]-a[3])/a[6]; float r=dx*dx+dy*dy+dz*dz; if(r>=1) break; float m=(1-r)*(1-r); float p[3]; for(int c=0;c<3;c++) p[c]=T[4*c]*q[0]+T[4*c+1]*q[1]+T[4*c+2]*q[2]+T[4*c+3];
        float w=vnoise(p[0]*.7f+9,p[1]*.7f,p[2]*.7f)*1.6f; float v=vnoise(p[0]+w,p[1]+w*.6f,p[2]-w)*2-1; v=1-fabsf(v)*1.7f; st[s]-=a[0]*m*v; } break;
    default:{ float d=prim(o,P); st[s]=o->comb==0?smn(st[s],d,o->k):o->comb==1?smx(st[s],-d,o->k):smx(st[s],d,o->k); } } } return st[0]; }
void sdf_pts(const Op*o,int n,const float*P,long m,float*out){
  #pragma omp parallel for schedule(static,4096)
  for(long i=0;i<m;i++) out[i]=ev(o,n,P+3*i); }
void sdf_grid(const Op*o,int n,const float*o0,float h,const int*N,float*out){ int B=6; int bx=(N[0]+B-1)/B,by=(N[1]+B-1)/B,bz=(N[2]+B-1)/B; float R=h*B*.5f*1.7321f*2.2f+.004f;
  #pragma omp parallel for collapse(2) schedule(dynamic)
  for(int X=0;X<bx;X++)for(int Y=0;Y<by;Y++)for(int Z=0;Z<bz;Z++){ float c[3]={o0[0]+h*(X*B+B*.5f),o0[1]+h*(Y*B+B*.5f),o0[2]+h*(Z*B+B*.5f)}; float d=ev(o,n,c); int skip=fabsf(d)>R;
    for(int x=X*B;x<N[0]&&x<X*B+B;x++)for(int y=Y*B;y<N[1]&&y<Y*B+B;y++)for(int z=Z*B;z<N[2]&&z<Z*B+B;z++){ float p[3]={o0[0]+h*x,o0[1]+h*y,o0[2]+h*z}; out[((long)x*N[1]+y)*N[2]+z]=skip?d:ev(o,n,p);} } }
void sdf_fit(const Op*o,int n,float*P,float*G,long m,int it){ const float e=.0006f;
  #pragma omp parallel for schedule(static,1024)
  for(long i=0;i<m;i++){ float*p=P+3*i,g[3]; for(int t=0;t<=it;t++){ float q[3]={p[0],p[1],p[2]}; for(int c=0;c<3;c++){ q[c]=p[c]+e; float a=ev(o,n,q); q[c]=p[c]-e; g[c]=(a-ev(o,n,q))/(2*e); q[c]=p[c]; } float l=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9f; if(t<it){ float d=cl(ev(o,n,p)/mx(l,.35f),-.003f,.003f); for(int c=0;c<3;c++) p[c]-=d*g[c]/l; } else for(int c=0;c<3;c++) G[3*i+c]=g[c]/l; } } }
// ---- 贴图光栅化：每个像素记下三角形和重心坐标 ----
void raster(const float*uv,const int*F,long nf,int S,int*tri,float*bc){ for(long i=0;i<(long)S*S;i++) tri[i]=-1;
  for(int pass=0;pass<2;pass++) for(long f=0;f<nf;f++){ float x[3],y[3]; for(int c=0;c<3;c++){x[c]=uv[2*F[3*f+c]]*S-.5f;y[c]=uv[2*F[3*f+c]+1]*S-.5f;} float A=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(A)<1e-9f) continue; float pad=pass?1.5f:0;
    int x0=mx(0,floorf(mn(x[0],mn(x[1],x[2]))-pad)),x1=mn(S-1,ceilf(mx(x[0],mx(x[1],x[2]))+pad)),y0=mx(0,floorf(mn(y[0],mn(y[1],y[2]))-pad)),y1=mn(S-1,ceilf(mx(y[0],mx(y[1],y[2]))+pad));
    for(int Y=y0;Y<=y1;Y++)for(int X=x0;X<=x1;X++){ long i=(long)Y*S+X; if(tri[i]>=0) continue; float b1=((X-x[0])*(y[2]-y[0])-(x[2]-x[0])*(Y-y[0]))/A,b2=((x[1]-x[0])*(Y-y[0])-(X-x[0])*(y[1]-y[0]))/A,b0=1-b1-b2; float m=mn(b0,mn(b1,b2)); if(!pass){ if(m<-1e-5f) continue; } else { float e=0; for(int c=0;c<3;c++){int d=(c+1)%3; float l=hypotf(x[d]-x[c],y[d]-y[c]); e=mx(e,l);} float ds=-m*fabsf(A)/mx(e,1e-6f); if(ds>pad) continue; float s; b0=mx(b0,0);b1=mx(b1,0);b2=mx(b2,0);s=b0+b1+b2;b0/=s;b1/=s;b2/=s; } tri[i]=f; bc[3*i]=b0;bc[3*i+1]=b1;bc[3*i+2]=b2; } } }
void noise3(const float*P,long m,float f,float*out){
  #pragma omp parallel for
  for(long i=0;i<m;i++) out[i]=vnoise(P[3*i]*f+50,P[3*i+1]*f+50,P[3*i+2]*f+50); }
// 平行投影带深度：xy 为像素坐标，z 越大越靠前。keep[f]=0 的三角形跳过。near=1 取最前，0 取最后
void rasterz(const float*xy,const float*z,const int*F,const unsigned char*keep,long nf,int W,int H,int near,int*tri,float*bc,float*zb){ for(long i=0;i<(long)W*H;i++){tri[i]=-1;zb[i]=near?-1e9f:1e9f;}
  for(long f=0;f<nf;f++){ if(!keep[f]) continue; float x[3],y[3],q[3]; for(int c=0;c<3;c++){int v=F[3*f+c];x[c]=xy[2*v]-.5f;y[c]=xy[2*v+1]-.5f;q[c]=z[v];} float A=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(A)<1e-9f) continue;
    int x0=mx(0,floorf(mn(x[0],mn(x[1],x[2])))),x1=mn(W-1,ceilf(mx(x[0],mx(x[1],x[2])))),y0=mx(0,floorf(mn(y[0],mn(y[1],y[2])))),y1=mn(H-1,ceilf(mx(y[0],mx(y[1],y[2]))));
    for(int Y=y0;Y<=y1;Y++)for(int X=x0;X<=x1;X++){ float b1=((X-x[0])*(y[2]-y[0])-(x[2]-x[0])*(Y-y[0]))/A,b2=((x[1]-x[0])*(Y-y[0])-(X-x[0])*(y[1]-y[0]))/A,b0=1-b1-b2; if(mn(b0,mn(b1,b2))<-1e-4f) continue; float d=b0*q[0]+b1*q[1]+b2*q[2]; long i=(long)Y*W+X; if(near?d>zb[i]:d<zb[i]){zb[i]=d;tri[i]=f;bc[3*i]=b0;bc[3*i+1]=b1;bc[3*i+2]=b2;} } } }
