"""Measures the instruments of KLAPPERSCHLANGE: python3 drums.py REF_DIR OUT_DIR [names]. Sources: VCSL and VSCO-2-CE by Versilian Studios (CC0).
1. every stroke is straightened: a hard stroke tightens the skin, so it starts sharp and sinks (glide, tau). 2. shared resonances. 3. level and phase per stroke."""
import sys,time,pickle,os; from measure import *
from multiprocessing import Pool
from scipy.interpolate import CubicSpline
R=sys.argv[1] if len(sys.argv)>1 else ''; M=R+'/VCSL/Membranophones/Struck Membranophones/'; V=R+'/VSCO-2-CE/VSCO 1 Percussion/'
T1=lambda s:[M+f'Timpani 2/Hit/Timpani{s}_hit_v{v}_rr{r}_main.wav' for v in (2,3,5) for r in (1,2)]
# name: files soft to hard (pairs = the same stroke twice), seconds, kind
SET={'timp_e2':(T1('1C'),6.5,'drum',82.4),'timp_fs2':(T1('1D'),6.5,'drum',92.5),'timp_bb2':(T1('1A'),6.5,'drum',116.5),'timp_d3':(T1('1B'),6.5,'drum',146.8),
 'timp_ds2':(T1('7G'),6.,'drum',77.),'timp_f3':(T1('4A'),6.,'drum',174.),'timp_a3':(T1('5B'),6.,'drum',216.),
 'cassa':([M+f'Bass Drum 2/bassdrum_hit_{x}.wav' for x in ('pp1','pp2','mp1','mp2','mf1','mf2','f','ff')],7.,'drum',42.5),
 'daiko':([V+f'drums/other/ethnic/giant/mallet/EthnicLargeMallet_hit_{x}.wav' for x in ('pp_1','mf_1','f_1','ff_1','ff_2')],1.35,'drum',66.),
 'gong':([V+f'varMetal/Gong/gong_hit_{x}.wav' for x in ('ppp','p','mp','mf','f','ff','fff')],16.,'gong',142.)}
def warp(y,k,tau,d=0.):
    if k==0 and d==0: return y
    n=len(y); u=np.arange(n)/SR; t=u.copy()
    for _ in range(30): t=u/(1+d)-k*tau*(1-np.exp(-t/tau))
    return CubicSpline(u,y,axis=0)(np.clip(t,0,u[-1]))
def sharp(y,lo,hi): # how narrow the lines are
    m=y.mean(1); a,b=int(.012*SR),int(.9*SR); w=np.exp(3*np.arange(b-a)/SR)*np.hanning(2*(b-a))[b-a:]; S=np.abs(np.fft.rfft(m[a:b]*w,1<<17)); f=np.fft.rfftfreq(1<<17,1/SR); S=S[(f>lo)&(f<hi)]; return (S**4).sum()/(S**2).sum()**2
def straighten(ys,f0):
    out=[]; g=[]
    for y in ys:
        z=y[:SR]; val=lambda k,t:(sharp(warp(z,k,t),f0*.8,f0*7)*(1-.8*k),k,t); best=max((val(k,t) for t in (.07,.12,.2) for k in (0,.01,.02,.03,.045,.06,.08)),key=lambda q:q[0]); base=sharp(z,f0*.8,f0*7)
        for st in (.35,.15,.07): best=max([best]+[val(best[1]*(1+a*st),float(np.clip(best[2]*(1+b*st),.05,.3))) for a in (-1,0,1) for b in (-1,0,1)],key=lambda q:q[0])
        if best[0]<base*1.08: best=(base,0.,.1)
        g.append(best[1:]); out.append(warp(y,*best[1:]))
    # the same drum on another day: a hair higher or lower
    n=1<<18; f=np.fft.rfftfreq(n,1/SR); q=(f>f0*.75)&(f<f0*6); lf=np.log(f[q]); ax=np.arange(lf[0],lf[-1],1e-4); sp=[]
    for y in out: S=np.abs(np.fft.rfft(y[int(.1*SR):int(2.*SR)].sum(1)*np.hanning(len(y[int(.1*SR):int(2.*SR)])),n))[q]; S=np.interp(ax,lf,S)**.5; sp.append((S-S.mean())/S.std())
    ref=sp[-1]; d=[]
    for i,(y,s) in enumerate(zip(out,sp)): k=max(range(-450,451),key=lambda j:np.dot(ref[500:-500],s[500+j:len(s)-500+j])*(1-.0011*abs(j))); d.append(k*1e-4); out[i]=warp(y,0,.1,np.exp(k*1e-4)-1) if k else y
    return out,g,d
PLAN={'drum':[(20,900,20,0,.03,6.5,5,.25,40,.004),(900,5000,90,0,.02,2.2,6,.6,120,.01),(20,2500,90,0,.006,.5,6,2,300,.01)],
 'gong':[(40,900,14,0,.1,16,6,.05,8,.004),(900,3000,24,0,.1,9,8,.1,14,.006),(3000,12000,70,0,.1,4,10,.2,30,.01)]}
def grid(kind):
    if kind=='gong': 
        f=[50.]
        while f[-1]<15000: f.append(f[-1]+max(9,f[-1]*.022))
        return [(x,l) for x in f for l in ((3.,14.,70.) if x<900 else (4.,25.,150.) if x<4000 else (8.,60.,400.))]
    f=[30.]
    while f[-1]<15000: f.append(f[-1]+max(17,f[-1]*.05))
    return [(x,l) for x in f for l in ((25.,80.,260.) if x<700 else (60.,220.,900.) if x<4000 else (250.,1200.))]
def one(name):
    t=time.time(); files,T,kind,f0=SET[name]; ys,sh=load(files,T); 
    fade=int(.25*SR if T>2 else .08*SR)
    g=[(0.,.1)]*len(ys); d=[0]*len(ys)
    if kind=='drum': ys,g,d=straighten(ys,f0)
    sig=[y[:,c] for y in ys for c in (0,1)]; print(name,'shift',sh,'glide',[('%.3f/%.2f'%x) for x in g],'detune',['%.4f'%x for x in d],flush=True)
    plan=[q[:5]+(min(q[5],T-.02),)+q[6:] for q in PLAN[kind]]
    F,Lo,A,left=analyse(sig,plan,verbose=False,least=(lambda f:.25+1.6*(f/500)**1.6) if kind=='drum' else (lambda f:.05+.35*(f/1000)**1.6)); n1=len(F); G=np.array(grid(kind)); F=np.concatenate([F,G[:,0]]); Lo=np.concatenate([Lo,G[:,1]]); A=solve(sig,F,Lo,2e-3 if kind=='drum' else 1e-3)
    amp=np.abs(A).max(1); use=np.ones(len(F),bool)
    # what nobody hears goes, the others are fitted once more without it
    eng=(np.abs(A)**2/(np.abs(sig).__class__ and np.array([ (s**2).sum() for s in sig]))[None]/(2*Lo[:,None])*SR).max(1); cut=np.sort(eng)[::-1]; lim=1e-8*(1 if kind=='drum' else .3); use=eng>lim; F,Lo=F[use],Lo[use]; A=solve(sig,F,Lo,2e-3 if kind=='drum' else 1e-3); left=rest(sig,F,Lo,A)
    msg=[]; 
    for i in range(len(ys)):
        a=ys[i]; r=np.stack(left[2*i:2*i+2],1); msg.append('/'.join('%.0f'%(20*np.log10(np.linalg.norm(r[int(u*SR):int(v*SR)])/(np.linalg.norm(a[int(u*SR):int(v*SR)])+1e-9))) for u,v in ((0,.02),(.02,.1),(.1,.5),(.5,2.))))
    print(name,'modes',n1,'->',len(F),'rest',' '.join(msg),'peak',['%.3f'%np.abs(y).max() for y in ys],'max amp %.2f'%np.abs(A).max(),'%.0f s'%(time.time()-t),flush=True)
    c=compare(ys[-1],ys[-1]-np.stack(left[-2:],1)); print(name,'hardest, dB ours-real\n',np.round(c,1),flush=True)
    return dict(name=name,f0=f0,F=F,Lo=Lo,A=A.reshape(len(F),len(ys),2),glide=g,peak=[float(np.abs(y).max()) for y in ys],rms=[float(np.sqrt((y[:SR]**2).mean())) for y in ys],long=n1)
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True); W=sys.argv[3:] or list(SET)
    for n in W: pickle.dump(one(n),open(sys.argv[2]+f'/{n}.pkl','wb'))
