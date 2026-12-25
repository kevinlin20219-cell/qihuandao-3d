#!/usr/bin/env python3
"""查峭壁破洞：从评审机位（和走动、漂流的镜头）打光线，第一下就碰到石壳背面 = 从洞里看进去了。跑完 cliff.py、bake.py 之后用，应该全是 0。"""
import numpy as np, struct, json, os, ctypes, subprocess
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/w')
C='''#include <math.h>
void run(const float*T,int nt,const float*O,const float*V,int nr,float*o){
#pragma omp parallel for schedule(dynamic,64)
 for(int r=0;r<nr;r++){ float ox=O[r*3],oy=O[r*3+1],oz=O[r*3+2],dx=V[r*3],dy=V[r*3+1],dz=V[r*3+2],bt=1e9f,bs=0; for(int i=0;i<nt;i++){ const float*q=T+i*9; float ax=q[3]-q[0],ay=q[4]-q[1],az=q[5]-q[2],bx=q[6]-q[0],by=q[7]-q[1],bz=q[8]-q[2]; float px=dy*bz-dz*by,py=dz*bx-dx*bz,pz=dx*by-dy*bx; float det=ax*px+ay*py+az*pz; if(fabsf(det)<1e-9f) continue; float inv=1/det,sx=ox-q[0],sy=oy-q[1],sz=oz-q[2]; float u=(sx*px+sy*py+sz*pz)*inv; if(u<0||u>1) continue; float qx=sy*az-sz*ay,qy=sz*ax-sx*az,qz=sx*ay-sy*ax; float v=(dx*qx+dy*qy+dz*qz)*inv; if(v<0||u+v>1) continue; float t=(bx*qx+by*qy+bz*qz)*inv; if(t>.05f&&t<bt){ bt=t; bs=det>0?1:-1; } } o[r*2]=bt; o[r*2+1]=bs; } }'''
open('/tmp/holes.c','w').write(C); subprocess.check_call('gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o /tmp/holes.so /tmp/holes.c -lm',shell=True); L=ctypes.CDLL('/tmp/holes.so'); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def terr():
  d=open(OUT+'/terrain.bin','rb').read(); a,b,c=struct.unpack('<III',d[:12]); J=json.loads(d[12:12+a]); V=np.frombuffer(d[12+a:12+a+b],np.float32).reshape(-1,3); I=np.frombuffer(d[12+a+b:],np.uint16); return np.concatenate([V[vo+I[io:io+n].reshape(-1,3).astype(int)] for vo,vn,io,n in J['chunks']])
def cliff():
  d=open(OUT+'/cliff.bin','rb').read(); n=struct.unpack('<I',d[:4])[0]; o=[]
  for nm,off,nv,ni in json.loads(d[4:4+n]): p=4+n+off; v=np.frombuffer(d[p:p+nv*12],np.float32).reshape(-1,3); q=p+nv*24; o.append(v[np.frombuffer(d[q:q+ni*2],np.uint16).reshape(-1,3)])
  return np.concatenate(o)
def cast(T,O,V): T,O,V=[np.ascontiguousarray(x,np.float32) for x in(T,O,V)]; o=np.zeros((len(O),2),np.float32); L.run(pt(T),len(T),pt(O),pt(V),len(O),pt(o)); return o
cams=json.load(open(D+'/../../cloud/cams_review.json'))+[dict(n='walk',p=[-12.2,2.6,13],l=[-9.5,1.2,2]),dict(n='z24',p=[-1.25,2,22.6],l=[2,.9,26.3]),dict(n='z35',p=[4.2,3.4,28.6],l=[12,.8,37]),dict(n='z46',p=[14.46,3,36.4],l=[22,.6,41])]
if __name__=='__main__':
  K,T=cliff(),terr(); tot=0
  for c in cams:
    o=np.array(c['p'],float); f=np.array(c['l'],float)-o; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); k=np.tan(np.radians(27.5)); W,H=214,124; j,i=np.mgrid[0:H,0:W]; a=((i+.5)/W*2-1).ravel()*k*1280/740; b=(1-(j+.5)/H*2).ravel()*k; V=f+a[:,None]*r+b[:,None]*u; V/=np.linalg.norm(V,axis=1,keepdims=True); O=np.repeat(o[None],len(V),0)
    h=cast(K,O,V); s=np.where(h[:,1]<0)[0]; bad=[]
    if len(s): t=cast(T,O[s],V[s]); m=t[:,0]>h[s,0]; bad=s[m]; hit=O[bad]+V[bad]*h[bad,:1]
    if len(bad): tot+=len(bad); px=(bad%W+.5)*1280/W; py=(bad//W+.5)*740/H; print(c['n'],'破洞',len(bad),'画面',[int(px.min()),int(py.min()),int(px.max()),int(py.max())],'位置',np.median(hit,0).round(1),hit.min(0).round(1),hit.max(0).round(1))
  print('总计',tot)
