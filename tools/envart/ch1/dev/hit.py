import sys; exec(open('/home/claude/qihuandao-3d/tools/envart/ch1/dev/tog.py').read())
Q=json.loads(open('/tmp/hitq.json').read())
T_=np.load('/home/claude/w_ch1/terrain.npz'); H=T_['H']; Cc=224/2048; P=np.load('/home/claude/w_ch1/place.npz')
def h(x,z):
  i=int((z+142)/Cc); j=int((x+112)/Cc); return H[i,j] if 0<=i<2048 and 0<=j<2048 else -99
async def z():
  C={c['n']:c for c in json.load(open('tools/envart/ch1/cams_review.json'))}
  async with async_playwright() as pw:
    b,pg=await conn(pw); await pg.set_viewport_size({"width":1280,"height":800})
    for n,pts in Q.items():
      if C[n].get('pre'): await pg.evaluate("s=>{const g=__qhd.game; eval(s)}",C[n]['pre'])
      await pg.evaluate(CAM,C[n]); await pg.evaluate("__qhdStep()")
      M=np.array(await pg.evaluate("()=>{const c=__qhd.camera; return c.projectionMatrix.clone().multiply(c.matrixWorldInverse).elements}")).reshape(4,4).T; I=np.linalg.inv(M)
      for px,py,lab in pts:
        x=px/640-1; y=1-py/400; a=I@[x,y,-1,1]; b_=I@[x,y,.9,1]; a=a[:3]/a[3]; b_=b_[:3]/b_[3]; d=(b_-a)/np.linalg.norm(b_-a); hit=None
        for t in np.arange(.5,140,.05):
          p=a+d*t
          if p[1]<h(p[0],p[2]): hit=p; break
        R=[]
        for k in P.files:
          if k in('grass','grassT'): continue
          q=P[k]; v=q[:,:3]-a; t=v@d; r=np.linalg.norm(v-t[:,None]*d,axis=1); lim=np.maximum(.5,q[:,4]*.9) if k.startswith(('rock','big','slab')) else .45; m=(t>.5)&(r<lim)&(t<(np.linalg.norm(hit-a)+4 if hit is not None else 140)); R+=[(round(float(t[i]),1),k,int(i),np.round(q[i,:5],2).tolist(),round(float(r[i]),2)) for i in np.where(m)[0]]
        print(n,lab,(px,py),'地形',None if hit is None else np.round(hit,2).tolist()); [print('    ',*e) for e in sorted(R)[:7]]
asyncio.run(z())
