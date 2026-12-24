"""The front (1 unit = 100 panel units; 15 x 9.6): the skin of a black rattlesnake on the cheeks and the rail, blackened copper below, knobs like small drums.
   python3 front.py OUTDIR PERCENT SAMPLES panel|knob|look [x y w h name]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common as C; from common import *
out=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3]); what=sys.argv[4]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','')
s=C.reset(8); W,H=15.0,9.6; U=lambda x,y:(x/100-W/2,H/2-y/100)
gap=mat('gap',(.002,.002,.002),.8); copper=mat('copper',(.62,.27,.12),.17,1,.03,60,rvar=.06); coppd=mat('coppd',(.30,.13,.065),.30,1,.10,40,rvar=.10); black=mat('black',(.16,.14,.13),.30,1,rvar=.05)
ink=mat('ink',(.95,.60,.28),.5,0,rvar=0,emit=(1,.54,.18),es=.52); dim=mat('dim',(.38,.20,.10),.4,.7,rvar=0); leaf=mat('leaf',(.90,.47,.20),.20,.9,.05,90,rvar=.05,emit=(1,.45,.13),es=.12)
glass=mat('glass',(.030,.022,.018),.16,.3,rvar=.05,coat=1)
def nodes(m): nt=m.node_tree; return nt,nt.nodes['Principled BSDF'],nt.links.new
def ma(nt,op,a,b=0.):
    q=nt.nodes.new('ShaderNodeMath'); q.operation=op
    for i,v in enumerate((a,b)): nt.links.new(v,q.inputs[i]) if hasattr(v,'is_output') else setattr(q.inputs[i],'default_value',v)
    return q.outputs[0]
def rng(nt,f,a,b,c,d):
    q=nt.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; nt.links.new(f,q.inputs[0])
    for i,v in enumerate((a,b,c,d)): q.inputs[i+1].default_value=v
    return q.outputs[0]
def snakeskin(name,L=.215,B=.150,along='X'):
    """scales in staggered rows, each with its keel, larger and darker along the diamonds of the back"""
    m=mat(name,(.012,.010,.009),.30,0,rvar=0,coat=.55); nt,b,Lk=nodes(m); b.inputs['Coat Roughness'].default_value=.16; tc=nt.nodes.new('ShaderNodeTexCoord'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); 
    ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.1; ns.inputs['Detail'].default_value=2; Lk(tc.outputs['Object'],ns.inputs['Vector']); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY_ADD'; Lk(ns.outputs['Color'],mx.inputs[0]); mx.inputs[1].default_value=(.10,.10,0); Lk(tc.outputs['Object'],mx.inputs[2]); Lk(mx.outputs[0],x.inputs[0])
    u,v=(x.outputs[0],x.outputs[1]) if along=='X' else (x.outputs[1],x.outputs[0]); au=ma(nt,'MULTIPLY',u,1/L); av=ma(nt,'MULTIPLY',v,1/B); fr=lambda q: ma(nt,'SUBTRACT',ma(nt,'FRACT',ma(nt,'ADD',q,100.)),.5)
    def cell(d): a=fr(ma(nt,'ADD',au,d)); c=fr(ma(nt,'ADD',av,d)); return ma(nt,'SQRT',ma(nt,'ADD',ma(nt,'MULTIPLY',ma(nt,'MULTIPLY',a,a),.92),ma(nt,'MULTIPLY',ma(nt,'MULTIPLY',c,c),1.18))),rng(nt,ma(nt,'ABSOLUTE',c),0.,.07,1.,0.),a
    d1,k1,a1=cell(0.); d2,k2,a2=cell(.5); one=ma(nt,'LESS_THAN',d1,d2); two=ma(nt,'SUBTRACT',1.,one); d=ma(nt,'MINIMUM',d1,d2); keel=ma(nt,'ADD',ma(nt,'MULTIPLY',k1,one),ma(nt,'MULTIPLY',k2,two)); sl=ma(nt,'ADD',ma(nt,'MULTIPLY',a1,one),ma(nt,'MULTIPLY',a2,two))
    dome=rng(nt,d,.27,.52,1.,0.); h=ma(nt,'ADD',ma(nt,'ADD',dome,ma(nt,'MULTIPLY',keel,.22)),ma(nt,'MULTIPLY',sl,.55))      # each overlaps the next
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.95; bp.inputs['Distance'].default_value=.030; Lk(h,bp.inputs['Height']); Lk(bp.outputs[0],b.inputs['Normal']); Lk(bp.outputs[0],b.inputs['Coat Normal'])
    lam=2.35; w=ma(nt,'ADD',ma(nt,'MULTIPLY',ma(nt,'ABSOLUTE',fr(ma(nt,'MULTIPLY',u,1/lam))),2.),ma(nt,'MULTIPLY',ma(nt,'ABSOLUTE',ma(nt,'SUBTRACT',v,CY[along])),1.9 if along=='X' else 3.2)); n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; Lk(tc.outputs['Object'],n2.inputs['Vector']); w=ma(nt,'ADD',w,ma(nt,'MULTIPLY',ma(nt,'SUBTRACT',n2.outputs['Fac'],.5),.22))
    def mix(f,a,c): q=nt.nodes.new('ShaderNodeMixRGB'); Lk(f,q.inputs[0]); (Lk(a,q.inputs[1]) if hasattr(a,'is_output') else setattr(q.inputs[1],'default_value',(*a,1))); (Lk(c,q.inputs[2]) if hasattr(c,'is_output') else setattr(q.inputs[2],'default_value',(*c,1))); return q.outputs[0]
    c=mix(rng(nt,w,.98,1.10,1.,0.),(.024,.017,.012),(.115,.068,.036)); c=mix(rng(nt,w,.80,.90,1.,0.),c,(.0075,.0058,.005)); c=mix(rng(nt,dome,.0,.45,1.,0.),c,(.0018,.0014,.0012)); Lk(c,b.inputs['Base Color']); return m
CY={'X':U(0,661)[1],'Y':0}
snakeX=snakeskin('snakeX'); snakeY=snakeskin('snakeY',.26,.17,'Y')
def forged(name,col,rough):      # copper, hammered and blackened in the fire
    m=mat(name,col,rough,.92,rvar=0); nt,b,Lk=nodes(m); tc=nt.nodes.new('ShaderNodeTexCoord'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.feature='SMOOTH_F1'; v.inputs['Scale'].default_value=3.3; v.inputs['Smoothness'].default_value=.7; Lk(tc.outputs['Object'],v.inputs['Vector']); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.2; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.65; Lk(tc.outputs['Object'],n.inputs['Vector']); f=nt.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=60; f.inputs['Detail'].default_value=3; Lk(tc.outputs['Object'],f.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.36; e[0].color=(col[0]*.55,col[1]*.5,col[2]*.5,1); e[1].position=.70; e[1].color=(col[0]*1.9,col[1]*1.55,col[2]*1.35,1); Lk(n.outputs['Fac'],r.inputs[0]); Lk(r.outputs[0],b.inputs['Base Color']); Lk(rng(nt,n.outputs['Fac'],.3,.7,rough+.08,rough-.05),b.inputs['Roughness'])
    b1=nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.55; b1.inputs['Distance'].default_value=.045; Lk(v.outputs['Distance'],b1.inputs['Height']); b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.16; b2.inputs['Distance'].default_value=.004; Lk(f.outputs['Fac'],b2.inputs['Height']); Lk(b1.outputs[0],b2.inputs['Normal']); Lk(b2.outputs[0],b.inputs['Normal']); return m
deckm=forged('deckm',(.060,.036,.025),.36); framem=forged('framem',(.060,.034,.022),.34)
fonts={}
def text(t,x,y,z,size,font,m,al='CENTER',sp=1.0,ext=0,bev=0):
    f=fonts.setdefault(font,bpy.data.fonts.load(D+font+'.ttf')); c=bpy.data.curves.new('t','FONT'); c.body=t; c.font=f; c.size=size; c.align_x=al; c.align_y='CENTER'; c.space_character=sp; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4
    o=bpy.data.objects.new('t',c); C.sc.collection.objects.link(o); o.location=(*U(x,y),z); c.materials.append(m); return o
def rr(x,y,w,h,r,n=10):
    ps=[]
    for cx,cy,a in ((x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,90),(x-w/2+r,y-h/2+r,180),(x+w/2-r,y-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); ps.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return ps
def slab(outer,holes,z0,z1,m,r=.03):
    cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for ps in [outer]+holes:
        sp=cu.splines.new('POLY'); sp.points.add(len(ps)-1); sp.use_cyclic_u=True
        for p,q in zip(sp.points,ps): p.co=(q[0],q[1],0,1)
    cu.extrude=(z1-z0)/2-r; cu.bevel_depth=r; cu.bevel_resolution=4; cu.offset=-r; o=bpy.data.objects.new('slab',cu); C.sc.collection.objects.link(o); o.location.z=(z0+z1)/2; cu.materials.append(m); return o
def prect(x,y,w,h,r): q=U(x+w/2,y+h/2); return rr(*q,w/100,h/100,r)
def screw(x,y,z):
    q=U(x,y); link(lathe([(.090,0),(.090,.022),(.074,.040)],coppd,40),'s',None,(*q,z)); box(q[0],q[1],z+.038,.125,.020,.008,gap,0,(0,0,random.uniform(0,3)))
KN=.375
def hidem():      # the small skin of a knob
    m=mat('hidem',(.5,.4,.3),.42,0,rvar=.06,coat=.35); nt,b,Lk=nodes(m); tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=4.5; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.7; Lk(tc.outputs['Object'],n.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(.40,.26,.14,1); e[1].position=.70; e[1].color=(.74,.57,.37,1); Lk(n.outputs['Fac'],r.inputs[0])
    l=nt.nodes.new('ShaderNodeVectorMath'); l.operation='LENGTH'; Lk(tc.outputs['Object'],l.inputs[0]); f=rng(nt,l.outputs['Value'],KN*.58,KN*.86,0.,.70); q=nt.nodes.new('ShaderNodeMixRGB'); Lk(f,q.inputs[0]); Lk(r.outputs[0],q.inputs[1]); q.inputs[2].default_value=(.085,.045,.022,1); Lk(q.outputs[0],b.inputs['Base Color']); return m
def knob(x,y,v=0):
    """a drum the size of a thumb: a copper bowl with a grip, the hoop, eight screws, the skin, one line burnt into it"""
    q=U(x,y); e=bpy.data.objects.new('k',None); C.sc.collection.objects.link(e); e.location=(*q,.0); k=KN; kc=turned('kc',(.60,.26,.12),.20,.55); burnt=mat('burnt',(.010,.006,.004),.55,rvar=0)
    kn=lambda t,h:(.012*(abs(((t*48)%1)*2-1))**1.3 if .08<h<.30 else 0)
    link(lathe([(k*1.07,.0),(k*1.10,.02),(k*1.10,.045),(k*1.05,.065),(k*1.0,.07)],coppd,128),'b',None,par=e); link(lathe([(k*.97,.065),(k*1.0,.095),(k*1.0,.28),(k*.96,.315)],kc,384,flute=kn),'b',None,par=e)
    link(lathe([(k*.97,.30),(k*1.035,.312),(k*1.045,.335),(k*1.045,.385),(k*1.02,.410),(k*.955,.416),(k*.905,.400),(k*.890,.375),(k*.880,.355)],copper,160),'e',None,par=e)
    link(lathe([(k*.905,.360),(k*.80,.372),(k*.50,.378),(k*.2,.380),(.003,.381)],hidem(),128),'pp',None,par=e)
    for j in range(8):
        a=math.radians(22.5+45*j); p=(math.cos(a)*k*.972,math.sin(a)*k*.972); link(lathe([(.030,.400),(.030,.424),(.024,.434),(.004,.437)],black,6,sharp=20),'n',None,(p[0],p[1],0),(0,0,a+.3*j),par=e)
    box(0,k*.545,.3805,.058,k*.54,.008,burnt,.003,par=e); box(0,k*.968,.418,.046,k*.085,.012,ink,.003,par=e)
    e.rotation_euler[2]=math.radians(135-270*v); return e
# ---- the layout (panel units), shared with src/PluginEditor.cpp
YK=818; NK=13; PX=lambda i:round(50+1400/NK*(i+.5)); NAMES=('MALLET','PLACE','LIFE','ROLL','DAMP','BASS DRUM','TIMPANI','TAIKO','GONG','HALL','SIZE','TAPE','VOLUME'); PEARLS=[(450,661),(1050,661)]
def ticks(x,y,n=11):
    for k in range(n):
        a=math.radians(225-270*k/(n-1)); q=U(x,y); L=.046 if k in (0,n//2,n-1) else .026; r=KN*1.215+L/2; box(q[0]+r*math.cos(a),q[1]+r*math.sin(a),.002,L,.013,.004,ink,0,(0,0,a))
def pearl(q,z): link(lathe([(.205,0),(.205,.03),(.19,.055),(.165,.065),(.150,.055),(.146,.02)],copper,80),'z',None,(*q,z)); link(lathe([(.143,.0),(.140,.045),(.115,.062),(.06,.052),(.003,.046)],glass,64),'l',None,(*q,z))
def panel():
    for sx in (-1,1): slab(rr(sx*(W/2-.17),0,.42,H+.2,.10),[],-.45,.25,snakeY,.10)
    x0,x1=34,1466
    slab(prect(x0,6,x1-x0,630,.10),[prect(50,44,1400,576,.13)],-.3,.20,framem,.05); slab(prect(43,37,1414,590,.19),[prect(51,45,1398,574,.12)],.12,.26,copper,.03)
    slab(prect(x0,634,x1-x0,60,.03),[],-.2,.07,snakeX,.03)
    for y in (634.5,692.5): q=U(750,y); box(q[0],q[1],.06,(x1-x0)/100-.02,.030,.05,coppd,.010)
    for x,w in ((192,2.60),(1278,3.22)): q=U(x,661); slab(rr(*q,w,.48,.09),[rr(*q,w-.18,.32,.05)],.05,.21,copper,.025); box(q[0],q[1],.07,w-.14,.36,.06,gap,0)
    text('Klapperschlange',750,660,.110,.50,'Yellowtail-Regular',leaf,ext=.020,bev=.007)
    slab(prect(x0,694,x1-x0,262,.04),[],-.2,.0,deckm,.03); a=U(47,707); b=U(1453,943)
    for xx,yy,ww,hh in ((0,a[1],b[0]-a[0]-.3,.014),(0,b[1],b[0]-a[0]-.3,.014),(a[0],(a[1]+b[1])/2,.014,a[1]-b[1]-.3),(b[0],(a[1]+b[1])/2,.014,a[1]-b[1]-.3)): box(xx,yy,.002,ww,hh,.006,dim,0)
    for x,y in ((47,707),(1453,707),(47,943),(1453,943)): screw(x+(8 if x<700 else -8),y+(8 if y<800 else -8),0)
    def line(xa,xb,y): a=U(xa,y); b=U(xb,y); box((a[0]+b[0])/2,a[1],.002,b[0]-a[0],.012,.004,dim,0)
    def head(tx,i,j):
        xa,xb,y=PX(i)-42,PX(j)+42,735; w=len(tx)*5.7+13; m=(xa+xb)/2; text(tx,m,y,.004,.185,'Barlow-SemiBold',ink,sp=1.35)
        if m-w-6>xa+10: (line(xa,m-w-6,y), line(m+w+6,xb,y))
    for t,i,j in (('PLAY',0,4),('DRUMS',5,8),('ROOM',9,10),('OUT',11,12)): head(t,i,j)
    for i,n in enumerate(NAMES): ticks(PX(i),YK); text(n,PX(i),YK+76,.004,.178,'Barlow-Bold',ink,sp=1.03)
    for x,y in PEARLS: pearl(U(x,y),.075)
    for t,x,al in (('SAG',476,'LEFT'),('CLEAN UP',1024,'RIGHT')): text(t,x,661,.100,.185,'Barlow-Bold',ink,al,1.06,ext=.004)
def lights():
    world((.10,.085,.07),.30); area((-7,7,8),(0,0,0),5,2.4,520,(1,.90,.78)); area((8,5,5),(2,-1,0),3,6,36,(.80,.88,1)); area((-13,-3,3),(0,-2,0),3,8,260,(1,.80,.60)); area((0,-13,4),(0,-2,0),14,2,170,(1,.74,.50)); o=area((-3,-1,14),(-1,-1.5,0),10,6,230,(1,.90,.78)); o.visible_glossy=False
    def only(names,ls):
        c=bpy.data.collections.new('x')
        for o in C.sc.objects:
            if getattr(o.data,'materials',None) and any(m and m.name.split('.')[0] in names for m in o.data.materials): c.objects.link(o)
        for l in ls:
            if len(c.objects): l.light_linking.receiver_collection=c
            else: bpy.data.objects.remove(l)
    only(('copper','coppd','kc','leaf'),(area((0,0,16),(0,0,0),16,12,70,(1,.93,.86)),area((-6,7,11),(0,0,0),7,3,360,(1,.93,.84)),area((7,-5,10),(0,0,0),4,5,150,(1,.80,.60)),area((-12,3,2.5),(0,0,0),4,8,480,(1,.90,.76)),area((12,-6,2.5),(0,0,0),4,8,150,(.78,.86,1)),area((0,-12,3),(0,0,0),14,3,140,(1,.84,.66)),area((0,13,4),(0,0,0),14,2,200,(1,.92,.84))))
    only(('deckm','framem'),(area((-6,3,9),(-3,-3,0),6,2.5,620,(1,.84,.62)),area((6,-8,8),(3,-3.5,0),6,2,260,(1,.70,.45)),area((-6.5,-1.2,13),(-4.2,-2.4,0),5,3.2,170,(1,.90,.78)),area((7.5,-2,13),(6,-3.4,0),3,3,20,(.80,.88,1))))
    only(('snakeX','snakeY'),(area((-5,8,7),(-1,-1.8,0),9,.8,420,(1,.90,.78)),area((6,-10,6),(1,-1.8,0),10,.8,200,(1,.72,.48)),area((-14,0,4),(-7,0,0),1.2,10,260,(1,.88,.74)),area((14,2,4),(7,0,0),1.2,10,150,(.80,.88,1))))
    only(('hidem',),(area((-4,5,12),(0,-3.4,0),4,3,240,(1,.93,.84)),))
C.sc.view_settings.exposure=.35
def camera(x,y,w,h,ppu): c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(w,h); o=bpy.data.objects.new('c',c); C.sc.collection.objects.link(o); C.sc.camera=o; o.location=(x,y,20); r=C.sc.render; r.resolution_x=round(w*ppu); r.resolution_y=round(h*ppu); r.resolution_percentage=pct
if what in('panel','look'):
    panel(); camera(0,0,W,H,200)
    if what=='look':
        random.seed(3)
        for i in range(NK): knob(PX(i),YK,.5+random.uniform(-.25,.25))
    box(0,0,-1,40,40,.1,gap,0); lights(); r=C.sc.render
    if len(sys.argv)>5: x,y,w,h=map(float,sys.argv[5:9]); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960
    go(f'{out}/{sys.argv[9] if len(sys.argv)>9 else what}.png',spp)
elif what=='knob':
    o=box(0,0,-.05,30,30,.1,deckm,0); o.is_shadow_catcher=True; C.sc.render.film_transparent=True; C.sc.render.image_settings.color_mode='RGBA'; e=knob(750,480); lights(); camera(.07,-.07,1.26,1.26,200); n=96
    for k in (range(n) if len(sys.argv)<6 else map(int,sys.argv[5:])): e.rotation_euler[2]=math.radians(135-270*k/(n-1)); go(f'{out}/knob{k:02d}.png',spp)
