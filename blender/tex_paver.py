import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
rng=np.random.default_rng(9)
p=np.array(Image.open('p2.png').convert('RGB'))[1650:1850,250:900].reshape(-1,3);print('foto',p.mean(0).round(),np.percentile(p,[10,50,90],0).round())
S=4096;px=S/4.08
def noise(s):
    k=max(1,int(2**np.floor(np.log2(s/2)))) if s>=4 else 1
    n=G(rng.standard_normal((S//k,S//k)).astype('f'),s/k,mode='wrap');n=np.asarray(Image.fromarray(n).resize((S,S),3)) if k>1 else n
    return n/n.std()
n1,n3,n8,n60,n200=noise(1),noise(3),noise(8),noise(60),noise(200)
sand=np.array([168,146,108.]);col=np.zeros((S,S,3),'f');col[:]=np.array([92,80,64.]);h=np.zeros((S,S),'f')
wob=n8*.7+n3*.4;last=0
for c in range(60):                       # klinkers 200 x 65 mm, voeg 3 mm, halfsteens met speling
    last=(last+.5+rng.normal(0,.09))%1
    for b in range(20):
        x0=(b+last)*.204+.0015;x1=x0+.201;y0=c*.068+.0015;y1=y0+.065
        X=np.arange(int((x0-.004)*px),int((x1+.004)*px));Y=np.arange(int((y0-.004)*px),int((y1+.004)*px));ix=np.ix_(Y%S,X%S)
        xm=X/px-rng.normal(0,.0007);ym=Y/px-rng.normal(0,.0009)
        d=np.minimum(np.minimum(xm-x0,x1-xm)[None],np.minimum(ym-y0,y1-ym)[:,None])+wob[ix]*.0007
        m=np.clip(d/.002,0,1)[...,None];r=rng.random();t=1+rng.normal(0,.11)
        cc=(np.array([99,84,82.]) if r<.5 else np.array([88,82,85.]) if r<.8 else np.array([112,96,88.]) if r<.93 else np.array([74,70,74.]))*t
        col[ix]=col[ix]*(1-m)+cc*m;h[ix]=np.maximum(h[ix],np.clip(d/.005,0,1)**.5*(1+.10*rng.normal()))
col*=(1+.10*n1+.06*n3+.05*n60)[...,None]
s=np.clip((n60*.55+n200*.6+n3*.55+n1*.35-1.0)*.7,0,.55)[...,None]   # ingeveegd zand
col=col*(1-s)+sand*s
print('textuur',col.mean((0,1)).round())
Image.fromarray(np.clip(col,0,255).astype('uint8')).save('assets/tex/paver_col.jpg',quality=92)
Image.fromarray((np.clip((h*.8+.05*n1+.05*n3+.1)/1.2,0,1)*255).astype('uint8')).save('assets/tex/paver_h.jpg',quality=93)
