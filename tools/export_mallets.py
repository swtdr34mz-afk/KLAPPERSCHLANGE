"""models of mallets.py -> src/Mallets.h: only numbers, no audio. python3 export_mallets.py MODELS OUT.h
Keeps the resonances that count (260, tubes 400) and fits the others' share into them."""
import sys,pickle,numpy as np; from multiprocessing import Pool; from measure import *; from export_loud import loud
D,OUT=sys.argv[1:3]
ORDER=['mar_'+x for x in 'F1 C2 G2 B2 F3 C4 G4 B4 F5 C6'.split()]+['vib_'+x for x in 'F2 A2 C3 E3 G3 B3 D4 F4 A4 C5 E5'.split()]+['tub_'+x for x in 'C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5'.split()]+['kal_'+x for x in 'F2 G2 As2 Cs3 Ds3 F3 G3 As3 Ds4 F4 B4 Gs5'.split()]
# the pitch one hears, read from the long line itself (a tube sounds an octave below its fourth line)
NOTE={'kal_F4':717.8,'kal_Ds4':625.7,'kal_Gs5':1668.1}
AT={('mar',3):(.2,.52,.92),('mar',2):(.52,.92),('vib',4):(.14,.42,.68,.95),('tub',2):(.42,.92),('kal',1):(.62,)}
def tilt(F,f0,db): return 10**(-db*np.maximum(0,np.log2(F/(f0*1.5)))/20)  # a softer stroke than any that was recorded: fewer highs
def small(n):
    m=pickle.load(open(f'{D}/{n}.pkl','rb')); F,Lo=m['F'],m['Lo']; A=m['A'].reshape(len(F),-1); N=int(min(m['T'],4)*SR); sig=[synth(N,Lo/SR,2*np.pi*F/SR,A[:,i]) for i in range(A.shape[1])]; E=np.array([(s**2).sum() for s in sig]); E30=np.array([(s[:int(.03*SR)]**2).sum() for s in sig]); keep=400 if m['kind']=='tub' else 260
    while len(F)>keep:
        e=(np.abs(A)**2/E[None]/(2*Lo[:,None])*SR).max(1); q=np.maximum(e,(np.abs(A)**2*(1-np.exp(-2*Lo*.03))[:,None]/(2*Lo[:,None])*SR/E30[None]).max(1)); q=q*(1+(F/2500)**1.6); j=max(keep,int(len(F)*.8)); k=np.sort(np.argsort(q)[::-1][:j]); F,Lo=F[k],Lo[k]; A=solve(sig,F,Lo,3e-3)
    r=rest(sig,F,Lo,A); print(n,'rest %.0f dB, first 10 ms %.0f'%tuple(max(20*np.log10(np.linalg.norm(x[:q])/np.linalg.norm(s[:q])) for x,s in zip(r,sig)) for q in (N,int(.01*SR))),flush=True)
    f0=NOTE.get(n,m['f0']); at=AT[(m['kind'],A.shape[1]//2)]; L=[A[:,2*i:2*i+2] for i in range(A.shape[1]//2)]
    if m['kind']=='mar' and len(L)==2: L.insert(0,L[0]*tilt(F,f0,7)[:,None]); at=(.2,)+at
    if m['kind']=='tub': L.insert(0,L[0]*tilt(F,f0,5)[:,None]); at=(.1,)+at
    if m['kind']=='kal': L=[L[0]*tilt(F,f0,6)[:,None],L[0],L[0]*tilt(F,f0,-2.5)[:,None]]; at=(.15,.62,1.)
    return n,(f0/2 if m['kind']=='tub' else f0),F,Lo,L,at
fm=lambda x:('%.5g'%x)+('f' if any(c in '%.5g'%x for c in '.e') else '.f'); arr=lambda n,T,v,k:f'inline constexpr {T} {n}[] = {{'+',\n'.join(','.join(v[i:i+k]) for i in range(0,len(v),k))+'};\n'; out=[]; rows=[]
if __name__=='__main__':
    with Pool(2) as P: res=P.map(small,ORDER,chunksize=1)
    for n,note,F,Lo,L,at in res:
        N=int(.6*SR); w=2*np.pi*F/SR; k=np.argsort(Lo); vals=[]; sc=[]; ls=[]
        for B in L:
            l=loud(np.stack([synth(N,Lo/SR,w,B[:,c]) for c in (0,1)],1)); ls.append(l); B=B[k]/l; s=np.abs(np.stack([B.real,B.imag])).max()/32000; sc.append(s); vals.append(np.stack([B.real,B.imag],-1).reshape(len(k),4)/s)
        vals=np.round(np.stack(vals,1)).astype(int) # mode, strength, (side,re/im): one stroke each, no pairs
        out.append(arr('LINE_'+n,'float',[fm(x) for i in k for x in (F[i],Lo[i])],16)); out.append(arr('AMP_'+n,'short',[str(x) for x in vals.ravel()],40)); f=lambda v:'{'+','.join(fm(float(x)) for x in v)+'}'; z=[0.]*len(L)
        rows.append(f'{{"{n}",{fm(note)},{len(k)},{len(L)},LINE_{n},AMP_{n},{f(sc)},{f(at)},{f(z)},{f([.12]*len(L))},{f([20*np.log10(x/ls[-1]) for x in ls])}}}')
    first=[next(i for i,n in enumerate(ORDER) if n.startswith(x)) for x in ('mar','vib','tub','kal')]+[len(ORDER)]
    open(OUT,'w').write('// Measured, not recorded: how bars, tubes and tongues ring, made by tools/. Nothing here is audio.\n// Source of the measurements: VCSL by Versilian Studios (CC0). Included inside namespace ks, after Measured.h.\nnamespace mallets {\nusing measured::Thing;\n'+''.join(out)+'inline constexpr Thing THING[] = {\n'+',\n'.join(rows)+'};\n// marimba, vibraphone, tubular bells, kalimba: where each begins\nconstexpr int FIRST[5] = {'+','.join(map(str,first))+'};\n}\n')
