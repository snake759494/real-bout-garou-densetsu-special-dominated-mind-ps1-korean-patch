"""모든 TIM 찾기/펼치기"""
import sys,struct,re;sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
def parse(d,o):
    try:
        m,f=struct.unpack_from('<II',d,o)
        if m!=16 or f&~0xf or (f&7)>3: return None
        p=o+8;cl=None;r={}
        if f&8:
            l,x,y,w,h=struct.unpack_from('<IHHHH',d,p)
            if l!=12+w*h*2 or w*h==0 or w>1024 or h>512: return None
            cl=np.frombuffer(d,'<u2',w*h,p+12).reshape(h,w);r['cxy']=(x,y,w,h);r['co']=p+12;p+=l
        l,x,y,w,h=struct.unpack_from('<IHHHH',d,p)
        if w*h==0 or w>1024 or h>512 or l<12+w*h*2 or l>12+w*h*2+8: return None
        r.update(o=o,bpp=[4,8,16,24][f&7],x=x,y=y,w=w,h=h,do=p+12,end=p+l,clut=cl)
        raw=np.frombuffer(d,np.uint8,w*2*h,p+12).reshape(h,w*2);r['raw']=raw
        r['ix']=np.stack([raw&15,raw>>4],2).reshape(h,w*4) if f&7==0 else raw
        return r
    except Exception: return None
def find(d):
    o=0;R=[]
    while 1:
        o=d.find(b'\x10\0\0\0',o)
        if o<0: return R
        t=parse(d,o)
        if t: R.append(t);o=t['end']
        else: o+=1
def rgb(c):
    c=c.astype(int);return np.stack([(c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3],-1).astype(np.uint8)
def img(t,pal=0):
    if t['bpp']==16: return Image.fromarray(rgb(t['raw'].view('<u2').reshape(t['h'],t['w'])))
    c=t['clut']
    if c is None: return Image.fromarray((t['ix']*(17 if t['bpp']==4 else 1)).astype(np.uint8)).convert('RGB')
    c=c.reshape(-1); n=16 if t['bpp']==4 else 256; c=c[pal*n:pal*n+n]
    if len(c)<n: c=np.pad(c,(0,n-len(c)))
    return Image.fromarray(rgb(c[t['ix']]))
if __name__=='__main__':
    from PIL import ImageDraw
    n=sys.argv[1];d=open('work/d/'+n,'rb').read();T=find(d)
    for i,t in enumerate(T): print(i,hex(t['o']),t['bpp'],(t['x'],t['y'],t['w'],t['h']),'px',t['ix'].shape[1] if t['bpp']<16 else t['w'],t.get('cxy'))
    # 시트
    W=1280;x=y=rh=0;S=[];cur=Image.new('RGB',(W,1000),(60,0,60));dr=ImageDraw.Draw(cur)
    for i,t in enumerate(T):
        im=img(t);w,h=im.size
        if x+w>W: x=0;y+=rh+12;rh=0
        if y+h+12>1000: S.append(cur);cur=Image.new('RGB',(W,1000),(60,0,60));dr=ImageDraw.Draw(cur);x=y=rh=0
        dr.text((x,y),str(i),fill=(255,255,0));cur.paste(im,(x,y+12));x+=w+4;rh=max(rh,h)
    S.append(cur)
    for i,s in enumerate(S): s.save('work/sh_%s_%d.png'%(n.split('.')[0],i))
