"""한글패치 빌드: python tools/build.py [--nomovie]
원본 트랙1을 복사한 뒤 그림 글자와 좌표표를 바꿔 같은 자리에 덮어쓴다."""
import sys,os,glob,struct,shutil,re;sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as ND
from tims import find,rgb,img
from iso import Disc
SRC=glob.glob('*(Japan) (Track 01).bin')[0];OUT=SRC.replace('(Japan)','(Korean)')
FD='기본셋/'
NEO=FD+'NanumSquareNeo-eHv.ttf';NEOH=FD+'NanumSquareNeo-eHv.ttf';NEOB=FD+'NanumSquareNeo-cBd.ttf';HAN=FD+'SeoulHangangM.ttf';HANB=FD+'SeoulHangangB.ttf';HANE=FD+'SeoulHangangEB.ttf'
_f={}
def font(n,s):
    if (n,s) not in _f: _f[n,s]=ImageFont.truetype(n,s)
    return _f[n,s]
def ink(text,fn,size,maxw=None,track=0,gain=1.0):
    """글자 → 0..1 농도 배열(여백 없음: 가로), 세로는 글꼴 기준 고정. (배열, 기준선)"""
    f=font(fn,size);asc,desc=f.getmetrics();x=2.0;H=asc+desc+4
    W=int(sum(f.getlength(c)+track for c in text))+12
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    if track==0: d.text((2,2),text,font=f,fill=255)
    else:
        for c in text: d.text((x,2),c,font=f,fill=255);x+=f.getlength(c)+track
    a=np.asarray(im,float)/255
    c=np.nonzero(a.max(0)>.12)[0]
    if not len(c): return np.zeros((H,1))
    a=a[:,c[0]:c[-1]+1]
    if maxw and a.shape[1]>maxw:
        a=np.asarray(Image.fromarray((a*255).astype(np.uint8)).resize((maxw,H),Image.LANCZOS),float)/255
        SQ.append((text,c[-1]+1-c[0],maxw))
    return np.clip(a*gain,0,1)
SQ=[]
_c={}
def capbox(fn,size):
    """한글 대표 글자의 위/아래 위치 → 세로 가운데 맞춤용"""
    if (fn,size) not in _c:
        a=ink('가한를',fn,size);r=np.nonzero(a.max(1)>.3)[0];_c[fn,size]=(r[0],r[-1]+1)
    return _c[fn,size]
class Pic:
    """TIM 한 장: ix(색 번호 배열)를 고치고 save()로 파일에 되돌린다"""
    def __init__(s,buf,t): s.b=buf;s.t=t;s.ix=t['ix'].copy();s.o=t['ix']
    def save(s):
        a=s.ix.astype(np.uint8);r=(a[:,0::2]|a[:,1::2]<<4) if s.t['bpp']==4 else a
        o=s.t['do'];s.b[o:o+r.size]=r.tobytes()
    def put(s,text,x,y,w,h,fn,size,align='C',lo=1,hi=15,bg=0,clear=True,pad=0,gain=1.15,track=0,dy=0,maxw=None):
        """(x,y,w,h) 칸에 글자. lo..hi = 농도에 대응하는 색 번호"""
        if clear: s.ix[y:y+h,x:x+w]=bg
        a=ink(text,fn,size,(maxw or w)-pad,track,gain);t0,t1=capbox(fn,size)
        top=y+(h-(t1-t0))//2-t0+dy;tw=a.shape[1]
        X=x+{'L':pad,'C':(w-tw)//2,'R':w-tw-pad}[align]
        n=hi-lo+1;q=np.rint(a*n).astype(int);H,W=s.ix.shape
        for j in range(a.shape[0]):
            Y=top+j
            if not(y<=Y<y+h) or Y>=H: continue
            for i in np.nonzero(q[j])[0]:
                if x<=X+i<min(x+w,W): s.ix[Y,X+i]=lo-1+q[j,i]
        return tw
def pics(b):
    L=[Pic(b,t) for t in find(bytes(b))]
    for i,p in enumerate(L): p.idx=i
    return L
def lines(p): return [l.rstrip('\n') for l in open('work/tr/'+p,encoding='utf8') if l.strip() and l[0]!='#']
MOV=[(l.split('@')[0].split('|'),int(l.split('@')[1])) for l in lines('moves.txt')]
PROF=[l.split('|') for l in lines('profile.txt')]
if __name__=="__main__": sys.modules["build"]=sys.modules["__main__"]
import story,names,small
def main():
    files={}
    def F(n):
        if n not in files: files[n]=bytearray(open('work/d/'+n,'rb').read())
        return files[n]
    O=F('OPT.BIN');T=pics(O)
    C=F('CMD.BIN');TC=pics(C)
    # 커맨드 표
    for i,p in enumerate(TC): small.cmd(p,MOV[i][0],16,1)
    for k in range(22): small.cmd(T[19+7*k],MOV[k][0][MOV[k][1]:],16,0)
    # 인물 설명
    story.run(T);story.profile(T,PROF)
    for k in range(22): names.run(T[13+7*k],k)
    small.menus(O,T);import title;title.run(O,T[3])
    P=F('P_SEL.BIN');TP=pics(P);small.psel(TP[1])
    G=F('GAME.BIN');TG=pics(G);small.game(TG[3])
    S=F('SVAL.BIN');TS=pics(S);small.sval(TS)
    TL=pics(F('LDDM.BIN'));title.load(TL[49],TL[50])
    for L in (T,TC,TP,TG,TS,TL[49:51]):
        for p in L: p.save()
    import conte;conte.run(O)
    loadfix(F('SLPM_860.85'))
    print('가로 압축:',[(a,b,c) for a,b,c in SQ if c/b<.9])
    return files
def loadfix(b):
    """PCSX2: 디스크에서 같은 주소에 새 코드를 올려도 예전 코드를 실행해 멈춘다. 읽은 직후 그 자리를 CPU로 다시 써서 새 코드를 쓰게 한다"""
    def w(a,L,old=None):
        for i,v in enumerate(L):
            o=a-0x80010000+0x800+i*4
            if old: assert struct.unpack_from('<I',b,o)[0]==old[i],hex(a+i*4)
            struct.pack_into('<I',b,o,v)
    H=0x8005c878   # 쓰지 않는 라이브러리 함수 안(와이드판 밀기 함수 뒤)
    # sll v0,s0,11 / addu v1,s4,v0 / 1: lw a0,0(s4) / addiu s4,4 / bne s4,v1,1b / sw a0,-4(s4) / jr ra / nop
    w(H,[0x001012c0,0x02821821,0x8e840000,0x26940004,0x1683fffd,0xae84fffc,0x03e00008,0])
    w(0x80011cb0,[0x0c000000|(H&0xfffffff)>>2,0],[0x001012c0,0x0282a021])
def write(files):
    from cdecc import fix_sector_mode2form1
    if not os.path.exists(OUT) or os.path.getsize(OUT)!=os.path.getsize(SRC): shutil.copyfile(SRC,OUT)
    n=0;D={x[0].split('/')[-1]:x for x in Disc(SRC).walk()}
    with open(SRC,'rb') as s,open(OUT,'r+b') as g:
        for f,b in files.items():
            _,l,sz,_,_=D[f];assert len(b)==sz
            for i in range((sz+2047)//2048):
                s.seek((l+i)*2352);sec=bytearray(s.read(2352));new=bytes(b[i*2048:i*2048+2048])
                if new!=bytes(sec[24:24+len(new)]): sec[24:24+len(new)]=new;fix_sector_mode2form1(sec);n+=1
                g.seek((l+i)*2352);g.write(sec)
    print('바뀐 섹터',n)
if __name__=='__main__':
    fs=main()
    for f,b in fs.items(): os.makedirs('work/k',exist_ok=True);open('work/k/'+f,'wb').write(b)
    if '--img' not in sys.argv:
        write(fs)
        if '--nomovie' not in sys.argv: import movies;movies.main()
