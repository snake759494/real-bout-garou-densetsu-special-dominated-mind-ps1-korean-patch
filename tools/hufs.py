"""압축 그림 묶음(HUFS·CONTINUE·P_SEL·SVAL)을 펼쳐 work/h_이름.png로 저장: python tools/hufs.py [이름…] (work/d 필요: extract.py)"""
import struct,glob,os
def tab(b,o):
    T=[None]*256
    for k in range(16):
        c,l=b[o+2*k],b[o+2*k+1]
        if l==0:
            continue
        if l>8 or c>=1<<l: return None
        for x in range(c<<(8-l),(c+1)<<(8-l)):
            if T[x]: return None
            T[x]=(l,k)
    return T if all(T) else None
def find():
    R=[]
    for f in sorted(glob.glob('work/d/*')):
        b=open(f,'rb').read()
        for o in range(0,len(b)-40,2):
            if b[o+1]<9 and b[o+3]<9 and b[o+5]<9 and b[o+7]<9 and b[o+9]<9:
                s=sum(2**-b[o+2*k+1] if b[o+2*k+1] else 0 for k in range(16))
                if s==1 and tab(b,o): R.append((os.path.basename(f),o-4))
    return R
import sys,numpy as np
from PIL import Image
REP={0:1,1:2,2:4,3:8};LITREP={8:1,9:2,10:4,11:8}
def dec(b,p,T,w,h):
    st=w//2;n=st*h;o=bytearray();t1=0;pos=p*8;end=len(b)
    big=int.from_bytes
    def bits():  # 다음 16비트
        q=(pos>>4)*2;c=b[q:q+6].ljust(6,b'\0');v=(c[1]<<40)|(c[0]<<32)|(c[3]<<24)|(c[2]<<16)|(c[5]<<8)|c[4]
        return v>>(48-8-(pos&15))&255
    while len(o)<n:
        l,k=T[bits()];pos+=l;t=t1&0xf0;t1=t|t>>4
        if k<4: o+=bytes([t1])*REP[k]
        elif k==4: t1=o[len(o)-st] if len(o)>=st else 0;o.append(t1)
        elif k in(5,6,7):
            for _ in range({5:1,6:2,7:4}[k]): t1=bits();pos+=8;o.append(t1)
        elif k<12:
            t1=bits();pos+=8;o.append(t1);t=t1&0xf0;t1=t|t>>4;o+=bytes([t1])*LITREP[k]
        elif k==12: v=bits();pos+=8;o.append(v);t1=o[len(o)-st] if len(o)>=st else 0;o.append(t1)
        else:
            o.append(t1)
            for _ in range({13:1,14:2,15:4}[k]): t1=bits();pos+=8;o.append(t1)
    a=np.frombuffer(bytes(o[:n]),np.uint8).reshape(h,st);z=np.zeros((h,w),np.uint8);z[:,::2]=a&15;z[:,1::2]=a>>4;return z
def group(f,hd,big):
    b=open('work/d/'+f,'rb').read();N,S=(0x300,0x600) if big else(0xe0,0x1c0)
    T=tab(b,hd+4);R=[]
    # 정렬: 흐름은 hd+0x24+표 크기에서 시작
    B=hd+0x24+N*4;P=struct.unpack_from('<%dI'%N,b,hd+0x24)
    for i in range(N):
        w,h=b[hd-S+2*i],b[hd-S+2*i+1]
        if P[i]==0xffffffff or w==0 or h==0: continue
        assert (B+P[i])%2==0
        try: R.append((i,dec(b,B+P[i],T,w,h)))
        except Exception as e: R.append((i,None))
    return R
def sheet(R,out,cell,cols,scale=None):
    rows=-(-len(R)//cols);c=np.zeros((rows*cell,cols*cell),np.uint8)
    for k,(i,z) in enumerate(R):
        if z is None: continue
        im=Image.fromarray((z*17).astype(np.uint8));
        if max(im.size)>cell-2: im.thumbnail((cell-2,cell-2),Image.BOX)
        y,x=k//cols*cell,k%cols*cell;a=np.asarray(im);c[y:y+a.shape[0],x:x+a.shape[1]]=a
        c[y+cell-1,x:x+cell]=60;c[y:y+cell,x+cell-1]=60
    Image.fromarray(c).save(out)
H=[0x16e00,0x90e00,0xfbe00,0x16e600,0x1ed600,0x26ce00,0x2ed600,0x363600,0x3d7600,0x43ae00,0x4b3e00,0x52fe00,0x586e00,0x5de600,0x651e00,0x6c9e00,0x741e00,0x7ad600,0x81c600,0x894600,0x911600,0x967e00]
def job(j):
    n,f,hd,big=j;R=group(f,hd,big);bad=sum(z is None for _,z in R)
    if big: sheet(R,'work/h_%s.png'%n,62,30)
    else: sheet(R,'work/h_%s.png'%n,130,14)
    return n,len(R),bad
if __name__=='__main__':
    from multiprocessing import Pool
    J=[('fx','HUFS.BIN',0x1c0,0),('con','CONTINUE.BIN',0xb1c0,0),('psel','P_SEL.BIN',0xd9c0,0),('sval','SVAL.BIN',0x1c0,0)]+[('%02d'%i,'HUFS.BIN',h,1) for i,h in enumerate(H)]
    if len(sys.argv)>1: J=[j for j in J if j[0] in sys.argv[1:]]
    with Pool(4) as p:
        for r in p.imap(job,J): print(r,flush=True)
