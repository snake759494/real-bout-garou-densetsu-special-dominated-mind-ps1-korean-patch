"""movall.py 간격 파일.. : 영상 프레임 시트"""
import sys,glob;sys.path.insert(0,'tools')
from multiprocessing import Pool
from PIL import Image,ImageDraw
import numpy as np, strinfo as S, mdec as MD, mdecimg as MI
from iso import Disc
SRC=glob.glob('*(Japan) (Track 01).bin')[0]
def job(a):
    n,l,k,step=a;o=[];info0=None;cnt=0
    for i,(h,b) in enumerate(S.frames(SRC,l,k)):
        cnt+=1;info0=info0 or h
        if i%step: continue
        W,H=(h['w']+15)//16*16,(h['h']+15)//16*16
        hd,bl=MD.decode_frame(b,W*H//256*6)
        im=Image.fromarray(MI.decode_image(bl,W,H,hd['qscale']))
        ImageDraw.Draw(im).text((2,2),str(i),fill=(0,255,0));o.append(im)
    c=5;w,h=o[0].size;r=[]
    for p in range(0,len(o),25):
        q=o[p:p+25];sh=Image.new('RGB',(w*c,h*((len(q)+c-1)//c)))
        for j,im in enumerate(q): sh.paste(im,(j%c*w,j//c*h))
        f='work/mv_%s_%d.png'%(n,p//25);sh.save(f);r.append(f)
    return n,cnt,info0,hd,k,r
if __name__=='__main__':
    d=Disc(SRC);st=int(sys.argv[1]);J=[]
    for n,l,s,_,_ in d.walk():
        m=n.split('/')[-1][:-4]
        if n.endswith('.STR') and (len(sys.argv)<3 or m in sys.argv[2:]): J.append((m,l,s//2048,st))
    with Pool(12) as p:
        for r in p.imap(job,J): print(*r)
