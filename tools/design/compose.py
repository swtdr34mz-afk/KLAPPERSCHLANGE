"""Light on light: turns the linear pictures of macro.py into the plugin's.   python3 compose.py RENDERDIR ../../res/gui ../../src/Pieces.h
   scene.jpg the picture at rest, screws1..3.jpg the knobs at three other places within a tooth of their knurl;
   light0..8.jpg what each drum (and the huge hide below) adds when it glows (colour over black, its alpha is its brightest channel);
   bent0..6.jpg the hides when they are struck; gong0..6.jpg, glow0..6.jpg the swinging gong and its light; rattle0..4.jpg"""
import bpy, sys, os, re, glob, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src,out,head=sys.argv[1:4]; K=2; W,H=1500*K,960*K; sc=bpy.context.scene; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=float(os.environ.get('EXPOSE','.5')); sc.render.image_settings.file_format='PNG'
def exr(n):
    im=bpy.data.images.load(os.path.abspath(f'{src}/{n}.exr')); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1,:,:3].copy()
def show(a): # linear light -> what the camera's film makes of it
    h,w=a.shape[:2]; im=bpy.data.images.new('t',w,h,float_buffer=True,alpha=False); p=np.ones((h,w,4),np.float32); p[...,:3]=a[::-1]; im.pixels.foreach_set(p.ravel()); sc.render.image_settings.color_depth='16'; im.save_render('/tmp/_t.png',scene=sc); bpy.data.images.remove(im); return cv2.imread('/tmp/_t.png',-1)[...,2::-1].astype(np.float32)/257.
def jpg(a,n,q=90): Image.fromarray(a.clip(0,255).round().astype('uint8')).save(f'{out}/{n}.jpg',quality=q,subsampling=0)
for f in glob.glob(f'{out}/*.jpg')+glob.glob(f'{out}/knobs*.png'): os.remove(f)
yy=np.arange(H)[:,None]/K; xx=np.arange(W)[None]/K; edge=(1-.34*np.clip(np.hypot((xx-750)/900,(yy-560)/760)-.62,0,1)**1.5)[...,None].astype(np.float32)      # the corners fall off a little, as in a lens
B=np.zeros((H,W,3),np.float32); w_=np.zeros((H,1,1),np.float32)      # the strips overlap by 48 units: blend them
for i in range(6):
    a=exr(f'base_{i}'); y=(i*160-(24 if i else 0))*K; h=a.shape[0]; r=np.ones(h,np.float32); n=48*K
    if i: r[:n]=np.linspace(0,1,n)
    if i<5: r[-n:]=np.linspace(1,0,n)
    r=r[:,None,None]; B[y:y+h]+=a*r; w_[y:y+h]+=r
B/=w_; base=show(B)*edge; jpg(base,'scene',93); P=[]
for k in (1,2,3): jpg(show(exr(f'knobs_{k}'))*edge[600*K:800*K],f'screws{k}',91)
def piece(n,a,x,y,q=88): jpg(a,n,q); P.append((n,x/K,y/K,a.shape[1]/K,a.shape[0]/K))
def add(b,lit): # so that  b (1 - alpha) + colour = lit,  alpha = the brightest channel of colour
    a=np.zeros(b.shape[:2]+(1,),np.float32)
    for _ in range(12): c=np.clip(lit-b*(1-a),0,255); a=c.max(2,keepdims=True)/255
    return c
GAIN={'T0':1.,'T1':1.,'T2':1.,'T3':1.,'T4':1.,'CASSA':1.,'TAIKO':1.,'GONG':1.,'GIANT':1.}; GAIN.update({k:float(v) for k,v in (q.split('=') for q in os.environ.get('GAIN','').split(',') if q)}); gx,gy,gw,gh=440*K,0,624*K,330*K; proof={}
for i,n in enumerate(GAIN):
    L=exr('light_'+n); c=add(base,show(B+L*GAIN[n])*edge); m=cv2.blur(c.max(2),(31,31)); ys,xs=np.where(m>2.2); x0,x1,y0,y1=max(0,xs.min()-24)//8*8,min(W,xs.max()+24),max(0,ys.min()-24)//8*8,min(H,ys.max()+24)
    c=c[y0:y1,x0:x1]; h,w=c.shape[:2]; f=np.minimum(np.minimum(np.arange(w)[None]+(1e9 if x0==0 else 0),w-1-np.arange(w)[None]+(1e9 if x1==W else 0)),np.minimum(np.arange(h)[:,None]+(1e9 if y0==0 else 0),h-1-np.arange(h)[:,None]+(1e9 if y1==H else 0))); c=np.maximum(0,c-1.2)*np.clip(f/70,0,1)[...,None]
    if n=='GONG': u=(np.arange(w)+x0)[None]; v=(np.arange(h)+y0)[:,None]; ins=(u>=gx)&(u<gx+gw)&(v>=gy)&(v<gy+gh); G0=np.zeros((gh,gw,3),np.float32); G0[max(0,y0-gy):,max(0,x0-gx):][:c.shape[0],:c.shape[1]]=c[max(0,gy-y0):gy-y0+gh,max(0,gx-x0):gx-x0+gw]; c=c.copy(); c[ins]=0
    proof[n]=(c,x0,y0); piece(f'light{i}',c,x0,y0,86)
# the struck hides: only the slow change of light on them, so pores, snake and screws stand still
O=[[tuple(map(float,q)) for q in re.findall(r'\{(-?[\d.]+)f,(-?[\d.]+)f\}',r)] for r in open(os.path.join(os.path.dirname(head),'Where.h')).read().split('\n')[3:11]]
bent=exr('bent'); bh=bent.shape[0]; bl=lambda a: cv2.GaussianBlur(a,(0,0),7); q=np.ones((H,W,3),np.float32); q[:bh]=np.clip((bl(bent)+.002)/(bl(B[:bh])+.002),.4,2.5); bent=show(B*q)*edge
for i in range(7):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in O[i]],fill=255); m=np.asarray(m.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(5)))[...,None]/255.; xs=[p[0]*K for p in O[i]]; ys=[p[1]*K for p in O[i]]; x0,x1,y0,y1=max(0,int(min(xs))-8),min(W,int(max(xs))+8),max(0,int(min(ys))-8),min(bh,int(max(ys))+8); piece(f'bent{i}',(bent*m+base*(1-m))[y0:y1,x0:x1],x0,y0)
def moving(name,vals,x,y,w,h,rest,thr,lit=None):
    b0=base[y*K:(y+h)*K,x*K:(x+w)*K]; e=edge[y*K:(y+h)*K,x*K:(x+w)*K]; r=show(exr(f'{name}_{rest}'))*e
    for i,v in enumerate(vals):
        a=show(exr(f'{name}_{v}'))*e; d=cv2.GaussianBlur(np.abs(a-r).max(2),(0,0),2); m=Image.fromarray(((d>thr)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.5)); m=np.asarray(m)[...,None]/255.; a=a*m+b0*(1-m); piece(f'{name}{i}',a,x*K,y*K)
        if lit is not None: piece(f'glow{i}',lit(v,a),x*K,y*K,86)
def glow(v,a):
    if v==0: return G0
    e=edge[gy:gy+gh,gx:gx+gw]; return np.maximum(0,add(a,show(exr(f'gong_{v}')+exr(f'glow_{v}')*GAIN['GONG'])*e)-1.2)
moving('gong',(-6,-4,-2,0,2,4,6),440,0,624,330,0,5,glow)
moving('rattle',(-9,-4,0,4,9),1340,330,160,330,0,5)
with open(head,'w') as f: f.write('// made by tools/design/compose.py: where each picture belongs in the window (units of the panel)\n#pragma once\nstruct Piece { const char *name; float x, y, w, h; };\ninline constexpr Piece PIECE[] = {\n'+',\n'.join('{ "%s_jpg", %.1ff, %.1ff, %.1ff, %.1ff }'%p for p in P)+' };\n')
