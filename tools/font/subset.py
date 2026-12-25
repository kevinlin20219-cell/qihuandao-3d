#!/usr/bin/env python3
"""界面字体子集：扫描 src/ 和 index.html 里出现过的字，从寒蝉全圆体（ChillRoundF，SIL OFL 1.1）里取出这些字，
合成 src/ui2/round-400.woff2 / round-700.woff2。
  python3 tools/font/subset.py SRC   # SRC = npm 包 @chinese-fonts/hcqyt 解开的目录
  python3 tools/font/subset.py --check   # 只检查：有没有新加的字不在子集里（有就报错，提醒重跑）
按 OFL 的要求：子集改名为 QHD Round（不用原字体名），授权文件 src/ui2/OFL.txt 一起发布。"""
import sys,re,glob,io,os
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); OUT=ROOT+'/src/ui2'
def used():
    s=set()
    for f in glob.glob(ROOT+'/src/**/*.ts',recursive=True)+glob.glob(ROOT+'/src/**/*.js',recursive=True)+[ROOT+'/index.html']:
        t=open(f,encoding='utf8').read()
        t=re.sub(r'^\s*(//|\*|/\*).*$','',t,flags=re.M)       # 整行注释不算
        s|=set(t)
    s|=set('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz%+-×÷=/.,:;!?()[]·•…—「」『』《》“”‘’、，。！？：；（）～ ✓✕›‹→←↑↓○●°')
    s|=set('一二三四五六七八九十百千万零年月日时分秒上下左右前后东南西北大小多少')
    return {ord(c) for c in s if ord(c)>=32 and not 0xE000<=ord(c)<=0xF8FF and ord(c)<0x1F000}
def build(src):
    # 原包是切成很多小块的 CFF 字体：逐字取轮廓，用 FontBuilder 重新拼成一个
    need=used()
    for d,w in (('ChillRoundFRegular',400),('ChillRoundFBold',700)):
        cs={}; adv={}; cmap={}; upm=1000; hh=None; cp=''
        for f in sorted(glob.glob(f'{src}/**/{d}/*.woff2',recursive=True)):
            t=TTFont(f); cm=t.getBestCmap() or {}; g=[c for c in cm if c in need and c not in cmap]
            if not g: continue
            gs=t.getGlyphSet(); upm=t['head'].unitsPerEm; hh=(t['hhea'].ascent,t['hhea'].descent); cp=t['name'].getDebugName(0) or cp
            for c in g:
                n='u%04X'%c; p=T2CharStringPen(gs[cm[c]].width,gs); gs[cm[c]].draw(p); cs[n]=p.getCharString(); adv[n]=gs[cm[c]].width; cmap[c]=n
        p=T2CharStringPen(upm,None); [getattr(p,k)(*a) for k,a in (('moveTo',((80,0),)),('lineTo',((920,0),)),('lineTo',((920,800),)),('lineTo',((80,800),)),('closePath',()))]; cs['.notdef']=p.getCharString(); adv['.notdef']=upm
        order=['.notdef']+[cmap[c] for c in sorted(cmap)]
        fb=FontBuilder(upm,isTTF=False); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap)
        fb.setupCFF(f'QHDRound-{w}',{'FullName':f'QHD Round {w}'},{n:cs[n] for n in order},{})
        fb.setupHorizontalMetrics({n:(int(adv[n]),0) for n in order}); fb.setupHorizontalHeader(ascent=hh[0],descent=hh[1])
        st='Bold' if w==700 else 'Regular'
        fb.setupNameTable({'copyright':cp,'familyName':'QHD Round','styleName':st,'uniqueFontIdentifier':f'QHDRound-{w}','fullName':f'QHD Round {st}','psName':f'QHDRound-{w}','licenseDescription':'SIL Open Font License 1.1. Subset of ChillRoundF (renamed).','licenseInfoURL':'https://openfontlicense.org'})
        fb.setupOS2(sTypoAscender=hh[0],sTypoDescender=hh[1],usWinAscent=hh[0],usWinDescent=-hh[1],usWeightClass=w); fb.setupPost()
        fb.font.flavor='woff2'; fb.save(f'{OUT}/round-{w}.woff2')
        miss=''.join(sorted(map(chr,need-set(cmap)))); print(w,'字数',len(cmap),'大小',os.path.getsize(f'{OUT}/round-{w}.woff2')//1024,'KB','缺',repr(miss[:80]))
def check():
    bad=set()
    for w in (400,700):
        cm=set(TTFont(f'{OUT}/round-{w}.woff2').getBestCmap()); bad|={c for c in used() if c not in cm and (0x4E00<=c<=0x9FFF)}
    if bad: print('字体缺字：',''.join(map(chr,sorted(bad))),'—— 请重跑 tools/font/subset.py'); sys.exit(1)
    print('字体检查通过')
check() if '--check' in sys.argv else build(sys.argv[1])
