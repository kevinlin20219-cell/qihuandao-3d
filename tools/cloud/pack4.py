#!/usr/bin/env python3
"""把 pub4.py 打出来的试玩页再合包：两百多个小文件 → 十几个大包，每次发布省额度。
用法：python3 tools/cloud/pack4.py /tmp/pub4 /tmp/pub4p    → /tmp/pub4p 是能直接上传的站点，/tmp/pub4p.json 是上传清单（分批，每批 58 MB 以内）
做法：开头塞一小段脚本，接管 fetch 和图片的 src，要哪个文件就从对应的包里切出来；包只在第一次要用到时下载，存成 Blob，不占网页内存。
不合的：index.html、assets/（页面自己引用）、basis/、背包里的小图（写在网页标签里，脚本接管不到）。"""
import sys,os,json,shutil,re,gzip
S,O=sys.argv[1:3]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'/packs'); LIM=30_000_000
def group(p):
    if p.startswith(('assets/','basis/')) or p=='index.html' or (p.startswith('models/ch1_gate7/') and p.endswith('.png')): return None
    if p.startswith('audio/intro'): return 'intro'
    m=re.match(r'(?:audio|voice)/(?:voice_)?(ch\d)?',p)
    if p.startswith(('audio/','voice/')): return 's_'+(m.group(1) or 'all')
    if re.match(r'models/(ch1_|env_common/|hero_v1/|life_v1)',p): return 'm_ch1'
    m=re.match(r'models/(ch\d)_',p)
    if m: return 'm_'+m.group(1)
    if p.startswith('models/env_common1'): return 'm_night'
    if re.match(r'models/(tangtuan|hanhan|paipai|grip)',p): return 'p_ch1'
    if re.match(r'models/(youyou|beibei)',p): return 'p_ch2'
    return 'p_ch3' if p.startswith('models/') else None
F=sorted(os.path.relpath(os.path.join(r,f),S) for r,_,fs in os.walk(S) for f in fs); G={}; M={}; n=0
for p in F:
    g=group(p)
    if g is None: os.makedirs(os.path.dirname(f'{O}/{p}') or O,exist_ok=True); shutil.copy(f'{S}/{p}',f'{O}/{p}'); continue
    G.setdefault(g,[]).append(p)
for g,L in G.items():
    k=0; b=bytearray()
    def flush():
        global n
        if b: open(f'{O}/packs/{g}{k or ""}.wasm','wb').write(b); n+=1
    for p in L:
        d=open(f'{S}/{p}','rb').read()
        if b and len(b)+len(d)>LIM: flush(); b=bytearray(); k+=1
        M[p]=[f'{g}{k or ""}',len(b),len(d)]; b+=d
    flush()
# 试玩页一版最多 256 MB：压得动的包（省一成多以上）再 gzip 一层，名字记进 Z，取的时候解开
Z=[]
for f in sorted(os.listdir(O+'/packs')):
    d=open(f'{O}/packs/{f}','rb').read(); c=gzip.compress(d,6,mtime=0)
    if len(c)<len(d)*.88: open(f'{O}/packs/{f}','wb').write(c); Z.append(f[:-5])
SH="""<script>(()=>{const M=%s,Z=new Set(%s),P={},F=window.fetch.bind(window),B=new URL('.',document.baseURI).href,T={json:'application/json',webp:'image/webp',png:'image/png',mp3:'audio/mpeg',wasm:'application/wasm'};
const key=u=>{try{u=new URL(u,document.baseURI).href}catch{return null}if(!u.startsWith(B))return null;u=decodeURIComponent(u.slice(B.length).split(/[?#]/)[0]);return M[u]?u:null};
const pack=n=>P[n]??=F('packs/'+n+'.wasm').then(r=>{if(!r.ok)throw new Error('pack '+n+' '+r.status);return Z.has(n)?new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).blob():r.blob()}).catch(e=>{delete P[n];throw e});
const cut=async k=>{const e=M[k],b=await pack(e[0]);return b.slice(e[1],e[1]+e[2],T[k.split('.').pop()]||'application/octet-stream')};
window.fetch=async(u,o)=>{const k=key(typeof u==='string'?u:u.url||String(u));if(!k)return F(u,o);const b=await cut(k);return new Response(b,{status:200,headers:{'Content-Type':b.type,'Content-Length':String(b.size)}})};
const D=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{...D,set(v){const k=key(v);if(!k){D.set.call(this,v);return}cut(k).then(b=>{const u=URL.createObjectURL(b);const off=()=>{URL.revokeObjectURL(u);this.removeEventListener('load',off);this.removeEventListener('error',off)};this.addEventListener('load',off);this.addEventListener('error',off);D.set.call(this,u)},()=>D.set.call(this,v))}});
})()</script>"""%(json.dumps(M,separators=(',',':')),json.dumps(Z))
h=open(S+'/index.html',encoding='utf-8').read(); i=h.index('<style>'); open(O+'/index.html','w',encoding='utf-8').write(h[:i]+SH+'\n'+h[i:])
L=sorted(((os.path.getsize(os.path.join(r,f)),os.path.relpath(os.path.join(r,f),O)) for r,_,fs in os.walk(O) for f in fs),key=lambda q:(q[1]!='index.html',not q[1].startswith(('assets','basis','packs/m_ch1','packs/intro')),q[1])); B=[[]]; acc=[0]
for a,p in L:
    if acc[-1]+a>58e6: B.append([]); acc.append(0)
    B[-1].append(p); acc[-1]+=a
json.dump(B,open(O+'.json','w'),ensure_ascii=False); print(len(F),'→',len(L),'个文件',round(sum(acc)/1e6,1),'MB，分',[(len(b),round(x/1e6,1)) for b,x in zip(B,acc)],'批'); print([p for _,p in L if p.startswith('packs')])
