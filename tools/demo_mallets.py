"""listening example of the bars: python3 tools/demo_mallets.py OUT.mp3 (needs /tmp/render)"""
import sys,random,subprocess,math,re,numpy as np
src=open(__file__.rsplit('/',1)[0]+'/../src/Mallets.h').read(); TH=[(n,float(f)) for n,f in re.findall(r'^\{"(\w+)",([\d.e+]+)f',src,re.M)]
r=random.Random(5); L=[]; hz=lambda m:440*2**((m-69)/12); G={'mar':.115,'vib':.150,'tub':.135,'kal':.105}; DR={'timp':(1,2,3,4)}; F0=[82.9,93.8,114.8,147.9]; NN={c:i for c,i in zip('C . D . E F . G . A . B'.split(' '),range(12)) if c!='.'}
def M(n): return NN[n[0]]+(1 if '#' in n else 0)+12*(int(n[-1])+1)
def near(kind,m): k=min((i for i,(n,_) in enumerate(TH) if n.startswith(kind)),key=lambda i:abs(math.log2(hz(m)/TH[i][1]))); return 100+k,round(12*math.log2(hz(m)/TH[k][1]),3)
def put(t,k,s,v,h,g,p,loose=.004): L.append((max(0,t+(r.gauss(0,loose) if v>0 else 0)),k,s,min(1,max(.03,v*(1+r.gauss(0,.05)))) if v>0 else v,h,g,p,0))
def bar(kind,t,n,v,h=0.,g=1.,loose=.004): m=M(n); k,s=near(kind,m); put(t,k,s,v,h,G[kind]*g,max(-.45,min(.45,(m-64)/60)),loose)
def stop(kind,t,n,how=.5): k,s=near(kind,M(n)); L.append((t,k,s,-how,0,1,0,0))
def timp(t,n,v,g=.075): m=M(n); d=min(range(4),key=lambda i:abs(math.log2(hz(m)/F0[i]))); put(t,d+1,round(12*math.log2(hz(m)/F0[d]),3),v,0,g,(-.18,-.08,.08,.2)[d])
def drum(t,k,v,g): put(t,k,0,v,0,g,0)
def roll(kind,t,dur,notes,a,b,rate=.068,g=.75):
    u=t; i=0
    while u<t+dur: x=(u-t)/dur; bar(kind,u,notes[(i*2+(i//2)%2)%len(notes)],a+(b-a)*math.sin(x*math.pi/2 if b>a else x*math.pi),0,g,.003); u+=rate*(1+r.gauss(0,.06)); i+=1
T=.3; MARK=[]
def mark(n): MARK.append((T,n))
# marimba: single, then played, then a chord that rolls
mark('Marimba einzeln')
for i,(n,v) in enumerate((('A2',.6),('E3',.6),('A3',.55),('E4',.6),('A4',.6),('E5',.6))): bar('mar',T+i*.62,n,v)
T+=4.3; mark('Marimba gespielt'); q=60/104
for b in range(4):
    R=('A','A','F','G')[b]; low={'A':('A2','E3'),'F':('F2','C3'),'G':('G2','D3')}[R]; hi={'A':('A3','C4','E4','A4'),'F':('A3','C4','F4','A4'),'G':('B3','D4','G4','B4')}[R]
    for s,v in ((0,.72),(3,.5),(6,.62),(10,.5),(13,.45)): bar('mar',T+(b*4+s/4)*q,low[0 if s in(0,6,13) else 1],v)
    for s,j in enumerate((0,None,2,1,None,3,2,None,1,0,None,2,3,None,2,1)):
        if j is not None: bar('mar',T+(b*4+s/4)*q,hi[j],(.58 if s%4==0 else .42)+.05*b,0,.8)
T+=16*q; roll('mar',T,3.2,('A3','E4','C4','A4'),.22,.6); bar('mar',T+3.25,'A2',.75); bar('mar',T+3.25,'A4',.7); T+=5.6
# vibraphone: plates open, then the motor
mark('Vibraphon einzeln, Motor aus'); L.append((T-.2,-2,0,0.,5.2,0,0,0))
bar('vib',T,'E4',.5); bar('vib',T+1.3,'A4',.6); bar('vib',T+2.6,'C5',.6); T+=5.; 
for n in ('E4','A4','C5'): stop('vib',T-.25,n)
mark('Vibraphon gespielt, Motor an'); L.append((T-.2,-2,0,.72,5.4,0,0,0)); q=60/84
for b,(ch,mel) in enumerate(((('A3','E4','G4','B4'),((0,'E5'),(1.5,'D5'),(2.,'C5'),(3,'B4'))),(('F3','C4','E4','A4'),((0,'C5'),(1,'A4'),(2.5,'E5'),(3.,'G5'))),(('D3','A3','C4','F4'),((0,'F5'),(1.5,'E5'),(2,'C5'),(3,'A4'))),(('E3','B3','D4','G4'),((0,'B4'),(1,'D5'),(2,'E5'))))):
    t=T+b*4*q
    for i,n in enumerate(ch): bar('vib',t+i*.012,n,.42,-.15,.85)
    for s,n in mel: bar('vib',t+s*q,n,.62)
    for n in set(ch)|{n for _,n in mel}: stop('vib',t+4*q-.10,n,.42)
T+=16*q; [bar('vib',T+i*.09,n,.5) for i,n in enumerate(('A3','E4','B4','C5','E5'))]; T+=5.5
for n in ('A3','E4','B4','C5','E5'): stop('vib',T-1.2,n,.25)
mark('Röhrenglocken')
for t,n,v in ((0,'A4',.5),(1.9,'E4',.6),(3.8,'C5',.65),(4.75,'B4',.6),(5.7,'A4',.8)): bar('tub',T+t,n,v)
T+=9.8
for n in ('A4','E4','C5','B4'): stop('tub',T-1.6,n,.2)
mark('Kalimba einzeln, dann gespielt')
for i,n in enumerate(('A3','C4','E4','A4','C5')): bar('kal',T+i*.55,n,.6)
T+=3.6; q=60/100
for b in range(4):
    lo=(('A3','E4'),('G3','D4'),('F3','C4'),('G3','D4'))[b]; hi=(('C5','A4','E5','C5'),('B4','G4','D5','B4'),('A4','C5','F5','C5'),('B4','D5','G5','D5'))[b]
    for s,(p,j) in enumerate(((0,0),(1,0),(0,1),(1,1),(1,2),(0,0),(1,3),(0,1),(1,0),(1,2),(0,0),(1,1),(0,1),(1,3),(1,2),(0,1))): bar('kal',T+(b*4+s/4)*q,(hi[j] if p else lo[j%2]),(.62 if s%4==0 else .45))
T+=16*q; bar('kal',T,'A3',.6); bar('kal',T+.03,'E4',.55); bar('kal',T+.06,'A4',.6); T+=3.2
mark('Alle zusammen'); q=60/96; L.append((T-.2,-2,0,.6,5.0,0,0,0))
for b in range(9):
    t=T+b*4*q; R=(0,0,1,2,0,0,1,2,3)[b]
    if b==8: # the end
        drum(t,7,.9,.062); timp(t,'A2',.85,.060); bar('tub',t,'A4',.85); [bar('vib',t+i*.02,n,.6) for i,n in enumerate(('A3','E4','A4','C5','E5'))]; [bar('mar',t,n,.8) for n in ('A2','A3','E4','A4')]; break
    root=('A2','F2','G2')[R]; timp(t,root,.6+.03*b,.060); timp(t+2.5*q,root,.42,.060); drum(t,7,.62+.03*b,.062); drum(t+2.75*q,7,.4,.062)
    hi=(('A3','C4','E4','A4'),('A3','C4','F4','A4'),('B3','D4','G4','B4'))[R]
    for s,j in enumerate((0,None,2,1,None,3,2,None,1,0,None,2,3,None,2,1)):
        if j is not None: bar('mar',t+s/4*q,hi[j],.42+.02*b,0,.72)
    if b>=2:
        ch=(('E4','B4'),('E4','A4'),('D4','A4'))[R]; [bar('vib',t+i*.01,n,.45,0,.8) for i,n in enumerate(ch)]; [stop('vib',t+4*q-.1,n,.4) for n in ch]; bar('vib',t+1.5*q,('C5','C5','D5')[R],.55); stop('vib',t+4*q-.1,('C5','C5','D5')[R],.4)
    if b>=4:
        for s in range(0,16,2): bar('kal',t+(s+1)/4*q,(('E5','C5','A4','C5'),('F5','C5','A4','C5'),('G5','D5','B4','D5'))[R][(s//2)%4],.5,0,.8)
    if b in (4,6): bar('tub',t,('E4','C5')[b==6],.6,0,.8)
END=T+32*q+7.5
open('/tmp/demo.txt','w').write('\n'.join(' '.join(map(str,x)) for x in sorted(L)))
subprocess.run(['/tmp/render',f'{END:.2f}','/tmp/demo.txt','/tmp/demo.f32'],check=True); y=np.fromfile('/tmp/demo.f32',np.float32).reshape(-1,2); n=48000*3; y[-n:]*=(np.cos(np.linspace(0,np.pi,n))*.5+.5)[:,None]; y*=.80/np.abs(y).max(); y.tofile('/tmp/demo.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/demo.f32','-b:a','256k',sys.argv[1]],check=True)
for (a,n),(b,_) in zip(MARK,MARK[1:]+[(END,'')]): z=y[int(a*48000):int(b*48000)]; print('%d:%02d  %-32s peak %.2f  rms %.1f dB'%(a//60,a%60,n,np.abs(z).max(),20*np.log10(np.sqrt((z**2).mean()))))
