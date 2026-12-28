#!/usr/bin/env python3
"""小于 1 倍的 rockD 换成劈平的 rockG（前三章的 hero1.py、hero2.py、hero3.py 调用；通用精修第五轮）。
rockD 顶上是一条尖棱，缩小以后像碎瓷片、小金字塔。占地一样，位置、朝向、大小都不动。"""
import numpy as np
def flat(P):
  if 'rockD' not in P: return P
  v=P['rockD']; m=v['p'][:,3]/3000.<1.
  if m.any(): P['rockD']=v[~m]; P['rockG']=np.concatenate([P['rockG'],v[m]]) if 'rockG' in P else v[m]
  print('小尖石换成平顶的',int(m.sum()),'块'); return P
