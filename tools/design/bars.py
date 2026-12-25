"""The second picture: marimba, vibraphone, tubular bells and kalimba instead of the drums; the rim, the screws and the snake are those of macro.py,
   which runs this file when VIEW=bars. One octave of each is seen, C to B: that is what the mouse plays and what lights up."""
FIRE=lambda t,n: n.ramp(t,(.0,(1.,.12,.006)),(.45,(1.,.30,.018)),(1.,(1.,.62,.16)))
def feed(n,name,col,st): kk=n.new('Value'); kk.outputs[0].default_value=0; GLOW.setdefault(name,[]).append(kk.outputs[0]); n.set(Emission_Color=col,Emission_Strength=n.ma('MULTIPLY',st,kk.outputs[0]))
def rnd_(n): return n.new('ObjectInfo').outputs['Random']
def shifted(n,o,k=9.): q=n.new('VectorMath',operation='ADD'); n.put(q,0,o); c=n.new('CombineXYZ'); r=rnd_(n); n.put(c,0,n.ma('MULTIPLY',r,k)); n.put(c,1,n.ma('MULTIPLY',r,k*2.7)); n.put(c,2,n.ma('MULTIPLY',r,k*1.3)); n.put(q,1,c.outputs[0]); return q.outputs[0]
def rosewood(name,glow=None):      # oiled palisander: dark veins on red brown, open pores, a dull place where the mallets land; struck, the veins glow like charcoal
    n=M(name); o=n.obj(); q=shifted(n,o); g=n.noise(n.scale(q,(7.5,.30,7.5)),1.5,9,.66,1.1); g2=n.noise(n.scale(q,(30.,.62,30.)),1.4,7,.70,.6); f=n.noise(n.scale(q,(95.,3.2,95.)),1.,4,.7); r=rnd_(n); x=n.xyz(o); sc=scratches(n,q,11.)
    vein=n.ma('MAXIMUM',n.rng(g,.52,.60,0,1,True),n.ma('MULTIPLY',n.rng(g2,.54,.64,0,1,True),.75)); c=n.ramp(g,(.26,(.215,.082,.040)),(.44,(.135,.045,.022)),(.60,(.062,.019,.011)),(.78,(.115,.037,.020))); c=n.mix(n.ma('MULTIPLY',vein,.62),c,(.024,.0085,.0065)); c=n.mix(n.ma('MULTIPLY',n.rng(f,.58,.72,0,1),.75),c,(.012,.005,.004)); c=n.mix(1.,c,n.ramp(r,(0.,(.66,.66,.68)),(1.,(1.40,1.25,1.10))),'MULTIPLY')
    wear=n.ma('MULTIPLY',n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',x[1],x[1]),-3.2)),n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',x[0],x[0]),-9.))); wear=n.ma('MULTIPLY',wear,n.rng(n.noise(q,9.,6,.7),.35,.62,.2,1.)); c=n.mix(n.ma('MULTIPLY',wear,.42),c,(.34,.165,.095)); c=n.mix(n.ma('MULTIPLY',sc,.45),c,(.42,.20,.11))
    n.set(Base_Color=c,Roughness=n.ma('ADD',n.rng(g2,.3,.7,.20,.36),n.ma('MULTIPLY',wear,.26)),Coat_Weight=.35,Coat_Roughness=.16,Normal=n.bump(f,-.45,.006,n.bump(vein,-.16,.010,n.bump(sc,-.3,.003))))
    if glow:
        al=n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',x[1],x[1]),-.62)); hot=n.ma('MULTIPLY',al,n.ma('ADD',n.ma('MULTIPLY',vein,1.35),n.ma('MULTIPLY',n.rng(n.noise(q,3.,5,.6),.35,.7,0,1,True),.16))); feed(n,glow,FIRE(hot,n),hot)
    return n.m
def bright(name,col,rough,brush=(70.,1.6,70.),glow=None,mode='bar',blue=0.,an=0.):      # drawn or milled metal with traces of use; struck, it is hot where the mallet met it
    n=M(name); o=n.obj(); q=shifted(n,o,5.); b=n.noise(n.scale(q,brush),1.,4,.7); w=n.noise(q,.9 if mode=='bar' else 1.5,6,.60,.3); f=n.noise(q,40.,5,.7); sc=scratches(n,q,13.); x=n.xyz(o); r=rnd_(n)
    dirt=n.rng(w,.60,.80,0,1,True); fine_=.10 if mode=='tube' else .30; c=n.mix(n.ma('MULTIPLY',n.rng(b,.35,.7,0,1),fine_),col,tuple(v*.62 for v in col)); c=n.mix(n.ma('MULTIPLY',dirt,.42),c,(col[0]*.30,col[1]*.27,col[2]*.24)); c=n.mix(n.ma('MULTIPLY',n.rng(f,.63,.75,0,1),.35),c,tuple(v*.18 for v in col)); c=n.mix(n.ma('MULTIPLY',sc,.5),c,tuple(min(1,v*1.4) for v in col)); c=n.mix(1.,c,n.ramp(r,(0.,(.86,.86,.88)),(1.,(1.06,1.04,1.))),'MULTIPLY'); ro=n.ma('ADD',n.rng(w,.3,.75,rough,rough+.07),n.ma('MULTIPLY',b,.10*fine_/.3))
    if mode=='bar': wear=n.ma('MULTIPLY',n.ma('MULTIPLY',n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',x[1],x[1]),-4.)),n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('MULTIPLY',x[0],x[0]),-11.))),n.rng(n.noise(n.scale(q,(3.,1.,3.)),16.,7,.75),.42,.66,.0,1.)); ro=n.ma('ADD',ro,n.ma('MULTIPLY',wear,.075)); c=n.mix(n.ma('MULTIPLY',wear,.22),c,tuple(v*.55 for v in col))
    if blue: t=n.rng(x[1],-blue,-blue*.35,1.,0.,True); c=n.mix(n.ma('MULTIPLY',t,.80),c,n.ramp(t,(0.,(.42,.24,.09)),(.35,(.30,.12,.06)),(.65,(.10,.07,.16)),(1.,(.045,.075,.19))))      # heat colours towards the free end
    n.set(Base_Color=c,Metallic=n.rng(dirt,0,1,1.,.80),Roughness=ro,Normal=n.bump(b,.10*(fine_/.3)**2,.0025,n.bump(sc,-.28,.002,n.bump(f,.07,.003))))
    if an: vt=n.new('VectorTransform',vector_type='VECTOR',convert_from='OBJECT',convert_to='WORLD'); n.put(vt,0,(0.,1.,0.)); n.set(Anisotropic=an,Tangent=vt.outputs[0])
    if glow:
        if mode=='bar': hot=n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('ADD',n.ma('MULTIPLY',n.ma('MULTIPLY',x[1],x[1]),1.9),n.ma('MULTIPLY',n.ma('MULTIPLY',x[0],x[0]),4.5)),-1.))
        elif mode=='tube': hot=n.ma('EXPONENT',n.ma('MULTIPLY',n.ma('ABSOLUTE',x[2]),-.85))
        else: hot=n.rng(x[1],-1.9,.35,1.,0.,True)
        hot=n.ma('MULTIPLY',hot,n.rng(w,.25,.7,.72,1.12)); feed(n,glow,FIRE(hot,n),hot)
    return n.m
def ember(name,glow,k=1.): n=M(name); f=n.noise(n.obj(),2.2,6,.6); n.set(Base_Color=(.004,.003,.003),Roughness=.9); feed(n,glow,FIRE(n.rng(f,.3,.7,.2,1.),n),n.ma('MULTIPLY',n.rng(f,.25,.7,.5,1.2),k)); return n.m
def barmesh(w,l,h,rt,m,ends=.05,arch=.10,nx=9,ny=28):      # a bar: long edges round, top a touch convex, hollowed from below
    bm=bmesh.new(); pr=[(-w/2,-h/2)]+[(-w/2+rt-rt*math.cos(R_(a)),h/2-rt+rt*math.sin(R_(a))) for a in range(0,91,15)]; pr+=[(-w/2+rt+(w-2*rt)*j/nx,h/2+.012*(1-((2*j/nx-1)**2))) for j in range(1,nx)]; pr+=[(w/2-rt+rt*math.sin(R_(a)),h/2-rt+rt*math.cos(R_(a))) for a in range(0,91,15)]+[(w/2,-h/2)]; ys=[-l/2,-l/2+ends*.12,-l/2+ends*.45,-l/2+ends]+[-l/2+ends+(l-2*ends)*j/ny for j in range(1,ny)]+[l/2-ends,l/2-ends*.45,l/2-ends*.12,l/2]; V=[]
    for y in ys:
        d=min(y+l/2,l/2-y); s=1-(1-min(1,d/ends))**2; k=ends*(1-math.sqrt(max(0,s))); V.append([bm.verts.new((x*(1-k*1.1/w),y,(z-k*.8 if z>0 else z+(arch*math.cos(math.pi*y/l*1.5) if abs(y)<l/3 else 0)))) for x,z in pr])
    for a,b in zip(V,V[1:]):
        for i in range(len(pr)): j=(i+1)%len(pr); bm.faces.new((a[i],a[j],b[j],b[i]))
    bm.faces.new(V[0][::-1]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new('bar'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for q in me.polygons: q.use_smooth=True
    me.set_sharp_from_angle(angle=R_(42)); return me
cordm=mat('cord',(.40,.34,.26),.8,0,.6,120,sheen=.3); rubber=mat('rubber',(.012,.011,.011),.55,0,.2,80); felt=mat('felt',(.115,.012,.010),.95,0,1.,170,sheen=.8); rail=woodm('rail',(.022,.009,.005),(.070,.028,.013),1.,.30,.5,0); black=metal('black',(.030,.030,.032),.34,0,.6,1.,False)
def curve(pts,r,m,par,cyc=False):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyc; [setattr(q,'co',(*p,1)) for q,p in zip(sp.points,pts)]; cu.materials.append(m); o=bpy.data.objects.new('c',cu); C.sc.collection.objects.link(o); o.parent=par; return o
def cord(a,b,r,par,sag=0.):      # three strands, twisted
    a,b=Vector(a),Vector(b); L=(b-a).length; d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); n=max(6,int(L/.022))
    for k in range(3): curve([a+d*L*i/n+Vector((0,0,-sag*math.sin(math.pi*i/n)))+(u*math.cos(i*.022/(r*2.1)+k*2.094)+v*math.sin(i*.022/(r*2.1)+k*2.094))*r*.55 for i in range(n+1)],r*.58,cordm,par)
def screwhead(p,r,m,par,rot=(0,0,0)): link(lathe([(r,0),(r,r*.35),(r*.8,r*.7),(.0,r*.75)],m,28),'s',None,p,rot,par=par); box(p[0],p[1],p[2]+r*.72,r*1.6,r*.26,r*.12,dark,0,(0,0,rnd.uniform(0,3)),par=par)
WHERE={}; JEWEL=[None]*4; PLATE=[None]*4
def note(kind,pc,o,pts): WHERE[(kind,pc)]=(o,[Vector(p) for p in pts])
NAT=(0,2,4,5,7,9,11); ACC={1:.5,3:1.5,6:3.5,8:4.5,10:5.5}
def jewel(e,kind,x,y,z,r=.105):
    q=empty((x,y,z),(0,0,0),e); link(lathe([(r*1.5,-.02),(r*1.5,r*.20),(r*1.35,r*.42),(r*1.12,r*.50),(r*1.0,r*.40),(r*.98,.0)],brass,60),'z',None,par=q); link(lathe([(r*.98,.0),(r*.93,r*.30),(r*.76,r*.46),(r*.4,r*.44),(.002,r*.40)],glassm,48),'l',None,par=q); JEWEL[kind]=(q,(0,0,r*.45))
platem=metal('plateb',(.70,.42,.15),.20,0,.7)
def nameplate(e,kind,t,x,y,z,w,rot=(0,0,0),size=.150,h=.27):
    q=empty((x,y,z),rot,e); link(cube(w,h,.035,platem,.012),'plate',None,(0,0,0),par=q); [screwhead((sg*(w/2-.055),0,.018),.024,chrome,q) for sg in (-1,1)]
    f=fonts.setdefault('Barlow-Bold',bpy.data.fonts.load(D+'Barlow-Bold.ttf')); c=bpy.data.curves.new('n','FONT'); c.body=t; c.font=f; c.size=size; c.space_character=1.03; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.001; c.materials.append(dark); o=bpy.data.objects.new('n',c); C.sc.collection.objects.link(o); o.parent=q; o.location=(0,-.004,.0185); room=w-.20; bpy.context.view_layer.update(); k=min(1.,room/max(.01,o.dimensions.x)); o.scale=(k,1,1); PLATE[kind]=(q,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)]); return q
PUSH=-.040 if BENT else 0.
inlay=mat('inlay',(.62,.40,.16),.34,.85,rvar=.08)
cutm=mat('cut',(.045,.045,.050),.45,.6,rvar=.05)
def keys(kind,e,m,pitch,w,h,rt,Ln,La,zup,gap,arch,ends):
    """two rows of bars as on a keyboard, on cords between posts; local x: along the row, y: away from the player"""
    ln=lambda k: Ln[0]+(Ln[1]-Ln[0])*k/6; la=lambda k: La[0]+(La[1]-La[0])*k/5.5; X=lambda k:(k-3)*pitch
    for i,pc in enumerate(NAT): l=ln(i); o=link(barmesh(w,l,h,rt,m,ends,arch),'bar',None,(X(i),-l/2,PUSH),(R_(rnd.uniform(-.25,.25)),0,R_(rnd.uniform(-.35,.35))),par=e); note(kind,pc,o,[(-w/2,-l/2,h/2),(w/2,-l/2,h/2),(w/2,l/2,h/2),(-w/2,l/2,h/2)])
    for pc,k in ACC.items(): l=la(k); o=link(barmesh(w,l,h,rt,m,ends,arch),'bar',None,(X(k),gap+l/2,zup+PUSH),(R_(rnd.uniform(-.25,.25)),0,R_(rnd.uniform(-.35,.35))),par=e); note(kind,pc,o,[(-w/2,-l/2,h/2),(w/2,-l/2,h/2),(w/2,l/2,h/2),(-w/2,l/2,h/2)])
    names='C C# D D# E F F# G G# A A# B'.split(); f=fonts.setdefault('Barlow-SemiBold',bpy.data.fonts.load(D+'Barlow-SemiBold.ttf'))
    for pc in range(12):      # the note is cut into the metal, burnt into the wood, at the far end
        o=WHERE[(kind,pc)][0]; l=ln(NAT.index(pc)) if pc in NAT else la(ACC[pc]); c=bpy.data.curves.new('n','FONT'); c.body=names[pc].replace('#','\u266f') if False else names[pc]; c.font=f; c.size=.200; c.align_x='CENTER'; c.align_y='CENTER'; c.materials.append(cutm if kind else inlay); q=bpy.data.objects.new('n',c); C.sc.collection.objects.link(q); q.parent=o; q.location=(0,l/2-.30,h/2+.0135); q.scale=(1,1.25,1)
    return X,ln,la
def post(e,x,y,z,top,m=chrome):      # a fork that carries the cord, a rubber sleeve on each prong
    rod((x,y,z),(x,y,top-.10),.030,m,e,20); curve([(x+.055*math.cos(R_(a)),y,top-.03+.075*math.sin(R_(a))) for a in range(180,361,15)]+[(x+.055,y,top+.05)],.017,m,e); curve([(x-.055,y,top-.03),(x-.055,y,top+.05)],.017,m,e); [rod((x+s_*.055,y,top-.01),(x+s_*.055,y,top+.06),.026,rubber,e,16) for s_ in (-1,1)]
def bed(e,kind,x0,x1,y0,y1,z,k=1.): box((x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,.02,ember(f'ember{kind}{y0:.1f}',('MAR','VIB','TUB','KAL')[kind],k*.30),0,par=e)
def rows(kind,e,X,ln,la,pitch,h,zup,gap,railm,postm,n0=.215,end=7.2):
    hc=h*.05
    for row in (0,1):
        z=zup*row; far=lambda x: (gap+la(x/pitch+3)*(1-n0) if row else -ln(x/pitch+3)*n0); near=lambda x: (gap+la(x/pitch+3)*n0 if row else -ln(x/pitch+3)*(1-n0))
        for yy in (far,near):
            xs=[X(k)+pitch/2 for k in range(-1,7 if end>7 else 6)] if not row else [X(k) for k in range(0,7 if end>7 else 6)]; a,b=Vector((X(-1.2),yy(X(-1.2)),z)),Vector((X(end),yy(X(end)),z)); d=(b-a); L=d.length; an=math.atan2(d.y,d.x)
            box((a.x+b.x)/2,(a.y+b.y)/2,z-h/2-.30,L,.24,.34,railm,.035,(0,0,an),par=e); box((a.x+b.x)/2,(a.y+b.y)/2,z-h/2-.115,L,.17,.035,felt,.010,(0,0,an),par=e); cord(a+Vector((0,0,hc)),b+Vector((0,0,hc)),.026,e)
            for x in xs: post(e,x,yy(x),z-h/2-.14,z+hc+.02,postm)
# ---- marimba, left: seven wooden bars run under the snake, five more lie above them
marm=rosewood('rose','MAR'); em=empty((*U(292,338),-1.35),(-KT,0,R_(3.2)),None,1.); mp,mh=.925,.25
X,ln,la=keys(0,em,marm,mp,.80,mh,.085,(4.75,4.05),(3.75,3.15),.40,-.16,.10,.06); rows(0,em,X,ln,la,mp,mh,.40,-.16,rail,brass,end=6.6)
mtube=metal('mtube',(.70,.40,.15),.20,0,.8,1.,True)
for i in range(7): rod((X(i),-ln(i)*.5,-.62),(X(i),-ln(i)*.5,-3.2),.375,mtube,em,60)
for k in ACC.values(): rod((X(k),-.16+la(k)*.5,-.25),(X(k),-.16+la(k)*.5,-3.),.375,mtube,em,60)
box(X(6)+.62,-.55,-.20,.16,7.6,.78,rail,.05,par=em)
bed(em,0,X(-1.4),X(6.6),-4.9,-.2,-1.9); bed(em,0,X(-1.4),X(6.6),.1,3.9,-1.3)
box(X(2.5),1.72,.28,.96,1.02,.12,rail,.04,par=em); nameplate(em,0,'MARIMBA',X(2.5),1.50,.47,.88,(R_(33),0,0)); jewel(em,0,X(2.5),2.03,.345,.092)
# ---- vibraphone, right: aluminium, a disc turns in the tube one can look into
vibm=bright('alu',(.78,.77,.75),.21,glow='VIB',an=.42); ev=empty((*U(1212,408),-1.25),(-KT,0,R_(-4.0)),None,1.); vp,vh=.915,.165; X2,l2,a2=keys(1,ev,vibm,vp,.785,vh,.030,(4.0,3.3),(3.0,2.45),.34,-.10,.05,.025); rows(1,ev,X2,l2,a2,vp,vh,.34,-.10,black,chrome)
vtube=bright('vtube',(.50,.51,.53),.22,(1.6,1.6,60.),mode='x')
for i in range(7): rod((X2(i),-l2(i)*.5,-.58),(X2(i),-l2(i)*.5,-3.2),.36,vtube,ev,60)
for k in ACC.values(): rod((X2(k),-.10+a2(k)*.5,-.24),(X2(k),-.10+a2(k)*.5,-3.),.36,vtube,ev,60)
box(X2(3),-l2(3)*.36,-.40,9.,.30,.10,felt,.02,par=ev)
bed(ev,1,X2(-1.4),X2(7.4),-4.2,-.2,-1.9); bed(ev,1,X2(-1.4),X2(7.4),.1,3.1,-1.3)
def throat(e,x,y,z,r):      # the open tube between D# and F#: rim, inside, shaft and disc
    q=empty((x,y,z),(0,0,0),e); loop([(r,-1.6),(r,.0),(r+.012,.018),(r+.042,.018),(r+.055,.0),(r+.055,-1.6)],vtube,q,120); link(lathe([(r+.001,-1.55),(.001,-1.55)],ember('emberD','VIB',1.4),48),'g',None,par=q)
    rod((-r-1.6,0,-.24),(r+1.6,0,-.24),.026,chrome,q,20); s_=empty((0,0,-.24),(R_(90-DISC),0,0),q); d=link(lathe([(.0,-.008),(r*.955,-.008),(r*.965,0),(r*.955,.008),(.0,.008)],turned('disc',(.80,.52,.21),.20,.6,60),90),'d',None,par=s_); [box(sx*r*.45,0,.016,.11,.075,.016,brass,.004,par=s_) or screwhead((sx*r*.45,0,.024),.020,chrome,s_) for sx in (-1,1)]; return q
DISC=float(what[5:]) if what.startswith('disc:') else 0.
for q in [o for o in C.sc.objects if o.name.startswith('c') and False]: pass
throat(ev,X2(2.5),1.30,.26,.40); box(X2(2.5),.22,.26,.99,.40,.10,black,.03,par=ev); nameplate(ev,1,'VIBRAPHONE',X2(2.5),.20,.48,.98,(R_(26),0,0)); box(X2(2.5),2.42,.30,.42,.40,.12,black,.05,par=ev); jewel(ev,1,X2(2.5),2.42,.37,.092)
# ---- tubular bells behind it: brass, hung on cords from a rack, the cap is where the hammer lands
SW=float(what[4:]) if what.startswith('sway:') else 0.
tubm=bright('tubm',(.80,.52,.20),.13,(1.4,1.4,42.),glow='TUB',mode='tube'); capm=turned('capm',(.84,.56,.23),.16,.6,60)
def bell(pc,x,y,z,r,L):
    p=empty((*U(x,y-34),z),(R_(40),0,0),None,1.); p.rotation_euler=(R_(-52)-R_(SW),R_(SW*.55),0); e=empty((0,0,-.34),(0,0,0),p); o=link(lathe([(r*.80,-L),(r,-L),(r,-.10),(r*1.012,-.095)],tubm,72),'tube',None,par=e); link(lathe([(r*1.012,-.16),(r*1.055,-.15),(r*1.055,.02),(r*1.03,.05),(r*.90,.075),(r*.60,.088),(.0,.092)],capm,72),'cap',None,par=e)
    link(lathe([(r*1.062,-.150),(r*1.075,-.140),(r*1.062,-.130)],dark,60),'groove',None,par=e); [curve([(s_*r*1.02,0,-.26),(s_*r*1.10,0,-.10),(s_*r*.62,0,.20),(0,0,.36)],.013,cordm,e) for s_ in (-1,1)]; [link(lathe([(.030,0),(.030,.02),(.0,.022)],chrome,20),'eye',None,(s_*r*1.0,0,-.26),(0,R_(90*s_),0),par=e) for s_ in (-1,1)]
    note(2,pc,o,[(-r,0,-L),(r,0,-L),(r,0,.09),(-r,0,.09)])
for i,pc in enumerate(NAT): bell(pc,812+i*101,60+3*math.sin(i*2.1),-4.2,.245,5.6-.3*i)
for pc,k in ACC.items(): bell(pc,812+k*101,22+2*math.sin(k*3.),-5.3,.235,5.4-.3*k)
rack=empty((*U(1130,14),-4.15),(0,0,0)); box(0,.02,0,9.4,.30,.30,rail,.05,par=rack); [link(lathe([(.034,0),(.034,.02),(.0,.03)],brass,20),'b',None,(812+i*101-1130)/100 and ((812+i*101-1130)/100,-.03,.15),par=rack) for i in range(7)]
pl=empty((*U(706,70),-3.6),(0,0,R_(-1.5))); nameplate(pl,2,'TUBULAR BELLS',0,-.09,0,1.26); jewel(pl,2,0,.215,.0,.080); box(0,.05,-.10,1.40,.72,.10,rail,.04,par=pl); [cord((sg*.55,.40,-.06),(sg*.62,1.1,-.4),.018,pl) for sg in (-1,1)]
tb=box(*U(1130,190),-7.2,9.,5.,.02,ember('emberT','TUB',.02),0)
# ---- kalimba, in front: twelve steel tongues over a hollow body, embers in its hole
kw=woodm('kalw',(.040,.013,.006),(.215,.082,.030),1.25,.22,.6,1); ek=empty((*U(747,372),1.0),(-R_(24),R_(2),R_(-3.5)),None,1.); KWd,KLg=2.86,4.35
def slab(outl,hole,th,bev,m,par,z=0):
    cu=bpy.data.curves.new('k','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=th/2; cu.bevel_depth=bev; cu.bevel_resolution=5; cu.offset=-bev; cu.resolution_u=24
    for ps in [outl]+hole: sp=cu.splines.new('POLY'); sp.points.add(len(ps)-1); sp.use_cyclic_u=True; [setattr(p,'co',(q[0],q[1],0,1)) for p,q in zip(sp.points,ps)]
    cu.materials.append(m); o=bpy.data.objects.new('k',cu); C.sc.collection.objects.link(o); o.parent=par; o.location.z=z; return o
def outline_(w,l,n=160): return [(math.copysign(abs(math.cos(t))**.36,math.cos(t))*w/2*(1-.055*math.sin(t)),math.copysign(abs(math.sin(t))**.42,math.sin(t))*l/2) for t in [2*math.pi*(j+.5)/n for j in range(n)]]
hy=-.62; hr=.50; slab(outline_(KWd,KLg),[[(hr*math.cos(2*math.pi*j/80),hy+hr*math.sin(2*math.pi*j/80)) for j in range(80)]],.10,.045,kw,ek,-.10); slab(outline_(KWd-.02,KLg-.02),[],.70,.05,kw,ek,-.62); loop([(hr+.10,-.005),(hr+.10,.012),(hr+.075,.020),(hr+.02,.020),(hr+.004,.006),(hr+.004,-.09)],brass,ek,120).location=(0,hy,-.012); link(lathe([(hr*1.02,0),(.0,0)],ember('emberK','KAL',1.6),40),'g',None,(0,hy,-.26),par=ek)
tong=bright('tong',(.36,.355,.35),.20,(60.,1.6,60.),glow='KAL',mode='tongue',blue=1.55); ORDER=(11,9,7,5,3,1,0,2,4,6,8,10); TP=.200
def tongue(pc,x):
    fl=1.95-.092*pc; yb=.62; w=.150; ys=[1.62,1.45,1.28,1.12,1.0,.92,.84,.74,yb]; zs=[.150,.142,.118,.084,.062,.060,.082,.150,.196]; pts=list(zip(ys,zs))+[(yb-fl*t,.196+.05*t+.13*t**3+PUSH*t*1.4) for t in [j/18 for j in range(1,19)]]; bm=bmesh.new(); V=[]
    for i,(y,z) in enumerate(pts):
        t=max(0,(i-8)/18.); ww=w*(1+.30*max(0,(t-.72)/.28)**1.5); th=.030-.012*max(0,(t-.72)/.28); 
        if i==len(pts)-1: ww*=.80; th*=.7
        if i==len(pts)-2: ww*=.985
        V.append([bm.verts.new((a*ww/2,y,z+b*th/2)) for a,b in ((-1,-1),(-1,.35),(-.84,1),(-.4,1.12),(.4,1.12),(.84,1),(1,.35),(1,-1))])
    for a,b in zip(V,V[1:]):
        for i in range(8): bm.faces.new((a[i],a[(i+1)%8],b[(i+1)%8],b[i]))
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(tong)
    for q in me.polygons: q.use_smooth=True
    me.set_sharp_from_angle(angle=R_(38)); o=link(me,'tongue',None,(x,rnd.uniform(-.035,.035),0),(0,0,R_(rnd.uniform(-.9,.9))),par=ek); note(3,pc,o,[(-w*.62,yb-fl,.33),(w*.62,yb-fl,.33),(w*.6,1.0,.1),(-w*.6,1.0,.1)])
    r_=ring(.094,.022,.030,steel,ek,0,40,.006); r_.rotation_euler=(R_(90),0,0); r_.location=(x,.40+rnd.uniform(-.05,.05),.205); r_.scale=(1,.52,1)
for j,pc in enumerate(ORDER): tongue(pc,(j-5.5)*TP)
rod((-1.30,yb_:=.62,.135),(1.30,.62,.135),.062,steel,ek,28); rod((-1.30,1.40,.088),(1.30,1.40,.088),.050,steel,ek,24); box(0,.92,.088,2.62,.13,.050,brass,.014,par=ek); box(0,.62,.05,2.66,.22,.10,hoopw,.02,par=ek)
for sx in (-1.22,-.40,.40,1.22): screwhead((sx+(.0 if abs(sx)>1 else .0),.92,.113),.050,chrome,ek)
for x,y,a in ((-1.02,-1.02,.3),(1.02,-1.02,1.1),(-1.04,-.62,2.),(1.04,-.62,.7)):      # crown caps on nails: they rasp along
    cp=lathe([(.128+.012,.0),(.128,.022),(.108,.050),(.080,.058),(.0,.056)],metal(f'cp{x}{y}',(.42,.36,.30),.30,0,1.1,2.2),84,flute=lambda t,h:.012*(.5+.5*math.cos(2*math.pi*21*t)) if h<.03 else 0); link(cp,'crown',None,(x,y,.012),(R_(rnd.uniform(-5,5)),R_(rnd.uniform(-5,5)),a),par=ek); link(lathe([(.020,0),(.020,.014),(.0,.022)],iron,16),'nl',None,(x,y,.066),par=ek)
kb=burnt('kbrand',(.0045,.002,.0012)); o=text('KALIMBA',(0,1.845,-.003),.215,'Barlow-Bold',kb,0,1.18,st_=1,par=ek); jewel(ek,3,1.12,1.83,-.01,.070); JEWEL[3]=JEWEL[3]; PLATE[3]=(ek,[(-.62,1.70,0),(1.25,1.70,0),(1.25,2.0,0),(-.62,2.0,0)])
