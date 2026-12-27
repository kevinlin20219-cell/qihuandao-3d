import sys,json
sel=sys.argv[1]; V=json.loads(sys.argv[2])
sys.argv=['x','http://localhost:8812/?intro=0&quality=high&warm=0&env_manifest=','/tmp/vr',sel]
s=open('/home/claude/qihuandao-3d/tools/envart/ch5/review.py').read().replace("__file__","'/home/claude/qihuandao-3d/tools/envart/ch5/review.py'")
s=s.replace("ST[c['n']] = i;","ST[c['n']] = i; await VV(E,pg,c);")
s=s.replace("async def main():","""V=json.loads(%r)
async def VV(E,pg,c):
  for vi,vs in enumerate(V):
    r=await E('(()=>{const g=__qhd.game,a=g.ch5Play.art,w=a.world,S=__qhd.scene; const r=(()=>{'+vs+'})(); window.__qhdNoRender=false; __qhdStep(); window.__qhdNoRender=true; return r===undefined?0:r })()'); print('变',vi,str(r)[:600]); await pg.screenshot(path=f"{OUT}/{c['n'][:2]}_v{vi}.png")
async def main():"""%json.dumps(V))
exec(s)
