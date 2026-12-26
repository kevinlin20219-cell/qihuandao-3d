// 积云：很多球糊成一团（指数平滑取最前面），出一张前后起伏图和厚度图；法线和明暗在 far5.py 里算。P：方位、仰角、前后、半径（度）、第几朵、云底、云心
#include <math.h>
#include <stdlib.h>
static unsigned hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);float a=hs(i,j,s)/4294967296.f,b=hs(i+1,j,s)/4294967296.f,c=hs(i,j+1,s)/4294967296.f,d=hs(i+1,j+1,s)/4294967296.f;return a+(b-a)*f+(c-a)*g+(a-b-c+d)*f*g;}
static float bil(float x,float y,int s){float a=0,w=.5f;for(int k=0;k<4;k++){a+=w*fabsf(vn(x,y,s+k)*2-1);float t=x*1.62f+y*1.18f;y=-x*1.18f+y*1.62f;x=t;w*=.5f;}return a;}
void clouds(int W,int H,float px,float py,int n,const float*P,float*o){
#pragma omp parallel for schedule(dynamic,16)
 for(int r=0;r<H;r++){float el=(H-r-.5f)/py,ce=cosf(el*.0174533f);double*S=calloc(W,sizeof(double));
  for(int k=0;k<n;k++){const float*p=P+k*7;float dy=(el-p[1])*(el<p[1]?1.5f:1.f),R=p[3];if(fabsf(dy)>=R)continue;int half=(int)(R*px/ce)+2,c=(int)((p[0]+270.f)*px);
   for(int q=-half;q<=half;q++){int i=((c+q)%W+W)%W;float dx=((c+q+.5f)/px-270.f-p[0])*ce,d2=(dx*dx+dy*dy)/(R*R);if(d2>=1)continue;float z=p[2]+R*sqrtf(1-d2);S[i]+=exp(z*2.6)*(1-d2)*(1-d2);}}
  for(int i=0;i<W;i++)if(S[i]>0){float az=i/px*ce,z=log(S[i])/2.6;float b=1-bil(az*.55f,el*.55f,7);float a=S[i]*exp(9.);a=a/(a+1.2);o[(r*W+i)*2]=z+b*.55f;o[(r*W+i)*2+1]=a;}
  free(S);}}
