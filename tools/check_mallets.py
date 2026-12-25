"""our stroke against the recorded one, all 44 notes: python3 check_mallets.py REF [names]. Needs /tmp/render (render.cpp)."""
import sys,subprocess; REF=sys.argv[1]; only=sys.argv[2:]; sys.argv=['x',REF,'/tmp']; sys.path.insert(0,__file__.rsplit('/',1)[0]); from mallets import *; from export_loud import loud; import re
from scipy.signal import resample_poly
src=open(__file__.rsplit('/',1)[0]+'/../src/Mallets.h').read(); NAMES=re.findall(r'^\{"(\w+)",([\d.e+]+)f',src,re.M); V={'mar':(.2,.52,.92),'vib':(.14,.42,.68,.95),'tub':(.42,.92),'kal':(.62,)}
def ours(k,v,T): open('/tmp/c.txt','w').write(f'0.0 {100+k} 0 {v} 0 1 0 0\n'); subprocess.run(['/tmp/render',str(T),'/tmp/c.txt','/tmp/c.f32','dry'],check=True,stderr=subprocess.DEVNULL); return resample_poly(np.fromfile('/tmp/c.f32',np.float32).reshape(-1,2).astype(float),147,160,axis=0)
import os; os.environ['SAME']='1'
for k,(n,note) in enumerate(NAMES):
    if only and not any(n.startswith(o) for o in only): continue
    files,f0,T,kind=SET[n]; T=min(T,4.); ys,ends=take(files,f0,T); at=V[kind]; at=at[1:] if kind=='mar' and len(ys)==2 else at
    for i,v in enumerate(at):
        y=ys[i][:min(ends[i],int(T*SR))]; z=ours(k,v,T); a=loud(y); b=loud(z); m=min(len(y),len(z)); y=y[:m]/a; z=z[:m]/b; pk=lambda q:20*np.log10(np.abs(q[:2000]).max()); c=compare(y,z)
        # only what is within 45 dB of the loudest band of that moment counts
        ed=[(0,.01),(.01,.05),(.05,.2),(.2,.8),(.8,2.5)]; fr=[30,70,120,250,500,1000,2000,4000,8000,16000]; big=0; where=''; top=-99
        for r,(x,w) in enumerate(ed[:len(c)]):
            p,q=int(x*SR),min(m,int(w*SR)); S=(np.abs(np.fft.rfft(y[p:q]*(np.ones(q-p) if x==0 else np.hanning(q-p))[:,None],max(q-p,8192),axis=0))**2).sum(1); f=np.fft.rfftfreq(max(q-p,8192),1/SR); e=np.array([10*np.log10(S[(f>=u)&(f<w2)].sum()+1e-12) for u,w2 in zip(fr,fr[1:])])-10*np.log10((q-p)*max(q-p,8192)); top=max(top,e.max()); ok=(e>e.max()-(28 if x<.05 else 34))&(e>top-42)
            for g in np.nonzero(ok)[0]:
                if abs(c[r][g])>big: big=abs(c[r][g]); where='%+.1f at %d-%d Hz, %.2f-%.2f s, %.0f dB under the top'%(c[r][g],fr[g],fr[g+1],x,w,e[g]-top)
        if big>3: print(n,v,'peak ours-real %.1f dB, level %.1f, worst band %s'%(pk(z)-pk(y),20*np.log10(b),where),'<<<' if big>4.5 else '')
