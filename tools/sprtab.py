import sys;sys.path.insert(0,'tools')
from tims import *
from PIL import ImageDraw
def sheet(fn,off,n,pages,out,binfn='OPT.BIN',scale=2,cols=5):
    d=open('work/d/'+binfn,'rb').read();T=find(open('work/d/'+fn,'rb').read())
    W=cols*300;c=Image.new('RGB',(W,(n//cols+1)*22*1+4),(50,0,60));dr=ImageDraw.Draw(c)
    for i in range(n):
        w,u,v,t=d[off+4*i:off+4*i+4]
        x,y=i%cols*300,i//cols*22
        dr.text((x,y+4),'%d %x:%d,%d'%(i,t,u,v),fill=(255,255,0))
        if t in pages and w:
            im=img(T[pages[t]]);c.paste(im.crop((u,v,u+w,v+16)),(x+90,y+2));dr.rectangle((x+89,y+1,x+90+w,y+18),outline=(120,60,60))
    c.save(out)
if __name__=='__main__':
    P={0xf:3,0x1c:9,0x1f:10,0xa:12,0x1d:7,0x1e:8}
    d=open('work/d/OPT.BIN','rb').read();n=0;o=0x6c7c
    while d[o+4*n+3] in P: n+=1
    print(n,d[o+4*n:o+4*n+64].hex())
    sheet('OPT.BIN',0x6c7c,n,P,'work/tab.png')
