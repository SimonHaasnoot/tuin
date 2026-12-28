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
# ---- grenen planken atlas: 8 planken 0.155 x 1.8 m
n=8;w=256;L=2976;out=np.zeros((L,n*w,3));hh=np.zeros((L,n*w))
for i in range(n):
    x=np.linspace(-.0775,.0775,w)[None,:];y=np.linspace(0,1.8,L)[:,None]
    bend=G(rng.standard_normal((L,1)),(260,0));bend/=bend.std()
    u=np.repeat(x,L,0)+.010*bend+.0015*(lambda q:q/q.std())(G(rng.standard_normal((L,w)),(120,20)))
    kn=np.zeros((L,w));halo=np.zeros((L,w));y0=rng.uniform(.1,.3)
    while y0<1.8:
        for _ in range(rng.integers(1,3)):
            kx=rng.uniform(-.06,.06);ky=y0+rng.normal(0,.03);r=rng.uniform(.004,.011)
            dx=x-kx;dy=y-ky;q=np.sqrt(dx**2+(dy*.8)**2)
            u=u+np.sign(dx)*r*1.6*np.exp(-(np.abs(dx)/(r*2.6))-(dy/(r*4.5))**2)
            kn=np.maximum(kn,np.clip((r-q)/.0015,0,1));halo=np.maximum(halo,np.exp(-(q/(r*2.4))**2))
        y0+=rng.uniform(.3,.55)
    c0=rng.uniform(-.05,.05);rings=np.sqrt((u-c0)**2+.012**2)+.010*(y/1.8)*rng.uniform(-1,1)
    ph=rings/.0085*2*np.pi;g=(.5+.5*np.sin(ph))**2.2
    fine=G(rng.standard_normal((L,w)),(25,.6));fine/=fine.std()
    t=rng.uniform(-.6,1);light=np.array([190,160,126.])*(1-.09*t);dark=np.array([150,110,76.])*(1-.08*t)
    c=light*(1-.55*g[...,None])+dark*.55*g[...,None];c*=(1+.035*fine)[...,None]
    c=c*(1-.30*halo[...,None])+np.array([170,115,70.])*.30*halo[...,None]
    c=c*(1-.8*kn[...,None])+np.array([92,58,38.])*.8*kn[...,None]
    grey=G(rng.standard_normal((L,w)),(200,30));grey=np.clip(grey/grey.std()*.12+.16,0,.45)[...,None]
    c=c*(1-grey)+np.array([140,130,118.])*grey
    if i==5:c*=np.array([.93,.84,.74])
    out[:,i*w:(i+1)*w]=c;hh[:,i*w:(i+1)*w]=.5+.08*fine+.12*g+.2*kn
Image.fromarray(np.clip(out,0,255).astype('uint8')).save('assets/tex/wood_col.jpg',quality=92)
Image.fromarray((np.clip(hh,0,1)*255).astype('uint8')).save('assets/tex/wood_h.jpg',quality=92)
