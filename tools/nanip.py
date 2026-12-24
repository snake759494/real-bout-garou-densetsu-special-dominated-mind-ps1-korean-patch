"""서바이벌 난입 대사 12종을 모두 띄워 work/fz포트_번호.png로 저장: nanip.py 포트 제한초 [상태]. 새로 켠 에뮬이면 상태 없이. 와이드판은 WIDE=1"""
import sys,time,random,shutil,struct;sys.path.insert(0,'tools')
from play import Play,P1,P2
import numpy as np
p=int(sys.argv[1]);lim=float(sys.argv[2]);P=Play(p,'i%d'%p);e=P.e;random.seed(p)
def pic():
    P.S=[];P.dd=False;P.K=[];P.shot();return P.S[0]
def bub(i):
    a=np.asarray(i,int);return (abs(a[20:140,20:160]-178).max(2)<14).mean()>.35 and a[200:225,300:340].max()<40
if len(sys.argv)>3: e(cmd='load',path='work/%s.st'%sys.argv[3]);e.run(2)
else:
    for w in (600,600): e.run(w)
    for w in (60,60,120,90): e.tap('start',4,w)
    e.tap('down',4,24);e.tap('down',4,44);e.tap('a',4,420);e.tap('a',4,60);e.tap('a',4,60);e.tap('a',4,60)
T=time.time();w=0;st=False;ok=False
while time.time()-T<lim and not ok:
    a=e.read(P1,2);b=e.read(P2,2);f=a[1]==192 and b[1]==192 and P.hud()
    if f:
        st=False
        if 0<a[0]<192: P.w(P1,192)
        if b[0]>1: P.w(P2,1)
        P.hold(random.choice([['right'],['right','b'],['right','y'],['a'],['b'],['down','b'],['left','b']]),7);P.hold([],3)
    else:
        if not st: st=True;e(cmd='buttons',hold=[]);e(cmd='save',path='work/iv%d.st'%p);w+=1;print('밖',w,round(time.time()-T),flush=True)
        e.run(10)
        if bub(pic()): ok=True;print('난입',flush=True);shutil.copy('work/iv%d.st'%p,'work/pre%d.st'%p)
if not ok: sys.exit('못 찾음')
for n in range(12):   # 12종 강제
    g,v=divmod(n,3);e(cmd='load',path='work/pre%d.st'%p)
    e(cmd='write',addr='8004c4f0',hex=struct.pack('<I',0x34020000|g).hex());e(cmd='write',addr='801a209e',hex=struct.pack('<H',(0,(g+1)%4+1,g+1)[v]).hex())
    e(cmd='save',path='work/_f%d.st'%p);e(cmd='load',path='work/_f%d.st'%p)
    for t in range(110):
        e.run(10)
        if bub(pic()): break
    e.run(30);pic().save('work/fz%d_%02d.png'%(p,n));print(n,t,flush=True)
