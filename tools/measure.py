"""Takes struck recordings apart into damped resonances that all strokes of one instrument share (pitch, loss), with level and phase per stroke and side.
Only these numbers go on; no recording does. Used by drums.py."""
import numpy as np, ctypes, os, soundfile as sf
from scipy.signal import oaconvolve, butter, sosfiltfilt
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'modal_c.so')); P=ctypes.POINTER(ctypes.c_double); p=lambda a:a.ctypes.data_as(P); SR=44100
def corr(y,lo,w): y=np.ascontiguousarray(y,float); r=np.zeros(len(w)); i=np.zeros(len(w)); L.corr(p(y),ctypes.c_long(len(y)),len(w),p(lo),p(w),p(r),p(i)); return r+1j*i
def synth(N,lo,w,a): y=np.zeros(N); ar=np.ascontiguousarray(a.real); ai=np.ascontiguousarray(a.imag); L.synth(p(y),ctypes.c_long(N),len(w),p(lo),p(w),p(ar),p(ai)); return y
def onset(y,frac=.012): m=np.abs(y).max(1) if y.ndim>1 else np.abs(y); pk=m[:SR].max(); n0=np.sqrt((y[:24]**2).mean()); return max(0,int(np.argmax(m>max(pk*frac,min(6*n0,pk*.04))))-40)
def load(files,T):
    ys=[]; 
    for f in files:
        y,sr=sf.read(f,always_2d=True); assert sr==SR; y=y[:,:2] if y.shape[1]>1 else np.repeat(y,2,1); o=onset(y)
        if o==0: y=np.vstack([np.zeros((70,2)),y*np.minimum(1,np.arange(len(y))/88.)[:,None]**2]) # cut too tightly: 2 ms to come in, no click
        y=y[o:o+int(T*SR)+400]; ys.append(np.pad(y,((0,int(T*SR)+400-len(y)),(0,0))))
    # line them up on the loudest stroke below 700 Hz
    s=butter(2,[40,700],'band',fs=SR,output='sos'); ref=int(np.argmax([np.abs(y).max() for y in ys])); q=[sosfiltfilt(s,y.mean(1))[:int(.25*SR)] for y in ys]; out=[]
    for y,a in zip(ys,q):
        best=max(range(-90,91),key=lambda d:np.dot(q[ref][250:-250],a[250+d:len(a)-250+d])/np.linalg.norm(a[250+d:len(a)-250+d])); out.append((best,y))
    lo=min(b for b,_ in out); N=int(T*SR); return [np.pad(y[b-lo:],((0,600),(0,0)))[:N] for b,y in out],[b-lo for b,_ in out]
def poles(sig,fc,bw,n0,n1,order,lmin,lmax,eps):
    """one band of all signals together: the shared poles in it"""
    FL=int(SR/bw*2.2)|1; h=np.hanning(FL+2)[1:-1]; h/=h.sum(); D=max(1,int(SR/bw/2.6)); n=np.arange(n1-n0); e=np.exp(-2j*np.pi*fc/SR*n); H=[]
    for s in sig:
        z=oaconvolve(s[n0:n1]*e,h)[FL-1:n1-n0:D]                     # only where the filter is full: pure exponentials
        if len(z)<8: return []
        g=np.linalg.norm(z); 
        if g>0: Pn=min(60,max(3,len(z)//3)); H.append(np.lib.stride_tricks.sliding_window_view(z,Pn).T/g**.6)
    U,sv,_=np.linalg.svd(np.hstack(H),full_matrices=False); r=min(order,int((sv>eps*sv[0]).sum()),U.shape[0]-1)
    if r<1: return []
    z=np.linalg.eigvals(np.linalg.pinv(U[:-1,:r])@U[1:,:r]); lo=-np.log(np.abs(z)+1e-12)*SR/D; f=np.angle(z)*SR/D/2/np.pi; ok=(np.abs(f)<=bw*.5)&(lo>-3)&(lo<lmax); return [(fc+a,max(lmin,b)) for a,b in zip(f[ok],lo[ok])]
def solve(sig,F,Lo,ridge=1e-3):
    """level and phase of every resonance, all together, in closed form"""
    N=len(sig[0]); w=2*np.pi*F/SR; l=Lo/SR; lz=-l+1j*w; K=len(F)
    def gs(u): d=1-np.exp(u); return np.where(np.abs(d)<1e-12,N,(1-np.exp(u*N))/np.where(np.abs(d)<1e-12,1,d))
    A=gs(lz[:,None]+lz[None]); C=gs(np.conj(lz)[:,None]+lz[None]) # sum z_i z_j, sum conj(z_i) z_j
    # y = sum x cos.. - .. : real unknowns (re, im)
    RR=.5*(A.real+C.real); II=.5*(C.real-A.real); RI=.5*(-A.imag-C.imag)
    H=np.block([[RR,RI],[RI.T,II]]); d=np.sqrt(np.diag(H))+1e-12; H=H/d/d[:,None]; H[np.diag_indices(2*K)]+=ridge
    from scipy.linalg import cho_factor,cho_solve
    cf=cho_factor(H,check_finite=False); G=[]
    for s in sig: c=corr(s,l,w); G.append(np.concatenate([c.real,c.imag])/d)
    X=cho_solve(cf,np.array(G).T)/d[:,None]; return X[:K]+1j*X[K:] # K x signals
def rest(sig,F,Lo,A): w=2*np.pi*F/SR; l=Lo/SR; return [s-synth(len(s),l,w,A[:,i]) for i,s in enumerate(sig)]
def bands(lo,hi,bw,grow):
    f=lo
    while f<hi: b=max(bw,f*grow); yield f+b/2,b; f+=b
def analyse(sig,plan,ridge=1e-3,verbose=True,least=None): # least(f): no resonance rings longer than this, else it is the hiss of the recording
    F=np.zeros(0); Lo=np.zeros(0); left=[s.copy() for s in sig]; e0=[np.linalg.norm(s) for s in sig]
    for (lo,hi,bw,grow,t0,t1,order,lmin,lmax,eps) in plan:
        new=[]
        for fc,b in bands(lo,hi,bw,grow): new+=poles(left,fc,b,int(t0*SR),min(len(sig[0]),int(t1*SR)),order,lmin,lmax,eps)
        if least: new=[(f,max(l,least(f))) for f,l in new]
        new=[(f,l) for f,l in new if 18<f<SR*.46 and not np.any((np.abs(F-f)<.15*(l/6+.3))&(np.abs(np.log((Lo+.3)/(l+.3)))<.15))]
        F=np.concatenate([F,[f for f,_ in new]]); Lo=np.concatenate([Lo,[l for _,l in new]]); A=solve(sig,F,Lo,ridge); left=rest(sig,F,Lo,A)
        if verbose: print('  modes',len(F),'rest dB',' '.join('%.1f'%(20*np.log10(np.linalg.norm(r)/e)) for r,e in zip(left,e0)),flush=True)
    return F,Lo,A,left
def compare(a,b): # dB per band and time slice, real minus ours, where the real one is audible
    ed=[(0,.01),(.01,.05),(.05,.2),(.2,.8),(.8,2.5),(2.5,6)]; fr=[30,70,120,250,500,1000,2000,4000,8000,16000]; out=[]
    for x,z in ed:
        i,j=int(x*SR),min(len(a),int(z*SR)); 
        if j-i<300: continue
        n=max(j-i,8192); w=np.ones(j-i) if x==0 else np.hanning(j-i); S=[np.abs(np.fft.rfft(q[i:j]*w[:,None],n,axis=0))**2 for q in (a,b)]; f=np.fft.rfftfreq(n,1/SR); out.append([10*np.log10((S[1][(f>=u)&(f<v)].sum()+1e-9)/(S[0][(f>=u)&(f<v)].sum()+1e-9)) for u,v in zip(fr,fr[1:])])
    return np.array(out)
