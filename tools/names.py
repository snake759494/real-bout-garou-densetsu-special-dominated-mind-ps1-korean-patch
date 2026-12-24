"""인물 이름·BGM 제목 그림(8bpp, 13+7k). 176x80으로 펴서 고친 뒤 되접는다"""
import numpy as np,build as B
from PIL import Image,ImageDraw
from scipy import ndimage as ND
from tims import rgb
NAME={2:'히가시  죠',3:'시라누이 마이',5:'모치즈키 소카쿠',10:'야마자키 류지',11:'진  숭  수',12:'진  숭  뢰'}
G=B.FD+'NanumSquareNeo-dEb.ttf';H=B.HANE
# (글, 글꼴, 크기, x0,y0,x1,y1, 색을 가져올 범위 또는 None=같은 칸)
BGM={0:[('「쿠리와 언제까지나」',G,22)],1:[('「 뇌 파 도 」',H,25)],2:[('「태국 남부에 전해진 SP의 시」',H,22)],3:[('「마이마이큥~」',G,23)],4:[('「기스에 간장」',G,24)],
 6:[('「 꿀 맛 」',G,24)],7:[('「둥치카!!치!!치!!」',G,22)],14:[('「서울임다♪」',H,24)],15:[('「런던 행진곡」',H,24)],16:[('「엣취! 후우우우」',G,22)],
 17:[('「중국 4천 년의 역사란',G,13,0,48,176,64),('무엇인가 Ⅱ」',G,13,0,64,176,80)],18:[('「소와 노닐며」',H,24)],21:[('어 릿 광 대',G,26)],
 11:[('판도라의 상자에서',H,14,0,48,111,64),('제3번',H,13,0,64,111,80),('「결단」',H,26,111,48,176,80)]}
BGM[12]=BGM[11]
def asm(i): return np.concatenate([np.concatenate([i[0:40],i[80:120]],1),np.concatenate([i[40:80],i[120:160]],1)],0)
def dis(a): return np.concatenate([a[:40,:88],a[40:,:88],a[:40,88:],a[40:,88:]],0)
def fitink(text,fn,W,Hh,shear):
    """원본 글자 상자(W x Hh)를 채우는 글자 농도. 짧으면 자간을 벌리고 길면 가로를 줄인다"""
    big=80;f=B.font(fn,big);G=[];gap=0
    for c in text.replace('  ',' '):
        if c==' ': gap+=1;continue
        w=int(f.getlength(c))+8;im=Image.new('L',(w,130));ImageDraw.Draw(im).text((4,10),c,font=f,fill=255);a=np.asarray(im,float)/255
        k=np.nonzero(a.max(0)>.2)[0];G.append((a[:,k[0]:k[-1]+1],gap));gap=0
    al=np.concatenate([g for g,_ in G],1);r=np.nonzero(al.max(1)>.2)[0];r0,r1=r[0],r[-1]+1;h=r1-r0;s=Hh/h
    Wn=(W-abs(shear)*Hh)/s;base=[(0 if i==0 else 7+18*g) for i,(_,g) in enumerate(G)];tot=sum(g.shape[1] for g,_ in G)+sum(base)
    n=len(G)-1;ex=min(55,max(0,Wn-tot)/max(1,n+.7*sum(g for _,g in G)))
    X=0;P=[]
    for i,((g,sp),b) in enumerate(zip(G,base)): X+=b+(ex*(1+.7*sp) if i else 0);P.append((int(X),g));X+=g.shape[1]
    o=np.zeros((h,int(X)+2))
    for x,g in P: o[:,x:x+g.shape[1]]=np.maximum(o[:,x:x+g.shape[1]],g[r0:r1])
    w=min(int(round(o.shape[1]*s)),int(W-abs(shear)*Hh))
    g=np.asarray(Image.fromarray((o*255).astype('u1')).resize((w,Hh),Image.LANCZOS),float)/255
    if shear:
        q=int(Hh*shear)+1;im=Image.fromarray((np.pad(g,((0,0),(0,q)))*255).astype('u1'));g=np.asarray(im.transform(im.size,Image.AFFINE,(1,shear,-Hh*shear,0,1,0),Image.BICUBIC),float)/255
    return g
def draw(a,pal,text,fn,size,box,shear=0,sh=(2,2),src=None):
    x0,y0,x1,y1=box;w,h=x1-x0,y1-y0;o=a[y0:y1,x0:x1].copy();C=pal[o].astype(int)
    lum=C.max(-1);sat=lum-C.min(-1)
    m=(lum>110)&((sat>45)|(lum>190))
    if m.sum()<30: m=lum>90
    R=np.nonzero(m.sum(1)>1)[0];K=np.nonzero(m.any(0))[0];X,Y=K[0],R[0];bw,bh=K[-1]+1-X,R[-1]+1-Y   # 원본 글자 상자
    bh=min(bh,h-Y-(1 if h>20 else 0));bw=min(bw,w-X-1)
    m2=ND.binary_erosion(m);m=m2 if m2.sum()>40 else m
    d,(iy,ix)=ND.distance_transform_edt(~m,return_indices=True)   # 가장 가까운 원본 글자 색
    fill=C[iy,ix]
    g=fitink(text,fn,bw,bh,shear);gh,gw=g.shape;X+=max(0,(bw-gw)//2)
    A=np.zeros((h,w));A[Y:Y+gh,X:X+gw]=g[:,:w-X]
    S=np.zeros((h,w));S[sh[1]:,sh[0]:]=A[:h-sh[1],:w-sh[0]]
    halo=np.clip(ND.gaussian_filter(np.maximum(S,A),1.0)*1.6,0,1)
    out=np.zeros((h,w,3));out+=(halo*70)[...,None];out*=(1-S*.75)[...,None]
    out=out*(1-A[...,None])+fill*A[...,None]
    P=pal.astype(int);dd=((out[:,:,None,:]-P[None,None])**2).sum(-1);q=dd.argmin(-1)
    q[(halo<.12)&(A<.05)]=o[0,0] if False else 0
    a[y0:y1,x0:x1]=q
def run(p,k):
    a=asm(p.ix);pal=rgb(p.t['clut'].reshape(-1)[:256])
    if k in NAME: draw(a,pal,NAME[k],H,34,(0,0,176,48),.22,(3,3))
    for e in BGM.get(k,[]): draw(a,pal,*e[:3],tuple(e[3:]) or (0,48,176,80))
    if k==10:
        C=pal[a[48:80]].astype(int);r=(C[...,0]>150)&(C[...,1]<90)&(C[...,2]<90);xs=np.nonzero(r.sum(0)>1)[0];x0,x1=xs[0]-1,xs[-1]+2
        for t,y0,y1 in (('시로',48,64),('쿠니',64,80)): draw(a,pal,t,G,15,(x0,y0,x1+1,y1),0,(1,1))
    p.ix=dis(a)
