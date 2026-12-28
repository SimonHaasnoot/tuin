import numpy as np
from PIL import Image
D='/home/user/tuin-online/assets/tex/';import os;os.makedirs(D,exist_ok=True)
A='assets/tex/'
def sv(im,n,q=82):im.save(D+n+'.webp',quality=q,method=5)
for f,w in(('brick',2048),('paver',2048),('tegel',1536),('wood',1024)):
    c=Image.open(A+f+'_col.jpg').convert('RGB');h=int(c.height*w/c.width);sv(c.resize((w,h),3),f+'_col',80)
    H=np.asarray(Image.open(A+f+'_h.jpg').convert('L').resize((w,h),3),'f')/255
    size={'brick':4.44,'paver':4.08,'tegel':3.2,'wood':1.0}[f];d={'brick':.006,'paver':.006,'tegel':.003,'wood':.002}[f]*{'brick':.8,'paver':.8,'tegel':.6,'wood':.5}[f];px=size/w
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*d/(2*px);gy=(np.roll(H,1,0)-np.roll(H,-1,0))*d/(2*px);k=2.2
    n=np.stack([-gx*k,-gy*k,np.ones_like(H)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);sv(Image.fromarray(((n*.5+.5)*255).astype('u1')),f+'_n',82)
for f in('herringbone_pavement','coast_sand_01','concrete_floor_02','grass_ground'):
    sv(Image.open(A+f+'_diff.jpg').convert('RGB').resize((1024,1024),3),f+'_diff',78);sv(Image.open(A+f+'_nor.jpg').convert('RGB').resize((1024,1024),3),f+'_n',78)
# naadloos maken: randstrook in elkaar laten overvloeien
def seam(im,out):
    a=np.asarray(im.convert('RGB'),'f');N=a.shape[0];T=1024;o=N-T
    r=np.linspace(0,1,o);r=r*r*(3-2*r)
    b=a[:,:T].copy();b[:,:o]=a[:,:o]*r[None,:,None]+a[:,T:T+o]*(1-r)[None,:,None]
    a2=a[:, :T].copy();full=np.empty((N,T,3),'f');full[:]=b;c=full[:T].copy();c[:o]=full[:o]*r[:,None,None]+full[T:T+o]*(1-r)[:,None,None];return c
for f in('gras','gazon','grind','sedum','veld'):
    c=seam(Image.open(f'tiles/{f}_c.png'),0);
    # lage frequenties afvlakken zodat herhaling niet opvalt
    F=np.fft.fft2(c,axes=(0,1));fy=np.fft.fftfreq(1024)[:,None]*1024;fx=np.fft.fftfreq(1024)[None]*1024;r=np.hypot(fx,fy);g=np.clip((r-1)/4,.25,1);g[0,0]=1;c=np.fft.ifft2(F*g[...,None],axes=(0,1)).real
    sv(Image.fromarray(np.clip(c,0,255).astype('u1')),f+'_c',80)
    sv(Image.fromarray(np.clip(seam(Image.open(f'tiles/{f}_n.png'),0),0,255).astype('u1')),f+'_n',74)
s=Image.new('RGBA',(2000,512))
for i in range(5):s.paste(Image.open(f'tiles/boom{i}.png'),(i*400,0))
a=np.asarray(s).copy();m=a[...,3]>40;a[...,:3]=np.where(m[...,None],a[...,:3],a[...,:3][m].mean(0).astype('u1'));Image.fromarray(a).save(D+'bomen.webp',quality=82,exact=True)
# gaas: ruit van 5.5 cm
n=128;y,x=np.mgrid[0:n,0:n]/n;w=.055
d=np.minimum(abs((x+y)%1-0),1-(x+y)%1);e=np.minimum(abs((x-y)%1),1-abs((x-y)%1));al=np.clip((w*1.3-np.minimum(d,e)*.707)/.02,0,1);Image.fromarray(np.dstack([np.full((n,n,3),24,'u1'),(al*255).astype('u1')])).save(D+'gaas.png')
