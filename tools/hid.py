"""PCSX2·DuckStation 사본을 보이지 않는 데스크톱에서 조작(화면·소리·입력이 사용자를 방해하지 않는다)
hid.py 이름 "실행 명령" 최대초 : work/이름.cmd 의 명령을 읽는다. 키이름 / 키*초(누르고 있기) / s초 / shot / quit / +키(누른 채로)"""
import ctypes as C,ctypes.wintypes as w,sys,os,time,glob,shutil,threading,socket,struct,zipfile
U=C.WinDLL('user32',use_last_error=True);K=C.WinDLL('kernel32',use_last_error=True)
class SI(C.Structure): _fields_=[('cb',w.DWORD),('r',w.LPWSTR),('desk',w.LPWSTR),('title',w.LPWSTR)]+[(x,w.DWORD) for x in 'xywhabfl']+[('show',w.WORD),('c2',w.WORD),('p',C.c_void_p),('i',w.HANDLE),('o',w.HANDLE),('e',w.HANDLE)]
class PI(C.Structure): _fields_=[('hp',w.HANDLE),('ht',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]
U.CreateDesktopW.restype=w.HANDLE;U.CreateDesktopW.argtypes=[w.LPCWSTR,C.c_void_p,C.c_void_p,w.DWORD,w.DWORD,C.c_void_p];U.SetThreadDesktop.argtypes=[w.HANDLE]
K.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];K.TerminateProcess.argtypes=[w.HANDLE,w.UINT]
F=C.WINFUNCTYPE(C.c_bool,w.HWND,w.LPARAM);U.PostMessageW.argtypes=[w.HWND,w.UINT,w.WPARAM,w.LPARAM];U.EnumDesktopWindows.argtypes=[w.HANDLE,F,w.LPARAM];U.EnumChildWindows.argtypes=[w.HWND,F,w.LPARAM]
VK=dict(enter=13,up=0x26,down=0x28,left=0x25,right=0x27,f10=0x79,f2=0x71);EXT=(0x25,0x26,0x27,0x28)
name,cmd,lim=sys.argv[1],sys.argv[2].replace('/','\\'),float(sys.argv[3])
h=U.CreateDesktopW('h_'+name,None,None,0,0x10000000,None);s=SI();s.cb=C.sizeof(SI);s.desk='h_'+name;p=PI()
exe=os.path.abspath(cmd.split('"')[1] if cmd[0]=='"' else cmd.split()[0])
assert K.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0x20,None,os.path.dirname(exe),C.byref(s),C.byref(p)),C.get_last_error()
print('pid',p.pid,flush=True);N=0;WIN=-1
def key(k,hold):
    vk=VK.get(k) or ord(k.upper())
    def f():
        U.SetThreadDesktop(h);L=[]
        def cb(x,_): L.append(x);U.EnumChildWindows(x,c2,0);return True
        c2=F(lambda x,_:(L.append(x),True)[1]);U.EnumDesktopWindows(h,F(cb),0);L[:]=list(dict.fromkeys(L))
        lp=1|(U.MapVirtualKeyW(vk,0)<<16)|((vk in EXT)<<24)
        if 'duck' in exe:
            def nm(x): b=C.create_unicode_buffer(99);U.GetClassNameW(w.HWND(x),b,99);t=C.create_unicode_buffer(99);U.GetWindowTextW(w.HWND(x),t,99);return b.value,t.value
            L[:]=[x for x in L if nm(x)[0].endswith('QWindowIcon')]
            if WIN>=0 and WIN<len(L): L[:]=[L[WIN]]
        for x in L: U.PostMessageW(x,0x100,vk,lp)
        if hold<0: return   # +키 = 누른 채로 두기
        time.sleep(hold)
        for x in L: U.PostMessageW(x,0x101,vk,lp|0xC0000000)
    t=threading.Thread(target=f);t.start();t.join();time.sleep(.3)
def ducksav(f):
    """DuckStation 상태 저장 파일의 미리보기 화면"""
    import zstandard,zlib
    from PIL import Image
    b=open(f,'rb').read(4000000);W=struct.unpack_from('<14I',b,8+128+32);t,wd,hg,cs,of=W[3],W[4],W[5],W[6],W[7]
    d=b[of:of+cs];d=d if t==0 else zlib.decompress(d) if t==1 else zstandard.ZstdDecompressor().decompress(d,wd*hg*4)
    return Image.frombuffer('RGBA',(wd,hg),d,'raw','RGBA',0,1).convert('RGB')
def shot():
    global N
    d='duck' in exe;q='/savestates/*.sav' if d else '/sstates/*.p2s';G=lambda:{f:os.path.getmtime(f) for f in glob.glob(os.path.dirname(exe)+q)}
    out='work/%s_%d.png'%(name,N);N+=1;o=G();t=time.time()
    if d: key('f2',.2)   # 설정의 SaveGameState1 = Keyboard/F2
    else:
        try: c=socket.create_connection(('127.0.0.1',28048 if d else 28047),5);c.sendall(struct.pack('<IBB',6,9,1));c.settimeout(20);c.recv(64);c.close()
        except OSError as x: print('PINE',x,flush=True);return
    while time.time()-t<40:
        time.sleep(.5)
        for f,m in G().items():
            if o.get(f)!=m:
                try:
                    if d: ducksav(f).save(out);shutil.copy(f,out[:-3]+'sav')
                    else: open(out,'wb').write(zipfile.ZipFile(f).read('Screenshot.png'))
                except Exception as x: err=repr(x);continue
                print(out,flush=True);return
    print('화면 저장 안 됨',locals().get('err'),flush=True)
T=time.time();Q='work/%s.cmd'%name
try:
    while time.time()-T<lim:
        if K.WaitForSingleObject(p.hp,300)==0: print('프로그램이 스스로 끝남');break
        if not os.path.exists(Q): continue
        time.sleep(.2);c=open(Q).read().split();os.remove(Q)
        for x in c:
            if x=='quit': raise SystemExit
            if x[0]=='s' and x[1:].isdigit(): time.sleep(int(x[1:]))
            elif x=='shot': shot()
            elif x[:4]=='win=': WIN=int(x[4:])
            elif x[0]=='+': key(x[1:],-1)
            else: k,_,t=x.partition('*');key(k,float(t or .4))
        print('했음',round(time.time()-T),flush=True)
finally: K.TerminateProcess(p.hp,0);print('끝',flush=True)
