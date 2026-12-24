"""원본 글자와 한글의 상자(위·아래·왼쪽·오른쪽)를 줄마다 재서 비교: measure.py [파일] [허용오차]"""
import sys;sys.path.insert(0,'tools')
import numpy as np
from tims import find
from scipy import ndimage as N
def blobs(m,gx=9,gy=0):
    d=N.binary_dilation(m,np.ones((2*gy+1,2*gx+1),bool));L,n=N.label(d);R=[]
    for s in N.find_objects(L):
        k=m[s];r=np.nonzero(k.any(1))[0];c=np.nonzero(k.any(0))[0]
        if len(r): R.append((s[0].start+r[0],s[0].start+r[-1]+1,s[1].start+c[0],s[1].start+c[-1]+1))
    return R
def lines(R):
    """같은 줄의 덩어리 묶기"""
    return sorted(R)
def cmp(f,tol=1,show=True):
    a=find(open('work/d/'+f,'rb').read());b=find(open('work/k/'+f,'rb').read());out=[]
    for i,(p,q) in enumerate(zip(a,b)):
        A,B=p['ix'],q['ix']
        if A.shape!=B.shape or (A==B).all(): continue
        D=N.binary_dilation(A!=B,np.ones((3,13),bool))
        bgA=np.bincount(A[D].ravel()).argmax();bgB=np.bincount(B[D].ravel()).argmax()
        # 바뀐 부분만: 배경색(여러 개일 수 있어 열별 최빈)
        X=blobs((A!=bgA)&D);Y=blobs((B!=bgB)&D)
        for y0,y1,x0,x1 in X:
            if y1-y0<6 or x1-x0<8: continue
            C=[z for z in Y if min(z[1],y1)-max(z[0],y0)>.4*(y1-y0) and min(z[3],x1)-max(z[2],x0)>0]
            if not C: out.append((i,(x0,y0,x1,y1),None));continue
            u=(min(z[2] for z in C),min(z[0] for z in C),max(z[3] for z in C),max(z[1] for z in C))
            out.append((i,(x0,y0,x1,y1),u))
    return out
if __name__=='__main__':
    for f in ([sys.argv[1]] if len(sys.argv)>1 else ['CMD.BIN','P_SEL.BIN','GAME.BIN','SVAL.BIN','OPT.BIN']):
        o=cmp(f);print('==',f,len(o))
        from collections import defaultdict
        G=defaultdict(list)
        for i,a,b in o:
            if b: G[i].append((b[1]-a[1],b[3]-a[3],b[0]-a[0],b[2]-a[2]))
        for i,v in G.items():
            v=np.array(v);print(i,'줄',len(v),'위차 %.1f 아래차 %.1f 왼차 %.1f 오른차 %.1f'%tuple(np.median(v,0)),'최대 위아래',abs(v[:,:2]).max(0))
