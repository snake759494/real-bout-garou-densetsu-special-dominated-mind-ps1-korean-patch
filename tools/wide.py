"""16:9 와이드 패치. 화면 전체를 가로 3/4로 줄여 그리고(에뮬레이터가 16:9로 늘림) 배경은 좌우 4줄씩 더 그린다.
wide.py poke 포트 : 실행 중인 에뮬에 써 보기 / build : 디스크·pnach·cht 만들기"""
import sys,struct;sys.path.insert(0,'tools')
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
K=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
def asm(s,a):
    s='.set noreorder\n.set noat\n'+'\n'.join(l.split('#')[0] for l in s.splitlines())
    b,_=K.asm(s,a);return bytes(b)
CODE=0x8005c9c0;ROOM=556          # 게임이 부르지 않는 라이브러리 함수 자리
SHIFT=0x8005c808;SROOM=180
WORLD,FREE=0x108,0x158            # 순서표 번호: 이 앞은 세계(배경·캐릭터), 그 뒤는 고정 화면, FREE부터는 화면 전환 막
# 밀기 = 53 - 카메라*107/범위 : 무대 양 끝이 와이드 화면 양 끝에 맞는다. a0=그리기 묶음
SUB='''
    lui $a2,0x801a
    lw $v1,-0x3d50($a2)      # 주 배경 층의 지도(첫 바이트=열 수)
    lh $v0,-0x3d7a($a2)      # 주 배경 층의 가로 위치
    nop
    lbu $v1,0($v1)
    nop
    sll $v1,$v1,4
    addiu $v1,$v1,-320
    blez $v1,z
    move $a2,$zero
    bgez $v0,c1
    slt $a2,$v1,$v0
    move $v0,$zero
c1: beqz $a2,c2
    ori $a2,$zero,107
    move $v0,$v1
c2: mult $v0,$a2
    mflo $v0
    nop
    nop
    .word 0x0043001a         # div v0,v1
    mflo $v0
    ori $a2,$zero,53
    subu $a2,$a2,$v0
z:  move $v0,$a2
    jr $ra
    sw $v0,0xa90($a0)
'''
# a0 = 순서표 시작. 순서표를 따라가며 가로 좌표를 고친다
MAIN='''
    addiu $t9,$a0,-0x78
    move $t4,$ra
    lw $v0,0xa8c($t9)        # 이번 화면에 배경 층을 그렸는가(BG가 표시)
    lw $t0,0xa90($t9)
    beqz $v0,q9
    sw $zero,0xa8c($t9)
    sw $zero,0xa94($t9)
    lui $t7,0xff
    ori $t7,$t7,0xffff
    lui $t6,0x8000
    move $t3,$a0
n0: lw $t8,0($t3)
    move $t2,$t3
    srl $v1,$t8,24
    bnez $v1,n1
    subu $a1,$t3,$a0
    sltiu $v0,$a1,%d
    beqz $v0,q9              # 화면 전환 막부터는 그대로
    sltiu $v0,$a1,%d
    bnez $v0,n9
    move $t5,$t0
    b n9
    move $t5,$zero
n1: lbu $v0,7($t3)
    ori $v1,$zero,0x2c
    andi $v0,$v0,0xfc
    beq $v0,$v1,f0
    ori $v1,$zero,0x60
    beq $v0,$v1,t0
    ori $v1,$zero,0x64
    bne $v0,$v1,n9
    lui $v1,0x900
    lw $t1,0xa80($t9)        # 글자 스프라이트 -> 사각형
    nop
    sltiu $v0,$t1,432
    beqz $v0,n9
    sll $v0,$t1,2
    addu $v0,$v0,$t1
    sll $v0,$v0,3
    addu $t3,$v0,$t9
    addiu $t3,$t3,0x19bc
    addiu $t1,$t1,1
    sw $t1,0xa80($t9)
    and $a1,$t8,$t7
    or $a1,$a1,$v1
    sw $a1,0($t3)
    nor $v1,$t7,$zero
    and $v0,$t8,$v1
    and $v1,$t3,$t7
    or $v0,$v0,$v1
    sw $v0,0($t2)
    lw $a1,4($t2)            # 색·종류(0x65 -> 0x2d)
    lui $v1,0x3800
    subu $a1,$a1,$v1
    sw $a1,4($t3)
    lhu $a1,8($t2)
    lhu $a2,0x10($t2)
    lhu $v0,0xa($t2)
    lhu $v1,0x12($t2)
    addu $a2,$a1,$a2
    addu $v1,$v0,$v1
    sh $a1,8($t3)
    sh $a2,0x10($t3)
    sh $v0,0xa($t3)
    sh $v0,0x12($t3)
    sh $v1,0x1a($t3)
    sh $v1,0x22($t3)
    lbu $a1,0xc($t2)         # u
    lbu $a2,0x10($t2)
    sb $a1,0xc($t3)
    sb $a1,0x1c($t3)
    addu $a2,$a1,$a2
    srl $v1,$a2,8            # 256 -> 255 (0으로 넘어가지 않게)
    subu $a2,$a2,$v1
    sb $a2,0x14($t3)
    sb $a2,0x24($t3)
    lbu $a1,0xd($t2)         # v
    lbu $a2,0x12($t2)
    sb $a1,0xd($t3)
    sb $a1,0x15($t3)
    addu $a2,$a1,$a2
    srl $v1,$a2,8            # 256 -> 255 (0으로 넘어가지 않게)
    subu $a2,$a2,$v1
    sb $a2,0x1d($t3)
    sb $a2,0x25($t3)
    lhu $v0,0xe($t2)
    lui $a2,0x801a
    sh $v0,0xe($t3)
    lhu $v0,-0x5778($a2)     # 글자 tpage
    ori $a1,$zero,0x200
    andi $v0,$v0,0x1ff
    sh $v0,0x16($t3)
    sh $a1,0xa($t2)          # 원래 스프라이트는 화면 밖으로
f0: lh $v0,8($t3)
    lh $v1,0x10($t3)
    nop
    subu $a1,$v1,$v0
    addiu $a1,$a1,319
    sltiu $a1,$a1,639
    beqz $a1,n9              # 화면 전체를 덮는 막은 그대로
    nop
    bal sq
    nop
    sh $v0,8($t3)
    sh $v0,0x18($t3)
    sh $v1,0x10($t3)
    b n9
    sh $v1,0x20($t3)
t0: lhu $a2,0xe($t3)         # 단색 막대(체력 바탕). 높이 240은 화면 전환 막이라 그대로
    lh $v0,8($t3)
    lh $v1,0xc($t3)
    sltiu $a2,$a2,240
    beqz $a2,n9
    nop
    bal sq
    addu $v1,$v1,$v0
    subu $v1,$v1,$v0
    sh $v0,8($t3)
    sh $v1,0xc($t3)
n9: and $t3,$t8,$t7
    bne $t3,$t7,n0
    or $t3,$t3,$t6
q9: j 0x8005d68c
    move $ra,$t4
'''
SQ='''
sq: subu $v0,$v0,$t5
    subu $v1,$v1,$t5
    sll $a1,$v0,1
    addu $v0,$v0,$a1
    sll $a1,$v1,1
    addu $v1,$v1,$a1
    sra $v0,$v0,2
    sra $v1,$v1,2
    addiu $v0,$v0,40
    jr $ra
    addiu $v1,$v1,40
'''
BG='''
    jal 0x8005c808
    sw $t1,0xa8c($a0)
    lbu $v1,0($t1)
    addiu $v0,$v0,-53
    sll $a2,$v1,4
    addu $t2,$s3,$v0
    addu $t2,$t2,$a2
    srl $a2,$t2,4
    .word 0x00c3001a         # div a2,v1
    andi $t2,$t2,0xf
    subu $s3,$v0,$t2
    sll $v0,$v1,1
    addu $v0,$t1,$v0
    addiu $t2,$v0,2
    mfhi $a2
    sll $a2,$a2,1
    addu $a2,$t1,$a2
    addiu $fp,$a2,2
    b e
    ori $t0,$zero,0x1c
    nop
    nop
    nop
    nop
    nop
    nop
e:
'''
XADD=0x8005c02c;XROOM=236
# 사각형 저장 공간이 432개뿐이라, 배경 타일을 화면마다 99개까지 BIOS 빈 구역(0x8000c000, 0x8000d000)에 옮겨 담는다
ADD='''
    lui $t4,0x801a
    lw $t4,-0x5464($t4)
    nop
    lw $t5,0xa94($t4)
    nop
    sltiu $v0,$t5,99
    beqz $v0,g
    addiu $v0,$t5,1
    sw $v0,0xa94($t4)
    sll $v0,$t5,2
    addu $v0,$v0,$t5
    sll $v0,$v0,3
    lui $v1,0x8000
    ori $v1,$v1,0xc000
    addu $v0,$v0,$v1
    andi $t6,$t4,0x8000
    srl $t6,$t6,3
    addu $v0,$v0,$t6
    addiu $t7,$a1,40
l:  lw $v1,0($a1)
    lw $t8,4($a1)
    addiu $a1,$a1,8
    sw $v1,0($v0)
    sw $t8,4($v0)
    bne $a1,$t7,l
    addiu $v0,$v0,8
    addiu $a1,$v0,-40
    lw $v1,0x28($sp)
    addiu $s0,$s0,-40
    addiu $v1,$v1,-40
    sw $v1,0x28($sp)
g:  j 0x80011138
    nop
'''
def patches():
    P={}
    def put(a,b):
        for i in range(0,len(b),4): P[a+i]=struct.unpack_from('<I',b,i)[0]
    m=asm(MAIN%(FREE*4,WORLD*4)+SQ,CODE);print('훅',len(m),'/',ROOM);assert len(m)<=ROOM;put(CODE,m)
    q=asm(SUB,SHIFT);print('밀기',len(q),'/',SROOM);assert len(q)<=SROOM;put(SHIFT,q)
    x=asm(ADD,XADD);assert len(x)<=XROOM;put(XADD,x);put(0x8004b990,struct.pack('<I',0x0c000000|(XADD&0xfffffff)>>2))
    put(0x80011120,struct.pack('<I',0x0c000000|(CODE&0xfffffff)>>2))
    g=asm(BG,0x8004b6f0);assert len(g)==26*4,len(g);put(0x8004b6f0,g)
    return P
def chk(P):
    """읽기 지연: lw/lh/lb 바로 다음 명령이 그 레지스터를 쓰면 안 된다(PS1 CPU)"""
    for a,w in P.items():
        op=w>>26
        if 32<=op<=37 and a+4 in P:
            r=w>>16&31;n=P[a+4];o=n>>26
            u={n>>21&31}|({n>>16&31} if o in(0,4,5) or o>=40 else set())
            assert r not in u,(hex(a),'읽기 지연')
            b=P.get(a-4,0)
            assert b>>26 not in(1,2,3,4,5,6,7),(hex(a),'분기 지연 칸의 읽기')
NAME='Real Bout Garou Densetsu Special - Dominated Mind (%s)'
WID='Korean, 16-9'
def build():
    import shutil,os
    from iso import Disc
    from cdecc import fix_sector_mode2form1
    P=patches();chk(P);src=NAME%'Korean'+' (Track 01).bin';out=NAME%WID+' (Track 01).bin'
    _,lba,size,_,_=[x for x in Disc(src).walk() if x[0].endswith('SLPM_860.85')][0]
    b=Disc(src).readfile(lba,size);j=Disc(NAME%'Japan'+' (Track 01).bin').readfile(lba,size);n=bytearray(b)
    for a,v in P.items():
        o=a-0x80010000+0x800;assert b[o:o+4]==j[o:o+4],hex(a)       # 한글패치가 손댄 곳과 겹치지 않는다
        n[o:o+4]=struct.pack('<I',v)
    shutil.copyfile(src,out);k=0
    with open(out,'r+b') as g:
        for i in range((size+2047)//2048):
            q=bytes(n[i*2048:i*2048+2048])
            if q==b[i*2048:i*2048+2048]: continue
            g.seek((lba+i)*2352);sec=bytearray(g.read(2352));sec[24:24+len(q)]=q;fix_sector_mode2form1(sec)
            g.seek((lba+i)*2352);g.write(sec);k+=1
    c=open(NAME%'Korean'+'.cue',encoding='utf8',newline='').read()
    open(NAME%WID+'.cue','w',encoding='utf8',newline='').write(c.replace(NAME%'Korean'+' (Track 01)',NAME%WID+' (Track 01)'))
    print('바뀐 섹터',k)
if __name__=='__main__':
    P=patches();chk(P);print('쓰는 워드',len(P))
    if sys.argv[1]=='build': build()
    if sys.argv[1]=='poke':
        from emu import Emu
        e=Emu(int(sys.argv[2]))
        if len(sys.argv)>3: e(cmd='load',path=sys.argv[3]);e.run(2)
        for a,v in P.items(): e(cmd='write',addr='%x'%a,hex=struct.pack('<I',v).hex())
