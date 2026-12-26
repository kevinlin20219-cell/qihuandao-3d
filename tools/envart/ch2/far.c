// 远山和积云的离线画法（far.py 编译调用）
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define F float
static inline unsigned hs(int a,int b,int c){ unsigned h=(unsigned)a*374761393u+(unsigned)b*668265263u+(unsigned)c*1274126177u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static inline F rn(int a,int b,int c){ return (hs(a,b,c)&0xffffff)/(F)0x1000000; }
static inline F cl(F x,F a,F b){ return x<a?a:x>b?b:x; } static inline F ss(F a,F b,F x){ F t=cl((x-a)/(b-a),0,1); return t*t*(3-2*t); }
static F n3(F x,F y,F z){ int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z); F u=x-i,v=y-j,w=z-k; u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w); F o=0; for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)o+=rn(i+a+(k+c)*57,j+b,7)*(a?u:1-u)*(b?v:1-v)*(c?w:1-w); return o; }
/* 水流侵蚀：让山坡长出真正的山脊和沟 */
void erode(F*h,int n,int drops,unsigned seed){ unsigned s=seed;
  #define RND ((s=s*1664525u+1013904223u)>>8)/(F)0x1000000
  for(int d=0;d<drops;d++){ F x=RND*(n-3)+1,y=RND*(n-3)+1,dx=0,dy=0,v=1,w=1,sed=0; for(int t=0;t<70;t++){ int i=(int)x,j=(int)y; F u=x-i,q=y-j; F*p=h+j*n+i; F gx=(p[1]-p[0])*(1-q)+(p[n+1]-p[n])*q,gy=(p[n]-p[0])*(1-u)+(p[n+1]-p[1])*u,h0=(p[0]*(1-u)+p[1]*u)*(1-q)+(p[n]*(1-u)+p[n+1]*u)*q; dx=dx*.08f-gx*.92f; dy=dy*.08f-gy*.92f; F l=sqrtf(dx*dx+dy*dy); if(l<1e-6f) break; dx/=l;dy/=l; F nx=x+dx,ny=y+dy; if(nx<1||ny<1||nx>=n-2||ny>=n-2) break; int a=(int)nx,b=(int)ny; F e=nx-a,f=ny-b; F*r=h+b*n+a; F h1=(r[0]*(1-e)+r[1]*e)*(1-f)+(r[n]*(1-e)+r[n+1]*e)*f,dh=h1-h0; F cap=fmaxf(-dh,.004f)*v*w*6.f; if(sed>cap||dh>0){ F am=dh>0?fminf(dh,sed):(sed-cap)*.3f; sed-=am; p[0]+=am*(1-u)*(1-q);p[1]+=am*u*(1-q);p[n]+=am*(1-u)*q;p[n+1]+=am*u*q; } else { F am=fminf((cap-sed)*.28f,-dh); for(int A=-1;A<=2;A++)for(int B=-1;B<=2;B++){ int I=i+B,J=j+A; if(I<0||J<0||I>=n||J>=n) continue; F rr=hypotf(I-x,J-y),k=rr<2?2-rr:0; h[J*n+I]-=am*k/9.5f; } sed+=am; } v=sqrtf(fmaxf(0,v*v-dh*3.f)); w*=.985f; x=nx;y=ny; } } }
static F smp(const F*h,int n,F x,F y){ x=cl(x,0,n-1.01f);y=cl(y,0,n-1.01f); int i=(int)x,j=(int)y; F u=x-i,v=y-j; const F*p=h+j*n+i; return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[n]*(1-u)+p[n+1]*u)*v; }
/* 从山谷中间往四周看一圈：每个像素走光线，出 命中距离、法线、高度、影子 */
void pano(const F*h,int n,F span,F ex,F ey,F ez,F e0,F e1,const F*L,int W,int H,F r0,F*o){
  #pragma omp parallel for schedule(dynamic,8)
  for(int i=0;i<W;i++){ F az=(i+.5f)/W*6.2831853f,ca=cosf(az),sa=sinf(az); F c=n/span,t=r0; for(int j=H-1;j>=0;j--){ F el=e1+(e0-e1)*(j+.5f)/H,te=tanf(el); F*q=o+(j*W+i)*8; q[0]=-1; while(t<span*.49f){ F y=ey+te*t; F g=smp(h,n,(ex+ca*t+span*.5f)*c,(ez+sa*t+span*.5f)*c); if(g>=y) break; t+=fmaxf(.5f,fminf(6.f,(y-g)*.35f)); } if(t>=span*.49f) continue; F x=ex+ca*t,z=ez+sa*t,y=ey+te*t,d=1.4f+t*.0025f; F gx=(smp(h,n,(x+d+span*.5f)*c,(z+span*.5f)*c)-smp(h,n,(x-d+span*.5f)*c,(z+span*.5f)*c))/(2*d),gz=(smp(h,n,(x+span*.5f)*c,(z+d+span*.5f)*c)-smp(h,n,(x+span*.5f)*c,(z-d+span*.5f)*c))/(2*d); F l=1/sqrtf(gx*gx+gz*gz+1); q[0]=t;q[1]=-gx*l;q[2]=l;q[3]=-gz*l;q[4]=y;q[6]=x;q[7]=z; F sh=1; for(int k=1;k<60;k++){ F s=k*4.f; F yy=y+1.f+L[1]*s,g=smp(h,n,(x+L[0]*s+span*.5f)*c,(z+L[2]*s+span*.5f)*c); F m=ss(-2.f,3.f,yy-g); if(m<sh) sh=m; if(sh<.01f) break; } q[5]=sh; } } }
/* 积云：一团团球 + 噪声鼓包，走体积，自己给自己投影。bl = 球（方向单位：经度圈 0..W，仰角像素），直接在贴图平面里做带厚度的团 */
static F dens(const F*b,int m,F x,F y,F z,F base){ F d=1e9; for(int k=0;k<m;k++){ const F*q=b+k*4; F dx=x-q[0],dy=y-q[1],dz=z-q[2]; F r=sqrtf(dx*dx+dy*dy+dz*dz)-q[3]; F h=fmaxf(14.f-fabsf(d-r),0)/14.f; d=fminf(d,r)-h*h*14.f*.25f; } if(d>30) return d; F a=0,g=1,X=x*.030f,Y=y*.030f,Z=z*.030f; for(int o=0;o<4;o++){ F q=n3(X+o*9,Y,Z)*2-1; a+=g*(q*q*1.5f-.25f); g*=.50f; F X2=(.80f*X+.60f*Y)*2.05f,Y2=(-.48f*X+.64f*Y+.60f*Z)*2.05f; Z=(.36f*X-.48f*Y+.80f*Z)*2.05f; X=X2; Y=Y2; } d+=(-a)*15.f+3.f; F fl=(y-base)*1.f; d=fmaxf(d,fl*.55f+(n3(x*.03f,3,z*.03f)-.5f)*14.f); return d; }
void cloud(const F*b,int m,F base,int x0,int x1,int y0,int y1,F R,const F*L,F*o){ int W=x1-x0;
  #pragma omp parallel for schedule(dynamic,2)
  for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){ F*q=o+((j-y0)*W+i-x0)*2; F T=1,C=0; F z=-R; for(int s=0;s<120&&z<R&&T>.01f;s++){ F d=dens(b,m,i+.5f,j+.5f,z,base); if(d>3){ z+=d*.7f; continue; } F a=ss(3.f,-5.f,d); F st=3.2f; F al=1-expf(-a*st*.34f); if(al>.002f){ F od=0; for(int k=1;k<7;k++){ F t=k*k*1.7f; F e=dens(b,m,i+.5f+L[0]*t,j+.5f+L[1]*t,z+L[2]*t,base); od+=ss(4.f,-8.f,e)*(2*k-1)*1.7f; } F li=expf(-od*.075f)*.66f+.34f*expf(-od*.016f); F hh=ss(0,1,(base-(j+.5f))/(R*1.1f)); li=li*(.72f+.28f*hh)+.10f*hh; C+=T*al*li; T*=1-al; } z+=st; } q[0]=T<.999f?C/(1-T):0; q[1]=1-T; } }
