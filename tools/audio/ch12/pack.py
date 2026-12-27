"""把第一、二章新配音打包，接到游戏现用的索引（site/voice/voice_v005/voice_index.json）后面。老句子一个字节不动；重跑会先去掉上次加的（编号 ch12_ 开头）。
用法：python3 pack.py lines.json <finish_voice.py 的输出目录>"""
import json,os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../site/voice/'); O=R+'voice_ch12_v001/'; IX=R+'voice_v005/voice_index.json'; os.makedirs(O,exist_ok=True)
norm=lambda t:re.sub(r"[\s，。、；：！？…—,.;:!?“”\"'（）()《》「」·~～]","",re.sub(r"[（(][^）)]*[）)]","",t))
J=json.load(open(IX,encoding='utf-8')); old=json.dumps({k:v for k,v in J['lines'].items() if not str(v[4]).startswith('ch12_')},ensure_ascii=False)
J['lines']={k:v for k,v in J['lines'].items() if not str(v[4]).startswith('ch12_')}; J['packs']=[p for p in J['packs'] if 'voice_ch12_' not in p]
M={i['id']:i for i in json.load(open(sys.argv[2]+'/voice_manifest.json',encoding='utf-8'))['items']}; L=json.load(open(sys.argv[1],encoding='utf-8'))
ch=lambda l:2 if 'ch2' in l['src'] or 'chapter2' in l['src'] or (l['src']=='拼出来的' and l['text'] not in('一个旧铁钩！说不定用得上。','这截藤条好结实。')) else 1
for c in (1,2):
    packs=[bytearray()]; at=[]
    for l in [l for l in L if ch(l)==c]:
        b=open(f"{sys.argv[2]}/{M[l['id']]['file']}",'rb').read()
        if len(packs[-1])+len(b)>2_000_000: packs.append(bytearray())
        at.append((l,len(packs)-1,len(packs[-1]),len(b))); packs[-1]+=b
    n0=len(J['packs'])
    for i,p in enumerate(packs): n=f'voice_ch12_{c}{chr(97+i)}.wasm'; open(O+n,'wb').write(p); J['packs'].append('../voice_ch12_v001/'+n); print(n,len(p))
    for l,i,s,n in at: k=l['character']+'|'+norm(l['text']); assert k not in J['lines'],k; J['lines'][k]=[n0+i,s,n,M[l['id']]['duration_seconds'],l['id']]
assert json.dumps({k:v for k,v in J['lines'].items() if not str(v[4]).startswith('ch12_')},ensure_ascii=False)==old
json.dump(J,open(IX,'w',encoding='utf-8'),ensure_ascii=False); print('索引一共',len(J['lines']),'句')
