"""RAM 덤프에서 GPU 프리미티브(SPRT/POLY_FT4) 목록"""
import struct,sys
d=open('work/%s.ram'%sys.argv[1],'rb').read()
W=struct.unpack('<524288I',d);R=[]
for i in range(0,len(W)-10):
    t=W[i]>>24;c=W[i+1]>>24
    if t==4 and c in(0x64,0x65,0x66,0x67):
        x,y=struct.unpack('<hh',d[i*4+8:i*4+12]);u,v,cl=struct.unpack('<BBH',d[i*4+12:i*4+16]);w,h=struct.unpack('<HH',d[i*4+16:i*4+20])
        if w<=256 and h<=256 and w and h and -400<x<700 and -300<y<520: R.append((i*4,'S',x,y,u,v,w,h,(cl&63)*16,cl>>6))
    elif t==9 and c in(0x2c,0x2d,0x2e,0x2f):
        q=[struct.unpack('<hh',d[i*4+8+8*k:i*4+12+8*k]) for k in range(4)];uv=[struct.unpack('<BBH',d[i*4+12+8*k:i*4+16+8*k]) for k in range(4)]
        R.append((i*4,'F',q[0],q[3],uv[0][:2],uv[3][:2],hex(uv[1][2])))
for r in R: print(hex(r[0]),*r[1:])
