"""The canyon at night: five copper kettles, bass drum, gong and taiko on the sand, a rattlesnake between them. X right, Y away, Z up, metres.
   python3 desert.py OUTDIR PERCENT SAMPLES what [states]      what: draft | base | light:NAME | bent | gong:K | rattle:K
   Linear pictures (EXR); compose.py puts light on light and makes the plugin's pictures."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common as C; from common import *
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); what=sys.argv[4]; s=C.reset(7); rnd=random.Random(4); R_=math.radians
BENT=1. if what=='bent' else 0.; GONG=float(what[5:]) if what.startswith('gong:') else 0.; RATTLE=float(what[7:]) if what.startswith('rattle:') else 0.
class N:      # nodes, short
    def __init__(s,m): s.m=m; s.t=m.node_tree; s.b=s.t.nodes.get('Principled BSDF')
    def new(s,k,**a):
        q=s.t.nodes.new('ShaderNode'+k)
        for n,v in a.items(): setattr(q,n,v)
        return q
    def put(s,q,i,v):
        if hasattr(v,'is_output'): s.t.links.new(v,q.inputs[i])
        else: q.inputs[i].default_value=v
    def ma(s,op,a,b=0.,c=None,clamp=False):
        q=s.new('Math',operation=op,use_clamp=clamp); s.put(q,0,a); s.put(q,1,b)
        if c is not None: s.put(q,2,c)
        return q.outputs[0]
    def obj(s): return s.new('TexCoord').outputs['Object']
    def uv(s): return s.new('TexCoord').outputs['UV']
    def noise(s,v,sc,det=5,rough=.55,dist=0.,out='Fac'): q=s.new('TexNoise'); s.put(q,'Vector',v); s.put(q,'Scale',sc); s.put(q,'Detail',det); s.put(q,'Roughness',rough); s.put(q,'Distortion',dist); return q.outputs[out]
    def ramp(s,f,*st):
        q=s.new('ValToRGB'); s.put(q,0,f); e=q.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for x,(p,c) in zip(e,st): x.position=p; x.color=(*c,1) if len(c)==3 else c
        return q.outputs[0]
    def rng(s,f,a,b,c,d,smooth=False): q=s.new('MapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); [s.put(q,i,v) for i,v in enumerate((f,a,b,c,d))]; return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'): q=s.new('MixRGB',blend_type=mode); s.put(q,0,f); s.put(q,1,a if hasattr(a,'is_output') else (*a,1)); s.put(q,2,b if hasattr(b,'is_output') else (*b,1)); return q.outputs[0]
    def bump(s,h,st,dist,prev=None):
        q=s.new('Bump'); s.put(q,'Height',h); s.put(q,'Strength',st); s.put(q,'Distance',dist)
        if prev is not None: s.put(q,'Normal',prev)
        return q.outputs[0]
    def scale(s,v,k): q=s.new('VectorMath',operation='MULTIPLY'); s.put(q,0,v); s.put(q,1,k); return q.outputs[0]
    def xyz(s,v): q=s.new('SeparateXYZ'); s.put(q,0,v); return q.outputs
    def set(s,**a):
        for k,v in a.items(): s.put(s.b,k.replace('_',' '),v if not (isinstance(v,tuple) and len(v)==3) else (*v,1))
def M(name): m=bpy.data.materials.new(name); m.use_nodes=True; return N(m)
GLOW={}      # every light of the scene by name: 0 in the base
def copper(name,col=(.78,.33,.16),dents=26,rough=.15):
    n=M(name); o=n.obj(); v=n.new('TexVoronoi',feature='SMOOTH_F1'); n.put(v,'Vector',o); n.put(v,'Scale',dents); n.put(v,'Smoothness',.55); w=n.noise(o,3.2,8,.62,.6); f=n.noise(o,34,4)
    dirt=n.rng(w,.46,.70,0.,1.,True); c=n.mix(dirt,col,(.16,.075,.045)); c=n.mix(n.ma('MULTIPLY',n.rng(n.noise(o,7.5,8,.7),.60,.74,0,1,True),.55),c,(.10,.20,.16))
    n.set(Base_Color=c,Metallic=n.rng(dirt,0,1,1.,.72),Roughness=n.ma('ADD',n.rng(w,.35,.75,rough,rough+.26),n.ma('MULTIPLY',f,.08)),Normal=n.bump(f,.05,.002,n.bump(v.outputs['Distance'],.55,.011))); return n.m
def skin(name,R,worn=True,seed=0.,strike=(0,-.55)):
    """calf: cloudy, with veins, grey where the felt lands. Its light comes from below, through the hide"""
    n=M(name); o=n.obj(); p=n.scale(o,(1/R,1/R,0)); q=n.new('VectorMath',operation='ADD'); n.put(q,0,p); n.put(q,1,(seed*3.1,seed*1.7,seed)); q=q.outputs[0]
    cl=n.noise(q,1.6,7,.6,.8); fine=n.noise(q,16,6,.6); vn=n.new('TexVoronoi',feature='DISTANCE_TO_EDGE'); wq=n.new('VectorMath',operation='ADD'); n.put(wq,0,q); n.put(wq,1,n.scale(n.noise(q,2.4,4,.6,0,'Color'),(.55,.55,0))); n.put(vn,'Vector',wq.outputs[0]); n.put(vn,'Scale',2.1); vein=n.rng(vn.outputs[0],0.,.035,1.,0.,True)
    r=n.new('VectorMath',operation='LENGTH'); n.put(r,0,p); r=r.outputs['Value']; d=n.new('VectorMath',operation='DISTANCE'); n.put(d,0,p); n.put(d,1,(*strike,0)); d=d.outputs['Value']
    c=n.ramp(cl,(.30,(.32,.175,.080)),(.52,(.50,.315,.165)),(.74,(.62,.43,.255))); c=n.mix(n.ma('MULTIPLY',vein,.10),c,(.30,.17,.10)); c=n.mix(n.ma('MULTIPLY',n.rng(fine,.45,.75,0,1),.22),c,(.36,.26,.17))
    if worn: c=n.mix(n.ma('MULTIPLY',n.ma('MULTIPLY',n.rng(d,.0,.42,1.,0.,True),n.rng(fine,.30,.62,.35,1.)),.62),c,(.16,.145,.135))
    c=n.mix(n.rng(r,.86,1.0,0.,.75,True),c,(.10,.065,.04))
    k=n.new('Value'); k.outputs[0].default_value=0; GLOW.setdefault(name,[]).append(k.outputs[0])
    fall=n.ma('ADD',n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',r,r),-5.0)),n.ma('MULTIPLY',n.rng(r,.0,1.02,1.,0.,True),.20)); body=n.ma('MULTIPLY',n.rng(cl,.30,.75,.62,1.25),n.ma('SUBTRACT',1.,n.ma('MULTIPLY',vein,.17)))
    e=n.ma('MULTIPLY',n.ma('MULTIPLY',fall,body),k.outputs[0]); ec=n.ramp(fall,(.0,(1.,.20,.015)),(.35,(1.,.35,.025)),(1.,(1.,.56,.10)))
    n.set(Base_Color=c,Roughness=n.rng(fine,.3,.7,.34,.50),Emission_Color=ec,Emission_Strength=e,Coat_Weight=.12,Coat_Roughness=.3,Normal=n.bump(fine,.10,.004,n.bump(cl,.12,.02))); return n.m
steel=mat('steel',(.055,.056,.060),.34,.9,.22,30,rvar=.12); chrome=mat('chrome',(.62,.58,.54),.16,1,.03,50,rvar=.08); brass=mat('brass',(.74,.45,.17),.22,1,.05,60,rvar=.10); dark=mat('dark',(.010,.009,.009),.45,.2,.2,50); iron=mat('iron',(.045,.040,.038),.42,.85,.5,60,rvar=.14); rope=mat('rope',(.30,.20,.11),.85,0,.8,160); felt=mat('felt',(.62,.55,.44),.95,0,.7,90,sheen=.5)
shellw=wood('shellw',(.030,.006,.004),(.115,.026,.014),.20,.8,2,2.2); hoopw=wood('hoopw',(.10,.045,.018),(.24,.12,.05),.30,.5,0,3); keyaki=wood('keyaki',(.040,.014,.006),(.150,.062,.024),.26,.55,2,2.0); framew=wood('framew',(.012,.007,.005),(.045,.022,.012),.24,.6,2,2.4); stick=wood('stick',(.32,.17,.07),(.50,.31,.15),.35,.4,2,4)
def empty(loc,rot=(0,0,0),par=None): e=bpy.data.objects.new('e',None); C.sc.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.parent=par; return e
def ring(R,w,h,m,par,z=0,n=160,r=.006):      # a closed hoop: width, height, soft edges
    p=[(R-w/2,z-h/2+r),(R-w/2+r,z-h/2),(R+w/2-r,z-h/2),(R+w/2,z-h/2+r),(R+w/2,z+h/2-r),(R+w/2-r,z+h/2),(R-w/2+r,z+h/2),(R-w/2,z+h/2-r)]; return loop(p,m,par,n,True)
def loop(p,m,par,n=160,closed=False,sharp=50):
    bm=bmesh.new(); V=[[bm.verts.new((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)] for r,z in p]
    for a,b in (list(zip(V,V[1:]))+([(V[-1],V[0])] if closed else [])):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.normal_update(); me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    me.set_sharp_from_angle(angle=R_(sharp)); return link(me,'loop',None,par=par)
def rod(a,b,r,m,par=None,n=20):
    a,b=Vector(a),Vector(b); d=b-a; me=lathe([(r,0),(r,d.length)],m,n); o=link(me,'rod',None,a,d.to_track_quat('Z','Y').to_euler(),par=par); return o
def hide(R,m,par,z=0,up=.0,n=192,k=44):      # the skin: a fine net, so that it can really bend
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
# ---- timpani: low on the left, as in every pit here
TIMP=[(-1.93,-.16,.480),(-.955,.06,.455),(-.015,.12,.425),(.860,.06,.385),(1.655,-.12,.350)]
def kettle(i,x,y,R):
    tilt=R_(19); a=R_(-x*5.5); e=empty((x,y,.93),(tilt,0,a)); cu=copper(f'cu{i}',(.80-.02*i,.34+.012*(i%3),.165),24+2*i)
    pr=[(R*1.0,-.015)]+[(R*(math.cos(t)**.58)*.985,-.02-R*1.16*math.sin(t)) for t in [math.pi/2*j/40 for j in range(1,40)]]+[(.004,-.02-R*1.16)]; k=loop(pr,cu,e,200); k.rotation_euler[2]=rnd.uniform(0,6)
    ring(R*1.005,.022,.030,cu,e,-.018); ring(R*1.050,.034,.034,chrome,e,.004,r=.010); loop([(R*1.0,.004),(R*1.03,.008),(R*1.036,-.004)],dark,e)
    h=hide(R*1.018,skin(f'T{i}',R,True,i+1.,(.06*math.sin(i*2.),-.60)),e,.010,BENT); h.rotation_euler[2]=0
    for j in range(8):
        t=2*math.pi*(j+.5)/8+.0; p=Vector((math.cos(t),math.sin(t),0)); q=p*R*1.095
        rod(q+Vector((0,0,-.20)),q+Vector((0,0,.030)),.0085,chrome,e); link(lathe([(.017,-.026),(.019,-.022),(.019,.004),(.015,.012),(.0,.012)],chrome,24),'nut',None,q+Vector((0,0,.026)),par=e)
        rod(q+Vector((-p.y,p.x,0))*.034+Vector((0,0,.042)),q-Vector((-p.y,p.x,0))*.034+Vector((0,0,.042)),.0062,chrome,e,14)      # the T of the tuning bolt
        o=link(cube(.050,.030,.034,chrome,.006),'ear',None,p*R*1.075+Vector((0,0,.004)),(0,0,t),par=e); o=link(cube(.075,.036,.058,steel,.008),'lug',None,p*R*1.045+Vector((0,0,-.20)),(0,0,t),par=e)
    zc=-.13; g=empty((x,y+.10,0),(0,0,a))      # the carriage: a ring that holds the kettle, struts, a foot
    ring(R*.955,.022,.034,steel,e,-R*.56,r=.006)
    for j in range(4): t=math.pi/2*j+.78; q=e.matrix_basis@Vector((math.cos(t)*R*.965,math.sin(t)*R*.965,-R*.56)); q=g.matrix_basis.inverted()@q; rod(q,(math.cos(t)*R*.74,math.sin(t)*R*.74,.05),.016,steel,g)
    loop([(R*.80,.02),(R*.80,.06),(R*.72,.075),(R*.66,.06),(R*.66,.02)],steel,g,96); link(cube(.13,.34,.022,steel,.01),'pedal',None,(0,-R*.92,.14),(R_(-18),0,0),par=g); return e
for i,(x,y,R) in enumerate(TIMP): kettle(i,x,y,R)
# ---- the bass drum on its stand
def cassa(x,y,z,R,D):
    e=empty((x,y,z),(R_(80),0,R_(-9))); loop([(R*.985,-.02),(R*.985,-D)],shellw,e,220); hide(R*.995,skin('CASSA',R,True,7.3,(.12,-.16)),e,.012,BENT)
    for zz in (.0,-D): ring(R*1.018,.045,.070,hoopw,e,zz-.012,r=.012); ring(R*.995,.02,.012,dark,e,zz+.012)
    for j in range(14):
        t=2*math.pi*(j+.5)/14; p=Vector((math.cos(t),math.sin(t),0)); q=p*R*1.052
        link(cube(.090,.040,.014,chrome,.005),'claw',None,p*R*1.022+Vector((0,0,.030)),(0,0,t),par=e); link(cube(.014,.040,.075,chrome,.005),'claw',None,p*R*1.056+Vector((0,0,-.006)),(0,0,t),par=e)
        rod(q+Vector((0,0,-.03)),q+Vector((0,0,-D*.5)),.0085,chrome,e); link(cube(.045,.045,.10,chrome,.008),'lug',None,p*R*1.012+Vector((0,0,-D*.5)),(0,0,t),par=e)
    for sx in (-1,1):
        rod((x+sx*(R+.13),y+.18,.0),(x+sx*(R+.13),y+.18,z+.05),.026,steel); link(lathe([(.055,0),(.055,.05),(.03,.07),(.0,.075)],brass,40),'knob',None,(x+sx*(R+.15),y+.18,z),(0,R_(90*sx),0))
    rod((x-R-.13,y+.18,.12),(x+R+.13,y+.18,.12),.024,steel)
cassa(-1.86,2.05,1.36,.70,.42)
# ---- the taiko: one trunk, two rows of nails
def taiko(x,y,z,R,D):
    e=empty((x,y,z),(R_(84),0,R_(10))); loop([(R*(.985+.17*math.sin(math.pi*t)),-D*t) for t in [j/40 for j in range(41)]],keyaki,e,220); hide(R*.99,skin('TAIKO',R,True,12.7,(.0,-.05)),e,.006,BENT)
    loop([(R*.985,.007),(R*1.004,.0),(R*1.018,-.03),(R*1.050,-.115),(R*1.058,-.118)],skin('hem',R,False,3.),e,200)
    nail=lathe([(.0165,0),(.0165,.003),(.0135,.009),(.007,.0125),(.0,.0135)],iron,20)
    for row in (0,1):
        for j in range(58): t=2*math.pi*(j+.5*row)/58; zz=-.044-.040*row; link(nail,'nail',None,(math.cos(t)*R*(1.0235+.0165*row),math.sin(t)*R*(1.0235+.0165*row),zz),(0,R_(90-9),t),par=e)
    for sx in (-1,1):
        o=ring(.075,.018,.018,iron,e,0,48,.006); o.location=(sx*R*1.19,0,-D*.5); o.rotation_euler=(R_(90),0,0); o=ring(.050,.02,.012,iron,e,0,48,.004); o.location=(sx*R*1.155,0,-D*.5); o.rotation_euler=(0,R_(90),0)
        a=empty((x+sx*.0,y+D*.5,0)); 
        for yy in (-.22,.25): rod((x+sx*(R*.92),y+yy+.15,.0),(x+sx*(R*.52),y+yy+.15,z-R*.86),.040,framew,None,24)
        link(cube(.09,.85,.10,framew,.02),'beam',None,(x+sx*R*.92,y+.17,.06))
    for yy in (-.22,.25): link(cube(R*2.0,.07,.10,framew,.015),'beam',None,(x,y+yy+.15,.34))
taiko(1.86,2.05,1.40,.66,.80)
# ---- the gong in its frame
gz=2.12; GX,GY=.0,2.55
def gongdisc(R):
    n=M('bronze'); o=n.obj(); r=n.new('VectorMath',operation='LENGTH'); n.put(r,0,n.scale(o,(1/R,1/R,0))); r=r.outputs['Value']; v=n.new('TexVoronoi',feature='SMOOTH_F1'); n.put(v,'Vector',o); n.put(v,'Scale',30.); n.put(v,'Smoothness',.5); w=n.noise(o,2.6,9,.62,1.); f=n.noise(o,40,5)
    lathe_=n.new('TexNoise',noise_dimensions='1D'); n.put(lathe_,'W',n.ma('MULTIPLY',r,60.)); n.put(lathe_,'Detail',3.); turned_=n.rng(r,.34,.38,0,1,True); turned2=n.ma('MULTIPLY',turned_,n.rng(r,.80,.84,1,0,True))
    c=n.mix(n.rng(w,.38,.70,0,1,True),(.60,.33,.105),(.17,.085,.035)); c=n.mix(n.ma('MULTIPLY',n.ma('SUBTRACT',1.,turned2),.86),c,(.045,.026,.016)); k=n.new('Value'); k.outputs[0].default_value=0; GLOW['GONGSELF']=[k.outputs[0]]
    n.set(Base_Color=c,Metallic=.96,Roughness=n.ma('ADD',n.rng(turned2,0,1,.36,.19),n.ma('MULTIPLY',w,.16)),Normal=n.bump(lathe_.outputs['Fac'],.10,.002,n.bump(v.outputs['Distance'],.42,.010))); return n.m
def gong(R,angle):
    top=GZ+R*.90; piv=empty((GX,GY,top),(R_(angle),0,0)); e=empty((0,0,GZ-top),(R_(90),0,0),piv)
    b=gongdisc(R); loop([(.0005,.0)]+[(R*t,.012*math.exp(-(t/.16)**2)-.004*t) for t in [j/30 for j in range(1,31)]]+[(R*1.010,-.010),(R*1.016,-.024),(R*.985,-.115),(R*.965,-.118)],b,e,240,sharp=70)
    for sx in (-1,1): x0=sx*R*.42; rod((x0,-.03,.0),(x0*1.04,.0,.31),.0095,rope,piv); link(lathe([(.02,0),(.02,.012),(.0,.012)],iron,20),'hole',None,(x0,-.012-.0,-.012),(R_(90),0,0),par=piv)
    return piv
GZ=1.47; GR=.70; gong(GR,GONG)
top=GZ+GR*.90+.31
for sx in (-1,1):
    link(cube(.095,.12,top+.10,framew,.016),'post',None,(GX+sx*(GR+.17),GY,(top+.1)/2)); link(cube(.12,.72,.11,framew,.02),'foot',None,(GX+sx*(GR+.17),GY,.055)); link(cube(.125,.15,.05,brass,.008),'cap',None,(GX+sx*(GR+.17),GY,.28))
link(cube(GR*2+.74,.13,.12,framew,.02),'beam',None,(GX,GY,top+.02))
for sx in (-1,1): o=link(cube(.17,.15,.14,brass,.012),'cap',None,(GX+sx*(GR+.37),GY,top+.02))
# ---- ground, rocks, the far canyon, the moon
def terrain(name,x0,x1,y0,y1,nx,ny,f,m):
    bm=bmesh.new(); V=[[bm.verts.new((x0+(x1-x0)*i/nx,y0+(y1-y0)*(j/ny)**1.7,0)) for i in range(nx+1)] for j in range(ny+1)]
    for r in V:
        for v in r: v.co.z=f(v.co.x,v.co.y)
    for a,b in zip(V,V[1:]):
        for i in range(nx): bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    return link(me,name,None)
from mathutils import noise as NZ
def sandm():
    n=M('sand'); o=n.obj(); w=n.new('TexWave',wave_type='BANDS',bands_direction='Y'); q=n.new('VectorMath',operation='ADD'); n.put(q,0,o); n.put(q,1,n.scale(n.noise(o,.8,3,.5,0,'Color'),(1.1,1.1,0))); n.put(w,'Vector',q.outputs[0]); n.put(w,'Scale',4.2); n.put(w,'Distortion',5.); n.put(w,'Detail',3.); n.put(w,'Detail Scale',.7); g=n.noise(o,420,3,.7); c=n.mix(n.noise(o,2.2,8,.6),(.115,.068,.046),(.19,.120,.080)); c=n.mix(n.ma('MULTIPLY',n.rng(g,.55,.75,0,1),.5),c,(.20,.10,.055))
    n.set(Base_Color=c,Roughness=.9,Normal=n.bump(g,.35,.004,n.bump(w.outputs['Fac'],.24,.020,n.bump(n.noise(o,1.6,6,.6),.5,.10)))); return n.m
terrain('sand',-14,14,-1.4,40,280,260,lambda x,y: .05*NZ.noise((x*.55,y*.5,.3))+(.9*max(0,(y-6)/20)**1.4*(1+NZ.noise((x*.12,y*.10,5)))),sandm())
def rockm(name,a,b,fog,fogc):
    n=M(name); o=n.obj(); z=n.xyz(o)[2]; w=n.noise(o,.7,8,.6); band=n.new('TexNoise',noise_dimensions='1D'); n.put(band,'W',n.ma('ADD',n.ma('MULTIPLY',z,2.1),n.ma('MULTIPLY',w,.9))); n.put(band,'Detail',6.); n.put(band,'Scale',1.6); c=n.mix(n.rng(band.outputs['Fac'],.35,.65,0,1),a,b); n.set(Base_Color=c,Roughness=.95,Normal=n.bump(n.noise(o,3.,10,.65),1.,.35,n.bump(band.outputs['Fac'],.9,.30)),Emission_Color=(*fogc,1),Emission_Strength=fog); return n.m
def mesa(x,y,w,h,d,seed,m):
    """a butte: steep, layered, with a slope of rubble at its foot"""
    n=150; rows=46; bm=bmesh.new(); V=[]
    for j in range(rows+1):
        t=j/rows; row=[]
        for i in range(n):
            a=2*math.pi*i/n; cx,sy=math.cos(a),math.sin(a); base=(abs(cx)**4+abs(sy)**4)**-.25; z=h*t; slope=1+.75*max(0,(.34-t)/.34)**1.5; ledge=.035*(math.floor(t*9+NZ.noise((seed,t*4,0))*.8)%2); f=1+.16*NZ.noise((cx*2.2+seed,sy*2.2,t*.7))+.09*NZ.noise((cx*7+seed,sy*7,t*1.6))+.035*NZ.noise((cx*19,sy*19+seed,t*5)); row.append(bm.verts.new((x+cx*base*w*slope*(f-ledge),y+sy*base*d*slope*(f-ledge),z*(1+.05*NZ.noise((cx*3+seed,sy*3,9)))-.3)))
        V.append(row)
    for a,b in zip(V,V[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(V[-1]); bm.normal_update(); me=bpy.data.meshes.new('mesa'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    me.set_sharp_from_angle(angle=R_(38)); return link(me,'mesa',None)
near_=rockm('near',(.20,.075,.040),(.34,.15,.075),0.,(0,0,0)); mid=rockm('mid',(.17,.075,.050),(.28,.14,.085),.0022,(.20,.34,.62)); far=rockm('far',(.12,.07,.06),(.18,.11,.09),.0060,(.20,.34,.62))
for q in ((-10.5,17,4.2,6.0,3.,1.3,near_),(10.8,16,3.9,6.6,3.,5.1,near_),(-6.6,30,2.4,4.3,2.,8.2,mid),(1.6,34,1.7,3.7,1.6,3.7,mid),(-15,46,5.5,5.4,3,11.,far),(-2.4,52,1.5,4.9,1.5,6.6,far),(17.5,50,3.6,4.5,3,2.2,far),(6.2,56,2.6,3.4,1.6,4.4,far)): mesa(*q)
for i in range(46):      # stones lying about
    x=rnd.uniform(-3.6,3.6); y=rnd.uniform(1.2,7); r=rnd.choice((.02,.03,.03,.05,.08)); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    for v in bm.verts: v.co*=1+.45*NZ.noise(v.co*(1.1/r)+Vector((i,0,0))); v.co.z*=.62
    me=bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); me.materials.append(near_); [setattr(q,'use_smooth',True) for q in me.polygons]; link(me,'st',None,(x,y,r*.3))
def sky():
    n=M('sky'); o=n.obj(); z=n.xyz(o)[2]; cl=n.noise(n.scale(o,(.045,.045,.16)),1.6,9,.62,.6); st=n.new('TexVoronoi',feature='F1'); n.put(st,'Vector',o); n.put(st,'Scale',.95); star=n.ma('MULTIPLY',n.rng(st.outputs['Distance'],.0,.034,1.,0.),n.rng(n.noise(o,.30,2),.36,.70,0.,1.)); g=n.ramp(n.rng(z,0,26,0,1),(.0,(.0165,.033,.068)),(.30,(.0070,.0155,.037)),(1.,(.0018,.0042,.013))); c=n.mix(n.ma('MULTIPLY',n.rng(cl,.48,.78,0,1,True),.60),g,(.035,.060,.110)); c=n.mix(1.,c,n.mix(star,(0,0,0),(1.5,1.6,1.8)),'ADD'); n.set(Base_Color=(0,0,0),Roughness=1.,Emission_Color=c,Emission_Strength=1.); n.put(n.b,'Specular IOR Level',0.); return n.m
o=link(cube(130,.1,60,sky(),0),'sky',None,(0,70,18)); o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False
def moon():
    n=M('moon'); o=n.obj(); w=n.noise(o,.62,8,.6,.3); e=n.ramp(w,(.36,(.34,.40,.50)),(.56,(.86,.90,.96)),(.70,(1.,1.,1.))); n.set(Base_Color=(0,0,0),Emission_Color=e,Emission_Strength=1.55); return n.m
MX,MZ=10.5,5.05; o=link(lathe([(2.05,0),(.001,.0)],moon(),128),'moon',None,(MX,66,MZ),(R_(90),0,0)); o.visible_diffuse=False; o.visible_glossy=False
def veil(x,y,z,w,h,col,st,p=1.6):      # thin light in the air
    n=M('veil'); n.t.nodes.remove(n.b); n.b=None; o_=[q for q in n.t.nodes if q.type=='OUTPUT_MATERIAL'][0]; u=n.xyz(n.uv()); a=n.ma('SUBTRACT',u[0],.5); b=n.ma('SUBTRACT',u[1],.5); r=n.ma('SQRT',n.ma('ADD',n.ma('MULTIPLY',a,a),n.ma('MULTIPLY',b,b))); f=n.ma('POWER',n.rng(r,0,.5,1,0,True),p); em=n.new('Emission'); n.put(em,0,(*col,1)); n.put(em,1,n.ma('MULTIPLY',f,st)); ad=n.new('AddShader'); n.put(ad,0,em.outputs[0]); n.put(ad,1,n.new('BsdfTransparent').outputs[0]); n.put(o_,0,ad.outputs[0])
    me=bpy.data.meshes.new('v'); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o=link(me,'veil',n.m,(x,y,z)); o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False; return n
veil(MX,65,MZ,26,26,(.42,.60,1.),.16,2.2); veil(0,40,2,110,13,(.18,.34,.70),.045,1.); veil(0,13,.5,44,4.5,(.18,.32,.66),.030,1.)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'snake.py')).read()) if os.environ.get('SNAKE','1')=='1' else None
# ---- light: the moon hard and cold from the upper right, the sky, a last breath of embers from the left
KEY=[]
def lamp(*a,**k): o=area(*a,**k); KEY.append(o); return o
world((.030,.062,.135),.10); WORLD=.42
lamp((5.2,5.5,7.5),(0,1.0,.8),1.1,1.1,330,(.62,.78,1.)); lamp((-6.5,-2.0,4.2),(-.5,.6,.9),2.6,1.8,20,(.55,.72,1.)); lamp((0,-7.5,5.5),(0,.8,1.1),7,1.5,16,(.62,.76,1.)); lamp((-4.6,3.8,.6),(-1.0,.6,.9),.8,.8,16,(1.,.44,.14)); lamp((0,1.0,6.5),(0,.4,1.),6,1.2,20,(.70,.82,1.))
def only(pref,ls):
    c_=bpy.data.collections.new('x')
    for q in C.sc.objects:
        if getattr(q.data,'materials',None) and any(m and any(m.name.startswith(p) for p in pref) for m in q.data.materials): c_.objects.link(q)
    for l in ls: l.light_linking.receiver_collection=c_
only(('cu','chrome','brass'),(lamp((-3.2,-5.0,1.7),(-.6,0,.7),2.6,.35,190,(1.,.70,.44)),lamp((4.4,-3.2,1.5),(1.0,0,.7),.5,1.6,90,(.62,.78,1.)),lamp((0,-5.4,.25),(0,0,.6),6.5,.25,60,(1.,.62,.36))))
only(('bronze',),(lamp((-2.6,-1.4,3.0),(GX,GY,GZ),1.6,.5,42,(.70,.82,1.)),lamp((1.6,-2.5,.8),(GX,GY,GZ),1.2,.5,9,(1.,.60,.30))))
only(('keyaki','shellw','framew'),(lamp((-2.2,-3.0,4.6),(0,2.3,1.4),5.,.5,40,(.66,.80,1.)),))
only(('CASSA',),(lamp((-4.6,-3.0,3.6),(-1.9,2.0,1.4),1.4,.8,64,(.74,.82,1.)),lamp((1.2,-3.5,2.6),(-1.9,2.0,1.4),.8,.8,20,(1.,.74,.50))))
only(('scale','horn'),(lamp((-1.6,-1.8,3.4),(.4,2.5,2.3),1.6,.4,26,(.72,.84,1.)),lamp((2.6,-.6,2.0),(.9,2.5,2.0),.6,.8,16,(1.,.66,.38))))
lamp((14,2,14),(0,34,3),6,6,5200,(.60,.76,1.),False)
fl=area((GX-.9,GY-1.9,.42),(GX,GY,GZ+.1),.9,.5,1,(1.,.42,.10)); fl.data.energy=0; fl2=area((GX+.95,GY-1.7,.5),(GX,GY,GZ),.7,.4,1,(1.,.36,.07)); fl2.data.energy=0; fl3=area((GX,GY+.55,GZ),(GX,GY-3,GZ),1.1,1.1,1,(1.,.40,.09)); fl3.data.energy=0
def light(name,k):
    if name=='GONG': fl.data.energy=150*k; fl2.data.energy=75*k; fl3.data.energy=0
    else:
        for v in GLOW[name]: v.default_value=k*(3.6 if name[0]=='T' and name!='TAIKO' else 3.0)
c=bpy.data.cameras.new('c'); c.sensor_width=36; o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; r=C.sc.render; r.resolution_x=2800; r.resolution_y=1152; r.resolution_percentage=pct
o.location=(0,-6.9,1.98); aim=Vector((0,.8,1.325)); o.rotation_euler=(aim-o.location).to_track_quat('-Z','Y').to_euler(); c.lens=36/(2*math.tan(R_(21.2))); c.dof.use_dof=False; C.sc.cycles.transparent_max_bounces=12
C.sc.view_settings.exposure=.6
def border(x0,y0,x1,y1): r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x0/1400; r.border_max_x=x1/1400; r.border_min_y=1-y1/576; r.border_max_y=1-y0/576
if len(sys.argv)>5: border(*map(float,sys.argv[5:9]))
if what=='where':      # where the skins and the gong are in the picture (window units), for the mouse: src/Where.h
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); f=open(out,'w'); f.write('// made by tools/design/desert.py where: the outlines of five kettles, bass drum, taiko and gong in the window (1400 x 576)\n#pragma once\ninline constexpr float OUTLINE[8][32][2] = {\n')
    H_=[q for q in C.sc.objects if q.name.split('.')[0]=='hide']; H_.sort(key=lambda q:['T0','T1','T2','T3','T4','CASSA','TAIKO'].index(q.data.materials[0].name)); g=[q for q in C.sc.objects if q.data and getattr(q.data,'materials',None) and q.data.materials and q.data.materials[0] and q.data.materials[0].name=='bronze'][0]
    for q in H_+[g]:
        R=max(math.hypot(v.co.x,v.co.y) for v in q.data.vertices)*(.985 if q is not g else 1); P=[wc(C.sc,C.sc.camera,q.matrix_world@Vector((R*math.cos(2*math.pi*i/32),R*math.sin(2*math.pi*i/32),0))) for i in range(32)]; f.write('{'+','.join('{%.1ff,%.1ff}'%(p.x*1400,(1-p.y)*576) for p in P)+'},\n')
    f.write('};\n'); f.close()
elif what=='draft':
    for n in os.environ.get('ON','').split(','):
        if n: light(n,1.)
    go(f'{out}/{sys.argv[9] if len(sys.argv)>9 else "draft"}.png',spp)
else:
    r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'
    if what.startswith('light:') or os.environ.get('ONLY'):
        world((0,0,0),0); [setattr(k.data,'energy',0) for k in KEY]; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name.split('.')[0] in('sky','moon','veil')]
        for m in bpy.data.materials:
            if m.name in('mid','far'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
        light(os.environ.get('ONLY') or what[6:],1.)
    go(f"{out}/{(sys.argv[9] if len(sys.argv)>9 else what.replace(':','_'))}.exr",spp)
