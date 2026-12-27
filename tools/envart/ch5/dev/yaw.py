"""给一棵树找一个朝向：镜头前面这块地方花最少"""
import json,struct,numpy as np,sys
b=open('/home/claude/e5/sak5.bin','rb').read(); n=struct.unpack('<I',b[:4])[0]; H=json.loads(b[4:4+n]); base=4+n
def P(k): t,off,c=H[k][:3]; return np.frombuffer(b,'<i2',c*3,base+off).reshape(-1,3)*H['pq']
SK=json.load(open('/home/claude/qihuandao-3d/tools/envart/ch5/trees5.json')); C=json.load(open('/home/claude/qihuandao-3d/tools/envart/ch5/cams_review.json'))
def best(i,k,cam,box,near=5.,sc=1.):
    x,z,s=SK[i][:3]; s*=sc; c=[q for q in C if q['n'].startswith(cam)][0]; p=np.array(c['p'],float); f=np.array(c['l'],float)-p; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); q=P('sk'+k)*s; o=[]
    for a in np.arange(0,6.283,.2618):
        w=np.stack([q[:,0]*np.cos(a)+q[:,2]*np.sin(a)+x,q[:,1],-q[:,0]*np.sin(a)+q[:,2]*np.cos(a)+z],1)-p; d=w@f; h=1/np.tan(np.radians(50/2)); X=720+720*(w@r)/d*h/1.6; Y=450-450*(w@u)/d*h; m=(d>.3)&(np.linalg.norm(w,axis=1)<near)&(X>box[0])&(X<box[2])&(Y>box[1])&(Y<box[3]); o.append((int(m.sum()),round(float(a),2)))
    return sorted(o)
if __name__=='__main__':
    print('33c',best(33,'C','01',(330,-60,1150,340))[:6]); print('33h',best(33,'H','01',(330,-60,1150,340),sc=1.02)[:4]); print('28h',best(28,'H','01',(330,-60,1150,340))[:3])
