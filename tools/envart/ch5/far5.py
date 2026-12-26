#!/usr/bin/env python3
"""第五章的远山：真的走一遍高度图画出来的春山（far5.c），山坡上点着山樱，谷里有薄雾，正北偏右一片带雪的山。→ hills2.png（整圈 360°，仰角 -1.2°～25°）"""
import numpy as np, cv2, os, ctypes, subprocess
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.environ.get('OUT','/home/claude/e5'); subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-o',OUT+'/far5.so',D+'/far5.c','-lm'])
W,H,S=4608,576,2; a=np.zeros((H*S,W*S,4),np.float32); ctypes.CDLL(OUT+'/far5.so').far(W*S,H*S,ctypes.c_float(np.radians(-1.2)),ctypes.c_float(np.radians(25)),a.ctypes.data_as(ctypes.c_void_p))
a[...,:3]*=a[...,3:]; o=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); al=o[...,3:]; o[...,:3]/=np.maximum(al,1e-3); f=cv2.GaussianBlur(o[...,:3]*al,(0,0),5)/np.maximum(cv2.GaussianBlur(al,(0,0),5)[...,None],1e-3); o[...,:3]=np.where(al<.02,f,o[...,:3]); cv2.imwrite(OUT+'/hills2.png',(np.clip(o[...,[2,1,0,3]],0,1)*255+.5).astype(np.uint8))
p=(o[...,[2,1,0]]*al+np.array([.90,.80,.66])*(1-al)).clip(0,1)*255; cv2.imwrite(OUT+'/hills2_prev.jpg',np.vstack([cv2.resize(p[180:,2304:],(1536,264)),cv2.resize(p[180:,:2304],(1536,264))]).astype(np.uint8))
