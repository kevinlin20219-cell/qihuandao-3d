// 远山的重活：水流冲刷出山脊和沟、太阳影子、天光、看不看得见、快速看图。gcc -O3 -march=native -ffast-math -shared -fPIC
#include <stdlib.h>
#include <math.h>
#include <string.h>
static const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
static unsigned rs=1; static inline float rn(){ rs^=rs<<13; rs^=rs>>17; rs^=rs<<5; return (rs&0xffffff)/16777216.f; }
// 抬升 + 冲刷（隐式解，坡度有上限）。fix=1 的格子是出水口，高度不动
void carve(int n,float st,float*h,const float*U,const float*T,const unsigned char*fix,int it,float dt,float K,float m){
  int N=n*n; int*rc=malloc(N*4),*st_=malloc(N*4),*hd=malloc(N*4),*nx=malloc(N*4),*q=malloc(N*4); float*A=malloc(N*4),*L=malloc(N*4); rs=12345;
  for(int t=0;t<it;t++){
    for(int i=0;i<N;i++) hd[i]=-1;
    for(int y=0;y<n;y++)for(int x=0;x<n;x++){ int i=y*n+x,b=i; float bs=0,bl=1; if(!fix[i]) for(int k=0;k<8;k++){ int u=x+DX[k],v=y+DY[k]; if(u<0||v<0||u>=n||v>=n) continue; int j=v*n+u; float d=(k&1)?1.41421356f*st:st,s=(h[i]-h[j])/d; if(s<=0) continue; s*=.75f+.5f*rn(); if(s>bs){ bs=s; b=j; bl=d; } } rc[i]=b; L[i]=bl; if(b!=i){ nx[i]=hd[b]; hd[b]=i; } }
    int c=0; for(int i=0;i<N;i++) if(rc[i]==i){ int sp=0; q[sp++]=i; while(sp){ int j=q[--sp]; st_[c++]=j; for(int k=hd[j];k>=0;k=nx[k]) q[sp++]=k; } }
    for(int i=0;i<N;i++) A[i]=st*st; for(int k=c-1;k>=0;k--){ int i=st_[k]; if(rc[i]!=i) A[rc[i]]+=A[i]; }
    for(int k=0;k<c;k++){ int i=st_[k],r=rc[i]; if(fix[i]) continue; float g=h[i]+dt*U[i]; if(r==i){ h[i]=g; continue; } float e=K*dt*powf(A[i],m)/L[i]; g=(g+e*h[r])/(1+e); float mx=h[r]+T[i]*L[i]; h[i]=g>mx?mx:g; }
  }
  free(rc);free(st_);free(hd);free(nx);free(q);free(A);free(L);
}
static inline float at(const float*h,int n,float x,float y){ if(x<0)x=0; if(y<0)y=0; if(x>n-1.001f)x=n-1.001f; if(y>n-1.001f)y=n-1.001f; int i=x,j=y; float a=x-i,b=y-j; const float*p=h+j*n+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[n]*(1-a)+p[n+1]*a)*b; }
// 太阳照不照得到（边缘软一点）。d 是朝太阳的方向（x,y 上,z），格子单位
void sun(int n,float st,const float*h,const float*d,float soft,float hm,float*o){
  float l=hypotf(d[0],d[2]),ux=d[0]/l,uz=d[2]/l,tg=d[1]/l;
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){ float h0=h[y*n+x]+.4f*st,v=1; for(float t=1.5f;;t*=1.035f,t+=.35f){ float px=x+ux*t,pz=y+uz*t; if(px<0||pz<0||px>=n-1||pz>=n-1) break; float r=h0+t*st*tg; if(r>hm) break; float c=(r-at(h,n,px,pz))/(soft*t*st+.6f)+.5f; if(c<v){ v=c; if(v<=0){ v=0; break; } } } o[y*n+x]=v; }
}
// 天光：每个方向找最高的地平线
void sky(int n,float st,const float*h,int nd,float far,float*o){
  for(int i=0;i<n*n;i++) o[i]=0; for(int k=0;k<nd;k++){ float a=6.2831853f*k/nd,ux=cosf(a),uz=sinf(a); for(int y=0;y<n;y++)for(int x=0;x<n;x++){ float h0=h[y*n+x],m=0; for(float t=1.5f;t<far;t*=1.32f){ float px=x+ux*t,pz=y+uz*t; if(px<0||pz<0||px>=n-1||pz>=n-1) break; float s=(at(h,n,px,pz)-h0)/(t*st); if(s>m) m=s; } float c=1/sqrtf(1+m*m); o[y*n+x]+=c*c/nd; } }
}
// 从哪几个站位看得见
void seen(int n,float st,const float*h,int nv,const float*V,unsigned char*o){
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){ int i=y*n+x; o[i]=0; for(int k=0;k<nv&&!o[i];k++){ float dx=V[k*3]-x,dz=V[k*3+2]-y,l=hypotf(dx,dz); if(l<1){o[i]=1;break;} float h0=h[i]+1.2f*st,s=(V[k*3+1]-h0)/l; int ok=1; dx/=l;dz/=l; for(float t=2;t<l;t+=1.f+t*.012f){ if(at(h,n,x+dx*t,y+dz*t)>h0+s*t){ ok=0; break; } } o[i]=ok; } }
}
// 看图：每个像素打到哪儿（格子坐标、距离）
void view(int n,float st,const float*h,const float*e,const float*R,int w,int hh,float f,float hm,float*o){
  for(int j=0;j<hh;j++)for(int i=0;i<w;i++){ float a=(i+.5f-w*.5f)/f,b=(hh*.5f-j-.5f)/f,d[3]; for(int k=0;k<3;k++) d[k]=R[k]*a+R[3+k]*b+R[6+k]; float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]); for(int k=0;k<3;k++) d[k]/=l; float t=80/st,g=0; float*q=o+(j*w+i)*3; q[2]=-1; for(;t<620/st;){ float x=e[0]+d[0]*t,z=e[2]+d[2]*t,y=e[1]+d[1]*t; if(x<0||z<0||x>=n-1||z>=n-1){ t+=1; continue; } if(y>hm&&d[1]>0) break; float c=y*st-at(h,n,x,z); if(c<0){ float lo=g,hi=t; for(int k=0;k<9;k++){ float m=(lo+hi)/2; if((e[1]+d[1]*m)*st<at(h,n,e[0]+d[0]*m,e[2]+d[2]*m)) hi=m; else lo=m; } q[0]=e[0]+d[0]*hi; q[1]=e[2]+d[2]*hi; q[2]=hi*st; break; } g=t; t+=fmaxf(.35f,c*.22f/st); } }
}
// 每一格上面有多少地方的水流过来（对数），沟里大、山脊上小
void flow(int n,const float*h,float*o){
  int N=n*n; int*rc=malloc(N*4),*hd=malloc(N*4),*nx=malloc(N*4),*q=malloc(N*4),*s=malloc(N*4); rs=777; for(int i=0;i<N;i++){ hd[i]=-1; o[i]=1; }
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){ int i=y*n+x,b=i; float bs=0; for(int k=0;k<8;k++){ int u=x+DX[k],v=y+DY[k]; if(u<0||v<0||u>=n||v>=n) continue; float c=(h[i]-h[v*n+u])/((k&1)?1.4142f:1.f)*(.6f+.8f*rn()); if(c>bs){ bs=c; b=v*n+u; } } rc[i]=b; if(b!=i){ nx[i]=hd[b]; hd[b]=i; } }
  int c=0; for(int i=0;i<N;i++) if(rc[i]==i){ int sp=0; q[sp++]=i; while(sp){ int j=q[--sp]; s[c++]=j; for(int k=hd[j];k>=0;k=nx[k]) q[sp++]=k; } }
  for(int k=c-1;k>=0;k--){ int i=s[k]; if(rc[i]!=i) o[rc[i]]+=o[i]; } for(int i=0;i<N;i++) o[i]=logf(o[i]); free(rc);free(hd);free(nx);free(q);free(s);
}
