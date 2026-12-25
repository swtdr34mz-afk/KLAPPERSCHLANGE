"""Close up: five kettles, bass drum, gong and taiko fill the picture and run out of it; below lies the rim of a huge kettle, its tuning screws are the knobs,
   and a rattlesnake lies along it. One picture, no frame. 1 unit = 100 panel units (15 x 9.6), the camera looks down -Z, far things are further up.
   python3 macro.py OUT PERCENT SAMPLES what [x y w h name]     what: draft | base | knobs:0..3 | light:NAME | bent | gong:K | rattle:K | where"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common as C; from common import *; from nodes import *; from mathutils import noise as NZ
VIEW=os.environ.get('VIEW','drums'); out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); what=sys.argv[4]; s=C.reset(7); rnd=random.Random(4); R_=math.radians; W,H=15.,9.6; U=lambda x,y:(x/100-W/2,H/2-y/100); D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','')
BENT=1. if what=='bent' else 0.; GONG=float(what[5:]) if what.startswith('gong:') else 0.; RATTLE=float(what[7:]) if what.startswith('rattle:') else 0.; TH=R_(40); ct,st=math.cos(TH),math.sin(TH); KT=R_(47); kc,ks=math.cos(KT),math.sin(KT)
GLOW={}; fonts={}
def empty(loc,rot=(0,0,0),par=None,k=1.): e=bpy.data.objects.new('e',None); C.sc.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.scale=(k,k,k); e.parent=par; return e
def loop(p,m,par,n=160,closed=False,sharp=50,a0=0.,a1=None):      # a profile turned round Z, whole or a part of the circle; UV: along, across (in units)
    full=a1 is None; bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); V=[]; L=[0.]; cnt=n if full else n+1
    for (r0,z0),(r1,z1) in zip(p,p[1:]): L.append(L[-1]+math.hypot(r1-r0,z1-z0))
    for r,z in p: V.append([bm.verts.new((r*math.cos(t),r*math.sin(t),z)) for t in [(2*math.pi*i/n if full else a0+(a1-a0)*i/n) for i in range(cnt)]])
    rr_=max(abs(q[0]) for q in p); rows=list(zip(range(len(V)),V,V[1:]))+([(len(V)-1,V[-1],V[0])] if closed else [])
    for j,a,b in rows:
        for i in range(n):
            k=(i+1)%n if full else i+1; f=bm.faces.new((a[i],a[k],b[k],b[i])); u0=(i/n)*(2*math.pi if full else a1-a0)*rr_; u1=((i+1)/n)*(2*math.pi if full else a1-a0)*rr_; v1=L[j+1] if j+1<len(L) else L[-1]+.01
            for lp,c in zip(f.loops,((u0,L[j]),(u1,L[j]),(u1,v1),(u0,v1))): lp[uv].uv=c
    bm.normal_update(); me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    me.set_sharp_from_angle(angle=R_(sharp)); return link(me,'loop',None,par=par)
def ring(R,w,h,m,par,z=0,n=220,r=.006,**k): return loop([(R-w/2,z-h/2+r),(R-w/2+r,z-h/2),(R+w/2-r,z-h/2),(R+w/2,z-h/2+r),(R+w/2,z+h/2-r),(R+w/2-r*.7,z+h/2-r*.3),(R+w/2-r*1.6,z+h/2),(R-w/2+r*1.6,z+h/2),(R-w/2+r*.7,z+h/2-r*.3),(R-w/2,z+h/2-r)],m,par,n,True,**k)
def rod(a,b,r,m,par=None,n=24,thread=0):
    a,b=Vector(a),Vector(b); d=b-a; L=d.length; pr=[(r,0),(r,L)] if not thread else [(r*(1 if i%2 else .80),L*i/int(L/thread)) for i in range(int(L/thread)+1)]; me=lathe(pr,m,n,sharp=80 if thread else 35); return link(me,'rod',None,a,d.to_track_quat('Z','Y').to_euler(),par=par)
def hide(R,m,par,z=0,up=.0,n=256,k=56):
    bm=bmesh.new(); V=[]; J=lambda x: 1-x*x*1.4458+.5226*x**4-.0755*x**6 if x<1 else 0
    for j in range(k+1):
        x=(j/k)**.9 if j else 0; row=[]
        for i in range(n if j else 1): a=2*math.pi*i/n; h=up*R*(J(x)*.055+.028*math.sin(math.pi*x)*math.cos(a-1.9)); row.append(bm.verts.new((R*x*math.cos(a),R*x*math.sin(a),z+h)))
        V.append(row)
    for i in range(n): bm.faces.new((V[0][0],V[1][i],V[1][(i+1)%n]))
    for a,b in zip(V[1:],V[2:]):
        for i in range(n): bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bm.normal_update(); me=bpy.data.meshes.new('h'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    return link(me,'hide',None,par=par)
# ---- materials that stand a look through a magnifying glass
def scratches(n,v,sc=9.,th=.012,seed=0.):      # short straight hairlines, every one with its own direction; most places have none
    tot=None
    for k,(q,few) in enumerate(((.16,.45),(.34,.62),(.80,.74))):
        a=n.new('VectorMath',operation='ADD'); n.put(a,0,v); n.put(a,1,(seed+3.7*k,seed*.6-1.9*k,.31*k)); vo=n.new('TexVoronoi',feature='F1'); n.put(vo,'Vector',a.outputs[0]); n.put(vo,'Scale',sc*q); d=n.new('VectorMath',operation='SUBTRACT'); n.put(d,0,a.outputs[0]); n.put(d,1,vo.outputs['Position']); x=n.xyz(d.outputs[0]); c=n.xyz(vo.outputs['Color']); an=n.ma('MULTIPLY',c[0],6.283); cs,sn=n.ma('COSINE',an),n.ma('SINE',an)
        al=n.ma('ADD',n.ma('MULTIPLY',x[0],cs),n.ma('MULTIPLY',x[1],sn)); ac=n.ma('SUBTRACT',n.ma('MULTIPLY',x[1],cs),n.ma('MULTIPLY',x[0],sn)); ac=n.ma('ADD',ac,n.ma('MULTIPLY',n.ma('MULTIPLY',al,al),n.ma('MULTIPLY',n.ma('SUBTRACT',c[2],.5),sc*q*.5))); w_=th*.085/(sc*.1)*(1.3-.3*k)
        l=n.ma('MULTIPLY',n.rng(n.ma('ABSOLUTE',ac),0.,w_,1.,0.),n.rng(n.ma('ABSOLUTE',al),.10/(sc*q),.42/(sc*q),1.,0.,True)); l=n.ma('MULTIPLY',l,n.ma('GREATER_THAN',c[1],few)); tot=l if tot is None else n.ma('MAXIMUM',tot,l)
    return tot
def metal(name,col,rough,dents=0,patina=.5,k=1.,green=True,brush=0,engrave=False):
    n=M(name); o=n.scale(n.obj(),(k,k,k)); w=n.noise(o,3.2,9,.64,.6); f=n.noise(o,46,5,.7); f2=n.noise(o,190,3,.6); dirt=n.rng(w,.50,.74,0.,1.,True); sc=scratches(n,o,14.)
    c=n.mix(n.ma('MULTIPLY',dirt,patina),col,(col[0]*.22,col[1]*.20,col[2]*.22)); c=n.mix(n.ma('MULTIPLY',n.rng(f,.62,.78,0,1),.5*patina),c,(col[0]*.12,col[1]*.10,col[2]*.10))
    if green: c=n.mix(n.ma('MULTIPLY',n.rng(n.noise(o,6.5,9,.72),.62,.74,0,1,True),.62*patina),c,(.085,.185,.150))
    c=n.mix(n.ma('MULTIPLY',sc,.35),c,(min(1,col[0]*1.4),min(1,col[1]*1.4),min(1,col[2]*1.4))); nm=n.bump(f2,.10,.0012/k,n.bump(f,.09,.003/k)); nm=n.bump(sc,-.25,.0012/k,nm)
    if dents: v=n.new('TexVoronoi',feature='SMOOTH_F1'); n.put(v,'Vector',o); n.put(v,'Scale',dents); n.put(v,'Smoothness',.45); nm=n.bump(v.outputs['Distance'],.62,.30/dents/k,nm)
    if engrave: # scales cut into the band, between two lines
        u=n.xyz(n.uv()); a=n.ma('MULTIPLY',u[0],1/.30); b=n.ma('MULTIPLY',u[1],1/.155); fr=lambda x: n.ma('SUBTRACT',n.ma('FRACT',x),.5); ds=[]
        for d_ in (0.,.5): x=fr(n.ma('ADD',a,d_)); y=fr(n.ma('ADD',b,d_)); ds.append(n.ma('SQRT',n.ma('ADD',n.ma('MULTIPLY',x,x),n.ma('MULTIPLY',n.ma('MULTIPLY',y,y),1.15))))
        d=n.ma('MINIMUM',*ds); line=n.rng(n.ma('ABSOLUTE',n.ma('SUBTRACT',ds[0],ds[1])),.0,.050,1.,0.,True); inside=n.ma('MULTIPLY',n.rng(u[1],ENG[0],ENG[0]+.02,0,1),n.rng(u[1],ENG[1]-.02,ENG[1],1,0)); edge_=n.ma('ADD',n.rng(n.ma('ABSOLUTE',n.ma('SUBTRACT',u[1],ENG[0]-.03)),0,.012,1,0),n.rng(n.ma('ABSOLUTE',n.ma('SUBTRACT',u[1],ENG[1]+.03)),0,.012,1,0)); cut=n.ma('ADD',n.ma('MULTIPLY',line,inside),edge_,clamp=True); nm=n.bump(cut,-.9,.020,nm); c=n.mix(n.ma('MULTIPLY',cut,.80),c,(.020,.010,.007))
    n.set(Base_Color=c,Metallic=n.rng(dirt,0,1,1.,1-.35*patina),Roughness=n.ma('ADD',n.rng(w,.35,.75,rough,rough+.24),n.ma('MULTIPLY',f,.10)),Normal=nm); return n.m
def skin(name,R,seed=0.,strike=(0,-.5),k=1.,rim=True,wear=1.,big=False,tone=(1.,1.,1.),spine=.6):
    """calf: clouds, veins, pores, the marks of thousands of strokes. Its light comes from below, through the hide"""
    n=M(name); o=n.obj(); p=n.scale(o,(1/R,1/R,0)); q=n.new('VectorMath',operation='ADD'); n.put(q,0,n.scale(o,(k,k,0))); n.put(q,1,(seed*3.1,seed*1.7,seed)); q=q.outputs[0]
    wa=n.new('VectorMath',operation='ADD'); n.put(wa,0,q); n.put(wa,1,n.scale(n.noise(q,.9,3,.5,0,'Color'),(1.4,1.4,0))); wm=n.new('Mapping'); n.put(wm,'Vector',wa.outputs[0]); wm.inputs['Rotation'].default_value=(0,0,.6+seed); wq0=wm.outputs[0]; cl=n.noise(q,1.15,9,.60,.25); mid_=n.noise(q,7.,8,.70,.1); fine=n.noise(q,48,5,.7); fib=n.ma('MAXIMUM',n.noise(n.scale(wq0,(1.,7.,1.)),11.,5,.7,1.6),n.noise(n.scale(wq0,(6.,1.7,1.)),10.,5,.7,1.9)); po=n.new('TexVoronoi',feature='F1'); n.put(po,'Vector',q); n.put(po,'Scale',46.); pore=n.ma('MULTIPLY',n.rng(po.outputs['Distance'],.0,.34,1.,0.,True),n.rng(n.noise(q,5.,3),.42,.62,.15,1.))
    wq=n.new('VectorMath',operation='ADD'); n.put(wq,0,q); n.put(wq,1,n.scale(n.noise(q,1.9,5,.62,0,'Color'),(.75,.75,0))); vn=n.new('TexVoronoi',feature='DISTANCE_TO_EDGE'); n.put(vn,'Vector',wq.outputs[0]); n.put(vn,'Scale',1.35); vein=n.ma('MULTIPLY',n.rng(vn.outputs[0],0.,.085,1.,0.,True),n.rng(n.noise(q,1.4,2),.46,.66,0,1,True)); vn2=n.new('TexVoronoi',feature='DISTANCE_TO_EDGE'); n.put(vn2,'Vector',wq.outputs[0]); n.put(vn2,'Scale',4.4); vein2=n.ma('MULTIPLY',n.rng(vn2.outputs[0],0.,.070,1.,0.,True),n.rng(n.noise(q,2.2,2,.5,.5),.54,.70,0,1,True))
    r=n.new('VectorMath',operation='LENGTH'); n.put(r,0,p); r=r.outputs['Value']; d=n.new('VectorMath',operation='DISTANCE'); n.put(d,0,p); n.put(d,1,(*strike,0)); d=d.outputs['Value']; sc=scratches(n,q,7.,.012,seed)
    c=n.ramp(cl,(.30,(.215,.112,.052)),(.48,(.40,.255,.140)),(.68,(.58,.42,.265))); c=n.mix(n.ma('MULTIPLY',n.rng(mid_,.40,.72,0,1),.22),c,(.36,.21,.11)); sx=n.xyz(o); sp_=n.ma('ADD',n.ma('ADD',n.ma('MULTIPLY',sx[0],math.cos(seed*2.)/R),n.ma('MULTIPLY',sx[1],math.sin(seed*2.)/R)),n.ma('MULTIPLY',n.ma('SUBTRACT',cl,.5),.5)); c=n.mix(n.ma('MULTIPLY',n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',sp_,sp_),-22.)),spine*.55),c,(.34,.185,.095)) if spine else c; c=n.mix(1.,c,(*tone,),'MULTIPLY'); c=n.mix(n.ma('MULTIPLY',vein,.15),c,(.30,.125,.070)); c=n.mix(n.ma('MULTIPLY',vein2,.12),c,(.33,.15,.085)); c=n.mix(n.ma('MULTIPLY',n.rng(fib,.56,.74,0,1,True),.24),c,(.62,.47,.31)); c=n.mix(n.ma('MULTIPLY',n.rng(fib,.50,.38,0,1,True),.40),c,(.20,.105,.050)); bl=n.new('TexVoronoi',feature='F1'); n.put(bl,'Vector',wq.outputs[0]); n.put(bl,'Scale',5.); blc=n.xyz(bl.outputs['Color']); bls=n.ma('MULTIPLY',n.rng(bl.outputs['Distance'],.02,.10,1,0,True),n.ma('GREATER_THAN',blc[0],.72)); c=n.mix(n.ma('MULTIPLY',bls,.55),c,(.16,.070,.035)); c=n.mix(n.ma('MULTIPLY',pore,.72),c,(.085,.038,.018)); c=n.mix(n.ma('MULTIPLY',sc,.22),c,(.16,.09,.05))
    m_=n.ma('MULTIPLY',n.ma('MULTIPLY',n.rng(d,.0,.46,1.,0.,True),n.rng(mid_,.30,.60,.25,1.)),.74*wear); c=n.mix(m_,c,(.105,.092,.082))
    if rim: c=n.mix(n.rng(r,.84,1.0,0.,.86,True),c,(.055,.030,.017))
    kk=n.new('Value'); kk.outputs[0].default_value=0; GLOW.setdefault(name,[]).append(kk.outputs[0]); body=n.ma('MULTIPLY',n.ma('MULTIPLY',n.rng(cl,.28,.75,.55,1.30),n.rng(mid_,.3,.7,.82,1.15)),n.ma('SUBTRACT',1.,n.ma('ADD',n.ma('MULTIPLY',vein,.34),n.ma('MULTIPLY',vein2,.22)))); body=n.ma('MULTIPLY',body,n.ma('SUBTRACT',1.,n.ma('MULTIPLY',m_,.45)))
    if big: g=n.new('VectorMath',operation='DISTANCE'); n.put(g,0,n.scale(o,(.32,1.,0))); n.put(g,1,(0,big,0)); fall=n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',g.outputs['Value'],g.outputs['Value']),-.16))
    else: fall=n.ma('ADD',n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',r,r),-4.2)),n.ma('MULTIPLY',n.rng(r,.0,1.02,1.,0.,True),.24))
    n.set(Base_Color=c,Roughness=n.ma('ADD',n.rng(mid_,.3,.7,.30,.52),n.ma('MULTIPLY',m_,.25)),Emission_Color=n.ramp(fall,(.0,(1.,.19,.012)),(.35,(1.,.34,.022)),(1.,(1.,.55,.09))),Emission_Strength=n.ma('MULTIPLY',n.ma('MULTIPLY',fall,body),kk.outputs[0]),Coat_Weight=.16,Coat_Roughness=.26,Normal=n.bump(n.ma('ADD',pore,bls),-.62,.013/k,n.bump(sc,-.22,.003/k,n.bump(fib,.20,.007/k,n.bump(fine,.26,.006/k,n.bump(vein,.10,.012/k,n.bump(mid_,.16,.040/k))))))); return n
def woodm(name,a,b_,k=1.,rough=.24,coat=.6,axis=2):
    n=M(name); o=n.obj(); v=[k*7.]*3; v[axis]=k*.55; q=n.scale(o,tuple(v)); g=n.noise(q,1.6,10,.62,1.6); f=n.noise(n.scale(o,tuple([k*60. if i!=axis else k*2.4 for i in range(3)])),1.,5,.7); sc=scratches(n,n.scale(o,(k,k,k)),12.)
    c=n.ramp(g,(.30,a),(.52,tuple((x+y)/2 for x,y in zip(a,b_))),(.70,b_)); c=n.mix(n.ma('MULTIPLY',n.rng(f,.55,.72,0,1),.65),c,tuple(x*.25 for x in a)); c=n.mix(n.ma('MULTIPLY',sc,.4),c,tuple(min(1,x*2.2) for x in b_)); n.set(Base_Color=c,Roughness=n.rng(g,.3,.7,rough,rough+.16),Coat_Weight=coat,Coat_Roughness=.12,Normal=n.bump(f,.35,.004/k,n.bump(sc,-.3,.002/k))); return n.m
chrome=metal('chrome',(.60,.56,.52),.13,0,.85,1.6,False); steel=metal('steel',(.10,.10,.105),.32,0,.7,1.,False); brass=metal('brass',(.70,.42,.15),.18,0,.7); iron=metal('iron',(.070,.058,.052),.36,0,.9,1.4,False); dark=mat('dark',(.006,.005,.005),.6,0,.2,50); ropem=mat('rope',(.30,.20,.11),.85,0,.8,160)
shellw=woodm('shellw',(.030,.006,.004),(.125,.028,.015),1.); hoopw=woodm('hoopw',(.085,.036,.014),(.26,.13,.055),1.,.28,.45,0); keyaki=woodm('keyaki',(.040,.014,.006),(.190,.080,.030),1.); amber=mat('amber',(1,.55,.16),.35,rvar=0,emit=(1,.44,.10),es=1.5)
# ---- the five kettles, two of them further back
KET=[(-5.95,-.05,2.30),(-2.72,2.10,2.12),(.42,-.22,2.02),(3.42,1.80,1.86),(6.25,-.30,1.72)]; KY=-.10
def kettle(i,x,gd,R0):
    R=.44; k=R0/R; e=empty((x,KY+gd,-.55-gd*1.15),(-KT-R_(2*math.sin(i*2.3)),0,R_((x)*.9+(22.5 if i==2 else 0))),None,k); cu=metal(f'cu{i}',(.80-.02*i,.335+.012*(i%3),.155),.13,30+2*i,.62)
    loop([(R*1.0,-.012)]+[(R*(math.cos(t)**.58)*.985,-.02-R*1.16*math.sin(t)) for t in [math.pi/2*j/48 for j in range(1,48)]]+[(.004,-.02-R*1.16)],cu,e,280).rotation_euler[2]=rnd.uniform(0,6)
    ring(R*1.006,.020,.026,cu,e,-.020); ring(R*1.056,.040,.030,chrome,e,.004,280,.009); ring(R*1.018,.013,.012,brass,e,.010,280,.004); loop([(R*.995,.005),(R*1.03,.006),(R*1.036,-.006)],dark,e)
    hide(R*1.012,skin(f'T{i}',R,i+1.,(.05*math.sin(i*2.),-.58),2.3,tone=[(1.06,1.02,.96),(1.15,1.10,1.02),(1.10,1.04,.94),(1.02,.95,.86),(1.18,1.14,1.08)][i]).m,e,.0085,BENT)
    for j in range(8):
        t=2*math.pi*(j+.5)/8+.04*math.sin(j*3.+i); p=Vector((math.cos(t),math.sin(t),0)); q=p*R*1.115; tw=rnd.uniform(-.5,.5)+t
        rod(q+Vector((0,0,-.21)),q+Vector((0,0,.052)),.0092,chrome,e,28,.0042); link(lathe([(.0175,-.026),(.0195,-.022),(.0195,.000),(.0185,.004),(.0150,.007),(.0150,.012),(.0120,.015),(.0,.015)],chrome,6,sharp=20),'nut',None,q+Vector((0,0,.028)),(0,0,tw),par=e); link(lathe([(.021,-.006),(.022,-.003),(.022,.0),(.0,.001)],brass,40),'washer',None,q+Vector((0,0,.006)),par=e)
        a=Vector((math.cos(tw+.6),math.sin(tw+.6),0)); rod(q+a*.043+Vector((0,0,.050)),q-a*.043+Vector((0,0,.050)),.0070,chrome,e,20); [link(lathe([(.0,-.004),(.0078,-.0035),(.0088,.0),(.0078,.0035),(.0,.004)],chrome,20),'cap',None,q+a*(.044*sg)+Vector((0,0,.050)),(0,R_(90),math.atan2(a.y,a.x)),par=e) for sg in (-1,1)]; link(lathe([(.0115,-.010),(.0125,.0),(.0115,.010),(.006,.013),(.0,.013)],chrome,28),'hub',None,q+Vector((0,0,.050)),par=e)
        link(cube(.058,.034,.024,chrome,.007),'ear',None,p*R*1.090+Vector((0,0,.004)),(0,0,t),par=e); link(cube(.075,.038,.060,steel,.010),'lug',None,p*R*1.05+Vector((0,0,-.21)),(0,0,t),par=e); link(lathe([(.007,0),(.007,.004),(.0,.0055)],brass,6),'bolt',None,p*(R*1.05+.0375)+Vector((0,0,-.21)),(0,R_(90),t),par=e)
    b=empty((0,-R*.982,-.02-R*.335),(R_(90-10),0,0),e); link(cube(.126,.060,.008,brass,.004),'badge',None,(0,0,.002),par=b); [link(lathe([(.0052,0),(.0050,.0022),(.0030,.0040),(.0,.0045)],chrome,16),'rivet',None,(.053*sg,0,.006),par=b) for sg in (-1,1)]
    f=fonts.setdefault('Barlow-SemiBold',bpy.data.fonts.load(D+'Barlow-SemiBold.ttf')); c=bpy.data.curves.new('n','FONT'); c.body='No. '+'I II III IV V'.split()[i]; c.font=f; c.size=.036; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.0006; c.materials.append(dark); o=bpy.data.objects.new('n',c); C.sc.collection.objects.link(o); o.parent=b; o.location=(0,0,.0062)
    ring(R*.965,.022,.032,steel,e,-R*.60,220,.007); return e
for i,(x,g_,R) in enumerate(KET if VIEW=='drums' else []): kettle(i,x,g_,R)
# ---- behind them: bass drum, gong, taiko, cut by the edges
def cassa(cx,cy,R0):
    R=.70; k=R0/R; x,y=U(cx,cy); e=empty((x,y,-9.5),(-R_(13),R_(9),R_(-4)),None,k); D_=.42; loop([(R*.985,-.02),(R*.985,-D_)],shellw,e,260); hide(R*.995,skin('CASSA',R,7.3,(.16,-.30),1.5,tone=(1.1,1.06,1.0),spine=.4).m,e,.012,BENT); ring(R*1.018,.048,.070,hoopw,e,-.010,300,.013); ring(R*.990,.012,.010,dark,e,.010); ring(R*1.018,.010,.004,brass,e,.0262,300,.0015)
    for j in range(16):
        t=2*math.pi*(j+.5)/16; p=Vector((math.cos(t),math.sin(t),0)); q=p*R*1.060
        link(cube(.082,.036,.012,chrome,.005),'claw',None,p*R*1.020+Vector((0,0,.032)),(0,0,t),par=e); link(cube(.014,.036,.080,chrome,.005),'claw',None,p*R*1.0625+Vector((0,0,-.006)),(0,0,t),par=e); link(cube(.012,.036,.020,chrome,.005),'lip',None,p*R*.966+Vector((0,0,.027)),(0,0,t),par=e); link(lathe([(.013,0),(.013,.008),(.009,.012),(.0,.012)],chrome,6),'nut',None,p*R*1.030+Vector((0,0,.038)),(0,0,t*2),par=e); link(cube(.004,.017,.004,dark,0),'slot',None,p*R*1.030+Vector((0,0,.0500)),(0,0,t*3),par=e)
        rod(q+Vector((0,0,-.03)),q+Vector((0,0,-D_*.5)),.0085,chrome,e,20,.004); link(cube(.045,.045,.10,chrome,.010),'lug',None,p*R*1.012+Vector((0,0,-D_*.5)),(0,0,t),par=e)
    return e
if VIEW=='drums': cassa(168,104,2.66)
def taiko(cx,cy,R0):
    R=.66; k=R0/R; x,y=U(cx,cy); e=empty((x,y,-9.5),(-R_(15),R_(-11),R_(3)),None,k); D_=.80; loop([(R*(.985+.17*math.sin(math.pi*t)),-D_*t) for t in [j/48 for j in range(49)]],keyaki,e,300); hide(R*.99,skin('TAIKO',R,12.7,(-.10,-.22),1.6,tone=(.98,.86,.70),spine=1.).m,e,.006,BENT); loop([(R*.985,.007),(R*1.004,.0),(R*1.018,-.03),(R*1.050,-.115),(R*1.058,-.119)],skin('hem',R,3.,(0,9),2.,False,0.).m,e,300)
    nail=lathe([(.0172,0),(.0172,.0025),(.0150,.0085),(.0090,.0125),(.0,.0138)],iron,28)
    for row in (0,1):
        for j in range(56): t=2*math.pi*(j+.5*row+rnd.uniform(-.05,.05))/56; link(nail,'nail',None,(math.cos(t)*R*(1.0235+.0165*row),math.sin(t)*R*(1.0235+.0165*row),-.044-.041*row+rnd.uniform(-.0015,.0015)),(0,R_(90-9),t),par=e)
    for a in (205,335): t=R_(a); o=ring(.070,.018,.018,iron,e,0,60,.007); o.location=(math.cos(t)*R*1.17,math.sin(t)*R*1.17,-D_*.34); o.rotation_euler=(0,R_(74),t)
    return e
if VIEW=='drums': taiko(1322,96,2.62)
def gong(cx,cy,R0,angle):
    R=.70; k=R0/R; x,y=U(cx,cy); piv=empty((x,y+R0*.90,-8.6),(R_(angle)-R_(9),0,0),None,k); e=empty((0,-R*.90,0),(0,0,0),piv)
    n=M('bronze'); o=n.obj(); r=n.new('VectorMath',operation='LENGTH'); n.put(r,0,n.scale(o,(1/R,1/R,0))); r=r.outputs['Value']; v=n.new('TexVoronoi',feature='SMOOTH_F1'); n.put(v,'Vector',o); n.put(v,'Scale',17.); n.put(v,'Smoothness',.42); v2=n.new('TexVoronoi',feature='SMOOTH_F1'); n.put(v2,'Vector',o); n.put(v2,'Scale',70.); n.put(v2,'Smoothness',.5); w=n.noise(o,2.6,9,.64,1.2); f=n.noise(o,60,6,.7); sc=scratches(n,o,26.)
    la=n.new('TexNoise',noise_dimensions='1D'); n.put(la,'W',n.ma('MULTIPLY',r,120.)); n.put(la,'Detail',4.); wob=n.ma('ADD',r,n.ma('MULTIPLY',n.ma('SUBTRACT',f,.5),.012)); t1=n.rng(wob,.345,.362,0,1,True); t2=n.ma('MULTIPLY',t1,n.rng(wob,.815,.832,1,0,True)); lat=n.ma('MULTIPLY',n.rng(la.outputs['Fac'],.35,.65,0,1),t2); hot=n.rng(n.ma('ADD',r,n.ma('MULTIPLY',n.ma('SUBTRACT',w,.5),.35)),.52,.80,0,1,True)
    c=n.mix(n.rng(w,.36,.70,0,1,True),(.76,.31,.082),(.35,.115,.031)); c=n.mix(n.ma('MULTIPLY',hot,.40),c,(.40,.15,.085)); c=n.mix(n.ma('MULTIPLY',lat,.55),c,(.20,.070,.022)); c=n.mix(n.ma('MULTIPLY',n.ma('SUBTRACT',1.,t2),.90),c,n.mix(n.rng(f,.4,.65,0,1),(.034,.020,.013),(.095,.050,.026))); c=n.mix(n.ma('MULTIPLY',sc,.45),c,(.85,.55,.24)); c=n.mix(n.ma('MULTIPLY',n.rng(n.noise(o,9.,8,.7),.62,.74,0,1,True),.45),c,(.055,.105,.080))
    tan=n.new('Tangent',direction_type='RADIAL',axis='Z'); n.set(Base_Color=c,Metallic=.97,Roughness=n.ma('ADD',n.rng(t2,0,1,.36,.20),n.ma('MULTIPLY',f,.12)),Anisotropic=n.ma('MULTIPLY',t2,.86),Tangent=tan.outputs[0],Normal=n.bump(sc,-.25,.0015,n.bump(lat,.30,.0016,n.bump(f,.10,.002,n.bump(v2.outputs['Distance'],.12,.003,n.bump(v.outputs['Distance'],.34,.010))))))
    loop([(.0005,.0)]+[(R*t,.012*math.exp(-(t/.16)**2)-.004*t+(.0035 if .345<t<.365 or .815<t<.835 else 0)) for t in [j/60 for j in range(1,61)]]+[(R*1.010,-.010),(R*1.016,-.024),(R*.985,-.115),(R*.965,-.118)],n.m,e,300,sharp=70); return piv
GX,GYp,GR=752,30,2.86
if VIEW=='drums': gong(GX,GYp,GR,GONG)
# ---- the huge kettle in front: only its far rim, the hoop with the screws, the hide with what is burnt into it
BIG=27.; Y0=702; cyp=Y0+BIG*100*ct; rimy=lambda x: cyp-BIG*100*ct*math.sqrt(1-((x-750)/(BIG*100))**2); giant=empty((*U(750,cyp),BIG*st+2.6),(-TH,0,0)); ENG=(.21,1.09); HW=.60      # half the width of the hoop
hoopm=metal('hoopm',(.70,.30,.135),.16,1.9,.72,1.,True,engrave=True); A0,A1=R_(90-19),R_(90+19)
loop([(BIG-HW-.03,-.30),(BIG-HW-.03,.10),(BIG-HW+.03,.165),(BIG+HW-.05,.165),(BIG+HW+.02,.10),(BIG+HW+.02,-.5)],hoopm,giant,900,a0=A0,a1=A1,sharp=60); loop([(BIG-HW-.17,-.06),(BIG-HW-.15,.02),(BIG-HW-.09,.05),(BIG-HW-.03,.03)],metal('fleshm',(.62,.36,.13),.2,0,.8),giant,900,a0=A0,a1=A1,sharp=60)
def bighide():
    m=skin('GIANT',BIG,21.,(0,9),.42,False,0.,BIG-1.9,(1.12,1.02,.88),0); n=m; o=n.obj(); r=n.new('VectorMath',operation='LENGTH'); n.put(r,0,o); r=r.outputs['Value']; lk=[l for l in n.t.links if l.to_socket==n.b.inputs['Base Color']][0]; c=lk.from_socket; c=n.mix(n.rng(r,BIG-HW-.95,BIG-HW-.12,0.,.80,True),c,(.050,.027,.015)); c=n.mix(n.ma('MULTIPLY',n.rng(n.noise(n.scale(o,(.5,.5,0)),1.2,6,.6),.52,.70,0,1,True),.22),c,(.26,.145,.075)); n.put(n.b,'Base Color',c)
    bm=bmesh.new(); V=[[bm.verts.new((rr*math.sin(a_),rr*math.cos(a_),-.02)) for a_ in [R_(-19+38*i/60) for i in range(61)]] for rr in [BIG-6.2+5.9*j/24 for j in range(25)]]
    for a,b in zip(V,V[1:]):
        for i in range(60): bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    me=bpy.data.meshes.new('bh'); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(m.m); link(me,'bighide',None,par=giant)
bighide()
P_=lambda x,y,z=0.: Vector((x/100-7.5,(cyp-y)/100/ct,z))      # a point of the picture on the hide (or z above it: moves up in the picture)
def burnt(name,col=(.010,.0055,.003)): n=M(name); o=n.obj(); f=n.noise(o,14,6,.7); n.set(Base_Color=n.mix(n.rng(f,.4,.7,0,1),col,(.030,.015,.008)),Roughness=n.rng(f,.3,.7,.45,.75),Normal=n.bump(f,.5,.01)); return n.m
brand=burnt('brand')
def text(t,p,size,font,m,rot=0.,sp=1.,al='CENTER',st_=1/ct,ext=0,bev=0,par=None):
    f=fonts.setdefault(font,bpy.data.fonts.load(D+font+'.ttf')); c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=f; c.size=size; c.align_x=al; c.align_y='CENTER'; c.space_character=sp; c.extrude=ext; c.bevel_depth=bev; o=bpy.data.objects.new('t',c); C.sc.collection.objects.link(o); o.parent=par or giant; o.location=p; o.rotation_euler=(0,0,rot); o.scale=(1,st_,1); c.materials.append(m); return o
NK=13; PX=lambda i:round(50+1400/NK*(i+.5)); NAMES=('MALLET','PLACE','LIFE','ROLL','DAMP',*(('BASS DRUM','TIMPANI','TAIKO','GONG') if VIEW=='drums' else ('LEVEL','MOTOR','SPEED','BUZZ')),'RATTLE','HALL','SIZE','VOLUME')
ang=lambda x: -math.asin((x-750)/(BIG*100)); onrim=lambda x,dr=0.,z=0.: Vector(((BIG+dr)*math.sin(-ang(x)),(BIG+dr)*math.cos(ang(x)),z))
def plate(x):      # the rosette under a screw: eleven marks cut in and filled
    e=empty(onrim(x,0,.165),(0,0,ang(x)),giant); link(lathe([(.490,-.02),(.490,.018),(.470,.036),(.445,.040),(.435,.032),(.10,.032)],brass,120),'pl',None,par=e)
    for k in range(11): a=R_(225-27*k); big=k in(0,5,10); L=.075 if big else .050; r=.452-L/2; box(r*math.cos(a),r*math.sin(a),.036,L,.020 if big else .014,.006,amber if big else dark,0,(0,0,a),par=e)
def furniture():
    for i,t in enumerate(NAMES): x=PX(i); plate(x); text(t,onrim(x,-HW-.44,-.012),.205,'Barlow-Bold',brand,ang(x),1.04)
    for t,a,b,w_ in (('PLAY',0,4,30),(VIEW.upper(),5,9,36 if VIEW=='drums' else 28),('ROOM',10,12,32)):      # thin burnt arcs hold the groups together, the name sits in the gap
        x0,x1=PX(a)-34,PX(b)+34; xm=(x0+x1)/2; text(t,onrim(xm,-HW-.735,-.012),.150,'Barlow-SemiBold',brand,ang(xm),1.45)
        for p0,p1 in ((x0,xm-w_),(xm+w_,x1)):
            me=[onrim(p0+(p1-p0)*j/40,-HW-.735,-.014) for j in range(41)]; cu=bpy.data.curves.new('a','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0075; sp=cu.splines.new('POLY'); sp.points.add(40); [setattr(q,'co',(*v,1)) for q,v in zip(sp.points,me)]; cu.materials.append(brand); o=bpy.data.objects.new('arc',cu); C.sc.collection.objects.link(o); o.parent=giant
    text('Klapperschlange',P_(750,906,-.012),.72,'Yellowtail-Regular',brand,0,1.02)
    for x,t in ((500,'SAG'),(1000,'TAPE')):
        e=empty(P_(x,896,0)); e.parent=giant; link(lathe([(.225,-.02),(.225,.03),(.205,.062),(.175,.075),(.152,.060),(.148,.01)],brass,96),'z',None,par=e); link(lathe([(.146,.0),(.140,.045),(.115,.064),(.06,.056),(.003,.050)],glassm,64),'l',None,par=e); text(t,P_(x,933,-.012),.19,'Barlow-Bold',brand,0,1.05)
    e=empty(P_(1270,911,.0)); e.parent=giant; rrp=lambda w,h,r: [(cx+r*math.cos(R_(a+9*i)),cy+r*math.sin(R_(a+9*i))) for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)) for i in range(11)]
    def frame(e,w,h):
        cu=bpy.data.curves.new('f','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
        for ps in (rrp(w,h,.10),rrp(w-.17,h-.17/ct,.05)):
            sp=cu.splines.new('POLY'); sp.points.add(len(ps)-1); sp.use_cyclic_u=True; [setattr(p,'co',(q[0],q[1],0,1)) for p,q in zip(sp.points,ps)]
        cu.extrude=.05; cu.bevel_depth=.022; cu.bevel_resolution=4; cu.offset=-.022; cu.materials.append(brass); o=bpy.data.objects.new('f',cu); C.sc.collection.objects.link(o); o.parent=e; o.location.z=.05; box(0,0,.02,w-.12,h-.12,.05,mat('gapm',(.002,.002,.002),.5),0,par=e)
        for sx in (-1,1): link(lathe([(.058,0),(.058,.02),(.045,.038),(.0,.040)],brass,28),'s',None,(sx*(w/2+.10),0,-.0),par=e); box(sx*(w/2+.02),0,.012,.20,.13,.024,brass,.01,par=e); box(sx*(w/2+.10),0,.040,.09,.014,.006,dark,0,(0,0,.6*sx),par=e)
    frame(e,3.10,.50/ct); e=empty(P_(200,911,.0)); e.parent=giant; frame(e,2.60,.50/ct)
glassm=mat('glassm',(.030,.020,.014),.14,.3,rvar=.05,coat=1)
# ---- the tuning screw that turns: knurled, worn bright where the fingers go
KN=.355
PHASE=int(what[6:]) if what.startswith('knobs:') else 0
def knob(par,v=None):
    e=empty((0,0,.03),(0,0,0),par); k=KN; kb=metal('kb',(.78,.47,.17),.15,0,.55,.9); kn=lambda t,h:(.020*(abs(((t*60)%1)*2-1))**1.2 if .11<h<.46 else 0); link(lathe([(k*.62,.0),(k*.62,.05),(k*.96,.06),(k*1.0,.085),(k*1.0,.12)],kb,120),'n',None,par=e); link(lathe([(k*.985,.105),(k*1.015,.125),(k*1.015,.445),(k*.97,.475)],kb,480,flute=kn),'n',None,par=e)
    link(lathe([(k*1.0,.47),(k*1.0,.495),(k*.965,.525),(k*.90,.535),(k*.865,.520),(k*.84,.508),(k*.60,.516),(k*.30,.520),(.003,.521)],turned('kt',(.80,.50,.19),.17,.6,70),160),'n',None,par=e); (box(0,k*.56,.522,.062,k*.60,.014,amber,.004,par=e) if v is not None else 0); link(lathe([(.082,.50),(.082,.535),(.070,.552),(.040,.560),(.0,.562)],chrome,48),'cap',None,par=e); e.rotation_euler[2]=R_(135-270*v) if v is not None else R_(6*rnd.randrange(60)-1.5*PHASE); return e
if VIEW=='bars': exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bars.py')).read(),'bars.py','exec'))
# ---- the snake along the hoop, thick on the left, its tail raised on the right
def snake():
    q=6.6; X=[]; base_z=lambda x: 3.35
    for j in range(0,34): x=-90+44*j; X.append((x,rimy(x)-119-24*(.5+.5*math.sin(x/96.+3.6))-10*math.sin(x/410.),base_z(x)+.16*math.sin(x/96.+2.)))
    X=[p for p in X if p[0]<1290]+[(1318,640,3.40),(1366,634,3.55),(1408,606,3.75),(1430,556,3.95),(1434,500,4.10)]
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); hz=[]
    for x,y,z in X:      # it lies on whatever is there: feel for the highest point under its width
        h_=[C.sc.ray_cast(dg,Vector((*U(x+dx,y+dy),30)),Vector((0,0,-1))) for dx in (-22,0,22) for dy in (-20,0,20)]; hz.append(max([q[1].z for q in h_ if q[0]] or [-3]))
    n_=len(X); t_=[max(hz[max(0,i-1):i+2]) for i in range(n_)]; t_=[max(t_[i],max((t_[j]-.02*(j-i)**2-.03*abs(j-i)) for j in range(n_) if abs(j-i)<9)) for i in range(n_)]; t_=[sum(t_[max(0,min(n_-1,i+d))]*w_ for d,w_ in ((-2,.1),(-1,.25),(0,.3),(1,.25),(2,.1))) for i in range(n_)]
    X=[(x,y,h+.30+(max(0,x-1318)/110.)*.35) for (x,y,z),h in zip(X,t_)]
    P=[Vector((*U(x,y),z)) for x,y,z in X]; cr=lambda a,b,c,d,t: .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); S=[]
    for i in range(len(P)-1):
        A=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]; m=max(4,int((P[i+1]-P[i]).length/.02)); S+=[cr(*A,k/m) for k in range(m)]
    S.append(P[-1]); l=[0]
    for a,b in zip(S,S[1:]): l.append(l[-1]+(b-a).length)
    T=l[-1]; bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); nn=64; V=[]; rad=lambda s_: (.345+.045*math.sin((T-s_)*.42-.9))*(1-.64*math.exp(-(T-s_)/2.6))*(1-.10*math.exp(-(T-s_)/.33))
    for i,p in enumerate(S):
        tg=(S[min(i+1,len(S)-1)]-S[max(i-1,0)]).normalized(); o_=Vector((.10*math.sin(l[i]*.7),.34+.16*math.sin(l[i]*.9),.92)); o2=(o_-tg*o_.dot(tg)).normalized(); sd=tg.cross(o2); R=rad(l[i]); V.append([bm.verts.new(p+(o2*math.cos(2*math.pi*j/nn)*.92+sd*math.sin(2*math.pi*j/nn)*1.05)*R) for j in range(nn)])
    for i in range(len(V)-1):
        for j in range(nn):
            f=bm.faces.new((V[i][j],V[i][(j+1)%nn],V[i+1][(j+1)%nn],V[i+1][j]))
            for lp,(a,b) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): lp[uv].uv=((T-l[a])/q,b/nn)
    bm.normal_update(); me=bpy.data.meshes.new('snake'); bm.to_mesh(me); bm.free(); [setattr(f,'use_smooth',True) for f in me.polygons]
    n=M('scale'); u=n.xyz(n.uv()); a,v=u[0],u[1]; fr=lambda x: n.ma('SUBTRACT',n.ma('FRACT',x),.5); au=n.ma('MULTIPLY',a,1/.0150); av=n.ma('MULTIPLY',v,15.)
    def cell(du): x=fr(n.ma('ADD',au,du)); y=fr(n.ma('ADD',av,du)); ix=n.ma('FLOOR',n.ma('ADD',au,du)); iy=n.ma('FLOOR',n.ma('ADD',av,du)); return n.ma('SQRT',n.ma('ADD',n.ma('MULTIPLY',x,x),n.ma('MULTIPLY',n.ma('MULTIPLY',y,y),1.22))),n.rng(n.ma('ABSOLUTE',y),0.,.055,1.,0.,True),x,n.ma('ADD',n.ma('MULTIPLY',ix,3.17),n.ma('MULTIPLY',iy,7.31+du))
    d1,k1,x1,i1=cell(0.); d2,k2,x2,i2=cell(.5); one=n.ma('LESS_THAN',d1,d2); two=n.ma('SUBTRACT',1.,one); sel=lambda p_,q_: n.ma('ADD',n.ma('MULTIPLY',p_,one),n.ma('MULTIPLY',q_,two)); d=n.ma('MINIMUM',d1,d2); keel=sel(k1,k2); sl=sel(x1,x2); idn=n.new('TexWhiteNoise',noise_dimensions='1D'); n.put(idn,'W',sel(i1,i2)); idn=idn.outputs['Value']
    dome=n.rng(d,.24,.53,1.,0.,True); keel=n.ma('MULTIPLY',keel,n.rng(d,.20,.46,1.,0.,True)); hgt=n.ma('ADD',n.ma('ADD',dome,n.ma('MULTIPLY',keel,.34)),n.ma('MULTIPLY',sl,-.60)); back=n.ma('ABSOLUTE',n.ma('SUBTRACT',n.ma('ABSOLUTE',n.ma('SUBTRACT',v,.5)),.5)); lam=.235
    grain=n.noise(n.obj(),16,5,.65); w=n.ma('ADD',n.ma('MULTIPLY',n.ma('ABSOLUTE',fr(n.ma('MULTIPLY',a,1/lam))),2.),n.ma('MULTIPLY',back,4.3)); w=n.ma('ADD',w,n.ma('MULTIPLY',n.ma('SUBTRACT',idn,.5),.17))
    c=n.mix(grain,(.200,.128,.070),(.350,.245,.145)); c=n.mix(n.rng(w,1.04,1.07,1.,0.),c,(.66,.54,.36)); c=n.mix(n.rng(w,.88,.91,1.,0.),c,(.040,.020,.011)); c=n.mix(n.rng(w,.58,.64,1.,0.),c,(.170,.098,.050)); c=n.mix(n.rng(back,.36,.43,0,1,True),c,(.50,.41,.28)); band=n.ma('GREATER_THAN',n.ma('FRACT',n.ma('MULTIPLY',a,1/.058)),.48); c=n.mix(n.rng(n.ma('ADD',a,n.ma('MULTIPLY',idn,.012)),.205,.212,1.,0.),c,n.mix(band,(.60,.54,.43),(.016,.012,.010)))
    c=n.mix(1.,c,n.ramp(idn,(0.,(.72,.72,.72)),(1.,(1.,1.,1.))),'MULTIPLY'); c=n.mix(n.ma('MULTIPLY',n.rng(dome,.0,.30,1.,0.),.82),c,(.010,.006,.004)); c=n.mix(n.ma('MULTIPLY',keel,.22),c,(.75,.62,.45)); n.set(Base_Color=c,Roughness=n.rng(grain,.3,.7,.27,.44),Coat_Weight=.22,Coat_Roughness=.22,Normal=n.bump(n.noise(n.obj(),70,4,.7),.12,.006,n.bump(hgt,.92,.030))); link(me,'snake',n.m)
    hn=M('horn'); o=hn.obj(); uvr=hn.xyz(hn.uv()); oz=hn.xyz(o); wn=hn.noise(o,7.,7,.65,.4); rg=hn.noise(hn.scale(o,(1.5,1.5,60.)),2.2,5,.6); seg=hn.new('ObjectInfo').outputs['Random']; low=hn.rng(uvr[1],.10,.30,0,1,True)      # dry keratin: pale where it is thin, brown at the edges, growth lines all round
    c=hn.ramp(wn,(.30,(.260,.135,.055)),(.50,(.520,.345,.165)),(.72,(.760,.600,.370))); c=hn.mix(hn.ma('MULTIPLY',hn.rng(rg,.48,.66,0,1,True),.55),c,(.170,.080,.032)); c=hn.mix(hn.ma('MULTIPLY',hn.rng(uvr[1],.0,.045,1,0,True),.80),c,(.060,.028,.012)); c=hn.mix(hn.ma('MULTIPLY',hn.rng(uvr[1],.150,.205,0,1,True),.90),c,(.050,.022,.010)); c=hn.mix(hn.ma('MULTIPLY',hn.rng(hn.ma('ABSOLUTE',oz[0]),.0,.030,1,0,True),.55),c,(.110,.050,.020)); c=hn.mix(hn.ma('MULTIPLY',seg,.35),c,(.23,.115,.05)); c=hn.mix(hn.ma('MULTIPLY',scratches(hn,o,40.),.5),c,(.75,.62,.42))
    hn.set(Base_Color=c,Roughness=hn.rng(wn,.3,.7,.26,.46),Subsurface_Weight=.28,Coat_Weight=.30,Coat_Roughness=.22,Normal=hn.bump(rg,.42,.007,hn.bump(hn.noise(o,60,4,.7),.14,.004))); hn.b.inputs['Subsurface Radius'].default_value=(.10,.045,.02)
    tg=(S[-1]-S[-6]).normalized(); piv=empty(S[-1],(0,0,0)); piv.rotation_mode='QUATERNION'; from mathutils import Quaternion; piv.rotation_quaternion=Quaternion((0,0,1),R_(-RATTLE))@tg.to_track_quat('Z','Y'); z=-.03
    rr2=random.Random(9)
    for k in range(9):      # every ring is a flat bell with two lobes and a furrow, it grips the next one; none sits quite straight
        qq=(.232-.0125*k)*rr2.uniform(.965,1.03); h=.150-.0045*k; me2=loop([(qq*.50,-.012),(qq*.72,-.004),(qq*.93,.012),(qq*1.0,.034),(qq*.985,.052),(qq*.90,.066),(qq*.80,.074),(qq*.775,.084),(qq*.815,.096),(qq*.83,.108),(qq*.77,.122),(qq*.62,.134),(qq*.40,.140)],hn.m,piv,120,sharp=80)
        for v in me2.data.vertices:
            a=math.atan2(v.co.y,v.co.x); f=1-.150*math.exp(-((abs(abs(a)-math.pi/2))/.26)**2)+.018*math.sin(a*5+k*1.7)+.010*math.sin(a*11+k); v.co.x*=f*1.16; v.co.y*=f*.80
        me2.data.update(); me2.location=(rr2.uniform(-.006,.006),0,z); me2.rotation_euler=(R_(rr2.uniform(-5,5)),R_(rr2.uniform(-4.5,4.5)+RATTLE*.16*math.sin(k*2.1+.8)),R_(rr2.uniform(-9,9))); z+=h*.80
    loop([(.052,z+.015),(.080,z+.024),(.100,z+.044),(.094,z+.078),(.064,z+.112),(.030,z+.124),(.001,z+.126)],mat('button',(.60,.43,.23),.34,.4,.5,14),piv,64,sharp=80).scale=(1.12,.82,1)
snake()
box(0,0,-16,40,30,.1,mat('bg',(.006,.010,.020),.9),0)
# ---- light: hard and cold from the upper right, warm and low from the left, a long soft strip above for the metal
KEY=[]
def lamp(*a,**k): o=area(*a,**k); KEY.append(o); return o
world((.030,.055,.110),.16); lamp((10.5,8.5,8.5),(1.,.5,-3),1.5,1.5,1150,(.56,.74,1.)); lamp((-11,1.5,5.5),(-1.,0,-2),1.2,4.,430,(1.,.52,.22)); lamp((0,11,6),(0,1,-3),12,1.0,230,(.62,.78,1.)); lamp((-3,-9,8),(0,-3,0),9,1.6,105,(1.,.74,.50))
def only(pref,ls):
    c_=bpy.data.collections.new('x')
    for q in C.sc.objects:
        if getattr(q.data,'materials',None) and any(m and any(m.name.startswith(p) for p in pref) for m in q.data.materials): c_.objects.link(q)
    if not c_.objects: c_.objects.link(empty((0,0,-60)))      # nothing here is made of it: the lamp lights nothing
    for l in ls: l.light_linking.receiver_collection=c_
only(('cu','chrome','brass','hoopm','fleshm','steel'),(lamp((-5,-7,9),(0,-1,-2),7,.7,210,(1.,.80,.60)),lamp((6,7,9),(0,-1,-2),6,.6,240,(.78,.88,1.)),lamp((0,0,17),(0,0,0),15,9,120,(1.,.93,.86))))
only(('bronze',),(lamp((-6,8,3),(0,4,-9),.6,.6,105,(1.,.86,.70)),lamp((5,-1,5),(0,4,-9),.8,.6,80,(1.,.62,.30)))); only(('CASSA','TAIKO','hem'),(lamp((-7,7,0),(-5,3.5,-9),1.,1.,95,(.80,.88,1.)),lamp((8,1,2),(5.5,3.5,-9),1.,1.,70,(1.,.74,.50))))
only(('GIANT','brand'),(lamp((-8,-1,9),(-1,-4,2),2.,2.,120,(1.,.82,.62)),lamp((8,0,8),(2,-4,2),1.5,1.5,110,(.84,.90,1.)))); only(('scale','horn'),(lamp((3,9,5.5),(1,-2,3),10,.6,330,(.84,.92,1.)),lamp((-9,-4,4.5),(0,-2,3),1.2,1.2,90,(1.,.62,.32))))
if VIEW=='bars':
    only(('rose',),(lamp((-6,9,8),(-3,1,-2),8,.45,330,(.90,.94,1.)),lamp((-9,-2,7),(-3,0,-2),1.,3.,80,(1.,.72,.45))))
    only(('alu','vtube'),(lamp((3,10,7),(4,1,-2),9,.35,330,(.88,.94,1.)),lamp((12,1,10),(4,0,-2),1.2,6.,260,(1.,.86,.68)),lamp((6,3,16),(4,0,0),3.,10,150,(.92,.96,1.))))
    tl=(lamp((-2.5,-15,2.5),(3.5,3,-5),1.0,5.,1500,(1.,.84,.62)),lamp((13.,-13,1.),(4.,3,-5),1.6,5.,1300,(.70,.84,1.)),lamp((4.5,-17,-1.),(4.,3,-5),3.5,3.,420,(1.,.93,.84)),lamp((4,9,3),(4,4,-5),9,.5,160,(1.,.95,.88))); only(('tubm','capm'),tl); pb=lamp((0,1,14),(0,1,0),9.,5.,150,(1.,.93,.82)); only(('plateb',),(pb,)); tl+=(pb,)
    only(('tong','crown','cp'),(lamp((-3,7,9),(0,1,1),5,.5,90,(.90,.95,1.)),lamp((5,-3,10),(0,0,1),4,1.,55,(1.,.80,.58)))); only(('kalw',),(lamp((-4,6,8),(0,1,0),2.,1.,130,(.95,.95,1.)),lamp((5,0,7),(0,0,1),1.,2.,60,(1.,.70,.42))))
nob=bpy.data.collections.new('nob'); nob.objects.link(empty((0,0,-60)))
if VIEW=='bars':
    for l in tl: l.light_linking.blocker_collection=nob      # past the snake and the rim, into the brass behind
for l in (lamp((-1,-9,3.5),(-1,1,-2.5),13,1.3,1250,(1.,.66,.38)),lamp((9.5,-3,2.),(3,1,-2.5),1.0,4.,420,(.62,.78,1.))): only(('cu',),(l,)); l.light_linking.blocker_collection=nob
g1=area((-4.5,-1.,-4.2),(0,4.4,-8.6),2.2,1.2,1,(1.,.42,.09)); g2=area((4.6,.2,-4.6),(0,4.4,-8.6),1.8,1.,1,(1.,.36,.06)); g1.data.energy=g2.data.energy=0
def light(name,k):
    if name=='GONG': g1.data.energy=1500*k; g2.data.energy=750*k
    else:
        for v in GLOW[name]: v.default_value=k*{'GIANT':1.7}.get(name,2.5)
def camera(x,y,w,h,ppu): c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(w,h); o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; o.location=(x,y,40); c.clip_end=200; r=C.sc.render; r.resolution_x=round(w*ppu); r.resolution_y=round(h*ppu); r.resolution_percentage=pct
C.sc.view_settings.exposure=.5; r=C.sc.render; furniture(); nm=sys.argv[9] if len(sys.argv)>9 else what.replace(':','_')
if 1:
    camera(0,0,W,H,200)
    if len(sys.argv)>5: x,y,w,h=map(float,sys.argv[5:9]); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960
if what=='where' and VIEW=='bars':
    bpy.context.view_layer.update(); at=lambda o,p: (lambda q:(q.x*100+750,480-q.y*100))(o.matrix_world@Vector(p)); f=open(out,'w'); f.write('// made by tools/design/macro.py where (VIEW=bars): one octave of marimba, vibraphone, tubular bells and kalimba, C to B, in the picture (1500 x 960)\n#pragma once\ninline constexpr float BAR_AT[4][12][4][2] = {\n')
    for k in range(4): f.write('{'+',\n'.join('{'+','.join('{%.1ff,%.1ff}'%at(WHERE[(k,pc)][0],p) for p in WHERE[(k,pc)][1])+'}' for pc in range(12))+'},\n')
    f.write('};\ninline constexpr float JEWEL_AT[4][2] = {'+','.join('{%.1ff,%.1ff}'%at(*j) for j in JEWEL)+'};\ninline constexpr float PLATE_AT[4][4][2] = {'+','.join('{'+','.join('{%.1ff,%.1ff}'%at(q,p) for p in ps)+'}' for q,ps in PLATE)+'};\n'); f.close()
elif what=='where':
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); f=open(out,'w'); f.write('// made by tools/design/macro.py where: the outlines of five kettles, bass drum, taiko and gong in the picture (1500 x 960)\n#pragma once\ninline constexpr float OUTLINE[8][32][2] = {\n'); H_=[q for q in C.sc.objects if q.name.split('.')[0]=='hide']; H_.sort(key=lambda q:['T0','T1','T2','T3','T4','CASSA','TAIKO'].index(q.data.materials[0].name)); g=[q for q in C.sc.objects if q.data and getattr(q.data,'materials',None) and q.data.materials and q.data.materials[0] and q.data.materials[0].name=='bronze'][0]
    for q in H_+[g]: R=max(math.hypot(v.co.x,v.co.y) for v in q.data.vertices)*(.985 if q is not g else 1); P=[wc(C.sc,C.sc.camera,q.matrix_world@Vector((R*math.cos(2*math.pi*i/32),R*math.sin(2*math.pi*i/32),0))) for i in range(32)]; f.write('{'+','.join('{%.1ff,%.1ff}'%(p.x*1500,(1-p.y)*960) for p in P)+'},\n')
    f.write('};\n'); f.close()
elif what=='draft':
    for q in os.environ.get('ON','').split(','):
        if q: light(q,1.)
    if os.environ.get('KNOBS','1')=='1':
        for i in range(NK): knob(empty(onrim(PX(i),0,.165),(0,0,ang(PX(i))),giant),.5+.3*math.sin(i*1.9))
    go(f'{out}/{nm}.png',spp)
else:
    [knob(empty(onrim(PX(i),0,.165),(0,0,ang(PX(i))),giant)) for i in range(NK)]
    r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'
    if what.startswith('light:') or os.environ.get('ONLY'): world((0,0,0),0); [setattr(k.data,'energy',0) for k in KEY]; amber.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0; light(os.environ.get('ONLY') or what[6:],1.)
    go(f'{out}/{nm}.exr',spp)
