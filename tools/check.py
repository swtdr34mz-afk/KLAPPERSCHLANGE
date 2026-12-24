"""our stroke against the recorded one, band by band, same loudness: python3 tools/check.py REF"""
import sys,subprocess; sys.argv=[sys.argv[0],sys.argv[1],'/tmp']; sys.path.insert(0,__file__.rsplit('/',1)[0]); from drums import *; from export_loud import loud
NAMES=['timp_e2','timp_fs2','timp_bb2','timp_d3','cassa','daiko','gong']; import soundfile as sf
from scipy.signal import resample_poly
def ours(k,v,T,se=0,h=0): open('/tmp/c.txt','w').write(f'0.0 {k} {se} {v} {h} 1 0 0\n'); subprocess.run(['/tmp/render',str(T),'/tmp/c.txt','/tmp/c.f32','dry'],check=True,stderr=subprocess.DEVNULL); y=np.fromfile('/tmp/c.f32',np.float32).reshape(-1,2).astype(float); return resample_poly(y,147,160,axis=0)
if __name__=='__main__':
    P={'timp':[(0,.2),(2,.52),(4,.93)],'cassa':[(0,.14),(4,.55),(7,.97)],'daiko':[(0,.2),(1,.5),(3,.97)],'gong':[(1,.22),(3,.5),(6,1.)]}
    for k,n in enumerate(NAMES):
        files,T,_,_=SET[n]
        for i,v in P[n.split('_')[0]]:
            y,_=sf.read(files[i],always_2d=True); y=y[onset(y):][:int(T*SR)]; z=ours(k,v,T); z=z[onset(z):] if np.abs(z).max()>0 else z; a=loud(y); b=loud(z); m=min(len(y),len(z)); c=compare(y[:m]/a,z[:m]/b); print(n,v,'our loudness %.1f dB, peak %.2f'%(20*np.log10(b),np.abs(z).max())); print(np.round(c[:5],0).astype(int))
