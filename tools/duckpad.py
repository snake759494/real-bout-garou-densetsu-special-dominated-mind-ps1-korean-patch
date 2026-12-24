"""DuckStation의 GDB 서버로 게임의 패드 읽기를 가로채 조작한다(이 빌드는 보이지 않는 창에서 패드 키가 안 먹음).
duckpad.py 포트 명령… : patch / 버튼+버튼*초 / s초 / w:주소=값(hex) / shot(work/duck.cmd로 hid.py에 부탁) / fight:초"""
import socket,sys,time,os,random
B=dict(l2=0,r2=1,l1=2,r1=3,tri=4,o=5,x=6,sq=7,select=8,start=11,up=12,right=13,down=14,left=15)
class G:
    def __init__(s,p): s.c=socket.create_connection(('127.0.0.1',p),5);s.c.settimeout(5);s.b=b'';s.run=None
    def raw(s,t): s.c.sendall(b'$'+t.encode()+b'#%02x'%(sum(t.encode())&255))
    def rep(s):
        while 1:
            i=s.b.find(b'$');j=s.b.find(b'#',i)
            if i>=0 and j>=0 and len(s.b)>=j+3: r=s.b[i+1:j].decode('latin1');s.b=s.b[j+3:];s.c.sendall(b'+');return r
            d=s.c.recv(4096)
            if not d: raise EOFError
            s.b+=d
    def cmd(s,t): s.raw(t);return s.rep()
    def halt(s): s.c.sendall(b'\x03');return s.rep()
    def go(s): s.raw('c')
    def poke(s,L):
        s.halt();r=[s.cmd('M%x,%x:%s'%(a,len(v)//2,v)) for a,v in L];s.go();return r
    def peek(s,a,n): s.halt();r=s.cmd('m%x,%x'%(a,n));s.go();return r
K=0x8005c898
if __name__=='__main__':
    g=G(int(sys.argv[1]));print('?',g.cmd('?'),flush=True);g.go()
    def pad(v): g.poke([(K,v.to_bytes(2,'little').hex())])
    def press(k,t):
        pad(sum(1<<B[x] for x in k.split('+')) if k else 0);time.sleep(t);pad(0);time.sleep(.15)
    for c in sys.argv[2:]:
        if c=='patch':  # lui v0,0x8006 / lhu t6,-0x3768(v0) / nop…
            print(g.poke([(K,'00000000'),(0x80011744,''.join(x.to_bytes(4,'little').hex() for x in (0x3c028006,0x944ec898,0,0,0,0,0)))]),g.peek(0x80011744,8))
        elif c[0]=='s' and c[1:].replace('.','').isdigit(): time.sleep(float(c[1:]))
        elif c[:2]=='w:': a,v=c[2:].split('=');print(g.poke([(int(a,16),v)]))
        elif c[:2]=='r:': print(c,g.peek(int(c[2:],16),16))
        elif c=='shot': open('work/duck.cmd','w').write('shot');time.sleep(3)
        elif c[:6]=='fight:':
            T=time.time()
            while time.time()-T<float(c[6:]): press(random.choice(['right','right+x','right+sq','o','x','down+x','left','up+right','sq','right+o']),.12)
        else: k,_,t=c.partition('*');press(k,float(t or .12))
    g.halt();g.raw('D')
