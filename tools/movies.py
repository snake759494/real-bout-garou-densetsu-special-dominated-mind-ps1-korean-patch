"""동영상 자막 넣기: movies.py [파일...] (빌드 뒤 실행, 해당 영상만 원본에서 복원 후 자막)"""
import sys,os;sys.path.insert(0,'tools')
from multiprocessing import Pool
import movsub2 as M
from iso import Disc
from PIL import ImageFont
import glob
SRC=glob.glob('*(Japan) (Track 01).bin')[0];OUT=SRC.replace('(Japan)','(Korean)')
FN='기본셋/NanumSquareNeo-cBd.ttf'
def load():
    D={};k=None
    for l in open('work/tr/movie.txt',encoding='utf8'):
        l=l.strip()
        if not l or l[0]=='#': continue
        if l[0]=='@': k=l[1:];D[k]=[];continue
        a,b,t=l.split(' ',2);D[k].append((float(a),float(b),t.split('|')))
    return D
def job(x):
    n,l,k,ev=x
    E=[]
    for a,b,t in ev:
        sz=16
        if t[0][0]=='{': sz=int(t[0][1:3]);t=[t[0][4:],*t[1:]]   # {13}글 = 작은 글자(제목·끝)
        while max(ImageFont.truetype(FN,sz).getlength(z) for z in t)>300: sz-=1
        if sz<12: print('작음',n,t,sz)
        ys=[214] if len(t)==1 else [195,215] if sz>14 else [200,217]
        E.append(dict(f0=round(a*15),f1=round(b*15),items=[(z,160,y,sz,FN) for z,y in zip(t,ys)]))
    r=M.process(OUT,l,k,320,240,E);q=M.QS[:];M.QS.clear();return n,r,'q+',round(sum(q)/max(1,len(q)),1),max(q or [0])
def main(only=()):
    D=load();L={n.strip('/'):(l,s//2048) for n,l,s,_,_ in Disc(SRC).walk()}
    J=[(n,*L[n],D[n]) for n in D if not only or n.split('/')[-1] in only]
    with open(SRC,'rb') as s,open(OUT,'r+b') as g:
        for n,l,k,_ in J: s.seek(l*2352);g.seek(l*2352);g.write(s.read(k*2352))
    J=[(n,l,k,[e]) for n,l,k,E in J for e in E]   # 자막 하나씩 나눠 병렬 처리(서로 다른 섹터)
    J.sort(key=lambda j:-sum(b-a for a,b,_ in j[3]))
    with Pool(8) as p:
        for r in p.imap_unordered(job,J): print(*r,flush=True)
if __name__=='__main__': main(sys.argv[1:])
