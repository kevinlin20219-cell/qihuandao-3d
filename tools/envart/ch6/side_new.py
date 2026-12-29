"""只重做支线里的几件：python3 side_new.py ice sheath room → $OUT/side_new.pkl，再跑 fix6.py 装进 ch6.wasm（别的零件一个字节不动）"""
import sys,os,pickle,time
os.environ.setdefault('OUT','/home/claude/w6'); os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.')
import side6 as S
R={}
for k in sys.argv[1:]: t=time.time(); R['s_'+k]=getattr(S,k)(); print(k,R['s_'+k].tris(),round(time.time()-t))
pickle.dump({k:(m.arrays(),m.ao,m.lampv,m.sunv) for k,m in R.items()},open(os.environ['OUT']+'/side_new.pkl','wb'))
