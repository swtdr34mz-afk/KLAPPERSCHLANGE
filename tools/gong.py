"""The gong: below SPLIT its own resonances as in drums.py; above it nobody can follow single lines, there the low tones feed the high ones step by step.
Measured there: how the energy of every band rises and falls, as a sum of struck-at-once (p0) and fed (rates FEED) for three losses a band. python3 gong.py REF OUT"""
import sys,time,pickle; from drums import *; from scipy.optimize import nnls; from scipy.signal import butter,sosfiltfilt
SPLIT=1100.; FEED=[3.,6.,10.,25.,110.]; RISE=[4.5,8.,16.,45.,300.] # how fast a feed fades, how fast it swells
LEAST=lambda f:.27*(f/1000)**1.4
def low(ys):
    s=butter(6,SPLIT*1.05,fs=SR,output='sos'); sig=[sosfiltfilt(s,y[:,c]) for y in ys for c in (0,1)]
    F,Lo,A,left=analyse(sig,[(40,SPLIT,14,0,.15,15,5,.05,6,.008)],verbose=False,least=lambda f:.05+.3*(f/1000)**1.5)
    e=(np.abs(A)**2/np.array([(s**2).sum() for s in sig])[None]/Lo[:,None]).max(1); k=np.argsort(-e)[:190]; F,Lo=F[k],Lo[k]
    # every one with companions on its own pitch: they let it start from nothing and bloom
    F2=np.concatenate([F,F,F]); L2=np.concatenate([Lo,Lo+5,Lo+28]); G=[(x,90.) for x in np.arange(45,SPLIT,32)]+[(x,350.) for x in np.arange(60,SPLIT*1.3,90)]
    F2=np.concatenate([F2,[g[0] for g in G]]); L2=np.concatenate([L2,[g[1] for g in G]]); A=solve(sig,F2,L2,3e-3); left=rest(sig,F2,L2,A)
    print('low modes',len(F2),'rest',' '.join('%.0f/%.0f'%tuple(20*np.log10(np.linalg.norm(r[int(a*SR):int(b*SR)])/np.linalg.norm(s[int(a*SR):int(b*SR)])) for a,b in ((0,.3),(.3,3))) for r,s in zip(left,sig)),'max %.2f'%np.abs(A).max(),flush=True)
    return F2,L2,A.reshape(len(F2),len(ys),2)
COL={}
def col(l,k): # what one unit of feed k does to a line of loss l: it swells in three steps, as if passed on from tone to tone
    if (l,k) not in COL:
        from scipy.signal import lfilter
        dt=.001; t=np.arange(0,14.5,dt); m,r=FEED[k],RISE[k]; e=np.exp(-m*t)-np.exp(-(m+r)*t); a=np.exp(-r*dt); e=lfilter([1-a],[1,-a],e); a=np.exp(-2*l*dt); COL[l,k]=np.interp(TT,t,lfilter([dt],[1,-a],e))
    return COL[l,k]
TT=np.concatenate([np.arange(0,.1,.004),np.geomspace(.1,14,60)])
def high(ys):
    f=[SPLIT]; 
    while f[-1]<14500: f.append(f[-1]*2**.27)
    out=[]; tt=np.concatenate([np.arange(0,.1,.004),np.geomspace(.1,14,60)])
    for a,b in zip(f,f[1:]):
        s=butter(4,[a,b],'band',fs=SR,output='sos'); E=[]
        for y in ys:
            e=(sosfiltfilt(s,y,axis=0)**2).mean(1); c=np.concatenate([[0],np.cumsum(e)]); w=np.maximum(.006,.12*tt); i0=np.clip(((tt-w/2)*SR).astype(int),0,len(e)-1); i1=np.clip(((tt+w/2)*SR).astype(int),i0+1,len(e)); v=(c[i1]-c[i0])/(i1-i0); fl=min(e[-SR:].mean(),e[-3*SR:-2*SR].mean())*1.4; good=(v>2.2*fl)&(v>v.max()*10**-4.8); E.append((np.maximum(v-fl,1e-14),good))
        best=None; cand=np.array([.2,.35,.6,1.,1.7,2.5,3.6,5.,7.,10.,14.,20.,30.,45.]) # the three losses that serve all strokes best
        import itertools
        def fit(ls):
            least=LEAST(a); D=np.array([np.exp(-2*l*tt) for l in ls]+[col(l,k)*(FEED[k]>=2*least) for l in ls for k in range(5)]).T; X=[];err=0 # slow feeds swell first: the tones in between have to fill up
            for e,g in E: # between loudness and area: the swell and the first 30 dB of the fall count
                if g.sum()<6: X.append(np.zeros(18)); continue
                y_=np.where(g,e,0); wt=np.where(tt<.15,2.,1.)/((y_+e.max()*1e-4)**.62*e.max()**.38); x,_=nnls(D*wt[:,None],y_*wt); X.append(x); q=g&(e>e.max()*1e-3); d=10*np.log10((D@x+e.max()*1e-4)[q]/(e[q]+e.max()*1e-4)); err+=np.abs(d).mean()
            return err/len(E),ls,X
        for ls in itertools.combinations(cand,3):
            if ls[1]/ls[0]<1.6 or ls[2]/ls[1]<1.6 or ls[0]<LEAST(a): continue # high tones never outlast low ones: that would be hiss
            q=fit(ls)
            if best is None or q[0]<best[0]: best=q
        out.append((a,b,best[1],np.array(best[2]).reshape(len(ys),18))); print('%5.0f-%5.0f Hz  losses %s  off by %.1f dB'%(a,b,' '.join('%g'%q for q in best[1]),best[0]),flush=True)
    return out
if __name__=='__main__':
    files,T,_,_=SET['gong']; ys,sh=load(files,T); F,Lo,A=low(ys); H=high(ys); pickle.dump(dict(name='gong',f0=142.,F=F,Lo=Lo,A=A,high=H,feed=FEED,rise=RISE,glide=[(0.,.1)]*len(ys),peak=[float(np.abs(y).max()) for y in ys]),open(sys.argv[2]+'/gong.pkl','wb'))
