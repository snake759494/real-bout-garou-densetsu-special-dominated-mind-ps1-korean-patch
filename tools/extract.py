import sys,os,glob;sys.path.insert(0,'tools')
from iso import Disc
SRC=glob.glob('*(Japan) (Track 01).bin')[0]
os.makedirs('work/d',exist_ok=True);d=Disc(SRC)
for n,l,s,_,_ in d.walk():
    if '/STR/' in n or '/CDDA' in n: continue
    open('work/d/'+n.split('/')[-1],'wb').write(d.readfile(l,s))
