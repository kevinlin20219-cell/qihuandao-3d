// 体积云渲染：gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloud.c -o cloud.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define N 128
static __thread int J0_,J1_;static float *T0,*T1; // T0 大形(Perlin-Worley) T1 细节(Worley fbm)
static inline float fr(float x){return x-floorf(x);} static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float mx(float a,float b){return a>b?a:b;}
static unsigned hs(int x,int y,int z,int s){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u+s*1274126177u;h=(h^(h>>13))*1274126177u;h=(h^(h>>16))*2246822519u;return h^(h>>15);}
static float rf(int x,int y,int z,int s){return (hs(x,y,z,s)&0xffffff)/16777216.f;}
static float wor(float x,float y,float z,int p,int s){x*=p;y*=p;z*=p;int X=floorf(x),Y=floorf(y),Z=floorf(z);float d=9;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int a=(X+i+p)%p,b=(Y+j+p)%p,c=(Z+k+p)%p;float q=X+i+rf(a,b,c,s)-x,r=Y+j+rf(a,b,c,s+1)-y,t=Z+k+rf(a,b,c,s+2)-z;float e=q*q+r*r+t*t;if(e<d)d=e;}return 1-cl(sqrtf(d),0,1);}
static float gr(int x,int y,int z,int s,float a,float b,float c){unsigned h=hs(x,y,z,s)%12;float u=h<8?a:b,v=h<4?b:(h==9||h==11)?a:c;if(h==8||h==10)v=c;return((h&1)?-u:u)+((h&2)?-v:v);}
static float per(float x,float y,float z,int p,int s){x*=p;y*=p;z*=p;int X=floorf(x),Y=floorf(y),Z=floorf(z);x-=X;y-=Y;z-=Z;float u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
#define G(i,j,k) gr((X+i)%p,(Y+j)%p,(Z+k)%p,s,x-i,y-j,z-k)
 float a=G(0,0,0)+(G(1,0,0)-G(0,0,0))*u,b=G(0,1,0)+(G(1,1,0)-G(0,1,0))*u,c=G(0,0,1)+(G(1,0,1)-G(0,0,1))*u,d=G(0,1,1)+(G(1,1,1)-G(0,1,1))*u;a+=(b-a)*v;c+=(d-c)*v;return a+(c-a)*w;}
void init(){if(T0)return;T0=malloc(N*N*N*4);T1=malloc(N*N*N*4);
#pragma omp parallel for
 for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=i/(float)N,y=j/(float)N,z=k/(float)N;float p=0,a=.5;for(int o=0,f=4;o<4;o++,f*=2,a*=.5)p+=a*per(x,y,z,f,o);p=cl(p*.9+.5,0,1);float w=.625f*wor(x,y,z,4,10)+.25f*wor(x,y,z,8,20)+.125f*wor(x,y,z,16,30);T0[(k*N+j)*N+i]=cl(w+(p-.5f)*.9f*(1-w)*1.3f+p*.12f,0,1);T1[(k*N+j)*N+i]=.55f*wor(x,y,z,8,40)+.3f*wor(x,y,z,16,50)+.15f*wor(x,y,z,32,60);}}
static inline float tri(const float*T,float x,float y,float z){x=fr(x)*N;y=fr(y)*N;z=fr(z)*N;int X=x,Y=y,Z=z;float u=x-X,v=y-Y,w=z-Z;X&=N-1;Y&=N-1;Z&=N-1;int X1=(X+1)&(N-1),Y1=(Y+1)&(N-1),Z1=(Z+1)&(N-1);
#define A(i,j,k) T[((k)*N+(j))*N+(i)]
 float a=A(X,Y,Z)*(1-u)+A(X1,Y,Z)*u,b=A(X,Y1,Z)*(1-u)+A(X1,Y1,Z)*u,c=A(X,Y,Z1)*(1-u)+A(X1,Y,Z1)*u,d=A(X,Y1,Z1)*(1-u)+A(X1,Y1,Z1)*u;a=a*(1-v)+b*v;c=c*(1-v)+d*v;return a*(1-w)+c*w;}
// P: 0 z0,1 z1,2 尺度(米/周期),3 覆盖,4 密度(1/米),5 细节尺度,6 细节强度,7..9 太阳方向,10..12 太阳色,13..15 天顶环境,16..18 底部环境,19 t,20 风,21 雾色r,22 g,23 b,24 雾密度,25 模式(0云海 1积云),26 最远,27 步数,28 挖空半径,29,30 挖空中心
static inline float dens(const float*P,float x,float y,float z,int hi){float h=(z-P[0])/(P[1]-P[0]);if(h<0||h>1)return 0;float s=1/P[2];float wx=x+P[19]*P[20];
 float cov=P[3]+ (tri(T0,wx*s*.137f+.3f,y*s*.137f,.37f)-.55f)*(P[25]>.5f?1.5f:.7f);float hg=P[25]>.5f?cl(h*7,0,1)*cl((1-h)*1.6f,0,1):cl((1-h)*(1.3f+cov*.8f),0,1)*cl(h*9+.25f,0,1);
 float b=tri(T0,wx*s,y*s,z*s*1.25f);float d=b-(1-cov*hg); if(d<=0)return 0; 
 if(hi){float ds=1/P[5];float e=tri(T1,wx*ds,y*ds,z*ds);float e2=tri(T1,wx*ds*3.1f,y*ds*3.1f,z*ds*3.1f);d-=P[6]*(1-(.7f*e+.3f*e2))*(1-cl(d*2.2f,0,.8f));if(d<=0)return 0;}
 return cl(d*2.6f,0,1)*P[4];}
static inline float hgp(float c,float g){return .0796f*(1-g*g)/powf(1+g*g-2*g*c,1.5f);}
// cam: o[3], r[3], u[3], f[3](前), tan半宽; 深度=沿射线距离(米) 可为 0；equi=1 时输出全景
void render(int w,int h,const float*o,const float*B,float tn,const float*depth,const float*P,float*out,int equi,int seed){init();const float*S=P+7;

 for(int j=J0_;j<J1_;j++)for(int i=0;i<w;i++){float d[3];if(equi){float a=((i+.5f)/w-.5f)*6.2831853f,e=(.5f-(j+.5f)/h)*3.14159265f;d[0]=sinf(a)*cosf(e);d[1]=cosf(a)*cosf(e);d[2]=sinf(e);}else{float x=((i+.5f)/w*2-1)*tn,y=(1-(j+.5f)/h*2)*tn*h/w;float l=0;for(int k=0;k<3;k++){d[k]=B[6+k]+B[k]*x+B[3+k]*y;l+=d[k]*d[k];}l=1/sqrtf(l);for(int k=0;k<3;k++)d[k]*=l;}
  float*O=out+(j*w+i)*4;O[0]=O[1]=O[2]=0;O[3]=1;float ta=0,tb=P[26];if(fabsf(d[2])<1e-5f)d[2]=1e-5f;float a=(P[0]-o[2])/d[2],b=(P[1]-o[2])/d[2];if(a>b){float q=a;a=b;b=q;}ta=mx(ta,a);tb=b<tb?b:tb;if(depth&&depth[j*w+i]<tb)tb=depth[j*w+i];if(tb<=ta)continue;
  float cs=d[0]*S[0]+d[1]*S[1]+d[2]*S[2];float ph=.72f*hgp(cs,.62f)+.28f*hgp(cs,-.18f)+.012f;float Tr=1,C[3]={0,0,0};float jit=((hs(i,j,seed,7)&0xffff)/65536.f);float t=ta;int ns=P[27];float st=mx((P[1]-P[0])/40,(tb-ta)/ns);float mn=(P[1]-P[0])/46;t+=jit*mn*(1+ta*.0016f);float em=0;
  for(int n=0;n<ns*3&&t<tb&&Tr>.015f;n++){float step=mn*(1+t*.0022f)*(em>3?2.2f:1.f);float x=o[0]+d[0]*t,y=o[1]+d[1]*t,z=o[2]+d[2]*t;float D=dens(P,x,y,z,step<P[5]*.9f);if(D<=0){t+=step;em+=1;continue;}if(em>3){t-=step*.55f;em=0;continue;}em=0;
   float od=0,ls=(P[1]-P[0])*.045f,q=ls*.5f;for(int k=0;k<6;k++){od+=dens(P,x+S[0]*q,y+S[1]*q,z+S[2]*q,k<2)*ls;q+=ls;ls*=1.55f;}
   float hh=cl((z-P[0])/(P[1]-P[0]),0,1);float be=expf(-od)*.72f+expf(-od*.22f)*.20f+expf(-od*.06f)*.08f;float pw=1-expf(-(od+D*step)*2.f);float sun=be*(.35f+.65f*pw)*12.566f*ph; float amb=.35f+.65f*hh;
   float dt=expf(-D*step),k=Tr*(1-dt);float fg=expf(-t*P[24]);for(int c=0;c<3;c++){float L=P[10+c]*sun+(P[16+c]+(P[13+c]-P[16+c])*hh)*amb;C[c]+=k*(L*fg+P[21+c]*(1-fg));}Tr*=dt;t+=step;}
  O[0]=C[0];O[1]=C[1];O[2]=C[2];O[3]=Tr;}}

void init_(){init();}
void rows(int a,int b,int w,int h,const float*o,const float*B,float tn,const float*depth,const float*P,float*out,int equi,int seed){J0_=a;J1_=b;render(w,h,o,B,tn,depth,P,out,equi,seed);}
