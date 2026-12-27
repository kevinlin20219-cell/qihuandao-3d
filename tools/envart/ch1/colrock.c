#include <math.h>
#include <stdint.h>
/* top: 每格最高面；bot: 每格最低面 */
void ras(const float*V,const uint32_t*I,int nt,float x0,float z0,float s,int nx,int nz,float ycap,float*top,float*bot){
 for(int t=0;t<nt;t++){const float*a=V+3*I[3*t],*b=V+3*I[3*t+1],*c=V+3*I[3*t+2];
  float ax=(a[0]-x0)/s-.5f,az=(a[2]-z0)/s-.5f,bx=(b[0]-x0)/s-.5f,bz=(b[2]-z0)/s-.5f,cx=(c[0]-x0)/s-.5f,cz=(c[2]-z0)/s-.5f;
  float D=(bx-ax)*(cz-az)-(cx-ax)*(bz-az); if(fabsf(D)<1e-9f)continue;
  int i0=ceilf(fminf(ax,fminf(bx,cx))),i1=floorf(fmaxf(ax,fmaxf(bx,cx))),j0=ceilf(fminf(az,fminf(bz,cz))),j1=floorf(fmaxf(az,fmaxf(bz,cz)));
  if(i0<0)i0=0; if(j0<0)j0=0; if(i1>=nx)i1=nx-1; if(j1>=nz)j1=nz-1;
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float u=((i-ax)*(cz-az)-(cx-ax)*(j-az))/D,v=((bx-ax)*(j-az)-(i-ax)*(bz-az))/D; if(u<-1e-4f||v<-1e-4f||u+v>1.0001f)continue;
   float y=a[1]+(b[1]-a[1])*u+(c[1]-a[1])*v; int k=j*nx+i; if(y>top[k]&&y<ycap)top[k]=y; if(y<bot[k])bot[k]=y;}}}
