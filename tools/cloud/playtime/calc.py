#!/usr/bin/env python3
"""量通关时间第二步：calc.py ch1 记录文件 [ch2 记录文件 …]
机器人走一遍的时间 + 每句台词都等它念完要多等的时间。没有配音的句子按每秒 4.2 个字算。
孩子的时间按它的 2.1–3 倍估（第三到七章的设计估算和它比，平均约 2.5 倍）。12-26 量的：一 3.0、二 6.2、三 10.8、四 14.1、五 13.4 分。"""
import json,re,sys,glob,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../../site/voice/*/voice_index.json'
N=dict(汤团='tangtuan',涵涵='hanhan',派派='paipai',佑佑='youyou',北北='beibei',甲寻='jiaxun',甲溯='jiashuo',欧弟='oudi')
nz=lambda t:re.sub(r'[\s，。、；：！？…—,.;:!?“”"\'（）()《》「」·~～]','',re.sub(r'[（(][^）)]*[）)]','',t)); V={}
for f in sorted(glob.glob(R)):
  for k,v in json.load(open(f,encoding='utf-8'))['lines'].items(): w,_,t=k.partition('|'); V.setdefault((w,nz(t)),v[3])
for c,f in zip(sys.argv[1::2],sys.argv[2::2]):
  E=[]; end=0; t0=None
  for l in open(f,encoding='utf-8'):
    for t,ch,s in json.loads(l):
      if ch!=c: continue
      t0=t if t0 is None else t0; t-=t0; end=max(end,t); s.startswith('#') or E.append((t,s))
  seen={}; late=0; ve=0; no=0
  for t,s in E:
    if not s: continue
    w=N.get(s[:2]); x=nz(s[2:] if w else s); d=V.get((w,x)); no+=d is None; d=max(1.2,len(x)/4.2) if d is None else d; T=max(t+late,ve); late=T-t; ve=T+d+.2; seen.setdefault(s,d)
  print(f'{c} 机器人 {end/60:.1f} 分；等台词念完 {max(end+late,ve)/60:.1f} 分；台词 {len(seen)} 句 {sum(seen.values())/60:.1f} 分（{no} 句没找到配音）')
