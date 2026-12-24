"""인물 배경 이야기(그림 14·16+7k)와 프로필(18+7k)"""
import build as B,numpy as np
FN,SZ=B.HANB,15
def edge(a):
    """16픽셀 줄마다 글자의 맨 위·맨 아래 → 가운데값"""
    r=[]
    for y in range(0,a.shape[0]-15,16):
        k=np.nonzero((a[y:y+16]!=0).any(1))[0]
        if len(k)>9: r.append((k[0],k[-1]))
    return np.median(np.array(r),0) if r else None
def fit(p,f):
    """f(dy)로 그려 보고 원본 줄과 위·아래가 같은 쪽으로 어긋나면 1픽셀 옮겨 다시 그린다"""
    z=p.ix.copy();f(0);u,v=edge(p.o),edge(p.ix)
    if u is None or v is None: return
    d=u-v
    if d.min()>=.5 or d.max()<=-.5: p.ix[:]=z;f(1 if d.min()>0 else -1)
def wrap(par,W):
    ind=0 if par[0] in '^' else 14
    for z in ('텅 푸 루','혼 푸','블루 마리'): par=par.replace(z,z.replace(' ','\x01'))   # 이름이 줄 끝에서 갈라지지 않게
    par=par.lstrip('^');f=B.font(FN,SZ);out=[];cur='';x=ind
    for w in par.split(' '):
        w=w.replace('\x01',' ');n=(cur+' '+w) if cur else w
        if x+f.getlength(n)<=W: cur=n
        else:
            if not cur: raise SystemExit('긴 낱말 '+w)
            out.append((x,cur));x=0;cur=w
    out.append((x,cur));return out
def run(T):
    S={};k=None
    for l in B.lines('story.txt'):
        if l[0]=='=': k=int(l[1:].split()[0]);S[k]=[]
        else: S[k].append(l)
    for k in range(22):
        a,b=T[14+7*k],T[16+7*k]
        n0=sum(bool(a.o[y*16:y*16+16].any()) for y in range(16));n1=sum(bool(b.o[y*16:y*16+16].any()) for y in range(16))
        L=[x for p in S[k] for x in wrap(p,253)]
        print('이야기',k,'원본 %d+%d줄 → %d줄'%(n0,n1,len(L)),'초과!' if len(L)>n0+n1 else '')
        a.ix[:]=0;b.ix[:]=0
        def body(p,M):
            def f(dy):
                for y,(x,t) in enumerate(M[:16]): p.put(t,x,y*16,256-x,16,FN,SZ,'L',clear=False,gain=1.2,dy=dy)
            fit(p,f)
        body(a,L[:n0]);body(b,L[n0:])
def profile(T,P):
    for k in range(22):
        p=T[18+7*k];assert len(P[k])==15,k
        def f(dy):
            for i,t in enumerate(P[k]):
                if t!='-':
                    h=min(16,p.ix.shape[0]-i*16);p.put(t,0,i*16,240,h,FN,SZ,'L',gain=1.2,maxw=196,dy=dy)
        fit(p,f)
