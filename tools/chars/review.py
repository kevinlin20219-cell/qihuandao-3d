"""人物评审图：python3 review.py old|new 输出目录 [id,id] 。机位固定，新旧同一套；不裁剪不调色。每人两张：a=全身和动作，b=近景；另有合影和游戏距离。"""
import sys,os,io,math; from shot import *; from PIL import Image
EY=dict(tangtuan=1.27,hanhan=1.235,jiaxun=1.12,paipai=1.07,beibei=1.03,youyou=.985,oudi=.975,jiashuo=.825)
def grid(v,rows,size):
    W=Image.new('RGB',(size[0]*len(rows[0]),size[1]*len(rows)))
    for r,q in enumerate(rows):
        for c,(f,p,l,fov) in enumerate(q): f and f(); W.paste(Image.open(io.BytesIO(v.shot(None,*size,p,l,fov))),(c*size[0],r*size[1]))
    return W
def run(src,out,ids,port=8911,extra=True):
    os.makedirs(out,exist_ok=True); v=V(port=port); u=lambda k:f'new/{k}.glb' if src=='new' else f'old/{OLD[k]}.wasm'; v.load('_t','old/tangtuan_i1.wasm' if src!='new' else 'new/tangtuan.glb'); cl={}
    for k in dict.fromkeys(list(ids)+(IDS if extra else [])): cl[k]=v.load(k,u(k))['clips']
    P=lambda k,n,t:(lambda:v.pose(k,n,t,None if n in cl[k] else '_t'))
    for k in ids:
        v.ev('a=>vis(a)',k); h,y=H[k],EY[k]; d=h*2.75; m=h*.5
        grid(v,[[(P(k,'idle',.1),[0,m,d],[0,m,0],24),(None,[d*.64,m+.18,d*.76],[0,m,0],24),(None,[-d*.35,m+.22,-d*.9],[0,m,0],24),(P(k,'walk',.35),[-d*.6,m+.1,d*.8],[0,m,0],24),(P(k,'run',.3),[d*.75,m+.15,d*.66],[0,m,0],24),(P(k,'crouch_grab_rope_loop',.3),[d*.6,m+.3,d*.72],[0,m*.85,0],24)]],(460,740)).save(f'{out}/{k}_a.jpg',quality=93)
        i=P(k,'idle',.1); grid(v,[[(i,[0,y,1.05],[0,y-.02,0],20),(None,[.7,y,.8],[0,y-.02,0],20),(None,[-.95,y,.35],[0,y-.02,0],20)],[(None,[.25,y-.35,.95],[0,y-.16,0],18),(None,[.45,y+.25,-1.1],[0,y-.12,-.03],22),(None,[0,y-.32,1.35],[0,y-.33,0],20)]],(720,720)).save(f'{out}/{k}_b.jpg',quality=93)
    if extra:
        v.ev('a=>vis(a)',*IDS); x=-1.95
        for k in IDS: v.ev('a=>at(...a)',k,x,0); P(k,'idle',.1)(); x+=.56
        v.shot(f'{out}/lineup.jpg',2400,900,[0,1.0,6.6],[0,.74,0],15)
        for k in IDS: v.ev('a=>yaw(...a)',k,.35)
        v.shot(f'{out}/game_distance.jpg',1600,900,[0,1.9,4.6],[0,.8,0],50)
    v.close()
if __name__=='__main__': run(sys.argv[1],sys.argv[2],sys.argv[3].split(',') if len(sys.argv)>3 else IDS,extra=len(sys.argv)<=3)
