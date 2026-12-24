# the rattlesnake: up the right post, round the beam, the tail in front of the moon (run inside desert.py)
def snake():
    zb=top+.02; P=[]      # points with the direction of the back
    r=.128; x0=GX+GR+.17
    for j in range(0,45): a=R_(90-j*30-0); t=j/44; P.append((Vector((x0-0+r*math.cos(a),GY+r*math.sin(a)*1.05,.55+(zb-.24-.55)*t**.95)),Vector((math.cos(a),math.sin(a),0))))
    n0=len(P); q=P[-1]
    # P ends somewhere round the post; go on to the front of the beam and along it to the left, back again above, to the right end
    P=[p for p in P if True]
    while abs(math.atan2(P[-1][1].y,P[-1][1].x)+math.pi/2)>.3: P.pop()
    b=.122; X=[]; L=1.50; turns=2.0; xs=x0-.10
    for j in range(0,25): t=j/24; a=R_(0)+2*math.pi*turns*t; X.append((Vector((xs-(L)*t,GY-b*math.cos(a),zb+b*math.sin(a))),Vector((0,-math.cos(a),math.sin(a)))))
    x1=xs-L; X+= [(Vector((x1-.09,GY-.06,zb+.125)),Vector((0,-.3,1))),(Vector((x1-.11,GY+.07,zb+.125)),Vector((-.2,.3,1))),(Vector((x1+.02,GY+.115,zb+.112)),Vector((0,.5,1))),(Vector((x1+.30,GY+.06,zb+.110)),Vector((0,.2,1))),(Vector((x1+.70,GY-.0,zb+.150)),Vector((0,-.1,1))),(Vector((x1+1.15,GY-.03,zb+.110)),Vector((0,-.2,1))),(Vector((x0-.02,GY-.05,zb+.115)),Vector((0,-.3,1))),(Vector((x0+.13,GY-.12,zb+.085)),Vector((.2,-.7,.7))),(Vector((x0+.235,GY-.165,zb-.03)),Vector((.7,-.7,.3))),(Vector((x0+.290,GY-.175,zb-.17)),Vector((.9,-.4,0))),(Vector((x0+.340,GY-.18,zb-.30)),Vector((.9,-.5,.1))),(Vector((x0+.415,GY-.18,zb-.375)),Vector((.3,-.7,-.6))),(Vector((x0+.500,GY-.18,zb-.345)),Vector((.6,-.7,-.4))),(Vector((x0+.535,GY-.18,zb-.245)),Vector((.9,-.5,0))),(Vector((x0+.540,GY-.18,zb-.170)),Vector((.9,-.5,0)))]
    P+=X
    def cr(a,b,c,d,t): return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    S=[]
    for i in range(len(P)-1):
        A=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]; m=max(4,int((P[i+1][0]-P[i][0]).length/.0045))
        for k in range(m): t=k/m; S.append((cr(*[q[0] for q in A],t),A[1][1].lerp(A[2][1],t)))
    S.append(P[-1]); l=[0]
    for a,b_ in zip(S,S[1:]): l.append(l[-1]+(b_[0]-a[0]).length)
    T=l[-1]; bm=bmesh.new(); uv=bm.loops.layers.uv.new('u'); nn=40; V=[]
    def rad(s_): d=T-s_; return .0465*(1-.60*math.exp(-d/.42)-.0*d)*(1-.10*math.exp(-d/.05))
    for i,(p,o_) in enumerate(S):
        tg=(S[min(i+1,len(S)-1)][0]-S[max(i-1,0)][0]).normalized(); o2=(o_-tg*o_.dot(tg)).normalized(); sd=tg.cross(o2); R=rad(l[i]); V.append([bm.verts.new(p+(o2*math.cos(2*math.pi*j/nn)*.94+sd*math.sin(2*math.pi*j/nn)*1.06)*R) for j in range(nn)])
    for i in range(len(V)-1):
        for j in range(nn):
            f=bm.faces.new((V[i][j],V[i][(j+1)%nn],V[i+1][(j+1)%nn],V[i+1][j]))
            for lp,(a,b_) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): lp[uv].uv=(T-l[a],b_/nn)
    bm.normal_update(); me=bpy.data.meshes.new('snake'); bm.to_mesh(me); bm.free()
    for q in me.polygons: q.use_smooth=True
    n=M('scale'); u=n.xyz(n.uv()); a=u[0]; v=u[1]; fr=lambda x: n.ma('SUBTRACT',n.ma('FRACT',x),.5); au=n.ma('MULTIPLY',a,1/.0165); av=n.ma('MULTIPLY',v,13.)
    def cell(du): x=fr(n.ma('ADD',au,du)); y=fr(n.ma('ADD',av,du)); d=n.ma('SQRT',n.ma('ADD',n.ma('MULTIPLY',n.ma('MULTIPLY',x,x),1.),n.ma('MULTIPLY',n.ma('MULTIPLY',y,y),1.25))); keel=n.rng(n.ma('ABSOLUTE',y),0.,.09,1.,0.,True); return d,keel
    d1,k1=cell(0.); d2,k2=cell(.5); d=n.ma('MINIMUM',d1,d2); near1=n.ma('LESS_THAN',d1,d2); keel=n.ma('ADD',n.ma('MULTIPLY',k1,near1),n.ma('MULTIPLY',k2,n.ma('SUBTRACT',1.,near1)))
    dome=n.rng(d,.20,.52,1.,0.,True); hgt=n.ma('ADD',dome,n.ma('MULTIPLY',keel,.35))
    back=n.ma('ABSOLUTE',n.ma('SUBTRACT',n.ma('ABSOLUTE',n.ma('SUBTRACT',v,.5)),.5))      # 0 on the back, .5 on the belly
    lam=.150; w=n.ma('ADD',n.ma('MULTIPLY',n.ma('ABSOLUTE',fr(n.ma('MULTIPLY',a,1/lam))),2.),n.ma('MULTIPLY',back,3.9)); w=n.ma('ADD',w,n.ma('MULTIPLY',n.ma('SUBTRACT',n.noise(n.obj(),60,3),.5),.10)); grain=n.noise(n.obj(),90,4)
    c=n.mix(grain,(.21,.145,.085),(.34,.25,.155)); c=n.mix(n.rng(w,1.02,1.08,1.,0.,True),c,(.62,.52,.36)); c=n.mix(n.rng(w,.86,.92,1.,0.,True),c,(.050,.026,.014)); c=n.mix(n.rng(w,.50,.60,1.,0.,True),c,(.19,.115,.062))
    c=n.mix(n.rng(back,.36,.43,0,1,True),c,(.52,.43,.30)); band=n.ma('GREATER_THAN',n.ma('FRACT',n.ma('MULTIPLY',a,1/.052)),.48); c=n.mix(n.rng(a,.185,.205,1.,0.,True),c,n.mix(band,(.60,.55,.45),(.018,.014,.012)))
    c=n.mix(n.ma('MULTIPLY',n.rng(dome,.0,.35,1.,0.),.70),c,(.020,.012,.008)); n.set(Base_Color=c,Roughness=n.rng(grain,.3,.7,.30,.46),Coat_Weight=.18,Coat_Roughness=.25,Normal=n.bump(hgt,.85,.0042)); link(me,'snake',n.m)
    # the rattle: rings of horn, each hooked into the next
    e_=S[-1][0]; hn=M('horn'); o=hn.obj(); hn.set(Base_Color=hn.mix(hn.noise(hn.scale(o,(1,1,9)),60,4),(.30,.17,.075),(.56,.37,.19)),Roughness=.32,Subsurface_Weight=.25,Coat_Weight=.3,Normal=hn.bump(hn.noise(hn.scale(o,(1,1,22)),50,3),.3,.002)); hn.put(hn.b,'Subsurface Scale',.6); hn.b.inputs['Subsurface Radius'].default_value=(.02,.01,.005)
    piv=empty(e_,(0,R_(10+RATTLE),R_(12))); z=-.004
    for k in range(9):
        q=.0255-.00125*k; h=q*.92; me2=loop([(q*.42,z),(q*.80,z+h*.12),(q*1.0,z+h*.34),(q*.93,z+h*.52),(q*.80,z+h*.60),(q*.90,z+h*.74),(q*.78,z+h*.92),(q*.40,z+h*1.02)],hn.m,piv,56,sharp=80); me2.scale=(1.18,.80,1); me2.rotation_euler=(0,R_((RATTLE*.16+.9*math.sin(k*2.1))*k*.35),0); z+=h*.80
    link(lathe([(.0135,z),(.0150,z+.008),(.010,z+.018),(.0,z+.021)],hn.m,40),'button',None,par=piv,rot=(0,R_(RATTLE*.6),0))
snake()
