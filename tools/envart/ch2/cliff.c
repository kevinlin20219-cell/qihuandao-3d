// 第二章峭壁的雕刻距离场（cliff.py 编译调用）。思路：山体先按「断层块」分成一段段（各有自己的倾斜和层厚），
// 每段是一层层岩板，每层再裂成大小不一的石块；石块有斜切面、磨损的棱、层缝和竖缝。所有形状都在世界坐标里，整面墙是连着的一块。
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define F float
typedef struct { F mc, s0, s1, t0, t1, bev, dip, seed, out, bat, fac, fm, mo, ins, sup; } Par;
static const F *Hm, *Wm, *Bm; static int HN; static F HX, HZ, HC; static Par P; static const F *Ex; static int nEx; // Ex: x,z,半径,最高到哪
static inline unsigned hsh(int a,int b,int c,int d){ unsigned h=(unsigned)a*374761393u+(unsigned)b*668265263u+(unsigned)c*2147483647u+(unsigned)d*1274126177u; h=(h^(h>>13))*1274126177u; h^=h>>16; h*=2654435761u; return h^(h>>15); }
static inline F rn(int a,int b,int c,int d){ return (hsh(a,b,c,d)&0xffffff)/(F)0x1000000; }
static inline F smax(F a,F b,F r){ F h=r-fabsf(a-b); h=h>0?h/r:0; return (a>b?a:b)+h*h*r*.25f; }
static inline F smin(F a,F b,F r){ F h=r-fabsf(a-b); h=h>0?h/r:0; return (a<b?a:b)-h*h*r*.25f; }
static inline F sst(F a,F b,F x){ F t=(x-a)/(b-a); t=t<0?0:t>1?1:t; return t*t*(3-2*t); }
static F vn(F x,F y,F z,int s){ int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z); F u=x-i,v=y-j,w=z-k; u=u*u*(3-2*u); v=v*v*(3-2*v); w=w*w*(3-2*w); F o=0; for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++) o+=rn(i+a,j+b,k+c,s)*(a?u:1-u)*(b?v:1-v)*(c?w:1-w); return o*2-1; }
static F bil(const F*M,F x,F z){ F i=(x-HX)/HC-.5f,j=(z-HZ)/HC-.5f; i=i<0?0:i>HN-1.01f?HN-1.01f:i; j=j<0?0:j>HN-1.01f?HN-1.01f:j; int a=(int)i,b=(int)j; F u=i-a,v=j-b; const F*q=M+b*HN+a; return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[HN]*(1-u)+q[HN+1]*u)*v; }
static inline F hmap(F x,F z){ return bil(Hm,x,z); }
#define NL 24
/* 断层块的层：厚薄相间 */
static void layers(int mi,int mj,F*yb){ int s=(int)P.seed; F y=-3.2f+rn(mi,mj,1,s)*1.1f; for(int l=0;l<=NL;l++){ yb[l]=y; F r=rn(mi*7+l,mj*3-l,2,s); F q=.78f+.5f*rn(mi,mj,4,s); y+= r<.36f? P.t0*(.8f+.5f*rn(mi,mj+l,3,s)) : P.t1*q*(.70f+.65f*rn(mi+l,mj,3,s)); } }
/* 每个断层块、每一层的石块位置先算好存表（同样的块会被查几百万次） */
typedef struct { F x, z; int oc, id; } Cell; typedef struct { F cs, co, si; int R; Cell*c; } Lay; typedef struct { F x, z, dax, daz, yb[NL+1]; Lay l[NL]; } Mac; static Mac*MT; static int MI, MJ, MW, MH;
static void prep(int I,int J,Mac*M){ int s=(int)P.seed; F g=P.mc; M->x=(I+.1f+.8f*rn(I,J,21,s))*g; M->z=(J+.1f+.8f*rn(I,J,22,s))*g; M->dax=(rn(I,J,31,s)-.5f)*2*P.dip; M->daz=(rn(I,J,32,s)-.5f)*2*P.dip; layers(I,J,M->yb); F*yb=M->yb;
  for(int l=0;l<NL;l++){ Lay*T=&M->l[l]; T->c=0; if(yb[l]>13.f){ T->cs=2; T->R=0; T->co=1; T->si=0; continue; } F th=yb[l+1]-yb[l]; F cs=(P.s0+(P.s1-P.s0)*sst(P.t0,P.t1*1.2f,th))*(.85f+.3f*rn(I+l,J,33,s)); F oa=rn(I,J*5+l,34,s)*1.57f,co=cosf(oa),si=sinf(oa); int R=(int)ceilf(g*1.55f/cs)+3,W=2*R+1; T->cs=cs; T->co=co; T->si=si; T->R=R; T->c=malloc(sizeof(Cell)*W*W); int h1=I*131+l*17,h2=J*137-l*29;
    for(int i=-R;i<=R;i++)for(int j=-R;j<=R;j++){ F ux=(i+.12f+.76f*rn(i+h1,j+h2,41,s))*cs,uz=(j+.12f+.76f*rn(i+h1,j+h2,42,s))*cs; F X=M->x+ux*co-uz*si,Z=M->z+ux*si+uz*co; F ym=(yb[l]*.45f+yb[l+1]*.55f)-(ux*co-uz*si)*M->dax-(ux*si+uz*co)*M->daz; F r=rn(i+h1,j+h2,43,s); F lim=ym-P.out-(rn(I,J,35,s)-.5f)*P.mo-(r-.5f)*.5f*th-P.bat*(6.f-ym),e_=cs*.40f; int vt=(hmap(X,Z)>lim)*2+(hmap(X+e_,Z)>lim)+(hmap(X-e_,Z)>lim)+(hmap(X,Z+e_)>lim)+(hmap(X,Z-e_)>lim),oq=vt>=3; if(oq) for(int e=0;e<nEx;e++){ const F*E=Ex+e*4; F ex=X-E[0],ez=Z-E[1]; F rr=E[2]+cs*.42f; if(ex*ex+ez*ez<rr*rr&&yb[l+1]>E[3]){oq=0;break;} }
      Cell*q=&T->c[(i+R)*W+j+R]; q->x=ux; q->z=uz; q->oc=oq; q->id=(int)(hsh(i+h1,j+h2,44,s)&0xffff); } } }
static int cellAt(const Mac*M,int l,F X,F Z){ const Lay*T=&M->l[l]; if(!T->c) return -1; F lx=X-M->x,lz=Z-M->z,qx=lx*T->co+lz*T->si,qz=-lx*T->si+lz*T->co; int a0=(int)floorf(qx/T->cs),b0=(int)floorf(qz/T->cs),R=T->R,W=2*R+1,w=-1; F bd=1e9; for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){ int i=a0+a,j=b0+b; if(i<-R||i>R||j<-R||j>R) continue; const Cell*q=&T->c[(i+R)*W+j+R]; F dx=qx-q->x,dz=qz-q->z,d=dx*dx+dz*dz; if(d<bd){bd=d;w=(i+R)*W+j+R;} } return w; }
static void support(Mac*M){ static const F D[9][2]={{0,0},{.36f,0},{-.36f,0},{0,.36f},{0,-.36f},{.28f,.28f},{-.28f,.28f},{.28f,-.28f},{-.28f,-.28f}};
  for(int pass=0;pass<2;pass++) for(int k=1;k<NL;k++){ int l=pass?k:NL-k; Lay*T=&M->l[l],*U=&M->l[l-1]; if(!T->c||!U->c) continue; int W=2*T->R+1; for(int c=0;c<W*W;c++){ Cell*q=&T->c[c]; if(!q->oc) continue; F X=M->x+q->x*T->co-q->z*T->si,Z=M->z+q->x*T->si+q->z*T->co; int ok=0; for(int e=0;e<9;e++){ F x=X+D[e][0]*T->cs*1.25f,z=Z+D[e][1]*T->cs*1.25f; F yb=M->yb[l]-(x-M->x)*M->dax-(z-M->z)*M->daz; if(yb<-.75f||bil(Bm,x,z)-P.ins>yb-.12f){ ok++; continue; } int w=cellAt(M,l-1,x,z); if(w<0) continue; if(!U->c[w].oc&&!pass){ const Cell*r=&U->c[w]; F X2=M->x+r->x*U->co-r->z*U->si,Z2=M->z+r->x*U->si+r->z*U->co; int al=bil(Wm,X2,Z2)<.25f; for(int h=0;h<nEx&&al;h++){ F ex=X2-Ex[h*4],ez=Z2-Ex[h*4+1],rr=Ex[h*4+2]+U->cs*.30f; if(ex*ex+ez*ez<rr*rr&&M->yb[l]>Ex[h*4+3]) al=0; } if(al) U->c[w].oc=1; } ok+=U->c[w].oc; } if(pass&&ok<P.sup) q->oc=0; } } }
void region(F x0,F x1,F z0,F z1){ if(MT){ for(int i=0;i<MW*MH;i++) for(int l=0;l<NL;l++) free(MT[i].l[l].c); free(MT); } MI=(int)floorf(x0/P.mc)-3; MJ=(int)floorf(z0/P.mc)-3; MW=(int)floorf(x1/P.mc)+4-MI; MH=(int)floorf(z1/P.mc)+4-MJ; MT=malloc(sizeof(Mac)*MW*MH);
  #pragma omp parallel for schedule(dynamic,2)
  for(int k=0;k<MW*MH;k++) { prep(MI+k/MH,MJ+k%MH,&MT[k]); support(&MT[k]); } }
typedef struct { F d, crack, tone, warm; } Res;
static Res eval(F x,F y,F z,int full){
  int s=(int)P.seed; Res R={9.f,0,.5f,.5f}; F wx=x+vn(x*.35f,y*.35f,z*.35f,s+11)*.16f+vn(x*.13f,y*.30f,z*.13f,s+41)*.42f, wz=z+vn(x*.35f+9,y*.35f,z*.35f,s+12)*.16f+vn(x*.13f,y*.30f,z*.13f+7,s+42)*.42f;
  // 断层块
  F g=P.mc; int ci=(int)floorf(wx/g),cj=(int)floorf(wz/g); F ms[25][3]; const Mac*mp[25]; int mi[25][2],n=0; for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++){ int i=ci+a,j=cj+b; { int ii=i-MI,jj=j-MJ; ii=ii<0?0:ii>=MW?MW-1:ii; jj=jj<0?0:jj>=MH?MH-1:jj; const Mac*M=&MT[ii*MH+jj]; ms[n][0]=M->x; ms[n][1]=M->z; mp[n]=M; } F dx=wx-ms[n][0],dz=wz-ms[n][1]; ms[n][2]=dx*dx+dz*dz; mi[n][0]=i; mi[n][1]=j; n++; }
  int o[3]={-1,-1,-1}; for(int t=0;t<3;t++){ F bd=1e9; for(int k=0;k<n;k++) if(k!=o[0]&&k!=o[1]&&ms[k][2]<bd){bd=ms[k][2];o[t]=k;} }
  F best=9.f;
  for(int t=0;t<3;t++){ int k=o[t]; F dm=-9; for(int q=0;q<n;q++) if(q!=k&&ms[q][2]<ms[k][2]+g*g*3){ F ax=ms[q][0]-ms[k][0],az=ms[q][1]-ms[k][1],L=sqrtf(ax*ax+az*az)+1e-6f; F e=(ms[k][2]-ms[q][2])/(2*L); dm=e>dm?e:dm; } dm+=.02f; if(dm>.6f) continue;
    int I=mi[k][0],J=mi[k][1]; const Mac*M=mp[k]; F dax=M->dax,daz=M->daz; F lx=wx-ms[k][0],lz=wz-ms[k][1]; F yy=y+lx*dax+lz*daz+.10f*vn(x*.5f,y*.2f,z*.5f,s+13)+.26f*vn(x*.19f,y*.1f,z*.19f,s+43); const F*yb=M->yb; int l0=0; while(l0<NL-1&&yb[l0+1]<yy) l0++;
    F dl=9.f; F crk=0,ton=.5f,wrm=.5f;
    for(int l=l0-1;l<=l0+1;l++){ if(l<0||l>=NL) continue; F th=yb[l+1]-yb[l]; const Lay*T=&M->l[l]; if(!T->c) continue; F cs=T->cs,co=T->co,si=T->si; int R_=T->R,W=2*R_+1; // 厚层裂成大块，薄层是宽板
      F qx=lx*co+lz*si,qz=-lx*si+lz*co; int a0=(int)floorf(qx/cs),b0=(int)floorf(qz/cs); F sx[25],sz[25],pd[25]; int oc[25],id[25]; int m=0;
      for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++){ int i=a0+a,j=b0+b; if(i<-R_||i>R_||j<-R_||j>R_) continue; const Cell*q=&T->c[(i+R_)*W+j+R_]; F dx=qx-q->x,dz=qz-q->z; F p2=dx*dx+dz*dz; if(p2>cs*cs*5.5f) continue; sx[m]=q->x; sz[m]=q->z; oc[m]=q->oc; id[m]=q->id; pd[m]=p2; m++; }
      F d2=9.f,vface=1; int w=-1; F nb=1e9; F bv=P.bev*(.35f+1.9f*sst(-.1f,.75f,vn(x*.9f+l,y*.9f,z*.9f,s+14)));
      for(int a=0;a<m;a++){ if(!oc[a]) continue; if(pd[a]<nb){nb=pd[a];} }
      if(nb>1e8) continue;
      for(int a=0;a<m;a++){ if(!oc[a]||pd[a]>nb+cs*cs*1.2f) continue; F da=-9.f; for(int b=0;b<m;b++){ if(oc[b]) continue; F ax=sx[b]-sx[a],az=sz[b]-sz[a],L=sqrtf(ax*ax+az*az); if(L>cs*2.3f) continue; F e=(pd[a]-pd[b])/(2*L); da=da<-8?e:smax(da,e,bv*1.6f); }
        // 每块石头：自己的进退、顶面斜度、一刀斜切
        int q=id[a]; F r1=(q&255)/255.f,r2=((q>>8)&255)/255.f,r3=rn(q,l,51,s),r4=rn(q,l,52,s); if(da<-8) da=-cs*.5f; da+=(r1-.45f)*.22f*(cs>1.4f?1:.55f);
        da+= .17f*((yy-yb[l])/th-.5f)*(.5f+r2)*(th>1?1.f:.6f);                         // 立面往后仰一点
        F ang=r3*6.283f,ca=cosf(ang),sa=sinf(ang); F ex=qx-sx[a],ez=qz-sz[a]; F top=yb[l+1]+(ex*ca+ez*sa)*.10f*(r2-.2f)-.10f*r4*th; F e=smax(da,yy-top,bv); e=smax(e,yb[l]-.05f-yy,bv*.7f);
        if(r4>.14f&&th>.45f){ F tilt=.55f+.6f*r1; F nx=cosf(ang*1.7f)*cosf(tilt),nz=sinf(ang*1.7f)*cosf(tilt),ny=sinf(tilt); F off=cs*(.30f+.14f*r2)*cosf(tilt)+th*.5f*ny*(.55f+.5f*r3); F c=ex*nx+ez*nz+(yy-(yb[l]+th*.5f))*ny-off; e=smax(e,c,bv*.6f); }
        if(r2>.22f&&th>.6f){ F an=r1*6.283f+2.1f; F tilt=-.15f+.5f*r4; F nx=cosf(an)*cosf(tilt),nz=sinf(an)*cosf(tilt),ny=sinf(tilt); F c=ex*nx+ez*nz+(yy-(yb[l]+th*.5f))*ny-cs*(.33f+.12f*r3); e=smax(e,c,bv*.5f); }
        if(r1>.30f&&th>.55f){ F an=r2*6.283f+4.f,nx=cosf(an),nz=sinf(an); F c=smin(ex*nx+ez*nz-cs*(.12f+.20f*r3),yy-(yb[l]+th*(.42f+.34f*r4)),bv*.8f); e=smax(e,c,bv*.7f); }   // 崩掉一角，留一级小台阶
        F vt_=sst(-.02f,.10f,da-(yy-top)); if(e<d2) vface=vt_;
        if(e<d2){ d2=e; w=a; } }
      if(w<0) continue; F ck=0;
      if(full){ for(int b=0;b<m;b++) if(b!=w&&oc[b]){ F ax=sx[b]-sx[w],az=sz[b]-sz[w],L=sqrtf(ax*ax+az*az); if(L>cs*1.9f) continue; F e=fabsf(pd[w]-pd[b])/(2*L); F on=sst(.25f,.6f,rn(id[w]^id[b],l,61,s)+.25f*vn(x*1.3f,y*1.3f,z*1.3f,s+15)); F gk=expf(-(e*e)/(.030f*.030f))*on; ck=ck>gk?ck:gk; } ck*=vface; }
      F tn=(id[w]&1023)/1023.f; if(d2<dl){ crk=ck; ton=.6f*tn+.4f*rn(I*3+l,J*5,62,s); wrm=rn(I+l*3,J,63,s); } dl=dl>8?d2:smin(dl,d2,.05f); }
    F e=smax(dl,dm,P.bev*1.5f); if(e<best){ R.crack=crk; R.tone=ton; R.warm=wrm; } best=best>8?e:smin(best,e,.05f); }
  F d=best; { F e=.25f,h0=bil(Bm,x,z),hx=bil(Bm,x+e,z)-h0,hz=bil(Bm,x,z+e)-h0; F b=(y-h0)/sqrtf(1+(hx*hx+hz*hz)/(e*e))+P.ins; if(b<d+.6f){ F f=9.f,q=.52f; int a0=(int)floorf(x*q),b0=(int)floorf(y*q*1.5f),c0=(int)floorf(z*q); for(int a=-1;a<=1;a++)for(int B=-1;B<=1;B++)for(int c=-1;c<=1;c++){ int i=a0+a,j=b0+B,k=c0+c; F dx=x-(i+rn(i,j,k,s+81))/q,dy=y-(j+rn(i,j,k,s+82))/q/1.5f,dz=z-(k+rn(i,j,k,s+83))/q; F g_=((rn(i,j,k,s+84)-.5f)*dx+(rn(i,j,k,s+85)-.5f)*dy+(rn(i,j,k,s+86)-.5f)*dz)*.9f+(rn(i,j,k,s+87)-.3f)*.45f+(dx*dx+dy*dy+dz*dz)*.10f; f=g_<f?g_:f; } b-=(f+.12f)*.9f; } if(b<d+.3f){ if(b<d-.02f){ R.tone=.42f; R.warm=.5f; R.crack=0; } d=smin(d,b,.22f); } }   // 石块之间露出来的山体：缩进去一点，免得有黑洞
  if(d<2.f){ F w=bil(Wm,x,z)+vn(x*1.1f,y*.8f,z*1.1f,s+31)*.16f; d=smax(d,w,.16f); }   // Wm：不许石头伸过去的地方（水里、瀑布的水道），正数 = 已经过界多少米
  if(full&&d<.5f){ // 崩口、削面、细纹
    d+=R.crack*.055f; F f=9.f; F q=.95f; int a0=(int)floorf(x*q),b0=(int)floorf(y*q*1.3f),c0=(int)floorf(z*q); for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++){ int i=a0+a,j=b0+b,k=c0+c; F px=(i+rn(i,j,k,s+71))/q,py=(j+rn(i,j,k,s+72))/q/1.3f,pz=(k+rn(i,j,k,s+73))/q; F nx=rn(i,j,k,s+74)-.5f,ny=rn(i,j,k,s+75)-.5f,nz=rn(i,j,k,s+76)-.5f; F dx=x-px,dy=y-py,dz=z-pz; F e=(nx*dx+ny*dy+nz*dz)*.42f+(dx*dx+dy*dy+dz*dz)*.16f; f=e<f?e:f; }
    d-=(f-P.fm)*P.fac; F br=sst(.25f,.7f,vn(x*.55f,y*.55f,z*.55f,s+16)); d+=(vn(x*3.1f,y*3.1f,z*3.1f,s+17)*.020f+vn(x*7.f,y*7.f,z*7.f,s+18)*.009f)*(.45f+1.3f*br);
    F st=y+x*.06f+vn(x*.7f,y*.4f,z*.7f,s+19)*.10f; F ln=st*3.3f; F li=floorf(ln); F lf=ln-li; F gn=rn((int)li,5,6,s)>.55f?1:0; F ed=lf<.5f?lf:1-lf; d+=expf(-(ed*ed)/(.10f*.10f))*gn*.032f*sst(-.1f,.5f,vn(x*.8f,li*3.7f,z*.8f,s+20)); }
  R.d=d; return R; }
void setup(const F*h,const F*wm,const F*bm,int n,F x0,F z0,F c,const F*par,const F*ex,int ne){ Hm=h; Wm=wm; Bm=bm; HN=n; HX=x0; HZ=z0; HC=c; memcpy(&P,par,sizeof(Par)); Ex=ex; nEx=ne; }
void sdf(const F*p,int n,int full,F*o){
  #pragma omp parallel for schedule(dynamic,256)
  for(int i=0;i<n;i++){ Res r=eval(p[i*3],p[i*3+1],p[i*3+2],full); o[i*4]=r.d; o[i*4+1]=r.crack; o[i*4+2]=r.tone; o[i*4+3]=r.warm; } }
/* 网格：粗格先算，靠近表面的才细算 */
void grid(F x0,F y0,F z0,F h,int nx,int ny,int nz,F*o){ const int K=4; int cx=nx/K+2,cy=ny/K+2,cz=nz/K+2; F*c=malloc(sizeof(F)*cx*cy*cz);
  #pragma omp parallel for collapse(2) schedule(dynamic,16)
  for(int i=0;i<cx;i++)for(int j=0;j<cy;j++)for(int k=0;k<cz;k++) c[(i*cy+j)*cz+k]=eval(x0+i*K*h,y0+j*K*h,z0+k*K*h,0).d;
  #pragma omp parallel for collapse(2) schedule(dynamic,16)
  for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++){ int a=i/K,b=j/K,e=k/K; F u=(i%K)/(F)K,v=(j%K)/(F)K,w=(k%K)/(F)K,s=0,mn=9,mx=-9; for(int q=0;q<8;q++){ F t=c[((a+(q&1))*cy+b+((q>>1)&1))*cz+e+(q>>2)]; s+=t*((q&1)?u:1-u)*((q>>1&1)?v:1-v)*((q>>2)?w:1-w); mn=t<mn?t:mn; mx=t>mx?t:mx; } o[((long)i*ny+j)*nz+k]=(mn<K*h*1.2f&&mx>-K*h*1.2f)?eval(x0+i*h,y0+j*h,z0+k*h,0).d:s; }
  free(c); }
static const F*GF; static int GX,GY,GZ; static F gx0,gy0,gz0,gh; void useGrid(const F*g,int nx,int ny,int nz,F x0,F y0,F z0,F h){ GF=g;GX=nx;GY=ny;GZ=nz;gx0=x0;gy0=y0;gz0=z0;gh=h; }
static F gs(F x,F y,F z){ x=(x-gx0)/gh;y=(y-gy0)/gh;z=(z-gz0)/gh; x=x<0?0:x>GX-1.01f?GX-1.01f:x; y=y<0?0:y>GY-1.01f?GY-1.01f:y; z=z<0?0:z>GZ-1.01f?GZ-1.01f:z; int a=(int)x,b=(int)y,c=(int)z; F u=x-a,v=y-b,w=z-c; const F*q=GF+((long)a*GY+b)*GZ+c; long A=(long)GY*GZ; int B=GZ; return ((q[0]*(1-w)+q[1]*w)*(1-v)+(q[B]*(1-w)+q[B+1]*w)*v)*(1-u)+((q[A]*(1-w)+q[A+1]*w)*(1-v)+(q[A+B]*(1-w)+q[A+B+1]*w)*v)*u; }
void gsamp(const F*p,int n,F*o){
  #pragma omp parallel for
  for(int i=0;i<n;i++) o[i]=gs(p[i*3],p[i*3+1],p[i*3+2]); }
/* 天光遮蔽：沿半球走网格距离场 */
void ao(const F*p,const F*n,int m,F*o){
  #pragma omp parallel for schedule(dynamic,512)
  for(int i=0;i<m;i++){ F nx=n[i*3],ny=n[i*3+1],nz=n[i*3+2]; F d0=gs(p[i*3],p[i*3+1],p[i*3+2]); F s=0,sw=0; for(int k=0;k<24;k++){ F ct=sqrtf(1-(k+.5f)/24),st=sqrtf(1-ct*ct),ph=k*2.39996f; F ax=fabsf(ny)<.9f?0:1; F tx,ty,tz; if(ax<.5f){tx=nz;ty=0;tz=-nx;} else {tx=0;ty=-nz;tz=ny;} F tl=1/sqrtf(tx*tx+ty*ty+tz*tz+1e-9f); tx*=tl;ty*=tl;tz*=tl; F bx=ny*tz-nz*ty,by=nz*tx-nx*tz,bz=nx*ty-ny*tx; F dx=nx*ct+(tx*cosf(ph)+bx*sinf(ph))*st,dy=ny*ct+(ty*cosf(ph)+by*sinf(ph))*st,dz=nz*ct+(tz*cosf(ph)+bz*sinf(ph))*st; F oc=0; static const F T[6]={.10f,.2f,.38f,.65f,1.1f,1.8f}; for(int q=0;q<6;q++){ F t=T[q]; F d=gs(p[i*3]+dx*t,p[i*3+1]+dy*t,p[i*3+2]+dz*t)-d0*(q<3?1.f:.0f); F v=1-d/(t*.45f*(ct+.25f)); v=v<0?0:v>1?1:v; v*=1-t*.30f; oc=v>oc?v:oc; } F w=.45f+.55f*(dy>-.25f); s+=oc*w; sw+=w; } o[i]=s/sw; } }
/* 预览：直接对距离场走光线 */
void render(const F*cam,const F*f,const F*r,const F*u,F k,int W,int H,const F*L,F*o){
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){ F a=(i+.5f)/W*2-1,b=1-(j+.5f)/H*2; a*=k*W/H; b*=k; F dx=f[0]+r[0]*a+u[0]*b,dy=f[1]+r[1]*a+u[1]*b,dz=f[2]+r[2]*a+u[2]*b; F l=1/sqrtf(dx*dx+dy*dy+dz*dz); dx*=l;dy*=l;dz*=l; F t=.2f; int hit=0; F*q=o+(j*W+i)*8; for(int s=0;s<220&&t<70;s++){ F d=eval(cam[0]+dx*t,cam[1]+dy*t,cam[2]+dz*t,t<30).d; if(d<.002f*t+.002f){hit=1;break;} t+=d*.62f>.01f?d*.62f:.01f; } q[0]=hit; q[7]=t; if(!hit) continue; F x=cam[0]+dx*t,y=cam[1]+dy*t,z=cam[2]+dz*t,e=.012f+.0008f*t; Res c=eval(x,y,z,1); F nx=eval(x+e,y,z,1).d-c.d,ny=eval(x,y+e,z,1).d-c.d,nz=eval(x,y,z+e,1).d-c.d; l=1/sqrtf(nx*nx+ny*ny+nz*nz+1e-12f); nx*=l;ny*=l;nz*=l; q[1]=nx;q[2]=ny;q[3]=nz; q[4]=c.crack; q[5]=c.tone; F sh=1; F tt=.08f; for(int s=0;s<60&&tt<14;s++){ F d=eval(x+nx*.03f+L[0]*tt,y+ny*.03f+L[1]*tt,z+nz*.03f+L[2]*tt,0).d; if(d<.004f){sh=0;break;} tt+=d*.7f>.03f?d*.7f:.03f; } q[6]=sh; } }
