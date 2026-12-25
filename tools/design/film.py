"""what compose.py and compose_bars.py share: linear pictures in, the camera's film, JPEG out"""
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
yy=np.arange(H)[:,None]/K; xx=np.arange(W)[None]/K; edge=(1-.34*np.clip(np.hypot((xx-750)/900,(yy-560)/760)-.62,0,1)**1.5)[...,None].astype(np.float32)      # the corners fall off a little, as in a lens
def whole(pre=''):
    B=np.zeros((H,W,3),np.float32); w_=np.zeros((H,1,1),np.float32)      # the strips overlap by 48 units: blend them
    for i in range(6):
        h=(208 if 0<i<5 else 184)*K; a=fit(exr(f'{pre}base_{i}'),W,h); y=(i*160-(24 if i else 0))*K; r=np.ones(h,np.float32); n=48*K
        if i: r[:n]=np.linspace(0,1,n)
        if i<5: r[-n:]=np.linspace(1,0,n)
        r=r[:,None,None]; B[y:y+h]+=a*r; w_[y:y+h]+=r
    return B/w_
def add(b,lit): # so that  b (1 - alpha) + colour = lit,  alpha = the brightest channel of colour
    a=np.zeros(b.shape[:2]+(1,),np.float32)
    for _ in range(12): c=np.clip(lit-b*(1-a),0,255); a=c.max(2,keepdims=True)/255
    return c
