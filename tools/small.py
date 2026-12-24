"""커맨드 표·메뉴·메모리카드 문구·일시정지·프랙티스·난입 대사 그림"""
import json,struct,numpy as np,build as B
from PIL import Image,ImageDraw
from scipy import ndimage as ND
SEG=json.load(open('tools/segs.json'))
COND={'e69513':'모아','6b7153':'모아','9412c6':'다운 시','3701be':'다운 시','1fa795':'공중','cc69b1':'공중','42e398':'연타','20652b':'가드 시','cddb3e':'/','969a05':'기상 시','0e211b':'기상 시',
 'f22b4f':'공중 벽에서','73c59c':'상대 근처 한 바퀴','9de10d':'바이슨 후','3383c0':'던지는 순간','dc952a':'스웨이 후','998905':'대시 중','a78725':'점프 중','17cf96':'상대 근처에서'}
CIRC={(6,8),(8,0),(8,6),(8,8),(8,9),(14,4),(15,3),(18,6)}   # 이름 옆에 ①~④가 붙는 줄
AT={}
for k,v in SEG.items():
    if k in COND:
        for f,i,y,a,b in v: AT.setdefault((f,i),[]).append((y,a,b,k))
def cmd(p,names,h,bg):
    """기술표 한 장. bg=1: CMD.BIN(왼쪽 바탕 1), 0: OPT.BIN"""
    i=p.idx;f='CMD' if bg else 'OPT';ch=i if bg else (i-19)//7;off=0 if bg else B.MOV[ch][1]
    rows=p.o.shape[0]//16
    for r,t in enumerate(names):
        if r>=rows: break
        y=r*16;o=p.o[y:y+16];c=(ch,r+off) in CIRC;sv=None
        if c:
            cols=np.nonzero((o[:,:128]!=bg).any(0))[0];e=cols[-1]+1;s=e-1
            while (o[:,s-1]!=bg).any(): s-=1
            assert 9<=e-s<=13,(ch,r,s,e);sv=o[:,s:e].copy();keep=s
        assert not(r and not (p.o[y:y+16,:128]!=bg).any()),(f,i,r,t)
        p.ix[y:y+16,0:128]=bg
        w=p.put(t,10,y,(100 if c else 118),16,B.NEO,12,'L',2,15,bg,clear=False)
        if c:
            x=keep if bg else 10+w+5
            p.ix[y:y+16,x:x+sv.shape[1]]=sv
    for y,a,b,k in AT.get((f,i),[]):
        if y>=rows: continue
        if k=='17cf96': a+=26
        if k=='73c59c': b-=9
        p.ix[y*16:y*16+16,a:b]=0
        p.put(COND[k],a,y*16,b-a,16,B.NEO,11,'L' if a<=132 else 'C',2,6,0,clear=False,gain=1.3)
def hi(p,x,y,w,h):
    n=np.bincount(p.o[y:y+h,x:x+w].ravel(),minlength=16);return 14 if n[14]>n[15]*2 else 15
REPACK=((0x1d,80),(0x1d,192),(0x1e,0),(0x1e,96),(0x1e,112),(0x1e,224))   # 원래 폭에 한글이 다 안 들어가는 줄
def repack(O,T,P,TB):
    """필살기 선택 화면의 기술 조각: 같은 줄 안에서 한글 폭에 맞게 다시 배치하고, 뒤에 약/강 등이 붙는 이름은 폭을 글자에 맞춘다"""
    M={}
    for l in B.lines('menu.txt'):
        n,t=l.split('=');M[int(n)]=t[:-2] if t[-2:] in (' L',' R',' C') else t
    base=0x801d235c;S=set();q=TB+0x801d30f0-base
    for c in range(21):
        a=TB+struct.unpack_from('<I',O,q+c*4)[0]-base
        for r in range(O[TB+0x801d3828-base+c]):
            t=[(x-base)//4 for x in struct.unpack_from('<3I',O,a+r*12) if x];S|=set(t[:-1])
    W=lambda n:B.ink(M[n],B.NEO,12).shape[1]
    for tp,v in REPACK:
        R=sorted((O[TB+n*4+1],n) for n in range(82,254) if O[TB+n*4+2]==v and O[TB+n*4+3]==tp)
        assert R and all(n in M for _,n in R),(tp,v,R)
        x=R[0][0];end=R[-1][0]+O[TB+R[-1][1]*4];p=T[P[tp]];p.ix[v:v+16,x:end]=p.o[v,x]
        for i,(_,n) in enumerate(R):
            w=W(n)+1+(5 if n in S else 0)
            if i==len(R)-1 and 255<x+w<=259: w=255-x   # 끝 좌표가 256이면 깨진다. 마지막 조각만 조금 좁힌다
            O[TB+n*4:TB+n*4+2]=bytes((w,x));x+=w
        assert x<=255,(hex(tp),v,x);print('다시 배치',hex(tp),v,[M[n] for _,n in R],x)
    return S
def menus(O,T):
    P={0xf:3,0x1c:9,0x1f:10,0xa:12,0x1d:7,0x1e:8};TB=0x6c7c
    S=repack(O,T,P,TB)
    for i,t in enumerate(('싱글 모드','VS 모드','서바이벌','프랙티스','옵션')): T[3].put(t,0,i*16,80,16,B.NEOH,14)
    for l in B.lines('menu.txt'):
        n,t=l.split('=');n=int(n);al='C'
        if t[-2:] in (' L',' R',' C'): t,al=t[:-2],t[-1]
        w,u,v,tp=O[TB+n*4:TB+n*4+4];p=T[P[tp]]
        fn,sz=(B.NEO,12)
        if tp==0xa: fn,sz=(B.NEOH,14 if n==65 else 15) if n<=68 else (B.NEOH,13)
        if n in (254,255): sz=11   # × 표와 붙지 않게
        h=min(16,p.ix.shape[0]-v);mw=None
        pw=min(w,p.ix.shape[1]-u)
        x=p.put(t,u,v,pw,h,fn,sz,al,2 if tp in (0x1d,0x1e) else 1,hi(p,u,v,pw,h),pad={57:2,254:0,255:1}.get(n,1) if al!='C' else 0,maxw=mw,dy=-1 if tp in (0x1d,0x1e) else 0,gain=1.7 if n==65 else 1.15)
        if n in S: O[TB+n*4]=min(w,x+6)   # 뒤에 약·강 등이 바로 붙는다
        elif n==183: O[TB+n*4]=min(w,x+3)
    # 표에 없는 조각
    for i,x,y,w,t in ((8,96,160,57,'·슈터'),(8,156,160,56,'·커터'),(8,212,160,44,'·프레스'),(9,137,64,60,'용권신뢰축'),(9,192,80,64,'서머솔트'),(9,0,96,62,'제왕숙명파'),(9,128,80,56,'던지기 콤보'),(10,82,144,38,'카드'),(8,224,32,32,'충파'),(9,0,160,64,'메모리 카드')):
        T[i].put(t,x,y,min(w,T[i].ix.shape[1]-x),16,B.NEO,12,'L',2 if i==8 else 1,pad=1,dy=-1 if i==8 else 0)
    p=T[11];p.ix[:]=0
    for i,t in enumerate(('이 소프트는 현재 개발 중이므로 정상적으로','동작하지 않는 등, 예기치 못한 문제가 발견될 수','있습니다. 만일 오작동 등이 발견되더라도','디스크를 교환해 드릴 수 없으니','양해 바랍니다.')): p.put(t,0,i*16,240,16,B.NEOB,12,'L',pad=1)
    memcard(O,T[10])
    # 두 조각을 잇는 '오토 세이브'와 '오토 세이브하시겠습니까?'와 설정의 '메모리 카드'가 가운데 오도록 코드의 x좌표를 옮긴다(원본 중심과 같게)
    for ad,x0,dx in ((0x801cc270,128,2),(0x801cd118,128,-5),(0x801cd140,160,-4),(0x801cd200,104,-17),(0x801cd218,136,-16),(0x801cd230,168,-16)):
        o=ad-0x801cb6e0;assert O[o:o+4]==struct.pack('<I',0x34050000|x0),hex(ad)
        O[o:o+4]=struct.pack('<I',0x34050000|x0+dx)
MSG={0x704:'세이브',0x708:'로드',0x70c:'데이터',0x710:'에러',0x714:'포맷',0x718:'하시겠습니까?',0x71c:'하고 있습니다.',0x720:'의 용량이 부족합니다.',0x724:'완료했습니다.',0x728:'가 발생했습니다.',0x72c:'를 찾을 수 없습니다.',
 0x730:'가 꽂혀 있지 않습니다.',0x734:'덮어써도 괜찮겠습니까?',0x738:'를 빼지 마십시오.',0x73c:'다른',0x740:'로 바꾸시겠습니까?',0x748:'하지 않습니다.',0x750:'가',0x754:'되어 있지 않습니다.',0x760:'메모리 카드',
 0x764:'파일을 만들고 있습니다.',0x770:'가 교체되었습니다.',0x774:'을 중지합니다.',0x778:'액세스',0x77c:'확인하고 있습니다.'}
GAPB={0x70c,0x710,0x724,0x760}       # 앞말과 띄우는 조각
def memcard(O,p):
    D=0x547c0-0x1e173c;S={};fixed={0x704,0x708,0x760}   # 메뉴 표와 같이 쓰는 자리는 그대로
    free=[[0,80,248],[0,96,255],[0,112,248],[0,128,200],[128,144,0],[0,160,240],[0,176,208],[0,192,240],[0,224,144],[0,240,255],[0,0,96],[176,64,72],[160,144,95]]
    free=[f for f in free if f[2]]
    for k in MSG:
        w,u,v,_=O[k-0x700+0x1e1700+D:][:4]
        if k not in fixed: p.ix[v:min(v+16,255),u:u+w]=0
        S[k]=[w,u,v]
    W={k:min(248,max(4,B.ink(t,B.NEO,12).shape[1]+1)) for k,t in MSG.items()}
    for k in sorted(set(MSG)-fixed,key=lambda k:-W[k]):
        f=min((f for f in free if f[2]>=W[k]),key=lambda f:f[2]-W[k],default=None)
        assert f,(k,W[k],free);S[k]=[W[k],f[0],f[1]];f[0]+=W[k]+2;f[2]-=W[k]+2
    for k,t in MSG.items():
        w,u,v=S[k];h=min(16,255-v)
        if k in fixed: w=S[k][0]
        x=p.put(t,u,v,min(w,255-u),h,B.NEO,12,'L')
        if k in fixed: W[k]=min(w,x+1)
        o=k-0x700+0x1e1700+D;O[o:o+3]=bytes((W[k],u,v))
        if k==0x718: O[0x6c7c+58*4:0x6c7c+58*4+3]=bytes((W[k],u,v))   # 메뉴 표도 같은 그림을 쓴다
    # 위치표
    L=[struct.unpack_from('<II',O,0x1e1828+D+i*8) for i in range(90)];pos=[struct.unpack_from('<HH',O,0x1e1780+D+i*4) for i in range(41)]
    for R in range(9):   # 가운데에서 벗어나는 폭을 0부터 늘려 41칸에 들어가는 가장 작은 값을 쓴다
        new={(104,96):0,(200,96):1};out=[];i=0
        while i<90:
            j=i
            while L[j][1]&0xfff not in (0x768,0x76c):j+=1   # 경고 아이콘 또는 끝표식까지가 한 문구
            end=L[j][1]&0xfff==0x768;g=L[i:j if end else j+1];s=[(b&0xffffff)-0x1e1000 for a,b in g]
            if s==[0x758] or s==[0x75c]: out+=[(0 if s[0]==0x758 else 1,g[0][1])]
            else:
                y=pos[((g[0][0]&0xffffff)-0x1e1780)//4][1]
                t=[k for k in s if k!=0x76c];x=0;xs=[]
                for n,k in enumerate(t):
                    if n and k in GAPB: x+=3+(t[n-1]==0x704)   # 조각 끝 여백 1을 더해 4픽셀. '세이브'는 끝 여백이 없다
                    if n and k==0x714 and t[n-1]==0x750: x+=1
                    xs.append(x);x+=W[k]
                ic=0x76c in s;c=round(160-x/2+(12 if ic else 0))
                # 위치 칸이 모자라지 않게 이미 쓴 좌표와 가장 많이 겹치는 시작점(±R픽셀)을 고른다
                use=lambda x0:[(x0-24 if k==0x76c else x0+xs[t.index(k)],y) for k in s]
                x0=min(range(c-R,c+R+1),key=lambda q:(sum(P not in new for P in use(q)),abs(q-c)))
                for k,(a,b) in zip(s,g):
                    X=(x0-24 if k==0x76c else x0+xs[t.index(k)],y)
                    if X not in new: new[X]=len(new)
                    out.append((new[X],b))
            if end: out.append((41,L[j][1]))
            i=j+1
        if len(new)<=41: break
    assert len(new)<=41,len(new)
    for (x,y),n in new.items(): struct.pack_into('<HH',O,0x1e1780+D+n*4,x,y)
    for n,(a,b) in enumerate(out):
        struct.pack_into('<II',O,0x1e1828+D+n*8,0x801e1780+a*4,b)
    print('메모리카드 위치 칸',len(new),'허용폭',R)
def psel(p):
    f=B.NEO
    for y,t in ((136,'펀치'),(152,'킥'),(168,'강공격'),(184,'도발')): p.put(t,64,y,38,16,f,12,'L',pad=1)
    for i in range(4):
        y=136+16*i;p.put('필살기 버튼',158,y,72,16,f,12,'L',pad=1)
    for x,y,w,t in ((0,184,64,'커맨드 표'),(0,200,64,'컨트롤러'),(64,200,104,'리셋하시겠습니까?'),(0,216,80,'버튼 설정'),(80,216,72,'라운드 재시작'),(152,216,96,'타이틀 화면으로'),(0,232,104,'캐릭터 변경'),(104,232,72,'버튼으로 복귀'),(176,232,72,'이전 화면으로')):
        p.put(t,x,y,w,16,f,12,'C')
def game(p):
    for x,y,w,t in ((0,0,87,'CPU 컨트롤'),(87,0,56,'액션'),(0,16,64,'서기'),(64,16,64,'점프'),(0,32,64,'앉기'),(64,32,64,'필살기 공격'),(0,48,31,'가드'),(32,48,48,'통상 공격'),(80,48,72,'이전 화면으로')): p.put(t,x,y,w,16,B.NEO,12,'C')
SV={2:'난입이다~!/절대로/안 질 거야!',3:'정말 강하네/이번엔/나랑/붙어 줘!',4:'부탁이야!/부탁이야!/한 번 더!/한 번 더!',5:'후후후··/내가/놀아/줄게',6:'강하네/이번엔 날/시험해 봐',7:'한 번 더/부탁해도/될까?',8:'핫핫하~!/저와/배틀해/주세요~!',9:'당신/강하네요/저도/강해요!',
 10:'원 스 모어/플리즈!!',11:'미안합니데이/난입해도/되겠십니까?',12:'좋아/이번엔 제가/하고/싶은데요··',13:'그게 아이고/그게 아이고/다음엔 진짜!/다음엔 진짜!!'}
def sval(T):
    for i,s in SV.items():
        p=T[i];L=s.split('/');o=p.o;p.ix=o.copy()
        n=max(r for r in range(4) if o[r*24:r*24+18].any())+1
        assert n==len(L),(i,n,len(L))
        p.ix[:]=0
        for r,t in enumerate(L):
            # 원본처럼 1픽셀 획: 1비트로 그리고, 글자 몸통 아래를 칸의 14번째 줄에 고정
            def bit(t):
                im=Image.new('L',(140,32));d=ImageDraw.Draw(im);d.fontmode='1';d.text((4,4),t,font=B.font(B.FD+'NanumSquareNeo-aLt.ttf',15),fill=255);return np.asarray(im)>0
            b=bit(t);bot=np.nonzero(bit('난를합').any(1))[0][-1];ys=np.nonzero(b.any(1))[0];x0=np.nonzero(b.any(0))[0][0]
            H,W=p.ix.shape;a=np.zeros((H,W),bool);yy,xx=np.nonzero(b);Y=yy-bot+14;X=xx-x0+1
            assert Y.min()>=0 and Y.max()<=15 and X.max()<W-1,(t,Y.min(),Y.max(),X.max())
            a[r*24+Y,X]=True
            e=ND.binary_dilation(a,np.ones((3,3)))&~a
            p.ix[e]=1;p.ix[a]=2
