"""剪辑：各场景的帧 → 交叉过渡 → 放大到 1080p → 片尾字 → H.264 + 配乐。python3 cut.py [输出.mp4] [crf]"""
import cv2, numpy as np, os, subprocess, sys; import title
FW=os.environ.get('FW','/home/claude/fw'); D=FW+'/frames'; OUT=sys.argv[1] if len(sys.argv)>1 else FW+'/opening.mp4'; CRF=sys.argv[2] if len(sys.argv)>2 else '21'
# (场景, 起帧, 止帧)；重叠的帧数就是交叉淡化的长度
SEQ=[('leaf',0,96),('river',92,255),('night',254,321),('green',317,383),('cherry',379,435),('snow',430,480),('sky',474,561),('hill',558,767)]
W,H=1920,1080
def rd(n,f):
    a=cv2.imread(f'{D}/{n}/{f:04d}.png'); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(a,(0,0),1.6); return cv2.addWeighted(a,1.45,b,-.45,0)
def frame(f):
    L=[(n,a,b) for n,a,b in SEQ if a<=f<=b]
    if len(L)==1: im=rd(L[0][0],f)
    else: (n0,_,b0),(n1,a1,_)=L; k=(f-a1+1)/(b0-a1+2); im=cv2.addWeighted(rd(n0,f),1-k,rd(n1,f),k,0)
    return title.over(im[...,::-1],f/24.) if f/24.>=29.2 else im[...,::-1]
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',FW+'/score.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf',CRF,'-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT+'.tmp.mp4'],stdin=subprocess.PIPE)
    for f in range(768):
        im=frame(f); p.stdin.write(np.ascontiguousarray(im).tobytes())
        if f==767: cv2.imwrite(FW+'/last_title.jpg',im[...,::-1],[1,92]); cv2.imwrite(FW+'/last.jpg',rd('hill',767),[1,88])
    p.stdin.close(); assert p.wait()==0; os.replace(OUT+'.tmp.mp4',OUT); print(OUT,os.path.getsize(OUT)/1e6,'MB')
