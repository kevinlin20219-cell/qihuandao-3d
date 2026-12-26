// 远山全景：从湖中央往外，一圈圈地走高度图，挡住的不画（和第二章 far.c 同样的思路，参数换成春天的缓山）
#include <math.h>
#include <stdlib.h>
static unsigned hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float f=x-i,g=y-j;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);float a=hs(i,j,s)/4294967296.f,b=hs(i+1,j,s)/4294967296.f,c=hs(i,j+1,s)/4294967296.f,d=hs(i+1,j+1,s)/4294967296.f;return a+(b-a)*f+(c-a)*g+(a-b-c+d)*f*g;}
static float fb(float x,float y,int s,int o){float a=0,w=.5f;for(int k=0;k<o;k++){a+=w*vn(x,y,s+k);float t=x*1.62f+y*1.18f;y=-x*1.18f+y*1.62f;x=t;w*=.5f;}return a;}
static float rg(float x,float y,int s,int o){float a=0,w=.5f,p=1;for(int k=0;k<o;k++){float n=1-fabsf(vn(x,y,s+k)*2-1);n*=n;a+=w*n*p;p=n*.75f+.25f;float t=x*1.62f+y*1.18f;y=-x*1.18f+y*1.62f;x=t;w*=.5f;}return a;}
static float gs(float x,float z,float cx,float cz,float r){float d=((x-cx)*(x-cx)+(z-cz)*(z-cz))/(r*r);return expf(-d);}
static float hgt(float x,float z){float d=sqrtf(x*x+z*z);float wx=(fb(x/700,z/700,3,3)-.5f)*420,wz=(fb(x/700+9,z/700,5,3)-.5f)*420;float a=rg((x+wx)/760,(z+wz)/760,11,7),b=fb(x/420,z/420,31,4);
 float ramp=fminf(1,fmaxf(0,(d-150)/950));float h=ramp*(18+b*85+a*95);
 float m=gs(x,z,900,-3300,1050)+.62f*gs(x,z,-900,-3900,1000)+.50f*gs(x,z,2500,-2700,900)+.55f*gs(x,z,-3300,-1500,1000)+.5f*gs(x,z,3500,900,1100)+.5f*gs(x,z,-1500,3300,1200);
 h+=m*(210+560*rg((x+wx*1.6f)/1500,(z+wz*1.6f)/1500,51,8)+120*b);return h;}
static float cl(float v){return v<0?0:v>1?1:v;}static float ss(float a,float b,float v){v=cl((v-a)/(b-a));return v*v*(3-2*v);}
// 一格一棵树：返回树冠高度（0..1），k 带出这棵树的随机数
static float tree(float x,float z,float c,unsigned*id){int i=floorf(x/c),j=floorf(z/c);float best=0;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++){unsigned h=hs(i+a,j+b,77);float px=(i+a+.5f+((h&255)/255.f-.5f)*.8f)*c,pz=(j+b+.5f+((h>>8&255)/255.f-.5f)*.8f)*c,R=c*(.42f+.46f*(h>>16&255)/255.f),d=((x-px)*(x-px)+(z-pz)*(z-pz))/(R*R);if(d<1){float v=sqrtf(1-d)*(.7f+.3f*(h>>24)/255.f);if(v>best){best=v;*id=h;}}}return best;}
void far(int W,int H,float e0,float e1,float*o){float L[3]={-.62f,.62f,.42f};
#pragma omp parallel for schedule(dynamic,32)
 for(int i=0;i<W;i++){float az=(i+.5f)/W*6.2831853f,ca=cosf(az),sa=sinf(az);int top=H;float d=92;
  while(d<6400&&top>0){float st=d*.0020f+.12f;d+=st;float x=ca*d,z=sa*d,h=hgt(x,z);float tr=0;
   unsigned id=0;float cw=d<700?8.f:d<1500?11.f:16.f,q0=0;if(d<3400){float jx=(vn(x/2.6f,z/2.6f,201)-.5f)*2.6f,jz=(vn(x/2.6f,z/2.6f,202)-.5f)*2.6f;q0=tree(x+jx,z+jz,cw,&id);tr=cw*(.80f+.45f*((id>>6&255)/255.f))*q0*ss(3400,2200,d)*ss(330,210,h);h+=tr;}
   float el=atan2f(h-14,d);int y=(int)((e1-el)/(e1-e0)*H);if(y<0)y=0;if(y>=top)continue;
   float e=fmaxf(6,d*.006f);float hx=(hgt(x+e,z)-hgt(x-e,z))/(2*e),hz=(hgt(x,z+e)-hgt(x,z-e))/(2*e);float n=1/sqrtf(1+hx*hx+hz*hz);float l=cl((-hx*L[0]+L[1]-hz*L[2])*n);float ny=n;
   float lt=vn(x/1.7f,z/1.7f,211)*.6f+vn(x/.8f,z/.8f,212)*.4f;float gr=fb(x/60,z/60,91,3),pk=ss(.58f,.66f,vn(x/16,z/16,101)*.55f+fb(x/210,z/210,103,3)*.62f)*ss(3300,1500,d);
   float c[3]={.215f+.17f*gr,.335f+.20f*gr,.185f+.06f*gr};float k=q0;for(int q=0;q<3;q++)c[q]*=(.40f+.86f*k)*(1+.42f*(lt-.5f)*ss(900,200,d));
   float pm=ss(.44f,.60f,fb(x/230,z/230,103,3));int pinkT=q0>0&&d>300&&fb(x/120,z/120,103,2)*.62f+.30f*((id>>4&1023)/1023.f)+.08f*pm>.645f;float tv=(id>>14&255)/255.f;for(int q=0;q<3;q++)c[q]*=.86f+.30f*tv;c[0]*=1.f+.22f*((id>>9&255)/255.f-.4f);if(pinkT){float pc[3]={.90f,.66f,.73f};for(int q=0;q<3;q++)c[q]=.32f*c[q]+.68f*pc[q]*(.66f+.34f*k)*(.86f+.20f*tv)*(1+.70f*(lt-.5f));}
   float rk=ss(.86f,.70f,ny)*ss(240,380,h);float rc[3]={.45f,.46f,.50f};if(d>1700)for(int q=0;q<3;q++)c[q]+=(rc[q]-c[q])*rk;
   float sn=ss(330,470,h+(gr-.5f)*260+(ny-.8f)*240)*ss(.50f,.70f,ny);float sc[3]={.97f,.96f,.98f};for(int q=0;q<3;q++)c[q]+=(sc[q]-c[q])*sn;
   if(sn>.05f){float st_=l*1.15f+(gr-.5f)*.25f;st_=st_<.36f?.22f:st_<.62f?.58f:.98f;l=l+(st_-l)*sn*.8f;}float li[3]={.42f+.74f*l,.47f+.66f*l,.62f+.46f*l};float fg=1-expf(-powf(d/2050,1.15f)),vf=(1-expf(-d/900))*expf(-fmaxf(h,0)/75)*.72f;float f=1-(1-fg*.82f)*(1-vf);float hz_[3]={.79f,.81f,.89f};
   for(int q=0;q<3;q++)c[q]=c[q]*li[q]*(1-f)+hz_[q]*f;
   float th=(tr>2?cw:d*.02f)/d/(e1-e0)*H*.95f;for(int r=y;r<top;r++){float*p=o+(r*W+i)*4;float u=1-(pinkT?.40f:tr>2?.62f:0)*ss(0,1,(r-y)/th);p[0]=cl(c[0]*u);p[1]=cl(c[1]*u);p[2]=cl(c[2]*u);p[3]=1;}top=y;}}
}
