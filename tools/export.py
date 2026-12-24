"""models/*.pkl -> src/Measured.h: only numbers, no audio. python3 export.py MODELS OUT.h"""
import sys,pickle,numpy as np; from measure import synth,SR; from export_loud import loud
# strengths: (files of this strength, where on the velocity scale 0..1 their colour sits)
LAY={'timp':[((0,1),.2),((2,3),.52),((4,5),.93)],'cassa':[((0,1),.14),((2,3),.34),((4,5),.55),((6,6),.78),((7,7),.97)],'daiko':[((0,0),.2),((1,1),.5),((2,2),.76),((3,4),.97)],'gong':[((i,i),v) for i,v in enumerate((.08,.22,.36,.5,.66,.82,1.))]}
fm=lambda x:('%.5g'%x)+('f' if any(c in '%.5g'%x for c in '.e') else '.f'); out=[]; rows=[]
arr=lambda n,T,v,k:f'inline constexpr {T} {n}[] = {{'+',\n'.join(','.join(v[i:i+k]) for i in range(0,len(v),k))+'};\n'
for n in ('timp_ds2','timp_e2','timp_fs2','timp_bb2','timp_d3','timp_f3','timp_a3','cassa','daiko','gong'):
    m=pickle.load(open(f'{sys.argv[1]}/{n}.pkl','rb')); lay=LAY[n.split('_')[0]]; F,Lo,A=m['F'],m['Lo'],m['A']; N=int(.6*SR); w=2*np.pi*F/SR
    snd=lambda i:np.stack([synth(N,Lo/SR,w,A[:,i,c]) for c in (0,1)],1); ls=[loud(snd(i)) for i in range(A.shape[1])]
    # the note one hears: fitted by hand to the 2 : 3 : 4 : 5 of the long lines
    f0={'timp_ds2':77.,'timp_e2':82.9,'timp_fs2':93.8,'timp_bb2':114.8,'timp_d3':147.9,'timp_f3':174.,'timp_a3':216.}.get(n,m['f0'])
    k=np.argsort(Lo); vals=[]; sc=[]
    for (a,b),v in lay:
        B=np.stack([A[:,a]/ls[a],A[:,b]/ls[b]],1)[k]; s=np.abs(np.stack([B.real,B.imag])).max()/32000; sc.append(s); vals.append(np.stack([B.real,B.imag],-1).reshape(len(k),8)/s)
    vals=np.round(np.stack(vals,1)).astype(int) # mode, strength, (variant,side,re/im)
    out.append(arr('LINE_'+n,'float',[fm(x) for i in k for x in (F[i],Lo[i])],16)); out.append(arr('AMP_'+n,'short',[str(x) for x in vals.ravel()],40))
    gl=[np.mean([m['glide'][i][0] for i in ab]) for ab,_ in lay]; ta=[np.mean([m['glide'][i][1] for i in ab if m['glide'][i][0]>0] or [.12]) for ab,_ in lay]; gl=np.maximum.accumulate(gl) # a harder stroke never bends less
    f=lambda v:'{'+','.join(fm(float(x)) for x in v)+'}'
    rows.append(f'{{"{n}",{fm(f0)},{len(k)},{len(lay)},LINE_{n},AMP_{n},{f(sc)},{f([v for _,v in lay])},{f(gl)},{f(ta)},{f([20*np.log10(ls[ab[1]]/ls[lay[-1][0][1]]) for ab,_ in lay])}}}')
    print(n,'modes',len(k),'loud dB',['%.0f'%(20*np.log10(x)) for x in ls],'glide',['%.3f'%x for x in gl])
    if 'high' in m:
        H=m['high']; out.append('struct Band { float lo, hi, loss[3], power[7][18]; }; // per strength: three losses struck at once, then three times five feeds\ninline constexpr float FEED[5] = {'+','.join(fm(x) for x in m['feed'])+'}, RISE[5] = {'+','.join(fm(x) for x in m['rise'])+'};\ninline constexpr Band BAND[] = {\n'+',\n'.join('{%s,%s,%s,{%s}}'%(fm(a),fm(b),f(l),','.join(f([x if x>1e-14 else 0 for x in np.array(p)/ls[i]**2]) for i,p in enumerate(P))) for a,b,l,P in H)+'};\nconstexpr int BANDS = %d;\n'%len(H))
open(sys.argv[2],'w').write('// Measured, not recorded: how drums and a gong ring, made by tools/. Nothing here is audio.\n// Source of the measurements: VCSL and VSCO 2 CE by Versilian Studios (CC0). Included inside namespace ks.\nnamespace measured {\n'+''.join(out)+'struct Thing { const char *name; float note; int modes, strengths; const float *line; const short *amp; float scale[7], at[7], glide[7], tau[7], loud[7]; };\ninline constexpr Thing THING[] = {\n'+',\n'.join(rows)+'};\nconstexpr int THINGS = %d;\n}\n'%len(rows))
