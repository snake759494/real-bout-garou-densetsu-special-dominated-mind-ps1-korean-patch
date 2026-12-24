"""콘티 그림에 한글 쓰기. draw(쪽 배열, 묶음, 쪽) → 새 배열"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
G7=ImageFont.truetype('기본셋/Galmuri7.ttf',8);G9=ImageFont.truetype('기본셋/Galmuri9.ttf',10)
def load():
    D={};k=None
    for l in open('work/tr/conte.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if l[0]=='@': k=tuple(map(int,l[1:].split('_')));D[k]=[]
        else: D[k].append(l)
    return D
D=load();WARN=[]
def ink(t,f=G7):
    b=f.getbbox(t);im=Image.new('1',(max(1,b[2]+1),14));ImageDraw.Draw(im).text((0,0),t,font=f,fill=1);return np.asarray(im)
def grid(a):
    """세로줄 6개, 가로줄(머리 위/아래, 4칸)의 위치"""
    d=a<9;X=[];Y=[]
    for c,r in ((18,6),(43,6),(159,6),(213,6),(275,6),(299,6)):
        s=d[45:392,c-r:c+r+1].mean(0);X.append(c-r+int(s.argmax()))
    for c,r in ((41,5),(50,4),(135,4),(220,4),(304,4),(389,4)):
        s=d[c-r:c+r+1,161:299].mean(1);Y.append(c-r+int(s.argmax()) if s.max()>.18 else None)
    if Y[0] is None and Y[1]: Y[0]=Y[1]-10
    return X,Y
def fit(lines,w,h):
    for f,p in ((G9,11),(G7,9),(G7,8)):
        if len(lines)*p<=h+3 and max(ink(t,f).nonzero()[1].max()+1 for t in lines)<=w: return f,p
    return G7,8
def draw(a,q,g):
    o=a;a=a.copy();X,Y=grid(o);bg=lambda x0,y0,x1,y1:int(np.bincount(o[y0:y1,x0:x1].ravel()).argmax())
    def put(t,x0,y0,x1,y1,al='L',f=None):
        L=t.split('|');b=bg(x0,y0,x1,y1);s=a[y0:y1,x0:x1]
        keep=np.zeros(s.shape,bool)
        for y in Y:
            if y is not None and y0<=y<y1: keep[max(0,y-1-y0):y+2-y0]=1
        for x in X:
            if x0<=x<x1: keep[:,max(0,x-1-x0):x+2-x0]=1
        s[~keep]=b
        F,p=(f,10) if f else fit(L,x1-x0,y1-y0)
        g0=max(0,min((y1-y0-len(L)*p)//2,(y1-y0-len(L)*p)//max(1,len(L))))
        gap=max(0,min(5,(y1-y0-len(L)*p)//max(1,len(L))));H=len(L)*(p+gap)-gap;y=y0+max(0,(y1-y0-H)//2)
        for t in L:
            m=ink(t,F);r=np.nonzero(m)[0];w=m.nonzero()[1].max()+1;top=ink('가한글',F).nonzero()[0].min()
            x=x0 if al=='L' else x0+max(0,(x1-x0-w)//2)
            if w>x1-x0+1: WARN.append((q,g,t,w,x1-x0))
            for j,i in zip(*m.nonzero()):
                yy,xx=y+j-top,x+i
                if 0<=yy<416 and 0<=xx<320: a[yy,xx]=0
            y+=p+gap
    # 표 머리
    if Y[0] and Y[1]:
        for t,i in (('컷',0),('그림',1),('내용',2),('대사',3),('초',4)):
            x0,x1=X[i]+3,X[i+1]-2;y0,y1=Y[0]+2,Y[1]-1;s=o[y0:y1,x0:x1];m=s<bg(x0,y0,x1,y1)-2
            if m.sum()>(60 if i in(0,4) else 150): WARN.append((q,g,'머리글 그림 겹침',t,int(m.sum())));continue
            c=m.nonzero()[1]
            put(t,x0,y0,x1,y1,'C',G7)
    if (q,g) in ((1,0),(2,0),(3,0)): title(a,o,q,X,Y)
    if (q,g)==(0,2): logo(a,o,(44,241,154,279),1);logo(a,o,(46,322,157,361),2)
    if (q,g)==(0,3): logo(a,o,(47,71,157,108),3)
    for l in D.get((q,g),[]):
        k,r,*t=l.split(' ',2);t=t[0] if t else ''
        if k=='L':
            im=Image.fromarray(a.astype('u1'));ImageDraw.Draw(im).line(tuple(map(int,r.split(','))),fill=3);a=np.array(im);continue
        if k=='r': b=list(map(int,r.split(',')))
        else:
            i=2 if k[0]=='c' else 3;x0,x1=X[i]+3,X[i+1]-1
            if ':' in k: u,v=map(int,k[2:].split('-'));x0,x1=X[i]+u+1,min(x1,X[i]+v+1)
            u,v=map(int,r.split('-'));b=[x0,28+u//2,x1,29+(v+1)//2]
        put(t,*b)
        if (q,g)==(0,2) and t=='타이틀': a[(b[1]+b[3])//2-1,b[0]:b[0]+26]=0
    return a
def logo(a,o,b,k):
    x0,y0,x1,y1=b;f=ImageFont.truetype('기본셋/SeoulHangangEB.ttf',60);im=Image.new('L',(400,120));ImageDraw.Draw(im).text((8,8),'아랑전설',font=f,fill=255)
    im=im.crop(im.getbbox());im=im.transform((im.width+8,im.height),Image.AFFINE,(1,.12,-6,0,1,0),Image.BILINEAR)
    m=np.asarray(im.resize((x1-x0-6,y1-y0-6),Image.LANCZOS),float)/255;M=np.zeros((y1-y0,x1-x0));M[3:-3,3:-3]=m
    z=a[y0:y1,x0:x1];l=int(np.bincount(o[y0:y1,x0:x1].ravel()).argmax())
    if k==1:
        z[:]=l;im=Image.fromarray(a.astype('u1'));d=ImageDraw.Draw(im)
        d.line((17,219,299,304),fill=4);d.line((17,304,299,219),fill=4);z[:]=np.asarray(im)[y0:y1,x0:x1]
        z[:]=np.rint(z*(1-M)).astype(z.dtype);return
    h=y1-y0
    if k==3:  # 별 뒤 빗금은 위·아래에서 이어 붙이고 별을 다시 그림
        t=np.concatenate([o[53:71],o[108:132]])[:h,:];L=o[53:132,46:70];R=o[53:132,134:158]
        T=np.concatenate([o[110:132,46:70],o[110:132,46:70][::-1]])[:h];U=np.concatenate([o[53:71,134:157],o[53:71,134:157][::-1],o[53:71,134:157]])[:h]
        z[:]=np.concatenate([T]*5,1)[:,:x1-x0];z[:,-23:]=U
        im=Image.fromarray(a.astype('u1'));d=ImageDraw.Draw(im);d.polygon([(95,70),(56,76),(87,100),(84,109),(133,109),(127,99),(151,78),(115,71)],fill=l,outline=4)
        d.line((96,70,114,70),fill=l);d.line((85,109,132,109),fill=l);z[:]=np.asarray(im)[y0:y1,x0:x1]
    else:
        z[:]=l;T=o[312:322,76:92];T=np.concatenate([T,T[::-1]]*3)[:h];T=np.concatenate([T,T[:,::-1]]*3,1);u=76-x0;v=128-x0;z[:,u:v]=T[:,:v-u]
    e=np.zeros_like(M)
    for dy in(-1,0,1):
        for dx in(-1,0,1): e=np.maximum(e,np.roll(M,(dy,dx),(0,1)))
    z[:]=np.rint(z*(1-e)+e*2);z[:]=np.rint(z*(1-M)+M*l)
def title(a,o,q,X,Y):
    def big(t,x0,y0,x1,y1,sz):
        f=ImageFont.truetype('기본셋/SeoulHangangEB.ttf',sz);im=Image.new('L',(400,120));ImageDraw.Draw(im).text((8,8),t,font=f,fill=255)
        m=np.asarray(im.crop(im.getbbox()).transform((im.getbbox()[2]-im.getbbox()[0]+8,im.getbbox()[3]-im.getbbox()[1]),Image.AFFINE,(1,.12,-4,0,1,0),Image.BILINEAR),float)/255
        h,w=m.shape;s=min(1,(x1-x0)/w,(y1-y0)/h)
        if s<1: m=np.asarray(Image.fromarray((m*255).astype('u1')).resize((int(w*s),int(h*s)),Image.LANCZOS),float)/255;h,w=m.shape
        y=y0+(y1-y0-h)//2;x=x0+(x1-x0-w)//2;z=a[y:y+h,x:x+w];z[:]=np.rint(z*(1-m)).astype(z.dtype)
    if q==2: a[Y[2]+2:Y[2]+5,X[1]+3:X[2]-2]=np.bincount(o[Y[2]+6]).argmax()
    if q==3: a[Y[2]:Y[2]+5,80:X[2]-2]=np.where(a[Y[2]+6:Y[2]+11,80:X[2]-2]<9,a[Y[2]+8,X[1]+6],a[Y[2]+8,X[1]+6]);
    b=int(np.bincount(o[60:120,60:150].ravel()).argmax());x0,x1=X[1]+3,X[2]-2
    if q==3: a[Y[1]+2:Y[2],x0:x1]=b;R=((54,69,16,48,122),(70,104,36,48,154),(112,132,20,80,156))
    elif q==1: a[Y[1]+2:Y[2],x0:x1]=b;R=((54,70,16,48,122),(72,106,36,48,154),(111,130,18,52,150))
    else: a[Y[1]+2:Y[2],x0:x1]=b;R=((56,72,16,48,122),(73,104,34,48,154),(114,132,18,48,156))
    T={1:('리얼바웃','아랑전설','중간  빌리 편'),2:('리얼바웃','아랑전설','중간 ~ 화이트 편'),3:('리얼바웃','아랑전설','엔딩')}[q]
    for t,(y0,y1,s,u,v) in zip(T,R): big(t,u,y0,v,y1,s)
