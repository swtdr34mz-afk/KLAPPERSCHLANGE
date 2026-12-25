"""Measures marimba, vibraphone, tubular bells and kalimba: python3 mallets.py REF_DIR OUT_DIR [names]. Source: VCSL by Versilian Studios (CC0).
Every bar, tube and tongue: shared resonances of all its strokes, then level and phase per stroke. The files' names are an octave low, so the pitch is measured."""
import sys,time,pickle,os,glob,re; from measure import *
from multiprocessing import Pool
R=sys.argv[1]+'/VCSL/Idiophones/'; S=R+'Struck Idiophones/'; K=R+'Plucked Idiophones/Kalimba, Tanzania/'
V=lambda h,n: S+f'Vibraphone/{h[0]} Mallets/Vibes_{h[0].lower()}_{n}_{h[1]}_Main.wav'
SET={}
for n,f in (('F1',87.3),('C2',130.9),('G2',196.),('B2',247.3),('F3',349.1),('C4',524.5),('G4',782.9),('B4',987.9),('F5',1395.),('C6',2093.7)): SET['mar_'+n]=([S+f'Marimba/Marimba_hit_Outrigger_{n}_{x}_01.wav' for x in (('soft','med','loud') if f<800 else ('med','loud'))],f,min(6.,900/f+.7),'mar')
for n,f in (('F2',174.6),('A2',219.9),('C3',261.5),('E3',329.6),('G3',392.),('B3',493.9),('D4',587.3),('F4',698.4),('A4',880.),('C5',1046.5),('E5',1318.6)):
    r='rr2' if n in ('C3','E3') else 'rr1'; SET['vib_'+n]=([V(('Soft','v1_'+r),n),V(('Soft','v2_rr1'),n),V(('Hard','v2_rr1'),n),V(('Hard','v3_rr1'),n)],f,9. if f>200 else 5.,'vib')
for n,f,a,b in (('C4',524.7,1,1),('D4',588.5,1,2),('E4',661.6,1,1),('F4',701.,2,1),('G4',785.6,1,1),('A4',881.7,1,1),('B4',992.9,1,1),('C5',1051.1,1,1),('D5',1180.3,2,1),('E5',1328.3,1,2),('F5',1402.2,2,1)): SET['tub_'+n]=([S+f'Tubular Bells 2/TB_hit_{n}_v2_{a}.wav',S+f'Tubular Bells 2/TB_hit_{n}_v4_{b}.wav'],f,10.,'tub')
for n,f in (('F2_k9alt',178.9),('G2_k15',199.8),('A#2_k8',240.4),('C#3_k16',270.1),('D#3_k7',319.5),('F3_k17',357.2),('G3_k6',395.7),('A#3_k18',480.3),('D#4_k20',625.7),('F4_k21',717.8),('B4_k23',963.5),('G#5_k26',1668.1)): SET['kal_'+n.split('_')[0].replace('#','s')]=([K+f'MBira3_pluck_Main_{n}_50_100_rr2.wav'],f,3.5 if f<450 else 1.6,'kal')
def take(files,f0,T):
    out=[]; N=int(T*SR)
    for f in files:
        y,sr=sf.read(f,always_2d=True); y=y[:,:2] if y.shape[1]>1 else np.repeat(y,2,1)
        if sr!=SR: from scipy.signal import resample_poly; y=resample_poly(y,147,160,axis=0)
        s=butter(3,25,'high',fs=SR,output='sos'); y=sosfiltfilt(s,np.vstack([np.zeros((2000,2)),y,np.zeros((2000,2))]),axis=0)[2000:-2000]      # the room's rumble is not the bar's
        a=np.abs(y).max(1); o=max(0,int(np.argmax(a>a.max()*.06))-24)
        if o==0: y=np.vstack([np.zeros((70,2)),y*np.minimum(1,np.arange(len(y))/60.)[:,None]**2]); o=20
        out.append(y[o:o+N+400])
    s=butter(2,[f0*.75,min(f0*1.33,SR*.45)],'band',fs=SR,output='sos'); q=[sosfiltfilt(s,y.mean(1)[:int(.3*SR)]) for y in out]; P=int(SR/f0/2)+2; ref=q[-1]; res=[]
    for y,a in zip(out,q): b=max(range(-P,P+1),key=lambda d:np.dot(ref[600:4600],a[600+d:4600+d])/(np.linalg.norm(a[600+d:4600+d])+1e-12)); res.append((b,y))
    lo=min(b for b,_ in res); L_=[y[b-lo:] for b,y in res]; ends=[min(len(y),N) for y in L_]; return [np.pad(y[:N],((0,max(0,N-len(y))),(0,0))) for y in L_],ends
def one(name):
    t=time.time(); files,f0,T,kind=SET[name]; ys,ends=take(files,f0,T); T=min(T,min(ends)/SR); N=int(T*SR); fade=int(.12*SR); ys=[y[:N]*np.r_[np.ones(N-fade),np.cos(np.linspace(0,np.pi/2,fade))**2][:,None] for y in ys]; sig=[y[:,c] for y in ys for c in (0,1)]
    slow={'mar':.6,'vib':.12,'tub':.08,'kal':.8}[kind]; end=T-.13
    plan=[(max(30,f0*.6) if kind!='tub' else 200,max(1600,f0*1.4),36,0,.05,end,4,slow,60,.004),(max(1600,f0*1.4),17000,140,0,.02,min(end,3. if kind in('vib','tub') else .7),4,slow*2,250,.008),(60,7000,160,0,.004,.25,6,12,600,.01)]
    # nothing rings on longer than a bar of this pitch can: the rest is hiss
    least={'mar':lambda f:.5+2.2*(f/400)**1.25,'vib':lambda f:.10+.5*(f/1500)**1.6,'tub':lambda f:.05+.16*(f/1500)**1.3,'kal':lambda f:1.+3*(f/600)**1.2}[kind]
    F,Lo,A,left=analyse(sig,plan,ridge=1e-3,verbose=False,least=least)
    f=[f0*.5]; 
    while f[-1]<15000: f.append(f[-1]+max(45,f[-1]*.075))
    G=np.array([(x,l) for x in f for l in ((60.,220.,800.) if x<4000 else (250.,1200.))]); 
    if kind=='kal': own=(np.abs(np.log(F/f0))<.012)|(Lo>9)|(np.abs(np.log(F/f0/2))<.012); F,Lo=F[own],Lo[own]      # neighbours that hum along are another note
    F=np.concatenate([F,G[:,0]]); Lo=np.concatenate([Lo,G[:,1]]); A=solve(sig,F,Lo,3e-3)
    E=np.array([(s**2).sum() for s in sig]); eng=(np.abs(A)**2/E[None]/(2*Lo[:,None])*SR).max(1); use=eng>2e-8; F,Lo=F[use],Lo[use]; A=solve(sig,F,Lo,3e-3); left=rest(sig,F,Lo,A)
    m=int(np.argmax([(np.abs(A[k])**2).sum()/Lo[k]*(abs(np.log(F[k]/f0))<.015) for k in range(len(F))])); msg=[]
    for i in range(len(ys)):
        a=ys[i]; r=np.stack(left[2*i:2*i+2],1); msg.append('/'.join('%.0f'%(20*np.log10(np.linalg.norm(r[int(u*SR):int(v*SR)])/(np.linalg.norm(a[int(u*SR):int(v*SR)])+1e-9))) for u,v in ((0,.01),(.01,.05),(.05,.3),(.3,1.5))))
    print(name,'%.1fs'%T,'modes',len(F),'note %.2f loss %.2f'%(F[m],Lo[m]),'rest',' '.join(msg),'%.0f s'%(time.time()-t),flush=True)
    return dict(name=name,kind=kind,f0=float(F[m]),F=F,Lo=Lo,A=A.reshape(len(F),len(ys),2),T=T,rms=[float(np.sqrt((y[:SR]**2).mean())) for y in ys],ys=[y[:int(1.2*SR)].astype('f4') for y in ys])
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True); names=[n for n in SET if len(sys.argv)<4 or any(n.startswith(a) for a in sys.argv[3:])]
    with Pool(2) as P:
        for d in P.imap_unordered(one,names): pickle.dump(d,open(f'{sys.argv[2]}/{d["name"]}.pkl','wb'))
