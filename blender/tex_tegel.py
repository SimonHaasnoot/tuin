import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
rng=np.random.default_rng(3);S=3072;n=4;t=S//n   # 4x4 tegels van 80x80 cm
def noise(s):
    k=max(1,int(s//2));a=G(rng.standard_normal((S//k,S//k)).astype('f'),s/k,mode='wrap');a=np.asarray(Image.fromarray(a).resize((S,S),3));return a/a.std()
a,b,c,d=noise(90),noise(24),noise(6),noise(1)
col=np.ones((S,S,3),'f')*np.array([205,186,158.]);h=np.ones((S,S),'f')
for i in range(n):
    for j in range(n):
        sl=np.s_[i*t:(i+1)*t,j*t:(j+1)*t];q=lambda m:np.roll(m,(int(rng.integers(S)),int(rng.integers(S))),(0,1))[:t,:t]
        col[sl]*=((1+rng.normal(0,.018))*(1+.030*q(a)+.028*q(b)+.022*q(c)+.018*q(d)))[...,None]
        y=np.minimum(np.arange(t),t-1-np.arange(t));m=np.minimum(y[:,None],y[None]);jn=m<3.2
        col[sl][jn]=np.array([128,115,98.]);h[sl]=np.clip(m/5,0,1)
Image.fromarray(np.clip(col,0,255).astype('uint8')).save('assets/tex/tegel_col.jpg',quality=92)
Image.fromarray((np.clip(h*.85+.03*c+.02*d,0,1)*255).astype('uint8')).save('assets/tex/tegel_h.jpg',quality=93)
