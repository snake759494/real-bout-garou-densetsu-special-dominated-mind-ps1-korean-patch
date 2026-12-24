"""타이틀 로고 아래 작은 한글 제목. 로고 마지막 줄(DOMINATED MIND, v208..231)의 네모를 36줄로 늘리고 빈 v232..241 에 쓴다"""
import numpy as np,struct
from PIL import Image,ImageDraw,ImageFont
KT='리얼바웃 아랑전설 스페셜 도미네이티드 마인드'
RAMP=[1,4,6,8,9,10,11,12,15]      # 색 번호: 어두움→흰색(팔레트 8)
def run(O,p):
    f=ImageFont.truetype('기본셋/Galmuri9.ttf',10);im=Image.new('L',(260,20));ImageDraw.Draw(im).text((4,4),KT,font=f,fill=255)
    a=np.asarray(im.crop(im.getbbox()),float)/255;a=np.clip(a*1.35,0,1);h,w=a.shape;assert h<=10 and w<=236,(h,w)
    M=np.zeros((12,240));x=2;M[1:1+h,x:x+w]=a   # 로고 글자 폭(16~231)의 가운데
    e=M.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): e=np.maximum(e,np.roll(M,(dy,dx),(0,1)))
    q=np.array(RAMP)[np.rint(M*8).astype(int)];q[e<.25]=0
    assert not p.ix[232:244,:240].any();p.ix[232:244,:240]=q
    assert O[0x6424:0x6430]==struct.pack('<III',0x340200f0,0x0c0170ef,0xa3a20014)
    struct.pack_into('<I',O,0x6424,0x340224f0);struct.pack_into('<I',O,0x642c,0xa7a20014);print('제목',w,h)
def load(a,b):
    """로딩 화면(NOW LOADING, LDDM 49·50번이 왼쪽·오른쪽 절반) 아래 빈 띠에 한글 제목을 자막처럼"""
    f=ImageFont.truetype('기본셋/Galmuri9.ttf',10);im=Image.new('L',(260,20));d=ImageDraw.Draw(im);d.fontmode='1';d.text((4,4),KT,font=f,fill=255)
    m=np.asarray(im.crop(im.getbbox()))>0;h,w=m.shape;x=160-w//2;y=214
    z=np.hstack([a.ix[:,:160],b.ix[:,:160]]);s=z[y-2:y+h+2,x-2:x+w+2]
    for q in(s[:,:160-x+2],s[:,160-x+2:]): assert len(np.unique(q))==1   # 빈 바탕인지
    z[y:y+h,x:x+w][m]=1   # 1번 = 흰색(NOW LOADING과 같은 색, 두 절반 모두 49번 팔레트로 그려진다)
    a.ix[:,:160]=z[:,:160];b.ix[:,:160]=z[:,160:];print('로딩 제목',x,y,w,h)
