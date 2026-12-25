"""The second picture: python3 compose_bars.py RENDERDIR ../../res/gui ../../src/BarsPieces.h   (the parts named b_... of job.sh, src/BarsWhere.h must be up to date)
   bars.jpg at rest, bscrews1..3.jpg; bl<instrument><note>.jpg what one bar adds when it glows (colour over black, 4 x 12); bpush.jpg all bars a hair lower;
   bsway0..4.jpg the tubes hanging to one side; bdisc0..7.jpg the disc in the vibraphone's tube on half a turn; brattle0..4.jpg"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from film import *
for f in glob.glob(f'{out}/bars.jpg')+glob.glob(f'{out}/bscrews*.jpg')+glob.glob(f'{out}/bl[0-9]*.jpg')+glob.glob(f'{out}/bpush.jpg')+glob.glob(f'{out}/bsway*.jpg')+glob.glob(f'{out}/bdisc*.jpg')+glob.glob(f'{out}/brattle*.jpg'): os.remove(f)
B=patch(whole('b_'),'b_base'); base=show(B)*edge; jpg(base,'bars',93); P=[]
for k in (1,2,3): jpg(show(fit(exr(f'b_knobs_{k}'),W,200*K))*edge[600*K:800*K],f'bscrews{k}',91)
def piece(n,a,x,y,q=88): jpg(a,n,q); P.append((n,x/K,y/K,a.shape[1]/K,a.shape[0]/K))
nums=[float(v) for v in re.findall(r'(-?[\d.]+)f',open(os.path.join(os.path.dirname(head),'BarsWhere.h')).read())][:4*12*4*2]; Q=np.array(nums).reshape(4,12,4,2)
GAIN=[float(v) for v in os.environ.get('GAIN','.23,.23,.20,.55').split(',')]; COOL=(.22,.22,.22,.09)      # what glows no longer shines: from how much heat on
def hot(b,L,k): h=L[...,:1]*GAIN[k]; t=h/(h+.35); return b*(1-.86*np.clip(h/(h+COOL[k]),0,1))+L*GAIN[k]*np.concatenate([np.ones_like(t),.62+.75*t,.25+.9*t],2)      # orange where it is dim, yellow where it is bright, never salmon
CUT=3.; SH=(1,3,6,8,10); hh=720*K; s4=4; w4,h4=W//s4,hh//s4
for k,name in enumerate(('MAR','VIB','TUB','KAL')):
    L=np.zeros((H,W,3),np.float32); L[:hh]=fit(exr('b_light_'+name),W,hh); c=add(base[:hh],show(hot(B[:hh],L[:hh],k))*edge[:hh]); c=np.maximum(0,c-CUT)
    front=np.zeros((h4,w4),np.uint8)
    for pc in range(12):
        if (pc in SH)!=(k==2): cv2.fillPoly(front,[np.round(Q[k,pc]*K/s4).astype(int)],1)      # what lies on top: the black keys, at the bells the front row
    D=[]
    for pc in range(12):
        m=np.ones((h4,w4),np.uint8); cv2.fillPoly(m,[np.round(Q[k,pc]*K/s4).astype(int)],0); top=(pc in SH)!=(k==2); d=cv2.distanceTransform(m,cv2.DIST_L2,5)*s4/K; D.append(d if top or k==3 else d+front*30)
    D=np.array(D); w_=np.exp(-D/(5. if k==3 else 9.)); w_/=w_.sum(0)+1e-9; near=np.clip(1.25-D.min(0)/150,0,1)**1.5; w_*=near[None]
    for pc in range(12):
        m=cv2.resize(w_[pc].astype(np.float32),(W,hh),interpolation=cv2.INTER_LINEAR)[...,None]; a=c*m; big=cv2.blur(a.max(2),(15,15)); ys,xs=np.where(big>2.); x0,x1,y0,y1=max(0,xs.min()-16)//2*2,min(W,xs.max()+16),max(0,ys.min()-16)//2*2,min(hh,ys.max()+16); a=a[y0:y1,x0:x1]; h,w=a.shape[:2]
        f=np.minimum(np.minimum(np.arange(w)[None]+(1e9 if x0==0 else 0),w-1-np.arange(w)[None]+(1e9 if x1==W else 0)),np.minimum(np.arange(h)[:,None]+(1e9 if y0==0 else 0),h-1-np.arange(h)[:,None])); piece(f'bl{k}{pc:02d}',a*np.clip(f/24,0,1)[...,None],x0,y0,84)
piece('bpush',show(patch(np.pad(fit(exr('b_bent'),W,700*K),((0,H-700*K),(0,0),(0,0))),'b_bent')[:700*K])*edge[:700*K],0,0,88)
def series(n,vals,file,x,y,w,h,q=88):      # at the cut-out's edge every one of them is the picture at rest
    e=edge[y*K:(y+h)*K,x*K:(x+w)*K]; b0=base[y*K:(y+h)*K,x*K:(x+w)*K]; far=lambda n_,o,end: np.minimum(np.arange(n_)+(1e9 if o==0 else 0),np.arange(n_)[::-1]+(1e9 if end else 0)); soft=np.clip(np.minimum(far(w*K,x,x+w==1500)[None],far(h*K,y,False)[:,None])/16,0,1)[...,None]
    for i,v in enumerate(vals): a=show(fit(exr(f'{file}_{v}'),w*K,h*K))*e; piece(f'{n}{i}',a*soft+b0*(1-soft),x*K,y*K,q)
series('bsway',('-3','-1.5','0','1.5','3'),'b_sway',740,0,760,330)
series('bdisc',('0','22.5','45','67.5','90','112.5','135','157.5'),'b_disc',1110,240,130,110,90)
series('brattle',('-9','-4','0','4','9'),'b_rattle',1340,330,160,330)
with open(head,'w') as f: f.write('// made by tools/design/compose_bars.py: where each picture belongs in the window (units of the panel)\n#pragma once\ninline constexpr Piece BAR_PIECE[] = {\n'+',\n'.join('{ "%s_jpg", %.1ff, %.1ff, %.1ff, %.1ff }'%p for p in P)+' };\n')
