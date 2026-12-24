"""play.py 포트 동작... : r60=60프레임 / 버튼 / shot / save:x load:x / w:주소=값 / until 대신 fight:초 (치트 전투) 결과는 work/out포트.png"""
import os,sys,time,random;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
import numpy as np
P1,P2=0x8019b5bd,0x8019b6f5
class Play:
    def __init__(s,port,tag=None): s.e=Emu(port);s.p=port;s.S=[];s.K=[];s.dd='dd' in sys.argv;s.tag=tag or str(port);random.seed(7)
    def shot(s):
        p='work/_%s_%d.png'%(s.tag,len(s.S));s.e.shot(p);im=Image.open(p).convert('RGB');k=np.asarray(im.resize((40,24)),int)
        if s.dd and (k.max()<40 or any(abs(k-q).mean()<9 for q in s.K[-6:])): return   # 검은 화면·거의 같은 화면은 뺀다
        s.K.append(k);s.S.append(im)
    def w(s,a,v): s.e(cmd='write',addr='%x'%a,hex='%02x'%v)
    def hold(s,b,n): s.e(cmd='buttons',hold=b);s.e.run(n)
    def hud(s):
        """왼쪽 체력 막대가 보이는가(영상 중에 버튼을 눌러 넘기지 않으려고)"""
        X=(113,122,132) if os.environ.get('WIDE') else (92,105,118);v=s.e(cmd='px',at=[(x,y) for y in (25,26,27) for x in X])['v']
        return len(v)==9 and len(set(v[:3]+v[6:]))==1 and len(set(v[3:6]))==1 and v[3]>v[0]>0
    def fight(s,sec,every=60,idle=0,lose=False):
        """sec초 동안 자동 전투. 상대가 쓰러진 뒤에는 뒤로 막기(화이트의 마지막 총). idle=전투 밖에서 버튼을 누르지 않음"""
        T=time.time();i=0;z=0;last=-999;n=0
        while time.time()-T<sec:
            a=s.e.read(P1,2);b=s.e.read(P2,2);f=a[1]==192 and b[1]==192 and s.hud()
            if n-last>=every: s.shot();last=n
            if f and not lose and 0<a[0]<192: s.w(P1,192)
            if f and b[0]>2: s.w(P2,1)
            if f and a[0]>0 and b[0]>0 and not lose:
                z=0;b=random.choice([['right'],['right','b'],['right','y'],['a'],['b'],['up','right'],['down','b'],['left'],['left','b']]);s.hold(b,7);s.hold([],3);n+=10
            elif f and b[0]==0 and z<70: z+=1;s.hold(['left'],8);n+=8
            else: s.hold([],20);n+=20
        s.hold([],1)
    def do(s,A):
        for a in A:
            if a[0]=='r' and a[1:].isdigit(): s.e.run(int(a[1:]))
            elif a[:5]=='save:': s.e(cmd='save',path='work/%s.st'%a[5:])
            elif a[:5]=='load:': s.e(cmd='load',path='work/%s.st'%a[5:]);s.e.run(2)
            elif a=='shot': s.shot()
            elif a[:2]=='w:': k,v=a[2:].split('=');s.e(cmd='write',addr=k,hex=v)
            elif a[:6]=='fight:': q=a[6:].split(',');s.fight(float(q[0]),*(int(x) for x in q[1:]))
            elif a[:2]=='2:': s.e(cmd='buttons2',hold=[a[2:]]);s.e.run(4);s.e(cmd='buttons2',hold=[]);s.e.run(24)
            elif a=='ram': open('work/%s.ram'%s.tag,'wb').write(s.e.read(0x80000000,0x200000))
            elif a=='dd': pass
            else: s.e.tap(a,4,24)
        s.sheet()
    def sheet(s,n=6,w=310,h=213):
        if not s.S: return
        c=Image.new('RGB',(n*w,(len(s.S)+n-1)//n*h))
        for i,x in enumerate(s.S): c.paste(x.resize((w-4,h-4),Image.LANCZOS),(i%n*w,i//n*h))
        c.save('work/out%s.png'%s.tag);print(s.tag,len(s.S))
if __name__=='__main__': Play(int(sys.argv[1])).do(sys.argv[2:])
