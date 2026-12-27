"""旅行幼苗（先是佑佑抱，坐雪橇时交给北北）：样子和第五章的一样（tools/envart/ch5/props5.py 的 spot、sleaf），花盆口半径 0.135，手才扶得住。
原点在盆身中间。通用精修那边会做七章共用的一套，做好以后换掉这一件就行。"""
from props_b import *
def leaf(m,d,L,y,c):
  d=V(*d); w=np.cross(d,V(0,1,0)); v=np.linspace(0,1,9)
  for k,fl in((1.,True),(-1.,False)):                      # 叶子两面都看得见，中间一道叶脉
    P=np.array([[V(0,y,0)+d*(t*L)+w*(u*L*.62*math.sin(math.pi*min(1,t*.88+.08)))+V(0,.055*math.sin(t*2.6)-.028*abs(u)*2+.0012*k,0) for u in np.linspace(-.5,.5,7)] for t in v]); C=np.array([[hexc(c)*(1.18 if abs(u)<.05 else .92+.25*abs(u))*(.86 if k<0 else 1) for u in np.linspace(-.5,.5,7)] for t in v]); grid(m,P,C,FINE,None,0,flip=fl)
def seed():
  m=Mesh(); cl=hexc(0xc8693a); lathe(m,[(.0,-.080),(.083,-.080),(.087,-.076),(.112,.048),(.131,.050),(.136,.056),(.136,.080),(.131,.086),(.120,.086),(.114,.080),(.112,.062)],cl,FINE,24)
  lathe(m,[(.116,.062),(.080,.071),(.0,.075)],hexc(0x4a3222),FINE,18); r=rg(6); 
  for i in range(9): a=r.uniform(0,6.28); q=r.uniform(.03,.09); g=.010*r.uniform(.6,1.2); lathe(m,[(.0,-g),(g,0),(.0,g)],hexc(0x5d4230)*r.uniform(.8,1.2),FINE,6,(math.cos(a)*q,.074,math.sin(a)*q))
  t=np.linspace(0,1,8); tube(m,np.stack([.007*np.sin(t*3.1),.06+.205*t,.004*np.sin(t*4)],-1),np.linspace(.0115,.0070,8),hexc(0x6f9a3a),FINE,7); leaf(m,(1,0,0),.15,.245,0x7dbb4e); leaf(m,(-1,0,0),.15,.245,0x6fae4a); leaf(m,(0,0,1),.14,.250,0x9ad065); m.ao=np.ones(len(m.arrays()[0])); return m
def bud():
  """喝到云上的水以后，新长出来的一片（原点在叶柄上）"""
  m=Mesh(); leaf(m,(0,0,-1),.13,0.,0xa9dc72); m.ao=np.ones(len(m.arrays()[0])); return m
