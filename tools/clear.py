"""clear.py 포트 이름 오른쪽횟수 [이름 횟수 ...] : work/n포트.st(타이틀 메뉴)에서 싱글 모드를 끝까지 치트로 깬다.
전투 밖에서는 버튼을 누르지 않는다. 화면은 work/clr_이름.png, 진행은 work/clr.log"""
import sys,time,random;sys.path.insert(0,'tools')
from play import Play,P1,P2
from PIL import Image
import numpy as np
def one(p,name,k):
    P=Play(p,'c%d'%p);e=P.e;T=time.time();S=[];K=[]
    def log(*a):
        t=' '.join(map(str,(name,round(time.time()-T))+a));print(t,flush=True);open('work/clr.log','a',encoding='utf8').write(t+'\n')
    def snap(force=False):
        P.S=[];P.dd=False;P.K=[];P.shot();i=P.S[0];a=np.asarray(i.resize((40,24)),int)
        if a.max()>40 and (force or all(abs(a-q).mean()>9 for q in K[-5:])): K.append(a);S.append(i.resize((240,180),Image.LANCZOS))
        return a
    e(cmd='load',path='work/n%d.st'%p);e.run(2);title=snap();S.clear();K.clear()
    e.tap('a',4,380);e.tap('up',4,24)   # 첫 입력은 전환 중 무시된다
    for i in range(k): e.tap('right',4,46)
    e.run(50);snap(True);e.tap('a',4,60);e.tap('a',4,60);e.tap('a',4,300)
    n=0;nohud=0;last=-999;wins=0;ko=False;z=0;end=False;fr=0
    while time.time()-T<1500:
        a=e.read(P1,2);b=e.read(P2,2);f=a[1]==192 and b[1]==192 and P.hud()
        if a[1]==192 and b[1]==192 and b[0]==0 and a[0]>0 and not ko and not end: ko=True;wins+=1;log('라운드 승',wins)
        if b[0]>1: ko=False
        if f and not end:
            nohud=0
            if 0<a[0]<192: P.w(P1,192)
            if b[0]>2: P.w(P2,1)
            if a[0]>0 and b[0]>0:
                z=0;P.hold(random.choice([['right'],['right','b'],['right','y'],['a'],['b'],['up','right'],['down','b'],['left'],['left','b']]),7);P.hold([],3);n+=10
            elif b[0]==0 and z<70:
                z+=1;P.hold(['left'],8);n+=8
            else: P.hold([],20);n+=20
            if n-last>=900: snap();last=n
        else:
            e(cmd='buttons',hold=[]);e.run(40);n+=40;nohud+=40
            q=snap() if n-last>=80 else None
            if q is not None: last=n
            if nohud>5000 and not end: end=True;log('엔딩 구간')
            if end:
                fr+=40
                if q is not None and (abs(q-title).mean()<8 or fr>16000): log('끝',fr);break
    c=Image.new('RGB',(8*242,-(-len(S)//8)*182))
    for i,x in enumerate(S): c.paste(x,(i%8*242,i//8*182))
    c.save('work/clr_%s.png'%name);log('화면',len(S))
if __name__=='__main__':
    A=sys.argv[2:]
    for i in range(0,len(A),2): one(int(sys.argv[1]),A[i],int(A[i+1]))
