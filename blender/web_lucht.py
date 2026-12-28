import bpy,numpy as np
from PIL import Image
S='/tmp/claude-0/s/991619665882/scratchpad/'
def rgbe(p,x):
    m=x.max(-1);e=np.where(m>1e-9,np.ceil(np.log2(np.maximum(m,1e-9))),-128);s=np.where(m>1e-9,256/2.0**e,0);o=np.zeros((*m.shape,4),'u1');o[...,:3]=np.clip(x*s[...,None],0,255);o[...,3]=np.where(m>1e-9,e+128,0)
    open(p,'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n'%x.shape[:2]+o.tobytes())
i=bpy.data.images.load(S+'assets/kloofendal_48d_partly_cloudy_puresky.hdr');w,h=i.size;a=np.empty(w*h*4,'f');i.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1,:,:3].astype('f8')
lat=(np.arange(h)+.5)/h*np.pi;dO=(2*np.pi/w)*(np.pi/h)*np.sin(lat)[:,None]
c=np.minimum(a,6.0*a/np.maximum(a.max(-1,keepdims=True),1e-9)) if 0 else np.where(a.max(-1,keepdims=True)>6,a*6/np.maximum(a.max(-1,keepdims=True),1e-9),a)
E=((a-c)*dO[...,None]).sum((0,1));u=np.clip(np.cos(lat),0,1)[:,None];sk=(c*dO[...,None]*u[...,None]).sum((0,1));print('ZON E',E,'LUCHT E',sk)
rgbe(S+'assets/sky_zon.hdr',c.reshape(1024,2,2048,2,3).mean((1,3)))
# web: three.js-orientatie = halve slag gedraaid
r=np.roll(c,w//2,1);D='/home/user/tuin-online/assets/';rgbe(D+'lucht_dag.hdr',r.reshape(128,h//128,256,w//256,3).mean((1,3)))
b=r.reshape(1536,-1,1).shape if 0 else np.asarray([np.asarray(Image.fromarray(r[...,k].astype('f')).resize((3072,1536),Image.LANCZOS)) for k in range(3)]).transpose(1,2,0)
x=np.clip(b/2,0,1);x=np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055);Image.fromarray((x*255+.5).astype('u1')).save(D+'lucht_dag.webp',quality=86)
i=bpy.data.images.load(S+'assets/kloppenheim_06_puresky.hdr');w,h=i.size;a=np.empty(w*h*4,'f');i.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1,:,:3].astype('f8')
c=np.where(a.max(-1,keepdims=True)>2.5,a*2.5/np.maximum(a.max(-1,keepdims=True),1e-9),a);rgbe(S+'assets/sky_avond.hdr',c.reshape(1024,2,2048,2,3).mean((1,3)))
eve=np.array([.62,.66,1.0])*.17;r=np.roll(c,w//2,1)*eve;rgbe(D+'lucht_avond.hdr',r.reshape(128,h//128,256,w//256,3).mean((1,3)));print('avond gem',r[:h//2].mean((0,1)))
b=np.asarray([np.asarray(Image.fromarray(r[...,k].astype('f')).resize((3072,1536),Image.LANCZOS)) for k in range(3)]).transpose(1,2,0)
x=np.clip(b*2.5,0,1);x=np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055);Image.fromarray((x*255+.5).astype('u1')).save(D+'lucht_avond.webp',quality=88)
