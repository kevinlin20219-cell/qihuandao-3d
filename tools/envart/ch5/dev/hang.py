"""只改了樱花树形时，不用重跑 bake：算出三棵挂竹管的树上横枝在哪，写 hang5.json，接着跑 props5.py。算法和 bake.py 里那几行一样。
先跑 terrain.py、sakura.py：OUT=… python3 dev/hang.py"""
import numpy as np, json, os
from scipy.ndimage import map_coordinates
OUT=os.environ.get('OUT','/home/claude/e5'); SK=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../trees5.json'))); M=json.load(open(OUT+'/meta.json')); H=np.load(OUT+'/terrain.npz')['H']; c=M['S']/H.shape[0]; PL=json.load(open(OUT+'/pipe_limb.json'))
hy=lambda x,z:map_coordinates(H,[(np.atleast_1d(z)-M['Z0'])/c-.5,(np.atleast_1d(x)-M['X0'])/c-.5],order=1,mode='nearest'); o=[]; a=np.arange(12)*.5236
for i,K,yw,top in((13,'A',0.,3.7),(14,'B',np.pi,4.6),(15,'C',-.3708,3.1)):
  x,z,s=SK[i][:3]; h=float(hy(x,z)[0]); lo=min(float(np.min(hy(x+np.cos(a)*q*s,z+np.sin(a)*q*s))) for q in(.3,.55)); dy=min(-.05,lo-h+.18); L=PL[K]; o.append([h+dy+L[1]*s-top,L[2]*s,L[3]*s,yw])
json.dump(o,open(OUT+'/hang5.json','w')); print('横枝比竹管顶高多少、偏、粗、朝向',np.round(o,3).tolist())
