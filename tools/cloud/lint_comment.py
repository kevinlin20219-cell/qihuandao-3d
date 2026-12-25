#!/usr/bin/env python3
"""查「行内 // 注释后面还有代码」：这种写法会把后面的代码吃掉，tsc 不报错。rs.sh 每次构建前跑。有就退出码 1。"""
import re,sys,glob,os
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); bad=0
for f in sorted(glob.glob(G+'/src/level/ch3_*.ts')+glob.glob(G+'/src/level/chapter3_*.ts')+[G+'/src/voice.ts',G+'/src/music.ts']):
    for n,l in enumerate(open(f,encoding='utf-8'),1):
        s=re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`",lambda m:'"'+' '*(len(m[0])-2)+'"',l)   # 去掉字符串
        s=re.sub(r'/\*.*?\*/','',s); m=re.search(r'(?<![:/])//(?!/)(.*)$',s)
        if not m or not s[:m.start()].strip(): continue
        c=m[1]
        if re.search(r'(\bthis\.\w|\bP\.\w|\bconst |\blet |\breturn\b|\bif \(|=>|\);\s*\S|\w\(.*\);|[;}]\s*$)',c): bad+=1; print(f'{os.path.relpath(f,G)}:{n}: //{c.strip()[:150]}')
sys.exit(1 if bad else 0)
