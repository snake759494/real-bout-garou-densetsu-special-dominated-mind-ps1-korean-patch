"""특전 콘티 그림(OPT.BIN) 풀기/압축. 묶음: 타일 배치 0x600, 크기, 부호표, 오프셋 768칸, 자료(16비트 LE 비트열)"""
import numpy as np,struct
PK=[0x6b000,0xb9000,0xd9000,0x10a800,0x169800,0x1be000];END=[0xb9000,0xd9000,0x10a800,0x169800,0x1be000,0x1e1800]
A={0x0fb0:'r',0x0fbc:'u',0x0fd0:'l',0x1008:'ll',0x1038:'llll',0x1088:'ls',0x10cc:'lss',0x1114:'rr',0x1124:'lssss',0x1174:'rrrr',0x118c:'lssssssss',0x11ec:'rrrrrrrr',0x1214:'lu',0x1254:'rl',0x1290:'rll',0x12c4:'rllll'}
# 실행 파일 0x80010308 의 분기표 순서
def ops(slpm):
    t=struct.unpack_from('<16I',slpm,0x800+0x10308-0x10000);return [A[x-0x80050000] for x in t]
def table(b,o): h=b[o+0x604:o+0x624];return [(h[2*s],h[2*s+1]) for s in range(16)]
def offs(b,o): return [int(x) for x in np.frombuffer(bytes(b[o+0x624:o+0x1224]),'<u4') if x!=0xffffffff]
def sm(v): return v>>4|v&0xf0
def decode(b,p,tab,O,W=80,N=16640):
    C={(l,c):s for s,(c,l) in enumerate(tab) if l};out=bytearray();acc=0;n=0;t=0
    def bits(k):
        nonlocal acc,n,p
        while n<k: acc=acc<<16|b[p]|b[p+1]<<8;p+=2;n+=16
        n-=k;v=acc>>n;acc&=(1<<n)-1;return v
    while len(out)<N:
        c=l=0
        while (l,c) not in C: c=c<<1|bits(1);l+=1
        t=sm(t)
        for z in O[C[l,c]]:
            if z=='l': t=bits(8)
            elif z=='u': t=out[len(out)-W]
            elif z=='s': t=sm(t)
            out.append(t)
    return bytes(out[:N]),p
def encode(d,tab,O,W=80):
    """비트 수가 가장 적은 명령열(뒤에서부터 동적 계획법)"""
    N=len(d);d=bytes(d);S=bytes(sm(v) for v in d);L=[(O[s],l,c) for s,(c,l) in enumerate(tab) if l]
    I=1<<30;best=[I]*(N+1);best[N]=0;ch=[None]*N
    for i in range(N-1,-1,-1):
        for op,l,c in L:
            n=len(op)
            if i+n>N: continue
            ok=1;cost=l;t=S[i-1] if i else -1
            for k,z in enumerate(op):
                v=d[i+k]
                if z=='l': cost+=8;t=v
                elif z=='r':
                    if v!=t: ok=0;break
                elif z=='s':
                    if v!=S[i+k-1]: ok=0;break
                else:
                    if i+k<W or v!=d[i+k-W]: ok=0;break
            if ok and best[i+n]+cost<best[i]: best[i]=best[i+n]+cost;ch[i]=(op,l,c)
    acc=[];i=0
    while i<N:
        op,l,c=ch[i];acc.append(format(c,'0%db'%l))
        for k,z in enumerate(op):
            if z=='l': acc.append(format(d[i+k],'08b'))
        i+=len(op)
    s=''.join(acc);s+='0'*(-len(s)%32);return b''.join(struct.pack('<H',int(s[k:k+16],2)) for k in range(0,len(s),16))
def pages(b,O):
    """[(묶음,쪽,320x416 배열)]"""
    R=[]
    for q,o in enumerate(PK):
        tab=table(b,o);f=offs(b,o)
        for g in range(len(f)//4):
            T=[np.frombuffer(decode(b,o+0x1224+f[g*4+k],tab,O)[0],'u1').reshape(208,80) for k in range(4)]
            a=np.concatenate([np.concatenate(T[:2],1),np.concatenate(T[2:],1)],0)
            R.append((q,g,np.stack([a&15,a>>4],-1).reshape(416,320)))
    return R
def _job(a):
    d,tab,O,q,k=a;r=encode(d,tab,O);assert decode(r+b'\0'*8,0,tab,O)[0]==d;return q,k,r
def _dec(a): return decode(*a)[0]
def _page(a):
    import contedraw as D
    R,q,g=a;T=[np.frombuffer(r,'u1').reshape(208,80) for r in R]
    a=np.concatenate([np.concatenate(T[:2],1),np.concatenate(T[2:],1)],0)
    z=D.draw(np.stack([a&15,a>>4],-1).reshape(416,320),q,g).astype('u1');z=z[:,0::2]|z[:,1::2]<<4
    return [z[k//2*208:k//2*208+208,k%2*80:k%2*80+80].tobytes() for k in range(4)]
def run(b):
    """b(OPT.BIN bytearray)의 콘티를 한글판으로 바꾼다. 타일마다 원래 자리에 들어가면 그대로, 아니면 묶음 전체를 다시 배치"""
    from multiprocessing import Pool
    import pickle,os
    O=ops(open('work/d/SLPM_860.85','rb').read());src=bytes(b);I=[];CF='work/conte_cache.pkl'   # 바뀐 타일만 다시 압축
    C=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
    for q,o in enumerate(PK):
        t=table(src,o)
        for k,f in enumerate(offs(src,o)): p=o+0x1224+f;I.append((q,k,(src[p:p+18000],0,t,O)))
    with Pool(10) as P:
        if 'src' not in C: C['src']=P.map(_dec,[x[2] for x in I],8)
        R={(q,k):r for (q,k,_),r in zip(I,C['src'])};G=[(q,g) for q,o in enumerate(PK) for g in range(len(offs(src,o))//4)]
        Z=P.map(_page,[([R[q,g*4+k] for k in range(4)],q,g) for q,g in G],2)
        J=[(d,table(src,PK[q]),O,q,g*4+k) for (q,g),z in zip(G,Z) for k,d in enumerate(z) if d!=R[q,g*4+k]]
        K=[j for j in J if (j[3],j[0]) not in C]
        for j,(q,k,r) in zip(K,P.map(_job,K,2)): C[q,j[0]]=r
        N=[(j[3],j[4],C[j[3],j[0]]) for j in J]
    pickle.dump(C,open(CF,'wb'))
    over=0
    for q,o in enumerate(PK):
        f=offs(src,o);e=[*f[1:],END[q]-o-0x1224];new={k:r for a,k,r in N if a==q}
        if all(len(r)<=e[k]-f[k] for k,r in new.items()):
            for k,r in new.items(): p=o+0x1224+f[k];b[p:p+e[k]-f[k]]=r+bytes(e[k]-f[k]-len(r)) if k<len(f)-1 else r+src[p+len(r):p+e[k]-f[k]]
            continue
        over+=1;tb=[i for i in range(768) if src[o+0x624+i*4:o+0x628+i*4]!=b'\xff'*4];p=0;body=bytearray()
        for k in range(len(f)):
            r=new.get(k) or src[o+0x1224+f[k]:o+0x1224+e[k]]
            struct.pack_into('<I',b,o+0x624+4*tb[k],len(body));body+=r+bytes(-len(r)%4)
        assert o+0x1224+len(body)<=END[q],(q,len(body));b[o+0x1224:END[q]]=body+bytes(END[q]-o-0x1224-len(body))
    print('콘티: 바꾼 타일',len(J),'재배치 묶음',over)
