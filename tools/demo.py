"""listening example: python3 tools/demo.py OUT.mp3   (first single strokes, then played)"""
import sys,random,subprocess,math,numpy as np
E2,FS2,BB2,D3,CASSA,DAIKO,GONG=1,2,3,4,7,8,9; F0=[82.7,93.3,114.8,147.9]; PAN={E2:-.18,FS2:-.08,BB2:.08,D3:.2,CASSA:0,DAIKO:.12,GONG:-.1}; GAIN={E2:.095,FS2:.095,BB2:.092,D3:.086,CASSA:.088,DAIKO:.07,GONG:.066}
r=random.Random(12); L=[]; hz=lambda m:440*2**((m-69)/12)
def hit(t,k,v,semi=0.,h=0.,edge=0.,loose=.006): L.append((max(0,t+r.gauss(0,loose)),k,round(semi,3),min(1,max(.02,v*(1+r.gauss(0,.04)))),h,GAIN[k],PAN[k],edge))
def timp(t,midi,v,**k): # the drum that has to be moved least
    d=min(range(4),key=lambda i:abs(math.log2(hz(midi)/F0[i]))); hit(t,d+1,v,12*math.log2(hz(midi)/F0[d]),**k)
def roll(t,dur,f,a,b,rate=.088): # two hands, never quite even
    u=t
    while u<t+dur: x=(u-t)/dur; f(u,a+(b-a)*x**1.5); u+=rate*(1+r.gauss(0,.07))*(1.08-.2*x)
hit(.3,CASSA,.38); hit(2.6,CASSA,.92)
timp(6.2,40,.36); timp(7.8,40,.9); timp(9.9,47,.62); timp(11.2,52,.74)
hit(13.2,DAIKO,.45); hit(14.0,DAIKO,.95)
hit(15.3,GONG,.55)
q=60/72; T=21.6
b=lambda bar,beat:T+(bar*4+beat)*q
for bar in range(3): hit(b(bar,0),CASSA,(.62,.68,.78)[bar]); hit(b(bar,2.5),CASSA,.42); hit(b(bar,2.75),CASSA,.34)
for x,m,v in ((0,40,.5),(2,40,.42),(3,40,.5),(3.333,40,.42),(3.667,43,.55)): timp(b(0,x),m,v)
for x,m,v in ((0,47,.66),(1.5,43,.5),(2,40,.6),(3,40,.55),(3.333,43,.5),(3.667,47,.62)): timp(b(1,x),m,v)
for x,m,v in ((0,52,.75),(1,47,.62),(1.5,43,.58),(2,40,.7),(3,40,.6),(3.25,40,.52),(3.5,43,.62),(3.75,47,.7)): timp(b(2,x),m,v)
for bar in (1,2):
    for i in range(16): hit(b(bar,i/4),DAIKO,(.62 if i in (0,6,12) else .40 if i%2==0 else .27)*(1+.12*(bar-1)))
roll(b(3,0),4*q-.05,lambda u,v:timp(u,40,v,edge=.3),.22,.72); roll(b(3,1),3*q-.05,lambda u,v:hit(u,CASSA,v,edge=1.),.14,.62,.097)
C=b(4,0); hit(C,CASSA,.98,loose=.001); timp(C+.004,40,.95,loose=.001); timp(C+.006,52,.8,loose=.001); hit(C+.002,DAIKO,.95,loose=.001); hit(C,GONG,.93,loose=.001)
hit(C+4.2,CASSA,.36); timp(C+4.2+q*.5,40,.34); hit(C+4.2+2*q,CASSA,.26)
END=C+11
open('/tmp/demo.txt','w').write('\n'.join(' '.join(map(str,x)) for x in sorted(L)))
subprocess.run(['/tmp/render',f'{END:.2f}','/tmp/demo.txt','/tmp/demo.f32'],check=True); y=np.fromfile('/tmp/demo.f32',np.float32).reshape(-1,2); n=48000*3; y[-n:]*=(np.cos(np.linspace(0,np.pi,n))*.5+.5)[:,None]; y.tofile('/tmp/demo.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','/tmp/demo.f32','-b:a','256k',sys.argv[1]],check=True); print('%.1f s, played part from %.1f s, climax %.1f s'%(END,T,C))
