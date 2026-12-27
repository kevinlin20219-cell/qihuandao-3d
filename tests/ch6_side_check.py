"""第六章支线设计核对（设计阶段）：分人拉绳、倒挂的柜子两轮、东西都在能走的地方且不挤。python3 tests/ch6_side_check.py"""
import itertools, math
# 1. 吊篮：两根绳子的力气要一样大，篮子才平；篮子小，汤团坐不下
W=dict(汤团=4,甲寻=3,派派=2,甲溯=1); ok=[]; n=0
for rider in W:
    rest=[p for p in W if p!=rider]
    for k in range(3): # 三个人分两边（不分左右）：一个人对两个人
        a=[rest[k]]; b=[p for p in rest if p not in a]; n+=1
        if sum(W[p] for p in a)==sum(W[p] for p in b): ok.append((rider,a,b))
print('坐法和分法共',n,'种，两边一样的：',ok); good=[o for o in ok if o[0]!='汤团']; assert len(good)==1 and good[0][0]=='派派'
# 2. 倒挂的柜子：整间屋子转了半圈，左右、上下都反
rot=lambda c,r,C,R:(C-1-c,R-1-r)
one=(0,0); a1=rot(*one,3,3); two=(1,2); a2=rot(*two,4,3); print('第一轮 正着：左起第1、上起第1 → 倒着看：左起第%d、上起第%d'%(a1[0]+1,a1[1]+1)); print('第二轮 4×3 正着：左起第2、上起第3 → 倒着看：左起第%d、上起第%d'%(a2[0]+1,a2[1]+1))
for g,(C,R),q in((one,(3,3),a1),(two,(4,3),a2)): only_ud=(g[0],R-1-g[1]); only_lr=(C-1-g[0],g[1]); assert len({g,q,only_ud,only_lr})==4   # 忘了反、只反上下、只反左右，都会开到别的抽屉
# 3. 位置
TER=(-20,20,-20,0); has={'鹿塔':(-15,-9),'熊塔':(4.5,-14.8),'狐狸塔':(15,-9),'日记1':(-12.9,-7.2),'日记2':(2.3,-13),'日记3':(12.6,-7.4),'鹿站':(-15,-6.9),'熊站':(4.5,-12.7),'狐站':(15,-6.7),'口令石':(0,-5.5),'坡道口':(0,-20)}
new={'吊篮':(8.2,-18.0),'左绳':(6.0,-17.2),'右绳':(10.3,-16.9),'力气架':(8.2,-14.1),'雪堆1（真风口）':(-10.2,-9.3),'雪堆2':(-17.6,-15.2),'雪堆3':(11.8,-4.3),'雪堆4':(-4.6,-15.6),'雪堆5':(17.6,-15.4),'检修台':(-7.5,-10.2),'小风车':(1.0,-2.5),'滑下来落在':(-5.6,-3.9)}

for k,(x,z) in new.items():
    assert TER[0]+1<x<TER[1]-1 and TER[2]+1<z<TER[3]-1,k; d=min((math.hypot(x-a,z-b),q) for q,(a,b) in {**has,**{m:v for m,v in new.items() if m!=k}}.items()); print(k,(x,z),'最近的是 %s，%.1f 米'%(d[1],d[0])); assert d[0]>=1.9,k
print('全部通过')
