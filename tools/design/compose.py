"""Light on light: turns the linear pictures of macro.py into the plugin's.   python3 compose.py RENDERDIR ../../res/gui ../../src/Pieces.h
   scene.jpg the picture at rest, screws1..3.jpg the knobs at three other places within a tooth of their knurl;
   light0..8.jpg what each drum (and the huge hide below) adds when it glows (colour over black, its alpha is its brightest channel);
   bent0..6.jpg the hides when they are struck; gong0..6.jpg, glow0..6.jpg the swinging gong and its light; rattle0..4.jpg"""
import bpy, sys, os, re, glob, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src,out,head=sys.argv[1:4]; K=2; W,H=1500*K,960*K; sc=bpy.context.scene; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXPOSE','.5')); sc.render.image_settings.file_format='PNG'
def exr(n):
    im=bpy.data.images.load(os.path.abspath(f'{src}/{n}.exr')); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1,:,:3].copy()
def fit(a,w,h): # the camera's window may start one pixel early or late, its far edge is always right
    if a.shape[0]>h: a=a[-h:]
    if a.shape[1]>w: a=a[:,-w:]
    return np.pad(a,((h-a.shape[0],0),(w-a.shape[1],0),(0,0)),'edge') if a.shape[:2]!=(h,w) else a
def patch(a,n): # a part that was rendered again later (PATCH_x_y_w_h/NAME.exr, units of the panel) goes into the older whole, softly
    for f in glob.glob(f'{src}/PATCH_*/{n}.exr'):
        x,y,w,h=[int(v)*K for v in os.path.basename(os.path.dirname(f)).split('_')[1:]]; p=fit(exr(os.path.relpath(f,src)[:-4]),w,h); e=24; fx=np.minimum(np.arange(w)+(1e9 if x==0 else 0),np.arange(w)[::-1]+(1e9 if x+w==W else 0)); fy=np.minimum(np.arange(h)+(1e9 if y==0 else 0),np.arange(h)[::-1]+(1e9 if y+h==H else 0)); m=np.clip(np.minimum(fx[None],fy[:,None])/e,0,1)[...,None].astype(np.float32); a[y:y+h,x:x+w]=a[y:y+h,x:x+w]*(1-m)+p*m
    return a
def show(a): # linear light -> what the camera's film makes of it
    h,w=a.shape[:2]; im=bpy.data.images.new('t',w,h,float_buffer=True,alpha=False); p=np.ones((h,w,4),np.float32); p[...,:3]=a[::-1]; im.pixels.foreach_set(p.ravel()); sc.render.image_settings.color_depth='16'; im.save_render('/tmp/_t.png',scene=sc); bpy.data.images.remove(im); return cv2.imread('/tmp/_t.png',-1)[...,2::-1].astype(np.float32)/257.
def jpg(a,n,q=90): Image.fromarray(a.clip(0,255).round().astype('uint8')).save(f'{out}/{n}.jpg',quality=q,subsampling=0)
for f in glob.glob(f'{out}/*.jpg')+glob.glob(f'{out}/knobs*.png'): os.remove(f)
yy=np.arange(H)[:,None]/K; xx=np.arange(W)[None]/K; edge=(1-.34*np.clip(np.hypot((xx-750)/900,(yy-560)/760)-.62,0,1)**1.5)[...,None].astype(np.float32)      # the corners fall off a little, as in a lens
B=np.zeros((H,W,3),np.float32); w_=np.zeros((H,1,1),np.float32)      # the strips overlap by 48 units: blend them
for i in range(6):
    h=(208 if 0<i<5 else 184)*K; a=fit(exr(f'base_{i}'),W,h); y=(i*160-(24 if i else 0))*K; r=np.ones(h,np.float32); n=48*K
    if i: r[:n]=np.linspace(0,1,n)
    if i<5: r[-n:]=np.linspace(1,0,n)
    r=r[:,None,None]; B[y:y+h]+=a*r; w_[y:y+h]+=r
B/=w_; B=patch(B,'base'); base=show(B)*edge; jpg(base,'scene',93); P=[]
for k in (1,2,3): jpg(show(fit(exr(f'knobs_{k}'),W,200*K))*edge[600*K:800*K],f'screws{k}',91)
CUT=3.
def piece(n,a,x,y,q=88): jpg(a,n,q); P.append((n,x/K,y/K,a.shape[1]/K,a.shape[0]/K))
def add(b,lit): # so that  b (1 - alpha) + colour = lit,  alpha = the brightest channel of colour
    a=np.zeros(b.shape[:2]+(1,),np.float32)
    for _ in range(12): c=np.clip(lit-b*(1-a),0,255); a=c.max(2,keepdims=True)/255
    return c
GAIN={'T0':1.,'T1':1.,'T2':1.,'T3':1.,'T4':1.,'CASSA':1.,'TAIKO':1.,'GONG':1.,'GIANT':1.}; GAIN.update({k:float(v) for k,v in (q.split('=') for q in os.environ.get('GAIN','').split(',') if q)}); gx,gy,gw,gh=440*K,0,624*K,330*K; proof={}
TINT={'GONG':(.50,.31,.09),'GIANT':(.24,.205,.07),'CASSA':(.68,.60,.20),'TAIKO':(.62,.62,.20)}; tint=lambda n: np.array(TINT.get(n,(.86,.84,.34)),np.float32)*GAIN[n]      # embers, not salmon: the film turns bright orange pink
for i,n in enumerate(GAIN):
    near=(1-np.clip((np.hypot(xx-752,(yy-30)*1.15)-300)/210,0,1))[...,None].astype(np.float32) if n=='GONG' else 1.      # its light stays with it
    L=near*patch(exr('light_'+n) if os.path.exists(f'{src}/light_{n}.exr') else np.zeros((H,W,3),np.float32),'light_'+n); c=add(base,show(B+L*tint(n))*edge); m=cv2.blur(c.max(2),(31,31)); ys,xs=np.where(m>CUT+2); x0,x1,y0,y1=max(0,xs.min()-24)//8*8,min(W,xs.max()+24),max(0,ys.min()-24)//8*8,min(H,ys.max()+24)
    c=c[y0:y1,x0:x1]; h,w=c.shape[:2]; f=np.minimum(np.minimum(np.arange(w)[None]+(1e9 if x0==0 else 0),w-1-np.arange(w)[None]+(1e9 if x1==W else 0)),np.minimum(np.arange(h)[:,None]+(1e9 if y0==0 else 0),h-1-np.arange(h)[:,None]+(1e9 if y1==H else 0))); c=np.maximum(0,c-CUT)*np.clip(f/70,0,1)[...,None]
    if n=='GONG': u=(np.arange(w)+x0)[None]; v=(np.arange(h)+y0)[:,None]; ins=(u>=gx)&(u<gx+gw)&(v>=gy)&(v<gy+gh); G0=np.zeros((gh,gw,3),np.float32); G0[max(0,y0-gy):,max(0,x0-gx):][:c.shape[0],:c.shape[1]]=c[max(0,gy-y0):gy-y0+gh,max(0,gx-x0):gx-x0+gw]; c=c.copy(); c[ins]=0
    proof[n]=(c,x0,y0); piece(f'light{i}',c,x0,y0,86)
# the struck hides: only the slow change of light on them, so pores, snake and screws stand still
O=[[tuple(map(float,q)) for q in re.findall(r'\{(-?[\d.]+)f,(-?[\d.]+)f\}',r)] for r in open(os.path.join(os.path.dirname(head),'Where.h')).read().split('\n')[3:11]]
bent=fit(exr('bent'),W,700*K); bh=bent.shape[0]; bl=lambda a: cv2.GaussianBlur(a,(0,0),7); q=np.ones((H,W,3),np.float32); q[:bh]=np.clip((bl(bent)+.002)/(bl(B[:bh])+.002),.4,2.5); bent=show(B*q)*edge
for i in range(7):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in O[i]],fill=255); m=np.asarray(m.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(5)))[...,None]/255.; xs=[p[0]*K for p in O[i]]; ys=[p[1]*K for p in O[i]]; x0,x1,y0,y1=max(0,int(min(xs))-8),min(W,int(max(xs))+8),max(0,int(min(ys))-8),min(bh,int(max(ys))+8); piece(f'bent{i}',(bent*m+base*(1-m))[y0:y1,x0:x1],x0,y0)
def moving(name,vals,x,y,w,h,rest,thr,lit=None):
    b0=base[y*K:(y+h)*K,x*K:(x+w)*K]; e=edge[y*K:(y+h)*K,x*K:(x+w)*K]; one=lambda v: fit(exr(f'{name}_{v}'),w*K,h*K); r=show(one(rest))*e
    far=lambda n,o,end: np.minimum(np.arange(n)+(1e9 if o==0 else 0),np.arange(n)[::-1]+(1e9 if end else 0)); soft=np.clip(np.minimum(far(w*K,x,x+w==1500)[None],far(h*K,y,y+h==960)[:,None])/36,0,1)[...,None]      # a shadow that leaves the cut-out fades, no edge
    for i,v in enumerate(vals):
        a=show(one(v))*e; d=cv2.GaussianBlur(np.abs(a-r).max(2),(0,0),2); m=Image.fromarray(((d>thr)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.5)); m=np.asarray(m)[...,None]/255.*soft; a=a*m+b0*(1-m); piece(f'{name}{i}',a,x*K,y*K)
        if lit is not None: piece(f'glow{i}',lit(v,a),x*K,y*K,86)
def glow(v,a):
    if v==0: return G0
    e=edge[gy:gy+gh,gx:gx+gw]; return np.maximum(0,add(a,show(fit(exr(f'gong_{v}'),gw,gh)+fit(exr(f'glow_{v}'),gw,gh)*(1-np.clip((np.hypot(xx[:,gx:gx+gw]-752,(yy[gy:gy+gh]-30)*1.15)-300)/210,0,1))[...,None]*tint('GONG'))*e)-CUT)
moving('gong',(-6,-4,-2,0,2,4,6),440,0,624,330,0,5,glow)
moving('rattle',(-9,-4,0,4,9),1340,330,160,330,0,5)
with open(head,'w') as f: f.write('// made by tools/design/compose.py: where each picture belongs in the window (units of the panel)\n#pragma once\nstruct Piece { const char *name; float x, y, w, h; };\ninline constexpr Piece PIECE[] = {\n'+',\n'.join('{ "%s_jpg", %.1ff, %.1ff, %.1ff, %.1ff }'%p for p in P)+' };\n')
