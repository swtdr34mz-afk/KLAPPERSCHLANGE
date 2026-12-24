"""Light on light: turns the linear pictures of desert.py into the plugin's.   python3 compose.py RENDERDIR ../../res/gui ../../src/Pieces.h
   desert.jpg the night; light0..7.jpg what each drum adds when it glows (colour over black, its alpha is its brightest channel);
   bent0..6.jpg the skins when they are struck; gong0..6.jpg, glow0..6.jpg the swinging gong and its light; rattle0..4.jpg"""
import bpy, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src,out,head=sys.argv[1:4]; K=2; W,H=1400*K,576*K; sc=bpy.context.scene; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.6; sc.render.image_settings.file_format='PNG'
def exr(n): im=bpy.data.images.load(os.path.abspath(f'{src}/{n}.exr')); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1,:,:3].copy()
def show(a): # linear light -> what the camera's film makes of it
    h,w=a.shape[:2]; im=bpy.data.images.new('t',w,h,float_buffer=True,alpha=False); p=np.ones((h,w,4),np.float32); p[...,:3]=a[::-1]; im.pixels.foreach_set(p.ravel()); sc.render.image_settings.color_depth='16'; im.save_render('/tmp/_t.png',scene=sc); bpy.data.images.remove(im); import cv2; return cv2.imread('/tmp/_t.png',-1)[...,2::-1].astype(np.float32)/257.
def jpg(a,n,q=90): Image.fromarray(a.clip(0,255).round().astype('uint8')).save(f'{out}/{n}.jpg',quality=q,subsampling=0)
yy=np.arange(H)[:,None]/K; xx=np.arange(W)[None]/K; edge=(1-.55*np.exp(-yy/12))*(1-.50*np.exp(-xx/9))*(1-.35*np.exp(-(1400-xx)/9))*(1-.30*np.exp(-(576-yy)/8))
vig=1-.42*np.clip((yy-400)/176,0,1)**1.4-.20*np.clip(np.abs(xx-700)/700-.62,0,1)/.38; edge=(edge*vig)[...,None]
B=exr('base'); base=show(B)*edge; jpg(base,'desert',92); P=[]
def piece(n,a,x,y,q=90): jpg(a,n,q); P.append((n,x/K,y/K,a.shape[1]/K,a.shape[0]/K))
def add(b,lit): # so that  b (1 - alpha) + colour = lit,  alpha = the brightest channel of colour
    a=np.zeros(b.shape[:2]+(1,),np.float32)
    for _ in range(12): c=np.clip(lit-b*(1-a),0,255); a=c.max(2,keepdims=True)/255
    return c
GAIN={'T0':1.,'T1':1.,'T2':1.,'T3':1.,'T4':1.,'CASSA':1.,'TAIKO':1.,'GONG':1.}
for i,n in enumerate(GAIN):
    L=exr('light_'+n); c=add(base,show(B+L*GAIN[n])*edge); m=np.asarray(Image.fromarray(c.max(2).clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(5))); ys,xs=np.where(m>3); x0,x1,y0,y1=max(0,xs.min()-24)//8*8,min(W,xs.max()+24),max(0,ys.min()-24)//8*8,min(H,ys.max()+24)
    c=c[y0:y1,x0:x1]; h,w=c.shape[:2]; f=np.minimum(np.minimum(np.arange(w)[None]+(1e9 if x0==0 else 0),w-1-np.arange(w)[None]+(1e9 if x1==W else 0)),np.minimum(np.arange(h)[:,None]+(1e9 if y0==0 else 0),h-1-np.arange(h)[:,None]+(1e9 if y1==H else 0))); c=np.maximum(0,c-1.2)*np.clip(f/40,0,1)[...,None]
    if n=='GONG': gx,gy,gw,gh=552*K,20*K,300*K,352*K; u=(np.arange(w)+x0)[None]; v=(np.arange(h)+y0)[:,None]; spill=c.copy(); ins=(u>=gx)&(u<gx+gw)&(v>=gy)&(v<gy+gh); spill[ins]=0; G0=c[max(0,gy-y0):gy-y0+gh,gx-x0:gx-x0+gw]; c=spill
    piece(f'light{i}',c,x0,y0,88)
# the struck skins: only what lies on the skin may change
import re; O=[[tuple(map(float,q)) for q in re.findall(r'\{(-?[\d.]+)f,(-?[\d.]+)f\}',r)] for r in open(os.path.join(os.path.dirname(head),'Where.h')).read().split('\n')[3:11]]
bent=exr('bent'); bx,by=30*K,90*K; BB=B.copy(); BB[by:by+bent.shape[0],bx:bx+bent.shape[1]]=bent; bent=show(BB)*edge
for i in range(7):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in O[i]],fill=255); m=np.asarray(m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(3)))[...,None]/255.; xs=[p[0]*K for p in O[i]]; ys=[p[1]*K for p in O[i]]; x0,x1,y0,y1=int(min(xs))-8,int(max(xs))+8,int(min(ys))-8,int(max(ys))+8; a=(bent*m+base*(1-m))[y0:y1,x0:x1]; piece(f'bent{i}',a,x0,y0,88)
def moving(name,vals,x,y,w,h,rest,thr,lit=None):
    b0=base[y*K:(y+h)*K,x*K:(x+w)*K]; r=exr(f'{name}_{rest}'); e=edge[y*K:(y+h)*K,x*K:(x+w)*K]; r=show(r)*e
    for i,v in enumerate(vals):
        a=show(exr(f'{name}_{v}'))*e; d=np.abs(a-r).max(2); m=Image.fromarray(((d>thr)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.5)); m=np.asarray(m)[...,None]/255.; a=a*m+b0*(1-m); piece(f'{name}{i}',a,x*K,y*K,88)
        if lit is not None: c=lit(v,a); piece(f'glow{i}',c,x*K,y*K,88)
def glow(v,a):
    if v==0: return G0
    Lg=exr(f'glow_{v}'); g=exr(f'gong_{v}'); e=edge[20*K:372*K,552*K:852*K]; return np.maximum(0,add(a,show(g+Lg*GAIN['GONG'])*e)-1.2)
moving('gong',(-6,-4,-2,0,2,4,6),552,20,300,352,0,6,glow)
moving('rattle',(-9,-4,0,4,9),930,20,90,120,0,5)
with open(head,'w') as f: f.write('// made by tools/design/compose.py: where each picture belongs in the window (units of the panel)\n#pragma once\nstruct Piece { const char *name; float x, y, w, h; };\ninline constexpr Piece PIECE[] = {\n'+',\n'.join('{ "%s_jpg", %.1ff, %.1ff, %.1ff, %.1ff }'%p for p in P)+' };\n')
# proof: what the plugin will show with everything lit
def over(b,c,k): return b*(1-c.max(2,keepdims=True)/255*k)+c*k
