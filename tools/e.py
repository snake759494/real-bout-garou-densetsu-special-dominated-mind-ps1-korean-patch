"""e.py 포트 동작...  : r60=60프레임 s,x..=버튼(start 등은 이름) shot:이름 save:/load:이름"""
import sys;sys.path.insert(0,'tools')
from emu import Emu
from PIL import Image
e=Emu(int(sys.argv[1]));sh=[]
for a in sys.argv[2:]:
    if a[0]=='r' and a[1:].isdigit(): e.run(int(a[1:]))
    elif a.startswith('save:'): e(cmd='save',path='work/%s.st'%a[5:])
    elif a.startswith('load:'): e(cmd='load',path='work/%s.st'%a[5:]);e.run(2)
    elif a.startswith('ram:'): open('work/%s.ram'%a[4:],'wb').write(e.read(0x80000000,0x200000))
    elif a=='shot': e.shot('work/_%s_%d.png'%(sys.argv[1],len(sh)));sh.append(Image.open('work/_%s_%d.png'%(sys.argv[1],len(sh))).convert('RGB'))
    elif a.startswith('hold:'): e(cmd='buttons',hold=[x for x in a[5:].split(',') if x])
    else: e.tap(a,4,24)
if sh:
    n=min(4,len(sh));w=max(i.size[0] for i in sh);h=max(i.size[1] for i in sh)
    c=Image.new('RGB',(n*w,(len(sh)+n-1)//n*h))
    for i,s in enumerate(sh): c.paste(s,(i%n*w,i//n*h))
    c.save('work/out%s.png'%sys.argv[1])
