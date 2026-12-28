import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, map_coordinates
rng=np.random.default_rng(4)
from scipy.ndimage import zoom
def noise(shape,s):
    # grove ruis op lage resolutie berekenen (veel sneller)
    if np.isscalar(s) and s>=4:
        k=int(2**np.floor(np.log2(s/2)));n=G(rng.standard_normal((shape[0]//k,shape[1]//k)),s/k,mode='wrap')
        n=np.asarray(Image.fromarray(n.astype('float32')).resize((shape[1],shape[0]),Image.BICUBIC))
    else: n=G(rng.standard_normal(shape).astype('float32'),s,mode='wrap')
    return n/n.std()
# ---- wildverband waalformaat 210x50, voeg 12: tegel 4.44 x 3.968 m
W=H=4096;px=W/4.44;py=H/3.968
col=np.zeros((H,W,3),np.float32);hgt=np.zeros((H,W),np.float32);
wob=noise((H,W),14)*1.0+noise((H,W),4)*.5
yy=np.arange(H)[:,None]
joint=np.array([40,36,37.]);base=np.array([66,57,60.])
col[:]=joint
prev=set()
for c in range(64):
    best=None
    for _ in range(40):   # beste van 40 pogingen: zo min mogelijk stootvoegen boven elkaar
        k=int(rng.integers(3,7))*2 ; seq=[2]*(20-k//2)+[1]*k; rng.shuffle(seq)
        x=int(rng.integers(0,40)); pos=[]
        for l in seq: pos.append(x%40);x+=l
        n=len(set(pos)&prev)
        if best is None or n<best[0]: best=(n,seq,pos)
    _,seq,pos=best
    prev=set(pos)
    for l,p in zip(seq,pos):
        x0=p*.111+.006;x1=x0+l*.111-.012;y0=c*.062+.006;y1=y0+.050
        X=np.arange(int((x0-.006)*px),int((x1+.006)*px));Y=np.arange(int((y0-.006)*py),int((y1+.006)*py))
        dx=rng.normal(0,.0012);dy=rng.normal(0,.0012)
        xm=X/px+dx;ym=Y/py+dy
        xi=X%W;yi=Y%H;w=wob[np.ix_(yi,xi)]*.0011
        d=np.minimum(np.minimum(xm-x0,x1-xm)[None,:],np.minimum(ym-y0,y1-ym)[:,None])+w
        m=np.clip(d/.0022,0,1)
        t=rng.normal(0,1);cc=base*(1+.10*t)+np.array([1,0,.1])*rng.normal(0,1.6)
        r=rng.random()
        if r<.035: cc=np.array([92,83,85.])*rng.uniform(.85,1.1)
        elif r<.17: cc=np.array([74,61,61.])*rng.uniform(.9,1.1)
        elif r<.27: cc=np.array([52,46,49.])*rng.uniform(.9,1.1)
        a=m[...,None];col[np.ix_(yi,xi)]=col[np.ix_(yi,xi)]*(1-a)+cc*a
        hgt[np.ix_(yi,xi)]=np.maximum(hgt[np.ix_(yi,xi)],np.clip(d/.006,0,1)**.5*(1+.12*rng.normal()))
f=1+.10*noise((H,W),1.2)+.07*noise((H,W),7)+.05*noise((H,W),90)
streak=noise((H,W),(1,16));col*=(f+.05*streak)[...,None]
hgt=hgt*.8+.05*noise((H,W),1.5)+.05*noise((H,W),5)+.03*streak
Image.fromarray(np.clip(col,0,255).astype('uint8')).save('assets/tex/brick_col.jpg',quality=92)
h=np.clip((hgt+.25)/1.5,0,1);Image.fromarray((h*255).astype('uint8')).save('assets/tex/brick_h.jpg',quality=93)
